# Forms, Tables & TanStack Start

## Contents
- TanStack Form
- TanStack Table v8
- TanStack Virtual v3
- TanStack Start (SSR)

## TanStack Form

v1 (stable, Mar 2025). Standard Schema native (pass Zod/Valibot/ArkType directly), full inference from `defaultValues`, no generic noise, async validation with debounce + AbortSignal.
```tsx
import { useForm } from '@tanstack/react-form';
import { z } from 'zod';
const schema = z.object({ email: z.email(), age: z.number().gte(18) });
const form = useForm({
  defaultValues: { email: '', age: 0 },
  validators: { onChange: schema },
  onSubmit: async ({ value }) => { await createUser(value); },   // value typed from defaults
});
// <form.Field name="email" children={(f) => (<input value={f.state.value}
//   onChange={(e)=>f.handleChange(e.target.value)} onBlur={f.handleBlur} />)} />
```
vs **react-hook-form**: RHF has broader adoption and a battle-tested `zodResolver`; TanStack Form fits an all-TanStack stack with cleaner inference. Pick one; validate on the server too.

## TanStack Table v8

Headless (you own the markup) — sorting/filtering/pagination for admin grids:
```tsx
const table = useReactTable({
  data, columns,
  state: { sorting }, onSortingChange: setSorting,
  getCoreRowModel: getCoreRowModel(),
  getSortedRowModel: getSortedRowModel(),
  getFilteredRowModel: getFilteredRowModel(),
  getPaginationRowModel: getPaginationRowModel(),
});
// render table.getHeaderGroups() / table.getRowModel().rows with flexRender(...)
```
`ColumnDef<T>[]` is typed to your row type.

## TanStack Virtual v3

Table has **no** built-in virtualization — compose Virtual for large datasets (> ~200 rows):
```tsx
const v = useVirtualizer({ count: rows.length, getScrollElement: () => parentRef.current, estimateSize: () => 48, overscan: 5 });
// render only v.getVirtualItems(); position each with transform: translateY(item.start)
```

## TanStack Start (SSR)

Full-stack SSR framework on Vite + Router. **Status: v1 Release Candidate (announced Sep 2025)**; current docs still mark Start as RC. Production-deployable if you accept that nuance; no formal "v1.0 stable" announcement was verified. Sources: [Start v1 RC](https://tanstack.com/blog/announcing-tanstack-start-v1), [overview](https://tanstack.com/start/latest/docs/framework/react/overview).

Adds over a plain SPA: full-document SSR + streaming, **type-safe server functions** (`createServerFn`), API routes, and experimental opt-in RSC. Same Router + Query you already use.

When to use:
- **Plain Vite SPA** — app fully behind auth, you have a separate backend (Go), static deploy. (Most admin/internal tools.)
- **TanStack Start** — need SSR for first-paint/SEO on some pages, or want type-safe server functions without a separate backend project.
- **Next.js** — heavy SEO/marketing, mature RSC needed now, large team already on Next, Vercel platform features. (See the `nextjs` skill.)

Deploy: Start emits a server bundle (Node/serverless/Cloudflare adapters via Nitro) — verify the specific adapter's status against current Start docs.
