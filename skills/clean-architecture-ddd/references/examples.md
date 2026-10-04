# Clean Architecture + DDD — Code Examples

## Go — value object (Money)

```go
type Money struct {
    amount   decimal.Decimal
    currency Currency
}

func NewMoney(amount decimal.Decimal, currency Currency) (Money, error) {
    if amount.IsNegative() {
        return Money{}, errors.New("amount cannot be negative")
    }
    if !currency.IsValid() {
        return Money{}, fmt.Errorf("invalid currency: %s", currency)
    }
    return Money{amount: amount, currency: currency}, nil
}

func (m Money) Add(other Money) (Money, error) {
    if m.currency != other.currency {
        return Money{}, errors.New("cannot add amounts in different currencies")
    }
    return Money{m.amount.Add(other.amount), m.currency}, nil
}
```

Unexported fields plus a validating constructor is what makes the invariant real — there is no way to build a negative `Money` from outside the package.

## Go — aggregate (Order)

```go
type Order struct {
    id       OrderID
    customer CustomerID
    lines    []OrderLine
    status   OrderStatus
    events   []DomainEvent
}

func (o *Order) AddLine(productID ProductID, quantity int, unitPrice Money) error {
    if o.status != OrderStatusDraft {
        return errors.New("cannot add a line to an order that is not a draft")
    }
    total := 0
    for _, l := range o.lines {
        total += l.quantity
    }
    if total+quantity > 100 {
        return errors.New("an order may hold at most 100 items")
    }
    o.lines = append(o.lines, OrderLine{productID, quantity, unitPrice})
    o.events = append(o.events, OrderLineAdded{OrderID: o.id, ProductID: productID})
    return nil
}

func (o *Order) PullEvents() []DomainEvent {
    events := o.events
    o.events = nil
    return events
}
```

Both invariants — status and item cap — are enforced inside the aggregate, so no caller can bypass them by writing to `lines` directly.

## Go — CQRS command handler

```go
type CreateOrderHandler struct {
    orderRepo   OrderRepository
    productRepo ProductRepository
}

func (h *CreateOrderHandler) Handle(ctx context.Context, cmd CreateOrderCommand) (OrderID, error) {
    order := NewOrder(NewOrderID(), cmd.CustomerID)
    for _, item := range cmd.Items {
        product, err := h.productRepo.FindByID(ctx, item.ProductID)
        if err != nil {
            return "", err
        }
        if err := order.AddLine(item.ProductID, item.Quantity, product.Price()); err != nil {
            return "", err
        }
    }
    if err := order.Submit(); err != nil {
        return "", err
    }
    if err := h.orderRepo.Save(ctx, order); err != nil {
        return "", err
    }
    return order.ID(), nil
}
```

## Go — CQRS query handler (read side)

```go
type GetOrderSummaryHandler struct {
    db *pgxpool.Pool  // queries the database directly, not through a repository
}

func (h *GetOrderSummaryHandler) Handle(ctx context.Context, q GetOrderSummaryQuery) (OrderSummary, error) {
    var s OrderSummary
    err := h.db.QueryRow(ctx, `
        SELECT o.id, c.name, COUNT(l.id), SUM(l.qty*l.price), o.status, o.created_at
        FROM orders o
        JOIN customers c ON c.id = o.customer_id
        LEFT JOIN order_lines l ON l.order_id = o.id
        WHERE o.id = $1
        GROUP BY o.id, c.name, o.status, o.created_at
    `, q.OrderID).Scan(&s.ID, &s.CustomerName, &s.ItemCount, &s.Total, &s.Status, &s.CreatedAt)
    return s, err
}
```

The read side bypasses the domain entirely. That is the point of CQRS: reads are shaped for the query, not constrained by the write model.

## TypeScript — value object (Money)

```typescript
class Money {
  private constructor(
    public readonly amount: Decimal,
    public readonly currency: Currency
  ) {}

  static create(amount: Decimal, currency: Currency): Money {
    if (amount.lt(0)) throw new DomainError("MONEY_NEGATIVE", "amount cannot be negative");
    return new Money(amount, currency);
  }

  add(other: Money): Money {
    if (this.currency !== other.currency) {
      throw new DomainError("CURRENCY_MISMATCH", "cannot add amounts in different currencies");
    }
    return new Money(this.amount.plus(other.amount), this.currency);
  }

  equals(other: Money): boolean {
    return this.amount.eq(other.amount) && this.currency === other.currency;
  }
}
```

A `private constructor` in TypeScript is the equivalent of an unexported field in Go — construction only through `create`, which validates.

## Go — repository interface and implementation

```go
// Domain layer - interface
type OrderRepository interface {
    FindByID(ctx context.Context, id OrderID) (*Order, error)
    Save(ctx context.Context, order *Order) error
}

// Infrastructure layer - implementation
type postgresOrderRepo struct {
    db *pgxpool.Pool
}

func (r *postgresOrderRepo) Save(ctx context.Context, order *Order) error {
    tx, err := r.db.Begin(ctx)
    if err != nil {
        return err
    }
    defer tx.Rollback(ctx)

    _, err = tx.Exec(ctx, `INSERT INTO orders ... ON CONFLICT (id) DO UPDATE ...`)
    if err != nil {
        return err
    }

    for _, event := range order.PullEvents() {
        if err := r.saveOutboxEvent(ctx, tx, event); err != nil {
            return err
        }
    }

    return tx.Commit(ctx)
}
```

The aggregate and its events are written in the **same transaction** — that is the outbox pattern, and it is what makes at-least-once delivery possible without a distributed commit.

## Event sourcing — the apply pattern

```go
type Order struct {
    id     OrderID
    state  OrderState
    events []Event
}

func (o *Order) Apply(event Event) {
    switch e := event.(type) {
    case OrderCreated:
        o.id = e.OrderID
        o.state = OrderStateDraft
    case OrderLineAdded:
        o.state.Lines = append(o.state.Lines, ...)
    case OrderSubmitted:
        o.state.Status = OrderStatusSubmitted
    }
}

func LoadOrder(ctx context.Context, store EventStore, id OrderID) (*Order, error) {
    events, err := store.Load(ctx, id)
    if err != nil {
        return nil, err
    }
    order := &Order{}
    for _, e := range events {
        order.Apply(e)
    }
    return order, nil
}
```

State is a fold over the event stream. The same `Apply` is used when rebuilding from history and when handling a new command, so the two can never diverge.
