# Compliance & Operations

## Contents
- PCI cross-reference
- GDPR for customer data
- Multi-tenancy
- Internationalization
- Fraud signals
- Observability

## PCI cross-reference

Full detail is in `payments-and-pci.md`. Prefer hosted or provider-controlled collection so raw card data does not traverse application servers. Store only provider references; never log or proxy PAN/CVV. Confirm the applicable PCI DSS version, SAQ eligibility, transport requirements, acquirer rules, and payment-brand requirements for the exact deployed integration.

## GDPR for customer data

- **Retention vs erasure:** keep order/financial records for tax law (6–7 years, jurisdiction-dependent). Honor the right to erasure by **pseudonymizing** the order (replace name/email/address with `[DELETED]`) while preserving totals and line items for the audit trail — don't hard-delete orders.
- **Consent for marketing:** cart-abandonment emails and retargeting need consent (EU) or the soft opt-in for existing customers (UK). Store an explicit consent flag; GC carts for non-consenting users.
- **Automated decisions (Art. 22):** auto-declining orders by fraud score without human review requires disclosure + a human-review path.
- **Data minimization:** never store CVV or full PAN; collect only what you need.

Sources: standard GDPR e-commerce guidance; confirm specifics with counsel for your jurisdictions.

## Multi-tenancy

| Strategy | Implementation | Use case |
|---|---|---|
| Row-level (shared schema) | `tenant_id` column + Postgres RLS | marketplaces, cost-sensitive |
| Schema-per-tenant | one PG schema per tenant | mid-tier isolation / per-tenant customization |
| DB-per-tenant | separate instance | regulated (HIPAA, finance), contractual isolation |

Row-level with **RLS** gives defense-in-depth — a missing `WHERE tenant_id` is caught at the DB:
```sql
ALTER TABLE orders ENABLE ROW LEVEL SECURITY;
CREATE POLICY tenant_iso ON orders USING (tenant_id = current_setting('app.tenant_id')::uuid);
-- per request: SET LOCAL app.tenant_id = $1;
```

## Internationalization

- **Currency:** resolve at session start; store `currency_code` on cart and order; store settlement currency + FX snapshot separately; never convert in the domain.
- **Tax:** delegate to TaxJar/Avalara; calculate at **checkout** (jurisdiction-accurate), snapshot onto the order, never recompute. For EU B2C above the OSS threshold, apply destination-country VAT (OSS) — the tax provider handles this.
- **Locale:** resolve via `Accept-Language` / customer preference; keep translatable content (names, descriptions) in a CMS/i18n store, not the commerce schema.

## Fraud signals

Common signals (weight by your data): billing/shipping mismatch; multiple failed payments in a short window; high-value first order from a new account; freight-forwarder/reshipper address; BIN country ≠ IP country; many cards on one device; velocity (orders/hour per IP). For Stripe, Radar's default controls are active by default; verify Radar for Fraud Teams/Platforms capabilities and pricing before assuming cost or coverage. For custom logic integrate Sift/Signifyd/Kount. Pair automated decisions with a human-review path (GDPR Art. 22).

## Observability

Revenue-critical flows need first-class observability (use the `go-backend` skill's slog + OpenTelemetry patterns):
- **Structured logs** (`slog`, JSON) with `trace_id`, `order_id`, `customer_id` in context.
- **Metrics:** `checkout_attempt_total{result}`, `payment_intent_status{status}`, `inventory_reservation_fail_total{reason}`, `webhook_processing_duration_seconds{event_type}`, `saga_step_duration_seconds{step,result}`.
- **Tracing:** one trace spanning HTTP → domain → outbox write → webhook receipt → saga steps.
- **Alerting:** payment failure-rate spike (>X% in 5m), webhook delivery lag, reservation-timeout rate, abandonment spikes. These are revenue alarms — page on them.
