# shadcn/ui Design System — Setup and Architecture

## Choosing the primitive library

| Library | When to use it |
|---|---|
| **Radix UI** | The shadcn default: most mature, widest ecosystem. Unified `radix-ui` package |
| **Base UI** | From the MUI team: modern API, smaller footprint. Reached 1.0 stable |
| **Ark UI** | From the Chakra team, built on Zag state machines. Cross-framework ports exist |
| **Headless UI** | From the Tailwind team, a small set. Not enough for large projects |

**Decision:**
- Maximum components and community → Radix
- Modern API and a lighter bundle → Base UI
- Cross-framework with state debugging → Ark UI

The shadcn CLI installs Radix by default, but the generated components are primitive-agnostic — the same patterns work with any of them.

## Monorepo strategy

### Copy-paste per app (the shadcn default)

```
apps/
├── web/src/components/ui/button.tsx   # editable
├── admin/src/components/ui/button.tsx # duplicated, free to diverge
```

For a single app, or when the apps' UI genuinely needs to diverge.

### Shared package `@org/ui`

```
packages/
├── ui/src/
│   ├── button.tsx
│   ├── dialog.tsx
│   └── index.ts
└── ui-shared/src/
    ├── data-table.tsx
    └── empty-state.tsx
apps/
├── web/      "@org/ui": "workspace:*"
└── admin/    "@org/ui": "workspace:*"
```

For a multi-app monorepo that needs one consistent design system.

**Tailwind 4 in a monorepo — the critical part:**

```css
/* apps/web/src/app/globals.css */
@import "tailwindcss";
@source "../../../../packages/ui/src";
@source "../../../../packages/ui-shared/src";
```

Without those directives, Tailwind classes inside the workspace packages are never emitted into the CSS — the component renders and appears unstyled.

## Setup

```bash
# Vite monorepo
bunx --bun shadcn@latest init --preset b0 --base base --template vite --monorepo

# Next.js monorepo
bunx --bun shadcn@latest init --preset b0 --base base --template next --monorepo

# Add components
bunx --bun shadcn@latest add button form dialog dropdown-menu sonner
```

## components.json

```json
{
  "$schema": "https://ui.shadcn.com/schema.json",
  "style": "new-york",
  "rsc": false,
  "tsx": true,
  "tailwind": {
    "css": "src/styles.css",
    "baseColor": "zinc",
    "cssVariables": true
  },
  "aliases": {
    "components": "@/components",
    "utils": "@/lib/utils",
    "ui": "@/components/ui",
    "lib": "@/lib",
    "hooks": "@/hooks"
  },
  "iconLibrary": "lucide"
}
```

## Recommended stack

| Area | Tool |
|---|---|
| Primitives | Radix UI, Base UI, or Ark UI |
| Styling | Tailwind CSS 4 |
| Variants | class-variance-authority |
| Merge | tailwind-merge with clsx, wrapped as `cn()` |
| Icons | lucide-react |
| Toasts | sonner |
| Drawer | vaul |
| Command palette | cmdk |
| OTP input | input-otp |
| Date picker | react-day-picker |
| Charts | recharts for simple charts, visx for complex ones |
| Rich text | Lexical or TipTap |
| Carousel | embla-carousel-react |
| Tables | TanStack Table with the shadcn DataTable |
| Resizable | react-resizable-panels |
