---
name: shadcn-ui-design-system
description: Use when working with shadcn/ui and Tailwind 4 - primitives, cva variants, theme tokens, dark mode, accessibility, and cn() class merging.
---

# shadcn/ui Design System (Tailwind 4)

The shadcn copy-paste philosophy: not a library but your own code. Headless primitive plus Tailwind styling plus cva variants.

## When to use
- Writing a new UI component (Button, Dialog, Form, DataTable)
- Establishing design system tokens (colour, radius, dark mode)
- Starting a monorepo or single app with `shadcn init`
- Building primitives with accessible keyboard navigation, ARIA, and focus rings
- Setting up a `@org/ui` shared package strategy in a monorepo

## Core principles
- `components/ui/*` is your own file — edit it directly, do not write wrappers
- Merge classes with `cn()`: `twMerge` plus `clsx`
- No Tailwind arbitrary values — use theme tokens
- Compose with `asChild`: `<Button asChild><Link /></Button>`
- OKLCH colour space rather than HSL for dark mode

## References
- `references/overview.md` — primitive choice (Radix, Base UI, Ark UI), monorepo strategy, setup, token system
- `references/patterns.md` — cn(), cva variants, asChild, form integration, theme switching, accessibility checklist, responsive
- `references/examples.md` — Button, Dialog, Form, and DataTable code examples
- `references/sources-and-confidence.md` — primary sources, version verification, confidence levels
