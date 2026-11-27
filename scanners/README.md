# Scanner engines

Web: **Yahya Mohamed + Ahmed Amr**. AD: **Yahya Mohamed + NourEldin**.
See the lane rules in [web/AGENTS.md](web/AGENTS.md) and
[ad/AGENTS.md](ad/AGENTS.md), the root [AGENTS.md](../AGENTS.md) and
[ownership](../docs/ownership.json).

Both engines return typed observations, evidence references and per-check coverage.
Youssef's backend owns scope, credentials, policy/approval, jobs, data and lifecycle.
The terminal/AI/reporting modules are protected with no member owner; the model is
not an independent execution principal or vulnerability evidence source.

Declare registered check/profile IDs, tool/template versions, prerequisites,
impact, limits, cancellation and error semantics. Only use explicitly allowlisted
assets and approved actions. No arbitrary command/template upload or target expansion.
See [architecture](../ARCHITECTURE.md), [integration](../docs/integration.md) and
[coverage](../docs/coverage.md). No scan engine has been implemented or validated
by these guides.
