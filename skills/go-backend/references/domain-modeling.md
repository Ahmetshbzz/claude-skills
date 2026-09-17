# Domain Modeling (Tactical DDD in Go)

## Contents
- The foundational rule
- Entities
- Value objects
- Aggregates & roots
- Repositories
- Domain services
- Factories
- The anemic-model anti-pattern

## The foundational rule

The domain layer imports **zero infrastructure** (no DB driver, HTTP, broker). Persistence ports are owned by the application consumer that needs them; implementations live in adapters. Domain packages expose domain behavior and types without knowing a repository abstraction.

## Entities

Identity that persists across state changes. A struct with **private fields**, a **validated constructor** (the only construction path), and **behavior methods in domain language**.

```go
package training

var (
    ErrNotAvailable     = errors.New("training: hour not available")
    ErrAlreadyCancelled = errors.New("training: already cancelled")
)

type Training struct {
    uuid        string
    userUUID    string
    scheduledAt time.Time
    cancelled   bool
    // no json/db tags — pure domain state
}

func NewTraining(uuid, userUUID string, at, now time.Time) (*Training, error) {
    if uuid == "" {
        return nil, errors.New("training: uuid required")
    }
    if at.IsZero() || at.Before(now) {
        return nil, errors.New("training: must be scheduled in the future")
    }
    return &Training{uuid: uuid, userUUID: userUUID, scheduledAt: at}, nil
}

func (t *Training) Cancel() error {
    if t.cancelled {
        return ErrAlreadyCancelled
    }
    t.cancelled = true
    return nil
}

func (t *Training) UUID() string { return t.uuid }
```

Never expose public fields or `SetStatus(string)` setters. If a handler does `if training.Status == "cancelled"`, domain logic has leaked out.

## Value objects

No identity — equal by content. **Non-pointer struct, value receivers (immutable), validating constructor.** Use `int64` minor units for money, never `float64`.

```go
package money

type Currency string
const ( USD Currency = "USD"; EUR Currency = "EUR" )

type Money struct {
    amount   int64    // cents
    currency Currency
}

func New(amount int64, c Currency) (Money, error) {
    if amount < 0 { return Money{}, errors.New("money: negative amount") }
    if c == ""    { return Money{}, errors.New("money: currency required") }
    return Money{amount, c}, nil
}

// MustNew: tests and package-level constants only (panics).
func MustNew(a int64, c Currency) Money {
    m, err := New(a, c)
    if err != nil { panic(err) }
    return m
}

func (m Money) Add(o Money) (Money, error) {
    if m.currency != o.currency {
        return Money{}, fmt.Errorf("money: cannot add %s to %s", o.currency, m.currency)
    }
    return Money{m.amount + o.amount, m.currency}, nil
}

func (m Money) Equal(o Money) bool { return m.amount == o.amount && m.currency == o.currency }
func (m Money) Amount() int64      { return m.amount }
```

## Aggregates & roots

A cluster of entities/value objects treated as one consistency unit. Only the **root** is reachable from outside; inner entities are modified only through root methods. **One aggregate = one transaction boundary.**

```go
type Order struct {            // aggregate root
    id         string
    customerID string
    items      []LineItem      // inner entity, mutated only via Order methods
    status     Status
    events     []DomainEvent   // pending facts; persist integration messages with state
}

func (o *Order) Confirm(confirmedAt time.Time) error {
    if o.status != StatusPending {
        return errors.New("order: only pending orders can be confirmed")
    }
    o.status = StatusConfirmed
    o.record(OrderConfirmed{OrderID: o.id, At: confirmedAt})
    return nil
}

func (o *Order) PendingEvents() []DomainEvent {
    return slices.Clone(o.events)
}
func (o *Order) ClearPendingEvents() { o.events = nil } // only after durable commit
func (o *Order) record(e DomainEvent) { o.events = append(o.events, e) }
```

Treat one aggregate as the normal consistency boundary and reference other aggregates by ID. Do not split data that must obey one invariant merely to satisfy a slogan; conversely, do not grow aggregates to obtain accidental cross-domain transactions. Package boundaries help enforce root-only mutation.

## Repositories

Define the interface beside its consumer, often in the application package even when it uses domain types. An update callback can hide driver transactions, but only if the adapter also makes state and outbox writes atomic.

```go
// app/order_ports.go
type Repository interface {
    Add(ctx context.Context, o *Order) error
    GetByID(ctx context.Context, id string) (*Order, error)
    UpdateByID(ctx context.Context, id string, fn func(*Order) error) error
}
```
Implementation loads (with `SELECT ... FOR UPDATE`), calls `fn`, persists, commits — see `application-and-cqrs.md` and `adapters-http-and-persistence.md`. An in-memory implementation makes domain/app unit tests trivial.

## Domain services

Stateless business logic that doesn't fit one entity (spans aggregates / needs a domain decision). Lives in the domain; no infra imports. Distinct from an **application service**, which only orchestrates (calls repos, domain, manages tx) and contains no domain `if`-rules.

```go
type PricingPolicy struct{}
func (PricingPolicy) Discount(o *order.Order, loyalty int) money.Money {
    if loyalty > 1000 { return money.MustNew(500, money.USD) }
    return money.MustNew(0, money.USD)
}
```

## Factories

Centralize non-trivial aggregate construction (a function, not a type):

```go
func NewOrderFromCheckout(id, customerID string, cart []CartItem, catalog ProductCatalog) (*Order, error) {
    items := make([]LineItem, 0, len(cart))
    for _, ci := range cart {
        price, err := catalog.PriceOf(ci.ProductID)
        if err != nil { return nil, err }
        items = append(items, LineItem{productID: ci.ProductID, quantity: ci.Qty, unitPrice: price})
    }
    return NewOrder(id, customerID, items)
}
```
Simple entities need only their constructor.

## The anemic-model anti-pattern

Domain-named structs with only getters/setters, all logic in "service" functions taking the struct as input. "Incurs all the costs of a domain model without the benefits" (Fowler). Go tempts you here because procedural functions feel natural. Fix: private fields, behavior methods. Test each method name: would a business stakeholder recognize it? If it's `SetX`/`UpdateY(status)`, it's anemic.
