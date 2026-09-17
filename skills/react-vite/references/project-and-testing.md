# Project Structure & Testing

## Contents
- Project structure
- Auth token strategy
- Code splitting & performance
- Testing (Vitest browser + Playwright)
- SPA vs Next decision

## Project structure

```
src/
  routes/                       # file-based (TanStack Router)
    __root.tsx                  # providers, error boundary, <Outlet/>
    index.tsx
    login.tsx
    _authenticated.tsx          # pathless guard (beforeLoad)
    _authenticated/
      dashboard.tsx
      users/ { index.tsx, $userId.tsx }
  features/                     # feature slices (preferred over layer folders)
    users/ { components/, hooks/, queries.ts, api.ts, types.ts }
  components/ ui/               # shared design-system atoms (no business logic)
  lib/ { http.ts, auth.ts, query-client.ts, router.ts }
  main.tsx                      # mount QueryClientProvider + RouterProvider
  vite-env.d.ts                 # ImportMetaEnv augmentation
```
`api.ts` does typed fetches that Zod-validate responses; `types.ts` holds Zod-inferred domain types; `queries.ts` holds `queryOptions` + key factory. Keep a typed `http.ts` wrapper that normalizes errors.

## Auth token strategy

| Strategy | Pros | Cons |
|---|---|---|
| **HttpOnly cookie** (recommended) | XSS can't read it | backend sets it; needs CSRF protection |
| Memory (context/state) | no CSRF; simple | lost on refresh → re-auth |
| `localStorage` | survives refresh | XSS-readable — avoid for tokens |

Use **HttpOnly cookies** (`SameSite=Lax`/`Strict`) for a multi-tenant admin; validate the session in `beforeLoad`; keep tenant context in router context after the guard. The API enforces authorization (see `auth`, `go-backend`, and `postgres` RLS).

## Code splitting & performance

- `autoCodeSplitting: true` (router plugin) → automatic per-route chunks; no manual `React.lazy` for routes.
- `React.lazy` + `<Suspense>` for heavy non-route components (charts, editors).
- React Compiler (opt-in) instead of hand-written `useMemo`/`useCallback`.
- Query `staleTime`: long for reference data (tenants, roles), short for transactional.
- TanStack Virtual for long lists/tables; prefetch on hover/intent with `queryClient.prefetchQuery`.

## Testing (Vitest browser + Playwright)

Vitest is native to Vite. The modern component approach is **Vitest Browser Mode** + `vitest-browser-react` (real browser via Playwright), not jsdom + RTL.
```ts
// vitest.config.ts
import { playwright } from '@vitest/browser-playwright';
import { defineConfig } from 'vitest/config';

export default defineConfig({
  test: {
    browser: {
      enabled: true,
      provider: playwright(),
      instances: [{ browser: 'chromium' }],
    },
  },
});
```
```tsx
import { render } from 'vitest-browser-react';
test('shows email error', async () => {
  const screen = await render(<UserForm onSubmit={vi.fn()} />);
  await screen.getByLabelText('Email').fill('bad');
  await screen.getByRole('button', { name: 'Save' }).click();
  await expect.element(screen.getByText('Invalid email')).toBeVisible();
});
```
**Test routes** with a memory history + RouterProvider; **test loaders** as plain async functions (call `Route.options.loader({ context: { queryClient } })` and assert the cache). **Playwright** for full auth/multi-page E2E:
```ts
test('unauth → login', async ({ page }) => { await page.goto('/dashboard'); await expect(page).toHaveURL(/\/login/); });
```
Run with Bun. Report real results — a green `tsc` is not a passing app.

## SPA vs Next decision

Use this `react-vite` stack when the app is behind login (admin/dashboard/internal tool), you have a separate backend, and you deploy static. Use **`nextjs`** for SEO/marketing/SSR, or **TanStack Start** when you want SSR within this stack. Don't reach for Next "just in case" — a pure SPA is simpler to build, deploy (static CDN), and reason about for an authenticated app.
