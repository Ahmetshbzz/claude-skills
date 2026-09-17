# Bun Runtime & Tooling

## Contents
- Bun 1.4 at a glance
- Bun.serve (routes, HTML, protocol maturity)
- Built-in DB clients (Bun.SQL / bun:sqlite / redis)
- Bun.password, Bun.cron, Bun.Image, hashing
- Package manager (bun install)
- Test runner (bun test)
- Build & single-binary (bun build --compile)
- bunfig.toml, tsconfig, env
- Docker

## Bun 1.4 at a glance

One ~40 MB binary = runtime + bundler + package manager + test runner, on JavaScriptCore (not V8). Bun implements most of the Node API (`node:*`), Web Standard APIs (`fetch`, `Request`, `Response`, `URL`, `WebSocket`), and TypeScript/JSX with no build step. Prefer Bun built-ins and Web Standards over npm packages; reach for a dependency only when a built-in doesn't cover the case.

## Bun.serve (routes, HTML, protocol maturity)

`Bun.serve` is the native HTTP server Elysia sits on. You rarely call it directly with Elysia (`app.listen(3000)` does), but know the model:

```ts
const server = Bun.serve({
  port: 3000,
  routes: {                                   // 1.3 routes object (radix-matched)
    '/health': new Response('ok'),
    '/users/:id': { GET: (req) => Response.json({ id: req.params.id }) },
    '/app': homepage,                         // import index.html — bundled + HMR in dev
  },
  fetch(req) { return new Response('fallback') },
  error(err) { return new Response(err.message, { status: 500 }) },
})
```

HTTP/2 and HTTP/3 support are experimental in Bun 1.4. Pin the runtime, exercise the exact listener/client path in staging, and keep a rollback path before enabling either protocol in production. `Bun.serve` handles WebSocket upgrades natively; Elysia's `.ws()` builds on it.

## Built-in DB clients (Bun.SQL / bun:sqlite / redis)

First-party, no driver dependency. Always parameterized — tagged templates bind values, they don't concatenate.

```ts
import { SQL } from 'bun'
const config = parseConfig(Bun.env)
const sql = new SQL(config.databaseUrl)             // PostgreSQL/MySQL/SQLite depending on URL/options
const users = await sql`SELECT id, email FROM users WHERE id = ${id}`  // bound, injection-safe
await sql.begin(async (tx) => { await tx`INSERT ...`; await tx`UPDATE ...` })

import { Database } from 'bun:sqlite'
const db = new Database('app.db', { strict: true })
const row = db.query('SELECT * FROM t WHERE id = ?').get(id)

import { redis } from 'bun'                          // default Redis client
await redis.set('k', 'v'); await redis.get('k')
```

For a real schema/migrations/ORM layer use Drizzle or Prisma over Bun.SQL; see the `postgres` skill. Never build SQL by string concatenation.

## Bun.password, Bun.cron, Bun.Image, hashing

```ts
const hash = await Bun.password.hash(pw)             // argon2id by default (bcrypt opt-in)
const ok = await Bun.password.verify(pw, hash)       // constant-time

Bun.cron('0 * * * *', () => reconcile())             // in-process cron
// OS-level cron uses Bun.cron(path, schedule, title)
const sha = new Bun.CryptoHasher('sha256').update(data).digest('hex')
```

Use `crypto.randomUUID()` / `crypto.getRandomValues()` for tokens — never `Math.random()` for anything security-sensitive.

## Package manager (bun install)

`bun install` / `bun add <pkg>` / `bun add -d <pkg>` / `bun remove`. Lockfile is `bun.lock` (text). Verify the installed Bun linker's isolation and cache behavior rather than relying on an older release description. Use `bun pm ls`, `bun update`, and `bun outdated`; manage workspaces through the root `package.json` plus `bun install --filter`. This is the house package manager — do not mix package managers.

## Test runner (bun test)

Jest-compatible (`describe`/`it`/`expect`/`mock`/`spyOn`), zero config, runs `.ts` directly.

```ts
import { describe, it, expect } from 'bun:test'
```

Flags: `--parallel` (cross-file parallelism), `--isolate` (fresh global per file — VM-level transpile cache makes shared deps parse once), `--shard=1/4` (CI sharding), `--changed` (only files affected by git changes), `--coverage`, `--watch`. For Elysia, test by calling `app.handle(new Request(...))` (see `architecture-and-eden.md`).

## Build & single-binary (bun build --compile)

```bash
bun build ./src/index.ts --target bun --outdir dist          # bundle
bun build ./src/index.ts --compile --minify --outfile server # self-contained executable
```

`--compile` embeds the runtime + your code into one binary (great for Docker `FROM scratch`-style images and CLIs). `--target bun|node|browser`. Sourcemaps via `--sourcemap`.

## bunfig.toml, tsconfig, env

- `bunfig.toml` — runtime/test/install config (registry, test preload, telemetry off).
- `tsconfig.json` — keep `strict`, `noUncheckedIndexedAccess`, `exactOptionalPropertyTypes`. For Elysia inference: `"moduleResolution": "bundler"`, `"module": "ESNext"`, and **`"strict": true`** (Elysia's types depend on it; without `strictNullChecks` the cookie proxy types degrade). Elysia recommends TS `compilerOptions` strict on.
- Env — Bun auto-loads `.env`, `.env.local`, `.env.<NODE_ENV>`; read via `Bun.env` or `process.env`. Validate it with a schema at startup and fail fast; never commit secrets.

## Docker

Multi-stage with the official `oven/bun` image, or ship a `--compile` binary:

```dockerfile
FROM oven/bun:1.4.0 AS deps
WORKDIR /app
COPY package.json bun.lock ./
RUN bun install --frozen-lockfile --production
FROM oven/bun:1.4.0-slim
WORKDIR /app
COPY --from=deps /app/node_modules ./node_modules
COPY . .
ENV NODE_ENV=production
USER bun
EXPOSE 3000
CMD ["bun", "run", "src/index.ts"]
```

Pin an exact Bun patch or immutable image digest, run as the non-root `bun` user, and use `--frozen-lockfile` in CI. Choose source-runtime or compiled-binary deployment deliberately; validate native dependencies and CA certificates in the final image.
