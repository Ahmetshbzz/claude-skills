# Sources and confidence

Last primary-source review: 2026-08-27. Payment-provider, PCI, tax, licensing, and retry behavior are volatile. Verify the merchant configuration, region, payment methods, and provider API version.

## Primary sources

- [PCI SSC SAQ-A script eligibility FAQ](https://www.pcisecuritystandards.org/faqs/1588/) — hosted payment-page script controls and eligibility limits.
- [PCI DSS document library](https://www.pcisecuritystandards.org/document_library/) — current standards and SAQs.
- [Stripe webhooks](https://docs.stripe.com/webhooks) — retries, duplicates, signatures, and ordering limits.
- [Processing undelivered events](https://docs.stripe.com/webhooks/process-undelivered-events) — reconciliation after delivery failure.
- [Stripe idempotent requests](https://docs.stripe.com/api/idempotent_requests) — key storage and replay semantics.
- [PaymentIntent lifecycle](https://docs.stripe.com/payments/payment-intents) — payment state and confirmation.
- [Elastic licensing](https://www.elastic.co/pricing/faq/licensing) and [Meilisearch license](https://github.com/meilisearch/meilisearch/blob/main/LICENSE) — product licensing status; re-check before selection.

## Confidence

- High: provider sandbox plus authorized production reconciliation and database invariants.
- Medium: official provider/PCI guidance not yet evaluated by acquirer/QSA for the exact integration.
- Low: inventory, fraud, conversion, tax, or platform-selection claims without business and failure data.
- Reverify on provider API/version, payment method, region, PCI revision, tax policy, inventory authority, and search license changes.
