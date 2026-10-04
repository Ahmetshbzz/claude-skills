# E-commerce Storefront — Patterns

## Cart — Zustand with persist

The cart is client state and must survive a refresh. Persist to `localStorage`:

- Store only `productId`, `variantId`, and `quantity` — never the price or stock state
- Re-fetch the current price from the server at checkout
- Handle schema changes with a `migrate` function
- Use a `mounted` flag to avoid an SSR hydration mismatch

## Hydration (Zustand under SSR)

Zustand's persist middleware cannot read `localStorage` during SSR, which produces a hydration mismatch.

Fix: in persist-dependent components such as a cart badge, gate on a `mounted` flag and render a placeholder on the first render.

## Catalog — filter, sort, pagination

The URL is the source of truth. Keep filter state in `searchParams` so it is shareable and bookmarkable.

- TanStack Query with `placeholderData: prev` keeps the previous list visible while filters change
- Reset the `page` parameter whenever a filter changes
- Use a Server Component wrapper for the initial data with `revalidate: 300` (5-minute ISR)

## Product detail — variants

- Hold `selectedOptions` in state and resolve the variant from those selections
- Compute the variant with `useMemo` to avoid unnecessary re-renders
- Add to cart with `productId`, `variantId`, and `quantity` — never the price

## Checkout state (Zustand with persist)

Step, shipping address, billing address, shipping method, and coupon code all persist.

## Stripe integration

- Create the PaymentIntent server-side — client input is not trustworthy
- `amount` is in minor units
- Verify the signature in the webhook with `stripe.webhooks.constructEvent()`
- The webhook must be idempotent — the same event can arrive more than once

## Form patterns

- Phone: parse and format with libphonenumber-js
- OTP: the `input-otp` library
- Address autocomplete: never expose the places API key to the client — proxy it through the server

## Bot protection (Cloudflare Turnstile)

- Client: obtain a token with `@marsidev/react-turnstile`
- Server: verify at the siteverify endpoint, passing the client IP

## i18n

- next-intl: Next.js-native, middleware routing, RSC-friendly — the right choice for the App Router
- i18next: framework-agnostic with a wide plugin ecosystem — for multi-framework setups or complex locale fallback

## Performance

1. `next/image` with `priority` only above the fold
2. `next/font` self-hosted
3. ISR: product pages at 5 minutes, catalog at 1 minute; use `revalidateTag` for granular invalidation
4. Stripe and the checkout bundle loaded with a dynamic import (`ssr: false`)
5. `placeholderData` so a filter change causes no layout shift
6. Server Components by default, shrinking the JS bundle

## Common traps

1. Computing the price on the client: a manipulation hole — compute it server-side
2. A non-idempotent Stripe webhook: skip duplicates by `event.id`
3. Persisting variant data in the cart: re-fetch product data each render and filter out what is gone
4. An inventory check race: decrement atomically at the database level
5. A missing SEO sitemap: generate `sitemap.ts` dynamically
6. Forcing registration: mandatory sign-up causes significant drop-off; allow guest checkout
7. Forgetting Tailwind's `@source` in a monorepo: classes from a shared package never reach the CSS
