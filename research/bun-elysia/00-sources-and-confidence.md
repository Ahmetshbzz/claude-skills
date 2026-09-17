# Bun + Elysia Research — Sources & Confidence

Evidence base for `../../skills/bun-elysia/`. Researched May 2026 against official sources only.

## Method

Verified against bun.com (blog/release-notes/docs), elysiajs.com (essential + patterns + eden docs, including the LLM-optimized `.md` pages), npmjs.com, and github.com/elysiajs + oven-sh/bun. Bun 1.3 and Elysia 1.4 are past the assistant's training cutoff, so all version facts and API shapes were confirmed on official sources rather than recall.

## Confidence summary

**High confidence (verified):**
- Bun **1.3.x** current (1.3.13 confirmed locally + 1.3.13 release notes May 13 2026; newer 1.3.x with `Bun.Image`, HTTP/3, experimental HTTP/2-3 `fetch` client also announced May 2026). One binary = runtime + bundler + package manager + test runner, on JavaScriptCore.
- Bun built-ins: `Bun.SQL` (Postgres), `bun:sqlite`, `Bun.redis`, `Bun.password`, `Bun.cron`, `Bun.CryptoHasher`; `bun test --parallel/--isolate/--shard/--changed`; `bun build --compile`; `bun.lock` text lockfile; isolated linker global store.
- Elysia **1.4.28** (npm, published ~Mar 2026; weekly downloads ~466k). End-to-end type safety is the core value.
- Validation: `Elysia.t` (TypeBox) = single source of truth (runtime + coercion + `.static` type + OpenAPI). **Standard Schema** support (Zod/Valibot/ArkType/Effect Schema/Yup/Joi) usable per-route and mixable. Six slots: body/query/params/headers/cookie/response; per-status `response`; query coercion + array parsing (nuqs comma + HTML repeated). `t.File`/`t.Files` + `fileType` magic-number validation.
- Lifecycle order: onRequest → onParse → onTransform(+derive) → validation → onBeforeHandle(+resolve) → handler → onAfterHandle → onMapResponse → onError → onAfterResponse. Hooks apply only to routes registered after them (onRequest is global).
- `derive` runs before validation (untrusted), `resolve` after (trusted) — docs explicitly recommend `resolve` for security-relevant props; `resolve` only via `guard`.
- `guard` schema types: `override` (default) vs `standalone`. Reference models via `.model()` (naming + cached inference). `status(code, value)` is the error helper (formerly `error()`).
- Plugin **deduplication via `name`** (singleton); scope `local`/`scoped`/`global` + `.as()`; encapsulation by default. `decorate` (constant) vs `state` (mutable store) vs `derive`/`resolve` (per-request).
- Best practice (official): feature-folder (controller/service/model), "1 Elysia instance = 1 controller", non-request service as `abstract class`+`static`, request-dependent service as a named Elysia instance with `macro`/`resolve`, decorate only request-dependent props, models as `Elysia.t` not interfaces/classes.
- Eden Treaty (Treaty 2): typed client from `typeof app`, no codegen; `{ data, error }` with `error` discriminated by status.
- OpenAPI plugin is `@elysiajs/openapi` (replaces `@elysiajs/swagger`). Error codes: NOT_FOUND, PARSE, VALIDATION, INTERNAL_SERVER_ERROR, INVALID_COOKIE_SIGNATURE, INVALID_FILE_TYPE, UNKNOWN, number.
- Testing via `app.handle(new Request(...))` + `bun:test`.

**Opinion (grounded, house rules):**
- Default to `Elysia.t`; switch to Standard Schema (Zod) when sharing schemas with the frontend.
- `status()` for expected failures over `throw`; custom error classes for domain errors mapped in one `onError`.
- Eden Treaty for all first-party clients over hand-written `fetch`.
- Bun built-ins before dependencies; pino for structured logging.

**Unverified / watch:**
- Exact current Bun patch and the latest Elysia 1.4.x patch — verify before pinning.
- HTTP/3 (QUIC) and the HTTP/2-3 `fetch()` client are flagged experimental by Bun — confirm stability before production use.
- Exact current minor versions of `@elysiajs/*` plugins and Eden — verify against npm/docs.
- Some lifecycle context fields shift between minors (e.g. `response`/`responseValue` naming in afterHandle/mapResponse) — confirm on the version in use.

## Key sources

- [Elysia docs](https://elysiajs.com) · [Best Practice](https://elysiajs.com/essential/best-practice.html) · [Validation](https://elysiajs.com/essential/validation.html) · [Life Cycle](https://elysiajs.com/essential/life-cycle.html) · [Plugin/scope](https://elysiajs.com/essential/plugin.html) · [Eden Treaty](https://elysiajs.com/eden/treaty/overview.html)
- [elysia on npm](https://www.npmjs.com/package/elysia) (1.4.28) · [github.com/elysiajs/elysia](https://github.com/elysiajs/elysia)
- [Bun blog / release notes](https://bun.com/blog) · [Bun v1.3.13](https://bun.com/blog/release-notes/bun-v1.3.13) · [Bun docs](https://bun.com/docs) · [github.com/oven-sh/bun](https://github.com/oven-sh/bun)
- [TypeBox](https://github.com/sinclairzx81/typebox) · [Standard Schema](https://github.com/standard-schema/standard-schema)

## Honesty note

No code was compiled or run during research (Bun 1.3.13 was confirmed installed locally via `bun --version`, but no Elysia app was built or executed). The skill instructs the agent to run `bun test`, type-check (`tsc --noEmit`), and exercise the route (`app.handle`) and report actual output before claiming success, and to verify version-sensitive Bun/Elysia details against official docs.
