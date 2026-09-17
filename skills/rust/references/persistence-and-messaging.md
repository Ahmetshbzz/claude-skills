# Persistence and messaging

Durability is defined by transaction and recovery boundaries, not by using a typed query library. State which system owns truth and how retries, crashes, duplicates, and mixed-version deployments preserve it.

## Choose the data access layer

### SQLx

Useful for async services needing explicit SQL and optional compile-time query checking. Verify:

- Database and runtime/TLS features.
- Supported Rust/compiler and database versions.
- Query macro metadata source.
- Offline metadata generation and CI freshness.
- Pool and transaction behavior.

Offline query checking proves compatibility with recorded schema metadata; it does not run migrations, prove permissions/RLS, expose lock behavior, or test the production server.

### Diesel

Useful when its typed query model, migrations, sync/async integration, and supported database/target matrix fit the project. Do not migrate solely for “more type safety”; compare current queries, team expertise, compile time, runtime needs, and escape hatches.

### Direct drivers

Appropriate for small or specialized code when parameterization, mapping, transaction, pool, migration, and observability responsibilities remain explicit.

## Pools and deadlines

- Size pools from database capacity and total service replica count, not per-process convenience.
- Bound acquisition and query time.
- Propagate cancellation while understanding database/server cancellation semantics.
- Monitor wait time, in-use/idle connections, timeout, server saturation, and transaction age.
- Validate connection initialization and tenant/session state on every checkout where applicable.
- Do not use a database ping on every readiness request without a bounded/cache policy.

## Transactions

Place one business invariant in one authoritative transaction where possible.

- Select the isolation level from actual anomaly requirements.
- Use constraints as final concurrency guards.
- Keep transactions short; do not await unrelated network calls while holding locks.
- Handle serialization/deadlock retries around the complete transaction with a budget.
- Never expose a transaction handle outside its owning operation/task without a proven model.
- Test rollback on every failure branch.

## Migrations

Use expand/contract for mixed-version deployment:

1. Add backward-compatible schema.
2. Deploy code that can read/write the transition safely.
3. Backfill with checkpoints, throttling, and observability.
4. Switch reads/writes after validation.
5. Remove old schema only after all old binaries and rollback windows are gone.

Set lock and statement budgets appropriate to the migration. Test production-like data volume, replication impact, backup/restore, failure, resume, and roll-forward. A down migration is not automatically a safe rollback after data transformation.

## Idempotency

For an external command:

- Carry a stable idempotency key scoped to actor/tenant and operation.
- Insert the key and business effect in the same database transaction.
- Enforce uniqueness in the database.
- Return the original compatible result for a replay.
- Reject key reuse with different request semantics.

Do not check then write in separate transactions.

## Inbox and outbox

For outgoing events:

- Commit business state and outbox record in the same transaction.
- Relay with retry and stable event identity.
- Mark/send with a design that tolerates crash before or after publication.

For incoming events:

- Insert event identity and apply the business effect in the same transaction.
- Enforce uniqueness.
- Acknowledge only after durable commit.
- Handle out-of-order and versioned events explicitly.

Exactly-once transport is not required for exactly-once business effect; durable deduplication and idempotent state transitions are.

## Messaging

- Define partition/order key, delivery contract, retry budget, dead-letter policy, retention, and replay.
- Validate schema/version before side effects.
- Bound consumer concurrency and in-flight messages.
- Extend leases/visibility deliberately and fence stale workers.
- Preserve trace/correlation without putting unbounded payload data in telemetry.
- Reauthorize tenant/resource operations carried by messages; producer identity alone is not sufficient.

## Money and ledgers

- Use checked integer minor units plus currency.
- Define rounding and allocation rules with property tests.
- Keep an append-only double-entry ledger for financial truth where the domain requires it.
- Reconcile internal records against the external provider/settlement source durably.
- Model capture, refund, reversal, dispute, fee, and adjustment as explicit entries/states.

## Tests

- Real database migrations from supported prior versions.
- Constraints, isolation anomalies, deadlock/serialization retry.
- Pool exhaustion and cancellation.
- Crash windows before/after commit, publish, and acknowledgment.
- Duplicate, reordered, delayed, and poison messages.
- Tenant/RLS context reset and negative authorization.
- Backup restore and reconciliation.
