---
name: bun-elysia
description: Use when building or reviewing production Bun and Elysia services.
---

# Bun + Elysia — Senior Production Playbook

Build and review **production** Bun + Elysia services with one runtime-validated boundary model feeding handler types and OpenAPI. Open the matching `references/` file for detail. This skill composes with **`typescript`**, **`postgres`**, **`auth`**, and **`ecommerce`**. Verify version-sensitive behavior against the installed packages and primary documentation. A route works only after tests, type-checking, and an exercised request path succeed.

## Review baseline — verify installed packages

| Thing | Value |
|---|---|
| Bun | **1.3.x** (latest verified 1.3.14, May 2026) — runtime + bundler + package manager + test runner in one ~40 MB binary, on JavaScriptCore (not V8) |
| Server | `Bun.serve()` with a `routes` object and HTML imports; verify experimental HTTP/2 and HTTP/3 support against the pinned Bun release before production use |
| Bun DB built-ins | **`Bun.SQL`** (PostgreSQL/MySQL/SQLite), **`bun:sqlite`**, `redis` / `RedisClient` from `bun` — first-party, no driver dependency |
| Bun test | `bun test` (Jest-compatible) — `--parallel`, `--isolate`, `--shard`, `--changed` |
| Bun build | `bun build --compile` → a single self-contained executable |
| Bun crypto/sched/media | `Bun.password` (argon2id/bcrypt), `Bun.CryptoHasher`, `Bun.cron`, `Bun.Image` |
| Elysia | **1.4.x** — Bun-first, end-to-end type-safe web framework |
| Validation | **Elysia.t** (TypeBox): one schema = runtime validation + coercion + TS type (`.static`) + OpenAPI. Also **Standard Schema** (Zod / Valibot / ArkType / Effect Schema) usable per-route |
| Type-safe client | **Eden Treaty** (Treaty 2) — export the app `type`, consume with no codegen |
| OpenAPI | **`@elysia/openapi`** (replaces the deprecated `@elysia/swagger`) |
| Errors | `status(code, value)` helper (the former `error()`); `onError` narrows by `code` |
| Portability | Bun-native by default; runs on Node/Deno/Cloudflare/edge via adapters, or `.mount()` into other WinterCG apps |

## Non-negotiable rules

1. **Never break the method chain.** Elysia's type inference flows through `.use().get().post()`; `const app = new Elysia(); app.get(...)` loses the accumulated types. Keep one fluent chain per instance and compose instances with `.use()`.
2. **Validate every boundary with a schema.** `body`, `query`, `params`, `headers`, `cookie`, and `response` get an `Elysia.t` (default) or Standard-Schema definition. The schema is the **single source of truth** — never declare a separate `interface` and trust the raw value. Infer types with `typeof Model.static` / `UnwrapSchema`.
3. **`resolve` over `derive` for anything security-relevant.** `derive` runs **before** validation (untrusted input); `resolve` runs **after** (validated). Auth-derived properties (`userId`, `session`) belong in a `resolve` inside a `guard`, never in `derive`.
4. **Use feature plugins as transport boundaries; keep business logic independent of Elysia `Context`.** Destructure the request values a use case needs. Functions, objects, or classes are all valid service shapes when their lifecycle and dependency ownership are explicit.
5. **Name every reusable plugin** — `new Elysia({ name: '...' })` enables deduplication so it registers once as a singleton. An unnamed reused service re-runs its setup on every `.use()`.
6. **`status()`, not `throw new Error`, for HTTP outcomes.** Return `status(code, body)` and declare a per-status `response` schema; reserve `throw` for true exceptions and handle them in `onError` (narrow by `code`: `VALIDATION`, `NOT_FOUND`, ...). Type `catch`/error as `unknown` and narrow.
7. **Order of registration is load-bearing.** A hook/guard applies only to routes registered **after** it (except `onRequest`, which is global). Register `onError`, auth guards, and global hooks **before** the routes they must cover.
8. **Validate file uploads by magic number.** Use `t.File({ format })` / `t.Files()`, or the `fileType` util with Standard Schema — never trust the client-supplied `Content-Type` (security bypass).
9. **No `any`; explicit return types on services; no `enum`.** External data enters as the schema's inferred type, not `any`. Use `as const` + union over `enum`. Follow the `typescript` skill. **Comments: default none** — only a one-line WHY/invariant/workaround.
10. **Bun is the runtime and package manager.** `bun add` / `bun install` / `bun test` / `bun run`. Don't reach for Express/`node:http` idioms or `npm`/`pnpm`. Use Bun built-ins (`Bun.SQL`, `Bun.password`, `bun:sqlite`) before adding a dependency.
11. **Verify before claiming.** Run `bun test`, type-check (`tsc --noEmit` — Elysia is type-heavy and a runtime pass is not a type pass), and actually exercise the route (`app.handle(new Request(...))` or a live request); report what ran. If you didn't run it, say so.

## Operating defaults

- **Type-safe clients:** for an internal/monorepo consumer, export `export type App = typeof app` and use **Eden Treaty** (`treaty<App>(...)`) — no manual `fetch`, no codegen, errors and inputs fully typed.
- **Schema-first modeling:** define `t.Object` models in a `model.ts`, register named ones via `.model({...})` for OpenAPI naming + cached inference, and reuse them across routes and the response contract.
- **Auth:** a `macro` with `resolve` (the `isSignIn` pattern) gates routes declaratively — `.get('/me', handler, { isSignIn: true })`. Re-verify the session inside `resolve`, not in a proxy.
- **Errors:** expected HTTP/domain outcomes use `status()` with typed response schemas; unexpected exceptions reach a centralized `onError` that records structured diagnostics and returns a non-sensitive response.
- **Logging:** a structured logger (pino) wired via a plugin/decorator — never `console.log` in a production handler.
- **Config:** validate `process.env` with a schema at boot and fail fast (Bun auto-loads `.env`). Secrets from env/secret store, never hardcoded.
- **Persistence:** `Bun.SQL` (Postgres) or Drizzle/Prisma; always parameterized (tagged-template / bound params), never string-concatenated SQL. See the `postgres` skill.

## Avoid (anti-patterns)

| Anti-pattern | Do instead |
|---|---|
| Breaking the chain (`const a = new Elysia(); a.get(...)`) | One fluent chain per instance; compose via `.use()` |
| Separate `interface` + trusting `body`/`query` | One `Elysia.t`/Zod schema as source of truth, inferred type |
| `derive` for auth/user resolution | `resolve` (post-validation) inside a `guard`/`macro` |
| Unnamed reused plugin/service | `new Elysia({ name })` for dedup → singleton |
| `throw new Error()` for a 4xx | `status(code, body)` + per-status `response` schema |
| `Context`-coupled service | Feature plugin at the transport boundary + context-free use case |
| Trusting upload `Content-Type` | `t.File({ format })` / `fileType` magic-number check |
| `@elysia/swagger` | `@elysia/openapi` |
| Express/`bodyParser`/`node:http` idioms | Elysia built-in parser + lifecycle hooks + `Bun.serve` |
| Manual `fetch` to your own Elysia API | Eden Treaty client |
| Registering `onError`/guard after the route | Register it before the routes it must cover |
| Tokens in `localStorage` | `t.Cookie(..., { secure: true, httpOnly: true })` |
| `console.log` in handlers | Structured logger (pino) plugin |
| `enum` | `as const` object + union (see `typescript`) |

## Reference map (open the file that matches the task)

All files in `references/`, each self-contained with a table of contents.

- **`runtime-and-tooling.md`** — Bun 1.4 runtime facts, `Bun.serve`, protocol maturity, built-ins (`Bun.SQL`/`bun:sqlite`/`redis`/`Bun.password`/`Bun.cron`/`Bun.Image`), `bun install`/`test`/`build --compile`, `bunfig.toml`, tsconfig, env loading, Docker.
- **`routing-validation.md`** — routes, handler & `Context`, `set`/`status`, groups/prefix/`.mount()`, `Elysia.t` (TypeBox) vs Standard Schema (Zod), the six schema slots, query coercion/arrays, file validation, `guard` override vs standalone, reference models.
- **`lifecycle-and-plugins.md`** — the lifecycle order and each hook, local vs interceptor hooks, `derive` vs `resolve` (trust boundary), `macro`, plugins, **deduplication via `name`**, scope (`local`/`scoped`/`global`, `.as()`), encapsulation, `state`/`decorate`.
- **`architecture-and-eden.md`** — feature-plugin structure, context-free use cases, explicit dependency lifecycles, **Eden Treaty** end-to-end types and error handling, unit testing with `app.handle` and `bun:test`.
- **`production-security.md`** — failure mapping, auth (cookie/JWT/bearer, the `isSignIn` macro), official plugins (`@elysia/cors`/`jwt`/`bearer`/`openapi`/`opentelemetry`/`cron`/`static`), OpenAPI contract testing, OpenTelemetry, deployment and security defaults.

## When the answer isn't here

Validated baseline: Bun 1.4.0 and Elysia 1.4.29; Elysia 2 is beta. For exact APIs or version-sensitive behavior, verify the pinned release against Bun and Elysia primary documentation before changing production code. For the DB layer use `postgres`, for identity/sessions use `auth`, for strict TS patterns use `typescript`, and for commerce flows use `ecommerce`.
