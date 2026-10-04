---
name: nextjs-app-router
description: Use when building a Next.js App Router app - RSC, Server Actions, streaming, metadata, next-intl, Drizzle, PPR, and Turbopack.
---

# Next.js App Router Production

Next.js 16 with Turbopack stable in production, partial prerendering available, and the React 19 compiler ready.

## When to use
- Building a full-stack web application (SSR plus API plus database)
- Writing an SEO-critical landing page, blog, or portfolio
- Shrinking the client JS bundle with React Server Components
- Setting up multi-language (tr/en) routing with next-intl
- Building a type-safe database layer with Drizzle and Postgres

## Core rules
- Default to Server Components — `"use client"` only where needed
- `params` and `searchParams` are `Promise<...>` — await them
- Do not put `redirect()` inside a try/catch in a Server Action
- Secret environment variables never take the `NEXT_PUBLIC_` prefix
- Middleware runs on the edge runtime — bcrypt and heavy crypto do not work there

## References
- `references/overview.md` — project structure, stack choices, Drizzle schema, next-intl routing
- `references/patterns.md` — Server versus Client Components, Server Actions, streaming and Suspense, PPR, middleware, MDX
- `references/examples.md` — code examples: page, action, route handler, i18n, Drizzle query
- `references/sources-and-confidence.md` — primary sources, version verification, confidence levels
