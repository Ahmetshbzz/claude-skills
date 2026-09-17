# TanStack Router

## Contents
- Why over React Router
- File-based routing
- Typed navigation
- Search param validation (Zod)
- beforeLoad auth guards
- Router context + queryClient

## Why over React Router

TanStack Router can infer params, search params, and link targets from the route tree. Choose it when those guarantees and its loader model match the repository; do not migrate a healthy router solely from preference. Compare ecosystem constraints, SSR needs, bundle impact, team familiarity, and migration risk.

## File-based routing

The Vite plugin generates `routeTree.gen.ts` and typed lazy route boundaries when `autoCodeSplitting` is enabled. This does not guarantee one final chunk per route; shared imports and bundler optimization determine emitted chunks.
```
src/routes/
  __root.tsx              # root layout: providers, <Outlet/>, error boundary
  index.tsx               # /
  login.tsx               # /login (public)
  _authenticated.tsx      # pathless layout — auth guard (no URL segment)
  _authenticated/
    dashboard.tsx         # /dashboard (protected)
    users/
      index.tsx           # /users
      $userId.tsx         # /users/:userId
```
`_`-prefixed = **pathless layout** (wrapping/guard without a URL segment). `$param` = dynamic segment. Route groups `(group)` add no URL segment.

## Typed navigation

```tsx
<Link to="/users/$userId" params={{ userId: u.id }} />        // errors if params wrong
const { userId } = Route.useParams();                          // { userId: string }
const { page } = Route.useSearch();                            // typed, validated
navigate({ to: '/users/$userId', params: { userId: u.id } }); // fully checked
```

## Search param validation (Zod)

```tsx
// src/routes/shop/products.tsx
import { z } from 'zod';
import { createFileRoute } from '@tanstack/react-router';

const search = z.object({
  page: z.number().catch(1),
  sort: z.enum(['newest', 'oldest', 'price']).catch('newest'),
});
export const Route = createFileRoute('/shop/products')({ validateSearch: search });
```
`validateSearch` accepts any Standard Schema (Zod/Valibot/ArkType). `.catch(...)` gives safe defaults for malformed input. Children inherit the typed search.

## beforeLoad auth guards

```tsx
// src/routes/_authenticated.tsx
import { createFileRoute, redirect, isRedirect } from '@tanstack/react-router';
export const Route = createFileRoute('/_authenticated')({
  beforeLoad: async ({ location }) => {
    try {
      const user = await verifySession();          // API call (HttpOnly cookie sent)
      if (!user) throw redirect({ to: '/login', search: { redirect: location.href } });
      return { user };                              // injected into child route context
    } catch (e) {
      if (isRedirect(e)) throw e;                   // re-throw intentional redirects
      throw redirect({ to: '/login', search: { redirect: location.href } });
    }
  },
});
```
Children of `_authenticated` get typed `context.user` and never render for unauthenticated users. **This is UX gating — the API must still enforce authorization** (see `auth`).

## Router context + queryClient

Pass `queryClient` through context so loaders/guards can use it:
```ts
// src/router.ts
import { createRouter } from '@tanstack/react-router';
import { QueryClient } from '@tanstack/react-query';
import { routeTree } from './routeTree.gen';
export const queryClient = new QueryClient();
export const router = createRouter({ routeTree, context: { queryClient } });
declare module '@tanstack/react-router' { interface Register { router: typeof router } }
```
Now any loader has `context.queryClient` for the loader + `useSuspenseQuery` pattern (see `tanstack-query.md`).
