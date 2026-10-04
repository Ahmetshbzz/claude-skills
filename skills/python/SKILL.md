---
name: python
description: Use when building or reviewing production Python applications, services, libraries, CLIs, or jobs.
---

# Python — Senior Production Playbook

Build the smallest coherent production solution: correct at trust boundaries, explicit about failure and ownership, observable, maintainable, and verified. Do not impose a favorite library or architecture on an existing project. Inspect its Python floor, lockfile, framework, type checker, test strategy, deployment target, and local instructions before changing code.

Open only the relevant file in `references/`; each contains detailed patterns and version notes. Verify unstable claims against official Python, PEP, Astral, and library documentation. Never report a gate as green without running it.

**Scope.** This skill reviews and extends an existing Python codebase on its own terms: its Python floor, lockfile, framework, type checker, and architecture. Adopting a new stack — including uv itself — is a greenfield or migration decision that belongs to `python-modern`; do not impose its library choices here. Where both mention a topic, the rules below are authoritative for review work.

## Execution workflow

1. **Establish constraints.** Read `pyproject.toml`, `.python-version`, `uv.lock`, CI, container/deploy files, and nearby tests. Identify the supported Python range and whether the artifact is an application, library, CLI, or job.
2. **Choose the boundary and failure model.** Identify untrusted inputs, domain invariants, cancellation/deadline ownership, resource lifetimes, retry/idempotency requirements, and public compatibility.
3. **Implement narrowly.** Follow the existing architecture. Prefer stdlib and current dependencies; add a dependency only when its operational and maintenance cost is justified.
4. **Test behavior, not implementation.** Add focused success, failure, boundary, cancellation, and regression tests. Use property or integration tests where examples or mocks would miss important behavior.
5. **Run proportionate gates.** Start targeted, then run the repository's full commands. Typical uv project:

   ```bash
   uv sync --locked
   uv run ruff check .
   uv run ruff format --check .
   uv run pyright                 # or the repository's strict mypy command
   uv run pytest
   ```

   Do not rewrite the lockfile during verification. For a library, also build and smoke-test both wheel and sdist when packaging changed.
6. **Report evidence.** List commands and results, plus anything skipped or environment-blocked. A build alone does not prove runtime behavior.

## Baseline

- At the 2026-08-27 source review, **Python 3.14.7** was current in the 3.14 feature series. Re-check patch releases and respect the project's supported floor and ABI matrix.
- Use **uv** as this skill's project, environment, lock, tool, build, publish, and Python-version manager. In an existing non-uv project, preserve its workflow unless migration is in scope.
- Use **Ruff** for lint and format, with an explicit rule policy. Ruff 0.16 changed its default rule set substantially; pin and review upgrades.
- Use strict **pyright** or **mypy** as the CI authority. `ty` remains pre-1.0; use it only at the confidence level supported by the current project and verified feature coverage.
- Use Pydantic v2 or msgspec at schema boundaries when they fit; do not force a validation framework onto every internal value.

## Non-negotiable engineering rules

1. **Treat external data as untrusted.** Parse and validate HTTP/event payloads, env/config, files, subprocess output, and dynamically typed third-party responses once at the boundary. An annotation or `cast()` is not runtime validation. Apply size/depth limits before expensive parsing.
2. **Keep `Any` isolated.** Prefer `object` plus narrowing, generics, `Protocol`, precise stubs, or schema parsing. Permit `Any` only at a genuine interop seam, document why, and prevent it from spreading.
3. **Model real states.** Use validated constructors, frozen/slotted dataclasses for internal value objects, discriminated unions for variants, and `assert_never` for exhaustiveness where the checker supports it. Avoid boolean-flag state machines and raw known-shape dictionaries.
4. **Use structured concurrency.** Give every task an owner; propagate cancellation; bound both active work and queued work. Prefer `TaskGroup` for sibling lifetimes, but use `gather` when its ordered-result or exception-collection semantics are intentional.
5. **Make resources deterministic.** Use `with`/`async with`, explicit shutdown, and bounded cleanup. Do not leak clients, cursors, subprocesses, tasks, or executors.
6. **Design errors at layer boundaries.** Preserve causes with `raise ... from`; translate exceptions once into stable public errors. Never swallow broad exceptions. Avoid retries unless the operation is safe to retry and backoff, jitter, deadline, and attempt limits are defined.
7. **Use correct primitives.** Use timezone-aware UTC datetimes, `Decimal` or integer minor units for money, `secrets` for security tokens, parameterized SQL, and `pathlib`. `print` is valid CLI output; use structured logging for diagnostics and services.
8. **Keep APIs intentional.** Preserve backwards compatibility unless a breaking change is requested. Type and test the public surface; write docstrings for public contracts and non-obvious behavior, not narration.
9. **Measure performance.** Profile before optimizing. Benchmark representative data and include warmup, allocation/memory behavior, and concurrency limits. Free-threading and subinterpreters are deployment choices, not automatic speedups.
10. **Secure delivery.** Pin reproducible inputs, keep secrets out of code/logs/artifacts, scan dependencies where the project supports it, build artifacts in CI, and smoke-test the artifact that will ship.

## Reference map

- **`language-and-toolchain.md`** — supported Python selection, uv projects/locks/workspaces/scripts/build/publish, Ruff configuration and upgrades, packaging and CI reproducibility.
- **`type-system-and-checking.md`** — modern generics, Protocols, TypedDict, overloads, narrowing, deferred annotations, strict checker policy, contained escape hatches.
- **`data-modeling-and-validation.md`** — trust-boundary design, dataclass/Pydantic/msgspec selection, strict models, settings, serialization, schema evolution.
- **`async-and-concurrency.md`** — TaskGroup/cancellation/timeouts, bounded pipelines, executors, AnyIO, free-threading, subinterpreters, async cleanup.
- **`testing-and-quality.md`** — pytest architecture, property/integration/async tests, coverage, deterministic CI, artifact smoke tests, honest reporting.
- **`idioms-and-stdlib.md`** — packages, exceptions, context managers, data carriers, time/money/secrets, logging, modern stdlib, common traps.

**Greenfield and migration.** For a new project or a move to uv, ruff, and Pydantic v2 from scratch, use the `python-modern` skill; the baseline above still applies, but it also selects the stack and shows the setup. The two overlap on uv, ruff, and Pydantic; this file is the review authority, `python-modern` is the adoption path.

## Stop conditions

Stop and surface the decision when the task requires a public breaking change, data migration, new production dependency, concurrency-model change, or security/availability trade-off not authorized by the user. Otherwise, make reasonable local assumptions, implement, and verify.
