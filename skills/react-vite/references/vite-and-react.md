# Vite & React (SPA)

## Contents
- Vite 8
- @vitejs/plugin-react v6
- React 19 in a SPA
- React Compiler
- Env vars
- Build & deploy

## Vite 8

Current review major (released 2026-03-12). **Rolldown** is the default bundler and **Oxc** is the transformer. Verify Node requirements and installed plugin compatibility from the active Vite documentation and lockfile. Published speedups are repository- and environment-dependent; benchmark cold and warm builds on the target. Sources: [Vite 8](https://vite.dev/blog/announcing-vite8), [Vite 7](https://vite.dev/blog/announcing-vite7).
- A compat layer auto-maps most `esbuild`/`rollupOptions` config; complex `manualChunks` → Rolldown `advancedChunks`.
- Install grows ~15 MB (lightningcss + Rolldown bundled).
- `rolldown-vite` (the Vite 7 opt-in) is now just a migration stepping stone.

```ts
// vite.config.ts
import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import { tanstackRouter } from '@tanstack/router-plugin/vite';
export default defineConfig({
  plugins: [
    tanstackRouter({ target: 'react', autoCodeSplitting: true }),
    react(),   // must come AFTER tanstackRouter
  ],
});
```

## @vitejs/plugin-react v6

Uses **Oxc** for React Refresh (Babel removed) — default recommendation, smaller install. `@vitejs/plugin-react-swc` still exists but is no longer the fast path.

## React 19 in a SPA

React 19.2.x, client-side. **No RSC** — `use client`/`use server` are meaningless in a plain Vite SPA; those require a supporting server framework. If RSC or Server Functions are added through another stack, verify the latest patched React line and current advisories from the installed lockfile and primary sources. Relevant client features include `use()`, Actions/`useTransition`, `useOptimistic`, ref as prop, and `useFormStatus`; choose data primitives from the actual architecture.

## React Compiler

1.0 stable (Oct 2025) — auto-memoization, opt-in. With Vite 8 / plugin-react v6:
```ts
import react, { reactCompilerPreset } from '@vitejs/plugin-react';
import babel from '@rolldown/plugin-babel';
export default defineConfig({ plugins: [react(), babel({ presets: [reactCompilerPreset()] })] });
```
Needs `@rolldown/plugin-babel`, `babel-plugin-react-compiler@1.0.0`, `@babel/core` (Babel is explicit opt-in only). Pin the compiler version; needs good test coverage. ESLint rules in `eslint-plugin-react-hooks` `recommended-latest`.

## Env vars

Vite exposes built-ins such as `MODE`, `BASE_URL`, `PROD`, `DEV`, and `SSR`. User variables matching `envPrefix` reach the client bundle; the default prefix is `VITE_`. Treat every exposed value as public and type the application-specific keys:
```ts
// src/vite-env.d.ts
interface ImportMetaEnv { readonly VITE_API_URL: string; readonly VITE_TENANT_ID: string }
interface ImportMeta { readonly env: ImportMetaEnv }
```
`import.meta.env.VITE_API_URL` is typed. A custom `envPrefix` changes what is exposed, so audit configuration as well as names. Never place secrets under a client prefix or inject them through `define`.

## Build & deploy

`vite build` → `dist/`. `autoCodeSplitting` creates route lazy boundaries, but final chunk topology remains a bundler decision and must be measured. Deploy `dist/` to a static host with a catch-all rewrite to `index.html` for client routing:
```toml
# netlify.toml
[[redirects]]
  from = "/*"
  to = "/index.html"
  status = 200
```
Bundle analysis with `rollup-plugin-visualizer` may need a Rolldown-compatible version on Vite 8 — verify. For SSR, use TanStack Start (Node/serverless adapters) — see `forms-tables-and-start.md`.

Set an explicit content-security policy, immutable caching for content-hashed assets, no-cache semantics for `index.html`, source-map publication policy, SPA fallback rules that exclude APIs/assets, and a tested rollback. A successful local build does not prove CDN headers or browser behavior.
