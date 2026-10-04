# TypeScript Strict — tsconfig and Stack

## tsconfig.json (non-negotiable)

```jsonc
{
  "compilerOptions": {
    "target": "ES2023",
    "module": "ESNext",
    "moduleResolution": "Bundler",
    "lib": ["ES2023", "DOM"],

    "strict": true,
    "noImplicitAny": true,
    "strictNullChecks": true,
    "strictFunctionTypes": true,
    "strictBindCallApply": true,
    "strictPropertyInitialization": true,
    "noImplicitThis": true,
    "alwaysStrict": true,

    "noUncheckedIndexedAccess": true,
    "noImplicitOverride": true,
    "noPropertyAccessFromIndexSignature": true,
    "noFallthroughCasesInSwitch": true,
    "noUnusedLocals": true,
    "noUnusedParameters": true,
    "exactOptionalPropertyTypes": true,

    "forceConsistentCasingInFileNames": true,
    "skipLibCheck": true,
    "esModuleInterop": true,
    "isolatedModules": true,
    "verbatimModuleSyntax": true
  }
}
```

`noUncheckedIndexedAccess: true` is the important one — `arr[0]` becomes `T | undefined`.

## Bun setup

```bash
bun init
bun add zod
bun add -D typescript @types/bun

bun run src/index.ts  # runs directly, no transpile step
bun test
bun run tsc --noEmit
bunx biome check --write .
```

## Bun features that differ from Node

- **Native TypeScript** — no transpile step, it runs directly
- **bun:sqlite** — a built-in SQLite driver
- **Bun.serve** — a fast HTTP server with built-in routing
- **bun test** — Jest-compatible test runner
- **bun:ffi** — calling into C libraries
- **workspaces** — monorepos are first-class

```ts
Bun.serve({
  port: 3000,
  routes: {
    "/api/users/:id": {
      GET: async (req) => Response.json(await getUser(req.params.id)),
    },
  },
  error(err) {
    return Response.json({ error: err.message }, { status: 500 });
  },
});
```

## Recommended stack

| Area | Tool |
|---|---|
| Runtime | Bun 1.3+ |
| Validation | `zod` v4, alternatively `valibot` |
| HTTP | `hono` (Bun-native), alternatively `fastify` |
| ORM | `drizzle-orm` (type-first), alternatively `prisma` |
| Testing | `vitest` or `bun test` |
| Lint and format | `biome` (one tool) |
| Monorepo | `turborepo`, `bun workspaces` |
| Dates | `date-fns`, or the standard `Temporal` |

## Common traps

1. **`as` casts** — they fool the compiler, not the runtime. A chain like `as any` then `as User` produces runtime errors.
2. **`// @ts-ignore`** — use `@ts-expect-error` instead, so the compiler warns you once the underlying error is fixed.
3. **`enum`** — use a string literal union: `type Color = "red" | "blue"`. It tree-shakes and leaves no runtime footprint.
4. **Non-null assertion (`!.`)** — never. It is a lie about type safety.
5. **Implicit `any` from a third-party package** — write minimal typings with `declare module "untyped-lib"`.
6. **Missing `readonly`** — API responses, configuration, and domain value objects should be `readonly`.
7. **`strictFunctionTypes`** — callback props are contravariant in their parameters; be careful when passing a subtype.
8. **`Map` versus object** — `Map<K, V>` for dynamic keys, `Record<K, V>` for a fixed set of string keys.
