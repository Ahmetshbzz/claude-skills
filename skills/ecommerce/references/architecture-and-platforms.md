# Architecture & Platforms

## Contents
- Modular monolith vs microservices
- MACH / headless / composable
- The saga order flow
- Build vs buy

## Modular monolith vs microservices

| Dimension | Modular monolith | Microservices |
|---|---|---|
| Team size | 1–10 | 20+ (Conway's Law) |
| Deploy | single artifact | per-service CI/CD |
| Latency | in-process | network hops |
| Data | module API boundaries | DB per service |
| Saga | simpler (local tx possible) | full saga required |
| Ops cost | low | high (k8s, mesh, observability) |

**Default:** start as a modular monolith organized by bounded context (each context = a package cluster, public API = an interface). The DDD model is identical to microservices — only the deployment boundary moves. Extract a service when a specific context needs independent scaling, deploy cadence, or team ownership. Splitting prematurely yields a distributed monolith (synchronous call chains, shared failure) — worse than the monolith. Use the `go-backend` skill's hexagonal layout.

## MACH / headless / composable

MACH = Microservices, API-first, Cloud-native, Headless. Headless decouples the storefront (Next.js/React) from the commerce engine via APIs. Composable assembles best-of-breed services (Stripe payments, Algolia/Typesense search, Avalara/TaxJar tax, a CMS). Trade-off: each integration is an operational seam and a data-model coupling; TCO is high for small teams. Adopt composability for scale and specialization, not by default.

## The saga order flow

Cross-aggregate/service consistency is eventual; coordinate the order with a saga using **compensating transactions** (explicit business undo, not rollback).

**Choreography** (services react to each other's events): decoupled, but the whole flow is hard to see and compensations are scattered. OK for short linear flows.

**Orchestration** (a central coordinator issues commands and holds state): explicit, debuggable, preferred for >3 steps or non-trivial compensation.

```
PlaceOrder saga:
  1. ReserveInventory   ─fail→ END (reject)
  2. AuthorizePayment   ─fail→ ReleaseInventory → END
  3. CapturePayment     ─fail→ VoidAuthorization + ReleaseInventory → END
  4. TriggerFulfillment ─fail→ RefundPayment + ReleaseInventory → END
```

| Forward step | Compensation |
|---|---|
| ReserveInventory | ReleaseInventory |
| AuthorizePayment | VoidAuthorization |
| CapturePayment | RefundPayment |
| TriggerFulfillment | CancelFulfillment |

Compensations must be idempotent. For complex/long-running flows, a durable workflow engine (Temporal) persists saga state and handles retries/timeouts/versioning — at the cost of an infra dependency. Otherwise implement a state-machine-backed orchestrator + outbox (see `orders-inventory-and-events.md`).

## Build vs buy

| Option | Cost | Time-to-market | Customization | Go fit |
|---|---|---|---|---|
| Shopify | fees | days | low (Liquid, API limits) | API client |
| commercetools | $$$ | months | very high (API-first) | API client |
| Medusa (Node, MIT) | infra | weeks | high (plugins) | REST client / sidecar |
| Saleor (Python, BSD) | infra | weeks–months | high (GraphQL-first) | GraphQL client |
| Vendure (TS/NestJS, MIT) | infra | weeks–months | high (TS plugins) | GraphQL client |
| Custom Go | high eng | months | total | native |

**Build custom (Go)** when: domain needs exceed platforms (complex B2B pricing, unusual fulfillment), the team is Go-native, or data/PCI sovereignty forbids SaaS. **Use a platform** for standard B2C with a small team and tight timeline. **Middle ground (common):** platform for catalog/cart/checkout/order + a Go service for your differentiating logic, integrated via events/APIs.
