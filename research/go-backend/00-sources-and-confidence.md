# Go Backend Research — Sources & Confidence

Evidence base for the `../../skills/go-backend/` skill. Compiled May 2026 from three parallel research passes (language/toolchain, idiomatic+production practices, DDD+event-driven), each against authoritative sources and cross-checked.

## Method

- **Language/toolchain:** go.dev only (release notes, blog, pkg.go.dev, golang/go). The current Go version (1.26) is past the assistant's training cutoff, so every version fact was verified on go.dev.
- **Idiomatic/production:** Effective Go, Google Go Style Guide, Go Code Review Comments, Uber Go Style Guide, stdlib docs, OpenTelemetry Go. Opinion vs official is marked.
- **DDD/event-driven:** Three Dots Labs (Wild Workouts — the canonical Go DDD reference), Watermill, Martin Fowler, Microsoft Azure Architecture Center, microservices.io, enterprisecraftsmanship.com. Established patterns vs opinion are marked.

Plain web-search summaries that contradicted go.dev (e.g. claiming Go 1.26 was unreleased) were disregarded in favor of the primary sources.

## Files

| File | Topic |
|---|---|
| `01-go-1.26-and-toolchain.md` | Verified Go 1.26 / 1.25 / 1.24 facts, modules, tooling, deprecations |
| `02-idioms-production-ddd-event-driven.md` | Idiomatic/production practices + DDD + event-driven synthesis with citations |

The deep, distilled, prescriptive content lives in the skill's `references/` files (with inline citations). This archive is the verification record.

## Confidence summary

**High confidence (verified on go.dev / canonical sources):**
- Go 1.26.x current (1.26.0 2026-02-10; 1.26.3 2026-05-07); support window = latest two majors.
- Green Tea GC default; `new(expr)`; self-referential generics; `errors.AsType`; `slog.NewMultiHandler`; revamped `go fix`.
- 1.25: `testing/synctest` stable; container-aware GOMAXPROCS; `sync.WaitGroup.Go`; `http.CrossOriginProtection`.
- 1.24: `tool` directive; `os.Root`; `runtime.AddCleanup`; `omitzero`; `b.Loop`; `t.Context`.
- stdlib routing (1.22), iter/slices/maps (1.21–1.23), math/rand/v2 (1.22), errors Is/As/Join.
- Deprecations: ioutil, rand.Seed (no-op 1.24), SetFinalizer, PKCS#1 v1.5 / CFB crypto, ReverseProxy.Director (1.26).
- DDD/event-driven patterns: hexagonal layering, aggregate-per-transaction, repository-interface-in-domain, outbox, idempotent consumers, sagas, CQRS, anemic-model anti-pattern — all from canonical sources.

**Opinion (clearly grounded, not Go spec):**
- Channel buffer ≤ 1 (Uber); no DI frameworks by default (community + Google); `pgx`/`sqlc` over `database/sql` for Postgres (community consensus); NATS-simpler-than-Kafka under moderate volume; event sourcing is usually over-applied.

**Unverified (flagged in the references):**
- `encoding/json/v2` promotion status (experimental in 1.25; not confirmed default in 1.26).
- golangci-lint / testcontainers-go / caarlos0-env / Watermill exact current versions and config (third-party — verify before relying).
- Temporal production-adoption claims.

## Honesty note

No code was built or run during research — documentation analysis only. The skill instructs the agent to verify version-sensitive details against current docs, run `go test -race`/`vet`/`golangci-lint`/`govulncheck` before claiming correctness, and state exactly what was run.
