# Verification runbooks

Classify every result as verified, partial, failed, or unverified against a named target. Use fresh command output; do not promote compilation to runtime proof.

## Baseline inventory

```bash
rustc --version --verbose
cargo --version --verbose
rustup show active-toolchain
rustup target list --installed
cargo metadata --format-version 1 --locked
cargo tree --workspace --all-features
cargo tree --duplicates
```

Record edition, `rust-version`, resolver, targets, features, lockfile, native libraries, and deployment image.

## Standard repository gate

Adapt feature selection to the supported matrix:

```bash
cargo fmt --check
cargo clippy --workspace --all-targets --all-features -- -D warnings
cargo test --workspace --all-targets --all-features
cargo test --workspace --doc
cargo doc --workspace --no-deps
```

If all features are not a valid combination, run the explicitly supported combinations instead. Run commands with `--locked` when the lockfile is part of the product contract.

## Library gate

- Declared MSRV and current stable build/test.
- Default, minimal, all valid feature combinations.
- Documentation examples and public API tests.
- Supported targets.
- Semver/public API comparison against the release baseline.
- Error, panic, safety, blocking, cancellation, and platform docs.
- Downstream fixture crates for important integration contracts.

## CLI gate

- Successful and failing command behavior.
- Stable exit codes.
- stdout/stderr separation and machine-readable output.
- Invalid config, missing secret, permission denied, interrupted operation, and partial side effect.
- Signal handling and terminal/non-terminal behavior.
- Installation and smoke test from the packaged artifact.
- No secret exposure in arguments, help, diagnostics, or shell completion.

## Async service gate

- Real listener, request/message transport, auth, and database/service dependencies.
- Body/header/decompression/concurrency/queue limits.
- Deadlines and cancellation at each wait.
- Task panic supervision.
- Overload rejection/load shedding.
- SIGTERM drain with in-flight request, transaction, message, and blocking work.
- Telemetry flush, redaction, and bounded cardinality.
- Load/soak test with p95/p99 latency and memory/task trends.

## Database and messaging gate

- Migrations from every supported prior state on production-like data.
- Real permissions and RLS/tenant negative tests.
- Constraint, isolation, deadlock/serialization, pool exhaustion, and cancellation.
- Idempotency-key conflict/replay.
- Crash before/after database commit, external publish, acknowledgment, and retry.
- Duplicate, reordered, delayed, and poison messages.
- Reconciliation and backup restore.

For SQLx offline macros, verify prepared metadata freshness in CI and run a separate live-database suite. Neither replaces the other.

## Unsafe and FFI gate

- Written safety contract reviewed against implementation.
- Partial initialization and every cleanup path.
- Null, misaligned, invalid length, callback, thread, cancellation, and foreign failure cases.
- Miri for interpretable wrapper logic.
- Applicable native sanitizer builds.
- Fuzz/property tests for input and state boundary.
- Concurrency model tests and long-running leak test.
- ABI smoke test against the exact shipped foreign library.

No single tool proves soundness.

## Supply-chain gate

- Locked graph from approved sources.
- `cargo audit` advisory result.
- `cargo deny` advisory/license/ban/source policy.
- `cargo vet` criteria where required.
- Proc-macro, build-script, native, and unsafe inventory.
- SBOM/provenance/signature/notice match to artifact digest.
- Exception owner, scope, reason, and expiry.

Tool availability and exact command flags must be verified before claiming these gates passed.

## Cross-target and release gate

- Build in the pinned release environment.
- Run artifact on each supported target; cross build alone is partial.
- Validate libc, DNS, TLS, certificates, time zone, filesystem, permissions, and signals.
- Run smoke and rollback in the deployment platform.
- Verify health/readiness and resource limits.
- Compare SLO, errors, memory, CPU, binary size, and domain outcomes to baseline.

## Evidence report

For each command retain:

- Command and sanitized environment.
- Toolchain, target, features, and artifact digest.
- Exit code and relevant output.
- Test count and skipped/ignored tests.
- External services/fixtures used.
- Scope limitations.

Use these labels:

- Verified: complete named target and acceptance test passed.
- Partial: narrower compile/static/mock layer passed.
- Failed: observed behavior violates the requirement.
- Unverified: required target, tool, service, credential, or measurement was unavailable.
