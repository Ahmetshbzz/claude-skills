# Type System Patterns

## Contents
- `unknown` over `any`
- Discriminated unions & exhaustiveness
- Branded / nominal types
- `satisfies`
- Narrowing, type guards, assertion functions
- Generics
- Result error pattern
- using / Disposable

## `unknown` over `any`

`any` disables the checker and propagates silently. `unknown` forces narrowing before use.
```ts
function parse(raw: string): unknown { return JSON.parse(raw); }
const data = parse(input);
if (typeof data === "object" && data !== null && "id" in data) { /* narrowed */ }
```
For external data, don't hand-narrow — parse with a schema (see `runtime-validation.md`).

## Discriminated unions & exhaustiveness

Model distinct states as union members with a literal discriminant — not parallel optional/boolean fields.
```ts
type Fetch<T> =
  | { status: "idle" }
  | { status: "loading" }
  | { status: "success"; data: T }
  | { status: "error"; error: Error };

function render<T>(s: Fetch<T>): string {
  switch (s.status) {
    case "idle":    return "";
    case "loading": return "…";
    case "success": return String(s.data);
    case "error":   return s.error.message;
    default:        return assertNever(s); // compile error if a case is added and unhandled
  }
}
function assertNever(x: never): never { throw new Error(`unhandled: ${JSON.stringify(x)}`); }
```
This makes illegal combinations (`loading` + `data`) unrepresentable.

## Branded / nominal types

TypeScript is structural; create nominal boundary types through a parser rather than an unchecked cast.
```ts
import { z } from "zod";

const UserIdSchema = z.string().uuid().brand<"UserId">();
const OrderIdSchema = z.string().uuid().brand<"OrderId">();

type UserId = z.infer<typeof UserIdSchema>;
type OrderId = z.infer<typeof OrderIdSchema>;

const parseUserId = (value: unknown): UserId => UserIdSchema.parse(value);
```

`UserId` and `OrderId` are not interchangeable, and the constructor proves the runtime shape instead of asserting it.

## `satisfies`

Validate an expression against a type without widening its inferred type.
```ts
const routes = {
  home: "/",
  user: "/users/:id",
} satisfies Record<string, `/${string}`>;
// routes.home is "/" (literal), and the shape is checked
```
Use `satisfies` instead of an annotation when you want both checking and precise literals.

## Narrowing, type guards, assertion functions

```ts
// user-defined type guard
function isError(x: unknown): x is Error { return x instanceof Error; }

// assertion function (narrows by throwing)
function assertString(x: unknown): asserts x is string {
  if (typeof x !== "string") throw new TypeError("expected string");
}

// catch is unknown under strict — narrow it
try { /* ... */ } catch (e) {
  if (e instanceof Error) log(e.message);
  else log(String(e));
}
```

## Generics

Constrain type parameters; let inference do the rest; use `const` params for literals and `NoInfer` to pin an inference source.
```ts
function first<T>(xs: readonly T[]): T | undefined { return xs[0]; }
function keyOf<T extends object, K extends keyof T>(o: T, k: K): T[K] { return o[k]; }
function createStore<T>(initial: T, reset: NoInfer<T>) {/* reset can't widen T */}
```
Keep generics for containers/algorithms — don't build framework-style abstractions the language doesn't need.

## Result error pattern

For expected/domain failures, return an explicit result instead of throwing; reserve `throw` for exceptional cases.
```ts
type Ok<T>  = { readonly ok: true;  readonly value: T };
type Err<E> = { readonly ok: false; readonly error: E };
type Result<T, E = Error> = Ok<T> | Err<E>;
const ok  = <T>(value: T): Ok<T>  => ({ ok: true, value });
const err = <E>(error: E): Err<E> => ({ ok: false, error });

function parsePort(s: string): Result<number, string> {
  const n = Number(s);
  return Number.isInteger(n) && n > 0 && n < 65536 ? ok(n) : err("invalid port");
}
```
This forces callers to handle failure at compile time. (Libraries like `neverthrow` formalize this if you want combinators.)

## using / Disposable

Deterministic cleanup (TS 5.2+), no `try/finally` boilerplate:
```ts
class Conn implements Disposable {
  [Symbol.dispose]() { this.close(); }
}
function work() {
  using c = new Conn();   // disposed at scope exit, including on throw
  c.query();
}
// async: `await using x = await openAsync()` with [Symbol.asyncDispose]
```
