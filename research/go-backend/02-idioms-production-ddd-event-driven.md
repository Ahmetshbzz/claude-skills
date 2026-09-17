# Idioms, Production Practices, DDD & Event-Driven — Synthesis

Condensed evidence archive. The skill's `references/` files hold the prescriptive form; this records what the practices are and where they come from.

## Sources

Idiomatic/production: [Effective Go](https://go.dev/doc/effective_go) · [Google Go Style Decisions](https://google.github.io/styleguide/go/decisions) · [Google Go Best Practices](https://google.github.io/styleguide/go/best-practices) · [Uber Go Style Guide](https://github.com/uber-go/guide/blob/master/style.md) · [blog/slog](https://go.dev/blog/slog) · [blog/context](https://go.dev/blog/context) · [database/sql-injection](https://go.dev/doc/database/sql-injection) · [security/best-practices](https://go.dev/doc/security/best-practices) · [OpenTelemetry Go](https://opentelemetry.io/docs/languages/go/) · [errgroup](https://pkg.go.dev/golang.org/x/sync/errgroup).

DDD/event-driven: [Three Dots Labs — DDD Lite](https://threedots.tech/post/ddd-lite-in-go-introduction/) · [Wild Workouts (DDD+CQRS+Clean Arch)](https://threedots.tech/post/ddd-cqrs-clean-architecture-combined/) · [Repository Pattern](https://threedots.tech/post/repository-pattern-in-go/) · [DB Transactions](https://threedots.tech/post/database-transactions-in-go/) · [Distributed Transactions](https://threedots.tech/post/distributed-transactions-in-go/) · [Anti-patterns](https://threedots.tech/post/common-anti-patterns-in-go-web-applications/) · [Watermill](https://watermill.io/) · [Outbox/Forwarder](https://watermill.io/advanced/forwarder/) · [Fowler: Bounded Context](https://martinfowler.com/bliki/BoundedContext.html) · [Fowler: Anemic Domain Model](https://martinfowler.com/bliki/AnemicDomainModel.html) · [Saga (microservices.io)](https://microservices.io/patterns/data/saga.html) · [Domain Events](https://enterprisecraftsmanship.com/posts/domain-events-simple-reliable-solution/) · [CQRS (Azure)](https://learn.microsoft.com/azure/architecture/patterns/cqrs) · [Event Sourcing complexity](https://antman-does-software.com/event-sourcing-on-a-complexity-budget) · [Exactly-once is a myth](https://bravenewgeek.com/you-cannot-have-exactly-once-delivery/).

## Idiomatic Go (production)

- **Errors:** wrap with `%w` + context (lowercase, no trailing punctuation); `Is`/`As`/`Join`/`AsType`; sentinel (`ErrX`) vs typed (`XError`); handle once (no log-and-return); the typed-nil interface trap; panic/`os.Exit` only in `main`, never in libraries; `recover` only in top-level middleware.
- **Context:** first parameter on every I/O function; never stored in structs; values only for request-scoped metadata via an unexported key type; `WithoutCancel`/`WithCancelCause`/`AfterFunc`.
- **Concurrency:** explicit goroutine ownership (no fire-and-forget); channels for transfer/signaling, mutexes for shared state; buffer ≤ 1 [Uber]; mutex-bearing structs use pointer receivers; typed atomics; `errgroup.SetLimit`; `sync.WaitGroup.Go` (1.25); `sync.OnceValue`/`OnceValues`; always `go test -race`; `testing/synctest` for time.
- **Logging:** `log/slog` only (no `fmt.Println`); `*Context` variants; `LogAttrs` on hot paths; `slog.Group`; `LogValuer` to redact secrets.
- **Config:** 12-factor env, parsed + validated at startup, fail fast; no magic constants; secrets cleared after read (`unset`) or from mounted files.
- **HTTP:** stdlib 1.22 routing; all four server timeouts (`ReadHeaderTimeout` guards Slowloris); graceful shutdown via `signal.NotifyContext` + `srv.Shutdown`; custom `http.Client` with timeout (never `DefaultClient`); validate external input at the boundary; Go 1.25 `CrossOriginProtection`.
- **Observability:** OpenTelemetry tracing+metrics; `otelhttp` wrapper; slog→OTel bridge for trace IDs; RED (Rate/Errors/Duration) + USE (Utilization/Saturation/Errors); `/healthz` + `/readyz` on an internal port.
- **Testing:** table-driven + subtests + `t.Parallel`; `t.Cleanup`/`t.TempDir`/`t.Context`; fakes over mocks; `testcontainers-go` (`postgres.Run`) for integration; `synctest` for time; fuzzing for parsers; `b.Loop()` benchmarks; >80% on business logic.
- **Hygiene:** consumer-side interfaces; accept interfaces, return structs; small interfaces; no `util`/`common`/global mutable state/`init()` I/O; `internal/` boundaries; constructor injection, no DI frameworks by default.
- **Linting/CI:** golangci-lint v2 (`staticcheck` covers gosimple/unused/stylecheck), `errcheck`, `errorlint`, `bodyclose`, `noctx`, `gosec`, `intrange`; plus `go vet`, `govulncheck`, `gofumpt`. Pin tool versions.
- **Security:** parameterized queries / `sqlc` (pgx extended protocol); `crypto/rand` for secrets; TLS ≥ 1.2; `os.Root` for untrusted paths; never log secrets.

**Opinion vs official:** buffer ≤ 1, no-DI-framework, `pgx`/`sqlc` preference, `gofumpt` are community/Google-style opinions; slog/synctest/WaitGroup.Go/GOMAXPROCS are official; 12-factor is canonical.

## DDD building blocks (Go-idiomatic)

- **Domain layer imports zero infra.** Repositories are interfaces in the domain.
- **Entities:** private fields, validated constructor, behavior methods in domain language. Avoid anemic models (Fowler).
- **Value objects:** immutable non-pointer structs, value receivers, validating constructor; `int64` money, not `float64`.
- **Aggregates:** one consistency unit; only the root is externally reachable; **one aggregate per transaction**; reference other aggregates by ID; collect events on the aggregate (`PopEvents()`).
- **Domain services** (stateless domain logic spanning aggregates) vs **application services** (orchestration only, no domain `if`-rules) [enterprisecraftsmanship].
- **Factories** for non-trivial construction.

## Architecture

Hexagonal/ports-and-adapters; dependency rule points inward (`domain` ← `app` ← `adapters`/`ports`, wired in `cmd`). Package layout per Wild Workouts; `internal/` enforces boundaries; CQRS applied per bounded context, not globally. Interfaces defined consumer-side.

## Application & transactions

Command handlers orchestrate (no domain logic). **One aggregate per transaction** via the `UpdateByID(ctx, id, fn)` pattern — transaction invisible to the app layer; Go doesn't need C#-style Unit of Work. Cross-aggregate atomic writes are a boundary smell — prefer events + eventual consistency.

## Events & messaging

- **Domain events** (in-domain facts) vs **integration events** (versioned cross-service contract); translate at the app/adapter layer.
- **Transactional outbox** is mandatory for cross-service events: write event rows in the business tx; a relay polls (`FOR UPDATE SKIP LOCKED`), publishes, marks processed only after broker ack. Outbox `id` = consumer dedup key. [Watermill Forwarder; packagemain]
- **At-least-once + idempotent consumers = effectively-once processing.** "Exactly-once delivery" is a myth (Two Generals / FLP). Dedup via processed-events table / upsert / Redis SETNX.
- **Brokers:** NATS JetStream (simple ops, server-side dedup), Kafka (scale, per-partition ordering — key by aggregate ID), Watermill (broker abstraction + router middleware). DLQ after N attempts (NATS: build your own `dlq.*`).
- **Eventual consistency** across aggregates/contexts; coordinate with **sagas** (choreography for simple linear flows; orchestration for >3 steps / non-trivial compensation; Temporal for complex long-running) and process managers. Don't use 2PC/XA.
- **Event sourcing:** justified for audit/compliance, temporal queries, many projections — but usually over-applied; real costs are schema evolution, snapshots, projection rebuilds, pervasive eventual consistency. Most services: domain events + outbox + projections.

## Anti-patterns (Go-specific temptations)

Anemic domain; one struct for domain+DB+DTO; business logic in handlers; DB-schema-first design; premature microservices (distributed monolith); cross-aggregate transactions; publishing before commit; global event bus in the domain; Java-style generic frameworks; DDD-everywhere on CRUD. [Three Dots Labs; Fowler]

## Pattern selection

| Complexity | Use |
|---|---|
| Simple CRUD | repository + handler, no domain ceremony |
| Business rules/invariants | entities, VOs, aggregates, `UpdateByID(fn)` |
| Multi-service fan-out | domain events + outbox + integration events |
| Different read/write scaling | CQRS + read model |
| Complex multi-step workflow | saga (orchestration >3 steps) |
| Audit + temporal queries | event sourcing (only if truly needed) |
