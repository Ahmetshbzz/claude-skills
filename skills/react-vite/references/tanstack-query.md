# TanStack Query (the data layer)

## Contents
- QueryClient setup
- queryOptions + key factory
- Loader + useSuspenseQuery
- Critical vs non-critical data
- Mutations & invalidation
- Optimistic updates
- Infinite queries

TanStack Query v5 is the data layer for a Vite SPA. Never fetch with bare `useEffect` + `useState` (loses caching, dedup, stale management, background refetch, creates waterfalls).

## QueryClient setup

```tsx
export const queryClient = new QueryClient({
  defaultOptions: { queries: {
    staleTime: 5 * 60_000,             // don't refetch too eagerly
    gcTime: 10 * 60_000,
    retry: (n, err) => !(err instanceof HttpError && err.status === 404) && n < 3,
    refetchOnWindowFocus: true,        // preserve freshness unless the domain justifies a different policy
  }},
});
// main.tsx
<QueryClientProvider client={queryClient}>
  <RouterProvider router={router} context={{ queryClient }} />
</QueryClientProvider>
```

## queryOptions + key factory

```ts
// features/users/queries.ts
import { queryOptions } from '@tanstack/react-query';
export const userKeys = {
  all: ['users'] as const,
  list: (f: UserFilters) => [...userKeys.all, 'list', f] as const,
  detail: (id: string) => [...userKeys.all, 'detail', id] as const,
};
export const usersQuery = (f: UserFilters) => queryOptions({ queryKey: userKeys.list(f), queryFn: () => fetchUsers(f) });
export const userQuery  = (id: string)     => queryOptions({ queryKey: userKeys.detail(id), queryFn: () => fetchUser(id) });
```
`queryOptions` bundles key+fn for reuse across components and loaders. `fetchUsers` must Zod-validate its response (external data).

## Loader + useSuspenseQuery

The canonical route-data pattern — loader warms the cache, component reads it via Suspense (no loading flash):
```tsx
// routes/users/index.tsx
export const Route = createFileRoute('/users/')({
  loader: ({ context }) => context.queryClient.ensureQueryData(usersQuery({ page: 1 })),
  component: UsersPage,
});
function UsersPage() {
  const { data } = useSuspenseQuery(usersQuery({ page: 1 }));   // never undefined
  return <UserTable users={data} />;
}
```

## Critical vs non-critical data

```ts
loader: ({ context }) => {
  const user = context.queryClient.ensureQueryData(userQuery(id));   // await → blocks nav (critical)
  void context.queryClient.prefetchQuery(analyticsQuery);            // warms cache; it does not stream data
  return user;
}
```
Awaiting non-critical data delays navigation. A non-awaited prefetch only warms the cache; it does not stream. Ensure failures are observable or intentionally handled, and bound speculative work.

## Mutations & invalidation

```tsx
const qc = useQueryClient();
const m = useMutation({
  mutationFn: createUser,
  onSuccess: () => qc.invalidateQueries({ queryKey: userKeys.all }),
});
m.mutate(input);   // m.isPending / m.isError / m.error for UI
```

## Optimistic updates

```ts
useMutation({
  mutationFn: updateUser,
  onMutate: async (next) => {
    await qc.cancelQueries({ queryKey: userKeys.detail(next.id) });
    const prev = qc.getQueryData(userKeys.detail(next.id));
    qc.setQueryData(userKeys.detail(next.id), next);
    return { prev };
  },
  onError: (_e, next, ctx) => qc.setQueryData(userKeys.detail(next.id), ctx?.prev),  // rollback
  onSettled: (_d, _e, next) => qc.invalidateQueries({ queryKey: userKeys.detail(next.id) }),
});
```

## Infinite queries

```ts
const initialCursor: string | undefined = undefined;

const { data, fetchNextPage, hasNextPage, isFetchingNextPage } = useInfiniteQuery({
  queryKey: ['users', 'infinite'],
  queryFn: ({ pageParam }) => fetchUsers({ cursor: pageParam }),
  initialPageParam: initialCursor,
  getNextPageParam: (last) => last.nextCursor,
});
// data.pages → flatten for render; pairs with TanStack Virtual for long lists
```
