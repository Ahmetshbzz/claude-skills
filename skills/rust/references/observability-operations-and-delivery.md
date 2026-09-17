# Observability, operations, and delivery

Operational correctness includes overload, cancellation, shutdown, dependency failure, deployment skew, and incident evidence. Instrument boundaries and outcomes, not every line.

## Structured diagnostics

Use `tracing` spans/events that follow async work:

- Request/job/message correlation identity.
- Tenant or resource identity only when bounded and privacy-approved.
- Operation and stage.
- Outcome/error category.
- Retry/cancellation/shutdown decision.
- Bounded dependency and route identifiers.

Do not record secrets, tokens, raw authorization headers, complete URLs with query strings, PII, request bodies, SQL values, or unbounded error text. Use typed redacted fields.

Initialize subscribers/exporters once at the composition root. Library crates should emit spans/events without choosing global output policy.

## Metrics

Measure service outcomes:

- Request/job/message rate, success, classified failure, cancellation, and retry.
- Latency distributions and deadline exhaustion.
- Queue depth/age, concurrency, admission rejection, and load shedding.
- Pool acquisition, saturation, query latency, and dependency health.
- Task count, panic, restart, and shutdown duration.
- Memory, allocation, CPU, file descriptors, connections, and target-specific resources.

Bound label cardinality. User IDs, request IDs, arbitrary paths, errors, and SQL are not metric labels.

## Health

- Liveness answers whether the process must be restarted; it should not fail because an optional dependency is down.
- Readiness answers whether new work should be routed; tie it to actual ability and overload state.
- Startup indicates initialization/migration/cache warmup where the platform supports it.

Do not create dependency probe storms. Cache/budget deep checks and expose the age/result. Protect detailed admin and metrics endpoints.

## Graceful shutdown

1. Mark not ready and stop accepting/admitting work.
2. Close listeners/consumers according to framework semantics.
3. Signal cancellation to owned tasks.
4. Drain in-flight idempotent work within a deadline.
5. Checkpoint or release leases safely.
6. Flush telemetry with its own small deadline.
7. Exit nonzero when a required invariant could not be preserved.

Test SIGTERM during idle, request body, transaction, external write, message handling, and blocking/FFI work.

## Panic and supervision

- Observe every spawned task result.
- Decide whether a task panic is isolated, restarts a supervised component, or terminates the process because shared invariants are untrusted.
- Install a panic hook that emits bounded context without secrets.
- Do not keep serving after a panic that may have corrupted critical in-memory state.
- Let an external supervisor restart the process with backoff and crash-loop protection.

## Builds and targets

- Pin toolchain, target, lockfile, features, native libraries, linker, and build image.
- Build and test the release profile.
- Cross compilation proves code generation, not target runtime behavior.
- Test glibc/musl choice, DNS, TLS roots, time zones, locale, allocator, unwinding, and native libraries on the deployed image.
- Record binary/artifact digest, SBOM, provenance, and configuration schema version.

Static linking can simplify deployment but changes licensing, libc/DNS/plugin, security update, and observability behavior. Choose deliberately.

## Containers

- Use a minimal pinned-by-digest runtime image.
- Run as a non-root identity with read-only root filesystem where compatible.
- Include only required CA certificates, time-zone data, native libraries, and writable paths.
- Drop capabilities and restrict network/filesystem/device access.
- Set memory/CPU/process/file-descriptor limits and test OOM/termination.
- Do not copy Cargo credentials, registry caches, source secrets, or build toolchains into the final image.

## Deployment

- Use backward-compatible configuration, API, event, and database changes for mixed versions.
- Canary and compare SLO, errors, resource use, and domain invariants.
- Separate readiness from successful process start.
- Drain old instances within lease/deadline budgets.
- Keep code, migration, config, and feature-flag rollback relationships explicit.
- Fail closed when a required secret, policy, migration, or dependency compatibility check is missing.

## Incident readiness

Maintain runbooks for overload, dependency outage, corrupt message/data, key rotation, advisory response, memory growth, deadlock/starvation, database failover, and deployment rollback. Logs alone are not a runbook; exercise recovery and measure RTO/RPO/SLO impact.
