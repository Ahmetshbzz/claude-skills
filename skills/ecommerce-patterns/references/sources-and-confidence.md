# Sources and confidence

Last primary-source review: 2026-09-19. Payment APIs and framework versions change often; verify against the vendor's current documentation and the project's lockfile.

## Primary sources

- [Stripe — accept a payment](https://docs.stripe.com/payments/accept-a-payment) — the current server-side PaymentIntent flow; the reference for which API surface to use.
- [Stripe API reference](https://docs.stripe.com/api) — object shapes, idempotency keys, and webhook events.
- [Cloudflare Turnstile](https://developers.cloudflare.com/turnstile/) — widget setup and server-side siteverify.
- [TanStack Query](https://tanstack.com/query/latest) — server state, caching, and invalidation.
- [next-intl](https://next-intl.dev/) — localised routing and message formatting.
- [Zod](https://zod.dev/) — runtime validation for external payloads.

## Confidence

- **High** — the flow was exercised end to end against the provider's test mode, including the failure and duplicate-delivery paths.
- **Medium** — the flow was implemented and type checks, but only the happy path was run.
- **Low** — a claim about payment state, tax, or fulfilment inferred from the code without running it against the provider.

## Reverification triggers

A Stripe API version change, a framework or ORM upgrade, a change to the fulfilment or refund flow, and any change in how order state is derived. Money paths are re-tested, not assumed.
