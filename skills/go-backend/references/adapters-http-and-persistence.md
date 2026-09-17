# Adapters: HTTP & Persistence

## Contents
- net/http routing (1.22+)
- Middleware composition
- Server timeouts
- Outbound HTTP client
- Persistence with pgx
- sqlc for typed queries
- Parameterized queries (no injection)
- Security defaults

## net/http routing (1.22+)

The stdlib mux does method + path patterns — no third-party router needed for most services.
```go
mux := http.NewServeMux()
mux.HandleFunc("GET /users", listUsers)
mux.HandleFunc("POST /users", createUser)
mux.HandleFunc("GET /users/{id}", getUser)
mux.HandleFunc("GET /files/{path...}", serveFiles)   // multi-segment wildcard

func getUser(w http.ResponseWriter, r *http.Request) {
    id := r.PathValue("id")   // then parse/validate (see errors-and-validation.md)
}
```
More specific patterns win regardless of registration order; method mismatch → automatic 405; registering `GET` also registers `HEAD`. The HTTP handler stays thin: parse+validate → call the use-case handler → format the response. No business logic here.

## Middleware composition

```go
type Middleware func(http.Handler) http.Handler

func chain(h http.Handler, mws ...Middleware) http.Handler {
    for i := len(mws) - 1; i >= 0; i-- { h = mws[i](h) }
    return h
}
handler := chain(mux, recoverMW, RequestLogger(logger), otelMW, corsMW)
```

## Server timeouts

Set `ReadHeaderTimeout` and `IdleTimeout`; choose whole-request `ReadTimeout`/`WriteTimeout` only after considering uploads, streaming, and per-route deadlines. `ReadTimeout` covers the entire body and cannot express a route-specific upload policy.
```go
&http.Server{
    ReadHeaderTimeout: 5 * time.Second,
    IdleTimeout:       120 * time.Second,
    MaxHeaderBytes:    1 << 20,
}
```
Use `http.MaxBytesReader` before decoding bodies and request-context deadlines around bounded handler work. For streaming, use `http.ResponseController` deadlines deliberately and test slow clients.

## Outbound HTTP client

Inject and reuse a client/transport; clients are concurrency-safe and contain connection pools. A total `Client.Timeout` is useful for bounded request/response bodies but also includes reading the body, so use request contexts and phase-specific transport timeouts for streaming.
```go
transport := http.DefaultTransport.(*http.Transport).Clone()
transport.TLSClientConfig = &tls.Config{MinVersion: tls.VersionTLS12}
client := &http.Client{
    Timeout:   10 * time.Second,
    Transport: transport,
}
```
Always build requests with `http.NewRequestWithContext(ctx, ...)`. Close response bodies; consume expected bounded bodies to EOF for reuse, but never drain an unlimited untrusted body.

## Persistence with pgx

Use `pgx/v5` (`pgxpool`) for Postgres. Pass `ctx` to every call; set pool sizing from config.
```go
poolCfg, err := pgxpool.ParseConfig(cfg.DB.DSN)
if err != nil { return fmt.Errorf("parse database config: %w", err) }
poolCfg.MaxConns = cfg.DB.MaxConns
pool, err := pgxpool.NewWithConfig(ctx, poolCfg)
// queries take ctx; use tx for the UpdateByID(fn) pattern (see application-and-cqrs.md)
row := pool.QueryRow(ctx, `SELECT id, email FROM users WHERE id=$1`, id)
```
The repository implementation maps DB rows ⇄ domain types explicitly — the domain type has no DB tags. Keep one aggregate per transaction; write outbox rows in the same tx (see `events-and-messaging.md`).

## sqlc for typed queries

`sqlc` generates type-safe Go from SQL at build time — no runtime SQL string assembly, parameters are typed.
```yaml
# sqlc.yaml
version: "2"
sql:
  - engine: "postgresql"
    queries: "queries.sql"
    schema: "schema.sql"
    gen:
      go:
        package: "db"
        sql_package: "pgx/v5"
```
Pin sqlc via the `go.mod` `tool` directive. (sqlc is third-party — verify current config.) sqlc generates a data-access layer; the repository adapter still maps its rows into domain types.

## Parameterized queries (no injection)

```go
// BAD: injection
db.Query("SELECT * FROM users WHERE email = '" + email + "'")
// GOOD: parameters sent separately (pgx uses the extended protocol by default)
pool.Query(ctx, `SELECT id, email FROM users WHERE email=$1`, email)
```
Never concatenate data values into SQL. Parameterize values; allowlist and quote dynamic identifiers because placeholders cannot represent identifiers. sqlc reduces hand-written query plumbing but does not validate authorization or dynamic fragments.

## Security defaults

- Validate all external input at the boundary; parse path/query params into typed values.
- `crypto/rand` for anything security-sensitive — never `math/rand`.
- TLS ≥ 1.2 unless a stricter, tested interoperability policy applies; never use `InsecureSkipVerify` as a production shortcut.
- `os.Root` (1.24) for any filesystem access driven by untrusted paths (blocks traversal).
- Secrets: never logged (implement `slog.LogValuer`), loaded from env (`unset` after read) or mounted files.
- `http.CrossOriginProtection` (1.25) for CSRF on mutation endpoints.
- Run `govulncheck ./...` in CI.
