from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from scripts.link_skills import default_destinations, link_catalog


class LinkSkillsTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary_directory.name)
        self.source = self.root / "source"
        self.source.mkdir()
        for name in ("alpha", "beta"):
            directory = self.source / name
            directory.mkdir()
            (directory / "SKILL.md").touch()
        self.destinations = (self.root / "claude", self.root / "codex")

    def tearDown(self) -> None:
        self.temporary_directory.cleanup()

    def test_apply_creates_both_catalogs_and_check_passes(self) -> None:
        self.assertEqual(link_catalog(self.source, self.destinations, apply=True), [])
        self.assertEqual(link_catalog(self.source, self.destinations, apply=False), [])
        for destination in self.destinations:
            self.assertEqual((destination / "alpha").resolve(), (self.source / "alpha").resolve())
            self.assertEqual((destination / "beta").resolve(), (self.source / "beta").resolve())

    def test_default_destinations_cover_claude_codex_and_command_code(self) -> None:
        home = self.root / "home"

        self.assertEqual(
            default_destinations(home),
            (
                home / ".claude/skills",
                home / ".codex/skills",
                home / ".agents/skills",
            ),
        )

    def test_check_reports_missing_links_without_mutation(self) -> None:
        issues = link_catalog(self.source, self.destinations, apply=False)

        self.assertEqual(len(issues), 4)
        self.assertFalse(self.destinations[0].exists())

    def test_apply_repairs_wrong_symlink(self) -> None:
        wrong = self.root / "wrong"
        wrong.mkdir()
        self.destinations[0].mkdir()
        (self.destinations[0] / "alpha").symlink_to(wrong, target_is_directory=True)

        self.assertEqual(link_catalog(self.source, self.destinations, apply=True), [])
        self.assertEqual((self.destinations[0] / "alpha").resolve(), (self.source / "alpha").resolve())

    def test_apply_refuses_to_replace_real_directory(self) -> None:
        self.destinations[0].mkdir()
        (self.destinations[0] / "alpha").mkdir()

        issues = link_catalog(self.source, self.destinations, apply=True)

        self.assertTrue(any("not a symlink" in value for value in issues))
        self.assertTrue((self.destinations[0] / "alpha").is_dir())


if __name__ == "__main__":
    unittest.main()
