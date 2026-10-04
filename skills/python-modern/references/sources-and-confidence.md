# Sources and confidence

Last primary-source review: 2026-09-20. Read the Python version from the project metadata and the lockfile; do not assume it from this document. The stack below was verified against a scratch `uv` project on CPython 3.12.13; re-verify on the target interpreter.

## Primary sources

- [uv documentation](https://docs.astral.sh/uv/) and [uv releases](https://github.com/astral-sh/uv/releases) — environment, lockfile, tool management, and the reviewed version (0.12.17).
- [Ruff documentation](https://docs.astral.sh/ruff/) — lint and format rules; the rule set is versioned, so read the version in use (0.16.8 at review time).
- [Pydantic v2 documentation](https://docs.pydantic.dev/latest/) and [pydantic-settings](https://docs.pydantic.dev/latest/concepts/pydantic_settings/) — model validation, serialisation, and settings.
- [PEP 695](https://peps.python.org/pep-0695/) — type parameter syntax and the `type` alias statement.
- [PEP 696](https://peps.python.org/pep-0696/) — type parameter defaults.
- [FastAPI documentation](https://fastapi.tiangolo.com/) and [Litestar documentation](https://docs.litestar.dev/) — dependency injection and async request handling.
- [httpx documentation](https://www.python-httpx.org/) — async client, timeouts, and connection limits.
- [asyncpg documentation](https://magicstack.github.io/asyncpg/current/) — pool creation and parameterised `$1` queries.
- [structlog documentation](https://www.structlog.org/) — processor chain and contextvars binding.
- [testcontainers-python](https://testcontainers-python.readthedocs.io/) — container fixtures; the `testcontainers.community.*` module path is the current one.
- [pytest-asyncio documentation](https://pytest-asyncio.readthedocs.io/) — `asyncio_mode`.

## Confidence

- **High** — the code runs on the declared Python version, type checks clean, and the test suite exercises the path.
- **Medium** — runs and type checks but the async or error path was reasoned about rather than exercised.
- **Low** — a performance or concurrency claim made without measurement, or behaviour attributed to a version not installed.

## Reverification triggers

Python minor version, uv, ruff, or pydantic major upgrade, and any change to the async framework. Pydantic v1 to v2 is a breaking migration; never carry v1 idioms forward unverified.

Checked against the installed packages at review time, not recalled: `structlog` 26.1.0, `anyio` 4.15.1, `pydantic` 2.13.5, `pydantic-settings` 2.15.0, `testcontainers` 4.15.0, `asyncpg` 0.31.0. `anyio.move_on_after` returns without raising while `anyio.fail_after` raises `TimeoutError`; `testcontainers.postgres` emits a `DeprecationWarning` in favour of `testcontainers.community.postgres`.
