---
name: postgres
description: Use when designing, tuning, migrating, securing, or operating PostgreSQL.
---

# PostgreSQL — Senior Production Playbook

Design, review, and operate **production** PostgreSQL systems. Model invariants deliberately, index measured query shapes, keep transactions bounded, and enforce tenant isolation in both application and database layers. Open the matching `references/` file for SQL and detail. This skill pairs with **`go-backend`**, **`ecommerce`**, and **`auth`**. Verify version-sensitive behavior against the deployed server and primary documentation. Performance and migration-safety claims require production-like evidence.

## Review baseline — verify the deployed server

| Thing | Value |
|---|---|
| Current major | **PostgreSQL 18.6** review baseline. Verify the deployed server and provider patch level |
| PG 18 highlights | async I/O (`io_method`), **`uuidv7()`**, virtual generated columns (default), **skip scan**, `RETURNING OLD/NEW`, temporal `WITHOUT OVERLAPS`/`PERIOD`, `EXPLAIN ANALYZE` auto-BUFFERS, checksums on by default, OAuth auth, md5 deprecated |
| PG 17 highlights | `MERGE` (`WHEN NOT MATCHED BY SOURCE`, `RETURNING`), `JSON_TABLE`, incremental backups, `transaction_timeout` |
| Money | Integer minor units plus ISO currency for fixed-scale currencies; use constrained `numeric` when fractional precision is a domain requirement; never float |
| Timestamps | `timestamptz` for instants; `timestamp` only for deliberate wall-clock values whose zone is supplied separately |
| Keys | Choose `uuidv7()`, UUIDv4, or `bigint GENERATED ALWAYS AS IDENTITY` from distribution, locality, exposure, and migration requirements; measure hot-index effects |
| Driver | `pgx/v5` (+ `sqlc`) from Go — see `go-backend` |

## Non-negotiable rules

1. **Parameterized queries only.** `$1`, `$2` — never build SQL by string concatenation/interpolation. `sqlc` removes runtime SQL assembly entirely. This is the SQL-injection defense.
2. **Multi-tenancy: enforce isolation with RLS as defense-in-depth.** App-layer `WHERE tenant_id = $1` AND `ENABLE`+`FORCE ROW LEVEL SECURITY` with a policy on `current_setting('app.current_tenant_id')`. A bug that drops the WHERE still cannot see other tenants, but it may return all rows visible within the current tenant. Use `SET LOCAL` (transaction-scoped), never `SET` (leaks across pooled connections).
3. **Index for proven access and referential workloads.** PostgreSQL does not auto-index referencing FK columns. Add indexes that support joins, deletes/updates of referenced rows, RLS predicates, and real query shapes; tenant-leading order is not universally optimal.
4. **Model units explicitly.** Use `timestamptz` for instants and integer minor units plus currency for fixed-scale money. Use wall-clock `timestamp` or constrained `numeric` only when the domain actually requires them.
5. **Keep transactions short; never leave one idle-in-transaction.** Long transactions hold locks and block VACUUM (dead-tuple bloat). Set `idle_in_transaction_session_timeout` and (PG17+) `transaction_timeout`.
6. **Zero-downtime DDL.** `CREATE INDEX CONCURRENTLY`; add constraints `NOT VALID` then `VALIDATE`; add columns with non-volatile defaults (instant); expand-contract for breaking changes. Know each DDL's lock level before running it in prod.
7. **Prove performance.** Read `EXPLAIN (ANALYZE, BUFFERS)`; watch `read` vs `hit`, actual vs estimated rows, seq scans on big tables. Use `pg_stat_statements` to find the real offenders. State what you measured.
8. **Least privilege.** App connects as a non-superuser, non-owner role; `scram-sha-256` (md5 is deprecated in 18); `sslmode=verify-full` in prod; lock `search_path` in `SECURITY DEFINER` functions.
9. **Verify before claiming.** Test migrations on a copy with production-like volume; report `EXPLAIN`/timing/lock behavior, not guesses.

## Operating defaults

- **Schema:** `text` (not `varchar(n)` unless length is a real rule); `jsonb` for genuinely schemaless data with workload-specific indexes; enums for stable value sets, lookup tables when values change at runtime; workload-driven FK indexes; CHECK/UNIQUE/exclusion constraints to encode invariants; generated columns for justified derived values.
- **Indexing:** btree by default; GIN for jsonb/arrays/full-text; GiST for ranges/trigram/geo; BRIN for huge naturally-ordered tables; partial indexes for hot subsets (soft-delete, active rows); covering (`INCLUDE`) for index-only scans; multicolumn ordered equality-first then range.
- **Queries:** keyset (cursor) pagination over `OFFSET`; `= ANY($1)` over N+1; avoid functions on indexed columns and `SELECT *`; `LATERAL` for per-row subqueries; window functions for running totals / dedup.
- **Concurrency:** Read Committed default; Repeatable Read / Serializable (SSI) for multi-statement invariants (retry on serialization failure); `FOR UPDATE SKIP LOCKED` for queues/outbox; advisory locks for distributed mutexes.
- **Ops:** Choose pooler mode from session requirements; tune autovacuum per large table; partition only for measured retention/maintenance/query needs; combine logical/physical backups, WAL archiving/PITR as required, off-site copies, and restore drills; enable `pg_stat_statements` when provider, privacy, and overhead policy permit.

## Avoid (anti-patterns)

| Anti-pattern | Do instead |
|---|---|
| String-built SQL | parameterized `$1` / sqlc |
| Tenant isolation in app code only | + RLS `FORCE` with `SET LOCAL` tenant id |
| Missing index for a proven RLS/FK/query workload | Add the smallest index whose order matches measured predicates and joins |
| `float`/PostgreSQL `money` for currency | Integer minor units + currency, or constrained `numeric` for a documented fractional domain |
| Accidental naive time model | `timestamptz` for instants; explicit zone-aware wall-clock model when required |
| `OFFSET` deep pagination | keyset pagination |
| `CREATE INDEX` (blocking) in prod | `CREATE INDEX CONCURRENTLY` |
| `ADD CONSTRAINT` validating immediately on a big table | `NOT VALID` then `VALIDATE` |
| `SELECT *`, function on indexed column, N+1 | project columns, sargable predicates, set-based queries |
| Long/idle transactions | short txns + timeouts |
| `VACUUM FULL` in prod for routine bloat | tuned autovacuum (VACUUM FULL only for emergencies) |
| `SET` for tenant id under PgBouncer | `SET LOCAL` inside the transaction |

## Reference map

All files in `references/`, each with a table of contents.

- **`versions-and-features.md`** — PG 18 / 17 feature detail and what to adopt.
- **`schema-design.md`** — data types, keys (UUIDv7 vs bigint), constraints, generated columns, normalization.
- **`indexing-and-queries.md`** — index types & selection, partial/covering/expression, `EXPLAIN (ANALYZE, BUFFERS)`, query anti-patterns, keyset pagination, CTEs/window/LATERAL.
- **`transactions-and-concurrency.md`** — isolation levels, MVCC, `FOR UPDATE`/`SKIP LOCKED`, advisory locks, deadlock avoidance, timeouts.
- **`multi-tenancy-and-rls.md`** — RLS policies, `SET LOCAL`, `FORCE`, performance, schema-per-tenant vs shared.
- **`operations-and-migrations.md`** — zero-downtime DDL, lock levels, migration tooling, PgBouncer/pgx, VACUUM/autovacuum, partitioning, replication, backups/PITR.
- **`extensions-and-access.md`** — `pg_stat_statements`, `pg_trgm`, `pgvector`, others; roles/least-privilege, `SECURITY DEFINER`, TLS, RLS as defense-in-depth; pgx/sqlc DB-specifics.

## When the answer isn't here

For exact syntax, GUCs, or version-specific behavior, consult postgresql.org docs (the version that matches your server) or Context7 before relying on it. For Go data-access patterns, use the `go-backend` skill.
