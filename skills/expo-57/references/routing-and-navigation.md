# Routing & Navigation — expo-router 57

## Contents
- Package & breaking changes
- File-based routing conventions
- Layouts & navigators
- Typed routes
- API routes, redirects, rewrites
- Authentication (protected routes)
- New in SDK 56–57
- Pitfalls

SDK 57 did not restructure expo-router; the 56 conventions below carry over. The only 57 additions are listed under **New in SDK 56–57**.

## Package & breaking changes

- Package: **`expo-router@57.0.23`** (the version tracks the SDK number).
- **expo-router no longer depends on `react-navigation`** — the navigation code is forked in. Direct `@react-navigation/*` imports stop resolving. Run the codemod:
  ```bash
  bunx expo-codemod sdk-56-expo-router-react-navigation-replace [your-source-dir]
  ```
  JS navigators are re-exported: `expo-router/js-tabs`, `expo-router/js-stack`, `expo-router/js-top-tabs`.
- **Type renames:** `Router` → `ImperativeRouter`; `Route` → `RoutePath`.

## File-based routing conventions

Routes live under `app/`. The file tree is the navigation tree.

- `app/_layout.tsx` — root layout (declares the navigator).
- `app/index.tsx` — the index route (`/`).
- `app/profile.tsx` — `/profile`.
- `app/[id].tsx` — dynamic segment; read with `useLocalSearchParams()`.
- `app/[...slug].tsx` — catch-all.
- `app/(group)/...` — **route group**: organizes files without adding a URL segment (great for `(auth)` / `(app)` splits and per-group layouts).
- `app/index.ios.tsx` / `app/index.android.tsx` — platform-specific routes (requires `platformRoutes: true` in the plugin options).
- `app/+not-found.tsx` — 404 route. `app/+html.tsx` — web HTML shell. `app/+api.ts` — API route (see below).

## Layouts & navigators

```tsx
// app/_layout.tsx
import { Stack } from 'expo-router';
export default function RootLayout() {
  return <Stack screenOptions={{ headerShown: false }} />;
}
```
Navigators: `<Stack>`, `<Tabs>`, `<Slot>` (renders the child route with no chrome), plus `NativeTabs` (native tab bar) and the new `ExperimentalStack`. Navigate with `<Link href="...">`, `router.push()/replace()/back()` from `useRouter()`, or `<Redirect href="..." />`.

## Typed routes

Opt-in (the default SDK 56 template enables it):
```json
{ "expo": { "experiments": { "typedRoutes": true } } }
```
Also run `bunx expo customize tsconfig.json`. This generates a git-ignored `expo-env.d.ts`, types `<Link href>` and router hooks via `Href<T>`, and gives a `Route`/`RoutePath` union of valid routes. Relative hrefs are not supported — use absolute paths. Verify optional typed-route settings against the pinned Expo Router documentation before use.

## API routes, redirects, rewrites

- **API routes**: `app/users+api.ts` exports `GET`, `POST`, etc. — server endpoints colocated with the app (require a server deployment target).
  ```ts
  export async function GET(request: Request) {
    return Response.json({ ok: true });
  }
  ```
- **Redirects / rewrites**: app config supports `redirects` and `rewrites` arrays (`source`, `destination`, `permanent`, `methods`). Confirm the exact app.json schema against current docs before shipping. The `<Redirect href>` component handles in-app redirects.

## Authentication (protected routes)

Preferred SDK 56 pattern — `<Stack.Protected guard={boolean}>` (also `Tabs.Protected`, `Drawer.Protected`):

```tsx
// app/_layout.tsx
import { Stack } from 'expo-router';
import { useSession } from '@/auth';

export default function RootLayout() {
  const { session, isLoading } = useSession();
  if (isLoading) return null; // or a splash
  return (
    <Stack>
      <Stack.Protected guard={!!session}>
        <Stack.Screen name="(app)" />
      </Stack.Protected>
      <Stack.Protected guard={!session}>
        <Stack.Screen name="sign-in" />
      </Stack.Protected>
    </Stack>
  );
}
```
When a guard flips to `false`, the user is redirected to the anchor route and that branch's history is cleared; this also covers deep links. **This is client-side gating only — always enforce authorization on the server too.**

Older alternatives still documented: redirect-in-effect, and Context + route groups (`(auth)`/`(app)`). Prefer `Protected` for new code.

## New in SDK 56–57

- **SDK 57:** `Stack.Toolbar.Badge` is now supported in header **left/right** placements and on toolbar menu icons on Android (previously center/primary placements only).
- **SDK 56:** `Stack.Toolbar` (Android toolbar buttons/menus).
- **SDK 56:** `ExperimentalStack` (Stack v5; Material headers, predictive back gesture).
- **SDK 56:** `NativeTabs` with Android customization props. `NativeTabs.Trigger` accepts `Label`, `Icon` (`sf` for iOS + `md`/`drawable` for Android, or `src`), and `Badge`; native tabs are the template default on iOS/Android, with a web fallback built from `expo-router/ui` (`Tabs`/`TabList`/`TabTrigger`/`TabSlot`).
- **SDK 56:** Web streaming SSR with metadata (`unstable_useServerRendering`), `generateMetadata()`, `createStaticLoader()` / `createServerLoader()`, route-level `<Suspense>` fallback (`SuspenseFallback` in `_layout`).

## Pitfalls

- After the 55→56 jump, run the react-navigation codemod before debugging import errors.
- Don't import from `@react-navigation/*` directly; use expo-router or its `js-*` subpaths.
- Typed routes require both the experiment flag and the customized tsconfig.
- `Protected` is not security — pair it with server-side checks.
- With typed routes on, prefer the object form for dynamic targets — `href={{ pathname: '/product/[id]', params: { id } }}` — over string interpolation, which the generated `Href` union may not accept.
