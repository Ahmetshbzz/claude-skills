# Observability & Operations

## Contents
- Structured logging (log/slog)
- Request-scoped logger
- OpenTelemetry tracing & metrics
- RED/USE metrics
- Health & readiness
- Graceful shutdown
- Configuration (12-factor)
- Container-aware GOMAXPROCS

## Structured logging (log/slog)

```go
logger := slog.New(slog.NewJSONHandler(os.Stdout, &slog.HandlerOptions{
    Level:     slog.LevelInfo,
    AddSource: false, // expensive; enable only in staging
}))
slog.SetDefault(logger)
```
- **Never** `fmt.Println`/`log.Println` in production code — aggregators can't parse unstructured text.
- Always use the `*Context` variants so handlers can extract trace/span IDs:
```go
logger.InfoContext(ctx, "order created", slog.String("order_id", id), slog.Int("items", n))
```
- Hot paths: `logger.LogAttrs(ctx, slog.LevelInfo, "msg", slog.String(...), slog.Int64(...))` avoids variadic interface boxing and allocations.
- Group sub-objects with `slog.Group("db", ...)`.
- Go 1.26 `slog.NewMultiHandler(jsonHandler, otelHandler)` fans out to several sinks.
- Secrets: implement `slog.LogValuer` returning a redacted value so `slog.Any("cfg", cfg)` never dumps them.

## Request-scoped logger

```go
type ctxKey int
const ctxKeyLogger ctxKey = iota

func RequestLogger(base *slog.Logger) func(http.Handler) http.Handler {
    return func(next http.Handler) http.Handler {
        return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
            reqID := cmp.Or(r.Header.Get("X-Request-ID"), uuid.NewString())
            log := base.With(slog.String("request_id", reqID),
                slog.String("method", r.Method), slog.String("path", r.URL.Path))
            w.Header().Set("X-Request-ID", reqID)
            next.ServeHTTP(w, r.WithContext(context.WithValue(r.Context(), ctxKeyLogger, log)))
        })
    }
}
func LoggerFrom(ctx context.Context) *slog.Logger {
    if l, ok := ctx.Value(ctxKeyLogger).(*slog.Logger); ok { return l }
    return slog.Default()
}
```

## OpenTelemetry tracing & metrics

Wire the SDK in `cmd/`, set a `TracerProvider`/`MeterProvider` + W3C propagators, return a shutdown func.
```go
prop := propagation.NewCompositeTextMapPropagator(propagation.TraceContext{}, propagation.Baggage{})
otel.SetTextMapPropagator(prop)
// otlptracegrpc exporter → sdktrace.NewTracerProvider(WithBatcher(exp), WithResource(serviceName))
```
Instrument: wrap the mux with `otelhttp.NewHandler(mux, "server")` for automatic per-request spans; in handlers/use cases start child spans, set attributes, `span.RecordError(err)` + `span.SetStatus(codes.Error, ...)`. Bridge slog→OTel (e.g. `otelslog`) so logs carry `trace_id`/`span_id` automatically. Always call the shutdown funcs on exit (`errors.Join` their errors).

## RED/USE metrics

- **RED** (services): Rate, Errors, Duration (p50/p95/p99).
- **USE** (resources): Utilization, Saturation, Errors.
Expose `/metrics` on a separate internal listener protected by network policy and, when the environment requires it, authentication/mTLS. Never expose operational telemetry accidentally on the public application listener.

## Health & readiness

```go
admin := http.NewServeMux()
admin.HandleFunc("GET /healthz", func(w http.ResponseWriter, _ *http.Request) { w.WriteHeader(200) })
admin.HandleFunc("GET /readyz", func(w http.ResponseWriter, r *http.Request) {
    if err := pool.Ping(r.Context()); err != nil {
        http.Error(w, "db unavailable", http.StatusServiceUnavailable); return
    }
    w.WriteHeader(200)
})
```
Liveness means the process can make progress; keep it cheap and independent of transient downstream failures. Readiness means this instance should receive traffic. Check only essential dependencies, use tight deadlines, and avoid turning a slow dependency probe into a probe storm. Mark unready before shutdown.

## Graceful shutdown

```go
func run(ctx context.Context, cfg Config) error {
    srv := &http.Server{
        Addr: net.JoinHostPort("", strconv.Itoa(cfg.HTTP.Port)),
        Handler: handler,
        ReadHeaderTimeout: 5 * time.Second,
        IdleTimeout:       120 * time.Second,
    }
    ctx, stop := signal.NotifyContext(ctx, os.Interrupt, syscall.SIGTERM)
    defer stop()

    errCh := make(chan error, 1)
    go func() {
        if err := srv.ListenAndServe(); err != nil && !errors.Is(err, http.ErrServerClosed) {
            errCh <- err
        }
    }()

    select {
    case err := <-errCh: return err
    case <-ctx.Done():
    }
    shCtx, cancel := context.WithTimeout(context.Background(), 30*time.Second)
    defer cancel()
    if err := srv.Shutdown(shCtx); err != nil { return fmt.Errorf("shutdown: %w", err) }
    return nil
}
func main() {
    if err := run(context.Background(), cfg); err != nil {
        slog.Error("fatal", slog.Any("err", err)); os.Exit(1) // os.Exit only here
    }
}
```
Shutdown is a bounded protocol: mark unready, stop intake, call `Server.Shutdown`, cancel and join owned workers, then flush exporters and close broker/DB resources. Do not promise to empty an unbounded outbox during termination; durable pending rows are precisely what the relay should resume after restart.

## Configuration (12-factor)

Parse external config at startup, validate, and fail fast with secrets redacted. Expose operationally meaningful settings; do not turn every internal constant into configuration.
```go
type Config struct {
    HTTP struct{ Port int `env:"HTTP_PORT" envDefault:"8080"` }
    DB   struct{ DSN string `env:"DSN,notEmpty"` }
    Auth struct{ JWTSecret string `env:"JWT_SECRET,notEmpty,unset"` } // cleared after read
}
cfg, err := env.ParseAs[Config]()   // caarlos0/env (verify version)
if err != nil { slog.Error("config", slog.Any("err", err)); os.Exit(1) }
```
Tag options: `required`, `notEmpty`, `unset` (secrets hygiene), `file` (read from a mounted secret path). Never put secrets in `.env` committed to VCS; ship `.env.example`.

## Container-aware GOMAXPROCS

Go 1.25+ defaults `GOMAXPROCS` to the cgroup CPU limit (not host count) and updates if it changes — this stops CPU throttling in Kubernetes. Don't hardcode `runtime.GOMAXPROCS(n)` or set the env var unless you have a measured reason; doing so disables the automatic behavior.
