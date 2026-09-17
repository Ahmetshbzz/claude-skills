# Indexing & Query Optimization

## Contents
- Index types
- Partial / covering / expression
- Multicolumn order & skip scan
- Index-only scans
- Reading EXPLAIN
- Query anti-patterns
- Pagination, CTEs, window, LATERAL
- Over-indexing

## Index types

| Type | Use | Avoid |
|---|---|---|
| **btree** (default) | equality, range, `ORDER BY`, `IS NULL` | low-cardinality where seq scan is cheaper |
| **GIN** | `jsonb` containment, `tsvector`, arrays (`@>`,`&&`) | write-heavy (expensive updates; `fastupdate`) |
| **GiST** | ranges overlap, `pg_trgm`, PostGIS | very write-heavy |
| **BRIN** | huge tables physically correlated with a column (time-series) | non-correlated data (false positives) |
| **Hash** | equality on very large keys | any range/sort |

## Partial / covering / expression

```sql
-- partial: index only the hot subset
CREATE INDEX idx_orders_active ON orders (tenant_id, created_at) WHERE status <> 'archived';
CREATE UNIQUE INDEX uq_email_active ON users (email) WHERE deleted_at IS NULL;

-- covering: serve a projection from the index (index-only scan)
CREATE INDEX idx_cover ON orders (tenant_id, created_at DESC) INCLUDE (status, total_cents);

-- expression: must match the query's expression; functions must be IMMUTABLE; ANALYZE after
CREATE INDEX idx_email_lower ON users (lower(email));
CREATE INDEX idx_evt_type ON events ((payload->>'event_type'));
```

## Multicolumn order & skip scan

Order columns: **equality-filtered first, range/ORDER BY last**. A `(a,b,c)` index serves `WHERE a=` and `WHERE a= AND b=` (a prefix), not `WHERE b=` alone — except PG18 **skip scan** can now use it even without `=` on the leading column.

## Index-only scans

Need all projected columns in the index (key or `INCLUDE`) and the page all-visible (kept current by VACUUM). Monitor `idx_tup_fetch` in `pg_stat_user_indexes`.

## Reading EXPLAIN

```sql
EXPLAIN (ANALYZE, BUFFERS) SELECT ...;   -- buffers automatic in PG18
```
- `Buffers: shared hit=… read=…` — `read` is disk (slow); high read → add RAM/index.
- `actual rows` vs estimate far off → stale stats → `ANALYZE` (or raise per-column `STATISTICS`).
- `Seq Scan` on a big table → missing/unusable index.
- `Filter:` after an index scan + heap fetch → consider partial/covering index.
- `Hash Batches > 1` → `work_mem` too low (spilled to disk).

## Query anti-patterns

```sql
-- N+1 → set-based
WHERE id = ANY($1::uuid[])
-- function on indexed column kills the index:
WHERE created_at >= '2026-01-01' AND created_at < '2026-01-02'   -- not DATE(created_at)=
-- OR that prevents index use → UNION ALL of sargable branches
-- avoid SELECT * (blocks index-only scans, wastes IO, breaks on schema change)
```

## Pagination, CTEs, window, LATERAL

```sql
-- keyset (cursor) pagination — O(log n) at any depth, unlike OFFSET
SELECT * FROM orders WHERE (created_at, id) < ($1, $2)
ORDER BY created_at DESC, id DESC LIMIT 20;   -- index: (created_at DESC, id DESC)

-- CTEs inline since PG12; force a fence with MATERIALIZED when reused/expensive
WITH e AS MATERIALIZED (SELECT ...) SELECT ... FROM e;

-- dedup latest per key
SELECT DISTINCT ON (aggregate_id) * FROM events ORDER BY aggregate_id, seq DESC;

-- per-row subquery
SELECT u.id, r.event_type FROM users u
CROSS JOIN LATERAL (SELECT event_type FROM events WHERE user_id=u.id ORDER BY created_at DESC LIMIT 3) r;
```
`OFFSET` is acceptable only for small tables or true random-page access.

## Over-indexing

Every index costs write amplification, autovacuum work, WAL, and planning time. Drop unused ones:
```sql
SELECT indexrelid::regclass, idx_scan FROM pg_stat_user_indexes
WHERE idx_scan = 0 AND NOT indisprimary ORDER BY pg_relation_size(indexrelid) DESC;
```
