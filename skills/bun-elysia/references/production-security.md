# Production & Security

## Contents
- onError & custom error classes
- Error codes
- Auth: cookies, JWT, bearer
- The isSignIn macro (authorization)
- Official plugins
- OpenAPI
- OpenTelemetry & logging
- Deploy
- Security defaults

## onError & custom error classes

Register `onError` **before** the routes it must cover. Narrow by `code`, map to a response, log structured. Define domain errors as classes carrying a status so they map uniformly.

```ts
class DomainError extends Error {
  constructor(public status: number, public code: string, message: string) { super(message) }
}

new Elysia()
  .onError(({ code, error, status, set }) => {
    if (code === 'VALIDATION') return status(422, { code, message: error.all[0]?.message })
    if (code === 'NOT_FOUND') return status(404, { code, message: 'Not found' })
    if (error instanceof DomainError) return status(error.status, { code: error.code, message: error.message })
    log.error({ err: error }, 'unhandled')          // structured, not console.log
    return status(500, { code: 'INTERNAL', message: 'Internal error' })
  })
  .get('/x', () => { /* ... */ })
```

Prefer `status(code, body)` for expected/domain failures (with a typed `response`); reserve `throw` for true exceptions.

## Error codes

Built-in `code` values in `onError`: `NOT_FOUND`, `PARSE`, `VALIDATION`, `INTERNAL_SERVER_ERROR`, `INVALID_COOKIE_SIGNATURE`, `INVALID_FILE_TYPE`, `UNKNOWN`, or a numeric HTTP status. `VALIDATION` errors expose `error.all` (every failed field, with OpenAPI-style `path`) and `error.validator` (TypeBox `TypeCheck`).

## Auth: cookies, JWT, bearer

- **Sessions** → signed, `HttpOnly`, `Secure`, `SameSite` cookies. Sign cookies with a secret so tampering raises `INVALID_COOKIE_SIGNATURE`:

```ts
new Elysia({ cookie: { secrets: config.cookieSecret, sign: ['session'] } })
  .get('/me', ({ cookie: { session } }) => session.value, {
    cookie: t.Cookie({ session: t.Optional(t.String()) }, { httpOnly: true, secure: true, sameSite: 'lax' }),
  })
```

- **JWT** → `@elysia/jwt` decorates `jwt.sign` / `jwt.verify`:

```ts
import { jwt } from '@elysia/jwt'
new Elysia().use(jwt({ name: 'jwt', secret: config.jwtSecret }))
  .post('/login', async ({ jwt, cookie: { auth } }) => { auth.value = await jwt.sign({ sub: id }) })
```

- **Bearer** → `@elysia/bearer` extracts the `Authorization: Bearer` token (it only extracts — you still verify).

Never store tokens in `localStorage`; never log secrets/tokens. See the `auth` skill for OAuth/OIDC/passkeys/RBAC.

## The isSignIn macro (authorization)

Gate routes declaratively with a `macro` + `resolve` (post-validation, so trusted). Re-verify inside the macro — not in a proxy/middleware:

```ts
const authGuard = new Elysia({ name: 'authGuard' }).use(jwt(/* ... */))
  .macro({
    auth: {
      async resolve({ jwt, cookie: { auth }, status }) {
        const payload = await jwt.verify(auth.value)
        if (!payload) return status(401, 'Unauthorized')
        return { user: await loadUser(payload.sub) }
      },
    },
  })

new Elysia().use(authGuard)
  .get('/orders', ({ user }) => orders(user.id), { auth: true })
```

For role checks, accept macro params (`{ auth: { role: 'admin' } }`) and assert inside `resolve`.

## Official plugins

| Plugin | Purpose |
|---|---|
| `@elysia/openapi` | OpenAPI spec + Scalar UI (replaces `@elysia/swagger`) |
| `@elysia/cors` | CORS — set explicit origins, never `*` with credentials |
| `@elysia/jwt` | JWT sign/verify |
| `@elysia/bearer` | extract bearer token |
| `@elysia/cron` | scheduled jobs (or `Bun.cron`) |
| `@elysia/opentelemetry` | OTel traces/metrics |
| `@elysia/server-timing` | `Server-Timing` perf headers |
| `@elysia/static` | static file serving |
| `@elysia/html` | JSX/HTML responses |

Integrations exist for better-auth, Drizzle, Prisma, the AI SDK, and Next/Nuxt/Svelte/Astro/TanStack Start.

## OpenAPI

`@elysia/openapi` derives the mechanical spec shape from route schemas. That does not prove authorization, error semantics, compatibility, or examples are correct. Use named reference models and contract-test the emitted document plus representative requests.

```ts
import { openapi } from '@elysia/openapi'
new Elysia().use(openapi({ documentation: { info: { title: 'API', version: '1.0.0' } } }))
  .get('/users', list, { detail: { tags: ['users'], summary: 'List users' } })
```

## OpenTelemetry & logging

`@elysia/opentelemetry` wires traces/metrics; correlate logs with the trace id. Use a structured logger (pino) via a decorator/plugin and never `console.log` in handlers. Log a request summary in `onAfterResponse` (method, path, status, duration) without leaking PII/secrets.

## Deploy

- Exact-patch or digest-pinned Bun image, or a verified `bun build --compile` binary (see `runtime-and-tooling.md`).
- `NODE_ENV=production`, run as non-root, set `app.listen({ port, hostname: '0.0.0.0' })` in containers.
- Health/readiness routes; stop admission, wait for bounded in-flight work, flush telemetry, and `await server.stop()` on `SIGTERM`.
- Behind a reverse proxy/load balancer; terminate TLS there or via Bun's TLS options.

## Security defaults

- Validate **every** boundary with a schema; coerce + constrain (`minLength`, `format`, ranges). Untrusted input is the inferred type, never `any`.
- File uploads: magic-number check (`t.File({ format })` / `fileType`) — never trust `Content-Type`.
- Cookies: `HttpOnly` + `Secure` + `SameSite`, signed with a secret; tokens out of `localStorage`.
- CORS: explicit origin allow-list; no wildcard with credentials.
- Rate limit / IP lock in `onRequest` (returns short-circuit the lifecycle).
- Secrets from a secret store or environment, validated into a typed config at boot; never hardcoded or logged.
- SQL only parameterized (`Bun.SQL` tagged templates / Drizzle / Prisma) — never concatenated.
- `crypto`-grade randomness for tokens; `Bun.password` (argon2id) for passwords.
- Don't return raw DB rows — return only the fields the `response` schema declares.
