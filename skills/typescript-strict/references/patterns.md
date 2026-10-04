# TypeScript Strict — Patterns

## No `any` — `unknown` plus Zod

```ts
import { z } from "zod";

const UserSchema = z.object({
  id: z.string().uuid(),
  email: z.string().email(),
  name: z.string().min(1),
  age: z.number().int().positive().optional(),
});

type User = z.infer<typeof UserSchema>;

function parse(data: unknown): User {
  return UserSchema.parse(data);  // throws on invalid input
}

function tryParse(data: unknown): Result<User, z.ZodError> {
  const result = UserSchema.safeParse(data);
  return result.success
    ? { ok: true, value: result.data }
    : { ok: false, error: result.error };
}
```

Use `parse()` at trust boundaries and `safeParse()` for user input validation, where you want the error rather than an exception.

## Branded types

```ts
type Brand<T, B> = T & { readonly __brand: B };

type UserId = Brand<string, "UserId">;
type OrderId = Brand<string, "OrderId">;

const UserId = {
  create: (value: string): UserId => {
    if (!z.string().uuid().safeParse(value).success) {
      throw new Error("invalid UserId");
    }
    return value as UserId;
  },
};

function getUser(id: UserId): User { /* ... */ }

getUser(userId);   // OK
getUser(orderId);  // Compile error
getUser("raw");    // Compile error
```

## Discriminated unions — preventing impossible states

```ts
type UserState =
  | { status: "idle" }
  | { status: "loading" }
  | { status: "success"; data: User }
  | { status: "error"; error: Error };

function render(state: UserState) {
  switch (state.status) {
    case "idle":    return <Idle />;
    case "loading": return <Spinner />;
    case "success": return <UserView user={state.data} />;
    case "error":   return <ErrorView err={state.error} />;
    default:        return assertNever(state);
  }
}

function assertNever(value: never): never {
  throw new Error(`unhandled case: ${JSON.stringify(value)}`);
}
```

## Result type

```ts
type Result<T, E = Error> =
  | { ok: true; value: T }
  | { ok: false; error: E };

const ok = <T>(value: T): Result<T, never> => ({ ok: true, value });
const err = <E>(error: E): Result<never, E> => ({ ok: false, error });

async function fetchUser(id: UserId): Promise<Result<User, "NOT_FOUND" | "NETWORK_ERROR">> {
  try {
    const res = await fetch(`/api/users/${id}`);
    if (res.status === 404) return err("NOT_FOUND");
    if (!res.ok) return err("NETWORK_ERROR");
    return ok(UserSchema.parse(await res.json()));
  } catch {
    return err("NETWORK_ERROR");
  }
}
```

## Template literal types

```ts
type HttpMethod = "GET" | "POST" | "PUT" | "DELETE" | "PATCH";
type Route = `/${string}`;
type Endpoint = `${HttpMethod} ${Route}`;

function route(endpoint: Endpoint, handler: Handler) { /* ... */ }

route("GET /users", listUsers);   // OK
route("get /users", listUsers);   // Compile error
route("GET users", listUsers);    // Compile error
```

## The `satisfies` operator

```ts
const config = {
  port: 3000,
  host: "localhost",
  db: { url: "postgres://..." },
} satisfies Config;

config.port.toFixed(2);  // number methods still work: the narrow type is preserved
```

## Generics — constrain them

```ts
function groupBy<T, K extends PropertyKey>(
  items: readonly T[],
  key: (item: T) => K
): Record<K, T[]> {
  return items.reduce((acc, item) => {
    const k = key(item);
    (acc[k] ??= []).push(item);
    return acc;
  }, {} as Record<K, T[]>);
}

const byRole = groupBy(users, u => u.role);  // Record<Role, User[]>
```

## Type predicates and assertion functions

```ts
function isUser(value: unknown): value is User {
  return UserSchema.safeParse(value).success;
}

function assertDefined<T>(value: T | null | undefined, msg = "value is nullish"): asserts value is T {
  if (value == null) throw new Error(msg);
}

const user: User | null = findUser(id);
assertDefined(user, "user not found");
user.email;  // narrowed to User
```

## Async patterns

```ts
// Promise.all — every promise must succeed
const [user, orders, addresses] = await Promise.all([
  fetchUser(id),
  fetchOrders(id),
  fetchAddresses(id),
]);

// Promise.allSettled — some may fail
const results = await Promise.allSettled([fetchUser(id), fetchOrders(id)]);

// AbortController — cancellation
const ctrl = new AbortController();
const timer = setTimeout(() => ctrl.abort(), 5000);
const res = await fetch(url, { signal: ctrl.signal });
clearTimeout(timer);

// Timeout wrapper
function withTimeout<T>(promise: Promise<T>, ms: number): Promise<T> {
  return Promise.race([
    promise,
    new Promise<T>((_, reject) =>
      setTimeout(() => reject(new Error("timeout")), ms)
    ),
  ]);
}
```
