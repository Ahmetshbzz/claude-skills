# Go Production — Patterns

## Error handling

```go
// Wrap and add context
if err := repo.Save(ctx, user); err != nil {
    return fmt.Errorf("could not save user user_id=%s: %w", user.ID, err)
}

// Custom type as a sentinel error
type NotFoundError struct {
    Resource string
    ID       string
}

func (e *NotFoundError) Error() string {
    return fmt.Sprintf("%s not found: %s", e.Resource, e.ID)
}

// Handler
var nfErr *NotFoundError
if errors.As(err, &nfErr) {
    return c.JSON(404, errResp{Code: "NOT_FOUND"})
}
```

Panic only for an uninitialisable dependency (config, database connection). Never on a request path.

## Logging — slog

```go
logger := slog.New(slog.NewJSONHandler(os.Stdout, &slog.HandlerOptions{
    Level: slog.LevelInfo,
}))
slog.SetDefault(logger)

logger.InfoContext(ctx, "order created",
    slog.String("order_id", order.ID),
    slog.Int("items", len(order.Items)))

logger.ErrorContext(ctx, "payment failed",
    slog.String("order_id", order.ID),
    slog.Any("err", err))
```

`AddSource: true` costs roughly 15% overhead in production — leave it off.

## Context

```go
func (r *UserRepo) FindByID(ctx context.Context, id uuid.UUID) (*User, error) {
    ctx, cancel := context.WithTimeout(ctx, 2*time.Second)
    defer cancel()

    var u User
    err := r.db.QueryRowContext(ctx, `SELECT id, email FROM users WHERE id=$1`, id).
        Scan(&u.ID, &u.Email)
    if errors.Is(err, sql.ErrNoRows) {
        return nil, &NotFoundError{Resource: "user", ID: id.String()}
    }
    return &u, nil
}
```

`Context.Value` is for request-scoped metadata only (request ID, trace ID). Never for business arguments.

## Concurrency — worker pool

```go
func ProcessOrders(ctx context.Context, orders <-chan Order, workers int) <-chan Result {
    results := make(chan Result, workers)
    var wg sync.WaitGroup

    for i := 0; i < workers; i++ {
        wg.Add(1)
        go func() {
            defer wg.Done()
            for {
                select {
                case <-ctx.Done():
                    return
                case order, ok := <-orders:
                    if !ok {
                        return
                    }
                    results <- processOrder(ctx, order)
                }
            }
        }()
    }

    go func() {
        wg.Wait()
        close(results)
    }()

    return results
}
```

## Concurrency — errgroup

```go
import "golang.org/x/sync/errgroup"

g, ctx := errgroup.WithContext(ctx)
g.SetLimit(10)

for _, id := range userIDs {
    id := id
    g.Go(func() error {
        return fetchAndProcess(ctx, id)
    })
}
if err := g.Wait(); err != nil {
    return fmt.Errorf("batch fetch failed: %w", err)
}
```

## Mutex

```go
type Cache struct {
    mu   sync.RWMutex  // pointer receiver — copying the struct duplicates the mutex
    data map[string]any
}

func (c *Cache) Get(key string) (any, bool) {
    c.mu.RLock()
    defer c.mu.RUnlock()
    return c.data[key]
}
```

## Iterators

```go
func Lines(r io.Reader) iter.Seq[string] {
    return func(yield func(string) bool) {
        s := bufio.NewScanner(r)
        for s.Scan() {
            if !yield(s.Text()) {
                return
            }
        }
    }
}

for line := range Lines(file) {
    process(line)
}
```

## Generics

Use them for containers (`Stack[T]`, `LRU[K,V]`) and utilities (`Map`, `Filter`, `Reduce`).
Do not use them where an interface is enough. Runtime polymorphism belongs to interfaces.

```go
func Map[T, U any](s []T, fn func(T) U) []U {
    result := make([]U, len(s))
    for i, v := range s {
        result[i] = fn(v)
    }
    return result
}
```

## Testing — table-driven

```go
func TestValidateEmail(t *testing.T) {
    tests := []struct {
        name    string
        email   string
        wantErr error
    }{
        {"valid", "user@example.com", nil},
        {"no at sign", "userexample.com", ErrInvalidEmail},
        {"empty", "", ErrInvalidEmail},
    }
    for _, tt := range tests {
        t.Run(tt.name, func(t *testing.T) {
            err := ValidateEmail(tt.email)
            if !errors.Is(err, tt.wantErr) {
                t.Errorf("ValidateEmail(%q) = %v, want %v", tt.email, err, tt.wantErr)
            }
        })
    }
}
```

## Common traps

1. **Nil slice versus empty slice** — return `make([]T, 0)` in an API response so the client sees `[]`, not `null`.
2. **Interface nil check** — `var err error = (*CustomError)(nil)` makes `err != nil` true. This is the classic typed-nil trap.
3. **Goroutine leak** — never write `go func()` without a cancellation path from a `context.Context`.
4. **`defer` inside a loop** — `for { defer f.Close() }` accumulates until the loop ends. Move the body into a function.
5. **`time.Now()` in tests** — inject a clock interface.
6. **Concurrent map access** — guard with `sync.Map` or a mutex.
7. **JSON number precision** — use `json.Number` or a decimal type for money; `float64` loses cents.
