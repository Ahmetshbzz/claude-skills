# Routing, Runtime & Performance

## Contents
- Route handlers
- proxy.ts (formerly middleware)
- Edge vs Node runtime
- next/image & next/font
- Dynamic import & bundle analysis
- RSC payload
- Multi-tenant routing & i18n

## Route handlers

```ts
// app/api/posts/route.ts
import { NextRequest, NextResponse } from 'next/server';
export async function GET(req: NextRequest) {
  const page = Number(req.nextUrl.searchParams.get('page') ?? '1');
  return NextResponse.json(await db.post.page(page));
}
export async function POST(req: NextRequest) {
  const s = await auth(); if (!s?.user) return NextResponse.json({ error: 'unauthorized' }, { status: 401 });
  const parsed = PostSchema.safeParse(await req.json());
  if (!parsed.success) return NextResponse.json({ errors: parsed.error.flatten() }, { status: 422 });
  return NextResponse.json(await db.post.create({ data: { ...parsed.data, authorId: s.user.id } }), { status: 201 });
}
```
Under `cacheComponents`, GET handlers follow the same prerender model and can use `"use cache"`.

## proxy.ts (formerly middleware)

Runs on the **Node runtime**; `middleware.ts` (edge) is deprecated. Use it for optimistic redirects, rewrites, i18n, tenant routing — **not** as an auth boundary.
```ts
import { NextResponse, type NextRequest } from 'next/server';
export function proxy(req: NextRequest) {
  const { pathname } = req.nextUrl;
  if (pathname.startsWith('/dashboard') && !req.cookies.get('session')) {
    return NextResponse.redirect(new URL('/login', req.url));   // UX only — re-verify in the page/action
  }
  return NextResponse.next();
}
export const config = { matcher: ['/((?!_next/static|_next/image|favicon.ico).*)'] };
```
Config rename: `skipMiddlewareUrlNormalize` → `skipProxyUrlNormalize`.

## Edge vs Node runtime

| | proxy.ts (Node) | middleware.ts (Edge, deprecated) | Route handler |
|---|---|---|---|
| Node APIs | full | none | full (Node) / none (Edge) |
| cold start | slower | near-zero | depends |
| bundle limit | none | 1 MB | none |

Route handler edge opt-in: `export const runtime = 'edge';`.

## next/image & next/font

`next/image` — responsive `srcset`, WebP/AVIF, lazy load, CLS prevention. Next 16 changes: `minimumCacheTTL` default 60s→4h; `qualities` default `[75]`; `maximumRedirects` 3; `images.domains` deprecated → `remotePatterns`; local images with query strings must use `images.localPatterns.search`; default `imageSizes` no longer includes `16`.
```ts
const config: NextConfig = { images: { remotePatterns: [{ protocol: 'https', hostname: 'cdn.example.com', pathname: '/assets/**' }] } };
```
`next/font` self-hosts font assets at build time and can reduce layout shift when fallback metrics and loading behavior are configured correctly. Verify the emitted CSS and measure CLS in the target browser.

## Dynamic import & bundle analysis

```tsx
const HeavyChart = dynamic(() => import('./heavy-chart'), { loading: () => <Skeleton/>, ssr: false });
```
Analyze with `next experimental-analyze` (16.1+, Turbopack-native): per-route sizes, import chains across the server/client boundary.

## RSC payload

Keep RSC payloads small: return only needed fields, avoid passing large objects from Server Components to Client Components, prefer measured Suspense streaming over a large initial payload, and use supported taint APIs as defense-in-depth for sensitive data. Treat release benchmark figures as workload-specific and measure serialization, transfer, parse, hydration, and interaction on the target.

## Multi-tenant routing & i18n

Tenant by subdomain via proxy rewrite. Do not trust a raw `Host` header: configure trusted proxy behavior, normalize the effective host, reject unexpected ports/IDNs, and resolve it against an allowlisted tenant-domain mapping before rewriting.
```ts
export function proxy(req: NextRequest) {
  const tenant = resolveAllowedTenant(req); // validated effective host -> internal tenant ID
  if (tenant) return NextResponse.rewrite(new URL(`/tenants/${tenant}${req.nextUrl.pathname}`, req.url));
}
```
```tsx
// app/tenants/[tenant]/layout.tsx
export default async function TenantLayout({ params, children }: LayoutProps<'/tenants/[tenant]'>) {
  const { tenant } = await params;
  const cfg = await getTenantConfig(tenant);   // use cache + cacheTag(`tenant-${tenant}`)
  return <TenantProvider config={cfg}>{children}</TenantProvider>;
}
```
**i18n with next-intl:** integrate its middleware in `proxy`; it sets `x-next-intl-locale` readable via `headers()`. Supports per-tenant locale sets. (House rule: source `tr.json` first; visible text via `t()`, never hardcoded.) Pair tenant isolation with the `auth` skill (tenant claim) and `postgres` RLS.
