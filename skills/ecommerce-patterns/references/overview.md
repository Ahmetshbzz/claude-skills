# E-commerce Storefront — Overview

## Project structure (feature-first)

```
src/
├── app/                          # Next.js routing - only page/layout/loading/error
│   ├── products/[slug]/page.tsx  # PDP
│   ├── cart/page.tsx
│   ├── checkout/
│   │   ├── page.tsx             # address selection
│   │   ├── shipping/page.tsx
│   │   └── payment/page.tsx
│   ├── orders/page.tsx
│   ├── api/places/              # address autocomplete proxy
│   ├── robots.ts
│   └── sitemap.ts
├── features/
│   └── storefront/
│       ├── catalog/             # product listing, filters, pagination
│       ├── product-detail/      # PDP - gallery, options, reviews
│       ├── cart/
│       ├── checkout/
│       ├── favorites/
│       ├── orders/
│       ├── home/
│       └── header/
└── shared/
    ├── lib/
    ├── providers/
    ├── stores/
    └── ui/
```

## Choosing the component layer

| Component | Location |
|---|---|
| shadcn primitive (Button, Input) | `packages/ui` or `components/ui/` |
| Shared by web and admin | `packages/ui-shared` |
| Web-specific, store-dependent | `src/shared/ui/` |
| Domain-specific (ProductCard, CartLine) | `features/storefront/<domain>/components/` |

## Checkout flow

```
1. /cart                -> view the cart
2. /checkout            -> address selection, guest or login
3. /checkout/shipping   -> carrier and price
4. /checkout/payment    -> Stripe Elements, 3DS
5. /checkout/success    -> order confirmation, email, tracking
```

State persists in Zustand at every step. The Stripe PaymentIntent is created server-side, which is what prevents price manipulation.

## Recommended stack

- Framework: Next.js 16, Turbopack, React 19, React Compiler
- UI: shadcn/ui with Tailwind 4
- State: Zustand (cart, checkout) plus TanStack Query (products, orders)
- Forms: react-hook-form with Zod
- Payments: Stripe plus a local acquirer where the market requires it
- Addresses: a places autocomplete API behind a server proxy
- Phone: libphonenumber-js
- OTP: input-otp with an SMS provider
- CAPTCHA: Cloudflare Turnstile
- i18n: next-intl (SSR-friendly)
- Motion: Framer Motion, used sparingly
- Search: Algolia or Meilisearch
- Email: Resend with react-email
- ORM: Drizzle or Prisma
- Queue: Inngest, Trigger.dev, or BullMQ
