# Sources and confidence

Last primary-source review: 2026-08-27. Verify supported Python minors, uv version, native dependencies, free-threaded compatibility, and deployment ABI on the target.

## Primary sources

- [Python 3.14.7](https://www.python.org/downloads/release/python-3147/) — current 3.14 patch at review time.
- [Python 3.14 documentation](https://docs.python.org/3.14/) — language and standard library.
- [PEP 779](https://peps.python.org/pep-0779/) — free-threaded Python support criteria and status.
- [PEP 734](https://peps.python.org/pep-0734/) — subinterpreter APIs and semantics.
- [uv project layout](https://docs.astral.sh/uv/concepts/projects/layout/) — project, lock, and environment behavior.
- [uv installation](https://docs.astral.sh/uv/getting-started/installation/) — current installation channels; pin explicitly in CI.
- [Ruff](https://docs.astral.sh/ruff/) — formatter/linter behavior.
- [Python Packaging User Guide](https://packaging.python.org/) — build, publish, wheel, and supply-chain guidance.
- [pytest](https://docs.pytest.org/) and [Hypothesis](https://hypothesis.readthedocs.io/) — test framework and property testing.

## Confidence

- High: standard-library behavior on the exact Python patch and target ABI.
- Medium: third-party library behavior from current docs but not tested against the lockfile.
- Low: performance, free-threaded speedup/overhead, or replacement-tool equivalence without a representative target benchmark.
- Reverify for every Python patch/minor, uv/toolchain update, native wheel, libc/architecture, and free-threaded deployment.
