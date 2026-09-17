# Architecture & Eden Treaty

## Contents
- Feature-folder structure
- Feature plugins and transport boundaries
- Services (non-request vs request-dependent)
- Decouple from Context
- Models
- Eden Treaty (end-to-end types)
- Eden error handling
- Unit testing

## Feature-folder structure

Elysia is pattern-agnostic, but the recommended default is feature-based, each feature owning its controller, service, and model:

```
src/
  modules/
    auth/   index.ts (controller)  service.ts  model.ts
    user/   index.ts (controller)  service.ts  model.ts
  plugins/  db.ts  logger.ts  auth.ts (macro)
  utils/
  index.ts  (compose modules + listen)
```

The root composes feature controllers: `new Elysia().use(auth).use(user).listen(3000)`.

## Feature plugins and transport boundaries

Define related routes on a named feature plugin so Elysia can infer `Context` locally. This is a useful default, not a universal one-instance-per-controller constraint. Split or combine plugins according to ownership, lifecycle, policy, and type-inference boundaries.

```ts
// auth/index.ts  — controller: routing, validation, cookies only
import { Elysia } from 'elysia'
import { Auth } from './service'
import { AuthModel } from './model'

export const auth = new Elysia({ prefix: '/auth', name: 'auth' })
  .post('/sign-in', async ({ body, cookie: { session } }) => {
    const res = await Auth.signIn(body)
    session.value = res.token
    return res
  }, { body: AuthModel.signInBody, response: { 200: AuthModel.signInResponse, 400: AuthModel.signInInvalid } })
```

Do **not** write a `Controller` class whose methods take `Context` — Elysia's `Context` is highly dynamic and you lose type integrity.

## Services (non-request vs request-dependent)

- **Non-request service** → `abstract class` with `static` methods (no instance allocation), fully decoupled from Elysia. Pure business logic, easy to test/reuse:

```ts
// auth/service.ts
import { status } from 'elysia'
import type { AuthModel } from './model'

export abstract class Auth {
  static async signIn({ username, password }: AuthModel['signInBody']): Promise<{ username: string; token: string }> {
    const user = await getUser(username)
    if (!user || !(await Bun.password.verify(password, user.password)))
      throw status(400, 'Invalid username or password' satisfies AuthModel['signInInvalid'])
    return { username, token: await issueToken(user.id) }
  }
}
```

- **Request-dependent service** (needs `Context`) → a **named** Elysia instance with a `macro`/`resolve`, so it's deduped to a singleton and stays type-safe (see `lifecycle-and-plugins.md`).

## Decouple from Context

Never pass the whole `Context` to a service. Destructure the primitives you need and pass those — keeps services framework-agnostic and testable.

## Models

A model is `Elysia.t` validation — the single source of truth. Don't declare a parallel `interface` or a class instance as a model. Derive the TS type from the schema:

```ts
// auth/model.ts
import { t, type UnwrapSchema } from 'elysia'
export const AuthModel = {
  signInBody: t.Object({ username: t.String(), password: t.String() }),
  signInResponse: t.Object({ username: t.String(), token: t.String() }),
  signInInvalid: t.Literal('Invalid username or password'),
} as const
export type AuthModel = { [K in keyof typeof AuthModel]: UnwrapSchema<typeof AuthModel[K]> }
```

For OpenAPI naming + cached inference, register named reference models with `.model()` (see `routing-validation.md`).

## Eden Treaty (end-to-end types)

Eden Treaty gives a fully typed client from the server `type` — **no codegen, no schema duplication**. Export the app type, consume it like a typed object tree.

```ts
// server
export type App = typeof app

// client (same monorepo / published types)
import { treaty } from '@elysia/eden'
import type { App } from '../server'

const api = treaty<App>('localhost:3000')
const { data, error, status } = await api.users({ id: 1 }).get()   // path params as calls
const created = await api.users.post({ name: 'Ada' })              // body typed from schema
```

`data` is typed from the route's success `response`; `error` is a discriminated union over the per-status error schemas — narrow on `error.status` / `error.value`. Use Treaty for any first-party consumer (web app, mobile, another service) instead of hand-written `fetch`.

## Eden error handling

```ts
const { data, error } = await api.users.post({ name: '' })
if (error) {
  switch (error.status) {
    case 400: return error.value.error      // typed from the 400 schema
    case 422: return 'validation failed'
    default:  throw error.value
  }
}
use(data)                                   // narrowed to success type
```

## Unit testing

Elysia needs no running server — call `app.handle(new Request(...))` to exercise the full lifecycle, or use Eden Treaty against the in-memory app.

```ts
import { describe, it, expect } from 'bun:test'
import { auth } from '../src/modules/auth'

describe('auth', () => {
  it('rejects bad credentials', async () => {
    const res = await auth.handle(
      new Request('http://localhost/auth/sign-in', {
        method: 'POST',
        headers: { 'content-type': 'application/json' },
        body: JSON.stringify({ username: 'x', password: 'wrong' }),
      }),
    )
    expect(res.status).toBe(400)
  })
})
```

Run with `bun test` (`--isolate` for clean globals, `--coverage` for coverage). Mock external deps, but test the route through `handle` so validation and hooks run.
