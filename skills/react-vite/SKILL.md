---
name: react-vite
description: Use when building or reviewing React SPAs with Vite and the TanStack ecosystem.
---

# React + Vite + TanStack — Senior SPA Playbook

Build and review **production** client-rendered React applications with Vite and, when installed, the TanStack ecosystem. Preserve type information through routes, search parameters, query keys, and runtime-validated boundaries. Open the matching `references/` file for detail. This skill composes with **`typescript`**, **`auth`**, and **`go-backend`**, and complements **`nextjs`**. Verify installed versions and prove behavior with build, tests, and browser checks.

## Choose this vs `nextjs`

| Use **react-vite** (SPA + TanStack) | Use **nextjs** (RSC/SSR) |
|---|---|
| App entirely behind login (admin, dashboard, internal tool) | Public/marketing pages needing SEO |
| Separate backend (Go/etc.) serving the API | Want server actions / unified full-stack |
| Static CDN deploy (just `dist/`) | Need SSR/SSG/PPR, ISR, image optimization |
| Want best-in-class type-safe routing | Already standardized on Next |

Need SSR but want the TanStack stack? Use **TanStack Start** (same Router/Query, adds server functions) — see `forms-tables-and-start.md`.

## Review baseline — verify installed packages

| Thing | Value |
|---|---|
| Vite | **8** (Mar 2026) — **Rolldown is the default bundler** (esbuild + Rollup removed), Oxc transformer; Node ≥ 20.19 / 22.12 |
| React plugin | **`@vitejs/plugin-react` v6** (Oxc Fast Refresh, no Babel). React Compiler via `reactCompilerPreset` + `@rolldown/plugin-babel` (opt-in) |
| React | **19.2.x** — client-side; **no RSC** in a plain Vite SPA (`use client`/`use server` are meaningless here). RSC/Server Functions stacks need at least the patched 19.2.4 line |
| Routing | **TanStack Router v1** — type-safe, file-based, `validateSearch`, `beforeLoad` guards |
| Data | **TanStack Query v5** — the data layer; never `useEffect` fetching |
| SSR option | **TanStack Start** (v1 RC) — server functions on Vite + Router; RSC is experimental |
| Forms/tables | TanStack Form v1 (Standard Schema), Table v8 (headless), Virtual v3 |
| Env | Built-ins (`MODE`, `BASE_URL`, `PROD`, `DEV`, `SSR`) plus configured client prefixes (default `VITE_`); all exposed values are public bundle data |

## Non-negotiable rules

1. **TanStack Query is the data layer — never `useEffect` + `useState` for fetching.** It gives caching, dedup, stale management, background refetch. Use `useQuery`/`useSuspenseQuery`; centralize keys with a `queryOptions` factory.
2. **Type-safe routing, end to end.** TanStack Router with the Vite plugin (`autoCodeSplitting: true`); typed `Link`/`useParams`/`useSearch`/`navigate`; validate search params with a Zod schema in `validateSearch`. No string-typed route params.
3. **Validate all external data at runtime with Zod** (API responses, search params, form input) — types are erased. Share schemas with the backend contract where possible. No `any`; follow the `typescript` skill.
4. **Auth guards in `beforeLoad` on a pathless `_authenticated` layout route** — redirect unauthenticated users before the route renders; inject `user`/tenant into router context. But a client guard is UX only — the **API must enforce authorization** (see `auth`/`go-backend`).
5. **Tokens in `HttpOnly` cookies, never `localStorage`/`sessionStorage`** (XSS exfiltration). Validate the session in `beforeLoad` via an API call; keep tenant context in router context.
6. **Route loaders own navigation-critical data.** `await ensureQueryData` only when navigation must wait. Start non-critical prefetches without claiming they stream; handle rejected promises and let the component render its own pending/error boundary.
7. **Comments: default none** — only a one-line WHY/invariant/workaround. Types and names document.
8. **Verify before claiming.** `tsc --noEmit`, lint, `vite build`, Vitest (browser mode), Playwright for flows; report what ran. Bun is the package manager.

## Operating defaults

- **Project shape:** file-based `src/routes/` (root, pathless `_authenticated` guard, route groups) + feature slices (`features/<x>/{components,queries.ts,api.ts,types.ts}`); shared `components/ui`; `lib/{http,auth,query-client,router}`.
- **Query/Router integration:** pass `queryClient` via router `context`; loaders call `context.queryClient.ensureQueryData(opts)`; components call `useSuspenseQuery(opts)`. Mutations `invalidateQueries({ queryKey })` on success; optimistic updates with `onMutate`/rollback.
- **Tables/lists:** TanStack Table v8 (headless) + TanStack Virtual v3 for large datasets (Table has no built-in virtualization — compose them).
- **Forms:** TanStack Form (Standard Schema/Zod, infers from `defaultValues`) or react-hook-form + `zodResolver` — pick one; validate on the server/API too.
- **Splitting/perf:** `autoCodeSplitting` for routes; `React.lazy` + `<Suspense>` for heavy non-route components; React Compiler (opt-in) instead of hand `useMemo`/`useCallback`; tune Query `staleTime` (long for reference data, short for transactional).

## Avoid (anti-patterns)

| Anti-pattern | Do instead |
|---|---|
| `useEffect` + `useState` data fetching | TanStack Query (`useQuery`/`useSuspenseQuery`) |
| React Router for a typed app | TanStack Router (typed routes/params/search) |
| String-typed / unvalidated search params | `validateSearch` with a Zod schema |
| Client guard treated as security | guard for UX; enforce authz in the API |
| Tokens in `localStorage` | `HttpOnly; Secure; SameSite` cookies |
| `await`-ing non-critical data in a loader (waterfall) | Await navigation-critical data; start bounded, observable prefetch for the rest |
| Create React App | Vite + TanStack Router (CRA is dead) |
| `any` / untyped API responses | Zod-validated, inferred types |
| Manual `useMemo`/`useCallback` everywhere | React Compiler (opt-in) |
| Big un-virtualized tables | Table v8 + Virtual v3 |

## Reference map

All files in `references/`, each with a table of contents.

- **`vite-and-react.md`** — Vite 8 (Rolldown/Oxc), `@vitejs/plugin-react` v6, React 19 in a SPA, React Compiler, env vars, build/deploy.
- **`tanstack-router.md`** — file-based routing, the Vite plugin + `autoCodeSplitting`, typed `Link`/params/search, `validateSearch` (Zod), `beforeLoad` auth guards, router context with `queryClient`.
- **`tanstack-query.md`** — QueryClient setup, `queryOptions` + key factories, loader + `ensureQueryData` + `useSuspenseQuery`, mutations/invalidation, optimistic updates, infinite queries.
- **`forms-tables-and-start.md`** — TanStack Form (Standard Schema), Table v8 + Virtual v3 for admin grids, and TanStack Start (SSR/server functions; when to use vs SPA vs Next).
- **`project-and-testing.md`** — project structure, auth token strategy, code splitting/perf, Vitest browser mode + `vitest-browser-react`, testing routes/loaders/queries, Playwright E2E, SPA-vs-Next decision.

## When the answer isn't here

For exact APIs or version status (Vite 8 / Rolldown, Router, Start RC), consult vite.dev / tanstack.com / Context7. For SSR/SEO use `nextjs`; for the API, `go-backend`; for auth flows, `auth`.
