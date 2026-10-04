# React Vite SPA — Structure and Stack

## New project

```bash
# With the shadcn preset (recommended)
bunx --bun shadcn@latest init --preset b0 --base base --template vite --monorepo

# Manual
bun create vite my-app -- --template react-ts
cd my-app
bun add @tanstack/react-router @tanstack/react-query
bun add -D @tanstack/router-plugin @tanstack/router-devtools
bun add react-hook-form @hookform/resolvers zod
bun add -D tailwindcss @tailwindcss/vite
bun add class-variance-authority clsx tailwind-merge lucide-react
```

## Folder structure — simple (landing page, portfolio)

```
src/
├── routes/
│   ├── __root.tsx        # layout and providers
│   ├── index.tsx
│   ├── about.tsx
│   └── contact.tsx
├── components/
│   ├── ui/               # shadcn - leave as generated
│   ├── Hero.tsx
│   └── Footer.tsx
├── hooks/
├── lib/
│   ├── utils.ts
│   └── i18n.tsx
├── assets/
├── main.tsx
├── router.tsx
└── styles.css
```

## Folder structure — enterprise (admin panel, dashboard)

```
src/
├── app/
│   ├── App.tsx
│   └── main.tsx
├── features/
│   ├── auth/
│   │   ├── api/          # react-query hooks, mutations
│   │   ├── components/   # login form, logout button
│   │   ├── hooks/        # useAuth, useSession
│   │   ├── types.ts
│   │   └── index.ts      # public API export
│   ├── dashboard/
│   ├── orders/
│   └── security/
├── shared/
│   ├── components/       # DataTable, DateRangePicker
│   ├── services/         # api client
│   ├── lib/
│   └── utils/
└── mocks/                # MSW handlers
```

**Rule:** a feature exports only through `index.ts`. Features import each other through `feature/index`. Anything shared across features belongs in `shared/`.

## Vite config

```ts
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import { TanStackRouterVite } from "@tanstack/router-plugin/vite";
import tailwindcss from "@tailwindcss/vite";

export default defineConfig({
  plugins: [
    TanStackRouterVite({ autoCodeSplitting: true }),
    react(),
    tailwindcss(),
  ],
  build: {
    sourcemap: true,
    rollupOptions: {
      output: {
        manualChunks: {
          vendor: ["react", "react-dom"],
          tanstack: ["@tanstack/react-query", "@tanstack/react-router"],
        },
      },
    },
  },
  server: { port: 5173, host: true },
});
```

## Recommended stack

| Area | Tool |
|---|---|
| Build | Vite 7+, `@tailwindcss/vite` |
| Routing | TanStack Router v1 (file-based, type-safe) |
| Data | TanStack Query v5 |
| Forms | react-hook-form with Zod |
| UI | shadcn/ui, Radix, Tailwind 4 |
| Icons | lucide-react |
| Motion | Framer Motion or GSAP |
| Toast | sonner |
| Virtual list | @tanstack/react-virtual |
| Drag and drop | @dnd-kit/core with sortable |
| State | Zustand (client), TanStack Query (server) |
| Testing | Vitest, Testing Library, MSW |
| End to end | Playwright |
| Lint | oxlint with oxfmt, or ESLint with Prettier |

## Common traps

1. **Context where Zustand or Query belongs** — server state goes to Query, global client state to Zustand. Context re-renders every consumer when it changes.
2. **Fetching in `useEffect`** — an anti-pattern once TanStack Query is present.
3. **Mapping a large list** — virtualise beyond a few hundred rows.
4. **Form state in Context** — react-hook-form is uncontrolled; keep it out of Context.
5. **Inconsistent query keys** — use a `queryOptions` helper as the single source.
6. **`useEffect` instead of a route loader** — a TanStack Router loader avoids the request waterfall.
7. **Monolithic components** — split once a component approaches 300 lines.
8. **Undefined environment variables** — validate them at runtime with Zod.
