---
name: ecommerce-patterns
description: Use when building a storefront - cart state with Zustand persist, catalog and filters, Stripe checkout, OTP, Turnstile, i18n, and SEO.
---

# E-commerce Storefront Patterns

A production-grade storefront with Next.js, React, TanStack Query, Zustand, and Stripe. Feature-first architecture, SEO-aware, with checkout-critical patterns.

## When to use
- Starting a new storefront project
- Designing a cart, checkout, or payment flow
- Optimising catalog page performance
- Setting up a Stripe integration
- Refactoring existing e-commerce code

## Recommended stack
- Framework: Next.js 16 + React 19
- State: Zustand (cart, checkout) + TanStack Query (products, orders)
- Payment: Stripe Elements with a server-side PaymentIntent
- CAPTCHA: Cloudflare Turnstile
- i18n: i18next or next-intl

## References
- `references/overview.md` — project structure, feature-first architecture, stack decisions
- `references/patterns.md` — cart store, hydration, catalog filters, checkout state, Stripe, forms, i18n, performance
- `references/examples.md` — code examples: cart store, catalog page, product detail, payment form, webhook
- `references/sources-and-confidence.md` — primary sources, version verification, confidence levels
