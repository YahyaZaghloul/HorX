"""Tests for the HorX ownership guard.

Each test builds a throwaway Git repository, commits the rules as ``HEAD`` and
runs the real checker as a subprocess-equivalent call. Nothing here touches the
working repository's index or working tree.
"""
from __future__ import annotations

import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHECKER = ROOT / "tools" / "check_ownership.py"


def _load_checker():
    spec = importlib.util.spec_from_file_location("horx_check_ownership", CHECKER)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


CHECK = _load_checker()

RULES = {
    "version": 1,
    "members": {
        "youssef": "Youssef Ashraf",
        "ahmed": "Ahmed Amr",
        "yahya": "Yahya Mohamed",
        "noureldin": "NourEldin",
    },
    "paths": {
        "backend/": ["youssef"],
        "tests/core/": ["youssef"],
        "scanners/web/": ["yahya", "ahmed"],
        "scanners/web/adapters/nuclei.py": ["ahmed"],
        "scanners/web/adapters/zap.py": ["yahya"],
        "scanners/ad/": ["yahya", "noureldin"],
        "tests/integration/": ["youssef", "ahmed", "yahya", "noureldin"],
        "docs/coverage.md": ["yahya", "noureldin"],
    },
    "protected": [
        "AGENTS.md",
        "docs/",
        ".github/",
        ".githooks/",
        "tools/",
        "tests/test_*.py",
    ],
    "protected_exceptions": ["docs/coverage.md"],
    "blocked": [".env", ".env.*", "*.pem", "credentials/", "secrets/", "backend/reporting/"],
    "blocked_exceptions": [".env.example"],
}

ALL = "youssef,ahmed,yahya,noureldin"


class TempRepo:
    def __init__(self, rules=None):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.email", "test@horx.invalid")
        self.git("config", "user.name", "HorX Test")
        self.git("config", "commit.gpgsign", "false")
        self.git("config", "core.hooksPath", ".git/no-hooks")
        self.write("docs/ownership.json", json.dumps(rules or RULES, indent=2))
        self.commit("base")

    def cleanup(self):
        self._tmp.cleanup()

    def run(self, *args, check=True):
        proc = subprocess.run(
            ["git", *args], cwd=self.root, capture_output=True, text=True
        )
        if check and proc.returncode != 0:
            raise AssertionError(
                "git %s failed:\n%s\n%s"
                % (" ".join(args), proc.stdout.strip(), proc.stderr.strip())
            )
        return proc

    def git(self, *args, check=True):
        return self.run(*args, check=check)

    def write(self, rel, text="x\n"):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def commit(self, message):
        self.git("add", "-A")
        self.git("commit", "-q", "-m", message)

    def check_raw(self, args, override=None, member_env=None):
        stdout, stderr = io.StringIO(), io.StringIO()
        keys = ("HORX_OWNERSHIP_OVERRIDE", "HORX_MEMBER")
        saved = {key: os.environ.get(key) for key in keys}
        for key in keys:
            os.environ.pop(key, None)
        if override is not None:
            os.environ["HORX_OWNERSHIP_OVERRIDE"] = override
        if member_env is not None:
            os.environ["HORX_MEMBER"] = member_env
        try:
            with redirect_stdout(stdout), redirect_stderr(stderr):
                code = CHECK.main(["--repo", str(self.root), *args])
        finally:
            for key, value in saved.items():
                if value is None:
                    os.environ.pop(key, None)
                else:
                    os.environ[key] = value
        return code, stdout.getvalue(), stderr.getvalue()

    def check(self, member="youssef", *args, override=None):
        return self.check_raw(["--member", member, *args], override=override)


class OwnershipCheckTests(unittest.TestCase):
    def make_repo(self, rules=None):
        repo = TempRepo(rules)
        self.addCleanup(repo.cleanup)
        return repo

    def test_own_and_shared_lanes_allowed(self):
        repo = self.make_repo()
        repo.write("backend/app.py")
        code, out, _ = repo.check("youssef")
        self.assertEqual(code, 0, out)
        self.assertIn("own", out)
        repo.commit("backend work")

        repo.write("scanners/web/engine.py")
        code, out, _ = repo.check("yahya")
        self.assertEqual(code, 0, out)
        self.assertIn("shared", out)
        code, out, _ = repo.check("ahmed")
        self.assertEqual(code, 0, out)

    def test_other_lane_is_blocked(self):
        repo = self.make_repo()
        repo.write("scanners/ad/collector.py")
        code, out, _ = repo.check("youssef")
        self.assertEqual(code, 1, out)
        self.assertIn("BLOCKED", out)
        code, _, _ = repo.check("noureldin")
        self.assertEqual(code, 0)

    def test_protected_and_unlisted_paths(self):
        repo = self.make_repo()
        for path in ("README.md", "AGENTS.md", "random/notes.txt"):
            repo.write(path)
            with self.subTest(path=path):
                code, out, _ = repo.check("youssef")
                self.assertEqual(code, 1, out)
                self.assertIn("PROTECTED", out)

    def test_sensitive_paths_cannot_be_overridden(self):
        repo = self.make_repo()
        repo.write(".env", "TOKEN=secret\n")
        code, _, _ = repo.check("youssef", override=ALL + ":agreed")
        self.assertEqual(code, 1)

        repo.write("certs/server.pem")
        code, out, _ = repo.check("youssef")
        self.assertEqual(code, 1, out)

    def test_staged_unstaged_and_untracked_are_collected(self):
        repo = self.make_repo()
        repo.write("backend/a.py", "one\n")
        repo.commit("add a")
        repo.write("backend/a.py", "two\n")
        repo.write("backend/b.py")
        repo.git("add", "backend/b.py")
        repo.write("backend/c.py")

        code, out, _ = repo.check("youssef")
        self.assertEqual(code, 0, out)
        for label in ("unstaged", "staged", "untracked"):
            with self.subTest(label=label):
                self.assertIn(label, out)

    def test_rename_checks_both_sides(self):
        repo = self.make_repo()
        repo.write("backend/a.py")
        repo.commit("add a")
        repo.git("mv", "backend/a.py", "backend/b.py")
        code, out, _ = repo.check("youssef")
        self.assertEqual(code, 0, out)

        repo = self.make_repo()
        repo.write("backend/a.py")
        repo.commit("add a")
        (repo.root / "scanners" / "ad").mkdir(parents=True)
        repo.git("mv", "backend/a.py", "scanners/ad/b.py")
        code, out, _ = repo.check("youssef")
        self.assertEqual(code, 1, out)
        self.assertIn("renamed-to", out)

    def test_rules_are_read_from_head_not_the_index(self):
        repo = self.make_repo()
        repo.write("scanners/ad/x.py")
        self_granting = json.loads(json.dumps(RULES))
        self_granting["paths"]["scanners/ad/"] = ["youssef"]
        self_granting["protected"] = ["AGENTS.md"]
        repo.write("docs/ownership.json", json.dumps(self_granting, indent=2))
        repo.git("add", "docs/ownership.json")

        code, out, _ = repo.check("youssef")
        self.assertEqual(code, 1, out)
        self.assertIn("docs/ownership.json", out)
        self.assertIn("PROTECTED", out)

    def test_clean_incoming_merge_change_allowed(self):
        repo = self.make_repo()
        repo.write("backend/base.txt")
        repo.commit("add base")
        repo.git("switch", "-q", "-c", "feature")
        repo.write("scanners/ad/clean.txt")
        repo.commit("incoming")
        repo.git("switch", "-q", "main")
        repo.write("backend/main.txt")
        repo.commit("main work")
        repo.git("merge", "--no-commit", "--no-ff", "feature")
        self.assertTrue((repo.root / ".git" / "MERGE_HEAD").is_file())

        code, out, _ = repo.check("youssef")
        self.assertEqual(code, 0, out)
        self.assertIn("incoming-clean", out)

    def test_discarded_incoming_change_is_denied(self):
        repo = self.make_repo()
        repo.write("backend/f.txt", "base\n")
        repo.commit("add f")
        repo.git("switch", "-q", "-c", "feature")
        repo.write("backend/f.txt", "incoming\n")
        repo.commit("incoming")
        repo.git("switch", "-q", "main")
        repo.write("backend/f.txt", "head\n")
        repo.commit("main")
        conflict = repo.git("merge", "--no-commit", "feature", check=False)
        self.assertNotEqual(conflict.returncode, 0)
        repo.write("backend/f.txt", "head\n")
        repo.git("add", "backend/f.txt")

        code, out, _ = repo.check("youssef")
        self.assertEqual(code, 1, out)
        self.assertIn("DISCARDED INCOMING", out)

    def test_unresolved_conflict_is_a_usage_error(self):
        repo = self.make_repo()
        repo.write("backend/f.txt", "base\n")
        repo.commit("add f")
        repo.git("switch", "-q", "-c", "feature")
        repo.write("backend/f.txt", "incoming\n")
        repo.commit("incoming")
        repo.git("switch", "-q", "main")
        repo.write("backend/f.txt", "head\n")
        repo.commit("main")
        repo.git("merge", "--no-commit", "feature", check=False)

        code, _, err = repo.check("youssef")
        self.assertEqual(code, 2)
        self.assertIn("unresolved conflicts", err)

    def test_override_requires_every_affected_member(self):
        repo = self.make_repo()
        repo.write("scanners/ad/x.py")

        code, out, _ = repo.check("youssef", override="yahya,noureldin:agreed")
        self.assertEqual(code, 1, out)

        code, out, _ = repo.check(
            "youssef", override="youssef,yahya,noureldin:agreed"
        )
        self.assertEqual(code, 0, out)
        self.assertIn("OVERRIDDEN", out)

    def test_missing_member_is_a_usage_error(self):
        repo = self.make_repo()
        repo.write("backend/app.py")
        code, _, err = repo.check_raw([])
        self.assertEqual(code, 2)
        self.assertIn("horx.member", err)

    def test_rule_validation(self):
        repo = self.make_repo()
        rules_path = repo.root / "docs" / "ownership.json"
        code, out, _ = repo.check_raw(
            ["--validate-rules", "--rules-file", str(rules_path)]
        )
        self.assertEqual(code, 0, out)

        broken = json.loads(json.dumps(RULES))
        broken["members"] = {"youssef": "Youssef Ashraf"}
        broken_path = repo.write("broken.json", json.dumps(broken))
        code, _, err = repo.check_raw(
            ["--validate-rules", "--rules-file", str(broken_path)]
        )
        self.assertEqual(code, 2)
        self.assertIn("missing required members", err)

    def test_coverage_md_is_a_protected_exception(self):
        repo = self.make_repo()
        repo.write("docs/coverage.md")
        code, out, _ = repo.check("yahya")
        self.assertEqual(code, 0, out)
        self.assertIn("shared", out)
        code, _, _ = repo.check("youssef")
        self.assertEqual(code, 1)

    def test_deletions_are_classified(self):
        repo = self.make_repo()
        repo.write("backend/a.py")
        repo.write("README.md")
        repo.commit("tracked")
        (repo.root / "README.md").unlink()
        code, _, _ = repo.check("youssef")
        self.assertEqual(code, 1)  # README.md is protected

        repo = self.make_repo()
        repo.write("backend/a.py")
        repo.commit("tracked")
        (repo.root / "backend" / "a.py").unlink()
        code, out, _ = repo.check("youssef")
        self.assertEqual(code, 0, out)

    def test_no_changes_is_allowed(self):
        repo = self.make_repo()
        code, out, _ = repo.check("youssef")
        self.assertEqual(code, 0, out)
        self.assertIn("no changes", out.lower())


if __name__ == "__main__":
    unittest.main()
