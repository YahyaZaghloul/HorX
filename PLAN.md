# HorX plan

**16 weeks is an assumption, not a confirmed submission deadline.** This is the
canonical plan; `docs/team-plan.md` points here.

HorX builds a terminal-first, AI-assisted tool for authorized Web and Active
Directory assessments. Build the manual vertical slice before AI orchestration
or broad check coverage. Reduce breadth before sacrificing scope, evidence,
approval policy or error handling.

## 1. Roles

| ID | Member | Owns |
| --- | --- | --- |
| `youssef` | Youssef Ashraf | `backend/`, `tests/core/`: API, data, migrations, jobs, scope, credentials, evidence, AI-plan validation and approval, lifecycle, retest, snapshots, runtime, CI |
| `ahmed` | Ahmed Amr | **Only Web baseline:** headers/cookies, sensitive files, directory listing, verbose errors, CORS, curated Nuclei, later TLS. Files: `scanners/web/adapters/nuclei.py`, `scanners/web/parsers/nuclei.py`, `scanners/web/checks/configuration/`. **No backend, CLI, UX, AI or reporting.** |
| `yahya` | Yahya Mohamed | ZAP adapter/parser, `authentication.py`, bounded discovery, reflected XSS, SQLi, path traversal; shared AD with NourEldin |
| `noureldin` | NourEldin | Shared AD: read-only collector, account/delegation flags, password policies, privileged membership, inactivity, SMB/LDAP posture, Windows lab |

No member owner: `frontend/` (terminal CLI/UX, `ai/`, `reporting/`),
`tests/frontend/`, `tests/ai/`, `tests/reporting/`. They are protected. The CLI
and UX will be automated with AI. **Who runs and reviews this work is OPEN.**
This plan does not assign it.

## 2. Work packages

### Youssef

1. Publish typed request/result/proposal/snapshot contracts and a threat model.
2. Build project/target/credential/scan/check/observation/finding/snapshot data
   and migrations.
3. Implement scope, access, credential and evidence services; bounded jobs,
   progress, cancellation, retries and recovery.
4. Implement independent AI-plan validation and exact approval binding with
   bypass/replay/expiry tests.
5. Implement grouping, coverage, authorized snapshots, comparable retest and
   lifecycle.
6. Coordinate CI, pinned versions, licensing, logging, retention and restore.

### Ahmed

1. Agree Web profiles, entry point and finding identity with Yahya.
2. Implement relevant header/cookie, sensitive-file, directory-listing,
   verbose-error and CORS checks with soft-404 and error cases.
3. Implement the curated, pinned Nuclei adapter/parser with explicit budgets.
4. Add TLS checks only after baseline and integration stabilize.
5. Supply positive, clean, error and incomplete-coverage tests.
6. Do not edit backend, frontend/AI/reporting or AD files.

### Yahya

1. Agree Web shared files with Ahmed and the first AD task with NourEldin.
2. Implement the ZAP automation plan, adapter/parser, bounded discovery and
   login/session continuity.
3. Implement selected reflected-XSS, SQL-injection and path-traversal checks
   with tested inputs and meaningful evidence.
4. Contribute to the shared AD collector/rules/tests; peer review NourEldin's
   changes.
5. Preserve source observations, coverage gaps and honest limitations.

### NourEldin

1. With Yahya, define the AD topology, snapshots, credentials, first check and
   task split.
2. Build the read-only collector: stable IDs, paging, provenance, access gaps.
3. Implement account/delegation, password-policy, privileged-membership and
   inactivity rules with exceptions and timestamp limits.
4. Add selected SMB/LDAP posture checks; mark unknown enforcement inconclusive.
5. Build a resettable Windows lab with synthetic vulnerable/clean/error cases
   and least-privilege identities.
6. Peer review Yahya's AD changes.

### Shared work

- `yahya` + `ahmed`: other `scanners/web/` files, `tests/web/`,
  `tests/fixtures/web/`.
- `yahya` + `noureldin`: `scanners/ad/`, `tests/ad/`, `tests/fixtures/ad/`,
  `docs/coverage.md`. No fixed per-check split.
- All four: `tests/integration/`.
- Protected, no member owner: `frontend/`, `tests/frontend/`, `tests/ai/`,
  `tests/reporting/`. Whoever is assigned must be named in a reviewed issue or
  decision record; this plan leaves it OPEN.

## 3. Phase 0 — guardrails (this setup)

Exit gate:

- root `AGENTS.md`, `ARCHITECTURE.md`, `PLAN.md` and tool imports exist;
- `docs/ownership.json` and the checker cover own/shared/protected/blocked,
  staged/unstaged/untracked, renames and merges;
- the hook is installed and proven with one blocked and one allowed commit in a
  temporary clone;
- scaffold and ownership tests pass;
- no application code, secrets or PDFs are committed.

## 4. 16-week roadmap

### Weeks 1–2 — contracts and lab

- Agree request/result/proposal/snapshot contracts, CLI workflow, check
  catalogue, AI approval/privacy policy, task split and isolated lab inventory.
- Publish the threat model and the first end-to-end test plan.
- Record the frontend/AI/reporting reviewer decision; it blocks weeks 7–12.

**Exit:** contracts reviewed by every consumer; lab snapshots and reset steps
documented; check IDs and prerequisites registered.

### Weeks 3–4 — one Web and one AD check end to end

- One real Web check and one read-only AD check through the backend and manual
  terminal commands.
- Include clean, failed, skipped and inconclusive states.
- Inspect evidence and coverage in the terminal.

**Exit:** another member reproduces both results from the documented steps.

### Weeks 5–6 — breadth

- Narrow scanner breadth, authenticated Web collection, AD collection, scope and
  credential services, progress and cancellation.
- Add bounded discovery, baseline/Nuclei and the selected active checks.

**Exit:** budgets, cancellation, auth loss and permission gaps are tested.

### Weeks 7–8 — AI approval

- Typed AI proposals, independent backend validation, exact-plan approval and
  adversarial boundary tests.
- Provider errors, privacy/redaction and manual fallback.
- The protected AI module needs a named implementer and reviewer; this remains
  OPEN until the repo owner decides.

**Exit:** unknown checks, extra fields, injection, altered/expired/replayed
approval, wrong actor/project and provider failure cannot bypass backend policy.

### Weeks 9–10 — evidence and coverage

- Stable finding identity/grouping, evidence references and transparent
  coverage in the terminal.
- Evidence-linked AI advice, labeled as advice; unsupported claims rejected or
  flagged.

**Exit:** source-preserving overlaps and visible gaps; no missing observation
resolves anything.

### Weeks 11–12 — snapshots, reports and retest

- Authorized snapshots, JSON/HTML/PDF reports from the same snapshot, and
  evidence-linked narrative.
- Comparable retests; failed or lost-access retests remain unresolved or
  `not_retested`.
- The protected reporting module needs a named implementer and reviewer; OPEN.

**Exit:** report counts/evidence match the snapshot; failed retests never
resolve.

### Weeks 13–14 — hardening

- Scope/access/secret/terminal/injection hardening.
- Per-check accuracy, false positives, malformed output, approval replay and
  privacy tests.
- Read-only AD and Windows lab reset verification.

**Exit:** security tests pass; known limitations documented.

### Weeks 15–16 — delivery and demo

- Pin/rebuild deployment, validate docs and limits, collect real evaluation
  evidence and rehearse the demo.
- Show manual Web + AD, an approved AI plan, failures, a fix/retest and matching
  exports.

**Exit:** reproducible deployment and demo; version/license inventory; redacted
example reports.

## 5. Definition of done

A task is done only when it has:

1. implementation;
2. positive, clean and error tests, plus incomplete-coverage cases;
3. real integration output, not only synthetic replay;
4. documentation of scope, prerequisites, limits and failure behavior;
5. evidence/coverage that another tester can reproduce;
6. peer review from an affected owner;
7. no secrets, live exports, private evidence or PDFs in Git;
8. a passing ownership check and test suite.

A passing scaffold suite, a model reply, or an installed scanner is not proof of
security or coverage.

## 6. Open decisions and blockers

| Decision | Why it matters | Status |
| --- | --- | --- |
| Frontend/AI/reporting implementer and reviewer | Weeks 7–12 depend on it | **OPEN** |
| AI plan identity and schema | Approval binding and replay tests | **OPEN** |
| Redaction, consent and provider key location | Privacy and secret safety | **OPEN** |
| Shared contract location/packaging | Producer/consumer stability | **OPEN** |
| AI provider/model | Runtime behavior and cost | **OPEN** |
| Check catalogue and lab inventory | Coverage claims | **OPEN** |
| Deadline | 16 weeks is an assumption | **OPEN** |
| GitHub usernames/CODEOWNERS | Review enforcement | **OPEN** |
| Branch protection and required checks | Guards are bypassable locally | **OPEN** |
| Windows lab topology and identities | AD evidence | **OPEN** |

## 7. Working agreement

- Direct commits to `main` are allowed; keep each commit focused and in your
  lane. Use a branch or pull request for large or cross-lane changes. No
  permanent per-member branches.
- No force-push or destructive history rewrite.
- Resolve conflicts with the affected owner; never one-sidedly.
- Coordinate shared files, schemas, migrations, dependency locks and profiles.
- Unknown fields and actions fail closed.
- Report what was actually run; never claim an unrun test or scan passed.
