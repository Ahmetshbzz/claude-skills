# Sources and confidence

Last primary-source review: 2026-08-27.

Rust stable releases, crate APIs, MSRV, advisories, and nightly tooling change frequently. Verify the installed toolchain, lockfile, feature graph, target, and current project documentation before applying version-sensitive guidance.

## Language and Cargo

- [Rust 1.98.0 release](https://blog.rust-lang.org/2026/08/20/Rust-1.98.0/) — stable release current at the review date.
- [Rust Reference](https://doc.rust-lang.org/reference/) — normative language reference.
- [Rust 2024 Edition Guide](https://doc.rust-lang.org/edition-guide/rust-2024/) — edition behavior and migration.
- [Cargo workspaces](https://doc.rust-lang.org/cargo/reference/workspaces.html) — workspace inheritance and resolver rules.
- [Cargo resolver](https://doc.rust-lang.org/cargo/reference/resolver.html) — feature and dependency resolution.
- [Cargo lock files](https://doc.rust-lang.org/cargo/guide/cargo-toml-vs-cargo-lock.html) — manifest and lockfile roles.
- [Cargo profiles](https://doc.rust-lang.org/cargo/reference/profiles.html) — build profile behavior.
- [Rust API Guidelines](https://rust-lang.github.io/api-guidelines/) — public library design checklist; guidance rather than language law.
- [Clippy documentation](https://doc.rust-lang.org/clippy/) and [rustfmt](https://github.com/rust-lang/rustfmt) — official quality tooling.

## Async, services, and persistence

- [Tokio tutorial](https://tokio.rs/tokio/tutorial) — official runtime concepts.
- [Tokio graceful shutdown](https://tokio.rs/tokio/topics/shutdown) — cancellation and task-waiting patterns.
- [Tokio `spawn_blocking`](https://docs.rs/tokio/latest/tokio/task/fn.spawn_blocking.html) — blocking boundary and cancellation limitations.
- [Axum documentation](https://docs.rs/axum/latest/axum/) — router, extractor, response, and error contracts.
- [Tower documentation](https://docs.rs/tower/latest/tower/) — middleware, readiness, backpressure, timeout, and load-shed abstractions.
- [SQLx repository and documentation](https://github.com/launchbadge/sqlx) — supported runtimes, databases, macros, and offline metadata.
- [Diesel guides](https://diesel.rs/guides/) — typed query and migration model.

## Unsafe, testing, and security

- [Rustonomicon](https://doc.rust-lang.org/nomicon/) — advanced unsafe guidance; not a complete formal specification.
- [Unsafe Code Guidelines reference](https://rust-lang.github.io/unsafe-code-guidelines/) — evolving model; check status before relying on unsettled details.
- [Miri](https://github.com/rust-lang/miri) — interpreter and documented undefined-behavior coverage/limits.
- [Rust sanitizer documentation](https://doc.rust-lang.org/beta/unstable-book/compiler-flags/sanitizer.html) — nightly and platform-dependent sanitizer interface.
- [Rust fuzz book](https://rust-fuzz.github.io/book/) — cargo-fuzz/libFuzzer workflow.
- [Loom](https://github.com/tokio-rs/loom) — concurrency permutation testing for modeled code.
- [RustSec Advisory Database](https://rustsec.org/) and [cargo-audit](https://github.com/rustsec/rustsec/tree/main/cargo-audit) — advisory matching.
- [cargo-deny](https://embarkstudios.github.io/cargo-deny/) — advisory, license, ban, and source policy.
- [cargo-vet](https://mozilla.github.io/cargo-vet/) — human audit and trust-chain workflow.

## Operations

- [tracing](https://docs.rs/tracing/latest/tracing/) — structured async-aware diagnostics.
- [OpenTelemetry Rust](https://opentelemetry.io/docs/languages/rust/) — telemetry integration status and guidance.
- [rustup cross-compilation](https://rust-lang.github.io/rustup/cross-compilation.html) — target installation baseline; linker/system dependencies remain target-specific.

## Confidence model

- High: behavior reproduced with the exact stable toolchain, target, features, and locked dependencies.
- High: language/Cargo behavior stated by matching official documentation.
- Medium: crate behavior from current official docs but not exercised with the deployment feature graph.
- Low: performance, allocation, binary size, compile time, or capacity claims without a representative benchmark.
- Unverified until target testing: FFI soundness, sanitizer availability, cross compilation, libc/musl behavior, database compatibility, and kernel/container limits.
