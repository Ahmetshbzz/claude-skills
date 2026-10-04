# Modern Python — Setup and Stack

## New project

```bash
uv python install 3.13
uv init my-service --python 3.13
cd my-service

uv add fastapi pydantic httpx structlog asyncpg
uv add --dev pytest pytest-asyncio ruff mypy
uv run pytest
uv sync
uv lock --upgrade-package httpx
```

Pin a floor that is still receiving fixes. As of 2026-09-20, 3.13 and 3.14 are in bugfix, 3.12 is security-only, and 3.10 reaches end of life in 2026-10 — do not start a new project below 3.13.

## pyproject.toml

```toml
[project]
name = "my-service"
version = "0.1.0"
requires-python = ">=3.13"
dependencies = [
    "fastapi>=0.141",
    "pydantic>=2.13",
    "httpx>=0.28",
    "structlog>=26.1",
    "asyncpg>=0.31",
]

[dependency-groups]
dev = [
    "pytest>=9.1",
    "pytest-asyncio>=1.4",
    "ruff>=0.16.8",
    "mypy>=2.3",
    "testcontainers>=4.15",
]

[tool.ruff]
line-length = 100
target-version = "py313"

[tool.ruff.lint]
select = ["E", "F", "I", "N", "UP", "B", "A", "C4", "SIM", "RET", "ARG", "PTH", "PL", "RUF"]
ignore = ["E501"]

[tool.ruff.format]
quote-style = "double"
indent-style = "space"

[tool.mypy]
python_version = "3.13"
strict = true
warn_return_any = true
warn_unused_ignores = true
disallow_any_generics = true
disallow_any_explicit = true

[tool.pytest.ini_options]
asyncio_mode = "auto"
addopts = "-ra --strict-markers"
```

`disallow_any_explicit = true` turns "no `Any`" from a review note into a CI failure. See `python` → `type-system-and-checking.md` for the checker policy behind it.

## Recommended stack

| Area | Tool |
|---|---|
| Package manager | `uv` (pip, poetry, pipenv are out) |
| Lint and format | `ruff` (flake8, black, and isort in one tool) |
| Type check | `mypy` or `pyright` |
| Validation | `pydantic v2` |
| HTTP server | `fastapi` or `litestar` |
| HTTP client | `httpx` (async-first) |
| Database | `asyncpg` raw, or `sqlalchemy 2.0` with `alembic` |
| Logging | `structlog` |
| Testing | `pytest` with `pytest-asyncio` and `testcontainers-python` |
| Tracing | `opentelemetry-python` |
| Task queue | `arq` (Redis-based and async) or `celery` |
| CLI | `typer` |

## Common traps

1. **Mutable default arguments** — `def f(x=[]):` shares one list across calls. Use a `None` sentinel, and test `is None` rather than truthiness so `0`, `""`, and `False` are not silently replaced: `def f(x=None): x = [] if x is None else x`.
2. **Late-binding closures** — bind the loop variable: `[lambda i=i: i for i in range(3)]`.
3. **Blocking code in asyncio** — `time.sleep(1)` becomes `await asyncio.sleep(1)`; CPU-heavy work goes to `asyncio.to_thread(...)`.
4. **Pydantic v1 idioms in v2** — `parse_obj` is `model_validate`, `dict()` is `model_dump()`.
5. **Circular imports** — import under `TYPE_CHECKING` for annotations only.
6. **GIL and threading** — CPU-bound work belongs in a `ProcessPoolExecutor`. Free-threaded builds remain experimental.
7. **Path manipulation** — use `pathlib.Path` rather than `os.path`.
8. **`print` instead of logging** — `structlog.get_logger().info(...)`.
9. **f-strings for SQL** — that is SQL injection. Use parameterised queries.
10. **`assert` in production** — it is a no-op under `-O`. Never use it for validation.
