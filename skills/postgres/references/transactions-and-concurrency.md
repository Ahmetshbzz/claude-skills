# Transactions & Concurrency

## Contents
- Isolation levels
- MVCC & long transactions
- Row locking & queues (SKIP LOCKED)
- Advisory locks
- Deadlock avoidance

## Isolation levels

| Level | Non-repeatable read | Phantom | Serialization anomaly | Default |
|---|---|---|---|---|
| Read Committed | yes | yes | yes | **yes** |
| Repeatable Read | no | no (PG stronger than standard) | yes | |
| Serializable (SSI) | no | no | no | |

```sql
BEGIN TRANSACTION ISOLATION LEVEL REPEATABLE READ;
-- or: SET default_transaction_isolation = 'serializable';
```
- **Read Committed** for most work.
- **Repeatable Read** when one transaction makes several reads that must see a consistent snapshot (e.g. financial calc) without retry overhead.
- **Serializable (SSI)** when invariants span multiple tables and can't be a single atomic query. SSI uses predicate locks; on conflict it aborts one txn with `could not serialize access` — **the app must retry the whole transaction**. (Read Uncommitted == Read Committed in PG.)

## MVCC & long transactions

Each row version carries `xmin`/`xmax`; readers never block writers. Long-running/idle transactions keep old versions visible → **dead-tuple bloat** and blocked VACUUM. Bound them:
```sql
SET idle_in_transaction_session_timeout = '30s';
SET transaction_timeout = '5min';   -- PG17+
```

## Row locking & queues (SKIP LOCKED)

The canonical outbox/job-queue pattern (used by the `go-backend` outbox relay):
```sql
BEGIN;
SELECT id, payload FROM outbox WHERE processed_at IS NULL
ORDER BY created_at LIMIT 10
FOR UPDATE SKIP LOCKED;        -- skips rows other workers locked → no waiting, no deadlock
-- ... publish ...
UPDATE outbox SET processed_at = now() WHERE id = ANY($1);
COMMIT;
```
`SKIP LOCKED` distributes work across workers safely. `NOWAIT` instead fails fast if a row is locked. Take `FOR UPDATE` early, before reads you'll act on.

## Advisory locks

Application-defined locks (not tied to rows):
```sql
SELECT pg_advisory_xact_lock(hashtext('tenant-'||$1));  -- auto-released at COMMIT (preferred)
-- non-blocking: pg_try_advisory_xact_lock(...)
```
Use for: distributed mutex on aggregate/tenant processing, single-writer migrations, coarse rate limiting. (Session-level `pg_advisory_lock` is incompatible with PgBouncer transaction mode — use the `_xact_` form.)

## Deadlock avoidance

Postgres detects deadlocks and aborts one txn (app retries). Prevent:
1. **Lock in a consistent order** across all code paths.
2. Acquire all needed row locks **early**, at the coarsest granularity needed.
3. **Keep transactions short** — long ones hold locks longer.
4. Take `SELECT ... FOR UPDATE` before the reads whose result you'll modify.
Wrap serialization-failure and deadlock errors in an application-level retry with backoff.
