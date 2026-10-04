# Clean Architecture + DDD — Patterns

## Value Object (VO)

No identity, equal by value, immutable, self-validating.

**Examples:** Money, Email, Address, DateRange, PhoneNumber, Coordinate, Percentage.

Rules:
- Validate in the constructor so an invalid VO cannot exist
- Equality is by value, not identity
- Immutable — no mutation methods; return a new VO instead

## Entity

Has identity and a lifecycle; equal by ID.

Rules:
- No setters — business methods instead
- `user.ChangeEmail(newEmail)` rather than `user.Email = newEmail`
- Invariants are enforced in the domain

## Aggregate

A set of entities and value objects that must change together. The aggregate root is the only entry point from the outside.

Rules:
- Nothing outside holds a reference to a non-root entity
- One aggregate is modified per transaction (the consistency boundary)
- Aggregates communicate through events (asynchronously), not direct references
- Keep them small — for performance and concurrency
- Accumulate domain events inside the aggregate and expose them through `PullEvents()`

## Repository

Persists aggregates and hides infrastructure detail from the domain.

Rules:
- One repository per aggregate: `UserRepo`, `OrderRepo` — `GenericRepo[T]` is an anti-pattern
- The interface lives in the domain layer, the implementation in infrastructure
- `FindByID`, `Save`, `Delete` — primitive operations
- Complex queries belong to a dedicated query handler on the CQRS read side

## Domain Service

Business logic that does not fit one entity and spans several aggregates or entities.

When to use: a business rule requires loading more than one aggregate.
When not to use: if the logic fits inside a single aggregate, put it there.

## CQRS

### Command (write side)
- Input DTO → domain methods → persist → publish events
- Business logic in the aggregate, orchestration in the use-case handler
- Returns an ID or void

### Query (read side)
- No domain model — a projection or read model instead
- Read-optimised, bypassing repositories, using joins
- Query the database directly (denormalised)
- May even be a different database (write to Postgres, read from Elasticsearch)

## Event-driven architecture

### Domain event
- Immutable, past tense (`OrderSubmitted`, `UserCreated`)
- Accumulated in an `events []DomainEvent` list inside the aggregate
- Collected from the aggregate with `PullEvents()`

### Outbox pattern (at-least-once delivery)

```sql
-- Same transaction: save the aggregate and the event
BEGIN;
INSERT INTO orders ... ;
INSERT INTO outbox (id, event_type, payload) VALUES (...);
COMMIT;

-- Separate worker: read the outbox, publish to the broker, then mark it
SELECT * FROM outbox WHERE published_at IS NULL LIMIT 100;
```

### Event sourcing (optional)

Persist events instead of state. The aggregate state is rebuilt by replaying them.

When: audit is mandatory (banking, healthcare), temporal queries, or fixing a bug by replaying.
When NOT: CRUD-heavy, the team is not ready, or the complexity does not amortise.

## Common traps

1. **Anemic domain model** — entities are getters and setters while the logic sits in services. Objects should have behaviour.
2. **Leaky repository** — filter overloads like `OrderRepo.FindByCustomerName()`. Keep repositories primitive: `FindByID`, `Save`.
3. **Oversized aggregate** — split it into another aggregate or bounded context.
4. **Transaction boundary confused with aggregate boundary** — use eventual consistency and a saga.
5. **DTO equals domain model** — API input and output must not leak the domain aggregate.
6. **Shared database between bounded contexts** — schema-level coupling. Each context owns its database.
7. **The framework captures the domain** — ORM annotations on a domain entity belong in a mapping layer instead.
