# Active Directory scanner

**Owners: Yahya Mohamed and NourEldin.** Read [AGENTS.md](AGENTS.md).

Jointly own read-only authenticated directory collection, contextual account/policy/
delegation/privilege rules, selected bounded SMB/LDAP posture, evidence and coverage.
Agree small internal task assignments together; no exclusive per-check split is
confirmed. Maintain one engine and review each other's shared changes.

Use an isolated snapshot-capable Windows lab, synthetic accounts and permission-
limited identities. Keep provenance, stable object IDs, missing attributes, policy
applicability and timestamp limitations visible. A flag does not prove compromise,
an empty password or recovered plaintext. Collection/protocol failures are not clean.

Youssef provides backend scope/credential/job/evidence services. The terminal/AI/
reporting consumer is protected with no member owner; it cannot change AD conclusions.
The AI cannot authorize new hosts or invent a successful validation. Planned checks
require real vulnerable, clean and failure fixtures before being advertised as supported.

Tests: `tests/ad/`; sanitized fixtures: `tests/fixtures/ad/`.
Read [coverage](../../docs/coverage.md), [architecture](../../ARCHITECTURE.md) and
[ownership](../../docs/ownership.json).
