# Language and toolchain (Go 1.27 and 1.26)

## Contents
- Current version & support
- Go 1.27 highlights
- Go 1.26 highlights
- Go 1.24 highlights still in daily use
- Modern stdlib to default to
- Modules & workspaces
- Tooling (vet, fix, govulncheck, golangci-lint)
- Deprecated / discouraged patterns

## Current version & support

- At the 2026-08-27 source review, **Go 1.27.0** was current and **Go 1.26.7** was the supported previous line. Re-check [Go release history](https://go.dev/doc/devel/release) before pinning.
- Only the latest two majors get fixes (1.26, 1.25). **1.24 is out of support** — upgrade.
- Set `go` in `go.mod` to the minimum language/module behavior actually required; set `toolchain` to the preferred build version. Verify bootstrap requirements from the matching release notes.

## Go 1.27 highlights ([go.dev/doc/go1.27](https://go.dev/doc/go1.27))

- Generic methods expand API design options; do not migrate concrete APIs without a present need and compatibility test.
- The goroutine-leak profile is available through `runtime/pprof`; validate its operational cost and access controls before exposing it.
- `net/http` adds header-value-count control. Treat it as one layer alongside byte limits, timeouts, trusted-proxy normalization, and request-smuggling defenses.
- `encoding/json/v2`, `testing/synctest` additions, and other new APIs require matching release documentation and migration tests before adoption.

## Go 1.26 highlights ([go.dev/doc/go1.26](https://go.dev/doc/go1.26))

- **Green Tea GC default** — behavior and tuning changed in the current toolchain line. Verify the active release notes and benchmark allocation-heavy workloads on the deployment architecture; release benchmarks are not a service-level guarantee.
- **`new(expr)`** — `new` accepts an initializer expression, not just a type. Handy for optional pointer fields in serialization.
- **Self-referential generic type params** — `type Adder[A Adder[A]] interface { Add(A) A }`.
- **`errors.AsType[E error](err) (E, bool)`** — type-safe, faster generic version of `errors.As`.
- **`slog.NewMultiHandler(...)`** — fan logs out to multiple handlers (e.g. JSON + OTel) without a third-party package.
- **`go fix` revamped** as the home of modernizers such as `rangeint`, `minmax`, and `newexpr`: `go fix ./...`, preview `go fix -diff ./...`.
- Verify `net/http` redirect semantics and `httputil.ReverseProxy` migration guidance against the active Go release. Treat runtime, cgo, and standard-library performance claims as workload-specific and benchmark them on the target.

## Go 1.25 highlights ([go.dev/doc/go1.25](https://go.dev/doc/go1.25))

- **`testing/synctest` stable** — `synctest.Test(t, fn)` runs in a goroutine "bubble" with a virtual clock; `synctest.Wait()` blocks until all bubbled goroutines are durably blocked. Use for timeouts, backoff, tickers — no real sleeping, no flakes.
- **Container-aware `GOMAXPROCS`** — on Linux, defaults to the cgroup CPU limit (not host CPU count) and updates if the limit changes. Critical for Kubernetes; stops CPU throttling. `runtime.SetDefaultGOMAXPROCS()` resets.
- **`sync.WaitGroup.Go(fn)`** — fan out goroutines without manual `Add`/`Done`.
- New `go vet` analyzers: `waitgroup` (misplaced `Add`), `hostport` (use `net.JoinHostPort`).
- `net/http.CrossOriginProtection` — built-in Fetch-metadata CSRF protection.
- Trace flight recorder (`runtime/trace.FlightRecorder`) — low-overhead in-memory ring buffer of recent traces. `encoding/json/v2` available as `GOEXPERIMENT=jsonv2` (not default).

## Go 1.24 highlights still in daily use ([go.dev/doc/go1.24](https://go.dev/doc/go1.24))

- **`tool` directive in `go.mod`** — `go get -tool ...`, `go tool ...`; replaces the `tools.go` blank-import hack. Pin dev tools per module.
- **`os.Root`** — `os.OpenRoot(dir)` confines all file ops to a directory; blocks path traversal and escaping symlinks. Use for any untrusted path input.
- **`runtime.AddCleanup`** — replaces `runtime.SetFinalizer` (multiple cleanups, interior pointers, no GC-cycle leaks).
- **`omitzero` JSON tag** — omits zero `time.Time`/structs correctly (uses `IsZero()`); cleaner than `omitempty`.
- `weak` package (weak pointers for caches); generic type aliases; `b.Loop()` for benchmarks; `t.Context()` in tests; `crypto/rand.Text()`.

## Modern stdlib to default to

```go
errors.Is(err, ErrX); errors.As(err, &target); errors.Join(e1, e2)
v, ok := errors.AsType[*fs.PathError](err)        // 1.26
slices.Sort(s); slices.Contains(s, x); slices.Collect(seq)
maps.Keys(m); maps.Clone(m)
for i := range n { }                              // 1.22 integer range
for line := range strings.Lines(s) { }            // 1.24
n := rand.IntN(100)                               // math/rand/v2 (auto-seeded)
addr := net.JoinHostPort(host, port)              // not fmt.Sprintf("%s:%d", ...)
```

## Modules & workspaces

```go
// go.mod
module example.com/svc
go 1.25                 // minimum required
toolchain go1.27.0      // reviewed toolchain snapshot; update deliberately
tool github.com/sqlc-dev/sqlc/cmd/sqlc   // 1.24+
```
```bash
go mod tidy                     # after every dependency change
go get example.com/dep@v1.2.3
go get go@1.27 toolchain@go1.27.0 # bump deliberately; review go.mod/go.sum
go get -tool <tool>             # add a tool dependency
go tool <tool> ...              # run a pinned tool
# Prefer repository/CI configuration over mutating a developer's global go env.
```
Workspaces (`go.work` with `use ./mod`) for multi-module repos; `go work sync`.

## Tooling

```bash
go build ./...
go vet ./...
go test -race -count=1 ./...
govulncheck ./...                 # reachable CVEs only; install golang.org/x/vuln/cmd/govulncheck
golangci-lint run                 # pin a version in CI
gofumpt -w .                      # stricter gofmt
go fix -diff ./...                # preview 1.26 modernizers
go fix ./...                      # apply only in a reviewed, scoped change
```
golangci-lint v2 (`.golangci.yml` with `version: "2"`): enable `errcheck`, `govet`, `staticcheck` (covers gosimple/unused/stylecheck — don't enable those separately), `errorlint`, `bodyclose`, `noctx`, `gosec`, `intrange`, `copyloopvar`, `perfsprint`, `misspell`, `tenv`. (golangci-lint is third-party — verify config against its current docs.)

## Deprecated / discouraged patterns

| Avoid | Use |
|---|---|
| `io/ioutil.*` | `io.*` / `os.*` |
| `math/rand.Seed()` (no-op since 1.24) | `math/rand/v2` (auto-seeded), or `rand.New(rand.NewSource(seed))` for reproducible |
| Empty interface used as a shortcut | Concrete types, generics with meaningful constraints, or a narrow named interface |
| `runtime.SetFinalizer` | `runtime.AddCleanup` |
| `fmt.Sprintf("%s:%d", host, port)` | `net.JoinHostPort` |
| `for i := 0; i < b.N; i++` | `for b.Loop()` |
| `httputil.ReverseProxy.Director` | `.Rewrite` (1.26) |
| `crypto/rsa` PKCS#1 v1.5, `cipher` CFB/OFB | OAEP, AEAD (GCM) |
| `tools.go` blank imports | `tool` directive |
