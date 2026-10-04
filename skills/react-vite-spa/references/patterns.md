# React Vite SPA — Patterns

## TanStack Router

```tsx
// src/routes/__root.tsx
import { createRootRoute, Outlet } from "@tanstack/react-router";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 30_000,
      retry: (failureCount, error) => {
        if (error instanceof HTTPError && error.status === 401) return false;
        return failureCount < 3;
      },
    },
  },
});

export const Route = createRootRoute({
  component: () => (
    <QueryClientProvider client={queryClient}>
      <div className="min-h-dvh bg-background">
        <Header />
        <Outlet />
        <Footer />
      </div>
    </QueryClientProvider>
  ),
});
```

```tsx
// src/routes/orders/$orderId.tsx — dynamic route
export const Route = createFileRoute("/orders/$orderId")({
  loader: ({ params }) => queryClient.ensureQueryData(orderQueryOptions(params.orderId)),
  component: OrderDetail,
  pendingComponent: OrderSkeleton,
  errorComponent: OrderError,
});

function OrderDetail() {
  const { orderId } = Route.useParams();
  const { data: order } = useSuspenseQuery(orderQueryOptions(orderId));
  return <OrderView order={order} />;
}
```

**Type-safe navigation:**

```tsx
<Link to="/orders/$orderId" params={{ orderId: "123" }} search={{ tab: "items" }}>
  Detail
</Link>
```

## TanStack Query — the queryOptions pattern

```ts
// features/orders/api/queries.ts
export const orderQueryOptions = (orderId: string) =>
  queryOptions({
    queryKey: ["orders", orderId] as const,
    queryFn: () => api.orders.get(orderId),
    staleTime: 60_000,
  });

export const ordersListQueryOptions = (filters: OrdersFilters) =>
  queryOptions({
    queryKey: ["orders", { filters }] as const,
    queryFn: () => api.orders.list(filters),
    placeholderData: (prev) => prev,
  });
```

A single `queryOptions` helper is what makes prefetch and invalidate safe — the key and the fetcher can never drift apart.

## Mutations with optimistic updates

```tsx
export function useCancelOrder() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (orderId: string) => api.orders.cancel(orderId),
    onMutate: async (orderId) => {
      await qc.cancelQueries({ queryKey: ["orders", orderId] });
      const prev = qc.getQueryData<Order>(["orders", orderId]);
      qc.setQueryData<Order>(["orders", orderId], (old) =>
        old ? { ...old, status: "cancelling" } : old
      );
      return { prev };
    },
    onError: (_err, orderId, ctx) => {
      qc.setQueryData(["orders", orderId], ctx?.prev);
      toast.error("could not cancel the order");
    },
    onSettled: (_data, _err, orderId) => {
      qc.invalidateQueries({ queryKey: ["orders", orderId] });
      qc.invalidateQueries({ queryKey: ["orders"], exact: false });
    },
  });
}
```

## Forms — react-hook-form with Zod

```tsx
const CreateOrderSchema = z.object({
  customerId: z.string().uuid(),
  items: z.array(z.object({
    productId: z.string(),
    quantity: z.number().int().min(1).max(100),
  })).min(1, "select at least one product"),
  note: z.string().max(500).optional(),
});

function CreateOrderForm() {
  const form = useForm<z.infer<typeof CreateOrderSchema>>({
    resolver: zodResolver(CreateOrderSchema),
    defaultValues: { items: [] },
  });
  const { mutate: create, isPending } = useCreateOrder();

  return (
    <form onSubmit={form.handleSubmit((data) => create(data))}>
      <Input {...form.register("customerId")} error={form.formState.errors.customerId} />
      <Button disabled={isPending} type="submit">
        {isPending ? "submitting..." : "create"}
      </Button>
    </form>
  );
}
```

## WebSocket and realtime

```ts
export function useLiveOrders() {
  const qc = useQueryClient();

  useEffect(() => {
    const ws = new WebSocket(`${import.meta.env.VITE_WS_URL}/orders`);

    ws.onmessage = (event) => {
      const data = OrderEventSchema.parse(JSON.parse(event.data));
      switch (data.type) {
        case "order.created":
          qc.setQueryData<Order[]>(["orders", { filters: {} }], (old) =>
            old ? [data.order, ...old] : [data.order]
          );
          break;
        case "order.updated":
          qc.invalidateQueries({ queryKey: ["orders", data.orderId] });
          break;
      }
    };

    return () => ws.close();
  }, [qc]);
}
```

Parse every inbound frame with a schema — a socket is an untrusted boundary like any other.

## Lightweight i18n

```tsx
type Locale = "tr" | "en";
type Dict = typeof tr;

const translations: Record<Locale, Dict> = { tr, en };
const I18nContext = createContext<{ t: (key: keyof Dict) => string; locale: Locale; setLocale: (l: Locale) => void } | null>(null);

export function I18nProvider({ children }: { children: React.ReactNode }) {
  const [locale, setLocale] = useState<Locale>(() =>
    (localStorage.getItem("locale") as Locale) ?? "tr"
  );
  const t = (key: keyof Dict) => translations[locale][key] ?? key;
  return <I18nContext.Provider value={{ t, locale, setLocale }}>{children}</I18nContext.Provider>;
}
```

## Type-safe environment

```ts
const EnvSchema = z.object({
  VITE_API_URL: z.string().url(),
  VITE_WS_URL: z.string().url(),
  VITE_SENTRY_DSN: z.string().optional(),
});

export const env = EnvSchema.parse(import.meta.env);
```

Validating at module load means a misconfigured deploy fails immediately and loudly, rather than at the first request that happens to use the missing value.
