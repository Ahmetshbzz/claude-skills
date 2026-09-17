# E-Commerce Research — Sources & Confidence

Evidence base for `../../skills/ecommerce/`. Researched May 2026. Pairs with the `go-backend` skill (shared DDD/outbox/saga patterns).

## Method

Authoritative sources prioritized: Stripe docs, PCI Security Standards Council, microservices.io, Adyen (currency minor units), platform docs (Medusa/Saleor/Vendure/commercetools/Shopify), search-engine docs. Opinion vs established marked.

## Confidence summary

**High confidence (verified):**
- Money as `int64` minor units + ISO 4217; zero/2/3-decimal currency classes (Adyen/Stripe).
- Stripe PaymentIntent lifecycle, manual capture window, SetupIntents `off_session` for SCA-exempt MIT, webhook signature verification + idempotency, Connect charge types.
- **PCI DSS 4.0.1** current; Stripe Elements/Checkout → **SAQ A**; reqs 6.4.3/11.6.1 removed from SAQ A as of March 31, 2025.
- Transactional outbox + saga (orchestration vs choreography) + compensations; at-least-once + idempotent consumers.
- Inventory reservation patterns (soft/hard/convert), `FOR UPDATE`, overselling prevention by reserving before capture.
- Order state machine transitions; immutable order + price/tax snapshot.
- Search engine trade-offs (Typesense/Algolia/Elastic/Meilisearch — Meilisearch single-node); CQRS read-model projections.
- Postgres RLS multi-tenancy; GDPR retention vs pseudonymization.

**Opinion (grounded):**
- Start as a modular monolith by bounded context; extract services only for real reasons (microservices.io, widely held).
- Default Stripe for payments; Typesense for self-hosted HA search.
- Build-vs-buy middle ground: platform for standard flows + Go service for differentiating logic.
- Temporal for complex long-running sagas.

**Unverified / verify before relying:**
- Exact current minor versions of `stripe-go` and platform releases; exact PCI SAQ requirement counts (~27/~191/~329 are indicative).
- Jurisdiction-specific GDPR/tax retention periods — confirm with counsel.
- Fraud-signal weighting (inherently context-specific).

## Key sources

- Stripe: [PaymentIntents](https://docs.stripe.com/payments/payment-intents) · [lifecycle](https://docs.stripe.com/payments/paymentintents/lifecycle) · [3DS](https://docs.stripe.com/payments/3d-secure/authentication-flow) · [SetupIntents](https://docs.stripe.com/payments/setup-intents) · [webhooks](https://docs.stripe.com/webhooks) · [Connect](https://docs.stripe.com/connect/charges) · [PCI guide](https://stripe.com/guides/pci-compliance)
- PCI SSC: [4.0.1 published](https://blog.pcisecuritystandards.org/just-published-pci-dss-v4-0-1) · [SAQ A update](https://blog.pcisecuritystandards.org/important-updates-announced-for-merchants-validating-to-self-assessment-questionnaire-a)
- [microservices.io Saga](https://microservices.io/patterns/data/saga.html) · [Outbox](https://microservices.io/patterns/data/transactional-outbox.html) · [Modular monolith](https://microservices.io/post/architecture/2024/09/09/modular-monolith-patterns-for-fast-flow.html)
- [Adyen currency codes](https://docs.adyen.com/development-resources/currency-codes) · [Typesense comparison](https://typesense.org/typesense-vs-algolia-vs-elasticsearch-vs-meilisearch/)

## Honesty note

No code run, no live Stripe calls made during research. The skill instructs the agent to test payment flows in Stripe test mode with webhook replay and report actual results before claiming a money flow works.
