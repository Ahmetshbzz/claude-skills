# Type System and Checking

A type annotation is a compile-time claim, not a runtime guarantee. Nothing in CPython enforces it; a strict checker (pyright/mypy/ty) does. So the type system is a *correctness tool* — and `Any` is the hole that turns it off. The user's rules ban `Any` as a shortcut. The rest follows from taking the checker seriously.

## Contents
- PEP 695 type parameter syntax (3.12+)
- PEP 696 type parameter defaults (3.13+)
- `Any` is banned — `object` + narrow, generics, Protocol
- Protocols vs ABCs (structural vs nominal)
- TypedDict, `Required`/`NotRequired`/`ReadOnly`
- `Literal`, `LiteralString`, `Final`, Enum vs Literal
- `@overload`, `Self`, `assert_never`, `Never`/`NoReturn`
- `ParamSpec`/`Concatenate`, `TypeVarTuple`/`Unpack`
- `Annotated` (PEP 593)
- Narrowing: `TypeIs` over `TypeGuard`
- Deferred annotations: `from __future__` vs PEP 649/749
- Type checkers: pyright, mypy, ty
- Avoid / Do instead

## PEP 695 type parameter syntax (3.12+)

Since 3.12, declare type parameters inline — no module-level `TypeVar` objects, no `Generic` base. Bounds use `:`, constraints use `()`.
```python
class Box[T]:                          # generic class
    def __init__(self, value: T) -> None:
        self.value = value

def first[T](xs: list[T]) -> T | None: # generic function
    return xs[0] if xs else None

type Pair[T] = tuple[T, T]             # generic type alias (also new)

def total[T: (int, float)](xs: list[T]) -> T:   # constrained: int OR float, not a mix
    return sum(xs)

def clamp[T: Comparable](x: T, lo: T, hi: T) -> T:  # bound: any subtype of Comparable
    return max(lo, min(x, hi))
```
The old `T = TypeVar("T")` style still works but only use it when you must support <3.12 or need `infer_variance`/explicit variance that the new syntax doesn't express.

## PEP 696 type parameter defaults (3.13+)

A type parameter may have a default, supplied with `=`. Defaults must come after non-defaulted params (like function args).
```python
class Response[T = bytes]:             # Response is Response[bytes]
    body: T

x: Response = Response()              # T defaults to bytes
y: Response[str] = Response()        # explicit
```
Useful for generic containers where one type dominates usage. Requires 3.13 at runtime; `typing_extensions` backports the `default=` keyword for older runtimes.

## `Any` is banned — `object` + narrow, generics, Protocol

`Any` is *bidirectionally compatible with everything* and silently disables checking on contact. `object` is the top type but is *opaque*: you can pass anything to it, but you can do nothing with it until you narrow. That asymmetry is the whole point.
```python
def describe(x: object) -> str:        # accepts anything, forces a check
    if isinstance(x, str):
        return x.upper()               # narrowed to str here
    return repr(x)
```
For genuinely untyped *input* (JSON, env, request bodies), don't sprinkle `Any` and don't hand-narrow field by field — validate once at the boundary and work with a typed model afterward (see `data-modeling-and-validation.md`).
```python
def load(raw: str) -> Config:
    return Config.model_validate_json(raw)  # untyped str in, typed Config out
```
When you truly cannot type something (a dynamic plugin returning unknown shapes), prefer a generic, a `Protocol`, or `object` + narrowing. Reach for `Any` only at a documented escape hatch (a stub gap, a metaprogramming seam) and isolate it.

## Protocols vs ABCs (structural vs nominal)

`Protocol` is structural ("duck") typing: anything with the right shape conforms, no inheritance, no registration. Prefer it for "what something can do." Use an ABC when you want *nominal* identity, shared implementation, or to forbid accidental conformance.
```python
from typing import Protocol, runtime_checkable

class Reader(Protocol):
    def read(self, n: int) -> bytes: ...

def consume(r: Reader) -> bytes:       # any object with read(int)->bytes fits
    return r.read(1024)
```
`@runtime_checkable` lets `isinstance(x, Reader)` work — but it only checks *method names exist*, not signatures or attribute types. It is a coarse runtime gate, not a substitute for the static check.

## TypedDict, `Required`/`NotRequired`/`ReadOnly`

Use `TypedDict` for dict-shaped payloads where a dataclass/Pydantic model is overkill (e.g. typing an existing JSON contract). Per-key optionality via `Required`/`NotRequired` (3.11+); `ReadOnly` (PEP 705, 3.13+) marks keys callers must not mutate.
```python
from typing import TypedDict, Required, NotRequired, ReadOnly

class User(TypedDict):
    id: ReadOnly[int]                  # present, immutable from the consumer's view
    name: Required[str]
    nickname: NotRequired[str]         # may be absent
```
A `TypedDict` is still a plain `dict` at runtime — no validation, no defaults, no methods. If you need any of those, use a dataclass or Pydantic model instead.

## `Literal`, `LiteralString`, `Final`, Enum vs Literal

`Literal` pins a value to specific constants. `Final` forbids reassignment/override (a checker constraint, not runtime immutability). `LiteralString` can reduce accidental dynamic construction, but it does not make SQL or shell execution safe.
```python
from typing import Literal, Final, LiteralString

Mode = Literal["r", "w", "a"]
MAX_RETRIES: Final = 3                  # reassignment is a type error

def execute_static(sql: LiteralString) -> None: ...
execute_static("SELECT 1")                     # ok
execute_static(f"SELECT {user_input}")         # rejected by a capable checker
```
Still parameterize all data values. Allowlist and quote dynamic identifiers with the target API; never treat a type annotation as a security boundary.
**Enum vs Literal:** use `Literal` for a closed set of bare values flowing through an API (lightweight, JSON-friendly, exhaustiveness-checkable). Use `Enum` when you need named members with identity, behavior/methods, or iteration over the members.

## `@overload`, `Self`, `assert_never`, `Never`/`NoReturn`

`@overload` expresses input→output relationships a single signature can't. Give the implementation the broadest honest checked signature and keep it compatible with every overload.
```python
from typing import overload, Self, assert_never, Never

@overload
def get(key: str) -> str: ...
@overload
def get[T](key: str, default: T) -> str | T: ...
def get(key: str, default: object | None = None) -> object:
    ...
```
`Self` (PEP 673, 3.11+) types fluent/builder methods and `__enter__` without naming the class:
```python
class Query:
    def where(self, cond: str) -> Self:   # subclasses return their own type
        ...
        return self
```
`assert_never(x)` makes a checker prove a union is exhausted; reachable code is a compile error. `Never`/`NoReturn` mark functions that never return normally.
```python
def handle(s: Status) -> str:
    match s:
        case "open":   return "o"
        case "closed": return "c"
        case _:        assert_never(s)   # error if a Status member is added and unhandled

def fail(msg: str) -> Never:
    raise RuntimeError(msg)
```

## `ParamSpec`/`Concatenate`, `TypeVarTuple`/`Unpack`

`ParamSpec` preserves a wrapped callable's *whole signature* through a decorator — the correct alternative to `Callable[..., T]` (which erases parameters). `Concatenate` adds/removes leading args.
```python
from typing import Concatenate
from collections.abc import Callable
from functools import wraps

def logged[**P, R](fn: Callable[P, R]) -> Callable[P, R]:
    @wraps(fn)
    def inner(*args: P.args, **kwargs: P.kwargs) -> R:   # signature preserved
        return fn(*args, **kwargs)
    return inner

def with_db[**P, R](fn: Callable[Concatenate[Conn, P], R]) -> Callable[P, R]:
    ...  # injects a Conn, hides it from the caller's signature
```
`TypeVarTuple` + `Unpack` type variadic generics (shapes, heterogeneous tuples). 3.12 syntax uses `*Ts`:
```python
class Tensor[*Shape]: ...               # Tensor[int, int], Tensor[int, int, int]
def add_dim[*Shape](t: Tensor[*Shape]) -> Tensor[*Shape, int]: ...
```

## `Annotated` (PEP 593)

`Annotated[T, meta...]` attaches metadata to a type without changing it for the checker. Type checkers see `T`; libraries read the metadata at runtime. This is how Pydantic, typer, and FastAPI carry constraints/validators on a type.
```python
from typing import Annotated
from pydantic import Field

Age = Annotated[int, Field(ge=0, le=150)]   # still an int to the checker; validated by Pydantic
```
Prefer `Annotated` over parallel decorators/dicts when a constraint logically belongs *to the type*.

## Narrowing: `TypeIs` over `TypeGuard`

Prefer `TypeIs` (PEP 742, 3.13+) when the narrowed type is consistent with the input type. It narrows both branches; `TypeGuard` can express a replacement type that is not a subtype but narrows only the positive branch.
```python
from collections.abc import Sequence
from typing import TypeIs

def is_str_sequence(xs: Sequence[object]) -> TypeIs[Sequence[str]]:
    return all(isinstance(x, str) for x in xs)

def go(xs: Sequence[object]) -> None:
    if is_str_sequence(xs):
        xs[0].upper()        # xs: Sequence[str]
```
`typing_extensions` backports `TypeIs` for <3.13. For simple cases, plain `isinstance`/`assert`/match already narrow — reach for `TypeIs` only when the predicate is non-trivial.

## Deferred annotations: `from __future__` vs PEP 649/749

State to verify per project — annotation handling changed in 3.14.

- **≤3.13:** annotations evaluate eagerly by default. `from __future__ import annotations` stores string forms (PEP 563); runtime consumers must resolve them rather than reading raw `__annotations__`.
- **3.14+ (PEP 649 + PEP 749):** annotations are *lazily* evaluated via a compiler-generated `__annotate__` function — you get deferred evaluation (forward refs just work) *without* stringifying. Inspect them through the new `annotationlib` module (`Format.VALUE` / `FORWARDREF` / `STRING`). `from __future__ import annotations` still works and still produces strings when present.

Guidance: follow the supported floor and runtime-introspection libraries. On 3.14-only code, prefer native deferred annotations unless string semantics are required. On a mixed-version library, keep one policy and test schema/framework introspection on every supported minor.

## Type checkers: pyright, mypy, ty

Run a checker in CI in strict mode — annotations you don't check are documentation, not types. Pin the checker version; strictness levels change between releases.

**pyright** (in `pyrightconfig.json` or `[tool.pyright]` in `pyproject.toml`):
```json
{ "typeCheckingMode": "strict", "pythonVersion": "3.13", "reportUnknownMemberType": "error" }
```
**mypy** (`pyproject.toml`):
```toml
[tool.mypy]
strict = true
python_version = "3.13"
warn_unreachable = true
disallow_any_explicit = true   # makes `Any` itself an error — enforces the rule mechanically
```
`disallow_any_explicit` is the lever that turns the "no `Any` shortcut" rule into a CI failure rather than a code-review note.

**ty** remained pre-1.0 at **0.0.64** on 2026-07-27 and explicitly permits breaking changes between releases. Evaluate current feature coverage on the codebase before making it authoritative; otherwise keep strict pyright or mypy as CI authority and pin ty for local/editor use.

## Avoid / Do instead

| Avoid | Do instead |
| --- | --- |
| `Any` as a shortcut | `object` + narrow; a generic `[T]`; or a `Protocol` |
| `Any` for untyped input | validate at the boundary (Pydantic/`model_validate`), typed model after |
| bare `dict[str, object]` for a known shape | `TypedDict`, `@dataclass`, or Pydantic model |
| `cast()` to silence the checker | narrow with `isinstance`/`TypeIs`/`assert`; `cast` only at a proven-correct seam |
| `Callable[..., T]` through a decorator | `ParamSpec` + `Concatenate` to preserve the signature |
| `TypeGuard` for new predicates | `TypeIs` (narrows both branches) |
| `Enum` for a bare closed set in an API | `Literal[...]` (JSON-friendly, exhaustiveness-checkable) |
| `# type: ignore` (bare) | `# type: ignore[code]` with the specific code, or fix the type |
| string SQL built with f-strings | parameterized values; allowlisted/quoted identifiers; `LiteralString` only as an extra guard |
| old `TypeVar("T")` + `Generic` on 3.12+ | inline `class C[T]` / `def f[T]()` syntax |
| trusting an annotation as a runtime check | a checker in CI (strict) **plus** runtime validation at boundaries |
