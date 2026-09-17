# State Management & Testing

## Contents
- State decision hierarchy
- TanStack Query v5 (client cache)
- Zustand v5 (client UI state)
- Testing: Vitest + Playwright

## State decision hierarchy

```
Server state (DB / API)
  → fetch in Server Components first
  → need client cache / refetch / infinite scroll → TanStack Query v5
  → optimistic UI → useOptimistic (React 19)
Client-only UI state (modals, tabs, prefs)
  → useState/useReducer local
  → shared across components → Zustand v5
Forms → Server Action + useActionState (+ react-hook-form for rich UX)
```
Don't reach for a global store for server data — that's what RSC + TanStack Query are for.

## TanStack Query v5 (client cache)

Use when you need client-side refetch, background sync, window-focus refetch, infinite scroll, or post-mutation client cache invalidation. Prefetch on the server, hydrate on the client:
```tsx
// page.tsx (Server Component)
import { QueryClient, dehydrate, HydrationBoundary } from '@tanstack/react-query';
export default async function Page() {
  const qc = new QueryClient();
  await qc.prefetchQuery({ queryKey: ['posts'], queryFn: getPosts });
  return <HydrationBoundary state={dehydrate(qc)}><PostList /></HydrationBoundary>;
}
```
```tsx
// post-list.tsx
'use client';
import { useQuery } from '@tanstack/react-query';
export function PostList() {
  const { data, isLoading } = useQuery({ queryKey: ['posts'], queryFn: getPosts });
  return <ul>{data?.map(p => <li key={p.id}>{p.title}</li>)}</ul>;
}
```
`HydrationBoundary` is a client component; never call `useQuery` in a Server Component. v5.40+ can dehydrate pending queries to stream without blocking a Suspense boundary.

## Zustand v5 (client UI state)

Client-only. v5: prefer `useShallow` over a custom equality fn; the `persist` middleware no longer stores initial state at creation (set it post-creation if needed).
```ts
import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import { useShallow } from 'zustand/shallow';

export const useUI = create<UIState>()(persist((set) => ({
  sidebarOpen: true,
  toggle: () => set((s) => ({ sidebarOpen: !s.sidebarOpen })),
}), { name: 'ui' }));

// select with useShallow to avoid needless re-renders
const { sidebarOpen, toggle } = useUI(useShallow((s) => ({ sidebarOpen: s.sidebarOpen, toggle: s.toggle })));
```
Never put a Zustand store in a Server Component.

## Testing: Vitest + Playwright

**Vitest limitation:** it does **not** support `async` Server Components (official). Use it for synchronous Server Components, Client Components, Server Action *logic*, Zod schemas, hooks, and utilities; use Playwright for async components and full flows.
```ts
// vitest.config.mts
import { defineConfig } from 'vitest/config';
import react from '@vitejs/plugin-react';
import tsconfigPaths from 'vite-tsconfig-paths';
export default defineConfig({ plugins: [tsconfigPaths(), react()], test: { environment: 'jsdom' } });
```
Test a Server Action's validation by calling it directly with mocked `auth`/`db`:
```ts
const fd = new FormData(); fd.set('title', '');
const r = await createPost(null, fd);
expect(r.ok).toBe(false);
```
**Playwright** for async Server Components, PPR/streaming, and E2E user flows:
```ts
test('create post', async ({ page }) => {
  await page.goto('/posts/new');
  await page.fill('[name=title]', 'My Post');
  await page.click('[type=submit]');
  await expect(page.getByRole('heading', { name: 'My Post' })).toBeVisible();
});
```
Run with Bun: `bun run dev` as the `webServer`. Report real results — a green `tsc` is not a passing app.
