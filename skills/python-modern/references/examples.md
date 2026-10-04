# Modern Python — Code Examples

## A complete FastAPI endpoint

```python
from fastapi import FastAPI, Depends, HTTPException, status
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.pool = await asyncpg.create_pool(DATABASE_URL, min_size=5, max_size=20)
    yield
    await app.state.pool.close()

app = FastAPI(lifespan=lifespan, title="My Service")

async def get_pool(request: Request) -> asyncpg.Pool:
    return request.app.state.pool

class UserCreate(BaseModel):
    email: EmailStr
    name: str = Field(min_length=1)

@app.post("/users", status_code=status.HTTP_201_CREATED, response_model=User)
async def create_user(
    input: UserCreate,
    pool: asyncpg.Pool = Depends(get_pool),
) -> User:
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            "INSERT INTO users (id, email, name) VALUES (gen_random_uuid(), $1, $2) "
            "RETURNING id, email, name, created_at",
            input.email, input.name,
        )
        return User.model_validate(dict(row))

@app.get("/users/{user_id}", response_model=User)
async def get_user(user_id: UUID, pool: asyncpg.Pool = Depends(get_pool)) -> User:
    async with pool.acquire() as conn:
        row = await conn.fetchrow("SELECT * FROM users WHERE id = $1", user_id)
    if not row:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "user not found")
    return User.model_validate(dict(row))
```

The pool is created on the app lifespan and injected as a dependency, so it is built once and closed on shutdown. Every query is parameterised — the `$1` placeholders are what prevent SQL injection.

## asyncpg — raw database access

```python
import asyncpg

async def get_user(conn: asyncpg.Connection, user_id: str) -> User | None:
    row = await conn.fetchrow(
        "SELECT id, email, name, created_at FROM users WHERE id = $1",
        user_id,
    )
    return User.model_validate(dict(row)) if row else None
```

## Litestar

```python
from litestar import Litestar, post, get
from litestar.di import Provide

@post("/users")
async def create_user(data: UserCreate, pool: asyncpg.Pool) -> User:
    ...

app = Litestar(
    route_handlers=[create_user],
    dependencies={"pool": Provide(get_pool)},
)
```

## Testing with testcontainers

```python
# tests/conftest.py
import pytest
import asyncpg
from testcontainers.community.postgres import PostgresContainer

@pytest.fixture(scope="session")
def postgres_container():
    with PostgresContainer("postgres:18-alpine") as pg:
        yield pg

@pytest.fixture(scope="session")
async def db_pool(postgres_container):
    pool = await asyncpg.create_pool(postgres_container.get_connection_url(driver=None))
    async with pool.acquire() as conn:
        await conn.execute(SCHEMA_SQL)
    yield pool
    await pool.close()

# tests/test_users.py
@pytest.mark.asyncio
async def test_create_user(db_pool):
    repo = UserRepo(db_pool)
    user = await repo.create(email="test@example.com", name="Test User")
    assert user.id is not None
    fetched = await repo.find_by_id(user.id)
    assert fetched == user

@pytest.mark.asyncio
@pytest.mark.parametrize("email,valid", [
    ("a@b.com", True),
    ("not-email", False),
    ("", False),
])
async def test_email_validation(email: str, valid: bool):
    if valid:
        User(id=uuid4(), email=email, name="Test", created_at=datetime.now(UTC))
    else:
        with pytest.raises(ValidationError):
            User(id=uuid4(), email=email, name="Test", created_at=datetime.now(UTC))
```

`scope="session"` on the container keeps one Postgres for the whole run, which is what makes container-backed tests fast enough to use by default. The schema is applied once, at the fixture, so tests start from a known state.

Import from `testcontainers.community.postgres`; the older `testcontainers.postgres` path still works but raises a `DeprecationWarning` on 4.15. `get_connection_url(driver=None)` drops the default `+psycopg2` suffix so the URL goes straight to asyncpg — prefer it over string-replacing the driver out of the URL.
