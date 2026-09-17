from __future__ import annotations

import argparse
import sys
from pathlib import Path


def discover_skill_directories(source: Path) -> list[Path]:
    source = source.resolve()
    candidates: set[Path] = set()
    conventional = source / "skills"
    if conventional.is_dir():
        candidates.update(path for path in conventional.iterdir() if (path / "SKILL.md").is_file())
        candidates.update(path for path in source.iterdir() if (path / "SKILL.md").is_file())
    else:
        candidates.update(path for path in source.iterdir() if (path / "SKILL.md").is_file())
    return sorted(candidates, key=lambda path: path.name)


def default_destinations(home: Path) -> tuple[Path, ...]:
    return (
        home / ".claude/skills",
        home / ".codex/skills",
        home / ".agents/skills",
    )


def link_catalog(source: Path, destinations: tuple[Path, ...], *, apply: bool) -> list[str]:
    skills = discover_skill_directories(source)
    if not skills:
        return [f"No skill packages found under {source.resolve()}"]

    issues: list[str] = []
    for destination in destinations:
        if apply:
            destination.mkdir(parents=True, exist_ok=True)
        elif not destination.is_dir():
            issues.extend(f"Missing link: {destination / skill.name}" for skill in skills)
            continue

        for skill in skills:
            link = destination / skill.name
            expected = skill.resolve()
            if link.is_symlink():
                try:
                    actual = link.resolve(strict=True)
                except OSError:
                    actual = None
                if actual == expected:
                    continue
                if not apply:
                    issues.append(f"Wrong or broken link: {link} -> {actual}; expected {expected}")
                    continue
                link.unlink()
                link.symlink_to(expected, target_is_directory=True)
                continue

            if link.exists():
                issues.append(f"Refusing to replace path that is not a symlink: {link}")
                continue
            if not apply:
                issues.append(f"Missing link: {link}")
                continue
            link.symlink_to(expected, target_is_directory=True)
    return issues


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Link the personal skill catalog into Claude Code, Codex, and Command Code"
    )
    parser.add_argument("--source", type=Path, default=Path.cwd(), help="Repository root or flat skill directory")
    parser.add_argument("--apply", action="store_true", help="Create or repair missing/wrong symlinks")
    parser.add_argument(
        "--destination",
        action="append",
        type=Path,
        dest="destinations",
        help="Override a destination; repeat for multiple CLIs",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(sys.argv[1:] if argv is None else argv)
    destinations = tuple(args.destinations or default_destinations(Path.home()))
    issues = link_catalog(args.source, destinations, apply=args.apply)
    if issues:
        for value in issues:
            print(value)
        return 1
    mode = "linked" if args.apply else "verified"
    print(f"Skill catalog {mode} for {len(destinations)} destination(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
