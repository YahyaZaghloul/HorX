# Terminal interface

**Protected module; no member owner. Who runs and reviews it is OPEN. Backend
owner: Youssef Ashraf.**

Status: proposed commands and files, not a runnable client. The primary interface
is terminal-based: interactive console plus scriptable one-shot commands. No
browser application or full-screen TUI is required. HTML is a report export
format only.

## Stack and flow

Python/Typer command groups, prompt_toolkit input/completion/history, Rich tables
and progress, HTTPX shared typed client. Both modes use one handler/client layer.

```text
Terminal (protected, OPEN owner) -> typed manual request OR AI proposal
    -> backend validation (Youssef)
    -> explicit human approval of exact validated AI plan
    -> backend approval check / bounded worker execution
    -> Web or AD engine -> actual evidence and coverage
    -> authorized backend snapshot -> terminal / reports / AI advice
```

The backend independently enforces authorization/scope/approval. Use TLS
validation for a remote backend; keep tokens protected and never accept a
frontend/model flag as proof of approval. See [AI policy](ai-automation.md).

## Proposed command families

Projects, targets, profiles, credential references, manual `scan web`/`scan ad`,
scan list/show/watch/cancel, findings, evidence, reports, retest, AI proposals and
plan show/approve/apply. Unknown or unsafe checks/actions are rejected by the
backend.

These are illustrative design examples, not commands that currently work:

```text
horx console
horx > project use lab
horx > use web/baseline
horx web/baseline > set target https://app.horx.test
horx web/baseline > show options
horx web/baseline > run
horx > ai plan "Assess the authorized lab using baseline checks"
horx > plans show PLAN_ID
horx > plans approve PLAN_ID
horx > plans apply PLAN_ID
```

One-shot equivalents are also proposed:

```bash
horx scan web --project lab --target https://app.horx.test --profile baseline
horx scan ad --project lab --domain lab.horx.test --credential-ref lab-ad
horx ai plan --project lab "Suggest approved baseline checks"
horx plans show PLAN_ID --json
horx plans approve PLAN_ID
horx plans apply PLAN_ID
horx scans watch SCAN_ID
horx scans cancel SCAN_ID
horx reports export --scan SCAN_ID --format pdf
```

`use` selects a registered profile; `set` edits typed configuration, not
executable text. Passwords/tokens cannot be generic options or shell arguments.
Active checks require explicit opt-in and authorized scope; the AI cannot expand
it. A generated proposal ID or submitted scan ID is not a completed scan or
finding.

## Output, failure and interrupt contract

- Human output: honest backend status, readable findings/evidence and visible
  failed/skipped/inconclusive checks. No fabricated progress or results.
- JSON mode: versioned JSON only on stdout; diagnostics/progress on stderr; no
  ANSI, Rich markup, banners or interactive prompts. Non-TTY behavior must be
  scriptable.
- Escape target-controlled text, terminal controls, Rich markup and hyperlinks.
  Read secrets through protected hidden input/services; exclude them from history,
  prompt uploads, logs, URLs and fixtures. Downloads need safe paths/overwrite
  rules.
- Proposed exit policy: 0 successful command; 1 an explicit finding threshold;
  2 invalid arguments/configuration; 3 access/auth failure; 4 service/execution or
  incomplete work; 130 interrupted client. Finalize/test before publication.
- Interrupting a watcher does not prove the backend stopped. Offer explicit cancel
  versus detach; only backend acknowledgment establishes cancellation. In scripts,
  interrupted watchers report that the job may still run.
- Provider outage/malformed proposal must not trigger a scan. Manual mode remains
  available through the same backend controls; report the AI failure honestly.

## Implementation and tests

Implement help, typed client and manual commands first, then real Web/AD vertical
slices, interactive console, approval-bound AI proposals, evidence/reports and
comparable retests. Proposed files: `frontend/cli.py`, `console.py`, `client.py`,
`commands/`, `rendering/`, `ai/` and `reporting/`.

Test CLI help/errors, backend unavailable, forbidden project, JSON/non-TTY output,
completion/history, terminal-injection text, secret redaction, auth/permission
gaps, Ctrl-C/cancel/detach, altered approval and AI manual fallback. Synthetic
transport fixtures are labeled test data; real demos require actual lab execution.

Official references: [Typer](https://typer.tiangolo.com/),
[Rich](https://rich.readthedocs.io/en/stable/introduction.html),
[prompt_toolkit](https://python-prompt-toolkit.readthedocs.io/en/stable/) and
[HTTPX](https://www.python-httpx.org/). Pin compatible versions during
implementation.
