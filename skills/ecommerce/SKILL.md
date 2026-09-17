---
name: ecommerce
description: Use when working on commerce, carts, inventory, checkout, payments, orders, refunds, or fulfillment.
---

# E-Commerce — Senior Production Playbook

Build and review **production** commerce systems where duplicate charges, overselling, and lost order events are real-money incidents. Model invariants explicitly and make cross-boundary flows idempotent and reconcilable. Open the matching `references/` file for detail. This skill composes with `go-backend`. Verify payment and PCI claims against current provider and PCI SSC documentation; report only tests actually run.

## Review baseline — verify provider and regulatory scope

| Thing | Rule |
|---|---|
| Money | **`int64` minor units + ISO 4217 currency code**, never floats. Carry currency with every amount. Banker's rounding; preserve totals when splitting |
| Domain | Derive bounded contexts and aggregate boundaries from invariants, ownership, consistency, and change cadence; do not copy a fixed context count |
| Order flow | Event-driven saga (orchestration for >3 steps) with **compensating transactions**; events published via the **transactional outbox** |
| Payments | Prefer hosted or provider-controlled collection so PAN/CVV does not traverse application servers; confirm the resulting PCI scope against the current integration and SAQ criteria |
| Reliability | **Idempotency everywhere** (cart, checkout, payment, webhooks); at-least-once events + idempotent consumers |
| Inventory | Define one stock authority and a product-specific reservation/authorization/capture sequence |
| Consistency | Keep transactions within an owned consistency boundary where possible; make cross-boundary workflows explicit and idempotent |

## Non-negotiable rules

1. **Money is `int64` minor units + currency code.** No `float` for money, ever. Store the settlement currency separately from display currency; snapshot FX rate + timestamp on the order.
2. **Never store or proxy raw card data (PAN/CVV) without an explicitly approved PCI design.** Prefer hosted or provider-controlled collection and store only provider references. SAQ eligibility depends on the exact integration, current criteria, acquirer, and payment brand. Never log card data, even transiently.
3. **Idempotency on every money/state-changing operation.** Bind the key to tenant, operation, canonical request hash, stored outcome, and retention policy. Claim the key and commit the business mutation/outcome atomically where possible. A retried request must never double-charge or duplicate an order.
4. **Choose the inventory/payment sequence from the product.** Physical scarce stock often reserves before capture; digital goods, made-to-order items, delayed capture, and asynchronous methods need different workflows. Define expiry, authorization windows, compensations, reconciliation, and one authoritative stock system.
5. **Publish order events via the transactional outbox.** Write the event row in the same DB transaction as the state change; a relay publishes it. Never dual-write to the broker directly.
6. **Verify Stripe webhook signatures and process idempotently.** Persist the validated event, dedup claim, business transition, and resulting outbox work in a crash-safe transaction. Expect duplicates and out-of-order delivery; retrieve/reconcile provider state when ordering matters. The client redirect is never payment truth.
7. **Validate all external input at the boundary** (cart payloads, checkout, webhook bodies). Reject early; parse into typed structs.
8. **Preserve historical commercial facts.** Price, tax, currency, addresses, terms, and provider references are append-only snapshots or auditable corrections. Operational state may change through guarded transitions; do not call an entire order row immutable when its lifecycle changes.
9. **Verify before claiming.** Test payment flows against Stripe test mode + webhook replay; state what you ran. Money flows are not "done" on a green compile.

## Order state machine (the spine)

```
pending → confirmed → payment_pending → paid → in_fulfillment
   → partially_shipped / fully_shipped → delivered → (return_requested → returned)
   pre-payment → cancelled ; payment_pending → failed
```
Each transition is triggered by an event (`CheckoutCompleted`, `PaymentCaptured`, `ShipmentDispatched`, …). Enforce valid transitions; reject invalid ones. Keep the transition table explicit and testable.

## Architecture defaults

- **Start as a modular monolith** organized by bounded context (the DDD model is identical to microservices; only the deployment boundary moves). Extract a service only for a real scaling/team reason — avoid the distributed monolith.
- **Event-driven order orchestration.** A saga/process-manager coordinates reserve→pay→fulfill with compensations. Use the outbox for reliable publishing; consumers are idempotent.
- **CQRS where it pays:** denormalized read models / search projections for catalog and order history; the write model stays normalized and invariant-guarding. Don't CQRS simple CRUD.
- **Build vs buy:** compare capability fit, extension boundaries, data ownership, compliance scope, failure recovery, operating cost, exit cost, and team ownership. Keep differentiating domain logic behind owned contracts; do not select a platform from a generic coverage percentage.

## Avoid (anti-patterns)

| Anti-pattern | Do instead |
|---|---|
| `float` for money | `int64` minor units + currency code |
| Storing card numbers / accidental PCI scope expansion | Hosted/provider-controlled collection; confirm scope against current SAQ criteria |
| Universal payment/inventory ordering | Product-specific state machine with authority, expiry, compensation, and reconciliation |
| Trusting the client redirect for "paid" | Verify signed provider events, current provider state when required, and ledger reconciliation |
| Dual-write order + broker publish | Transactional outbox |
| No idempotency on checkout/payment/webhooks | Idempotency keys + dedup table |
| Rewriting historical commercial facts | Append-only snapshots/corrections plus guarded lifecycle transitions |
| Recomputing tax/price on old orders | Snapshot price/tax on the order |
| One `Product` struct for DB + API + domain | Separate models, map explicitly |
| Premature microservice split | Modular monolith by bounded context first |

## Reference map

All files in `references/`, each with a table of contents.

- **`domain-model.md`** — bounded contexts and aggregates (catalog, pricing, cart, order, inventory, payment, fulfillment), relationships, and money handling.
- **`architecture-and-platforms.md`** — modular monolith vs microservices, MACH/headless, the saga order flow, build-vs-buy across Shopify/commercetools/Medusa/Saleor/Vendure.
- **`payments-and-pci.md`** — Stripe PaymentIntents/SetupIntents lifecycle, SCA/3DS, webhooks, idempotency keys, Connect for marketplaces, PCI-DSS 4.0.1 scope and SAQ A, tokenization.
- **`orders-inventory-and-events.md`** — order state machine, inventory reservation patterns and overselling prevention, domain events, the transactional outbox, idempotency everywhere.
- **`search-and-read-models.md`** — search engines (Typesense/Algolia/Elastic/Meilisearch), faceted search, CQRS catalog read models and projections.
- **`compliance-and-operations.md`** — PCI cross-reference, GDPR for customer data, multi-tenancy, i18n (currency/tax/VAT-OSS), fraud signals, and observability for revenue-critical flows.

## When the answer isn't here

For exact Stripe API objects, PCI requirements, or platform specifics, fetch current docs (docs.stripe.com, pcisecuritystandards.org, the platform's docs, or Context7) before answering. For backend implementation patterns (DDD, outbox, saga, concurrency), use the `go-backend` skill.
