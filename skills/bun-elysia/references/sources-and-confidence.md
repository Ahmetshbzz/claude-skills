# Sources and confidence

Last primary-source review: 2026-08-27. Bun 1.4.0 and Elysia 1.4.29 stable were current at review time; Elysia 2 was beta. Verify installed versions and lockfile before using APIs.

## Primary sources

- [Bun release blog](https://bun.com/blog) — release status and migration notes.
- [Bun HTTP server](https://bun.com/docs/runtime/http/server) — server limits, lifecycle, shutdown, and protocol status.
- [Bun package manager](https://bun.com/docs/pm) — lockfile, audit, and install behavior.
- [Bun SQL](https://bun.com/docs/api/sql) — database APIs and transactions.
- [Elysia blog](https://elysiajs.com/blog) and [Elysia releases](https://github.com/elysiajs/elysia/releases) — stable/beta status.
- [Elysia lifecycle](https://elysiajs.com/essential/life-cycle) — hook order and scoping.
- [Elysia validation](https://elysiajs.com/essential/validation) — schema and response validation.
- [Elysia error handling](https://elysiajs.com/essential/handler#error-handling) — framework error boundary.

## Confidence

- High: behavior reproduced with installed Bun/Elysia and locked dependencies.
- Medium: official docs not yet tested with selected plugins, proxy, database, or deployment runtime.
- Low: performance, HTTP protocol completeness, or framework architecture claims without target tests.
- Reverify on Bun/Elysia release, plugin graph, native addon, database driver, proxy, and container change.
