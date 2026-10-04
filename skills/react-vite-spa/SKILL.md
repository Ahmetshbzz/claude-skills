---
name: react-vite-spa
description: Use when building a React SPA with Vite - TanStack Router and Query, feature folders, code splitting, forms with Zod, WebSocket, and virtual lists.
---

# React + Vite SPA Production

An enterprise SPA with React 19, Vite, TanStack Router, and TanStack Query. Patterns shared from landing page to admin panel.

## When to use
- You do not need SEO or SSR, so an SPA is the right shape
- Building a dashboard, admin panel, or internal tool
- Setting up type-safe routing with TanStack Router
- Moving to a feature-based folder structure
- You need optimistic updates, virtual lists, or drag and drop

## Core principles
- Server state in TanStack Query, client state in Zustand — not Context
- Fetch in route loaders rather than `useEffect`, so there is no waterfall
- A `queryOptions()` helper as the single source, making prefetch and invalidate safe
- `@tanstack/react-virtual` instead of a naive list beyond a few hundred rows
- Validate environment variables at runtime with Zod

## References
- `references/overview.md` — project structure (simple and enterprise), stack choices, build optimisation
- `references/patterns.md` — router, TanStack Query, mutations, forms, WebSocket, i18n, environment
- `references/examples.md` — code examples: route, query options, optimistic update, form, virtual list, dnd-kit
- `references/sources-and-confidence.md` — primary sources, version verification, confidence levels
