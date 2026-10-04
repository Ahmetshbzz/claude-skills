# Sources and confidence

Last primary-source review: 2026-09-19. Router and query library APIs change between majors; read the installed versions from the lockfile.

## Primary sources

- [TanStack Router](https://tanstack.com/router/latest) — type-safe routing, loaders, and search param schemas.
- [TanStack Query](https://tanstack.com/query/latest) — caching, mutation, and invalidation semantics.
- [Vite guide](https://vite.dev/guide/) — build, code splitting, and environment variable handling.
- [Zod](https://zod.dev/) — runtime validation for environment and API payloads.
- [MDN — prefers-reduced-motion](https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-reduced-motion) — the accessibility media query.

## Confidence

- **High** — observed in a production build, including the initial load and a client-side navigation.
- **Medium** — working in development; production chunking or prerender behaviour was not examined.
- **Low** — a caching, bundle-size, or performance claim made without a build or profile to back it.

## Reverification triggers

A Vite, React, Router, or Query major upgrade, a change to route loader or prefetch behaviour, and any change in environment variable handling. Validate environment variables at startup, not at first use.
