"""Planning/scaffold and ownership-guard regression checks.

These are not implemented scanner, AI or application security tests.
"""
from pathlib import Path
import json
import re
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]


class ScaffoldTests(unittest.TestCase):
    def test_required_guides_exist(self):
        paths = (
            "backend/core", "scanners", "scanners/web", "scanners/ad", "frontend",
            "frontend/ai", "frontend/reporting", "tests", "tests/core", "tests/web",
            "tests/ad", "tests/frontend", "tests/ai", "tests/reporting",
            "tests/integration", "tests/fixtures/web", "tests/fixtures/ad", "docs",
        )
        for path in paths:
            with self.subTest(path=path):
                self.assertTrue((ROOT / path / "README.md").is_file())
        self.assertTrue((ROOT / ".github/workflows/ci.yml").is_file())

    def test_root_guardrail_files_exist(self):
        for path in (
            "AGENTS.md", "ARCHITECTURE.md", "PLAN.md", "CLAUDE.md", "GEMINI.md",
            ".github/copilot-instructions.md", "docs/ownership.json",
            "tools/check_ownership.py", ".githooks/pre-commit",
            "tests/test_ownership.py",
        ):
            with self.subTest(path=path):
                self.assertTrue((ROOT / path).is_file(), path)

    def test_lane_guides_exist(self):
        for path in ("backend", "frontend", "scanners/web", "scanners/ad"):
            with self.subTest(path=path):
                self.assertTrue((ROOT / path / "AGENTS.md").is_file())

    def test_owner_lanes_documented(self):
        for path in ("backend", "backend/core"):
            with self.subTest(path=path):
                text = (ROOT / path / "README.md").read_text()
                self.assertIn("Owner: Youssef Ashraf", text)
                self.assertIn("youssef", text)
        for path in ("frontend", "frontend/ai", "frontend/reporting"):
            with self.subTest(path=path):
                text = (ROOT / path / "README.md").read_text()
                self.assertIn("no member owner", text.lower())
                self.assertNotIn("Owner: Ahmed Amr", text)
        self.assertIn(
            "Owners: Yahya Mohamed and Ahmed Amr",
            (ROOT / "scanners/web/README.md").read_text(),
        )
        self.assertIn(
            "Owners: Yahya Mohamed and NourEldin",
            (ROOT / "scanners/ad/README.md").read_text(),
        )

    def test_protected_paths_have_no_member_owner(self):
        for path in ROOT.rglob("*.md"):
            if ".git" in path.relative_to(ROOT).parts:
                continue
            with self.subTest(document=str(path)):
                self.assertNotIn("**Owner: Ahmed Amr.**", path.read_text())

    def test_three_components_and_reporting_location(self):
        for component in ("scanners", "frontend", "backend"):
            with self.subTest(component=component):
                self.assertTrue((ROOT / component / "README.md").is_file())
        self.assertFalse((ROOT / "backend" / "scanners").exists())
        self.assertFalse((ROOT / "backend" / "reporting").exists())
        self.assertTrue((ROOT / "frontend" / "reporting" / "README.md").is_file())

    def test_terminal_frontend_plan_documented(self):
        guide = (ROOT / "frontend" / "README.md").read_text()
        self.assertIn("# Terminal frontend", guide)
        for technology in ("Typer", "Rich", "prompt_toolkit", "HTTPX"):
            with self.subTest(technology=technology):
                self.assertIn(technology, guide)
        self.assertTrue((ROOT / "docs" / "terminal-interface.md").is_file())

    def test_canonical_project_spec_and_ai_approval_boundary(self):
        spec_path = ROOT / "docs" / "project-spec.json"
        self.assertTrue(spec_path.is_file(), "Canonical planning spec is missing")
        spec = json.loads(spec_path.read_text())
        self.assertEqual(spec["owners"]["backend"], ["Youssef Ashraf"])
        for part in ("frontend", "ai", "reporting"):
            self.assertEqual(spec["owners"][part], [], part)
        self.assertEqual(spec["owners"]["web"], ["Yahya Mohamed", "Ahmed Amr"])
        self.assertEqual(spec["owners"]["ad"], ["Yahya Mohamed", "NourEldin"])
        self.assertEqual(spec["interface"], "terminal")
        self.assertEqual(spec["ai"]["workflow"], ["propose", "validate", "approve", "execute"])
        self.assertEqual(spec["ai"]["policy_owner"], "Youssef Ashraf")
        self.assertIsNone(spec["ai"]["owner"])
        self.assertEqual(spec["ai"]["reviewer"], "OPEN")
        self.assertFalse(spec["ai"]["arbitrary_shell"])
        self.assertFalse(spec["ai"]["invent_findings"])
        self.assertTrue(spec["ai"]["manual_fallback"])
        self.assertIn("frontend", spec["protected_no_member_owner"])
        self.assertIn("approval", (ROOT / "docs" / "ai-automation.md").read_text().lower())

    def test_pointer_documents_link_canonical_files(self):
        self.assertIn("ARCHITECTURE.md", (ROOT / "docs/architecture.md").read_text())
        self.assertIn("PLAN.md", (ROOT / "docs/team-plan.md").read_text())
        self.assertIn("AGENTS.md", (ROOT / "CLAUDE.md").read_text())
        self.assertIn("AGENTS.md", (ROOT / "GEMINI.md").read_text())

    def test_ownership_map_covers_members_and_lanes(self):
        rules = json.loads((ROOT / "docs/ownership.json").read_text())
        self.assertEqual(
            set(rules["members"]), {"youssef", "ahmed", "yahya", "noureldin"}
        )
        self.assertEqual(rules["paths"]["backend/"], ["youssef"])
        self.assertEqual(rules["paths"]["scanners/ad/"], ["yahya", "noureldin"])
        self.assertEqual(rules["paths"]["scanners/web/adapters/nuclei.py"], ["ahmed"])
        self.assertEqual(rules["paths"]["scanners/web/adapters/zap.py"], ["yahya"])
        self.assertEqual(rules["paths"]["docs/coverage.md"], ["yahya", "noureldin"])

    def test_current_guides_do_not_restore_superseded_paths(self):
        for document in ROOT.rglob("*.md"):
            if ".git" in document.relative_to(ROOT).parts:
                continue
            text = document.read_text()
            with self.subTest(document=str(document)):
                self.assertNotIn("backend/scanners/", text)
                self.assertNotIn("backend/reporting/", text)
                self.assertNotIn("**Joint owners: Youssef Ashraf and Ahmed Amr.**", text)

    def test_local_markdown_links_resolve(self):
        for document in ROOT.rglob("*.md"):
            if ".git" in document.relative_to(ROOT).parts:
                continue
            for target in re.findall(r"\[[^\]]+\]\(([^)]+)\)", document.read_text()):
                if "://" in target or target.startswith("#"):
                    continue
                with self.subTest(document=str(document), target=target):
                    self.assertTrue((document.parent / target.split("#", 1)[0]).exists())

    def test_hook_uses_posix_sh_and_checker(self):
        hook = (ROOT / ".githooks" / "pre-commit").read_text()
        self.assertTrue(hook.startswith("#!/bin/sh"))
        self.assertIn("tools/check_ownership.py", hook)
        self.assertIn("python3", hook)
        self.assertNotIn("\r\n", hook)

    def test_sensitive_and_runtime_paths_ignored(self):
        for path in (".env", ".env.local", "credentials/test.json", "secrets/key.txt",
                     "evidence/raw.json", "reports/private.pdf", "frontend/__pycache__/a.pyc",
                     "backend/__pycache__/a.pyc", "opencode.json", "CLAUDE.local.md"):
            result = subprocess.run(
                ["git", "check-ignore", "--no-index", "-q", path], cwd=ROOT, check=False,
            )
            with self.subTest(path=path):
                self.assertEqual(result.returncode, 0)
        result = subprocess.run(
            ["git", "check-ignore", "--no-index", "-q", ".env.example"], cwd=ROOT, check=False,
        )
        self.assertEqual(result.returncode, 1)


if __name__ == "__main__":
    unittest.main()
