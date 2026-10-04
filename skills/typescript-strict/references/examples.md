# TypeScript Strict — Code Examples

## Error hierarchy

```ts
class DomainError extends Error {
  constructor(
    public readonly code: string,
    message: string,
    public readonly cause?: unknown
  ) {
    super(message);
    this.name = "DomainError";
  }
}

class ValidationError extends DomainError {
  constructor(public readonly fields: Record<string, string>, message = "validation failed") {
    super("VALIDATION_ERROR", message);
    this.name = "ValidationError";
  }
}

try {
  await saveUser(user);
} catch (err) {
  if (err instanceof ValidationError) {
    return res.status(400).json({ fields: err.fields });
  }
  if (err instanceof DomainError && err.code === "USER_EXISTS") {
    return res.status(409).json({ error: "user already exists" });
  }
  logger.error({ err }, "unexpected error");
  return res.status(500).json({ error: "internal error" });
}
```

The `code` field is what lets callers branch without string-matching messages, and `instanceof` narrows correctly because each subclass sets its own `name`.

## Testing with Vitest or Bun test

```ts
import { describe, it, expect, beforeEach } from "vitest";  // or "bun:test"

describe("UserService", () => {
  let service: UserService;
  let repo: FakeUserRepo;

  beforeEach(() => {
    repo = new FakeUserRepo();
    service = new UserService(repo);
  });

  it("creates a new user", async () => {
    const user = await service.create({ email: "test@example.com", name: "Test" });
    expect(user.id).toBeDefined();
    expect(repo.findByEmail("test@example.com")).resolves.toEqual(user);
  });

  it("returns an error for a duplicate email", async () => {
    await service.create({ email: "x@y.com", name: "A" });
    await expect(
      service.create({ email: "x@y.com", name: "B" })
    ).rejects.toThrow(DomainError);
  });
});
```

## A complete Zod schema

```ts
import { z } from "zod";

const AddressSchema = z.object({
  street: z.string().min(1),
  city: z.string().min(1),
  country: z.string().length(2),
  postalCode: z.string().regex(/^\d{5}$/),
});

const OrderItemSchema = z.object({
  productId: z.string().uuid(),
  quantity: z.number().int().min(1).max(1000),
  unitPrice: z.number().positive(),
});

const CreateOrderSchema = z.object({
  customerId: z.string().uuid(),
  items: z.array(OrderItemSchema).min(1, "at least one item is required"),
  shippingAddress: AddressSchema,
  note: z.string().max(500).optional(),
}).refine(
  (data) => data.items.reduce((sum, i) => sum + i.quantity * i.unitPrice, 0) < 100_000,
  { message: "order total limit exceeded", path: ["items"] }
);

type CreateOrderInput = z.infer<typeof CreateOrderSchema>;
```

`z.infer` means the type and the validator can never drift apart — the schema is the single source for both.

## Optional chaining — when it is appropriate

```ts
// WRONG — a User always has an email
function sendWelcome(user: User) {
  sendEmail(user?.email ?? "unknown@example.com");  // masks a real type problem
}

// RIGHT
function sendWelcome(user: User) {
  sendEmail(user.email);
}

// OK — the DOM may genuinely be empty
const el = document.querySelector("#app");
el?.classList.add("ready");

// OK — before parsing an API response
const data: unknown = await res.json();
const parsed = UserSchema.parse(data);
```

Optional chaining on a value that cannot be nullish hides a bug: the fallback silently swallows a case that should have been a compile error or a crash.
