# Terminal frontend

**Protected: no member owner.** Who runs and reviews this work is OPEN. Read
[AGENTS.md](AGENTS.md) and the root [AGENTS.md](../AGENTS.md). Do not edit these
files unless the repo owner gives an explicit reviewed task.

Own the Python terminal client, runtime AI assistance and reporting presentation.
Use Typer for one-shot commands, Rich for tables/progress, prompt_toolkit for the
interactive console, and HTTPX for the shared authorized FastAPI client.

- `ai/`: typed scan-plan proposals, evidence-linked explanations and provider errors.
- `reporting/`: authorized JSON/HTML/PDF presentation from the same result snapshot.
- Future command/client/rendering modules are not implemented yet.

Both terminal modes share handlers and client logic. No browser application,
JavaScript build or browser E2E tool is required. HTML is an optional report format.
The CLI does not bypass backend access/scope/approval policy or directly execute tools.
Never persist secrets in history/arguments; sanitize untrusted terminal controls and
Rich markup. Separate JSON stdout from diagnostics/progress on stderr.

Workflow: propose -> validate -> approve -> execute. The terminal presents the
proposal and approval UX; Youssef independently enforces validation/approval/
execution in the backend. Manual commands remain available if AI is unavailable.
Do not invent results.

Read [terminal design](../docs/terminal-interface.md), [AI policy](../docs/ai-automation.md)
and [integration](../docs/integration.md). Tests: `tests/frontend/`, `tests/ai/`,
`tests/reporting/` and shared `tests/integration/`. All are planning guides, not a
runnable terminal client or validated scanner/AI implementation.
