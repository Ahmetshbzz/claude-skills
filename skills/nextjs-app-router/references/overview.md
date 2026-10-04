# Next.js App Router — Overview

## New project

```bash
bunx --bun shadcn@latest init --preset b0 --base base --template next --monorepo

# Manual
bun create next-app my-app --app --typescript --tailwind --src-dir
bun add drizzle-orm postgres next-intl next-themes zod
bun add -D drizzle-kit @types/node
```

## Project structure

```
src/
├── app/
│   ├── [locale]/
│   │   ├── layout.tsx
│   │   ├── page.tsx
│   │   ├── blog/[slug]/page.tsx
│   │   └── (auth)/
│   │       ├── login/page.tsx
│   │       └── signup/page.tsx
│   ├── api/webhooks/stripe/route.ts
│   ├── layout.tsx
│   ├── not-found.tsx
│   └── global-error.tsx
├── components/
│   ├── ui/                        # shadcn
│   └── features/
├── lib/
│   ├── db/                        # drizzle schema and client
│   ├── auth.ts
│   └── utils.ts
├── messages/
│   ├── tr.json
│   └── en.json
├── i18n/
│   ├── routing.ts
│   └── request.ts
└── middleware.ts
```

## Server versus Client Component

| Use case | Component type |
|---|---|
| Data fetching (database, API) | Server |
| SEO metadata | Server |
| Hooks (`useState`, `useEffect`) | Client |
| Browser APIs (`localStorage`) | Client |
| Event handlers (`onClick`) | Client |
| Animation libraries (Framer Motion) | Client |

## Recommended stack

- Framework: Next.js 16, Turbopack, React 19 Compiler
- Styling: Tailwind CSS 4 with shadcn/ui
- Database: Postgres with Drizzle ORM and drizzle-kit
- Cache and queue: Redis
- Auth: Auth.js with a Drizzle adapter, or a hosted provider
- i18n: next-intl
- Theme: next-themes
- Forms: react-hook-form with Zod
- Email: Resend with react-email
- Error tracking: Sentry
- Payments: Stripe
- Deployment: Vercel, or Docker behind nginx
