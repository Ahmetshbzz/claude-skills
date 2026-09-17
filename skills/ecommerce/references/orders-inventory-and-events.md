# Orders, Inventory & Events

## Contents
- Order state machine
- Inventory reservation
- Overselling prevention
- Domain events & the outbox
- Idempotency everywhere

## Order state machine

```
pending → confirmed → payment_pending → paid → in_fulfillment
        → partially_shipped / fully_shipped → delivered
        → return_requested → returned
   (pre-payment) → cancelled ; payment_pending → failed
```

| From | To | Trigger event |
|---|---|---|
| pending | confirmed | CheckoutCompleted |
| confirmed | payment_pending | PaymentIntentCreated |
| payment_pending | paid | PaymentCaptured (webhook) |
| payment_pending | failed | PaymentFailed (webhook) |
| paid | in_fulfillment | FulfillmentStarted |
| in_fulfillment | fully_shipped | ShipmentDispatched |
| fully_shipped | delivered | DeliveryConfirmed |
| delivered | return_requested | ReturnInitiated |

```go
var validTransitions = map[OrderStatus][]OrderStatus{
    "pending":         {"confirmed", "cancelled"},
    "confirmed":       {"payment_pending", "cancelled"},
    "payment_pending": {"paid", "failed"},
    "paid":            {"in_fulfillment"},
    // ...
}
func (o *Order) Transition(to OrderStatus, e DomainEvent) error {
    if !slices.Contains(validTransitions[o.Status], to) {
        return fmt.Errorf("invalid transition %s → %s", o.Status, to)
    }
    o.Status = to
    o.record(e)
    return nil
}
```
Historical commercial facts are immutable or corrected append-only; operational state evolves through valid transitions. Keep the transition table explicit, concurrency-safe, and unit-tested.

## Inventory reservation

`available = onHand - reserved`. Patterns by protection level:

1. **Soft reservation** (eventual): insert a `reservation` row with `expiresAt` at add-to-cart; an expiry job releases stale rows. Fine for most catalogs.
2. **Hard reservation** (pessimistic) at checkout — lock and decrement atomically:
```sql
BEGIN;
SELECT on_hand, reserved FROM stock WHERE sku = $1 FOR UPDATE;
-- check available >= qty
UPDATE stock SET reserved = reserved + $qty WHERE sku = $1;
INSERT INTO reservations (...) VALUES (...);
COMMIT;
```
3. **Convert on capture** — at payment capture, reservation → deduction: `reserved -= qty; on_hand -= qty`.

For flash sales/high contention, choose one authoritative reservation ledger. A Redis atomic counter plus an independent database fallback creates split-brain unless a designed reconciliation/commit protocol defines authority. Prefer database atomicity, a single durable inventory service, or a formally reconciled reservation architecture.

## Overselling prevention

For scarce physical stock, a common workflow is `HardReserveInventory → AuthorizePayment → CapturePayment → ConvertReservation`, with expiry and compensations. It is not universal: document the product/payment-method matrix and prove that the chosen authority prevents overselling under concurrency.

## Domain events & the outbox

Publish order events reliably with the **transactional outbox** — write the event in the same transaction as the state change, a relay publishes it. (Full pattern in the `go-backend` skill's `events-and-messaging.md`.)
```sql
CREATE TABLE outbox_events (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  aggregate_id TEXT, aggregate_type TEXT, event_type TEXT,
  payload JSONB, created_at TIMESTAMPTZ DEFAULT now(),
  published_at TIMESTAMPTZ, sequence_no BIGSERIAL
);
```
```go
// Same transaction as the order update; propagate every error and roll back on failure.
if _, err := tx.Exec(ctx, `UPDATE orders SET status='paid' WHERE id=$1`, orderID); err != nil {
    return fmt.Errorf("could not mark order paid: %w", err)
}
if _, err := tx.Exec(ctx, `INSERT INTO outbox_events (aggregate_id, aggregate_type, event_type, payload)
         VALUES ($1,'Order','PaymentCaptured',$2)`, orderID, payload); err != nil {
    return fmt.Errorf("could not append payment event: %w", err)
}
```
Relay polls `WHERE published_at IS NULL ... FOR UPDATE SKIP LOCKED`, publishes to the broker, then records publication; duplicates remain possible across crashes. CDC is another delivery mechanism, not exactly-once. Consumers claim the event ID and commit that inbox record with their business mutation and any outgoing outbox records in the same transaction.

## Idempotency everywhere

| Layer | Key | Mechanism |
|---|---|---|
| Cart add/update | customerID + sku | `INSERT ... ON CONFLICT DO UPDATE` |
| Checkout | client UUID per attempt | idempotency_keys table |
| PaymentIntent | `order_{id}_attempt_{n}` | Stripe `Idempotency-Key` header |
| Webhook | `event.id` | `processed_webhook_events` ON CONFLICT |
| Saga step | `saga_{id}_step_{name}` | idempotency_keys table |

```sql
CREATE TABLE idempotency_keys (
  key TEXT PRIMARY KEY, request_hash TEXT, response JSONB,
  status TEXT, created_at TIMESTAMPTZ DEFAULT now(), expires_at TIMESTAMPTZ
);
```
On entry, atomically claim the key with tenant/operation/request hash. Commit the business result and cached response in the same transaction when they share a datastore. A duplicate with a different hash is a conflict; a stale `processing` record needs a lease/recovery rule. External provider calls require a durable state machine plus the same provider idempotency key and reconciliation.
