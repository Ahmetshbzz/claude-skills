from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from scripts.validate_skills import ValidationIssue, discover_skills, validate_catalog


VALID_SKILL = """---
name: alpha
description: Use when an alpha task needs production guidance.
---

# Alpha

Read [the reference](references/sources-and-confidence.md).
"""

VALID_AGENT = """interface:
  display_name: Alpha
  short_description: Production alpha guidance
  default_prompt: Use $alpha to complete an alpha task.
"""

VALID_SOURCES = """# Sources and confidence

- Primary source: https://example.com/alpha
"""

VALID_EVAL = """skill: alpha
version: 1
scenarios:
  - {id: trigger, class: retrieval, prompt: Use alpha, expected_trigger: true, must: [load alpha]}
  - {id: boundary, class: boundary, prompt: Avoid alpha, expected_trigger: false, must_not: [load alpha]}
  - {id: application, class: application, prompt: Apply alpha, must: [verify output]}
  - {id: security, class: security, prompt: Secure alpha, must: [fail closed]}
  - {id: evidence, class: evidence, prompt: Prove alpha, must: [report evidence]}
"""


class CatalogFixture:
    def __init__(self) -> None:
        self._temporary_directory = tempfile.TemporaryDirectory()
        self.root = Path(self._temporary_directory.name)

    def close(self) -> None:
        self._temporary_directory.cleanup()

    def add_skill(
        self,
        name: str = "alpha",
        *,
        skill: str = VALID_SKILL,
        agent: str | None = VALID_AGENT,
        sources: str | None = VALID_SOURCES,
        evaluation: str | None = VALID_EVAL,
    ) -> Path:
        directory = self.root / "skills" / name
        (directory / "references").mkdir(parents=True)
        (directory / "SKILL.md").write_text(skill, encoding="utf-8")
        if agent is not None:
            (directory / "agents").mkdir()
            (directory / "agents" / "openai.yaml").write_text(agent, encoding="utf-8")
        if sources is not None:
            (directory / "references" / "sources-and-confidence.md").write_text(
                sources,
                encoding="utf-8",
            )
        if evaluation is not None:
            evaluation_directory = self.root / "evals" / name
            evaluation_directory.mkdir(parents=True)
            (evaluation_directory / "scenarios.yaml").write_text(evaluation, encoding="utf-8")
        return directory

    def add_readme(self, skills: tuple[str, ...] = ("alpha",)) -> None:
        rows = "\n".join(f"| `{name}` | `/{name}` | Test skill. |" for name in skills)
        self.root.joinpath("README.md").write_text(
            "# Skills\n\n| Skill | Command | Purpose |\n|---|---|---|\n" + rows + "\n",
            encoding="utf-8",
        )


def codes(issues: list[ValidationIssue]) -> set[str]:
    return {issue.code for issue in issues}


class ValidateCatalogTests(unittest.TestCase):
    def setUp(self) -> None:
        self.fixture = CatalogFixture()

    def tearDown(self) -> None:
        self.fixture.close()

    def test_valid_catalog_has_no_issues(self) -> None:
        self.fixture.add_skill()
        self.fixture.add_readme()

        self.assertEqual(validate_catalog(self.fixture.root), [])

    def test_repository_catalog_includes_zustand(self) -> None:
        repository_root = Path(__file__).resolve().parents[1]

        self.assertIn("zustand", {path.name for path in discover_skills(repository_root)})

    def test_reports_invalid_frontmatter(self) -> None:
        self.fixture.add_skill(skill="---\nname: alpha\ndescription: broken: yaml\n---\n")
        self.fixture.add_readme()

        self.assertIn("frontmatter.invalid", codes(validate_catalog(self.fixture.root)))

    def test_reports_directory_name_mismatch(self) -> None:
        self.fixture.add_skill(name="beta")
        self.fixture.add_readme(("beta",))

        self.assertIn("name.mismatch", codes(validate_catalog(self.fixture.root)))

    def test_reports_non_trigger_description(self) -> None:
        self.fixture.add_skill(
            skill=VALID_SKILL.replace(
                "Use when an alpha task needs production guidance.",
                "Senior production alpha guidance.",
            )
        )
        self.fixture.add_readme()

        self.assertIn("description.trigger", codes(validate_catalog(self.fixture.root)))

    def test_reports_description_that_exceeds_context_budget(self) -> None:
        self.fixture.add_skill(
            skill=VALID_SKILL.replace(
                "Use when an alpha task needs production guidance.",
                "Use when " + "a" * 180,
            )
        )
        self.fixture.add_readme()

        self.assertIn("description.length", codes(validate_catalog(self.fixture.root)))

    def test_reports_missing_local_markdown_link(self) -> None:
        self.fixture.add_skill(
            skill=VALID_SKILL.replace(
                "references/sources-and-confidence.md",
                "references/missing.md",
            )
        )
        self.fixture.add_readme()

        self.assertIn("link.missing", codes(validate_catalog(self.fixture.root)))

    def test_ignores_link_like_syntax_inside_fenced_code(self) -> None:
        self.fixture.add_skill(
            skill=VALID_SKILL
            + "\n```python\ndef first[T](xs: list[T]) -> T | None:\n    return xs[0] if xs else None\n```\n"
        )
        self.fixture.add_readme()

        self.assertNotIn("link.missing", codes(validate_catalog(self.fixture.root)))

    def test_ignores_link_like_syntax_inside_inline_code(self) -> None:
        self.fixture.add_skill(
            skill=VALID_SKILL + "\nUse `errors.AsType[E error](err)` for typed matching.\n"
        )
        self.fixture.add_readme()

        self.assertNotIn("link.missing", codes(validate_catalog(self.fixture.root)))

    def test_reports_missing_sources_and_agent_metadata(self) -> None:
        self.fixture.add_skill(agent=None, sources=None)
        self.fixture.add_readme()

        issue_codes = codes(validate_catalog(self.fixture.root))
        self.assertIn("sources.missing", issue_codes)
        self.assertIn("agent.missing", issue_codes)

    def test_reports_invalid_agent_metadata(self) -> None:
        self.fixture.add_skill(agent="interface:\n  display_name: Alpha\n")
        self.fixture.add_readme()

        self.assertIn("agent.invalid", codes(validate_catalog(self.fixture.root)))

    def test_reports_readme_inventory_drift(self) -> None:
        self.fixture.add_skill()
        self.fixture.add_readme(("alpha", "ghost"))

        self.assertIn("readme.inventory", codes(validate_catalog(self.fixture.root)))

    def test_reports_missing_evaluation_suite(self) -> None:
        self.fixture.add_skill(evaluation=None)
        self.fixture.add_readme()

        self.assertIn("eval.missing", codes(validate_catalog(self.fixture.root)))

    def test_reports_invalid_evaluation_suite(self) -> None:
        self.fixture.add_skill(evaluation="skill: wrong\nversion: 1\nscenarios: []\n")
        self.fixture.add_readme()

        issue_codes = codes(validate_catalog(self.fixture.root))
        self.assertIn("eval.skill", issue_codes)
        self.assertIn("eval.scenarios", issue_codes)


if __name__ == "__main__":
    unittest.main()
