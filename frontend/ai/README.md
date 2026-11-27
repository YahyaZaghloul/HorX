# AI-assisted automation

**Protected: no member owner.** Who runs and reviews this work is OPEN. Read
[AGENTS.md](../AGENTS.md) and the root [AGENTS.md](../../AGENTS.md). Do not edit these
files unless the repo owner gives an explicit reviewed task.

Implement provider-neutral typed proposals, terminal plan explanation/approval UX,
evidence-linked summaries and manual fallback. No model/provider is selected and
no runtime AI integration exists yet. Do not add a broad agent framework by default.

The model proposes registered profiles/checks and bounded parameters, never shell
commands or new targets. Youssef's backend independently validates and authorizes
the exact plan. After explicit user approval the backend executes only registered
scanner actions. Any relevant plan change invalidates approval. No shell/eval/exec
path, approval laundering through a model, invented findings or silent execution.

Treat scanner/target text as untrusted data. Minimize/redact prompt content; require
consent before sending private evidence to an external provider. Model explanations
reference existing evidence IDs and are labeled AI-generated advice, not verified
vulnerabilities. Provider failures return explicit errors; manual scanning continues.

Tests: `tests/ai/`; shared boundary tests with Youssef in `tests/core/` and
`tests/integration/`. See [AI automation policy](../../docs/ai-automation.md).
