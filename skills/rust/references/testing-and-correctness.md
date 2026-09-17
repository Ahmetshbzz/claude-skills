# Testing and correctness

Test properties at the narrowest authoritative boundary, then add integration layers. A large unit suite does not replace database, network, target, FFI, or deployment evidence.

## Test layers

### Unit tests

Use for pure domain rules, state transitions, parsing helpers, arithmetic, error mapping, and deterministic algorithms. Keep tests behavior-focused and table-driven where it improves coverage.

### Integration tests

Use `tests/` or dedicated test crates for public API, process, filesystem, database, network, feature, and cross-crate behavior. Exercise the same configuration and permissions the product uses.

### Documentation tests

Public examples are API contracts. Keep them minimal, compilable, and explicit about hidden setup or fallible behavior. Run `cargo test --doc` and `cargo doc` with warnings policy.

### End-to-end tests

Exercise the built binary/service with real transport, auth, database, migration, shutdown, and failure behavior. Mock success is not runtime success.

## Property tests

Use property-based testing for broad input/state spaces:

- Parse/serialize round trips with version rules.
- Money allocation and conservation.
- State-machine legal transitions.
- Idempotency under duplicate commands/events.
- Ordering, pagination, and cursor invariants.
- Boundary lengths, numeric overflow, and Unicode normalization.

Write meaningful generators and shrinkable domain values. A tautological property adds no evidence.

## Fuzzing

Fuzz untrusted parsers, decoders, protocol/state machines, FFI wrappers, and custom binary formats.

- Seed with representative valid and malformed corpus items.
- Bound allocation and execution.
- Preserve and minimize crashes.
- Run with appropriate sanitizers where supported.
- Convert fixed crashes into regression tests.
- Track target/toolchain/corpus version and duration.

Fuzzing without a crash does not prove safety; it shows only explored executions.

## Concurrency tests

- Test cancellation at every wait point.
- Test full and closed channels.
- Test task panic and supervisor response.
- Test lock ordering and shutdown races.
- Use Loom for small synchronization components rewritten/modelled with its primitives.
- Run sustained real-runtime tests for behavior Loom does not model.
- Use ThreadSanitizer where supported and compatible.

Avoid sleep-based synchronization when an event, barrier, paused clock, or deterministic scheduler can express the condition.

## Compile-time tests

For libraries whose contract includes types, macros, or compile failures:

- Test examples that must compile.
- Use compile-fail UI tests for prohibited states or diagnostics.
- Normalize only unstable diagnostic details.
- Test public macros across supported editions and crate renames where relevant.

Do not snapshot complete compiler output without a maintenance reason.

## Feature and target matrix

At minimum consider:

- Default features.
- `--no-default-features` for supported minimal builds.
- `--all-features` only if the combination is valid.
- Supported feature combinations.
- Declared MSRV and current stable.
- Target operating systems/architectures/libc variants.
- Debug and production release profiles where behavior can differ.

Use a feature-power-set tool only when the matrix is meaningful and bounded; exclude impossible combinations explicitly.

## Test doubles

- Prefer fakes that implement the same behavioral contract for deterministic domain/application tests.
- Use mocks for interaction requirements that are themselves contractual.
- Do not mock the database when SQL, isolation, constraint, migration, or RLS behavior is under test.
- Do not mock network libraries when TLS, proxy, timeout, redirect, body limit, or protocol behavior is under test.
- Keep external sandbox/real-service tests separate and label their credentials/environment requirements.

## Quality gates

Typical repository gates:

```bash
cargo fmt --check
cargo clippy --workspace --all-targets --all-features -- -D warnings
cargo test --workspace --all-targets --all-features
cargo test --workspace --doc
cargo doc --workspace --no-deps
```

Adapt feature flags to the supported matrix. A blanket `-D warnings` policy requires a pinned/managed toolchain because new compiler lints can break unchanged code.

Also run when applicable:

- MSRV build/test.
- Public API/semver comparison.
- Integration database/service tests.
- Miri, sanitizer, fuzz, and Loom jobs.
- Cross-target build and target runtime smoke.
- Benchmarks with regression thresholds designed from variance.

## Coverage and mutation

Coverage shows executed code, not asserted correctness. Use it to find blind spots, not as the only acceptance criterion. Mutation testing can reveal weak assertions but needs scoped budgets and triage.

Every critical invariant should have a direct test even if line coverage is high.
