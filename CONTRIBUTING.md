# Contributing

Direct commits to `main` are allowed for ease. Keep each commit focused, stay in
your lane, and run the ownership check. Use a branch or pull request for large or
cross-lane changes. Collaborator settings are configured on GitHub; they are not
created by this scaffold. Names are not GitHub account handles. See
[AGENTS.md](AGENTS.md) for binding AI rules.

## 1. Confirm your member and hook

```bash
git config --local horx.member youssef   # or ahmed, yahya, noureldin
git config core.hooksPath .githooks
git config --local --get horx.member
```

The hook works in Linux and Windows Git Bash. It reads rules from
`HEAD:docs/ownership.json`; a staged edit cannot grant itself access.

## 2. Start and submit a task

From the repo root with a clean working tree:

```bash
git status
git switch main
git pull --ff-only origin main
```

Implement one bounded task in your lane. For a large or cross-lane change, create
a focused branch instead with `git switch -c feat/your-focused-task`. Shared
lanes require coordination with the other named owner first. If the task needs
another member's lane, stop and send that owner the request template in
[AGENTS.md](AGENTS.md#3-if-work-needs-another-lane).

Before every commit:

```bash
python3 tools/check_ownership.py
python3 -m unittest discover -s tests -p 'test_*.py' -v
git diff --cached --stat
```

Stage only intended files and commit. You may push directly to `main`; for branch
work, push the branch and open a PR with actual test commands/results, contract
impact and known limitations. Request another member's review for shared or
cross-lane changes. Merge only after the required checks pass.

Do not force-push `main`, rewrite shared history, use `--no-verify`, or resolve a
conflict one-sidedly. With committed work, use `git fetch origin` and
`git merge origin/main`; resolve conflicts with the affected owner.

## 3. Ownership and protected paths

- Backend/policy/runtime: Youssef Ashraf (`youssef`).
- Web: Yahya Mohamed (`yahya`) + Ahmed Amr (`ahmed`). Ahmed owns only the Web
  baseline/Nuclei files; Yahya owns ZAP/active/authentication.
- AD: Yahya Mohamed + NourEldin (`noureldin`), shared with no fixed per-check
  split.
- Integration tests: all four.
- `frontend/`, `frontend/ai/`, `frontend/reporting/`, `tests/frontend/`,
  `tests/ai/`, `tests/reporting/`: **protected, no member owner**. Who runs and
  reviews is OPEN. Do not assign it.
- Root files, every `AGENTS.md`, `docs/` except `docs/coverage.md`, `.github/`,
  `.githooks/`, `tools/`, repository tests and dependency files are protected.
- Unlisted paths are protected. See [docs/ownership.json](docs/ownership.json).

## 4. Overrides

An override is only for changes the affected members agreed to:

```bash
HORX_OWNERSHIP_OVERRIDE="youssef,yahya:agreed contract change" git commit
```

It must name every affected member, prints a warning, and never permits
sensitive paths. Do not put it in shell profiles or CI. The one-time guardrails
adoption commit is reviewed by the repo owner before the hook is armed.

## 5. Safety rules

- Coordinate schemas, migrations, locks, queue/runtime configuration and shared
  files with every consumer.
- Scanners never write database rows. Reports never query the database directly.
- Never let the model or a CLI flag claim approval. Backend policy is
  deny-by-default.
- Failed, skipped or inconclusive is not clean. Only a successful comparable
  retest resolves a finding.
- AD is read-only: no credential dumping, password spraying or directory changes.
- No secrets, live exports, private evidence, reports or planning PDFs in Git.
  Label synthetic fixtures clearly.
- Review model-generated code and conclusions; never claim unrun tests or scans
  succeeded.

Current scaffold check:

```bash
python3 -m unittest discover -s tests -p 'test_*.py' -v
```

These tests do not establish real detection accuracy or operational AI security.
