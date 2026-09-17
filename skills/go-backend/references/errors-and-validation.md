# Errors & Input Validation

## Contents
- Wrapping: %w vs %v
- Is / As / Join / AsType
- Sentinel vs typed errors
- Handle once — never log-and-return
- The typed-nil trap
- panic / recover policy
- Validating external input

## Wrapping: %w vs %v

Wrap with `%w` when callers should inspect the chain (`errors.Is`/`As`); use `%v` (or no wrap) to deliberately keep internals opaque. Add context, not filler.

```go
if err := repo.Save(ctx, u); err != nil {
    return fmt.Errorf("save user %s: %w", u.ID, err)   // not "failed to save user"
}
```
Error strings are **lowercase, no trailing punctuation** — they compose mid-sentence: `"connection refused"`, not `"Connection refused."`.

## Is / As / Join / AsType

```go
var ErrNotFound = errors.New("not found")          // sentinel

type ValidationError struct{ Field, Message string } // typed
func (e *ValidationError) Error() string { return "validation: " + e.Field + " " + e.Message }

switch {
case errors.Is(err, ErrNotFound):
    // 404
default:
    if v, ok := errors.AsType[*ValidationError](err); ok {
        _ = v.Field // map to a stable 400 response; do not expose the chain
    }
}

// Go 1.20 multi-error
return errors.Join(validateName(u), validateEmail(u))

// Go 1.26 generic As
if pe, ok := errors.AsType[*fs.PathError](err); ok { _ = pe.Path }
```
Naming: exported sentinels use `Err` prefix (`ErrNotFound`); error types use `Error` suffix (`ValidationError`).

## Sentinel vs typed errors

- **Sentinel** (`var ErrX = errors.New(...)`) — a simple, matchable signal with no extra data.
- **Typed** (`type XError struct{...}`) — when callers need fields (field name, code, retryable flag).
Don't over-create sentinels; many internal errors just need wrapping with context.

## Handle once — never log-and-return

```go
// BAD: logged here AND again by the caller → duplicate noise
if err != nil { slog.Error("get user", "err", err); return err }

// GOOD: add context, propagate; the top-level handler logs once
if err != nil { return fmt.Errorf("get user %s: %w", id, err) }
```

## The typed-nil trap

An interface is nil only when both its type and value are nil. Returning a typed nil pointer as `error` yields a non-nil error.

```go
// BUG
func do() error { var e *MyErr; return e }   // interface(type=*MyErr, val=nil) != nil
// CORRECT
func do() error {
    if bad() { return &MyErr{} }
    return nil
}
```

## panic / recover policy

- Library/domain code returns errors; it does **not** panic on ordinary bad input, and does not call `os.Exit`/`log.Fatal` (untestable, skips defers). Those belong in `main` only.
- Panic only for truly unrecoverable startup conditions, or programmer-error invariants the compiler can't catch.
- `recover` only in top-level HTTP/worker middleware, to turn a panic into a 500 + logged stack:
```go
func recoverMW(next http.Handler) http.Handler {
    return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
        defer func() {
            if rec := recover(); rec != nil {
                slog.ErrorContext(r.Context(), "panic recovered",
                    slog.Any("panic", rec), slog.String("stack", string(debug.Stack())))
                http.Error(w, "internal server error", http.StatusInternalServerError)
            }
        }()
        next.ServeHTTP(w, r)
    })
}
```

## Validating external input

Validate external data at the boundary before it reaches the domain—HTTP bodies, query/path params, event payloads, and config. Enforce byte/count/depth limits before decode, then parse into typed structs. Authentication/authorization is separate from shape validation. Map failures to stable public codes without returning internal error strings.

```go
type CreateUser struct {
    Email string `json:"email" validate:"required,email"`
    Name  string `json:"name"  validate:"required,min=1,max=100"`
}

func decodeCreateUser(w http.ResponseWriter, r *http.Request, maxBytes int64) (CreateUser, error) {
    var v CreateUser
    r.Body = http.MaxBytesReader(w, r.Body, maxBytes)
    dec := json.NewDecoder(r.Body)
    dec.DisallowUnknownFields()
    if err := dec.Decode(&v); err != nil {
        return v, fmt.Errorf("decode body: %w", err)
    }
    if err := dec.Decode(&struct{}{}); err != io.EOF {
        return v, errors.New("decode body: multiple JSON values")
    }
    if err := validate.Struct(v); err != nil {
        return v, fmt.Errorf("validate body: %w", err)
    }
    return v, nil
}

// path params: parse + validate, don't trust strings
id, err := uuid.Parse(r.PathValue("id"))
if err != nil { http.Error(w, "invalid id", http.StatusBadRequest); return }
```
The domain constructor revalidates invariants — boundary validation is about rejecting malformed input fast and with a clear client error; domain validation protects business rules. Both exist on purpose.
