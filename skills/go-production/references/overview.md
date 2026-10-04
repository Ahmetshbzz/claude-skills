# Go Production — Overview

## Project layout

```
myservice/
├── cmd/
│   └── server/main.go        # entry point, under 50 lines
├── internal/                 # external packages cannot import this
│   ├── domain/               # business logic, DDD aggregates
│   ├── app/                  # use case, command, and query handlers
│   ├── adapter/
│   │   ├── http/             # handler and router
│   │   ├── postgres/         # repository implementation
│   │   └── kafka/            # event publisher and consumer
│   └── platform/             # logger, config, tracing
├── pkg/                      # public API (rare)
├── api/                      # OpenAPI or protobuf specs
├── migrations/
├── go.mod
└── Makefile
```

Rule: `cmd/` wires the adapters. `internal/domain` imports nothing. `internal/adapter` imports the domain.

## HTTP server — standard library

```go
mux := http.NewServeMux()
mux.HandleFunc("GET /users/{id}", getUserHandler)
mux.HandleFunc("POST /users", createUserHandler)

srv := &http.Server{
    Addr:              ":8080",
    Handler:           loggingMiddleware(recoveryMiddleware(mux)),
    ReadHeaderTimeout: 5 * time.Second,
    ReadTimeout:       30 * time.Second,
    WriteTimeout:      30 * time.Second,
    IdleTimeout:       120 * time.Second,
}

// Graceful shutdown
ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
defer stop()

go func() {
    if err := srv.ListenAndServe(); err != nil && !errors.Is(err, http.ErrServerClosed) {
        slog.Error("server error", slog.Any("err", err))
    }
}()
<-ctx.Done()
shutdownCtx, cancel := context.WithTimeout(context.Background(), 30*time.Second)
defer cancel()
srv.Shutdown(shutdownCtx)
```

Standard library instead of Chi, Gin, or Echo: pattern routing and method matching have been in `net/http` since 1.22.

## Dependency injection

Constructor injection, no framework.

```go
// main.go
db := postgres.Connect(cfg.DB)
userRepo := postgres.NewUserRepo(db)
mailer := smtp.NewMailer(cfg.SMTP)
userSvc := service.NewUserService(userRepo, mailer, logger)
```

Wire, fx, and dig are not necessary — explicit beats magical. Ten or more dependencies in one constructor is a design problem, not a wiring problem.

## Recommended stack

- HTTP: standard library `net/http`
- Database: `pgx/v5` with `sqlc`
- Migrations: `goose` or `golang-migrate`
- Config: `github.com/caarlos0/env/v11` with `godotenv`
- Validation: `go-playground/validator/v10`
- HTTP client: standard library, plus `resty` where a client abstraction helps
- Logging: standard library `slog`
- Testing: `testify` and `testcontainers-go`
- Metrics: `prometheus/client_golang`
- Tracing: `opentelemetry`
- CLI: `cobra` or `urfave/cli/v3`

## Linting

```yaml
# .golangci.yml
linters:
  enable:
    - errcheck       # unchecked errors
    - gosec          # security
    - govet          # standard library analysis
    - staticcheck    # advanced static analysis
    - unused         # dead code
    - errorlint      # error wrapping correctness
    - bodyclose      # HTTP response bodies closed
    - gocritic
    - revive
```
