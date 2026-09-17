# Runtime Validation

## Contents
- Why (the boundary rule)
- Zod v4 (default)
- Valibot (bundle-critical)
- ArkType
- Standard Schema
- Boundary patterns

## Why (the boundary rule)

A TypeScript type is erased at runtime — it is a compile-time claim, not a guarantee. Any value crossing a boundary (HTTP body/params, env vars, files, `JSON.parse`, message payloads, third-party APIs) arrives as `unknown` and must be **parsed by a schema** before the typed code touches it. Infer the static type from the schema so there is one source of truth.

## Zod v4 (default)

Zod v4 implements Standard Schema v1 and publishes migration and benchmark data. Verify compatibility with the installed graph and benchmark representative schemas in the target runtime instead of treating vendor figures as a workload guarantee. Source: [zod.dev/v4](https://zod.dev/v4).
```ts
import { z } from "zod";

const CreateUser = z.object({
  email: z.email(),
  name:  z.string().min(1).max(100),
  age:   z.number().int().positive().optional(),
});
type CreateUser = z.infer<typeof CreateUser>; // single source of truth

// at the boundary:
const result = CreateUser.safeParse(await req.json());
if (!result.success) return badRequest(result.error); // ZodError → 400
const user = result.data; // fully typed and validated
```
Prefer `safeParse` when the boundary handles validation as data rather than exception flow. Measure Zod Mini or another build with the project's schemas, bundler, minifier, and target browsers before making a bundle claim.

## Valibot (bundle-critical)

Valibot provides a modular functional API and Standard Schema support. Consider it when client or edge bundle size is a measured constraint; compare the actual schema graph and production build rather than using a fixed example size.
```ts
import * as v from "valibot";
const Login = v.object({ email: v.pipe(v.string(), v.email()), pw: v.pipe(v.string(), v.minLength(8)) });
type Login = v.InferOutput<typeof Login>;
const r = v.safeParse(Login, input);
```

## ArkType

String-DSL schemas, very fast, infers types from syntax. Standard Schema v1. Source: [arktype.io](https://arktype.io/).
```ts
import { type } from "arktype";
const User = type({ name: "string", "age?": "number > 0" });
type User = typeof User.infer;
const out = User(input); // returns data or an ArkErrors
```

## Standard Schema

[Standard Schema v1](https://github.com/standard-schema/standard-schema) is a shared interface implemented by Zod, Valibot, and ArkType, so libraries (tRPC, TanStack Form/Router, Hono, etc.) accept any of them without per-library adapters. If you author a library that takes a schema, accept `StandardSchemaV1` rather than a specific library type.

## Boundary patterns

```ts
// env: validate once at startup, fail fast
const Env = z.object({
  NODE_ENV: z.enum(["development", "test", "production"]),
  PORT: z.coerce.number().int().positive().default(8080),
  DATABASE_URL: z.url(),
});
export const env = Env.parse(process.env); // throws on misconfig → process exits

// a typed fetch wrapper
async function getJSON<T>(url: string, schema: z.ZodType<T>): Promise<T> {
  const res = await fetch(url);
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  return schema.parse(await res.json()); // never trust the wire type
}
```
Prefer the project's established validator. For a new boundary, choose from API fit, error semantics, ecosystem compatibility, maintenance, and measured bundle/runtime behavior; do not migrate solely from a generic benchmark.
