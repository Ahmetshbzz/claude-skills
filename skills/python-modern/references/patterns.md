# Modern Python — Patterns

## Type hints (PEP 695, Python 3.12+)

```python
type UserId = str
type UserDict = dict[str, User]

def first[T](items: list[T]) -> T | None:
    return items[0] if items else None

class Stack[T]:
    def __init__(self) -> None:
        self._items: list[T] = []

    def push(self, item: T) -> None:
        self._items.append(item)

    def pop(self) -> T | None:
        return self._items.pop() if self._items else None
```

The older `TypeVar`, `Generic[T]`, and `typing.Union[X, Y]` forms are legacy. Use `X | Y`, `list[T]`, and the `type` statement.

## Pydantic v2

```python
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

class User(BaseModel):
    model_config = ConfigDict(
        frozen=True,
        extra="forbid",
        str_strip_whitespace=True,
    )

    id: UUID
    email: EmailStr
    name: str = Field(min_length=1, max_length=100)
    age: int | None = Field(None, ge=0, le=150)
    created_at: datetime

    @field_validator("name")
    @classmethod
    def name_letters_only(cls, v: str) -> str:
        if not v.replace(" ", "").isalpha():
            raise ValueError("name must contain letters only")
        return v.title()

user = User.model_validate({"id": "...", "email": "x@y.com", "name": "Ali Veli", ...})
data = user.model_dump()
json_str = user.model_dump_json()
updated = user.model_copy(update={"name": "New Name"})
```

`frozen=True` makes the model immutable and `extra="forbid"` rejects unknown fields rather than silently dropping them — both are what make a model a real boundary. Do not combine `frozen=True` with `validate_assignment=True`; frozen blocks every assignment first, so the assignment validation can never run.

## Money — no floating point

Model money as an integer minor-unit amount plus an explicit currency, and keep `Decimal` for decimal rates or quantities only, with rounding defined where you convert to minor units. This mirrors the rule in `python` → `data-modeling-and-validation.md`; do not use a bare `Decimal` amount with no currency.

```python
from decimal import Decimal, ROUND_HALF_UP

class Money(BaseModel):
    amount_minor: int = Field(ge=0)
    currency: str = Field(pattern=r"^[A-Z]{3}$")

    @classmethod
    def from_decimal(cls, amount: Decimal, currency: str) -> "Money":
        return cls(
            amount_minor=int(amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP) * 100),
            currency=currency,
        )

price = Decimal("0.1") + Decimal("0.2")  # -> Decimal('0.3'), not 0.30000000000000004
```

## Async patterns

### httpx — HTTP client

```python
import httpx

async with httpx.AsyncClient(
    timeout=httpx.Timeout(10.0, connect=5.0),
    limits=httpx.Limits(max_connections=100, max_keepalive_connections=20),
    headers={"User-Agent": "my-service/1.0"},
) as client:
    resp = await client.get("https://api.example.com/users/123")
    resp.raise_for_status()
    user = User.model_validate(resp.json())
```

### asyncio.TaskGroup — concurrent requests

```python
async def fetch_user_details(user_id: str) -> UserDetails:
    async with httpx.AsyncClient() as client:
        async with asyncio.TaskGroup() as tg:
            profile_task = tg.create_task(fetch_profile(client, user_id))
            orders_task = tg.create_task(fetch_orders(client, user_id))
            prefs_task = tg.create_task(fetch_preferences(client, user_id))
        return UserDetails(
            profile=profile_task.result(),
            orders=orders_task.result(),
            preferences=prefs_task.result(),
        )
```

### Semaphore — limiting concurrency

```python
async def process_batch(urls: list[str]) -> list[dict]:
    sem = asyncio.Semaphore(10)
    async with httpx.AsyncClient() as client:
        async def fetch_limited(url: str) -> dict:
            async with sem:
                resp = await client.get(url)
                return resp.json()
        return await asyncio.gather(*[fetch_limited(u) for u in urls])
```

## structlog

```python
import structlog

structlog.configure(
    processors=[
        structlog.contextvars.merge_contextvars,
        structlog.processors.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.JSONRenderer(),
    ],
    wrapper_class=structlog.make_filtering_bound_logger(logging.INFO),
    logger_factory=structlog.PrintLoggerFactory(),
    cache_logger_on_first_use=True,
)

log = structlog.get_logger()
log.info("order created", order_id=order.id, user_id=user.id, total=str(total))
log.error("payment failed", order_id=order.id, error=str(exc), exc_info=True)

# Request-level context binding
structlog.contextvars.bind_contextvars(request_id=req_id, user_id=user.id)
```

Bind `request_id` once at the request boundary and every subsequent log line carries it without being passed around.

## Protocol — duck typing with type safety

```python
from typing import Protocol

class UserRepository(Protocol):
    async def find_by_id(self, user_id: UUID) -> User | None: ...
    async def save(self, user: User) -> None: ...

class PostgresUserRepo:
    def __init__(self, pool: asyncpg.Pool) -> None:
        self.pool = pool

    async def find_by_id(self, user_id: UUID) -> User | None: ...
    async def save(self, user: User) -> None: ...

class UserService:
    def __init__(self, repo: UserRepository) -> None:
        self.repo = repo
```

`Protocol` rather than `abc.ABC`: structural typing means an implementation does not have to inherit from anything.

## Exception hierarchy

```python
class DomainError(Exception):
    """Base class for domain-layer errors."""

class UserNotFoundError(DomainError):
    def __init__(self, user_id: UUID) -> None:
        super().__init__(f"user not found: {user_id}")
        self.user_id = user_id

class ValidationError(DomainError):
    def __init__(self, errors: dict[str, str]) -> None:
        super().__init__("validation failed")
        self.errors = errors

@app.exception_handler(UserNotFoundError)
async def user_not_found_handler(req: Request, exc: UserNotFoundError):
    return JSONResponse(
        status_code=404,
        content={
            "type": "about:blank",
            "title": "User not found",
            "status": 404,
            "user_id": str(exc.user_id),
        },
        media_type="application/problem+json",
    )
```

HTTP error responses use RFC 9457 Problem Details (`application/problem+json`), not an ad-hoc `{"error": ...}` envelope; extension members like `user_id` sit alongside the standard fields.
