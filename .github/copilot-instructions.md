# HorX repository instructions

The binding rules are in [`AGENTS.md`](../AGENTS.md). Read it before changing
anything. This file only points Copilot at the canonical rules; it does not add
a second policy.

Key points:

- Confirm the member with `git config --local horx.member`; if it is missing,
  stop and ask. Never guess.
- Edit only that member's lane in [`docs/ownership.json`](../docs/ownership.json).
  Shared lanes require coordination. Unlisted paths, root files, every
  `AGENTS.md`, `docs/` except `docs/coverage.md`, `.github/`, `.githooks/`,
  `tools/`, repository tests and dependency files are protected.
- `frontend/`, `frontend/ai/`, `frontend/reporting/`, `tests/frontend/`,
  `tests/ai/` and `tests/reporting/` have no member owner and are protected.
  Who runs and reviews them is OPEN.
- Direct commits and pushes to `main` are allowed. Never force-push, rewrite
  shared history, resolve conflicts one-sidedly, weaken tests, bypass the
  ownership check, or commit secrets/PDFs/live evidence.
- Run `python3 tools/check_ownership.py` and
  `python3 -m unittest discover -s tests -p 'test_*.py' -v` before every commit.
- Backend policy is deny-by-default. Manual mode works without AI. Failed,
  skipped or inconclusive is not clean. AD is read-only.

Copilot reads the nearest `AGENTS.md` in the directory tree, so a lane file
takes precedence for work in that lane. Protected paths still require the
repo owner's explicit reviewed task.
