# App Router & Rendering

## Contents
- File conventions
- Parallel & intercepting routes
- RSC ↔ Client boundary
- "use server" placement
- server-only / client-only

## File conventions

Under `app/`:

| File | Purpose |
|---|---|
| `layout.tsx` | persistent wrapper; does not rerender on navigation |
| `page.tsx` | route UI; `params`/`searchParams` are async props |
| `loading.tsx` | Suspense fallback during navigation |
| `error.tsx` | segment error boundary (**must be a Client Component**) |
| `not-found.tsx` | rendered by `notFound()` |
| `route.ts` | API route handler (`GET`/`POST`/…) |
| `template.tsx` | like layout but remounts on every navigation |
| `default.tsx` | fallback for parallel-route slots (**required** for every `@slot` in 16) |
| `proxy.ts` | request interception (formerly `middleware.ts`), Node runtime |

```tsx
// app/products/[id]/page.tsx — async Server Component
export default async function ProductPage({ params }: PageProps<'/products/[id]'>) {
  const { id } = await params;            // params is async in 16
  const product = await db.product.find(id);
  return <ProductView product={product} />;
}
```

## Parallel & intercepting routes

- **Parallel** (`@slot`): render multiple pages in one layout simultaneously; every slot needs a `default.tsx` (build fails otherwise).
- **Intercepting** (`(.)`, `(..)`, `(...)`): intercept a navigation to render it in an overlay (e.g. a modal showing `/photo/1` over `/feed` while the URL reflects the photo).

## RSC ↔ Client boundary

```tsx
// Server Component (default): async, DB/FS/env access, no hooks/handlers
export default async function Page() { const data = await load(); return <View data={data} />; }

// Client Component: interactivity, browser APIs, hooks — not async at top level
'use client';
export function AddToCart({ id }: { id: string }) {
  const [added, setAdded] = useState(false);
  return <button onClick={() => add(id)}>Add</button>;
}
```
**Rule:** put `"use client"` on the **lowest** component that needs state/effects/handlers/browser APIs. Everything a client component imports becomes part of the client bundle. Server Components can render client components and pass serializable props (and `children`).

## "use server" placement

Two valid spots:
```tsx
// 1. Inline in a Server Component (colocated)
export default function Page() {
  async function create(fd: FormData) { 'use server'; /* ... */ }
  return <form action={create}>…</form>;
}
```
```ts
// 2. File-level in a dedicated actions file (reusable from Client Components)
'use server';
export async function createPost(fd: FormData) { /* ... */ }
```
You can **consume** a Server Action from a Client Component but cannot **define** one inside it. See `server-actions-and-forms.md` for the security model.

## server-only / client-only

```ts
import 'server-only';   // throws at build if imported into the client bundle
export async function getSecretConfig() { /* DB / secret access */ }
```
```ts
import 'client-only';   // throws if imported on the server
export function track(e: string) { /* browser API */ }
```
These are the primary guardrails against leaking server logic/secrets to the client. Put DB/auth/secret modules behind `server-only`.
