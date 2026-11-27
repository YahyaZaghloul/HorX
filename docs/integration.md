# Integration contracts

**Design checklist, not an implemented runtime API.** Canonical planning metadata
is in [project-spec.json](project-spec.json); architecture and ownership are in
[ARCHITECTURE.md](../ARCHITECTURE.md). Youssef maintains backend contracts with
affected-owner review. The terminal, AI and reporting consumers are protected
modules with no member owner; who implements and reviews them is OPEN.

## Calls and ownership

- Terminal/AI consumer -> Youssef: typed manual request or AI `PlanProposal` with
  project/target IDs, profile/check IDs, limits, credential references and
  rationale.
- Youssef -> terminal: deterministic validation result and the exact proposed
  execution for human review. Backend denies unknown actions and out-of-scope
  targets.
- Terminal -> backend: explicit approval bound to actor/project/plan version/
  scope/check set/limits/expiry, then an execution request. Frontend or model
  approval claims are insufficient. Relevant modifications, timeout, replay or
  scope changes invalidate approval.
- Backend -> workers/engines: authorized bounded `ScanContext` with budgets,
  deadlines, cancellation and controlled credential/evidence services. No
  plaintext broker secrets.
- Engines -> backend: observations, errors and coverage; no direct database
  writes.
- Backend -> consumers: authorized finding/evidence/report snapshot and
  lifecycle; terminal/AI/report code does not reinterpret missing observations
  as resolution.

## Result vocabulary (proposed)

| Dimension | Values |
| --- | --- |
| Scan | `queued`, `running`, `cancelling`, `completed`, `partial`, `failed`, `cancelled` |
| Check | `finding`, `no_finding`, `skipped`, `failed`, `inconclusive`, `cancelled` |
| Validation | `observed_configuration`, `scanner_reported`, `independently_validated` |
| Confidence | `low`, `medium`, `high` |
| Lifecycle | `new`, `persistent`, `resolved`, `accepted_risk`, `not_retested` |

Carry schema version, stable scan/check/asset/location IDs, evidence references,
source tool/rule versions, timestamps, severity rationale and errors. Keep
severity, confidence and validation separate. Grouping preserves each source
observation.

## AI and report-specific data

Plan proposals are structured values, not executable command strings. Validate
strictly against the registered profile/check catalogue. AI narratives cite
existing evidence IDs and are labeled generated advice. Do not send private
artifacts to external providers without consent. Unsupported claims must be
rejected or flagged, not saved as confirmed findings. Reports consume the same
authorized snapshot as terminal results, including failed/skipped/inconclusive
coverage and retest limits.

## First slice and tests

Agree concrete schemas first. Run one actual Web and AD check, inspect evidence
and failure states in the manual CLI, then add AI proposal/validation/approval on
top. Exercise cancellation, lost access, malformed output, altered/replayed/
expired plans, unsafe arguments, off-scope targets and fix/retest without false
resolution.

Ownership and guardrails: [docs/ownership.json](ownership.json) and
[tools/check_ownership.py](../tools/check_ownership.py).
