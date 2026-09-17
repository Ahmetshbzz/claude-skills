# Data Modeling and Validation

## Contents
- The boundary rule
- Choosing a tool (decision matrix)
- `dataclasses` (internal data)
- Pydantic v2 (boundary default)
- Validators and computed fields
- Strict mode, aliases, custom types
- Discriminated unions
- pydantic-settings (typed config)
- msgspec (hot path)
- Serialization: datetime, Decimal, enum
- Avoid / Do instead

Version snapshot (2026-07-29): **Pydantic 2.13.4**; verify Pydantic Settings and msgspec independently against their official docs/releases instead of assuming their versions move together.

## The boundary rule

A type annotation is a static claim checked by a type checker — at runtime nothing enforces it. Any value crossing a boundary (HTTP body/params, env vars, files, `json.loads`, `subprocess` output, message payloads, third-party APIs, DB rows from a driver that returns `dict`) arrives untyped and **must be parsed into a typed model before the typed code touches it**. `json.loads(...)` returns `Any`; annotating it `dict[str, str]` is a lie the checker believes and the runtime ignores. Parse, don't cast.

The model is the single source of truth: define it once, derive the static type from it, and never re-state field shapes by hand.

## Choosing a tool (decision matrix)

| Need | Use |
| --- | --- |
| Pure internal data, no external input, fully under your control | `dataclasses` (stdlib, `slots=True`, `frozen=True`, `kw_only=True`) |
| Data crossing a boundary; serialization; rich validation; config | **Pydantic v2** (default) |
| Internal data with converters/validators but no serialization layer, zero deps beyond `attrs` | `attrs` |
| Hot-path JSON/msgpack decode-encode where every microsecond counts | **msgspec** `Struct` |

Default to Pydantic at boundaries. Drop to `dataclasses` for internal value objects. Reach for `msgspec` only when profiling shows (de)serialization is the bottleneck.

## `dataclasses` (internal data)

For data you construct yourself, a frozen slotted dataclass is a cheap, immutable value object. It does **not** validate inputs — never use it on external data.

```python
from dataclasses import dataclass
@dataclass(slots=True, frozen=True, kw_only=True)
class Money:
    amount_minor: int
    currency: str

    def __post_init__(self) -> None:
        if self.amount_minor < 0:
            raise ValueError("amount_minor must be non-negative")
```

`slots=True` cuts memory and blocks typo-attributes; `frozen=True` makes instances hashable and prevents mutation; `kw_only=True` forces named construction so field reordering is safe. `__post_init__` is for invariants on already-typed fields, not for parsing untrusted input.

## Pydantic v2 (boundary default)

`BaseModel` parses, coerces, and validates. The static type comes from the class itself.

```python
from datetime import UTC, datetime
from pydantic import BaseModel, EmailStr, Field

class CreateUser(BaseModel):
    email: EmailStr
    name: str = Field(min_length=1, max_length=100)
    age: int | None = Field(default=None, gt=0, le=150)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))

# at the boundary — parse untyped input into a typed model:
user = CreateUser.model_validate(await request.json())   # from a dict/object
user = CreateUser.model_validate_json(raw_bytes)          # straight from JSON bytes, faster
```

`model_validate` validates a Python object; `model_validate_json` parses JSON in pydantic-core (Rust) without a separate `json.loads`, and is the fastest path for wire data. On failure both raise `ValidationError` with a structured `.errors()` list — catch it at the boundary and map to a 4xx, do not let it escape as a 500.

Serialize with `model_dump()` (Python objects) or `model_dump_json()` (a JSON `str`). Encode to bytes only at the transport boundary. Use `exclude_none=True` / `by_alias=True` deliberately and contract-test the wire shape.

Pydantic's core is compiled, but do not assume validation cost is irrelevant. Profile representative payloads before selecting msgspec or custom parsing, and include error-path and allocation behavior.

## Validators and computed fields

Prefer constraints in `Field(...)` and `Annotated` types; use validators only for logic constraints can't express.

```python
from typing import Annotated
from pydantic import BaseModel, Field, field_validator, model_validator, computed_field

PositiveInt = Annotated[int, Field(gt=0)]   # reusable constrained type

class Order(BaseModel):
    quantity: PositiveInt
    unit_price_minor: Annotated[int, Field(gt=0)]
    coupon: str | None = None

    @field_validator("coupon")
    @classmethod
    def normalize_coupon(cls, v: str | None) -> str | None:
        return v.strip().upper() if v else v

    @model_validator(mode="after")
    def check_total(self) -> "Order":
        if self.quantity * self.unit_price > 1_000_000:
            raise ValueError("order total exceeds limit")
        return self

    @computed_field   # serialized in model_dump(), derived not stored
    @property
    def line_total_minor(self) -> int:
        return self.quantity * self.unit_price_minor
```

`mode="before"` validators run on raw input (before coercion); `mode="after"` run on the typed value. `@model_validator(mode="after")` sees the whole model and is the place for cross-field invariants. `@computed_field` exposes a derived value in serialization without storing it.

## Strict mode, aliases, custom types

By default Pydantic coerces (`"5"` → `5`). For boundaries where you want exact types, enable strict mode and configure behavior via `ConfigDict`.

```python
from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel

class ApiPayload(BaseModel):
    model_config = ConfigDict(
        strict=True,               # no silent coercion
        extra="forbid",            # reject unknown keys instead of dropping them
        frozen=True,               # immutable after validation
        alias_generator=to_camel,  # accept camelCase wire keys
        populate_by_name=True,     # also accept the snake_case field name
    )
    user_id: str = Field(alias="userId")
    is_active: bool
```

`extra="forbid"` is the safe default for inbound payloads — silently ignoring unknown fields hides client/contract drift. Per-field strictness is also available via `Field(strict=True)` or `Annotated[int, Strict()]`.

## Discriminated unions

When a field is one of several shapes keyed by a tag, use a discriminator so Pydantic picks the right member directly (faster, and errors point at the right variant instead of dumping every union failure).

```python
from typing import Annotated, Literal
from pydantic import BaseModel, Field

class CardPayment(BaseModel):
    method: Literal["card"]
    last4: str

class BankPayment(BaseModel):
    method: Literal["bank"]
    iban: str

Payment = Annotated[CardPayment | BankPayment, Field(discriminator="method")]

class Checkout(BaseModel):
    payment: Payment

Checkout.model_validate({"payment": {"method": "card", "last4": "4242"}})
```

For tags not held in a single field, use a callable `Discriminator` with `Tag(...)` on each member.

## pydantic-settings (typed config)

12-factor config is external input — validate it once at startup and fail fast, instead of scattering `os.getenv` calls that return `str | None` and silently default.

```python
from pydantic import Field, PostgresDsn
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="APP_",
        extra="ignore",
    )
    environment: str = Field(default="development")
    port: int = Field(default=8080, gt=0, le=65535)
    database_url: PostgresDsn
    secret_key: str

def load_settings() -> Settings:
    return Settings()   # call once from the application bootstrap
```

Source precedence depends on configured settings sources; verify it in the installed version and test overrides. Fail startup with a sanitized validation error rather than constructing settings at module import. Read config only through this object downstream.

## msgspec (hot path)

`msgspec.Struct` validates while decoding in a single C pass and is markedly faster than Pydantic for raw (de)serialization throughput, at the cost of Pydantic's richer ecosystem (settings, JSON Schema breadth, custom-type plugins). Use it on hot ingest/egress paths.

```python
import msgspec
from decimal import Decimal

class Trade(msgspec.Struct, frozen=True, kw_only=True):
    symbol: str
    quantity: int
    price: Decimal

decoder = msgspec.json.Decoder(Trade)        # reuse the decoder, don't rebuild per call
trade = decoder.decode(raw_bytes)            # validates types during decode
out = msgspec.json.encode(trade)             # -> bytes

# constraints via Meta:
from typing import Annotated
Qty = Annotated[int, msgspec.Meta(gt=0)]
```

msgspec supports JSON and MessagePack, builds on stdlib types, and raises `msgspec.ValidationError` on bad input. Choose Pydantic when you need settings, broad custom types, or computed fields; choose msgspec when a profiler points at decode/encode.

## Serialization: datetime, Decimal, enum

- **Money**: model as checked integer minor units plus an explicit currency. Use `Decimal` only for domains that require decimal quantities/rates and define rounding at conversion boundaries; never use binary `float` for money.
- **datetime**: use timezone-aware `datetime`; Pydantic parses ISO 8601 and serializes back to ISO 8601 in `model_dump_json()`. Store and transmit UTC.
- **enum**: prefer `enum.StrEnum` (Python 3.11+) so members serialize to their string value and remain JSON-readable; both libraries validate inbound strings against members.
- Always round-trip-test: `Model.model_validate_json(m.model_dump_json()) == m` for representative data, so encode/decode stay symmetric.

## Avoid / Do instead

| Avoid | Do instead |
| --- | --- |
| Using a raw `dict` from `json.loads` and indexing it | Parse into a Pydantic model / msgspec `Struct` at the boundary |
| `cast(dict[str, str], json.loads(s))` | `Model.model_validate_json(s)` — cast lies, validation checks |
| Scattered `os.getenv("X")` with manual defaults | One `BaseSettings` object validated at startup |
| Hand-written `__init__` with `if`-checks for external input | Pydantic model with `Field` constraints and validators |
| `float` for money/prices | Checked integer minor units plus currency |
| `extra` allowed silently on inbound payloads | `ConfigDict(extra="forbid")` to surface contract drift |
| `dataclass` on untrusted input | `dataclass` only for internal data; Pydantic at the boundary |
| `parse`-style throwing deep in business logic | Validate at the edge, pass typed models inward |
| `Any` to silence the checker on external data | `unknown`-equivalent: keep it untyped until a schema narrows it |
