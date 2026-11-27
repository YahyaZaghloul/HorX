# Reporting presentation

**Protected: no member owner.** Who runs and reviews this work is OPEN. Read
[AGENTS.md](../AGENTS.md) and the root [AGENTS.md](../../AGENTS.md). Do not edit these
files unless the repo owner gives an explicit reviewed task.

Render versioned JSON, escaped HTML and paginated PDF from authorized backend
snapshots. Include scope, timestamps, configuration/tool/rule versions, findings,
severity rationale, confidence, evidence references, remediation, coverage gaps,
limitations and comparable retest history. No exporter is implemented yet.

Youssef owns backend authorization, data snapshots, evidence/artifact access and
finding lifecycle. The report renderer does not query databases directly or infer
resolution from missing observations. A failed/incomplete retest cannot resolve a
finding.

AI may draft evidence-linked narrative but cannot create findings or override their
verification state. Label AI text, distinguish proposed fixes from completed fixes,
and require review of report claims. Redact secrets; escape untrusted content in
HTML/PDF as appropriate; reject unsafe download paths and overwrite behavior.

Tests: `tests/reporting/`. See [integration](../../docs/integration.md).
