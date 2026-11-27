# Frontend lane — protected

**No member owner. Protected path.**

Read the root [AGENTS.md](../AGENTS.md) first. It is binding.

`frontend/` contains the terminal CLI/UX, `frontend/ai/` and
`frontend/reporting/`. The CLI and UX are intended to be automated with AI.
**Who runs and reviews this work is OPEN.** Do not assign it to a member.

Do not edit, move, delete, or reformat these files unless the repo owner gives
an explicit reviewed task. When such a task exists:

- keep the backend authoritative for access, scope, approval, execution,
  evidence and lifecycle;
- never query the database from reports or the terminal;
- never let the model or a CLI flag claim approval;
- keep JSON stdout separate from diagnostics, sanitize terminal/Rich/HTML
  output, and keep secrets out of history, arguments, logs and fixtures;
- manual mode must work without the AI provider.

Any change here is protected and needs the ownership override agreed by the
affected members.
