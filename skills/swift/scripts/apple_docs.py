#!/usr/bin/env python3
"""Locate the installed apple-docs CLI and hand off to it.

This shim exists so the skill can call documentation search without vendoring a
second copy of the bridge protocol. The implementation lives in the
`apple-docs-mcp` project; this file only finds it and forwards arguments.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys

FALLBACK_PROJECT_DIR = os.path.expanduser("~/Desktop/tools/apple-docs-mcp")


def _installed_cli() -> str | None:
    return shutil.which("apple-docs")


def _report_missing() -> int:
    print(
        "apple-docs CLI not found on PATH.\n"
        "\n"
        "Install it once:\n"
        f"  uv tool install --editable {FALLBACK_PROJECT_DIR}\n"
        "\n"
        "Or run it without installing:\n"
        f"  uv run --project {FALLBACK_PROJECT_DIR} apple-docs <args>\n",
        file=sys.stderr,
    )
    return 127


def _run_with_uv(args: list[str]) -> int:
    uv = shutil.which("uv")
    if uv is None or not os.path.isdir(FALLBACK_PROJECT_DIR):
        return _report_missing()
    completed = subprocess.run(
        [uv, "run", "--quiet", "--project", FALLBACK_PROJECT_DIR, "apple-docs", *args],
        check=False,
    )
    return completed.returncode


def main(argv: list[str]) -> int:
    cli = _installed_cli()
    if cli is not None:
        return subprocess.run([cli, *argv], check=False).returncode
    return _run_with_uv(argv)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))