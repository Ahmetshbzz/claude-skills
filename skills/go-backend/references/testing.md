# Testing

## Contents
- Table-driven tests
- Cleanup & test context
- Fakes vs mocks
- Integration tests (testcontainers-go)
- Time-dependent tests (synctest)
- Benchmarks
- Fuzzing
- Coverage expectations

## Table-driven tests

```go
func TestValidateEmail(t *testing.T) {
    tests := []struct {
        name    string
        input   string
        wantErr error
    }{
        {"valid", "user@example.com", nil},
        {"no at-sign", "userexample.com", ErrInvalidEmail},
        {"empty", "", ErrInvalidEmail},
    }
    for _, tt := range tests {
        t.Run(tt.name, func(t *testing.T) {
            t.Parallel()
            err := ValidateEmail(tt.input)
            if !errors.Is(err, tt.wantErr) {
                t.Errorf("ValidateEmail(%q) = %v, want %v", tt.input, err, tt.wantErr)
            }
        })
    }
}
```
Message format: `Func(input) = got, want X` ("got" before "want"). Never call `t.Fatal`/`FailNow` from a spawned goroutine — use `t.Error` + return. Mark helpers with `t.Helper()`.

## Cleanup & test context

```go
t.Cleanup(func() { srv.Close() })  // runs after the test, even on failure
dir := t.TempDir()                 // auto-removed
ctx := t.Context()                 // 1.24+: cancelled when the test ends
```

## Fakes vs mocks

Prefer **fakes** (small in-memory implementations of the consumer-side interface) over call-sequence mocks — fakes assert behavior, mocks assert calls and turn brittle.

```go
type fakeUserRepo struct{ users map[uuid.UUID]*User }
func (r *fakeUserRepo) FindByID(_ context.Context, id uuid.UUID) (*User, error) {
    u, ok := r.users[id]
    if !ok { return nil, ErrNotFound }
    return u, nil
}
```
Because interfaces live on the consumer side, the domain/app layers test against fakes with no DB.

## Integration tests (testcontainers-go)

Use a real, version-pinned Postgres container. Keep a fast unit lane, and run integration tests in CI rather than making `-short` the only default developers ever exercise.
```go
func TestUserRepo(t *testing.T) {
    if testing.Short() { t.Skip() }
    ctx := t.Context()

    pg, err := postgres.Run(ctx, "postgres:18-alpine",
        postgres.WithDatabase("testdb"),
        postgres.WithUsername("test"), postgres.WithPassword("test"),
        postgres.BasicWaitStrategies())
    if err != nil { t.Fatalf("container: %v", err) }
    t.Cleanup(func() { _ = pg.Terminate(context.Background()) })

    dsn, err := pg.ConnectionString(ctx, "sslmode=disable")
    if err != nil { t.Fatalf("connection string: %v", err) }
    pool, err := pgxpool.New(ctx, dsn)
    if err != nil { t.Fatalf("pool: %v", err) }
    t.Cleanup(pool.Close)
    // run migrations, then exercise the repo against real SQL
}
```
If tests share a container, isolate each with a schema/database or rollback strategy and prove parallel safety. Do not rely on a library-specific snapshot API without checking the pinned version.

## Time-dependent tests (synctest)

Use `testing/synctest` (1.25 stable) for timeouts, retries/backoff, rate limiters, tickers — virtual clock, no real sleeping, no flakes. See `concurrency.md`.

## Benchmarks

```go
func BenchmarkProcess(b *testing.B) {
    for b.Loop() { process(data) }   // 1.24+: replaces for i := 0; i < b.N; i++
}
```

## Fuzzing

```go
func FuzzParse(f *testing.F) {
    f.Add(`{"name":"x","amount":1}`)
    f.Fuzz(func(t *testing.T, s string) {
        var p Payload
        _ = json.Unmarshal([]byte(s), &p) // must not panic; assert invariants
    })
}
// go test -fuzz=FuzzParse -fuzztime=60s
```
Fuzz parsers and any code handling untrusted bytes.

## Coverage expectations

Set coverage expectations from risk and regression history rather than a universal percentage. Domain/application branches should be dense; adapters need integration and contract evidence. CI runs `go test -race -count=1 ./...` on supported targets; treat race failures as hard stops and report only measured coverage.
