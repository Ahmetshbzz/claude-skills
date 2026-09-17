# Sources and confidence

Last primary-source review: 2026-08-27. Go 1.27.0 and the supported 1.26 line were current at review time; verify the repository directive, toolchain, and patch releases before applying details.

## Primary sources

- [Go release history](https://go.dev/doc/devel/release) — supported releases and security/bug-fix patches.
- [Go 1.27 release notes](https://go.dev/doc/go1.27) — language, runtime, library, and tool changes.
- [Go specification](https://go.dev/ref/spec) — normative language behavior.
- [`net/http`](https://pkg.go.dev/net/http) — server/client contracts and limits.
- [`sync`](https://pkg.go.dev/sync) — synchronization primitives including `sync.Map` use cases.
- [Managing dependencies](https://go.dev/doc/modules/managing-dependencies) — module and toolchain workflow.
- [Go vulnerability management](https://go.dev/security/vuln/) — `govulncheck` and advisory model.
- [Go memory model](https://go.dev/ref/mem) — synchronization and ordering.

## Confidence

- High: standard-library behavior tested with the declared toolchain and target.
- Medium: third-party framework/driver behavior verified from current docs but not integration-tested.
- Low: throughput, allocation, concurrency, or architectural superiority claims without production-like measurement.
- Reverify on Go patch/minor changes, module graph changes, database/broker versions, and deployment target changes.
