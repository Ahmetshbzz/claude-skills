# Payments & PCI (Stripe)

## Contents
- PaymentIntent lifecycle
- Authorize vs capture
- SetupIntents (saved cards) & SCA/3DS
- Webhooks
- Idempotency keys
- Connect (marketplaces)
- PCI-DSS scope & SAQ A
- Tokenization

## PaymentIntent lifecycle

```
requires_payment_method → requires_confirmation → requires_action (3DS)
   → processing (async methods) → requires_capture (manual) → succeeded
   canceled (terminal, from non-processing states)
```
Create server-side (amount in minor units), confirm client-side via Stripe.js/Elements. Source: [docs.stripe.com/payments/payment-intents](https://docs.stripe.com/payments/payment-intents).
```
POST /v1/payment_intents
{ "amount": 1099, "currency": "usd", "capture_method": "automatic",
  "metadata": {"order_id": "ord_..."} }   // + Idempotency-Key header
```

## Authorize vs capture

`capture_method: "manual"` → `succeeded` becomes `requires_capture`; capture later (`POST /v1/payment_intents/{id}/capture`) within the card's window (~7 days, varies). Use for ship-on-demand / pre-auth. In the order saga, **authorize before reserving is converted; capture at/after fulfillment readiness**.

## SetupIntents (saved cards) & SCA/3DS

Save a card without charging: `POST /v1/setup_intents { customer, usage: "off_session" }` — collects reusable payment consent and optimizes future off-session charges (subscriptions, MIT). It does not guarantee an exemption or that future authentication will never be needed. For UK/EU SCA-scope transactions, 3DS is the standard way to collect authentication when required; `requires_action` triggers it and Stripe.js handles the redirect (`return_url` required). Successful 3DS usually shifts liability, but exemptions and network/industry rules can change that. Source: [3DS flow](https://docs.stripe.com/payments/3d-secure/authentication-flow), [SetupIntents](https://docs.stripe.com/payments/setup-intents).

## Webhooks

The webhook — not the client redirect — is the source of truth for payment success.
```go
payload, _ := io.ReadAll(r.Body)
event, err := webhook.ConstructEvent(payload, r.Header.Get("Stripe-Signature"), whSecret)
if err != nil { w.WriteHeader(http.StatusBadRequest); return }
```
- Verify the signature (HMAC-SHA256 + timestamp tolerance) — never skip.
- Persist the validated envelope durably before returning 2xx; process asynchronously when the queue/inbox handoff is durable.
- Handle at least: `payment_intent.succeeded`, `payment_intent.payment_failed`, `charge.dispute.created`, `refund.created`.
- **Idempotent, order-tolerant processing:** expect duplicate and out-of-order events; transition from current provider/business state and reconcile gaps.
```sql
-- In one transaction: claim event_id, apply the guarded business transition,
-- and write any outgoing outbox records. Commit or roll back together.
```

## Idempotency keys

Send a deterministic `Idempotency-Key` on each semantically identical provider operation. On an ambiguous network result, retry the same operation with the same key and reconcile by provider object ID. Stripe documents retaining idempotency results for at least 24 hours; application uniqueness and reconciliation must outlive that provider window when the business retry horizon does.

## Connect (marketplaces)

Charge types: **direct** (seller owns customer), **destination** (platform owns customer, single seller), **separate charges & transfers** (multi-party). Destination example splits funds via `transfer_data.destination` + `amount`; `on_behalf_of` sets the business of record. Standard / Express / Custom are legacy connected account types; for new platforms, check Accounts v2 and v1 controller properties before designing the account model. Source: [Connect charges](https://docs.stripe.com/connect/charges), [Connect accounts](https://docs.stripe.com/connect/accounts).

## PCI-DSS scope & SAQ A

Latest revision: **PCI DSS 4.0.1**; active family: **PCI DSS v4.x** (v3.2.1 retired March 2024; future-dated reqs mandatory since March 2025).

| SAQ | Integration | Scope |
|---|---|---|
| **SAQ A** | Potentially eligible hosted payment flows | verify every current eligibility criterion, script control, integration detail, acquirer, and payment-brand requirement |
| SAQ A-EP | your page on your domain sends card data to a third party | larger scope |
| SAQ D | you handle raw card data | full scope; usually QSA-led |

Keeping account data away from application servers reduces scope but does not by itself prove SAQ A eligibility. Hosted fields, merchant-page scripts, redirects, security controls, and current PCI SSC/acquirer/payment-brand criteria all matter. Obtain the applicable compliance determination. Sources: [Stripe PCI guide](https://stripe.com/guides/pci-compliance), [PCI SSC SAQ A FAQ](https://www.pcisecuritystandards.org/faqs/1588/).

## Tokenization

```
Browser → [Stripe Elements iframe] → Stripe → returns pm_xxx
Browser → your server: pm_xxx
Your server: POST /v1/payment_intents { payment_method: pm_xxx } → Stripe
```
Store provider references rather than PAN/CVV and keep account data out of logs and application infrastructure. This reduces exposure; it does not independently establish the merchant's SAQ eligibility.
