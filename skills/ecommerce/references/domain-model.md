# E-Commerce Domain Model

## Contents
- Bounded contexts
- Aggregates
- Cross-context references
- Money handling

## Bounded contexts

The diagram below is a candidate decomposition, not a universal context count. Establish boundaries from business language, ownership, invariants, consistency, throughput, and independent change. Cross-boundary references are usually stable identifiers plus explicit snapshots/contracts.

```
Catalog → Pricing → Inventory
   │         │          │
   ▼         ▼          ▼
 Cart → Checkout → Order → Payment
                     │        │
                     ▼        ▼
              Fulfillment   (refunds)
Customer, Promotion, Tax, Review are their own contexts.
```

## Aggregates

Each root enforces its invariants; nothing reaches inside another aggregate.

**Catalog** — `Product` (id, slug, name, status, categoryIDs) and `Variant` (id, sku, attributes) are typically separate aggregates (variants change far more often). SKU on the Variant is the purchasable unit. Categories are a separate tree aggregate.

**Pricing** — `PriceList` (currency, customerGroup?, validFrom/To) + `PriceEntry` (sku, `Money`, minQty?). Price resolved at read time: customer-group → sale → base.

**Cart** — `Cart` (id, customerID?, sessionID, currency, status, expiresAt) + `LineItem` (sku, qty, unitPrice, subtotal) + `AppliedPromotion` + `ShippingEstimate`. Short-lived; reaped on expiry (fires abandonment). Holds a soft reservation reference, not inventory.

**Order** — `Order` (id, customerID, status, placedAt, currency, total) + `OrderLine` + `Address` (shipping/billing) + provider/fulfillment references. Preserve price, tax, currency, address, and terms as historical snapshots; evolve operational state through guarded transitions and auditable corrections.

**Inventory** — `StockEntry` (warehouseID, sku, onHand, reserved, `available = onHand - reserved`) + `Reservation` (cartID/orderID, qty, expiresAt, status).

**Payment** — `Payment` (id, orderID, provider, externalID e.g. `pi_…`, status, amount) + `PaymentEvent` log.

**Fulfillment** — `Fulfillment` (orderID, warehouseID, status) + `FulfillmentLine` + `Shipment` (carrier, trackingNumber, shippedAt).

**Others** — `Customer` (id, email, addressBook, consentFlags), `Promotion` (conditions, discountType, stackable, code), `TaxRate` (jurisdiction, category — usually a provider), `Review`.

## Cross-context references

| From → To | Pattern |
|---|---|
| Cart → Pricing | sync query at add/checkout |
| Checkout → Inventory | sync hard reservation before payment |
| Checkout → Payment | sync create PaymentIntent |
| Payment → Order | event `PaymentCaptured` (via outbox) |
| Order → Fulfillment | event `OrderPaid` |
| Fulfillment → Order | event `ShipmentDispatched` |

Aggregates communicate by publishing domain events; the receiver updates its own model. Never call another aggregate's methods across a context boundary; reference other aggregates by ID, never embed them.

## Money handling

Cardinal rules (used by every serious processor):
1. Store amounts as **`int64` minor units** (e.g. `1099` = $10.99).
2. Carry the **ISO 4217 currency code** with every amount.
3. **Never** use `float` for money.

```go
type Money struct {
    Amount   int64        // minor units
    Currency CurrencyCode // "USD", "EUR", "JPY"
}
```
Minor-unit exponents vary: 0 decimals (JPY, KRW, VND), 2 (USD, EUR, GBP — most), 3 (KWD, BHD, OMR). Use **banker's rounding** when dividing (e.g. splitting tax across lines) and assign the remainder to the last line so the total is preserved. Resolve and lock the display currency at cart creation; store the settlement currency and an FX snapshot (rate + timestamp) separately; never convert currency inside the domain.
