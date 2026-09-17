---
name: nextjs
description: Use when building or reviewing production Next.js App Router applications.
---

# Next.js 16 + React 19 — Senior Production Playbook

Build and review **production** Next.js applications. Default to server rendering and data access when the requirement permits, ship only necessary client JavaScript, and validate and authorize every mutation. Open the matching `references/` file for detail. This skill composes with **`typescript`**, **`auth`**, **`ecommerce`**, and **`go-backend`**. Verify version-sensitive behavior against installed packages and primary documentation; prove page behavior with build and browser tests.

## Review baseline — verify installed packages

| Thing | Value |
|---|---|
| Next.js | **16.3.3** review baseline. App Router is the model; use the repository lockfile as authority |
| React | **19.2.7** review baseline; stay on a security-patched release |
| Bundler | **Turbopack is the default** for `next dev` AND `next build` (no flag). `--webpack` to opt out |
| Node | **≥ 20.9** (Node 18 dropped); TypeScript ≥ 5.1 |
| Caching | **Cache Components** — set `cacheComponents: true`; everything is **dynamic by default**, opt into caching with `"use cache"`; client navigation can preserve route state via React Activity |
| Async request APIs | `cookies()`, `headers()`, `draftMode()`, `params`, `searchParams` are **async-only** (await them; the v15 shim is gone) |
| Middleware | `middleware.ts` → **`proxy.ts`** (Node runtime). Proxy is optimistic UX only, **not** an auth boundary |
| React Compiler | 1.0 stable, **opt-in** via `reactCompiler: true` |

## Non-negotiable rules

1. **Server-first.** Fetch data and render in Server Components by default. Add `"use client"` at the **lowest** component that truly needs interactivity/browser APIs. Don't fetch data client-side where an RSC fits.
2. **Server Actions are public POST endpoints — secure every one.** Inside the action: (a) re-check authentication, (b) validate every input with a Zod schema, (c) check authorization for the specific resource (ownership/role), then mutate. Never trust client data or assume the UI is the only caller.
3. **`proxy.ts` is not security.** Do auth gating there only for UX redirects; always re-verify the session inside the page/action/route handler (CVE-2025-29927 bypassed middleware-only auth). Put real auth/data logic in a `server-only` Data Access Layer.
4. **Validate all external data at runtime** (form data, route params, search params, request bodies, webhooks) with Zod before use — types are erased at runtime. Share the schema between client (react-hook-form resolver) and server (authoritative check).
5. **Type everything; no `any`.** Use `PageProps`/typed params, `z.infer` for inputs, typed Server Action results (a discriminated union). Follow the `typescript` skill.
6. **Cache deliberately.** With `cacheComponents`, mark cacheable work `"use cache"` + `cacheLife`/`cacheTag`; wrap runtime/personalized work in `<Suspense>` (it streams). Invalidate with `updateTag` (read-your-writes after a mutation) or `revalidateTag(tag, profile)` (SWR). Never read `cookies()`/`headers()` inside ordinary `"use cache"`; check `use cache: private` / `use cache: remote` only for their documented niche cases.
7. **Never leak server code/secrets to the client.** Use `import 'server-only'` on server modules; `NEXT_PUBLIC_` only for non-secrets; return only what the UI needs from actions (never raw DB rows).
8. **Comments: default none** — only a one-line WHY/invariant/workaround. Types and names document.
9. **Verify before claiming.** `tsc --noEmit`, lint, `next build`, and Playwright for async flows; report what ran. Bun is the package manager.

## Operating defaults

- **Rendering:** static shell (cached + deterministic) + dynamic holes via `<Suspense>` = PPR, which is the default under `cacheComponents`. A runtime API outside Suspense is a build error — wrap it.
- **State:** server state → Server Components first; client cache/refetch/optimistic beyond `useOptimistic` → TanStack Query v5 (prefetch on server + `HydrationBoundary`); client UI state → Zustand v5 (`useShallow`), never in a Server Component.
- **Forms:** `react-hook-form` + `@hookform/resolvers/zod` for UX + `useActionState` calling a Server Action for the authoritative path; progressive enhancement via `<form action={...}>`.
- **Mutations → cache:** mutate in the action, then `updateTag`/`revalidateTag`/`revalidatePath`; return a typed result for `useActionState`.
- **Data fetching dedup:** wrap per-request server reads in `React.cache()`; `fetch` is auto-memoized per request.

## Avoid (anti-patterns)

| Anti-pattern | Do instead |
|---|---|
| Auth check only in `proxy.ts`/middleware | Re-verify in page/action/route + a `server-only` DAL |
| Server Action without auth + Zod + authz | Gate every action: authenticate → validate → authorize → mutate |
| `"use client"` high in the tree | Push it to the leaf that needs interactivity |
| Client-side `useEffect` data fetching where RSC fits | Fetch in a Server Component (or TanStack Query when a client cache is needed) |
| Reading `cookies()`/`headers()` inside `"use cache"` | Read outside, pass as args; wrap runtime work in `<Suspense>` |
| Returning raw DB records from actions/handlers | Return only the fields the UI needs |
| New single-argument `revalidateTag(tag)` code | Prefer `revalidateTag(tag, profile)` for explicit SWR semantics or `updateTag(tag)` for read-your-writes; preserve legacy behavior only deliberately |
| Pages Router / `getServerSideProps` / `next/head` for new apps | App Router + RSC + `generateMetadata` |
| `images.domains`, new `next/legacy/image` use, `next lint`, AMP | `images.remotePatterns`, `next/image`, eslint/biome directly; migrate deprecated legacy image use; AMP is removed |
| Tokens in `localStorage` | `HttpOnly` cookies (see `auth` skill) |

## Reference map

All files in `references/`, each with a table of contents.

- **`framework-and-react.md`** — Next 16 versions/features, Turbopack, Cache Components flag, React 19/19.2 APIs (`use`, `useActionState`, `useOptimistic`, `useFormStatus`, ref-as-prop, `Activity`, `useEffectEvent`), React Compiler, removed/deprecated APIs.
- **`app-router-and-rendering.md`** — file conventions (layout/page/loading/error/route/template/default, parallel & intercepting routes), the RSC↔Client boundary, `"use server"` placement, `server-only`/`client-only`.
- **`caching-and-data.md`** — Cache Components model, `"use cache"`, `cacheLife` profiles, `cacheTag`, `revalidateTag`/`updateTag`/`revalidatePath`/`refresh`, Suspense streaming, request memoization.
- **`server-actions-and-forms.md`** — Server Action definition + the full security model, the Data Access Layer pattern, forms with react-hook-form + Zod + `useActionState`, typed results.
- **`state-and-testing.md`** — RSC vs TanStack Query v5 vs Zustand v5 decision and patterns; Vitest (sync components only) + Playwright (async/E2E).
- **`routing-runtime-and-performance.md`** — route handlers, `proxy.ts`, edge vs node, `next/image` & `next/font`, dynamic import, bundle analysis, RSC payload, multi-tenant routing + next-intl i18n.

## When the answer isn't here

For exact APIs or version-sensitive behavior, fetch current docs (nextjs.org, react.dev, the library's docs, or Context7) before answering. For backend/API, auth, and DB specifics, use the `go-backend`, `auth`, and `postgres` skills.
