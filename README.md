# HorX

Terminal-first, AI-assisted Web and Active Directory vulnerability assessment for
**authorized** targets.

**Status: planning scaffold only.** The repository contains architecture,
ownership and integration guides plus regression checks. No runnable CLI, AI
agent, backend, scanner engine or detection capability is implemented yet.

## Architecture and ownership

```text
HorX/
├── scanners/
│   ├── web/            # Yahya Mohamed + Ahmed Amr
│   └── ad/             # Yahya Mohamed + NourEldin
├── frontend/           # protected: no member owner (OPEN reviewer)
│   ├── ai/             # protected: no member owner (OPEN reviewer)
│   └── reporting/      # protected: no member owner (OPEN reviewer)
├── backend/            # Youssef Ashraf
│   └── core/           # API, policy/approval, data, credentials, jobs
├── tests/              # Lane tests, shared integration, protected guards
├── docs/               # Integration, stack, AI, terminal, coverage
├── tools/              # Protected: ownership checker
└── .githooks/          # Protected: pre-commit ownership guard
```

**Youssef owns the backend. Ahmed owns only the Web baseline/Nuclei track.
Yahya owns ZAP/active Web and shares AD with NourEldin.** The terminal CLI/UX,
AI and reporting modules have **no member owner**; they are protected, and who
runs and reviews them is OPEN. The CLI/UX is intended to be automated with AI.

The canonical rules are in [AGENTS.md](AGENTS.md),
[ARCHITECTURE.md](ARCHITECTURE.md), [PLAN.md](PLAN.md) and
[docs/ownership.json](docs/ownership.json). Unlisted paths are protected.

## First-time setup

Confirm your member once. This is local Git config; it is never committed.

```bash
git config --local horx.member youssef   # or ahmed, yahya, noureldin
git config --local --get horx.member
```

Install the ownership hook:

```bash
git config core.hooksPath .githooks
```

Linux and Windows Git Bash use the same command. The hook runs
`python3 tools/check_ownership.py`; on Windows it falls back to `py -3` or
`python`. It reads the rules from `HEAD:docs/ownership.json`, so a staged edit
cannot grant itself access.

Run both checks before every commit:

```bash
python3 tools/check_ownership.py
python3 -m unittest discover -s tests -p 'test_*.py' -v
```

The one-time guardrails adoption commit is the only bootstrap exception: the
repo owner reviews it before the hook is armed.

Direct commits and pushes to `main` are allowed. Every commit still has to stay
in your lane: shared lanes need the other owner's agreement, and protected paths
need the repo owner's reviewed task.

## Limit OpenCode edits to your lane

This is **personal, uncommitted configuration**. Create `opencode.json` at the
repository root, then keep it out of Git with your local exclude file:

```bash
printf '%s\n' opencode.json .opencode/opencode.json >> .git/info/exclude
```

The repository also ignores those paths. Do not commit your personal
permissions. OpenCode V2 uses the `permissions` array (not the V1
`permission` field); the last matching rule wins.

<details>
<summary>Youssef — backend lane</summary>

```jsonc
{
  "$schema": "https://opencode.ai/config.json",
  "permissions": [
    { "action": "edit", "resource": "*", "effect": "deny" },
    { "action": "edit", "resource": "backend/*", "effect": "allow" },
    { "action": "edit", "resource": "tests/core/*", "effect": "allow" },
    { "action": "edit", "resource": "tests/integration/*", "effect": "allow" }
  ]
}
```
</details>

<details>
<summary>Yahya — ZAP/active Web and shared AD</summary>

```jsonc
{
  "$schema": "https://opencode.ai/config.json",
  "permissions": [
    { "action": "edit", "resource": "*", "effect": "deny" },
    { "action": "edit", "resource": "scanners/web/*", "effect": "allow" },
    { "action": "edit", "resource": "scanners/ad/*", "effect": "allow" },
    { "action": "edit", "resource": "tests/web/*", "effect": "allow" },
    { "action": "edit", "resource": "tests/ad/*", "effect": "allow" },
    { "action": "edit", "resource": "tests/fixtures/web/*", "effect": "allow" },
    { "action": "edit", "resource": "tests/fixtures/ad/*", "effect": "allow" },
    { "action": "edit", "resource": "tests/integration/*", "effect": "allow" },
    { "action": "edit", "resource": "docs/coverage.md", "effect": "allow" },
    { "action": "edit", "resource": "scanners/web/adapters/nuclei.py", "effect": "deny" },
    { "action": "edit", "resource": "scanners/web/parsers/nuclei.py", "effect": "deny" },
    { "action": "edit", "resource": "scanners/web/checks/configuration/*", "effect": "deny" }
  ]
}
```
</details>

<details>
<summary>Ahmed — Web baseline only</summary>

```jsonc
{
  "$schema": "https://opencode.ai/config.json",
  "permissions": [
    { "action": "edit", "resource": "*", "effect": "deny" },
    { "action": "edit", "resource": "scanners/web/*", "effect": "allow" },
    { "action": "edit", "resource": "tests/web/*", "effect": "allow" },
    { "action": "edit", "resource": "tests/fixtures/web/*", "effect": "allow" },
    { "action": "edit", "resource": "tests/integration/*", "effect": "allow" },
    { "action": "edit", "resource": "scanners/web/adapters/zap.py", "effect": "deny" },
    { "action": "edit", "resource": "scanners/web/parsers/zap.py", "effect": "deny" },
    { "action": "edit", "resource": "scanners/web/authentication.py", "effect": "deny" },
    { "action": "edit", "resource": "scanners/web/checks/active/*", "effect": "deny" }
  ]
}
```
</details>

<details>
<summary>NourEldin — shared AD</summary>

```jsonc
{
  "$schema": "https://opencode.ai/config.json",
  "permissions": [
    { "action": "edit", "resource": "*", "effect": "deny" },
    { "action": "edit", "resource": "scanners/ad/*", "effect": "allow" },
    { "action": "edit", "resource": "tests/ad/*", "effect": "allow" },
    { "action": "edit", "resource": "tests/fixtures/ad/*", "effect": "allow" },
    { "action": "edit", "resource": "tests/integration/*", "effect": "allow" },
    { "action": "edit", "resource": "docs/coverage.md", "effect": "allow" }
  ]
}
```
</details>

`edit` covers edit, write and patch; it does not restrict reads. Shell commands
can still write files, so the pre-commit hook and GitHub protection remain the
real backstop. Do not add broad shell allow rules.

## Tool instruction files

| Tool | File | Notes |
| --- | --- | --- |
| OpenCode | [AGENTS.md](AGENTS.md) | Root rules; lane `AGENTS.md` files load on demand. Checked against OpenCode v2.4.2 V2 docs. |
| Claude Code | [CLAUDE.md](CLAUDE.md) | Imports `@AGENTS.md`. Instructions are context, not enforcement. |
| Gemini CLI | [GEMINI.md](GEMINI.md) | Imports `@AGENTS.md`. Official docs still document `GEMINI.md`; some tiers now use Antigravity CLI. |
| GitHub Copilot | [.github/copilot-instructions.md](.github/copilot-instructions.md) | Repository-wide instructions; Copilot also reads the nearest `AGENTS.md`. Copilot code review reads instructions from the PR head branch. |

Official references: [OpenCode instructions](https://opencode.ai/docs/instructions/),
[OpenCode permissions](https://opencode.ai/docs/permissions/),
[Claude Code memory](https://code.claude.com/docs/en/memory),
[Gemini CLI context](https://geminicli.com/docs/cli/gemini-md/) and
[GitHub Copilot repository instructions](https://docs.github.com/en/copilot/how-tos/configure-custom-instructions/add-repository-instructions).

## User workflow

Terminal request -> AI proposes a structured plan -> backend validates scope and
policy -> user approves the exact plan -> backend executes reviewed scanner
actions -> real evidence/coverage -> terminal results and reports. Manual commands
remain available when the AI provider is unavailable. No arbitrary AI shell
execution, invented findings, automatic target expansion or automatic remediation.

## Proposed stack

- Terminal: Python, Typer, Rich, prompt_toolkit and HTTPX.
- AI: provider-neutral adapter, typed plan schemas and human approval. No runtime
  provider/model is selected; model output is not authorization.
- Backend: Python/FastAPI/Pydantic, PostgreSQL/SQLAlchemy/Alembic, Celery/Redis.
- Scanners: ZAP and curated Nuclei; read-only AD collection/rules using ldap3.
- Reporting: JSON, Jinja2 HTML and ReportLab PDF from authorized snapshots.

Versions, licensing and compatibility must be reviewed and locked.

## Start here

- [Binding AI rules](AGENTS.md)
- [Architecture](ARCHITECTURE.md)
- [Plan and roadmap](PLAN.md)
- [Canonical project metadata](docs/project-spec.json)
- [Terminal interface](docs/terminal-interface.md)
- [AI automation and approval](docs/ai-automation.md)
- [Integration contracts](docs/integration.md)
- [Planned coverage](docs/coverage.md)
- [Stack](docs/stack.md)
- [Ownership map](docs/ownership.json)
- [Contribution workflow](CONTRIBUTING.md)

## Verify the scaffold

```bash
python3 -m unittest discover -s tests -p 'test_*.py' -v
```

These tests check guides, paths, ownership and planning policy, not actual
scanner, AI safety or application behavior. Use HorX only against explicitly
authorized assets; never commit credentials, live domain exports or private
assessment evidence.

## Limits

The hook and checker are local guards. They can be bypassed with shell access or
`--no-verify`. Direct commits and pushes to `main` are allowed. Protect `main`
from force-push and deletion, require the CI check, and use CODEOWNERS for
shared or protected paths; these settings are OPEN until the repo owner applies
them.
