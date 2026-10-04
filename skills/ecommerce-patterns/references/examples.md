# E-commerce Storefront — Code Examples

## Cart store (Zustand with persist and Immer)

```ts
// features/storefront/cart/stores/cart-store.ts
import { create } from "zustand";
import { persist, createJSONStorage } from "zustand/middleware";
import { immer } from "zustand/middleware/immer";

type CartLine = {
  productId: string;
  variantId: string | null;
  quantity: number;
  addedAt: string;
};

type CartState = {
  lines: CartLine[];
  add: (line: Omit<CartLine, "addedAt">) => void;
  remove: (productId: string, variantId: string | null) => void;
  updateQuantity: (productId: string, variantId: string | null, qty: number) => void;
  clear: () => void;
  totalQuantity: () => number;
};

export const useCart = create<CartState>()(
  persist(
    immer((set, get) => ({
      lines: [],
      add: (input) =>
        set((state) => {
          const existing = state.lines.find(
            (l) => l.productId === input.productId && l.variantId === input.variantId
          );
          if (existing) {
            existing.quantity += input.quantity;
          } else {
            state.lines.push({ ...input, addedAt: new Date().toISOString() });
          }
        }),
      remove: (productId, variantId) =>
        set((state) => {
          state.lines = state.lines.filter(
            (l) => !(l.productId === productId && l.variantId === variantId)
          );
        }),
      updateQuantity: (productId, variantId, qty) =>
        set((state) => {
          const line = state.lines.find(
            (l) => l.productId === productId && l.variantId === variantId
          );
          if (!line) return;
          if (qty <= 0) {
            state.lines = state.lines.filter(
              (l) => !(l.productId === productId && l.variantId === variantId)
            );
          } else {
            line.quantity = qty;
          }
        }),
      clear: () => set({ lines: [] }),
      totalQuantity: () => get().lines.reduce((sum, l) => sum + l.quantity, 0),
    })),
    {
      name: "cart",
      version: 1,
      storage: createJSONStorage(() => localStorage),
    }
  )
);
```

Note that the persisted shape holds no price — the price is fetched server-side at checkout, so a stale `localStorage` entry can never become a stale price.

## Catalog page (filters in the URL)

```tsx
"use client";
export function CatalogPage({ initialData }: Props) {
  const searchParams = useSearchParams();
  const router = useRouter();

  const filters = {
    category: searchParams.get("category") ?? undefined,
    sort: (searchParams.get("sort") as SortKey) ?? "featured",
    page: Number(searchParams.get("page") ?? "1"),
  };

  const { data, isPending, isPlaceholderData } = useQuery({
    queryKey: ["catalog", filters],
    queryFn: () => api.catalog.list(filters),
    placeholderData: (prev) => prev,
    staleTime: 30_000,
  });

  const updateFilter = (key: string, value: string | undefined) => {
    const params = new URLSearchParams(searchParams);
    if (value === undefined) params.delete(key);
    else params.set(key, value);
    if (key !== "page") params.delete("page");
    router.push(`?${params.toString()}`, { scroll: false });
  };

  return (
    <div>
      <FilterSidebar filters={filters} onChange={updateFilter} />
      <ProductGrid products={data?.items ?? []} loading={isPending || isPlaceholderData} />
    </div>
  );
}
```

## Stripe PaymentIntent (server)

```ts
// app/api/checkout/intent/route.ts
export async function POST(req: Request) {
  const parsed = CreateIntentSchema.safeParse(await req.json());
  if (!parsed.success) return Response.json({ error: "invalid" }, { status: 400 });

  // Server-side price — client input is never trusted
  const { total, currency } = await calculateOrderTotal(parsed.data);

  const intent = await stripe.paymentIntents.create({
    amount: Math.round(total * 100),
    currency,
    automatic_payment_methods: { enabled: true },
  });

  return Response.json({ clientSecret: intent.client_secret, amount: total });
}
```

## Stripe webhook (server)

```ts
export async function POST(req: Request) {
  const body = await req.text();
  const signature = req.headers.get("stripe-signature")!;

  let event: Stripe.Event;
  try {
    event = stripe.webhooks.constructEvent(body, signature, process.env.STRIPE_WEBHOOK_SECRET!);
  } catch {
    return Response.json({ error: "invalid signature" }, { status: 400 });
  }

  if (event.type === "payment_intent.succeeded") {
    const intent = event.data.object as Stripe.PaymentIntent;
    await createOrder(intent);  // must be idempotent: the same event can arrive twice
  }

  return Response.json({ received: true });
}
```

## Product detail — variant selection

```tsx
export function ProductDetail({ product }: { product: Product }) {
  const [selectedOptions, setSelectedOptions] = useState<Record<string, string>>(
    Object.fromEntries(product.options.map((opt) => [opt.name, opt.values[0]]))
  );

  const selectedVariant = useMemo(() => {
    return product.variants.find((v) =>
      Object.entries(selectedOptions).every(([key, val]) =>
        v.options.some((o) => o.name === key && o.value === val)
      )
    );
  }, [product.variants, selectedOptions]);

  const addToCart = useCart((s) => s.add);

  return (
    <div>
      {product.options.map((option) => (
        <OptionSelector
          key={option.name}
          option={option}
          selected={selectedOptions[option.name]}
          onChange={(val) => setSelectedOptions((prev) => ({ ...prev, [option.name]: val }))}
        />
      ))}
      <Button
        disabled={!selectedVariant || selectedVariant.stock === 0}
        onClick={() => addToCart({ productId: product.id, variantId: selectedVariant?.id ?? null, quantity: 1 })}
      >
        {selectedVariant?.stock === 0 ? "Out of stock" : "Add to cart"}
      </Button>
    </div>
  );
}
```

## Cloudflare Turnstile verification (server)

```ts
async function verifyTurnstile(token: string, ip: string): Promise<boolean> {
  const res = await fetch("https://challenges.cloudflare.com/turnstile/v0/siteverify", {
    method: "POST",
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
    body: new URLSearchParams({
      secret: process.env.TURNSTILE_SECRET_KEY!,
      response: token,
      remoteip: ip,
    }),
  });
  const data = await res.json();
  return data.success === true;
}
```

Verification is server-side only. A client-side "success" callback proves nothing — the token must be exchanged and checked, and `remoteip` binds the result to the connection.
