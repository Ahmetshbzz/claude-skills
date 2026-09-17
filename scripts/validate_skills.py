# /// script
# requires-python = ">=3.12"
# dependencies = ["PyYAML==6.0.2"]
# ///

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Final

import yaml


DESCRIPTION_LIMIT: Final = 160
MINIMUM_EVAL_SCENARIOS: Final = 5
SKILL_NAME_PATTERN: Final = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
MARKDOWN_LINK_PATTERN: Final = re.compile(r"(?<!!)\[[^\]]*\]\(([^)]+)\)")
README_SKILL_PATTERN: Final = re.compile(
    r"^\|\s*`([a-z0-9]+(?:-[a-z0-9]+)*)`\s*\|\s*`/\1`\s*\|",
    re.MULTILINE,
)
INLINE_CODE_PATTERN: Final = re.compile(r"`+[^`\n]*`+")


@dataclass(frozen=True, order=True)
class ValidationIssue:
    path: str
    code: str
    message: str


def discover_skills(root: Path) -> list[Path]:
    skills: set[Path] = set()
    conventional_root = root / "skills"
    if conventional_root.is_dir():
        skills.update(
            path
            for path in conventional_root.iterdir()
            if path.is_dir() and (path / "SKILL.md").is_file()
        )
    skills.update(
        path
        for path in root.iterdir()
        if path.is_dir() and (path / "SKILL.md").is_file()
    )
    return sorted(skills, key=lambda path: path.name)


def relative_path(path: Path, root: Path) -> str:
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return path.as_posix()


def issue(root: Path, path: Path, code: str, message: str) -> ValidationIssue:
    return ValidationIssue(relative_path(path, root), code, message)


def parse_yaml_file(root: Path, path: Path, code: str) -> tuple[object | None, list[ValidationIssue]]:
    try:
        return yaml.safe_load(path.read_text(encoding="utf-8")), []
    except (OSError, UnicodeError, yaml.YAMLError) as error:
        return None, [issue(root, path, code, f"Could not parse YAML: {error}")]


def parse_frontmatter(root: Path, path: Path) -> tuple[dict[str, object] | None, list[ValidationIssue]]:
    try:
        content = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        return None, [issue(root, path, "skill.unreadable", f"Could not read skill: {error}")]

    lines = content.splitlines()
    if not lines or lines[0] != "---":
        return None, [issue(root, path, "frontmatter.missing", "SKILL.md must start with YAML frontmatter")]

    try:
        closing_index = lines.index("---", 1)
    except ValueError:
        return None, [issue(root, path, "frontmatter.invalid", "YAML frontmatter has no closing delimiter")]

    try:
        parsed = yaml.safe_load("\n".join(lines[1:closing_index]))
    except yaml.YAMLError as error:
        return None, [issue(root, path, "frontmatter.invalid", f"Could not parse frontmatter: {error}")]

    if not isinstance(parsed, dict):
        return None, [issue(root, path, "frontmatter.invalid", "Frontmatter must be a mapping")]
    return parsed, []


def validate_frontmatter(root: Path, skill_directory: Path) -> list[ValidationIssue]:
    skill_path = skill_directory / "SKILL.md"
    frontmatter, issues = parse_frontmatter(root, skill_path)
    if frontmatter is None:
        return issues

    allowed_keys = {"name", "description"}
    actual_keys = set(frontmatter)
    if actual_keys != allowed_keys:
        issues.append(
            issue(
                root,
                skill_path,
                "frontmatter.keys",
                f"Frontmatter keys must be exactly {sorted(allowed_keys)}; found {sorted(actual_keys)}",
            )
        )

    name = frontmatter.get("name")
    if not isinstance(name, str) or not SKILL_NAME_PATTERN.fullmatch(name):
        issues.append(issue(root, skill_path, "name.invalid", "Skill name must be lowercase kebab-case ASCII"))
    elif name != skill_directory.name:
        issues.append(
            issue(
                root,
                skill_path,
                "name.mismatch",
                f"Skill name {name!r} does not match directory {skill_directory.name!r}",
            )
        )

    description = frontmatter.get("description")
    if not isinstance(description, str) or not description.strip():
        issues.append(issue(root, skill_path, "description.invalid", "Description must be a non-empty string"))
    else:
        normalized = description.strip()
        if not normalized.startswith("Use when "):
            issues.append(
                issue(
                    root,
                    skill_path,
                    "description.trigger",
                    "Description must start with 'Use when ' and describe trigger conditions",
                )
            )
        if len(normalized) > DESCRIPTION_LIMIT:
            issues.append(
                issue(
                    root,
                    skill_path,
                    "description.length",
                    f"Description exceeds {DESCRIPTION_LIMIT} characters",
                )
            )
    return issues


def normalize_link_target(raw_target: str) -> str | None:
    target = raw_target.strip()
    if target.startswith("<") and ">" in target:
        target = target[1 : target.index(">")]
    else:
        target = target.split(maxsplit=1)[0]
    target = target.split("#", 1)[0]
    if not target or target.startswith(("#", "http://", "https://", "mailto:", "data:")):
        return None
    return target


def prose_without_fenced_code(content: str) -> str:
    prose: list[str] = []
    active_fence: str | None = None
    for line in content.splitlines():
        stripped = line.lstrip()
        if active_fence is None and stripped.startswith(("```", "~~~")):
            active_fence = stripped[:3]
            continue
        if active_fence is not None:
            if stripped.startswith(active_fence):
                active_fence = None
            continue
        prose.append(INLINE_CODE_PATTERN.sub("", line))
    return "\n".join(prose)


def validate_markdown_links(root: Path, skill_directory: Path) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []
    for markdown_path in sorted(skill_directory.rglob("*.md")):
        try:
            content = markdown_path.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as error:
            issues.append(issue(root, markdown_path, "markdown.unreadable", f"Could not read Markdown: {error}"))
            continue
        for match in MARKDOWN_LINK_PATTERN.finditer(prose_without_fenced_code(content)):
            target = normalize_link_target(match.group(1))
            if target is None:
                continue
            resolved = (markdown_path.parent / target).resolve()
            if not resolved.exists():
                issues.append(
                    issue(
                        root,
                        markdown_path,
                        "link.missing",
                        f"Local Markdown link does not exist: {target}",
                    )
                )
    return issues


def validate_sources(root: Path, skill_directory: Path) -> list[ValidationIssue]:
    path = skill_directory / "references" / "sources-and-confidence.md"
    if not path.is_file():
        return [issue(root, path, "sources.missing", "Skill requires references/sources-and-confidence.md")]
    try:
        content = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        return [issue(root, path, "sources.unreadable", f"Could not read source map: {error}")]
    if "http://" not in content and "https://" not in content:
        return [issue(root, path, "sources.empty", "Source map must contain at least one source URL")]
    return []


def validate_agent_metadata(root: Path, skill_directory: Path) -> list[ValidationIssue]:
    path = skill_directory / "agents" / "openai.yaml"
    if not path.is_file():
        return [issue(root, path, "agent.missing", "Skill requires agents/openai.yaml")]

    parsed, issues = parse_yaml_file(root, path, "agent.invalid")
    if issues:
        return issues
    if not isinstance(parsed, dict) or not isinstance(parsed.get("interface"), dict):
        return [issue(root, path, "agent.invalid", "Agent metadata must contain an interface mapping")]

    interface = parsed["interface"]
    required = ("display_name", "short_description", "default_prompt")
    missing = [key for key in required if not isinstance(interface.get(key), str) or not interface[key].strip()]
    if missing:
        issues.append(
            issue(
                root,
                path,
                "agent.invalid",
                f"Agent interface has missing or invalid fields: {', '.join(missing)}",
            )
        )
        return issues

    prompt = interface["default_prompt"]
    if f"${skill_directory.name}" not in prompt:
        issues.append(
            issue(
                root,
                path,
                "agent.prompt",
                f"Default prompt must invoke ${skill_directory.name}",
            )
        )
    return issues


def validate_evaluation_suite(root: Path, skill_directory: Path) -> list[ValidationIssue]:
    path = root / "evals" / skill_directory.name / "scenarios.yaml"
    if not path.is_file():
        return [issue(root, path, "eval.missing", "Skill requires evals/<skill>/scenarios.yaml")]

    parsed, issues = parse_yaml_file(root, path, "eval.invalid")
    if issues:
        return issues
    if not isinstance(parsed, dict):
        return [issue(root, path, "eval.invalid", "Evaluation suite must be a mapping")]

    if parsed.get("skill") != skill_directory.name:
        issues.append(
            issue(
                root,
                path,
                "eval.skill",
                f"Evaluation skill must equal {skill_directory.name!r}",
            )
        )
    version = parsed.get("version")
    if not isinstance(version, int) or isinstance(version, bool) or version < 1:
        issues.append(issue(root, path, "eval.version", "Evaluation version must be a positive integer"))

    scenarios = parsed.get("scenarios")
    if not isinstance(scenarios, list) or len(scenarios) < MINIMUM_EVAL_SCENARIOS:
        issues.append(
            issue(
                root,
                path,
                "eval.scenarios",
                f"Evaluation suite requires at least {MINIMUM_EVAL_SCENARIOS} scenarios",
            )
        )
        return issues

    seen_ids: set[str] = set()
    for index, scenario in enumerate(scenarios):
        location = f"scenario {index + 1}"
        if not isinstance(scenario, dict):
            issues.append(issue(root, path, "eval.scenario", f"{location} must be a mapping"))
            continue
        scenario_id = scenario.get("id")
        if not isinstance(scenario_id, str) or not SKILL_NAME_PATTERN.fullmatch(scenario_id):
            issues.append(issue(root, path, "eval.id", f"{location} id must be lowercase kebab-case"))
        elif scenario_id in seen_ids:
            issues.append(issue(root, path, "eval.id", f"Duplicate scenario id: {scenario_id}"))
        else:
            seen_ids.add(scenario_id)

        for key in ("class", "prompt"):
            if not isinstance(scenario.get(key), str) or not scenario[key].strip():
                issues.append(issue(root, path, "eval.scenario", f"{location} requires a non-empty {key}"))

        expected_trigger = scenario.get("expected_trigger")
        if expected_trigger is not None and not isinstance(expected_trigger, bool):
            issues.append(issue(root, path, "eval.scenario", f"{location} expected_trigger must be boolean"))

        criteria_present = False
        for key in ("must", "must_not"):
            criteria = scenario.get(key)
            if criteria is None:
                continue
            if not isinstance(criteria, list) or not criteria or not all(
                isinstance(value, str) and value.strip() for value in criteria
            ):
                issues.append(issue(root, path, "eval.scenario", f"{location} {key} must be non-empty strings"))
            else:
                criteria_present = True
        if not criteria_present:
            issues.append(issue(root, path, "eval.scenario", f"{location} requires must or must_not criteria"))
    return issues


def validate_readme(root: Path, skill_names: set[str]) -> list[ValidationIssue]:
    path = root / "README.md"
    if not path.is_file():
        return [issue(root, path, "readme.missing", "Repository requires README.md")]
    try:
        content = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        return [issue(root, path, "readme.unreadable", f"Could not read README: {error}")]
    documented = set(README_SKILL_PATTERN.findall(content))
    if documented == skill_names:
        return []
    missing = sorted(skill_names - documented)
    extra = sorted(documented - skill_names)
    return [
        issue(
            root,
            path,
            "readme.inventory",
            f"README inventory differs; missing={missing}, extra={extra}",
        )
    ]


def validate_catalog(root: Path) -> list[ValidationIssue]:
    root = root.resolve()
    skill_directories = discover_skills(root)
    issues: list[ValidationIssue] = []
    if not skill_directories:
        issues.append(issue(root, root, "catalog.empty", "No skill packages were found"))
        return issues

    for skill_directory in skill_directories:
        issues.extend(validate_frontmatter(root, skill_directory))
        issues.extend(validate_markdown_links(root, skill_directory))
        issues.extend(validate_sources(root, skill_directory))
        issues.extend(validate_agent_metadata(root, skill_directory))
        issues.extend(validate_evaluation_suite(root, skill_directory))
    issues.extend(validate_readme(root, {path.name for path in skill_directories}))
    return sorted(set(issues))


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Validate the enterprise skill catalog")
    parser.add_argument("root", nargs="?", type=Path, default=Path.cwd())
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(sys.argv[1:] if argv is None else argv)
    issues = validate_catalog(args.root)
    if issues:
        for validation_issue in issues:
            print(f"{validation_issue.path}: [{validation_issue.code}] {validation_issue.message}")
        print(f"Validation failed with {len(issues)} issue(s).", file=sys.stderr)
        return 1
    print("Skill catalog validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
