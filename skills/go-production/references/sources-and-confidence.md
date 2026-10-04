# Sources and confidence

Last primary-source review: 2026-09-19. Read the language version from the module file and the toolchain, not from this document.

## Primary sources

- [Effective Go](https://go.dev/doc/effective_go) — the baseline for idiomatic code.
- [Structured logging with slog](https://go.dev/blog/slog) — the standard library logging design and its trade-offs.
- [Generics tutorial](https://go.dev/doc/tutorial/generics) — type parameters and constraints.
- [testing package](https://pkg.go.dev/testing) — test and benchmark structure; the reference behind table-driven guidance.
- [Go module reference](https://go.dev/ref/mod) — version selection and the lockfile equivalent.

## Confidence

- **High** — the code compiles, `go vet` is clean, and tests (with the race detector where concurrency is involved) pass.
- **Medium** — compiles and is idiomatic but has no test covering the behaviour, or the behaviour was reasoned about rather than run.
- **Low** — a claim about performance, allocation, or scheduling made without a benchmark profile (`go test -bench`, pprof).

## Reverification triggers

A Go toolchain upgrade, a change in the module's minimum version, and any new dependency in a hot path. Re-run `go vet`, the race detector, and the benchmarks rather than assuming they still hold.
