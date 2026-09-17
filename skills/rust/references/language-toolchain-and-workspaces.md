# Language, toolchain, and workspaces

The repository declares its compatibility contract; the developer's current stable toolchain does not. Capture edition, `rust-version`, toolchain channel, targets, resolver, feature graph, and lockfile before changing code.

## Toolchain evidence

```bash
rustc --version --verbose
cargo --version --verbose
rustup show active-toolchain
rustup target list --installed
cargo metadata --format-version 1 --locked
```

Also inspect `rust-toolchain.toml`, every workspace/package `Cargo.toml`, `.cargo/config.toml`, `Cargo.lock`, CI matrix, container/toolchain image, and release target.

At the 2026-08-27 review, Rust 1.98.0 was current stable and Rust 2024 was the current edition for new compatible code. These facts do not authorize changing an existing project's MSRV or edition without migration evidence.

## Edition, MSRV, and channel

Keep these separate:

- `edition` controls language and Cargo compatibility behavior.
- `rust-version` declares the minimum supported Rust version for a package.
- `rust-toolchain.toml` selects a toolchain for contributors/CI.
- A target triple selects code generation and platform libraries.
- Nightly enables unstable features/tools and creates an explicit operational dependency.

A crate can use edition 2024 while supporting an older stable compiler if all used features and dependencies satisfy that MSRV. Verify rather than infer.

For public libraries:

- Treat MSRV increases as a compatibility decision and document policy.
- Test the declared MSRV with the intended feature set.
- Avoid accidentally raising MSRV through a transitive dependency or generated lockfile.
- Test current stable separately to catch warnings and ecosystem changes.

## Workspace design

Use a workspace when crates share one product, build graph, release process, or test matrix. Do not split crates merely to mimic architectural layers.

For a virtual workspace, set the resolver explicitly:

```toml
[workspace]
members = ["crates/domain", "crates/service", "crates/adapters"]
resolver = "3"

[workspace.package]
edition = "2024"
rust-version = "1.98"
license = "Apache-2.0"

[workspace.dependencies]
serde = { version = "1.0.219", features = ["derive"] }

[workspace.lints.rust]
unsafe_code = "forbid"
```

The versions are examples, not current recommendations. Resolve and pin versions from the actual project and policy.

Workspace inheritance reduces drift, but each public crate still needs correct package metadata and feature/API design. Keep domain crates independent from runtime/framework crates only when the dependency direction is real and tested.

## Resolver and features

Cargo features are additive configuration, not a general mutually exclusive switch system.

- Avoid feature combinations that silently change public semantics.
- Use `dep:` syntax and private helper features where they clarify exposure.
- Test default, no-default, all-features, and supported combinations.
- Do not assume `--all-features` represents a valid product if features are intentionally incompatible; encode and test the supported matrix.
- Inspect duplicate dependency versions and feature unification with `cargo tree`.

Useful probes:

```bash
cargo tree --workspace --all-features
cargo tree --duplicates
cargo tree -e features
```

## Lockfile and reproducibility

- Commit `Cargo.lock` for applications, services, CLIs, and workspace products.
- Public libraries normally publish dependency requirements from `Cargo.toml`; keep a lockfile for repository CI/examples when it provides reproducible development evidence, but do not confuse it with downstream resolution.
- Use `--locked` when the lockfile must not change.
- Use `--offline` only when the required registry/git data is already available.
- `--frozen` combines locked and offline behavior; it does not verify artifact provenance.

Pin git dependencies to a reviewed revision. Restrict alternative registries and source replacement through policy. Vendoring can improve availability and inspection but requires an update and provenance process.

## Build profiles

Choose profile settings from measured behavior:

- Overflow checks and debug assertions affect failure behavior.
- LTO, codegen units, opt level, panic strategy, strip, and incremental affect build time, binary size, diagnostics, and runtime.
- `panic = "abort"` changes unwinding and FFI behavior; it is not a generic optimization.
- Package-specific profile overrides can create multiple codegen assumptions.

Benchmark and test the actual release profile. Debug test success does not prove release behavior.

## Build scripts, proc macros, and native dependencies

Build scripts and proc macros execute code during build:

- Review source and transitive ownership.
- Restrict network and secret access in CI.
- Make generated output deterministic.
- Pin system/native library discovery and linker behavior.
- Record required compilers, headers, pkg-config files, and environment variables.
- Test clean builds on each target image.

## Upgrade gate

For toolchain, edition, resolver, or dependency upgrades:

1. Capture current test/build/API evidence.
2. Run edition migration lints without blindly accepting rewrites.
3. Update one compatibility boundary at a time.
4. Test supported features, targets, MSRV, stable, docs, examples, and public API.
5. Inspect lockfile and dependency/source/license drift.
6. Benchmark compile/runtime/binary changes only where they matter.
7. Keep rollback possible until runtime and deployment evidence is green.
