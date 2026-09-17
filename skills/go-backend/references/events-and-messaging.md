# Events & Messaging

## Contents
- Domain vs integration events
- The transactional outbox (the core reliability pattern)
- Idempotent consumers
- Brokers (NATS / Kafka / Watermill)
- Dead-letter queues
- Sagas & process managers
- Event sourcing (honest cost)

## Domain vs integration events

**Domain events** are facts inside the domain, past-tense, defined in the domain layer. Collected on the aggregate, dispatched after commit.

```go
// domain/order/events.go
type DomainEvent interface{ EventName() string }

type OrderConfirmed struct {
    OrderID, CustomerID string
    At                  time.Time
}
func (OrderConfirmed) EventName() string { return "order.confirmed" }
```

**Integration events** are the cross-service contract published to a broker. They must **not leak domain internals**; they are coarser, versioned, and stable. Translate domain → integration event in the app/adapter layer.

```go
// adapters/events/order_confirmed_v1.go
type OrderConfirmedV1 struct {
    OrderID     string `json:"order_id"`
    CustomerID  string `json:"customer_id"`
    TotalCents  int64  `json:"total_cents"`
    Currency    string `json:"currency"`
    ConfirmedAt string `json:"confirmed_at"` // RFC3339
}
```

Dispatch options and trade-offs:

| Approach | Consistency | External effects | Risk |
|---|---|---|---|
| Dispatch before commit | in-tx | can't call broker safely | phantom events if commit fails |
| Dispatch after commit | post-tx | can call broker | crash between commit & publish loses events |
| **Outbox** (persist in tx) | state + intent commit together | retriable background publish | duplicates, lag, relay operations — use when durable cross-system delivery is required |

In-process dispatch after commit is fine for observers **within** the same service. For anything crossing a service boundary, use the outbox.

## The transactional outbox (the core reliability pattern)

You cannot atomically write to a DB and a broker (don't use 2PC/XA). The outbox makes the DB the durable intermediate store, so events survive any crash.

```sql
CREATE TABLE outbox_messages (
    id           UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    topic        TEXT NOT NULL,
    payload      JSONB NOT NULL,
    created_at   TIMESTAMPTZ NOT NULL DEFAULT now(),
    available_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    claimed_until TIMESTAMPTZ,
    claimed_by   TEXT,
    processed_at TIMESTAMPTZ,
    attempts     INT NOT NULL DEFAULT 0
);
CREATE INDEX outbox_unprocessed_idx
    ON outbox_messages (available_at, created_at) WHERE processed_at IS NULL;
```

**Write inside the business transaction** (same `tx` that saves the aggregate):
```go
func writeOutbox(ctx context.Context, tx pgx.Tx, topic string, payload json.RawMessage) error {
    _, err := tx.Exec(ctx,
        `INSERT INTO outbox_messages (topic, payload) VALUES ($1, $2)`, topic, payload)
    return err
}
```

**Relay/poller** claims, publishes, and marks processed. Do not hold a database transaction or row locks open across broker network I/O. Use a short claim transaction with `FOR UPDATE SKIP LOCKED` plus a lease (`claimed_until`, `claimed_by`), commit the claim, publish outside the transaction, then mark processed in a second short transaction.
```go
func (r *Relay) processBatch(ctx context.Context) error {
    msgs, err := r.claimBatch(ctx) // short DB tx; lease makes crashed claims recoverable
    if err != nil { return err }
    for _, m := range msgs {
        if err := r.publisher.Publish(ctx, m.topic, m.payload); err != nil {
            _ = r.releaseWithBackoff(ctx, m.id, err)
            continue
        }
        if err := r.markProcessed(ctx, m.id); err != nil {
            return err // publication may be duplicated after the lease expires
        }
    }
    return nil
}
```
- Mark processed **only after** broker confirmation. Tune batch size, lease, polling, and backoff from measured latency/load; expose oldest-pending age, attempts, and stuck leases.
- The outbox `id` becomes the event ID consumers dedupe on (at-least-once delivery).
- Retain/purge processed rows according to replay, audit, and incident-response requirements.
- Library option: Watermill's SQL Publisher + Forwarder implements this; or `pgx-outbox`. Verify current versions.

## Idempotent consumers

At-least-once delivery + idempotent consumer = effectively-once **processing**. Three strategies:

**Dedup table (most reliable):**
```go
tag, err := tx.Exec(ctx,
    `INSERT INTO processed_events (event_id) VALUES ($1) ON CONFLICT DO NOTHING`, eventID)
if err != nil { return err }
if tag.RowsAffected() == 0 { return nil } // duplicate, skip
// ... business logic in the same tx, then commit
```
**Natural upsert** (state-replacement): `INSERT ... ON CONFLICT (id) DO UPDATE ... WHERE existing.updated_at < EXCLUDED.updated_at`.
**Redis SETNX** can suppress duplicates only when losing the key or crashing between the key write and side effect is acceptable. It is not atomic with a database side effect; prefer a dedup row and business mutation in the same transaction.

## Brokers (NATS / Kafka / Watermill)

| Broker | Strengths | Watch out | Go lib |
|---|---|---|---|
| NATS JetStream | simple ops, low latency, durable, server-side dedup (`Nats-Msg-Id`) | smaller ecosystem; design DLQ flow explicitly | `nats.go/jetstream` |
| Kafka | huge scale, strong per-partition ordering, rich ecosystem | operational complexity | `segmentio/kafka-go`, `confluent-kafka-go` |
| PostgreSQL (Watermill SQL) | no new infra | polling latency, low throughput | `watermill/pubsubs/sql` |

Choose from required ordering, retention/replay, throughput, ecosystem, failure recovery, and the team's operational capability—not a generic events/second threshold. **Watermill** can normalize application plumbing, but broker semantics still leak through and must be tested.

NATS durable consumer essentials: explicit ack policy, bounded redelivery, ack deadline, and filtered subjects; ack only after the durable side effect. Kafka: commit offsets only after success and key by the entity when per-entity ordering matters. Some brokers provide exactly-once semantics inside a constrained broker/transaction topology; they do not automatically make an external database, email, or HTTP side effect exactly once. State the guarantee's scope and keep consumers idempotent.

## Dead-letter queues

After N delivery attempts (deserialization failures, non-retriable invariant violations), route to a DLQ topic/subject and ack the original so it stops redelivering. JetStream emits advisories after `MaxDeliver`; wire those advisories or application retry metadata into a separate DLQ stream/subject. Track `attempts`; alert on DLQ depth.

## Sagas & process managers

Cross-aggregate/service consistency is **eventual** — don't fight it with distributed transactions. Coordinate multi-step processes with **compensating transactions** (explicit business undo, not rollback).

- **Choreography:** services react to each other's events; simple, decoupled, but the whole flow is hard to see and compensations are scattered. Good for short linear flows.
- **Orchestration:** a central saga/process-manager issues commands and holds state (persisted); explicit, debuggable, but a coordination point. Prefer it for >3 steps or non-trivial compensation.
- **Temporal** is a mature option for complex long-running workflows (durable state, retries, timeouts, versioning) at the cost of an infra dependency.

```go
func (p *OrderFulfillment) On(e DomainEvent) ([]Command, error) {
    switch e.(type) {
    case InventoryReserved: p.inventoryDone = true
    case PaymentCharged:    p.paymentDone = true
    }
    if p.inventoryDone && p.paymentDone {
        return []Command{ShipOrder{OrderID: p.orderID}}, nil
    }
    return nil, nil
}
```

## Event sourcing (honest cost)

Store all state changes as an immutable event sequence; derive state by replay. Justified for genuine audit/compliance needs, "state at time T" queries, or many projections off one stream. **Often over-applied.**

Real costs: event schemas need an explicit compatibility/upcasting policy; long streams may need snapshots; projection rebuilds replay history and require measured capacity; read models are eventually consistent; operations and migrations are more complex. If an audit trail is the requirement, an append-only audit design may be sufficient. Adopt event sourcing only when replayable history is a demonstrated domain requirement and the team can operate rebuilds, versioning, recovery, and observability.
