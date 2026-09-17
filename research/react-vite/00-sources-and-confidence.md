# React + Vite + TanStack Research — Sources & Confidence

Evidence base for `../../skills/react-vite/`. Researched May 2026 against official sources. This is the Vite SPA stack, distinct from `nextjs` (RSC/SSR).

## Confidence summary

**High confidence (verified):**
- **Vite 8** stable (2026-03-12): **Rolldown is the default bundler** (esbuild + Rollup removed), Oxc transformer, Node ≥ 20.19/22.12. Vite 7 (Jun 2025) introduced the `rolldown-vite` opt-in.
- `@vitejs/plugin-react` **v6** — Oxc Fast Refresh, Babel removed; React Compiler via `reactCompilerPreset` + `@rolldown/plugin-babel`.
- React **19.2**; React Compiler **1.0** (Oct 2025, opt-in).
- **TanStack Router** v1 (1.170.x) — type-safe routing, file-based, Vite plugin `autoCodeSplitting`, `validateSearch` (Standard Schema/Zod), `beforeLoad` guards, router context with `queryClient`.
- **TanStack Query v5** — `queryOptions`, loader `ensureQueryData` + `useSuspenseQuery`, mutations/invalidation/optimistic, infinite queries.
- **TanStack Form v1** (Mar 2025, Standard Schema native); **Table v8** (headless, no built-in virtualization); **Virtual v3**.
- **TanStack Start** — v1 **Release Candidate** (Sep 2025), shipping continuous `1.x`; stable API but no formal "v1.0 stable" announcement as of May 2026.
- Vitest Browser Mode + `vitest-browser-react` as the current component-test approach; env `VITE_` prefix + `import.meta.env`.

**Opinion (grounded):**
- Vite SPA + TanStack for behind-login apps/admin/dashboards; Next.js for SEO/SSR; TanStack Start for SSR within the TanStack stack.
- TanStack Router over React Router for type safety; TanStack Query over `useEffect` fetching.
- HttpOnly cookies over `localStorage` for tokens.

**Unverified / verify before relying:**
- `rollup-plugin-visualizer` compatibility with Vite 8 / Rolldown.
- TanStack Start deployment-adapter status per target (Cloudflare/Lambda).
- `@tanstack/react-router-with-query` helper API; `splitVendorChunkPlugin` vs Rolldown `advancedChunks` on Vite 8.
- TanStack Start formal v1.0-stable date.

## Key sources

[Vite 8](https://vite.dev/blog/announcing-vite8) · [Vite 7](https://vite.dev/blog/announcing-vite7) · [Vite env](https://vite.dev/guide/env-and-mode) · [plugin-react README](https://github.com/vitejs/vite-plugin-react) · [React Compiler 1.0](https://react.dev/blog/2025/10/07/react-compiler-1) · [TanStack Router](https://tanstack.com/router/latest) · [TanStack Query](https://tanstack.com/query/latest) · [TanStack Start RC](https://tanstack.com/blog/announcing-tanstack-start-v1) · [TanStack Form v1](https://tanstack.com/blog/announcing-tanstack-form-v1) · [TanStack Table v8](https://tanstack.com/table/v8) · [TanStack Virtual v3](https://tanstack.com/virtual/v3) · [Vitest Browser Mode](https://vitest.dev/guide/browser/)

## Honesty note

No project was scaffolded, built, or run during research. The skill instructs the agent to run `vite build` + Vitest + Playwright and report actual results, and to verify Vite 8/Rolldown and TanStack Start RC status against current docs.
