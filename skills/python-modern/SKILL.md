---
name: python-modern
description: Use when starting or migrating a Python service or CLI to uv - ruff, pydantic v2, PEP 695 typing, async httpx and asyncpg, structlog, FastAPI.
---

# Modern Python (uv, Pydantic v2, async stack)

Greenfield setup and migration: the stack to adopt, the idioms to write, and the traps to skip. For reviewing or extending an existing production Python codebase — its architecture, boundaries, gates, and error model — use the `python` skill instead and leave this one's stack choices alone.

No pip, poetry, pipenv, or rye. uv + ruff + pydantic v2 is the production stack.

## Scope

This skill decides **what to install and how to write it** on a new or migrating project. It does not re-teach general engineering: cancellation ownership, resource lifetime, trust-boundary design, and gate honesty live in `python`. Where the two overlap, the rules below are the stack-specific application of them.

## When to use

- Starting a new Python service or CLI
- Migrating an existing project to uv and modern type hints
- Writing an async API with FastAPI or Litestar
- Building a domain model with Pydantic v2 runtime validation
- Writing high-performance database access with asyncpg

## Core principles

- Use `uv` — pip, poetry, pipenv, and rye are out
- Use PEP 695 type aliases (`type UserId = str`) and generics
- Prefer `Protocol` over `abc.ABC`
- No `print()` in production — use `structlog`
- Money is an integer minor-unit amount **plus an explicit currency**; `float` is never acceptable. Use `Decimal` only for decimal rates or quantities, with rounding defined at the minor-unit boundary

## References

- `references/overview.md` — project setup, pyproject.toml, stack choices
- `references/patterns.md` — type hints, Pydantic v2, async patterns, structlog, FastAPI, exception handling, Protocol
- `references/examples.md` — code examples: models, httpx, TaskGroup, asyncpg, FastAPI endpoints, tests
- `references/sources-and-confidence.md` — primary sources, version verification, confidence levels
