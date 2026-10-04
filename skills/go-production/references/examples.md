# Go Production — Code Examples

## Repository pattern

```go
// Domain - interface
type UserRepository interface {
    FindByID(ctx context.Context, id uuid.UUID) (*User, error)
    Save(ctx context.Context, user *User) error
}

// Infrastructure - implementation
type pgUserRepo struct {
    db *pgxpool.Pool
}

func NewUserRepo(db *pgxpool.Pool) UserRepository {
    return &pgUserRepo{db}
}

func (r *pgUserRepo) FindByID(ctx context.Context, id uuid.UUID) (*User, error) {
    var u User
    err := r.db.QueryRow(ctx,
        "SELECT id, email, name FROM users WHERE id=$1", id,
    ).Scan(&u.ID, &u.Email, &u.Name)
    if errors.Is(err, pgx.ErrNoRows) {
        return nil, &NotFoundError{Resource: "user", ID: id.String()}
    }
    return &u, err
}
```

The constructor returns the interface, the struct stays unexported — callers cannot reach past the abstraction.

## Service with constructor injection

```go
type UserService struct {
    repo   UserRepository
    mailer Mailer
    logger *slog.Logger
}

func NewUserService(repo UserRepository, mailer Mailer, logger *slog.Logger) *UserService {
    return &UserService{repo: repo, mailer: mailer, logger: logger}
}

func (s *UserService) Register(ctx context.Context, email, name string) (*User, error) {
    user := &User{
        ID:    uuid.New(),
        Email: email,
        Name:  name,
    }
    if err := s.repo.Save(ctx, user); err != nil {
        return nil, fmt.Errorf("could not save user: %w", err)
    }
    s.logger.InfoContext(ctx, "user registered", slog.String("user_id", user.ID.String()))
    return user, nil
}
```

## testcontainers — integration test

```go
func TestUserRepo_Integration(t *testing.T) {
    if testing.Short() {
        t.Skip("integration test")
    }
    ctx := context.Background()
    container, err := postgres.Run(ctx,
        "postgres:16-alpine",
        postgres.WithDatabase("testdb"),
        postgres.WithUsername("test"),
        postgres.WithPassword("test"),
        testcontainers.WithWaitStrategy(wait.ForLog("ready to accept connections")),
    )
    require.NoError(t, err)
    t.Cleanup(func() { container.Terminate(ctx) })

    dsn, _ := container.ConnectionString(ctx, "sslmode=disable")
    pool, _ := pgxpool.New(ctx, dsn)

    repo := NewUserRepo(pool)
    user := &User{ID: uuid.New(), Email: "test@example.com", Name: "Test"}

    err = repo.Save(ctx, user)
    require.NoError(t, err)

    found, err := repo.FindByID(ctx, user.ID)
    require.NoError(t, err)
    assert.Equal(t, user.Email, found.Email)
}
```

A real Postgres in a container beats a mock: the query is actually parsed and executed, so a typo in the SQL fails the test rather than production.

## Request ID middleware

```go
func RequestIDMiddleware(next http.Handler) http.Handler {
    return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
        reqID := r.Header.Get("X-Request-ID")
        if reqID == "" {
            reqID = uuid.NewString()
        }
        ctx := context.WithValue(r.Context(), ctxKeyRequestID{}, reqID)
        logger := slog.With(slog.String("request_id", reqID))
        ctx = context.WithValue(ctx, ctxKeyLogger{}, logger)
        w.Header().Set("X-Request-ID", reqID)
        next.ServeHTTP(w, r.WithContext(ctx))
    })
}
```

This is the legitimate use of `context.Value`: request-scoped metadata, not business arguments.

## Fuzz test

```go
func FuzzParseJSON(f *testing.F) {
    f.Add(`{"name":"test"}`)
    f.Fuzz(func(t *testing.T, s string) {
        var m map[string]any
        _ = json.Unmarshal([]byte(s), &m)  // must not panic on any input
    })
}
// go test -fuzz=FuzzParseJSON
```

Fuzzing finds the inputs nobody thought to write a table row for. Run it on every parser that touches untrusted data.

## Generic stack

```go
type Stack[T any] struct {
    items []T
}

func (s *Stack[T]) Push(item T) {
    s.items = append(s.items, item)
}

func (s *Stack[T]) Pop() (T, bool) {
    var zero T
    if len(s.items) == 0 {
        return zero, false
    }
    item := s.items[len(s.items)-1]
    s.items = s.items[:len(s.items)-1]
    return item, true
}
```

Returning `(T, bool)` rather than a nil sentinel is the idiomatic shape — it works for value types where `nil` is not expressible.
