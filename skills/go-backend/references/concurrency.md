# Concurrency

## Contents
- Goroutine ownership (the core rule)
- Channels vs mutexes
- errgroup & WaitGroup.Go
- Worker pools
- sync.Once* and atomics
- Avoiding leaks
- Race detector & synctest

## Goroutine ownership (the core rule)

Every goroutine has a clear owner responsible for starting and stopping it. No fire-and-forget.

```go
// BAD: leaks forever, no stop path
go func() { for { flush(); time.Sleep(d) } }()

// GOOD: explicit lifecycle
type Flusher struct {
    stop, done chan struct{}
    once       sync.Once
}

func NewFlusher(d time.Duration) *Flusher {
    f := &Flusher{stop: make(chan struct{}), done: make(chan struct{})}
    go func() {
        defer close(f.done)
        t := time.NewTicker(d); defer t.Stop()
        for {
            select {
            case <-t.C:     flush()
            case <-f.stop:  return
            }
        }
    }()
    return f
}
func (f *Flusher) Shutdown() {
    f.once.Do(func() { close(f.stop) })
    <-f.done
}
```

## Channels vs mutexes

- **Channels** for ownership transfer, pipelines (fan-out/in), lifecycle signaling. Specify direction in signatures (`<-chan`, `chan<-`) to encode ownership.
- **Mutexes** for protecting shared mutable state (caches, counters, maps).
- Choose channel capacity from the backpressure contract and memory budget. Capacity 0 or 1 is useful for handoff/signaling; larger bounded queues are valid for measured bursts. Instrument depth and define full-queue behavior.

```go
type Cache struct {
    mu   sync.RWMutex            // never embed — would leak Lock/Unlock into the public API
    data map[string]Entry
}
func (c *Cache) Get(k string) (Entry, bool) {
    c.mu.RLock(); defer c.mu.RUnlock()
    e, ok := c.data[k]; return e, ok
}
```
Zero-value `sync.Mutex` is ready — never `new(sync.Mutex)`. A struct containing a mutex must use **pointer receivers** (copying it is a data race). Prefer typed `atomic.Int64`/`atomic.Bool`/`atomic.Pointer[T]` over bare `sync/atomic` calls.

## errgroup & WaitGroup.Go

```go
import "golang.org/x/sync/errgroup"

func FetchAll(ctx context.Context, ids []uuid.UUID) ([]User, error) {
    g, ctx := errgroup.WithContext(ctx)
    g.SetLimit(8)                      // bounded concurrency
    out := make([]User, len(ids))
    for i, id := range ids {           // 1.22+: no i := i / id := id shadow needed
        g.Go(func() error {
            u, err := fetchUser(ctx, id)
            if err != nil { return fmt.Errorf("fetch %s: %w", id, err) }
            out[i] = u                 // each i unique → no race
            return nil
        })
    }
    return out, g.Wait()               // first error cancels ctx
}
```
`errgroup.WithContext` cancels on the first error—workers must observe `ctx.Done()`. For fan-out with no error to propagate, use `sync.WaitGroup.Go` (1.25); its function must not panic:
```go
var wg sync.WaitGroup
for _, id := range ids { wg.Go(func() { process(ctx, id) }) }
wg.Wait()
```

## Worker pools

```go
func process(ctx context.Context, in <-chan Order, workers int) <-chan Result {
    out := make(chan Result, workers)
    var wg sync.WaitGroup
    for range workers {                // 1.22 integer range
        wg.Go(func() {
            for {
                select {
                case <-ctx.Done(): return
                case o, ok := <-in:
                    if !ok { return }
                    result := handle(ctx, o)
                    select {
                    case out <- result:
                    case <-ctx.Done(): return
                    }
                }
            }
        })
    }
    go func() { wg.Wait(); close(out) }()
    return out
}
```

## sync.Once* and atomics

```go
getDB := sync.OnceValue(func() *pgxpool.Pool { return openDB() })     // cached
getCfg := sync.OnceValues(func() (Config, error) { return load() })   // value + error
warm  := sync.OnceFunc(func() { /* one-time side effect */ })
```
Use `sync.Map` for its documented special cases: entries written once and read many times, or concurrent operations over disjoint key sets. Use a typed map plus lock for other cases unless measurement proves a different design.

## Avoiding leaks

- Always provide a termination path (ctx cancellation or a stop channel).
- Close every response body. Read expected bodies to EOF; only drain a deliberately bounded remainder when reuse is worth it—never copy an attacker-controlled unlimited body to `io.Discard`.
- Never call a blocking send/receive without a `select { case <-ctx.Done(): }` escape.
- Go 1.27 exposes the goroutine-leak profile through `runtime/pprof`; protect diagnostic endpoints and validate cost. Test-only leak tools remain useful for deterministic suite gates.

## Race detector & synctest

- `go test -race ./...` in CI, always. Low false-positive rate; never disable.
- Test time-dependent code with **`testing/synctest`** (1.25 stable) instead of real sleeps:
```go
synctest.Test(t, func(t *testing.T) {
    ctx, cancel := context.WithTimeout(context.Background(), time.Second)
    defer cancel()
    time.Sleep(time.Second)   // virtual clock; 0ms real time
    synctest.Wait()
    if ctx.Err() == nil { t.Fatal("should have timed out") }
})
```
The synthetic clock advances only when every goroutine in the bubble is durably blocked — eliminating flaky timer tests.
