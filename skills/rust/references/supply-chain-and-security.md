# Supply chain and security

A clean advisory scan is one signal. Enterprise dependency control also covers source trust, maintainership, licenses, build-time execution, native code, features, provenance, update response, and deployment inventory.

## Dependency admission

Before adding a crate, inspect:

- Actual need and standard-library/existing-dependency alternatives.
- Maintainers, ownership transfers, release cadence, issue/security process, and repository provenance.
- License expression and compatibility.
- Registry or git source and exact revision.
- Transitive dependencies, duplicate versions, default features, proc macros, build scripts, and native code.
- Unsafe usage and security-sensitive functionality.
- MSRV, targets, no-std/WASM needs, and maintenance horizon.
- Advisory and yanked history.

Pin direct requirements deliberately and review the lockfile diff. Disable default features when they add unneeded capability, but test the selected graph.

## Tool roles

### `cargo audit`

Matches the resolved dependency graph against the RustSec advisory database. It does not enforce license/source policy, review unpublished code, or prove exploit reachability.

### `cargo deny`

Can enforce advisories, licenses, bans/duplicates, and allowed sources according to repository policy. Exceptions need an owner, reason, scope, and expiry.

### `cargo vet`

Maintains human audit criteria and a trust/import chain for dependency versions. It does not replace advisories or local security testing.

Use these together according to risk; do not present them as interchangeable scanners.

## Sources and registries

- Restrict approved registries and git sources.
- Pin git dependencies to reviewed commits.
- Protect registry credentials and publishing tokens with least privilege and short lifetime.
- Defend package names and internal registry resolution against dependency confusion.
- Treat vendored sources as an inventory requiring update and license maintenance.
- Run builds without unnecessary network or secrets.

## Build-time execution

Proc macros and build scripts execute during build. Native toolchains and code generators expand the trust boundary.

- Inspect build scripts and generated artifacts.
- Provide only required environment variables and files.
- Make generation deterministic or record why it cannot be.
- Isolate CI runners and block credential exfiltration.
- Pin compiler, linker, system packages, headers, and code generators.

## SBOM and provenance

Produce release evidence that maps:

- Source revision and repository state.
- Rust toolchain and targets.
- `Cargo.lock` and feature graph.
- Native/system dependencies.
- Build image and command.
- Artifact digest and signing/attestation identity.
- SBOM and license notices.

An SBOM generator may miss dynamically loaded, vendored, generated, or system components. Compare it to the real release image/binary and deployment manifest.

## Vulnerability response

Define:

- Advisory intake and triage ownership.
- Reachability and impact analysis.
- Patch, upgrade, mitigation, or temporary exception criteria.
- Regression and compatibility tests.
- Emergency rebuild, canary, rollback, and disclosure process.
- Customer/internal inventory query from artifact to deployed instance.

Yanked does not necessarily mean vulnerable; non-yanked does not mean safe.

## Application security boundaries

- Validate external data and enforce size/depth/decompression budgets.
- Avoid shell command construction; use argument arrays and allowlisted operations.
- Apply SSRF controls at URL parsing, DNS, redirects, proxy, and egress layers.
- Treat deserialization and archive extraction as resource/path attack surfaces.
- Reauthorize resources at use time.
- Use constant-time and audited cryptographic libraries where the threat model requires it; do not implement cryptographic primitives.
- Redact secrets/PII from error, tracing, panic, and metrics paths.
- Set secure defaults and fail closed when a required control is missing.

## Unsafe and native dependencies

Inventory crates and features that include unsafe, C/C++, assembly, JIT, or dynamically loaded code. Review their ABI, update cadence, sanitizer/fuzz evidence, and deployment libraries. Rust memory safety does not cover defects inside foreign code or unsound safe wrappers.

## Release gate

- Locked dependency resolution succeeds from approved sources.
- Advisory/license/source/ban policy passes or has current explicit exceptions.
- Audit/vet policy meets the product risk tier.
- Build runs in a restricted environment with no unnecessary secrets/network.
- Artifact inventory, SBOM, provenance, signatures, and notices correspond to the shipped bits.
- Security-critical dependency updates run runtime and negative tests, not only compile checks.
