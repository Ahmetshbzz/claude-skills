# Idioms & Standard Library

Senior Pythonic idioms, error handling, and the modern standard library you should reach for by default. Code targets Python 3.12+ unless a version is tagged. Verify version-tagged features against the official `What's New` docs before relying on them. For boundary data shapes (Pydantic, parsing external input) see `data-modeling-and-validation.md`.

## Contents
- Project layout & packages
- Exceptions & error handling
- Context managers
- Data carriers: dataclass / NamedTuple / Enum
- Modern stdlib defaults
- Structural pattern matching
- Logging
- Idiom grab-bag (comprehensions, truthiness, traps)
- Avoid / Do instead

## Project layout & packages

Use the **src layout** for packaged projects: package code under `src/<pkg>/`. With `uv sync`, tests import the installed editable project rather than accidentally resolving a top-level package directory. Still smoke-test built wheel and sdist; editable installs cannot catch every missing-file or build-backend problem.

```
myproj/
├── pyproject.toml
├── src/myproj/
│   ├── __init__.py
│   ├── orders/__init__.py
│   └── orders/service.py
└── tests/test_orders.py
```

Keep `__init__.py` thin: it defines the package's public surface, not logic. Curate exports with `__all__` so `from pkg import *` and tooling see an intentional API:

```python
# src/myproj/orders/__init__.py
from myproj.orders.service import place_order, OrderError

__all__ = ["place_order", "OrderError"]
```

Use **absolute imports** (`from myproj.orders.service import ...`) in production code; reserve explicit relative imports (`from .service import ...`) for tightly-coupled siblings. Break circular imports by moving the shared dependency to a lower-level module, importing inside a function for a genuine cycle, or guarding type-only imports:

```python
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from myproj.billing import Invoice  # not imported at runtime; quote the annotation
```

## Exceptions & error handling

Design a small exception hierarchy rooted at one app base error, so callers can catch broadly or narrowly:

```python
class AppError(Exception):
    """Base for all application errors."""

class OrderError(AppError): ...
class OutOfStock(OrderError):
    def __init__(self, sku: str) -> None:
        super().__init__(f"out of stock: {sku}")
        self.sku = sku
```

**Chain** with `raise ... from` to preserve the cause (and `from None` to deliberately suppress a noisy internal cause):

```python
try:
    row = db.fetch(order_id)
except DBError as exc:
    raise OrderError(f"cannot load order {order_id}") from exc
```

`try/except/else/finally`: put the risky call in `try`, the success-only path in `else` (so you don't accidentally catch exceptions from it), cleanup in `finally`.

```python
try:
    conn = pool.acquire()
except PoolExhausted:
    return None
else:
    return conn.run(query)   # only runs if acquire() succeeded
finally:
    metrics.incr("db.attempt")
```

Prefer **EAFP** (try the operation, handle the exception) over **LBYL** (check then act) — it avoids TOCTOU races and is idiomatic:

```python
try:
    return cache[key]          # EAFP
except KeyError:
    return load(key)
```

**`raise` vs Result.** Raise for genuinely exceptional or unexpected failures. For *expected* domain outcomes that the caller must branch on, an explicit return type is often clearer than control flow — a dataclass union or `tuple[T | None, Error | None]`. Python has no built-in `Result`; if you want combinators use a library (`returns`), otherwise model it explicitly and keep it shallow.

**ExceptionGroup / `except*`** (3.11+) for concurrent or aggregated failures (e.g. `asyncio.TaskGroup`). `except*` matches by type *across* the group and re-raises the rest:

```python
try:
    async with asyncio.TaskGroup() as tg:
        for url in urls:
            tg.create_task(fetch(url))
except* TimeoutError as eg:
    log.warning("timeouts: %d", len(eg.exceptions))
except* HTTPError as eg:
    log.error("http failures: %d", len(eg.exceptions))
```

**Never swallow exceptions silently.** A bare `except:` (or `except Exception: pass`) hides bugs and `KeyboardInterrupt`. Catch the narrowest type; if you must ignore one specific, expected exception, say so with `contextlib.suppress`:

```python
from contextlib import suppress
with suppress(FileNotFoundError):
    path.unlink()             # fine if it's already gone
```

## Context managers

Use `with` for anything with acquire/release semantics. Write a class-based manager when you hold state, or `@contextmanager` for the common one-shot case:

```python
from contextlib import contextmanager

@contextmanager
def timed(label: str):
    start = time.perf_counter()
    try:
        yield
    finally:
        log.info("%s took %.3fs", label, time.perf_counter() - start)

with timed("import"):
    run_import()
```

`ExitStack` composes a dynamic, unknown-at-write-time number of managers and guarantees cleanup even if a later acquire fails:

```python
from contextlib import ExitStack
with ExitStack() as stack:
    files = [stack.enter_context(open(p)) for p in paths]
    merge(files)              # all files closed on exit, in reverse order
```

`closing` adapts objects that have `.close()` but aren't managers. For class-based managers, `__exit__` returning `True` swallows the exception — almost always return `None`/falsy so exceptions propagate.

## Data carriers: dataclass / NamedTuple / Enum

`@dataclass` is the default mutable/structured record. Reach for the modern options: `slots=True` (less memory, no accidental attributes), `frozen=True` (hashable, immutable value object), `kw_only=True` (forces named args, avoids positional mistakes):

```python
from dataclasses import dataclass

@dataclass(frozen=True, slots=True, kw_only=True)
class Money:
    amount: Decimal
    currency: str
```

`NamedTuple` when you specifically want a lightweight, immutable, *iterable/indexable* tuple (e.g. coordinates, a function returning a small named result). Don't use it as a general record — a frozen dataclass is clearer and doesn't accidentally compare equal to a plain tuple.

`Enum` for a closed set of named constants. Subclass `StrEnum` / `IntEnum` (both 3.11+ for `StrEnum`) only when members must *be* a str/int for serialization or DB interop; otherwise plain `Enum` avoids surprising comparisons. `Flag` for bitwise-combinable options.

```python
from enum import Enum, StrEnum, auto

class Status(Enum):           # opaque members; Status.PAID != "PAID"
    PENDING = auto()
    PAID = auto()

class Currency(StrEnum):      # Currency.USD == "USD", JSON-friendly
    USD = "USD"
    EUR = "EUR"
```

For data crossing a trust boundary (request bodies, config), validate with Pydantic instead — see `data-modeling-and-validation.md`.

## Modern stdlib defaults

| Need | Default | Avoid |
|---|---|---|
| Filesystem paths | `pathlib.Path` | `os.path` string mangling |
| Memoize pure function | `functools.cache` (3.9+) / `lru_cache(maxsize=…)` | hand-rolled dict caches |
| Lazy per-instance attr | `functools.cached_property` | manual `_cached` flags |
| Money | Checked integer minor units plus currency | binary `float` |
| Tokens, secrets, passwords | `secrets` | `random` |
| Timestamps | timezone-aware `datetime.now(UTC)` | naive `datetime.now()` |
| Named tz / DST math | `zoneinfo.ZoneInfo` | `pytz` |

```python
from pathlib import Path
config = Path.home() / ".config" / "myproj" / "config.toml"
if config.exists():
    text = config.read_text(encoding="utf-8")   # no os.path.join, no manual open/close
```

`functools` toolkit: `cache`/`lru_cache` for memoization, `cached_property` for expensive instance values, `partial` to pre-bind args, `singledispatch` for type-based function overloads, `reduce` only when a loop or `sum`/`math.prod` won't do.

```python
from functools import singledispatch

@singledispatch
def serialize(value: object) -> str:
    raise TypeError(f"no serializer for {type(value)!r}")

@serialize.register
def _(value: datetime) -> str:
    return value.isoformat()
```

`itertools` (`chain`, `groupby`, `islice`, `batched` (3.12+), `pairwise`) and `collections` (`defaultdict`, `Counter`, `deque`) replace most manual accumulation loops:

```python
from collections import Counter, defaultdict, deque
counts = Counter(words)                  # word -> frequency
by_user: dict[str, list[Order]] = defaultdict(list)
for o in orders:
    by_user[o.user_id].append(o)
recent = deque(maxlen=100)               # O(1) bounded ring buffer
```

**Datetimes are timezone-aware, always.** `datetime.UTC` is the alias for `timezone.utc` (3.11+). Store and compute in UTC; convert to local only at display.

```python
from datetime import datetime, UTC
from zoneinfo import ZoneInfo

now = datetime.now(UTC)                          # aware, unambiguous
local = now.astimezone(ZoneInfo("Europe/Istanbul"))
```

**Money uses checked integer minor units plus currency**, never binary `float`. Use `Decimal` for decimal rates or quantities only with an explicit precision and rounding policy at the minor-unit boundary.

```python
from decimal import Decimal
total = Decimal("19.99") * 3                      # exact

import secrets
token = secrets.token_urlsafe(32)                 # CSPRNG; never random.random for security
```

## Structural pattern matching

`match`/`case` (3.10+) earns its place when you branch on the **shape or type** of data — destructuring, class patterns, mapping patterns, guards. It's not a faster `if/elif` for scalar equality; a dict dispatch or plain `if` is clearer for that.

```python
match event:
    case {"type": "click", "x": int(x), "y": int(y)}:
        handle_click(x, y)
    case {"type": "key", "code": str(code)} if code.startswith("F"):
        handle_fkey(code)
    case Point(x=0, y=0):
        handle_origin()
    case _:
        raise ValueError(f"unknown event: {event!r}")
```

Use `case _:` to handle the fallthrough explicitly (matching is *not* exhaustive-checked by the language). Bare names in a case bind, they don't compare — use dotted names (`case Color.RED`) or guards to match against existing values. Don't use `match` for a single condition.

## Logging

Use the stdlib `logging` module (or `structlog` for structured output) — **never `print` in library or production code**; `print` can't be filtered, leveled, routed, or correlated, and pollutes stdout.

Get a module-level logger by `__name__`; never use the root logger directly. Configure handlers/levels **once** at the application entry point, not in libraries — a library only logs:

```python
import logging
log = logging.getLogger(__name__)

def place_order(order: Order) -> None:
    log.info("placing order", extra={"order_id": order.id, "user_id": order.user_id})
```

Use **lazy `%`-style** args (`log.info("user %s", uid)`), not f-strings, so the string is only formatted if the level is enabled. Use `log.exception(...)` inside an `except` block to capture the traceback. **Never log secrets, tokens, passwords, full card numbers, or PII** — redact before logging. For JSON/structured logs across a service, prefer `structlog` with contextvars for request correlation.

```python
try:
    charge(order)
except PaymentError:
    log.exception("charge failed for order %s", order.id)   # includes traceback
```

## Idiom grab-bag

**Comprehensions** for transform/filter; a generator expression (or `yield`) when the result is large or streamed:

```python
names = [u.name for u in users if u.active]
total = sum(o.amount for o in orders)        # generator: no intermediate list
```

`enumerate` instead of manual index counters; `zip` (use `strict=True`, 3.10+, to catch length mismatches) to iterate in parallel:

```python
for i, line in enumerate(lines, start=1): ...
for key, val in zip(keys, values, strict=True): ...
```

**Truthiness:** test emptiness with `if not items:`, not `len(items) == 0`. But compare to `None`/sentinels with `is`, and never let a valid falsy value (`0`, `""`, `[]`) be mistaken for "missing" — use an explicit `is None` check.

**`is` vs `==`:** `is` checks identity (use only for `None`, `True`, `False`, sentinels/enums); `==` checks value. `x == None` is wrong; write `x is None`.

**Mutable default argument trap** — the default is evaluated once at definition, then shared across calls:

```python
def add(item, items=[]):          # BUG: every call shares one list
    items.append(item); return items

def add(item, items=None):        # fix: None sentinel
    items = [] if items is None else items
    items.append(item); return items
```

**f-strings:** default for formatting; `f"{value=}"` (3.8+) prints `value=<repr>` for debug logging; use `!r` for repr, `:.2f` etc. for format specs. 3.12+ relaxed the grammar (nested quotes, multiline, backslashes inside expressions).

## Avoid / Do instead

| Avoid | Do instead |
|---|---|
| `print` for diagnostics | `logging` (or `structlog`) with a named logger |
| `os.path.join`, string path math | `pathlib.Path` and `/` |
| naive `datetime.now()` / `utcnow()` | `datetime.now(UTC)` (aware) |
| `random` for tokens/passwords | `secrets` (CSPRNG) |
| `float` for money | Checked integer minor units plus currency |
| mutable default arg (`def f(x=[])`) | `None` sentinel, build inside |
| bare `except:` / `except Exception: pass` | narrowest exception, or `contextlib.suppress(SpecificError)` |
| `raise NewError(...)` losing the cause | `raise NewError(...) from exc` |
| `x == None`, `type(x) == int` | `x is None`, `isinstance(x, int)` |
| `pytz` | `zoneinfo.ZoneInfo` |
| manual `try/finally` for `.close()` | `with`, `contextlib.closing`, or `ExitStack` |
| `match` for one scalar equality check | `if` / dict dispatch |
| f-string in `log.info(f"...")` | lazy `%` args: `log.info("...%s", v)` |
