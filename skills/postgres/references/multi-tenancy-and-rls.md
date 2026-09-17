# Multi-Tenancy & Row-Level Security

## Contents
- The RLS pattern
- Setting the tenant per request
- Bypassing RLS
- Performance
- Policy subquery race
- Schema-per-tenant vs shared

## The RLS pattern

Shared-schema multi-tenancy with RLS as defense-in-depth:
```sql
-- app role: NOT superuser, NOT table owner
CREATE ROLE app NOLOGIN;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO app;

ALTER TABLE orders ENABLE ROW LEVEL SECURITY;
ALTER TABLE orders FORCE ROW LEVEL SECURITY;          -- applies to the owner too (critical)

CREATE POLICY tenant_isolation ON orders
  USING      (tenant_id = current_setting('app.current_tenant_id')::uuid)
  WITH CHECK (tenant_id = current_setting('app.current_tenant_id')::uuid);
```
With this, an application bug that omits `WHERE tenant_id = $1` cannot see other tenants' rows. It can still return every row visible within the current tenant, so keep app-layer predicates and resource-level authorization.

## Setting the tenant per request

```sql
BEGIN;
SELECT set_config('app.current_tenant_id', $1, true); -- transaction-scoped, parameterized
-- queries here are tenant-scoped
COMMIT;
```
Use a transaction-local setting, never a session-level tenant setting under a shared pool. Parameter placeholders do not work in SQL `SET`; from Go/pgx call `SELECT set_config('app.current_tenant_id', $1, true)` at the start of the transaction, verify one row was returned, then run tenant queries on that same transaction.

## Bypassing RLS

- Superusers and roles with `BYPASSRLS` skip policies — never give app roles these.
- The table owner bypasses unless `FORCE ROW LEVEL SECURITY` is set — always set it.
- `SET row_security = off` errors if a policy would filter — useful to verify correctness.

## Performance

Mandatory: a composite index with **`tenant_id` leading** on every tenant-scoped table — RLS adds a `tenant_id` predicate to every query:
```sql
CREATE INDEX idx_orders_tenant ON orders (tenant_id, id);
CREATE INDEX idx_orders_tenant_created ON orders (tenant_id, created_at DESC);
```
Without a usable index, the RLS predicate can force expensive scans. Measure both policy planning/execution and transaction-scoped tenant-context setup on the deployed server, pool mode, schema, and data distribution.

## Policy subquery race

A policy with a subquery runs at Read Committed and can see stale data under concurrent changes:
```sql
-- risky: membership change window
CREATE POLICY p ON data USING (group_id IN (SELECT group_id FROM memberships WHERE user_id = current_user));
```
Prefer policies that use only `current_setting()` / `current_user` (no subqueries). If a join is unavoidable, use `SELECT ... FOR SHARE` in the subquery.

## Schema-per-tenant vs shared

| | Shared + RLS | Schema-per-tenant |
|---|---|---|
| tenant count | thousands | tens–low hundreds |
| pooling | natural (PgBouncer) | per-schema `search_path` complicates transient pooling |
| migrations | one run, all tenants | run per schema (tooling) |
| per-tenant schema | hard (jsonb) | natural |
| regulated isolation | needs RLS audit proof | easy to demonstrate |

Default to **shared-schema + RLS** for SaaS at scale; reserve schema-per-tenant (or DB-per-tenant) for a small number of high-value/regulated enterprise tenants. RLS is defense-in-depth, not a substitute for validating `tenant_id` in the application (and the auth token — see the `auth` skill).
