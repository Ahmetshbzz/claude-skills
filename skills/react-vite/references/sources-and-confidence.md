# Sources and confidence

Last primary-source review: 2026-08-27. Verify installed Vite, React, TanStack, Vitest, browser, and deployment versions from the Bun lockfile.

## Primary sources

- [Vite 8 announcement](https://vite.dev/blog/announcing-vite8) — current major baseline at review time.
- [Vite environment variables](https://vite.dev/guide/env-and-mode) — built-ins, prefixes, and exposure.
- [Vite production build](https://vite.dev/guide/build) — deployment and preload-error behavior.
- [Vite server options](https://vite.dev/config/server-options) — development host, CORS, and network controls.
- [TanStack Router code splitting](https://tanstack.com/router/latest/docs/guide/automatic-code-splitting) — current route splitting semantics.
- [TanStack Query](https://tanstack.com/query/latest/docs/framework/react/overview) — data cache and cancellation behavior.
- [TanStack Start](https://tanstack.com/start/latest/docs/framework/react/overview) — current framework status.
- [Vitest Browser Mode](https://vitest.dev/guide/browser/) and [React browser API](https://vitest.dev/api/browser/react) — semantic browser testing.

## Confidence

- High: locked build/test and target-browser evidence.
- Medium: official library docs not yet exercised with the project's router/query configuration.
- Low: bundle size, code-split shape, freshness, or performance without measured output and runtime tests.
- Reverify on Vite/TanStack/React/Vitest patches, browser support, CDN caching, and API auth topology changes.
