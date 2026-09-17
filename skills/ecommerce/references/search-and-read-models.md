# Search & Read Models

## Contents
- Engine comparison
- CQRS catalog read model
- Projection update path
- Faceted search

## Engine comparison

Compare Elasticsearch, OpenSearch, Algolia, Typesense, Meilisearch, and database-native search against the actual corpus, relevance evaluation, languages, filters, write rate, availability, operations, privacy, residency, and cost. Licensing and managed/self-hosted capabilities change; verify each current license and commercial feature boundary from its primary source before selection. Benchmark representative queries and failure recovery rather than copying vendor comparison claims.

## CQRS catalog read model

The write model (Catalog context) is normalized and invariant-guarding. The search index is a **denormalized projection** optimized for queries — no joins, no domain logic.

```json
{
  "id": "prod_123",
  "slug": "nike-air-max",
  "name": "Nike Air Max",
  "brand": "Nike",
  "categories": ["shoes", "running"],
  "variants": [
    { "sku": "SKU-RED-42", "color": "Red", "size": "42",
      "price_usd_cents": 14999, "in_stock": true, "available_qty": 12 }
  ],
  "min_price_cents": 14999,
  "avg_rating": 4.3,
  "review_count": 127,
  "updated_at": "2026-05-15T10:00:00Z"
}
```

## Projection update path

Domain events drive the projection — eventual consistency is fine for catalog search (1–5s lag acceptable):
```
ProductUpdated / PriceUpdated / StockChanged
   → outbox → broker
   → SearchProjector (idempotent consumer)
   → upsert the search document
```
Keep the projector idempotent (dedup on event id) and rebuildable: a projection can be rebuilt by replaying events (blue-green swap for large indexes). Hot products can additionally sit in a Redis cache.

## Faceted search

```json
{
  "q": "running shoe",
  "facet_by": "brand,categories,color,size",
  "filter_by": "in_stock:true && price_usd_cents:[0..20000]",
  "sort_by": "avg_rating:desc"
}
```
Facets come from the denormalized fields in the read model — never compute them by joining write tables at query time. Admin/back-office views can use a separate Postgres materialized view; the storefront uses the search engine.
