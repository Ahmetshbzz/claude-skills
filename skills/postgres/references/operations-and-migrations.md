# Operations & Migrations

## Contents
- Zero-downtime DDL
- DDL lock levels
- Migration tooling
- Connection pooling (PgBouncer + pgx)
- VACUUM & autovacuum
- Partitioning
- Replication & backups

## Zero-downtime DDL

Expand-contract: add new structure → backfill (both written) → remove old, each deployed separately.
```sql
-- add column: instant with a non-volatile default (catalog-stored since PG11)
ALTER TABLE orders ADD COLUMN notes text DEFAULT '';
-- volatile default (clock_timestamp(), random()) rewrites the table → add nullable, backfill in batches, then SET NOT NULL

-- safe NOT NULL:
ALTER TABLE orders ADD COLUMN notes text;
UPDATE orders SET notes = '' WHERE notes IS NULL;   -- batched
ALTER TABLE orders ADD CONSTRAINT c CHECK (notes IS NOT NULL) NOT VALID;
ALTER TABLE orders VALIDATE CONSTRAINT c;            -- SHARE UPDATE EXCLUSIVE, doesn't block R/W
ALTER TABLE orders ALTER COLUMN notes SET NOT NULL;  -- fast (trusts validated constraint)

-- indexes: never blocking in prod
CREATE INDEX CONCURRENTLY idx ON orders (tenant_id, status);   -- cannot run in a txn; leaves INVALID index if it fails → DROP INDEX CONCURRENTLY and retry

-- FK without scanning existing rows:
ALTER TABLE orders ADD CONSTRAINT fk FOREIGN KEY (tenant_id) REFERENCES tenants(id) NOT VALID;
ALTER TABLE orders VALIDATE CONSTRAINT fk;
```

## DDL lock levels

| Operation | Lock | Blocks |
|---|---|---|
| `ADD COLUMN` (non-volatile default) | ACCESS EXCLUSIVE (brief) | all |
| `CREATE INDEX` | SHARE | DML |
| `CREATE INDEX CONCURRENTLY` | SHARE UPDATE EXCLUSIVE | VACUUM only |
| `ADD CONSTRAINT ... NOT VALID` | SHARE ROW EXCLUSIVE | writes |
| `VALIDATE CONSTRAINT` | SHARE UPDATE EXCLUSIVE | VACUUM only |
| `DROP TABLE` / `TRUNCATE` | ACCESS EXCLUSIVE | all |

Know the lock before running in prod; a blocking DDL on a hot table is an outage.

## Migration tooling

- **golang-migrate** — plain up/down SQL files; pairs with sqlc. (sqlc generates Go from SQL; it does not run migrations.)
- **Atlas** — schema-as-code, diff, lint for destructive/locking ops (can enforce `CONCURRENTLY`). Verify current version.

## Connection pooling (PgBouncer + pgx)

| Mode | Releases server conn | For |
|---|---|---|
| session | on client disconnect | LISTEN/NOTIFY, session temp tables |
| **transaction** | on COMMIT/ROLLBACK | modern stateless apps — **default for SaaS** |
| statement | per statement | single-statement autocommit only |

Transaction mode forbids session-level `SET` (use `SET LOCAL`), `LISTEN/NOTIFY`, session advisory locks (use `_xact_`). PgBouncer ≥1.21 supports protocol-level prepared statements (`max_prepared_statements`). pgx with a pre-1.21 pooler in transaction mode: set `config.DefaultQueryExecMode = pgx.QueryExecModeSimpleProtocol` (or `Exec`); with ≥1.21 the default cache mode is fine. Pool: `MaxConns`, `MaxConnLifetime` (rotate to drop stale server state).

## VACUUM & autovacuum

VACUUM removes dead tuples, updates the visibility map (enables index-only scans), prevents XID wraparound. **Avoid `VACUUM FULL` in prod** (ACCESS EXCLUSIVE rewrite) — emergencies only. Tune autovacuum per large table (defaults trigger at 20% dead — too late for big tables):
```sql
ALTER TABLE orders SET (autovacuum_vacuum_scale_factor = 0.01, autovacuum_vacuum_threshold = 1000);
```
Watch wraparound and bloat:
```sql
SELECT datname, age(datfrozenxid) FROM pg_database ORDER BY 2 DESC;   -- alert > 150M
SELECT relname, n_dead_tup, n_live_tup FROM pg_stat_user_tables ORDER BY n_dead_tup DESC;
```

## Partitioning

```sql
CREATE TABLE events (..., event_at timestamptz NOT NULL) PARTITION BY RANGE (event_at);
CREATE TABLE events_2026_01 PARTITION OF events FOR VALUES FROM ('2026-01-01') TO ('2026-02-01');
ALTER TABLE events DETACH PARTITION events_2025_01 CONCURRENTLY;   -- archive/drop
```
Parent indexes propagate to partitions. Unique constraints must include the partition key. Pruning is on by default. Automate partition lifecycle with `pg_partman`. Use for time-series/retention, not by default.

## Replication & backups

- **Streaming (physical)**: byte-identical standbys for read replicas / HA.
- **Logical**: row-level changes; cross-version, table subsets; PG17 improved failover.
- **Backups**: select logical backups, physical backups, and WAL archiving/PITR from RPO/RTO, scale, provider, and regulatory requirements. Keep independent/off-site copies where required, encrypt them, monitor every stage, and test complete restores. Replication is availability, not backup.
