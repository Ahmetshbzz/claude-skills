# Lifecycle & Plugins

## Contents
- The lifecycle order
- Local vs interceptor hooks
- Order of registration
- derive vs resolve (trust boundary)
- Macro
- Plugins & deduplication (name)
- Scope: local / scoped / global
- Encapsulation
- state vs decorate

## The lifecycle order

A request flows through distinct stages; a hook intercepts one stage. In order:

`onRequest` → `onParse` → `onTransform` (+ `derive`) → **validation** → `onBeforeHandle` (+ `resolve`) → **handler** → `onAfterHandle` → `onMapResponse` → (`onError` on throw) → response sent → `onAfterResponse`.

| Hook | When | Use for |
|---|---|---|
| `onRequest` | first, before routing; `PreContext` only | rate limit, IP/region lock, CORS header, caching |
| `onParse` / `parser` | build `Context.body` | custom body parsers; `parse: 'none'` to skip (e.g. tRPC/oRPC) |
| `onTransform` | before validation | mutate context to conform to the schema |
| `derive` | before validation | append props from untrusted input |
| `onBeforeHandle` | after validation, before handler | auth/permission checks; return a value to short-circuit |
| `resolve` | after validation | append props from validated input |
| handler | main | business call |
| `onAfterHandle` | after handler | transform return into response, set headers |
| `onMapResponse` | after afterHandle | compression, map to Web `Response` |
| `onError` | any throw | error mapping, fail-safe, logging |
| `onAfterResponse` | after response sent | cleanup, analytics, timing |

## Local vs interceptor hooks

- **Local hook** — inline in a route's options, runs only for that route: `{ beforeHandle() {...} }`.
- **Interceptor hook** — `.onBeforeHandle(...)`, runs on every route of the current instance registered **after** it.

## Order of registration

A hook applies only to routes (and plugins) added **after** it — `onRequest` is the only exception (it's global). So a hook placed after a route or `.use()` will not cover them. Register `onError`, auth, and global hooks **first**.

```ts
const firstHook = () => undefined
const secondHook = () => undefined

new Elysia()
  .onBeforeHandle(firstHook)
  .get('/', () => 'hi')
  .onBeforeHandle(secondHook)
```

`firstHook` applies to `/`; `secondHook` does not apply retroactively to that route.

## derive vs resolve (trust boundary)

Both append per-request properties to context; the difference is **when** and therefore **how much you can trust the input**.

- `derive` runs **before validation** → can read raw `headers`/`query`/`body` but they're unvalidated. Use only for non-security extraction.
- `resolve` runs **after validation** → use for anything security-relevant (session lookup, `userId`). `resolve` isn't available as a local hook, so wrap it in a `guard`.

```ts
new Elysia()
  .guard({ cookie: t.Cookie({ session: t.String() }) }, (app) =>
    app.resolve(({ cookie: { session } }) => ({ userId: lookup(session.value) }))
       .get('/profile', ({ userId }) => profile(userId)))
```

`derive`/`transform` share one queue; `resolve`/`beforeHandle` share another — both run in registration order.

## Macro

A macro turns a reusable hook bundle into a declarative route flag. The canonical auth pattern uses `resolve` so the derived value is validated and typed:

```ts
const auth = new Elysia({ name: 'auth' })
  .macro({
    isSignIn: {
      resolve({ cookie: { session }, status }) {
        if (!session.value) return status(401, 'Unauthorized')
        return { session: session.value }
      },
    },
  })

new Elysia().use(auth)
  .get('/me', ({ session }) => session, { isSignIn: true })   // gated + typed
```

## Plugins & deduplication (name)

A plugin is just an Elysia instance you `.use()`. Give every reusable plugin a `name` (and optional `seed`): Elysia then **deduplicates** it — registers once as a singleton no matter how many modules `.use()` it. An **unnamed** plugin re-runs its setup (hooks, `derive`, `decorate`) on every `.use()`, which is both a perf and a correctness bug for request-dependent services.

```ts
const db = new Elysia({ name: 'db' }).decorate('db', createPool())   // singleton across the app
```

## Scope: local / scoped / global

By default a plugin's hooks/derives are **encapsulated** (local) — they don't leak to the parent. Change scope when a plugin must affect its consumer:

- `local` (default) — effects stay inside the plugin.
- `scoped` — effects apply one level up (to the direct consumer).
- `global` — effects apply everywhere.

Set per hook (`.onBeforeHandle({ as: 'scoped' }, fn)`) or promote the whole instance with `.as('scoped')` / `.as('global')`.

```ts
const logger = new Elysia({ name: 'logger' })
  .onAfterResponse(({ set }) => log.info({ status: set.status }))
  .as('scoped')   // so the app that uses it gets the logging
```

## Encapsulation

Encapsulation is what makes plugins safe to compose: a plugin's `state`/`decorate`/hooks don't pollute siblings unless you widen the scope. Lean on it — keep plugins local by default and widen deliberately.

## state vs decorate

- `decorate(key, value)` — attach a **constant/singleton** (db pool, config, logger) available on every context. Decorate **only request-independent or cheap request-dependent** props; overusing it couples code to Elysia.
- `state(key, value)` — mutable per-server store on `Context.store` (counters, caches).
- For **per-request** values, use `derive`/`resolve`, not `state`/`decorate` (those are set once at startup and shared across requests).
