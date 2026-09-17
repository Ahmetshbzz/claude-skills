# Application Layer, Transactions & CQRS

## Contents
- Command handlers (use cases)
- Transaction boundary
- The UpdateByID(fn) pattern
- Cross-aggregate writes
- CQRS: when and when not
- Read models / projections

## Command handlers (use cases)

The application layer's unit of work: receive a command (plain struct), orchestrate the domain, persist, dispatch events. **No domain rules here** — those live in the aggregate.

```go
package command

type ConfirmOrder struct{ OrderID string }

type ConfirmOrderHandler struct {
    orders OrderUpdater
    now    func() time.Time
}

func (h ConfirmOrderHandler) Handle(ctx context.Context, cmd ConfirmOrder) error {
    return h.orders.Update(ctx, cmd.OrderID, func(o *order.Order) ([]OutboxMessage, error) {
        if err := o.Confirm(h.now()); err != nil {
            return nil, err
        }
        return toIntegrationMessages(o.PendingEvents()), nil
    })
}
```

`OrderUpdater.Update` is an application-owned port with a strict contract: load/lock, call the mutation, save state, insert the returned outbox messages, and commit one DB transaction. Clear pending events only after commit. Do not inject an unrelated outbox object and merely assume it shares the repository transaction.

## Transaction boundary

Treat one aggregate as the normal transaction boundary. Keep `*sql.Tx`/`pgx.Tx` out of application code, but an application-owned transaction-capable port is valid when one use case must atomically coordinate multiple persistence operations.

## Transaction-capable update port

```go
// adapter
func (r *OrderRepo) Update(ctx context.Context, id string, fn func(*order.Order) ([]app.OutboxMessage, error)) error {
    tx, err := r.pool.Begin(ctx)
    if err != nil { return err }
    defer tx.Rollback(ctx)              // no-op after commit

    o, err := r.loadForUpdate(ctx, tx, id)   // SELECT ... FOR UPDATE
    if err != nil { return err }

    msgs, err := fn(o)
    if err != nil { return err }

    if err := r.save(ctx, tx, o); err != nil { return err }
    if err := r.insertOutbox(ctx, tx, msgs); err != nil { return err }
    if err := tx.Commit(ctx); err != nil { return err }
    o.ClearPendingEvents()
    return nil
}
```
Load → lock → mutate → persist state and messages → commit. Keep the transaction short, map not-found/conflict errors consistently, and choose optimistic version checks instead of row locks when contention and user wait time make that a better fit.

## Cross-aggregate writes

If a use case must touch two aggregates atomically, re-check the consistency boundary first. When the invariant is genuinely local and atomic, use a narrow transaction-capable application port. When it crosses ownership/service boundaries, use events and explicit eventual consistency rather than pretending a distributed transaction exists.

## CQRS: when and when not

Separate write model (commands, invariants) from read model (queries, projections).

Use it when: read/write load profiles differ and you want to scale them independently; queries need denormalized views that would be expensive joins; multiple consumers need different views; you're already event sourcing.

Do **not** use it when: the domain is simple CRUD; read and write models would be near-identical (the mapping costs more than it saves); the team isn't comfortable with eventual consistency. Apply CQRS per bounded context, not globally — a complex `trainings` context may warrant it while `auth` does not.

## Read models / projections

A read model is a denormalized, query-optimized view — no joins, no domain logic.

```go
package query

type OrderSummary struct {
    ID, CustomerID, Status, Currency string
    TotalCents                       int64
}

type OrderReadModel interface {
    GetByID(ctx context.Context, id string) (OrderSummary, error)
}
```
```go
// adapter: a flat SQL query against a summary table or materialized view
func (r *OrderReadModelPG) GetByID(ctx context.Context, id string) (query.OrderSummary, error) {
    var s query.OrderSummary
    err := r.pool.QueryRow(ctx,
        `SELECT id, customer_id, status, total_cents, currency
         FROM order_summaries WHERE id=$1`, id,
    ).Scan(&s.ID, &s.CustomerID, &s.Status, &s.TotalCents, &s.Currency)
    return s, err
}
```
For simple cases a DB view over write tables avoids projection lag. Projections updated by event handlers can be rebuilt by replaying events (blue-green for large datasets). The query side returns plain structs straight to the transport layer — it does not go through aggregates.
