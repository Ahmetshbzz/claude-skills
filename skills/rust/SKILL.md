---
name: rust
description: Use when building or reviewing production Rust services, CLIs, libraries, async systems, or FFI.
---

# Rust Engineering

Use Rust's type and ownership systems to encode real invariants, not to hide unclear behavior behind traits, macros, unsafe blocks, or framework defaults. Preserve the project's architecture and supported toolchain unless a migration is explicitly required.

## Start with evidence

Before changing code:

1. Read the nearest project instructions and the workspace/package manifests.
2. Capture `rustc --version --verbose`, `cargo --version --verbose`, active toolchain, target triples, edition, `rust-version`, resolver, features, and lockfile policy.
3. Inspect the existing crate graph, public API, runtime, error model, unsafe boundaries, database/messaging contracts, and deployment target.
4. Reproduce the failure or write a failing test that expresses the requested behavior.
5. Verify version-sensitive APIs against the installed toolchain and current primary documentation.
6. Define the runtime and operational evidence required beyond compilation.

The maintained source baseline is in [sources and confidence](references/sources-and-confidence.md). Version claims must be rechecked when the installed toolchain or dependency graph differs.

## Execution workflow

### 1. Classify the deliverable

Identify whether the target is a public library, internal library, CLI, async service, background worker, native/FFI component, WASM target, or embedded target. The error surface, MSRV, panic policy, allocator, runtime, binary profile, and compatibility obligations differ.

### 2. Define invariants and ownership

- Model identifiers, units, validated states, and state transitions with domain types.
- Make ownership and borrowing follow real lifetime and mutation rules.
- Keep invalid states unrepresentable where it improves correctness without making ordinary evolution brittle.
- Choose generics, trait objects, enums, or concrete types from extension and performance needs, not ideology.
- Keep public API and semver obligations explicit.

Use [architecture and API design](references/architecture-and-api-design.md).

### 3. Bound every external interaction

- Validate untrusted data before it enters domain logic.
- Carry deadlines and cancellation through I/O.
- Bound bodies, decompression, queues, fan-out, retries, pools, and blocking work.
- Make database transactions and external side effects idempotent where retries or duplicate delivery are possible.
- Reauthorize at the use point; routing or UI state is not authorization.

Use [errors, validation, and configuration](references/errors-validation-and-configuration.md), [async, concurrency, and networking](references/async-concurrency-and-networking.md), and [persistence and messaging](references/persistence-and-messaging.md).

### 4. Contain unsafe and performance work

- Prefer safe Rust until measurement shows a real need or an FFI/hardware boundary requires unsafe.
- Write the safety contract before the unsafe implementation.
- Keep raw pointers, layout assumptions, custom allocation, and manual thread-safety in the smallest reviewable module.
- Benchmark representative workloads; do not trade correctness for a microbenchmark.

Use [unsafe, FFI, and performance](references/unsafe-ffi-and-performance.md).

### 5. Prove the result

Apply the relevant gates from [testing and correctness](references/testing-and-correctness.md), [supply chain and security](references/supply-chain-and-security.md), [operations and delivery](references/observability-operations-and-delivery.md), and [verification runbooks](references/verification-runbooks.md).

Compilation proves type compatibility for one configuration. It does not prove feature combinations, runtime I/O, migrations, cancellation, shutdown, resource limits, FFI soundness, security, or production behavior.

## Non-negotiable rules

- No `unwrap`, `expect`, indexing panic, `panic!`, `todo!`, or `unimplemented!` on production input/control paths unless the invariant is statically established and documented at that point.
- No ignored `Result`, detached task, unbounded channel, unbounded fan-out, or blocking work on an async executor thread.
- No `unsafe` without a local `SAFETY` contract that names every precondition and why the code maintains it.
- No manual `Send` or `Sync` implementation without a reviewed proof covering aliasing, lifetime, mutation, and foreign-library behavior.
- No public library API that exposes an application-only error container as its stable contract.
- No environment reads or wall-clock calls inside domain logic; inject configuration and time.
- No floating-point money. Use an integer minor unit plus currency and checked arithmetic.
- No SQL string interpolation. Use parameters and a migration/transaction policy.
- No external write without idempotency or fencing when retry/duplicate execution is possible.
- No authentication claim treated as authorization; check tenant/resource access at each use point.
- No version, performance, memory, or safety claim without the matching target evidence.
- No dependency addition without checking maintenance, license, source, advisories, transitive impact, features, build scripts, and MSRV.

## Decision references

| Task | Read |
|---|---|
| Toolchain, edition, MSRV, Cargo, workspace, resolver, lockfile | [Language, toolchain, and workspaces](references/language-toolchain-and-workspaces.md) |
| Domain types, ownership, traits, APIs, semver | [Architecture and API design](references/architecture-and-api-design.md) |
| Errors, boundary validation, config, secrets | [Errors, validation, and configuration](references/errors-validation-and-configuration.md) |
| Tokio, tasks, cancellation, channels, Axum, Tower, clients | [Async, concurrency, and networking](references/async-concurrency-and-networking.md) |
| SQLx/Diesel, migrations, transactions, idempotency, messaging | [Persistence and messaging](references/persistence-and-messaging.md) |
| Unsafe contracts, C ABI, callbacks, Miri, sanitizers, profiling | [Unsafe, FFI, and performance](references/unsafe-ffi-and-performance.md) |
| Unit, integration, property, fuzz, concurrency, API tests | [Testing and correctness](references/testing-and-correctness.md) |
| Audit, deny, vet, license, provenance, SBOM | [Supply chain and security](references/supply-chain-and-security.md) |
| Tracing, health, shutdown, SLO, builds, containers | [Observability, operations, and delivery](references/observability-operations-and-delivery.md) |
| Library, CLI, service, async, database, and FFI release gates | [Verification runbooks](references/verification-runbooks.md) |

## Stop conditions

Stop and gather evidence when any of these is unknown:

- Target toolchain, edition, MSRV, features, or deployment triple.
- Ownership or thread-safety contract across an unsafe/FFI boundary.
- Transaction and idempotency boundary for a side effect.
- Cancellation, shutdown, or overload behavior for spawned/blocking work.
- Authorization scope for a resource or tenant.
- A reproducible benchmark or runtime test for the claimed outcome.
- License, source, maintenance, or security status of a required dependency.

When evidence is unavailable, report the exact missing build, test, target, database, service, or device. Do not replace it with an assumption.
