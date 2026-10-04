# Testing & Quality

Verify version-sensitive details against [docs.pytest.org](https://docs.pytest.org/), [hypothesis.readthedocs.io](https://hypothesis.readthedocs.io/), and [pytest-cov.readthedocs.io](https://pytest-cov.readthedocs.io/) before relying on them. Everything here runs through **uv** — never a hand-rolled venv. See `language-and-toolchain.md` for the uv/ruff baseline.

## Contents
- Versions (ground truth)
- pytest layout & fixtures
- Parametrize, markers, builtin fixtures
- Async tests
- Mocking vs fakes vs real dependencies
- Coverage with a fail-under gate
- Property-based testing with Hypothesis
- The quality gate (ruff + types + tests)
- pre-commit and nox
- CI (GitHub Actions + uv)
- Honesty rule
- Avoid / Do instead

## Versions (snapshot; verify before pinning)

| Tool | Version | Note |
|---|---|---|
| pytest | **9.1.1** | verify its Python support against the project floor |
| pytest-asyncio | **1.4.0** | set `asyncio_mode = "auto"` when that project policy fits |
| pytest-cov | **7.1.0** | wraps coverage.py |
| Hypothesis | **6.168.0** | property-based testing |
| pytest-mock | **3.15.1** | thin `mocker` fixture over `unittest.mock` |

Install as dev deps: `uv add --dev pytest pytest-asyncio pytest-cov hypothesis pytest-mock`.

## pytest layout & fixtures

Use the `src/` layout. Tests live in `tests/`, mirror the package, and are importable without installing the package globally (`uv sync` installs it editable). Shared fixtures go in `conftest.py` — pytest auto-discovers them by directory scope, no import needed.

```python
# tests/conftest.py
import pytest
from myapp.db import Database

@pytest.fixture
def sample_user() -> dict[str, str]:
    return {"id": "u_1", "email": "a@example.com"}

@pytest.fixture(scope="session")
def db() -> Database:
    return Database.connect_in_memory()

@pytest.fixture
def repo(db: Database):              # yield fixture = setup + guaranteed teardown
    tx = db.begin()
    yield UserRepo(tx)
    tx.rollback()                    # runs even if the test fails
```

- **scope** (`function` default → `class` → `module` → `package` → `session`): widen only for genuinely expensive, read-only setup. Wide-scoped mutable state leaks between tests.
- **yield fixtures** for anything needing teardown; the post-`yield` code always runs.
- **factory fixtures** when a test needs N instances or per-call params:

```python
@pytest.fixture
def make_order():
    def _make(*, total: int = 100, status: str = "pending") -> Order:
        return Order(id=uuid4(), total=total, status=status)
    return _make

def test_refund(make_order):
    assert make_order(total=500).can_refund()
```

- **autouse sparingly** — only for cross-cutting setup (e.g. freezing the clock); hidden magic otherwise.

## Parametrize, markers, builtin fixtures

```python
@pytest.mark.parametrize(
    ("raw", "expected"),
    [("80", 80), ("0", None), ("99999", None)],
    ids=["valid", "too-low", "too-high"],
)
def test_parse_port(raw: str, expected: int | None) -> None:
    assert parse_port(raw) == expected
```

Register custom markers in `pyproject.toml` so typos fail (`--strict-markers`):

```toml
[tool.pytest.ini_options]
addopts = "--strict-markers --strict-config"
markers = ["slow: deselect with -m 'not slow'", "integration: needs external services"]
asyncio_mode = "auto"
```

Builtin fixtures worth knowing:
- **`tmp_path`** — a per-test `pathlib.Path` temp dir (use over `tempfile`).
- **`monkeypatch`** — set env vars / attrs / cwd; reverted automatically: `monkeypatch.setenv("API_KEY", "x")`.
- **`caplog`** — assert on log records: `assert "retrying" in caplog.text` after `caplog.set_level(logging.INFO)`.
- **`capsys`** — capture stdout/stderr.

## Async tests

With pytest-asyncio in `asyncio_mode = "auto"`, every `async def test_*` runs without a per-test marker, and async fixtures work transparently.

```python
async def test_fetch_user(client: ApiClient) -> None:
    user = await client.get_user("u_1")
    assert user.email == "a@example.com"

@pytest.fixture
async def client() -> AsyncIterator[ApiClient]:
    async with ApiClient(base_url="http://test") as c:
        yield c
```

If the code targets both asyncio and trio, prefer **anyio**'s pytest plugin (`@pytest.mark.anyio`) over pytest-asyncio.

## Mocking vs fakes vs real dependencies

Order of preference: **real → fake → mock**. Mocks couple tests to call shapes and pass while production breaks. Reach for them only at true I/O boundaries you can't run.

```python
def test_charge_calls_gateway(mocker):           # pytest-mock
    gw = mocker.patch("myapp.billing.gateway.charge", return_value="ch_1")
    process_payment(order_id="o_1", amount=500)
    gw.assert_called_once_with(amount=500, currency="usd")
```

- **HTTP**: don't monkeypatch `requests`/`httpx` internals — intercept at the transport. Use **respx** (httpx) or **responses** (requests):

```python
import respx, httpx

@respx.mock
def test_lookup():
    respx.get("https://api.test/users/u_1").mock(
        return_value=httpx.Response(200, json={"id": "u_1"})
    )
    assert lookup("u_1")["id"] == "u_1"
```

- **Databases / queues**: use **testcontainers-python** to run a real Postgres/Redis in Docker rather than mocking the driver. A real engine catches SQL, transaction, and constraint bugs a mock never will.

```python
from testcontainers.community.postgres import PostgresContainer

@pytest.fixture(scope="session")
def pg_url() -> Iterator[str]:
    with PostgresContainer("postgres:18") as pg:
        yield pg.get_connection_url(driver=None)
```

- **Fakes** (a small in-memory implementation of a port/protocol) beat mocks for repositories you own — they enforce the same invariants without freezing call signatures.

## Coverage with a fail-under gate

pytest-cov drives coverage.py. Enable **branch coverage** and a **fail-under** threshold so coverage is a gate, not a vanity metric.

```toml
[tool.coverage.run]
branch = true
source = ["src"]

[tool.coverage.report]
fail_under = 85
show_missing = true
exclude_also = ["if TYPE_CHECKING:", "raise NotImplementedError", "@overload"]
```

```bash
uv run pytest --cov --cov-report=term-missing
```

Coverage measures which lines ran, not whether assertions are meaningful — pair it with property tests and review. Chasing 100% rewards trivial tests.

## Property-based testing with Hypothesis

Hypothesis generates inputs and shrinks failures to a minimal counterexample. It earns its keep for parsers, encoders, serializers, numeric/money math, and any "round-trip" or invariant — places where you'd otherwise guess at edge cases.

```python
from hypothesis import given, strategies as st

@given(st.integers(min_value=0, max_value=65535))
def test_port_roundtrip(port: int) -> None:
    assert parse_port(str(port)) == port

@given(st.text())
def test_slugify_is_url_safe(s: str) -> None:
    slug = slugify(s)
    assert slug == slugify(slug)            # idempotent
    assert all(c.isalnum() or c == "-" for c in slug)
```

Use `@example(...)` to pin known-tricky cases, `assume(...)` to discard invalid inputs, and `st.composite` for structured data. Not a replacement for a few explicit example-based tests that document intent.

## The quality gate (ruff + types + tests)

Four gates, all via `uv run` so the toolchain is pinned by the lockfile (see `language-and-toolchain.md`):

```bash
uv run ruff check .            # lint
uv run ruff format --check .   # formatting (no rewrite in CI)
uv run pyright                 # type check — strict (or: uv run mypy --strict src)
uv run pytest --cov            # tests + coverage fail-under
```

Each step is independent and blocking. A green type check does not mean tests pass; passing tests do not mean the lint is clean. Run all four.

## pre-commit and nox

**pre-commit** catches issues before they land. Use the ruff hooks and a type-check hook:

```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.16.8
    hooks:
      - id: ruff-check
        args: [--fix]
      - id: ruff-format
  - repo: local
    hooks:
      - id: pyright
        name: pyright
        entry: uv run pyright
        language: system
        types: [python]
        pass_filenames: false
```

Install once: `uv run pre-commit install`. Keep heavy checks (full pytest) in CI, not the commit hook.

**nox** (preferred over tox — sessions are plain Python, and it drives uv cleanly) for multi-version / multi-task runs:

```python
# noxfile.py
import nox

nox.options.default_venv_backend = "uv"

@nox.session(python=["3.12", "3.13", "3.14"])
def tests(session: nox.Session) -> None:
    session.run_install(
        "uv", "sync", "--locked",
        env={"UV_PROJECT_ENVIRONMENT": session.virtualenv.location},
    )
    session.run("pytest", "--cov")

@nox.session
def lint(session: nox.Session) -> None:
    session.run("uv", "run", "ruff", "check", ".", external=True)
```

## CI (GitHub Actions + uv)

Use **`astral-sh/setup-uv`** (pin a full version tag — moving tags like a bare major no longer resolve). It installs uv and caches the dependency set.

```yaml
# .github/workflows/ci.yml
name: ci
on: [push, pull_request]

jobs:
  quality:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        python-version: ["3.12", "3.13", "3.14"]
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@bec219d24cd3e171d82865faccec33120bb574f4 # v10.1.0
        with:
          python-version: ${{ matrix.python-version }}
          version: "0.12.17"
          enable-cache: true
      - run: uv sync --locked --all-extras --dev
      - run: uv run ruff check .
      - run: uv run ruff format --check .
      - run: uv run pyright
      - run: uv run pytest --cov --cov-report=xml
```

`uv sync --locked` fails when the lockfile is stale and synchronizes from it. Pin actions by full commit SHA and pin uv itself; review both upgrades.

## Honesty rule

Never claim tests "pass", coverage is "green", or types are "clean" without running the command and reporting its output. If you didn't run a gate, say so explicitly. "Green" requires evidence — a paste of the pytest summary, the coverage percentage, the pyright `0 errors`. A passing build is not the same as verified behavior; if you only ran the type check, don't imply the tests ran.

## Avoid / Do instead

| Avoid | Do instead |
|---|---|
| `unittest.TestCase` boilerplate (`setUp`, `assertEqual`) | plain `def test_*` + `assert`; fixtures for setup |
| Mocking your own DB/repo layer | testcontainers (real Postgres) or an in-memory fake |
| Monkeypatching `httpx`/`requests` internals | respx / responses at the transport layer |
| Coverage with no threshold | `branch = true` + `fail_under` as a CI gate |
| `python -m venv` + `pip install` juggling | `uv sync` + `uv run pytest` |
| `tox` config in INI | `nox` with `default_venv_backend = "uv"` |
| Floating action refs | full commit SHA with the release tag in a comment |
| autouse fixtures for everything | explicit fixture args; autouse only for cross-cutting clock/env |
| 100%-coverage chasing with trivial tests | property tests (Hypothesis) for parsers/round-trips |
| `assert mock.called` after the fact only | prefer real/fake; assert on observable behavior |
