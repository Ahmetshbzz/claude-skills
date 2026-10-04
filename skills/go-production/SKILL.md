---
name: go-production
description: Use when building or reviewing Go services, CLIs, or libraries - project layout, error handling, slog, concurrency, generics, iterators, and testing.
---

# Go Production Practices

Reference for idiomatic Go: the standard library as of 2026 plus community consensus.

## When to use
- Starting a new Go service or CLI
- Moving existing code toward idiomatic Go
- Investigating a concurrency bug (goroutine leak, race condition)
- Setting up an HTTP server, database layer, or error handling
- Building a test setup (table-driven tests, testcontainers)

## Core principles
- The domain imports nothing — `internal/domain` is pure business logic
- Every I/O function takes `ctx context.Context` as its first argument
- Wrap errors; use sentinel errors or custom types
- No `fmt.Println` in production — use the standard library `slog`
- Structs containing a mutex always use pointer receivers

## References
- `references/overview.md` — project layout, stack choices, HTTP server, dependency injection
- `references/patterns.md` — error handling, slog, context, concurrency, generics, iterators, testing
- `references/examples.md` — code examples: worker pool, errgroup, HTTP server, testcontainers
- `references/sources-and-confidence.md` — primary sources, version verification, confidence levels
