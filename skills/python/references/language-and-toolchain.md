# Language & Toolchain

The Python language baseline plus the uv-centric toolchain. For new and migrated projects, use **uv** for project/environment management and Ruff for lint/format. Preserve an existing project's declared workflow unless migration is in scope. This version snapshot is dated **2026-09-20**; re-verify against Python and Astral's official docs/releases.

## Contents
- Python version baseline
- Free-threaded (no-GIL) builds
- What's new that matters in practice
- uv: the one tool
- Project layout & `pyproject.toml`
- Dependencies & dependency groups
- Python version management
- `uv run` & the lockfile
- Workspaces, editable & non-PyPI sources
- PEP 723 inline-script metadata
- Tools: `uvx` / `uv tool` (replaces pipx)
- Building & publishing (build backends, PyPI trusted publishing)
- ruff: lint + format
- Migrating off pip / poetry / pipenv

## Python version baseline

| Thing | Value (verify) |
|---|---|
| Current at source review | **3.14.7**; verify the current patch before pinning |
| Bugfix | 3.14, 3.13 |
| Security-only | 3.12 (EOL 2028-10, PEP 693), 3.11 (EOL 2027-10) |
| Last security year | 3.10 reaches EOL **2026-10**; treat any plan that keeps 3.10 past that date as a migration item |
| Not released | 3.15 is scheduled for **2026-10-01** (PEP 790) and was still a release candidate at this snapshot; uv can install the pre-releases |
| Default target | pin to a specific minor (e.g. `requires-python = ">=3.13"`); don't float to "latest" in libraries |

Each minor line gets ~2 years of bugfix + ~3 more of security patches. Libraries should support the oldest non-EOL minor that your users still run; applications should pin one minor and upgrade deliberately.

## Free-threaded (no-GIL) builds

3.14 promotes the free-threaded build to **officially supported but optional** (PEP 779). It ships as a **separate interpreter**, suffixed `t` (e.g. `python3.14t`), and is not the default. Do not encode a universal overhead number: workload, platform, allocator, and extension behavior determine the result.

```bash
uv python install 3.14          # standard GIL build
uv python install 3.14t         # free-threaded build (note the t)
uv run --python 3.14t python -c "import sys; print(sys._is_gil_enabled())"
```

Use free-threading only for a measured parallel workload after testing the full dependency set under the `t` build. An extension may re-enable the GIL or have incomplete support; check at runtime and in CI. Audit shared-state invariants that accidentally depended on serialized execution.

## What's new that matters in practice

- **PEP 750 t-strings**: `t"..."` yields a `Template` object instead of a `str`, allowing a trusted processor to inspect interpolation before rendering. A t-string is not automatically safe; the processor must escape, quote, or reject values for its target language.
- **PEP 765**: `return`/`break`/`continue` in a `finally` block is now a syntax warning — it silently swallows exceptions; remove it.
- **Improved error messages** and a colorized REPL/traceback by default.
- **Deferred annotations** (PEP 649/749): evaluation is deferred by default. Use `annotationlib`/`typing.get_type_hints()` according to the introspection need; do not assume raw `__annotations__` contains evaluated values.
- **`concurrent.interpreters`** and **`concurrent.futures.InterpreterPoolExecutor`** add isolated-interpreter APIs and multi-core execution; extension compatibility and communication cost still matter.
- **`compression.zstd`** adds stdlib Zstandard support.
- An **experimental JIT** and incremental GC continue to mature; do not depend on JIT for correctness.

## uv: the one tool

uv covers project/dependency management, environments, lockfiles, tools, builds, publishing, and Python installations. The reviewed release was **0.12.17**; verify and pin the chosen version in CI and containers.

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh   # or: brew install uv
uv init my-app                 # application (flat-ish, no build backend by default)
uv init --package my-lib       # importable/distributable package, src layout + build backend
uv init --lib my-lib           # library variant
uv add httpx                   # add a dependency, update pyproject + lockfile + venv
uv remove httpx
uv sync                        # make the venv exactly match uv.lock
uv run pytest                  # run inside the managed env (auto-syncs first)
```

`uv` auto-creates and manages `.venv` and the lockfile; you almost never activate the venv manually — prefix commands with `uv run`.

## Project layout & `pyproject.toml`

`pyproject.toml` is the single source of truth — metadata, dependencies, scripts, build config, and tool settings all live here. Prefer the **src layout** for anything packaged (it prevents accidentally importing the un-built package from CWD).

```
my-lib/
  pyproject.toml
  uv.lock
  README.md
  src/my_lib/__init__.py
  tests/
```

```toml
[project]
name = "my-lib"
version = "0.1.0"
description = "..."
readme = "README.md"
requires-python = ">=3.13"
dependencies = ["httpx>=0.28", "pydantic>=2.13"]

[project.optional-dependencies]      # extras exposed to standards-compatible consumers
cli = ["typer>=0.15"]

[project.scripts]                    # console entry points -> installable executables
my-cli = "my_lib.cli:main"

[build-system]
requires = ["uv_build>=0.12,<0.13"]
build-backend = "uv_build"
```

Use `[project.optional-dependencies]` for features your **users** opt into; use dependency groups (below) for **dev-only** tooling that never ships.

## Dependencies & dependency groups

Dev/test/docs tooling goes in **dependency groups** (PEP 735), not in `optional-dependencies`. The `dev` group is the default and is installed by `uv sync` / `uv run` automatically.

```bash
uv add --dev pytest ruff mypy        # -> [dependency-groups].dev
uv add --group docs mkdocs-material  # a named group
```

```toml
[dependency-groups]
dev = ["pytest>=9.1", "ruff>=0.16.8", "mypy>=2.3"]
docs = ["mkdocs-material>=9"]
```

```bash
uv sync --no-dev            # production install: skip dev group
uv sync --group docs        # include a non-default group
uv sync --all-groups
```

For libraries, declare the broadest tested compatibility range and avoid speculative upper bounds. For applications, combine intentional direct constraints with `uv.lock`; a lockfile does not replace compatibility tests or vulnerability review.

## Python version management

uv downloads and manages interpreters itself — no system Python, no pyenv.

```bash
uv python list                 # available + installed
uv python install 3.13 3.14    # install specific versions
uv python pin 3.14             # writes .python-version for this project
uv python upgrade 3.14         # upgrade to the latest 3.14 patch
```

`.python-version` selects the interpreter for `uv run`; `requires-python` in `pyproject.toml` is the *constraint* the resolver enforces and what consumers see. Keep them consistent (pin a version that satisfies the constraint).

## `uv run` & the lockfile

`uv.lock` is a universal, cross-platform development lockfile. Commit it for applications and for library repositories when it defines reproducible development, CI, examples, or release tooling. Published library dependency metadata still comes from `pyproject.toml`; downstream consumers resolve their own graph.

```bash
uv lock                  # re-resolve and write uv.lock
uv lock --upgrade        # bump everything within constraints
uv lock --upgrade-package httpx
uv sync --locked         # verify lock freshness, then synchronize
uv run --locked app.py   # verify freshness; do not update the lock
uv run --frozen app.py   # trust the existing lock without freshness checking
uv export --no-dev --format requirements-txt --output-file requirements.txt  # only for an explicit consumer contract
```

In CI, prefer `--locked` when stale-lock detection matters. Use `--frozen` only when deliberately trusting an already-verified lock; it avoids updates but is not the same freshness check.

## Workspaces, editable & non-PyPI sources

A **workspace** is a monorepo of multiple packages sharing one lockfile and resolution — like Cargo workspaces.

```toml
# root pyproject.toml
[tool.uv.workspace]
members = ["packages/*"]

[tool.uv.sources]
my-shared = { workspace = true }            # depend on a sibling member
internal-lib = { git = "https://github.com/acme/internal-lib", tag = "v1.2.0" }
local-tool = { path = "../local-tool", editable = true }
```

`[tool.uv.sources]` overrides where a dependency comes from (workspace sibling, git ref, local path, alternate index) **for development only** — it is not published in your package metadata, so published wheels still resolve normally from PyPI. Members are editable-installed automatically; no manual `-e`.

## PEP 723 inline-script metadata

Single-file scripts declare their own dependencies and Python version in a comment block; `uv run` builds a throwaway environment on the fly. No project, no manual venv.

```python
# /// script
# requires-python = ">=3.13"
# dependencies = ["httpx", "rich"]
# ///
import httpx, rich
rich.print(httpx.get("https://example.com").status_code)
```

```bash
uv run script.py                 # auto-creates an ephemeral env from the metadata
uv add --script script.py httpx  # edit the inline block programmatically
```

This is the correct way to ship a self-contained utility — far better than a README telling someone to `pip install` things globally.

## Tools: `uvx` / `uv tool` (replaces pipx)

Run or install command-line tools in isolated environments. `uvx` is a one-shot runner; `uv tool install` makes a tool persistently available on `PATH`.

```bash
uvx ruff check .                       # run without installing (ephemeral, cached)
uvx ruff@0.15.18 check .               # pin a tool version for a one-off
uv tool install ruff                   # install persistently onto PATH
uv tool install "mkdocs-material" --with mkdocs-minify-plugin
uv tool list / upgrade / uninstall
```

Use `uvx` for ad-hoc/CI invocations and `uv tool install` for tools you reach for daily (ruff, ty/mypy, mkdocs). Never `pip install --user` a tool.

## Building & publishing

Build sdists + wheels with `uv build`; publish with `uv publish`. Current `uv init --package`/`--lib` uses **`uv_build`**; retain the version range generated by the installed uv release. Choose another standards-compliant backend when required packaging features are unsupported.

```toml
# uv_build (default, zero-config for src layout)
[build-system]
requires = ["uv_build>=0.12,<0.13"]
build-backend = "uv_build"

# hatchling (when you need plugins / dynamic version)
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"
```

```bash
uv build                       # -> dist/*.whl and dist/*.tar.gz
uv publish                     # uploads dist/* to PyPI
```

For PyPI, use **Trusted Publishing** (OIDC) from CI — no long-lived API token in secrets. Configure a publisher on PyPI for the repo/workflow, then in GitHub Actions:

```yaml
permissions:
  id-token: write              # required for OIDC
steps:
  - uses: astral-sh/setup-uv@v6
  - run: uv build
  - run: uv publish            # uses the OIDC token, no UV_PUBLISH_TOKEN needed
```

## ruff: lint + format

Ruff is both linter and formatter. The verified release was **0.16.8**; the **0.16.0** line substantially expanded the default rule set (from 708 to 968 rules). Pin it, select/ignore rules explicitly, and inspect diagnostics before upgrading; do not combine overlapping formatters or import sorters.

```bash
uvx ruff check . --fix         # lint + autofix
uvx ruff format .              # format (black-compatible)
uvx ruff check --select I --fix .   # import sorting only
```

A sane config — opinionated rule set, explicit target version:

```toml
[tool.ruff]
target-version = "py313"
line-length = 100
src = ["src", "tests"]

[tool.ruff.lint]
select = [
  "E", "F", "W",   # pyflakes + pycodestyle
  "I",             # isort
  "UP",            # pyupgrade
  "B",             # flake8-bugbear
  "SIM",           # flake8-simplify
  "C4",            # comprehensions
  "RUF",           # ruff-specific
  "ASYNC",         # async pitfalls
]
ignore = ["E501"]  # line length handled by the formatter

[tool.ruff.format]
docstring-code-format = true
```

Wire ruff into pre-commit and CI: `ruff check --output-format=github .` and `ruff format --check .` (fail, don't fix, in CI). ruff is lint+format only — type checking is a separate tool (mypy, or Astral's `ty` while it stabilizes).

## Migrating off pip / poetry / pipenv

House rule: migrate, don't coexist. Targets:

| From | Do instead |
|---|---|
| `requirements.txt` + pip | Import with `uv add -r requirements.txt`, verify the resolved graph, then retire the old file only when no deployment or consumer contract still requires it |
| `poetry` (`[tool.poetry]`) | Convert to standard `[project]` + `[dependency-groups]`; `uv sync`. Drop poetry-specific tables |
| `pipenv` (`Pipfile`) | `uv add` the deps, delete `Pipfile`/`Pipfile.lock` |
| `pyenv` | `uv python install` / `uv python pin` |
| `pipx` | `uv tool install` / `uvx` |
| `virtualenv` + manual activate | uv-managed `.venv` + `uv run` |
| `conda` | uv + PyPI wheels (or a system package for the rare non-Python native dep) |

After migration, generate the lock intentionally, then verify sync, lint, strict types, tests, build, and artifact smoke tests. Confirm old-tool invocations are gone from CI, Dockerfiles, scripts, and contributor docs.
