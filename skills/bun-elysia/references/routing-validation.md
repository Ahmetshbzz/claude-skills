# Routing & Validation

## Contents
- Routes & the method chain
- Handler & Context
- set & status
- Group, prefix, mount
- Elysia.t (TypeBox) vs Standard Schema
- The six schema slots
- Query coercion & arrays
- File validation (magic number)
- Guard: override vs standalone
- Reference models

## Routes & the method chain

Define routes by chaining off one instance. The chain is what carries type inference — don't split it.

```ts
import { Elysia, t } from 'elysia'

const app = new Elysia()
  .get('/', () => 'hi')
  .get('/id/:id', ({ params: { id } }) => id, { params: t.Object({ id: t.Number() }) })
  .post('/users', ({ body }) => create(body), { body: UserDTO })
  .listen(3000)

export type App = typeof app   // for Eden Treaty
```

`params` types are auto-inferred from the path (`:id` → string) unless you provide a schema to coerce/constrain.

## Handler & Context

The handler's single argument is the **Context** — destructure exactly what you need: `body`, `query`, `params`, `headers`, `cookie`, `set`, `status`, `request`, `store`, plus anything from `decorate`/`derive`/`resolve`. Return any value and Elysia serializes it (object → JSON, string → text/plain); return a `Response` for full control. Never type a parameter as `Context` and pass it around — that couples your code to Elysia and breaks inference.

## set & status

```ts
.get('/x', ({ set, status }) => {
  set.headers['x-custom'] = '1'
  set.status = 201                          // imperative status
  if (bad) return status(400, { error: 'bad input' })   // preferred: typed per-status return
  return data
})
```

`status(code, value)` is the canonical way to return a non-200 with a body (it replaced the old `error()` helper). Pair it with a per-status `response` schema so the type and OpenAPI stay correct.

## Group, prefix, mount

```ts
new Elysia({ prefix: '/v1' })               // every route below gets /v1
  .group('/admin', (app) => app.get('/stats', stats))   // /v1/admin/stats
  .group('/users', { beforeHandle: requireAuth }, (app) => app.get('/', list))
  .mount('/legacy', otherWinterCGApp.fetch) // mount any Web-Standard fetch handler
```

## Elysia.t (TypeBox) vs Standard Schema

**Default: `Elysia.t`** (TypeBox). One schema gives runtime validation + coercion + the TS type (`typeof Schema.static`) + the OpenAPI definition — a true single source of truth, tuned by Elysia for server validation.

```ts
import { Elysia, t, type UnwrapSchema } from 'elysia'
export const UserDTO = t.Object({ name: t.String({ minLength: 1 }), age: t.Number() })
export type UserDTO = typeof UserDTO.static          // or UnwrapSchema<typeof UserDTO>
```

**Standard Schema** is also supported per-route — drop in Zod / Valibot / ArkType / Effect Schema directly, and you can mix validators in one handler:

```ts
import { z } from 'zod'
new Elysia().get('/id/:id', ({ params }) => params.id, {
  params: z.object({ id: z.coerce.number() }),
})
```

Use `Elysia.t` for tightest integration and OpenAPI; use Standard Schema when you already share Zod schemas with the frontend (per the `typescript` skill).

## The six schema slots

Provide as the route's third argument: `body`, `query`, `params`, `headers`, `cookie`, `response`. A failed slot → automatic `422` `VALIDATION` error (customize in `onError`). Notes:
- `headers` and `cookie` default `additionalProperties: true`; header keys are lower-cased — validate with lower-case names.
- `response` can be **per status**: `response: { 200: OkDTO, 400: ErrDTO }` — enforces the contract and documents it.
- Body parsing is skipped for GET/HEAD per HTTP spec.

```ts
.post('/login', ({ body, cookie: { session } }) => { session.value = token; return user }, {
  body: t.Object({ email: t.String({ format: 'email' }), password: t.String() }),
  cookie: t.Cookie({ session: t.Optional(t.String()) }, { secure: true, httpOnly: true, sameSite: 'lax' }),
  response: { 200: UserDTO, 400: t.Object({ error: t.String() }) },
})
```

## Query coercion & arrays

All query values arrive as strings; Elysia **coerces** them to the schema type (`t.Number()` → number). Arrays must be declared (`t.Array(t.String())`) — then `?name=a,b` (nuqs comma form) or repeated `?name=a&name=b` (HTML form) both parse to an array.

## File validation (magic number)

Never trust the client `Content-Type`. With `Elysia.t`:

```ts
body: t.Object({ avatar: t.File({ format: 'image/*', maxSize: '2m' }), gallery: t.Files() })
```

`t.File` makes Elysia assume `multipart/form-data` and validates by magic number. With Standard Schema, use the exported `fileType` util in a `refine` — most validators only check the (spoofable) content-type, which is a security hole:

```ts
import { fileType } from 'elysia'
body: z.object({ file: z.file().refine((f) => fileType(f, 'image/jpeg')) })
```

## Guard: override vs standalone

`guard` applies a schema and/or hooks to every route after it. When schemas collide:
- **`override` (default)** — the inner/later schema replaces the outer.
- **`standalone`** — both run independently and both must pass.

```ts
new Elysia()
  .guard({ schema: 'standalone', response: t.Object({ requestId: t.String() }) })
  .guard({ headers: t.Object({ authorization: t.TemplateLiteral('Bearer ${string}') }) }, (app) =>
    app.get('/me', ({ headers }) => headers.authorization))
```

Local (per-route) schema beats global; among globals, the latest wins.

## Reference models

Name models with `.model()` to get auto-completion, OpenAPI naming, and **cached inference** (faster type-checking). Package a model set as a plugin and `.use()` it.

```ts
export const authModel = new Elysia().model({
  'auth.sign': t.Object({ username: t.String(), password: t.String() }),
})

new Elysia().use(authModel)
  .post('/sign-in', ({ body }) => body, { body: 'auth.sign', response: 'auth.sign' })
```

Use a namespace prefix (`auth.sign`, `user.create`) to avoid duplicate-name errors.
