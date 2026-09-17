---
name: go-backend
description: Use when building or reviewing production Go services, APIs, workers, CLIs, or libraries.
---

# Go Backend — Senior Production Playbook

Build reliable Go systems with explicit ownership, bounded work, stable contracts, secure defaults, and proof from tests and tools. Start from the repository's architecture and operational constraints. Simple services stay simple; domain modeling, CQRS, outbox, sagas, and event sourcing must each solve a demonstrated problem.

Open only the matching file in `references/`. Verify version-sensitive language and standard-library details against `go.dev`/`pkg.go.dev`, and third-party APIs against their official docs. Never claim code is done or green without concrete command results.

## Execution workflow

1. **Inspect the system.** Read `go.mod`, `go.work`, local instructions, package boundaries, CI, deployment/config, migrations, API/event contracts, and nearby tests. Record the supported Go line and compatibility constraints.
2. **Define invariants and ownership.** Identify trust boundaries, transaction boundaries, goroutine owners, cancellation/deadlines, backpressure, retries/idempotency, ordering, and shutdown behavior.
3. **Select the least complex sound design.** Use plain packages and handlers for CRUD. Introduce aggregates, ports, CQRS, brokers, or workflows only when the domain, scale, failure model, or team boundary justifies them.
4. **Implement in the local style.** Keep interfaces small and consumer-owned, dependencies injected, `context.Context` request-scoped, and infrastructure outside domain logic. Avoid speculative abstractions.
5. **Test the behavior.** Add success, malformed-input, authorization, conflict, dependency-failure, cancellation, retry/duplicate, and regression cases as applicable. Use real infrastructure for SQL and broker semantics that fakes cannot prove.
6. **Run proportionate gates.** Start with affected packages, then the repository suite:

   ```bash
   gofmt -w <changed-go-files>
   go test ./...
   go test -race -count=1 ./...   # where the target supports the race detector
   go vet ./...
   govulncheck ./...
   golangci-lint run              # when configured and pinned by the repo
   ```

   Also run code generation, migration validation, contract checks, and a built-binary smoke test when touched. Review generated diffs; do not run broad fixers blindly.
7. **Report evidence.** State exact commands/results and anything skipped or blocked. A successful compile is not a health, readiness, migration, or integration test.

## Baseline

- At the 2026-08-27 source review, **Go 1.27.0** was current and **1.26.7** was the supported previous line. Re-check patch releases and respect the module's `go` directive and toolchain policy.
- Use modules/workspaces and a pinned toolchain policy. The `go` directive is the required language/toolchain floor; the `toolchain` directive suggests a newer toolchain for the main module.
- Prefer the standard library when it is sufficient: `net/http` routing, `log/slog`, `errors`, `slices`, `maps`, `iter`, `testing/synctest`, and container-aware runtime defaults.
- Pin developer tools with the module `tool` directive when the project supports Go 1.24+; keep CI tool versions reproducible.

## Non-negotiable engineering rules

1. **Validate and authorize at boundaries.** Limit request/message size before decode; reject unknown or trailing data where the contract requires it; parse into typed DTOs; authenticate and authorize before the use case; re-check domain invariants inside the domain.
2. **Model failures deliberately.** Wrap errors with useful `%w` context, classify with `errors.Is`/`As`, translate once at the transport/worker edge, and never log-and-return. Do not expose internal causes in public responses.
3. **Own every goroutine.** Every goroutine has a stop condition and a join path. Propagate context, bound fan-out and queues, define overload behavior, and never rely on fire-and-forget work.
4. **Keep context scoped.** Accept `context.Context` first on blocking/request work; do not store it in structs or replace a caller context with `Background`. Derive deadlines only when the callee needs a stricter bound.
5. **Make transactions and delivery honest.** Keep DB work atomic and short. Never claim a DB+broker dual write is atomic. Use an outbox when durable cross-system publication is required, and assume duplicates unless the full operation has a scoped exactly-once guarantee.
6. **Protect resources and secrets.** Reuse clients/transports/pools, close rows and bodies, parameterize SQL, cap memory, use `crypto/rand`, redact secrets and sensitive identifiers, and avoid insecure TLS bypasses.
7. **Observe without cardinality explosions.** Use `slog` with context; propagate traces; use stable route names and bounded labels; expose RED/USE signals; keep health checks cheap and readiness tied only to essential dependencies.
8. **Design shutdown as a protocol.** Mark unready, stop intake, cancel owned background work, drain within a deadline, then close brokers/exporters/DB. Make cleanup idempotent and report forced termination.
9. **Preserve compatibility.** Treat exported Go APIs, JSON/Protobuf, event schemas, database migrations, and operational config as contracts. Make additive changes by default and plan rollouts for breaking ones.
10. **Verify under failure.** Run the race detector, deterministic time tests, fuzz parsers, integration tests for persistence, and restart/duplicate tests for messaging where relevant. Measure before performance tuning.

## Architecture selection

- **Straightforward CRUD/API:** feature-oriented packages, thin transport, application logic, typed persistence adapter. No aggregate/event framework required.
- **Complex invariant-rich domain:** domain packages with validated entities/value objects and behavior; application handlers orchestrate; adapters perform I/O. Use package boundaries, not ceremony.
- **Durable cross-system effects:** local transaction + transactional outbox, lease-based relay, at-least-once consumer handling, stable versioned event envelope.
- **Complex reads:** direct SQL/view first; use CQRS projections only when read shape, scale, or ownership genuinely diverges.
- **Long-running cross-service workflow:** persisted process manager or workflow engine with explicit compensation and versioning. Do not emulate distributed transactions.

## Reference map

- **`language-and-toolchain.md`** — Go 1.27/1.26 features, modules/toolchains/tools, `go fix`, vulnerability/lint/build discipline, and compatibility.
- **`architecture-and-layout.md`** — package boundaries, conditional hexagonal layout, consumer-owned interfaces, dependency injection, boundary enforcement.
- **`domain-modeling.md`** — entities, value objects, aggregates, clocks/IDs, repositories, domain services, domain-event lifecycle.
- **`application-and-cqrs.md`** — handlers, transaction-capable ports, optimistic/pessimistic concurrency, CQRS and projections.
- **`events-and-messaging.md`** — event contracts, outbox leasing, duplicates/idempotency, ordering, retries/DLQ, broker choice, sagas, event sourcing.
- **`errors-and-validation.md`** — error taxonomy/mapping, panic policy, bounded decoding, validation and safe public responses.
- **`concurrency.md`** — ownership, cancellation, channel/lock choice, errgroup/WaitGroup.Go, bounded pipelines, leaks, race detector, synctest.
- **`observability-and-operations.md`** — slog/OTel, bounded-cardinality telemetry, health/readiness, shutdown sequencing, config, runtime/container behavior.
- **`testing.md`** — table/property/fuzz/concurrency/integration tests, testcontainers, benchmarks, coverage and CI gates.
- **`adapters-http-and-persistence.md`** — net/http routing, safe deadlines/body limits, outbound HTTP, pgx/sqlc transactions, SQL and transport security.

## Stop conditions

Stop and surface the decision before a public breaking change, irreversible migration, new production dependency, service split, delivery-semantics change, or material security/availability trade-off not authorized by the user. Otherwise, make reasonable local assumptions, implement, and verify.
