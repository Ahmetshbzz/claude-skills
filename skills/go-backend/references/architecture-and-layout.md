# Architecture & Layout (Hexagonal / Ports & Adapters)

## Contents
- The dependency rule
- Layer responsibilities
- Package & directory structure
- Where interfaces live
- Constructor injection & the composition root
- Enforcing boundaries

## The dependency rule

Use inward dependencies when the service has enough domain complexity to benefit. A small CRUD service may use feature packages with transport/application/persistence files and no ceremonial domain layer.

```
ports/adapters (http, grpc, postgres, kafka)  →  app (use cases)  →  domain (pure)
                              ▲
                          cmd/ wires all of it (the composition root)
```

- **domain** imports no infrastructure (no `pgx`, `net/http`, broker SDKs). Keep pure business logic here when a real domain model exists.
- **app** imports domain; orchestrates use cases; no transport or DB specifics.
- **adapters/infrastructure** import domain (to implement its interfaces) and app; hold all I/O.
- **cmd** imports everything once, constructs concrete types, injects them.

This is what makes domain logic unit-testable with no database. It is not ceremony.

## Layer responsibilities

| Layer | Holds | Never holds |
|---|---|---|
| `domain` | entities, value objects, aggregates, domain events, domain services | repository/application ports, DB/HTTP/broker code, framework types |
| `app` | use-case/command/query handlers, transaction orchestration, event dispatch | domain rules (`if status == ...`), SQL |
| `adapters` | repository impls, HTTP handlers, broker pub/sub, external clients | business decisions |
| `cmd` | wiring, config load, lifecycle (start/shutdown) | logic of any kind |

## Package & directory structure

```
svc/
├── cmd/server/main.go          # <50 lines: load config, wire deps, run()
├── internal/
│   ├── <context>/              # one bounded context per top dir (orders, billing, ...)
│   │   ├── domain/
│   │   │   └── order/
│   │   │       ├── order.go         # aggregate root + entities
│   │   │       ├── value_objects.go
│   │   │       ├── events.go        # domain events
│   │   │       └── repository.go    # interface (consumer-side)
│   │   ├── app/
│   │   │   ├── command/             # write use cases
│   │   │   └── query/               # read use cases (if CQRS)
│   │   ├── adapters/
│   │   │   ├── order_postgres.go    # implements domain/order.Repository
│   │   │   └── event_publisher.go
│   │   └── ports/
│   │       ├── http.go
│   │       └── grpc.go
│   ├── shared/                 # only a deliberate shared kernel, never a dumping ground
│   └── platform/               # logger, config, otel, db pool (non-domain)
├── api/                        # OpenAPI / protobuf contracts
└── go.mod
```

- Package names are **lowercase, single-word, no underscores**. Never `util`, `common`, `helpers`, `model`, `shared`-as-dumping-ground.
- `internal/` prevents imports from outside the permitted parent tree. It does **not** stop sibling contexts inside that tree from importing one another.
- A modular monolith keeps each bounded context as a package cluster under `internal/<context>/`. Split into separate services/modules only for a real scaling, deployment, or team reason — not by default (avoid the distributed monolith).

## Where interfaces live

**Interfaces are defined by the consumer, not the implementor** (like `io.Writer` in `io`, not `os`). Put a repository port in the package that consumes it—often the application package, or the domain only when domain code itself needs that capability.

```go
// app (consumer) declares the minimal interface it needs
type UserRepository interface {
    FindByID(ctx context.Context, id uuid.UUID) (*User, error)
    Save(ctx context.Context, u *User) error
}
```
- **Accept interfaces, return structs.** Constructors return concrete types; callers define the narrow interface they consume.
- Keep interfaces small. Compile-time conformance check at the adapter:
```go
var _ app.UserRepository = (*postgres.UserRepo)(nil)
```

## Constructor injection & the composition root

No DI frameworks. Wire explicitly in `cmd/`:

```go
func run(ctx context.Context, cfg Config) error {
    pool := platform.NewDBPool(ctx, cfg.DB)
    defer pool.Close()

    orderRepo := postgres.NewOrderRepo(pool)
    outbox    := postgres.NewOutbox(pool)
    confirm   := command.NewConfirmOrderHandler(orderRepo, outbox)
    handler   := httpport.NewHandler(confirm, slog.Default())

    return serveHTTP(ctx, cfg.HTTP, handler)
}
```
A constructor with many unrelated arguments is a cohesion signal, not automatically a reason to add a DI framework. Prefer explicit wiring; adopt generated/runtime DI only when lifecycle and debugging trade-offs are justified.

## Enforcing boundaries

- `internal/` limits external consumers but does not isolate sibling contexts.
- In CI, validate the dependency rule with `go-cleanarch` (layers flow inward) or a custom `golang.org/x/tools/go/analysis` analyzer; `go-boundarycheck` for context isolation. (Third-party — verify current.)
- Smell test for any import: does the domain package import anything from `adapters`/`platform`? If yes, the dependency rule is broken.
