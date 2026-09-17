# Extensions & Access

## Contents
- pg_stat_statements
- pg_trgm
- pgvector
- Other extensions
- Roles & least privilege
- SECURITY DEFINER
- TLS & RLS
- pgx / sqlc specifics

## pg_stat_statements

The production tuning baseline (built-in contrib). `shared_preload_libraries = 'pg_stat_statements'`, then `CREATE EXTENSION`.
```sql
SELECT query, calls, round(total_exec_time::numeric,2) total_ms,
       round(mean_exec_time::numeric,2) mean_ms,
       round(100.0*shared_blks_hit/NULLIF(shared_blks_hit+shared_blks_read,0),1) cache_pct
FROM pg_stat_statements ORDER BY total_exec_time DESC LIMIT 20;
```
Find the real offenders by total time before optimizing anything.

## pg_trgm

Trigram fuzzy search / unanchored ILIKE / autocomplete:
```sql
CREATE EXTENSION pg_trgm;
CREATE INDEX idx_name_trgm ON users USING GIN (name gin_trgm_ops);   -- GiST supports <-> distance
SELECT name FROM users WHERE name % 'Ahmt' ORDER BY similarity(name,'Ahmt') DESC;
SELECT * FROM users WHERE name ILIKE '%john%';                       -- accelerated by trgm index
```
Use trgm for typo-tolerant search; `tsvector`/GIN for stemmed multi-word full-text.

## pgvector

Embeddings / similarity (AI features):
```sql
CREATE EXTENSION vector;
CREATE TABLE embeddings (id uuid DEFAULT uuidv7() PRIMARY KEY, content text, vec vector(1536));
CREATE INDEX ON embeddings USING hnsw (vec vector_cosine_ops) WITH (m=16, ef_construction=64);
SELECT id, 1 - (vec <=> $1) AS cosine FROM embeddings ORDER BY vec <=> $1 LIMIT 10;
```
Operators: `<=>` cosine, `<->` L2, `<#>` neg inner product. HNSW (fast queries) vs IVFFlat (cheaper build). Available on many hosted Postgres providers; verify provider support and exact extension version.

## Other extensions

`pg_partman` (automate partition lifecycle), `PostGIS` (geo types + spatial index), `TimescaleDB` (hypertables/compression for high-volume time-series). Adopt only when the workload justifies it — declarative partitioning covers standard event tables.

## Roles & least privilege

```sql
CREATE ROLE app NOLOGIN;          -- owns nothing, not superuser
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO app;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO app;
CREATE ROLE app_ro NOLOGIN; GRANT SELECT ON ALL TABLES IN SCHEMA public TO app_ro;  -- reporting
CREATE ROLE app_user LOGIN PASSWORD '...' IN ROLE app;   -- scram-sha-256, never md5
```
Superusers and `BYPASSRLS` roles skip RLS — keep app roles free of both.

## SECURITY DEFINER

Runs with the owner's privileges — dangerous if the owner is powerful, and vulnerable to `search_path` injection. Always lock the path; prefer RLS + normal roles for data access:
```sql
CREATE FUNCTION f() RETURNS void SECURITY DEFINER SET search_path = app_private, pg_catalog, pg_temp
LANGUAGE plpgsql AS $$ BEGIN /* ... */ END $$;
```

## TLS & RLS

`ssl = on`, `ssl_min_protocol_version = 'TLSv1.2'`; clients use `sslmode=verify-full` in prod. Enable RLS as defense-in-depth even when the app filters by tenant (see `multi-tenancy-and-rls.md`).

## pgx / sqlc specifics

Use `pgxpool` in production; `sqlc` (`sql_package: "pgx/v5"`) for compile-time-typed, parameterized queries. Use `pgx.Batch` for multi-statement round-trips and `CopyFrom` only where the authorization/RLS design permits it. RLS + pgx: open a transaction, execute `SELECT set_config('app.current_tenant_id', $1, true)`, run sqlc queries on that same transaction, and commit. General Go patterns live in the `go-backend` skill.
