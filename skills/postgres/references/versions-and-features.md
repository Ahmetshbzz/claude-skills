# Versions & Features

## Contents
- Current version
- PG 18 features
- PG 17 features
- What to adopt

## Current version

**PostgreSQL 18.6** is the review baseline. Verify the server, provider patch policy, extensions, and supported upgrade path before relying on a release-specific feature. Source: [PG 18 released](https://www.postgresql.org/about/news/postgresql-18-released-3142/), [release notes](https://www.postgresql.org/docs/18/release-18.html), [current minor releases](https://www.postgresql.org/support/versioning/).

## PG 18 features

| Feature | Detail |
|---|---|
| **Async I/O** | `io_method` GUC (`worker`/`io_uring`/`sync`); up to 3× on seq scans, bitmap heap scans, VACUUM; `pg_aios` view; `effective_io_concurrency`/`maintenance_io_concurrency` default 16 |
| **`uuidv7()`** | native time-ordered UUID; `uuidv4()` alias for `gen_random_uuid()`; `uuid_extract_timestamp()` |
| **Virtual generated columns** | now the **default** (`GENERATED ALWAYS AS (...) VIRTUAL`); `STORED` still available |
| **Skip scan** | multicolumn btree usable without `=` on the leading column; also optimizes `OR` |
| **`RETURNING OLD.* / NEW.*`** | INSERT/UPDATE/DELETE/MERGE can return both old and new values |
| **Temporal constraints** | `PRIMARY KEY (... WITHOUT OVERLAPS)`, `UNIQUE (... WITHOUT OVERLAPS)`, `FOREIGN KEY ... PERIOD` |
| **EXPLAIN auto-BUFFERS** | `EXPLAIN ANALYZE` shows buffers automatically; use `WAL`, `MEMORY`, and `TIMING` options when you need those details |
| **pg_upgrade keeps stats** | optimizer statistics survive major upgrades (no cold-start) |
| **Checksums default** | new clusters have data checksums on |
| **OAuth auth** | `oauth` method in `pg_hba.conf` (needs libcurl) |
| **md5 auth deprecated** | warnings; use `scram-sha-256` |
| **`autovacuum_vacuum_max_threshold`** | caps the computed threshold so big tables vacuum often enough |
| Wire protocol 3.2 | first change since 2003; 256-bit cancel keys (libpq still defaults 3.0) |

## PG 17 features (still relevant)

- **`MERGE`** improvements: `WHEN NOT MATCHED BY SOURCE`, updatable views, `RETURNING`.
- **`JSON_TABLE()`** + `JSON_EXISTS/VALUE/QUERY/SCALAR/SERIALIZE`.
- **Incremental backups**: `pg_basebackup --incremental` + `pg_combinebackup`; `summarize_wal`.
- **`transaction_timeout`** GUC (hard cap on transaction duration).
- **`COPY ... ON_ERROR ignore`** (skip bad rows).
- **`MAINTAIN`** privilege; logical-replication failover (`sync_replication_slots`, `pg_createsubscriber`); `sslnegotiation=direct`.

## What to adopt

- New apps: choose key type from distribution and locality requirements; model fixed-scale money as integer minor units plus currency; use `timestamptz` for instants; verify checksums and backup policy on the actual provider.
- Use `RETURNING OLD/NEW` to simplify audit/outbox writes.
- Temporal `WITHOUT OVERLAPS` replaces hand-rolled exclusion constraints for booking/validity ranges.
- Lean on `EXPLAIN (ANALYZE, BUFFERS)` (buffers now automatic) and `pg_stat_statements` for tuning.
- Move off md5 auth to `scram-sha-256`.
- Match your client docs/server version; verify any GUC against postgresql.org for your exact major.
