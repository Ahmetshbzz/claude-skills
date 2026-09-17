# Caching & Data (Cache Components)

## Contents
- The mental model
- `use cache`
- `cacheLife` profiles
- `cacheTag`
- Revalidation: revalidateTag / updateTag / revalidatePath / refresh
- Streaming with Suspense
- Request memoization

## The mental model

With `cacheComponents: true`, **everything is dynamic by default** (executes at request time). You opt into caching explicitly. Three primitives:

| Primitive | Effect |
|---|---|
| `"use cache"` on a fn/component | caches its return; part of the static shell |
| `<Suspense>` around runtime work | fallback in the shell; content streams at request time |
| deterministic sync code (no runtime APIs) | auto-prerendered into static HTML |

A runtime API (`cookies()`, `headers()`, `searchParams`) used **outside** `<Suspense>` is a build error ("uncached data accessed outside of Suspense"). This static-shell + dynamic-holes split **is** PPR — the default now (the `experimental.ppr` flag is gone).

## `use cache`

```tsx
// function-level
export async function getProducts(category: string) {
  'use cache';
  cacheLife('hours');
  cacheTag(`products-${category}`);
  return db.product.findMany({ where: { category } });
}
```
Cache key = build ID + function ID + serialized args (incl. closed-over vars). **Cannot** read `cookies()`/`headers()`/`searchParams` inside ordinary `"use cache"` — read them outside and pass as arguments. For niche per-user or runtime cache cases, check the documented `use cache: private` / `use cache: remote` variants before using them. Args/returns must be serializable (primitives, plain objects, arrays, Date/Map/Set/TypedArray); `children`/actions pass through without introspection.

## `cacheLife` profiles

| Profile | stale | revalidate | expire | Use |
|---|---|---|---|---|
| `default` | 5m | 15m | never by default | general cached data; set a hard expiry when the domain requires one |
| `seconds` | 30s | 1s | 1m | near-real-time (excluded from prerender → dynamic hole) |
| `minutes` | 5m | 1m | 1h | feeds, news |
| `hours` | 5m | 1h | 1d | inventory |
| `days` | 5m | 1d | 1w | articles |
| `weeks` | 5m | 1w | 30d | slower-changing content |
| `max` | 5m | 30d | 1y | legal/archive |

`stale` controls the client router cache (min 30s enforced); `revalidate` triggers background regen; `expire` is the hard TTL. Custom profiles via `next.config.ts` `cacheLife: { biweekly: {...} }`.

## `cacheTag`

Tag cached entries so you can invalidate them precisely after a mutation. Combine with `cacheLife`. Tags can be dynamic (`products-${id}`).

## Revalidation

| Function | Where | Semantics |
|---|---|---|
| `revalidateTag(tag, profile)` | actions, route handlers | SWR — serve stale now, regenerate in background. Prefer an explicit profile for new code; the single-argument form retains legacy behavior |
| `updateTag(tag)` | **actions only** | read-your-writes — expire + immediately refetch (use after a mutation the user must see) |
| `revalidatePath(path)` | actions, route handlers | invalidate a URL path |
| `refresh()` | **actions only** | refresh the client router for uncached data |

```ts
'use server';
import { updateTag, revalidateTag } from 'next/cache';
export async function publish(id: string) { await db.post.publish(id); revalidateTag('posts', 'max'); }
export async function updateProfile(id: string, d: Input) { await db.user.update(id, d); updateTag(`user-${id}`); }
```

## Streaming with Suspense

```tsx
async function Catalog() { 'use cache'; cacheLife('hours'); cacheTag('catalog'); return <List items={await getItems()} />; }
async function Recommendations() { const uid = (await cookies()).get('uid')?.value; return <Recs items={await getRecs(uid)} />; }

export default function Page() {
  return (<>
    <Catalog />                                   {/* in static shell */}
    <Suspense fallback={<Skeleton/>}><Recommendations /></Suspense>  {/* streams */}
  </>);
}
```

## Request memoization

`fetch()` with the same URL+options is deduped within a request. For non-fetch reads, wrap in `React.cache()`:
```ts
import { cache } from 'react';
export const getCurrentUser = cache(async () => db.user.byToken((await cookies()).get('session')?.value));
```
Calling `getCurrentUser()` in a layout and a page → one query per request.
