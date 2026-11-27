# HorX architecture

**Status:** planning scaffold. No runnable CLI, API, AI integration or scanner
exists. This is the canonical architecture; `docs/architecture.md` points here.

HorX is a terminal-first, AI-assisted tool for **authorized** Web and Active
Directory security assessments. It combines manual and approved AI-assisted
workflows behind one backend policy boundary, then presents evidence-backed
results in a terminal and in reports.

## 1. Components

| Component | Responsibility | Owner |
| --- | --- | --- |
| `backend/` | API, data, migrations, access, scope, credentials, jobs, evidence, AI-plan validation and approval, lifecycle, retest, snapshots, runtime, CI | Youssef Ashraf (`youssef`) |
| `scanners/web/` | Web discovery, baseline and active checks, parsers and evidence | Yahya Mohamed (`yahya`) + Ahmed Amr (`ahmed`) |
| `scanners/ad/` | Read-only AD collection, contextual rules, bounded posture, lab evidence | Yahya Mohamed (`yahya`) + NourEldin (`noureldin`) |
| `frontend/` | Terminal CLI/UX, `ai/` proposals and advice, `reporting/` presentation | **Protected; no member owner. Who runs and reviews is OPEN.** |

Folder separation does not require a microservice per folder. The backend remains
the only authority for authorization, scope, execution and stored lifecycle.

## 2. Folder tree with owners

```text
HorX/
├── AGENTS.md                      protected: binding AI rules
├── ARCHITECTURE.md                protected: this document
├── PLAN.md                        protected: canonical plan
├── README.md, CONTRIBUTING.md     protected
├── CLAUDE.md, GEMINI.md           protected: import AGENTS.md
├── .github/                       protected: Copilot instructions, PR template, CI
├── .githooks/                     protected: pre-commit ownership guard
├── tools/                         protected: ownership checker
├── docs/
│   ├── coverage.md                yahya + noureldin
│   └── other docs                 protected
├── backend/                       youssef
│   ├── AGENTS.md                  protected
│   └── core/                      youssef
├── frontend/                      protected, no member owner (OPEN)
│   ├── AGENTS.md                  protected
│   ├── ai/                        protected, no member owner (OPEN)
│   └── reporting/                 protected, no member owner (OPEN)
├── scanners/
│   ├── AGENTS.md                  shared rule pointer
│   ├── web/                       yahya + ahmed, shared by default
│   │   ├── adapters/zap.py        yahya
│   │   ├── adapters/nuclei.py     ahmed
│   │   ├── parsers/zap.py         yahya
│   │   ├── parsers/nuclei.py      ahmed
│   │   ├── authentication.py      yahya
│   │   ├── checks/active/         yahya (proposed path convention)
│   │   ├── checks/configuration/  ahmed
│   │   └── other files            yahya + ahmed, coordinate first
│   └── ad/                        yahya + noureldin, one shared engine
└── tests/
    ├── core/                      youssef
    ├── web/                       yahya + ahmed
    ├── ad/                        yahya + noureldin
    ├── fixtures/web/              yahya + ahmed
    ├── fixtures/ad/               yahya + noureldin
    ├── integration/               all four
    ├── frontend/, ai/, reporting/ protected, no member owner (OPEN)
    └── test_*.py                  protected: repository guard tests
```

The machine-readable authority is [`docs/ownership.json`](docs/ownership.json).
Unlisted paths are protected.

## 3. Execution flow

```mermaid
flowchart LR
    U[User] --> T[Terminal CLI and console<br/>protected, OPEN owner]
    T -->|manual typed request| B[Backend API<br/>Youssef]
    T -->|AI proposal| A[AI proposal module<br/>protected, OPEN owner]
    A --> B
    B --> V{Validate and authorize<br/>deny by default}
    V -->|invalid or out of scope| X[Reject and audit]
    V -->|valid| P[Show exact validated plan]
    P --> H{Human approves exact plan}
    H -->|no, altered, expired or replayed| X
    H -->|yes| W[Bounded registered worker<br/>Youssef]
    W --> SW[Web scanners<br/>Yahya + Ahmed]
    W --> SA[AD collector<br/>Yahya + NourEldin]
    SW --> O[Observations, evidence, coverage]
    SA --> O
    O --> D[(Backend data and evidence<br/>Youssef)]
    D --> S[Authorized snapshot]
    S --> T
    S --> R[Reports<br/>protected, OPEN owner]
```

Manual mode uses the same validation and bounded workers but does not need the
AI provider. A provider failure must not start a scan.

## 4. Boundary rules

| Rule | Meaning |
| --- | --- |
| Backend is authoritative | The client, terminal and model are untrusted. Validation, scope, access, execution and lifecycle are backend decisions. |
| Exact-plan approval | AI execution requires explicit approval bound to actor, project, plan version, scope, checks, limits and expiry. Relevant changes invalidate it. |
| Scanners never write the database | They return typed observations, evidence references, errors and coverage to the backend. |
| Reports never query the database | Reports render an authorized backend snapshot. They do not recompute lifecycle. |
| No generic agent | No arbitrary shell, eval, file-fetch or target-expansion authority. Only registered profiles/checks and bounded arguments. |
| Manual mode is independent | The terminal remains usable without AI; the same backend policy applies. |
| Failures are visible | Failed, skipped and inconclusive are not clean. Missing observations never resolve a finding. |
| Retest truth | Only a successful, comparable retest with relevant access resolves a finding. |
| AD is read-only | No credential dumping, password spraying or directory changes. |
| AI is advice | AI may explain existing evidence; it cannot invent findings, upgrade validation or claim a fix. |

## 5. Shared vocabulary

| Dimension | Values |
| --- | --- |
| Scan status | `queued`, `running`, `cancelling`, `completed`, `partial`, `failed`, `cancelled` |
| Check outcome | `finding`, `no_finding`, `skipped`, `failed`, `inconclusive`, `cancelled` |
| Validation | `observed_configuration`, `scanner_reported`, `independently_validated` |
| Confidence | `low`, `medium`, `high` |
| Finding lifecycle | `new`, `persistent`, `resolved`, `accepted_risk`, `not_retested` |

Severity is potential impact, confidence is certainty, and validation records
the evidence level. Required observation fields: schema version; scan, check,
asset and location identifiers; source tool and rule versions; timestamps;
severity rationale; evidence references; explicit errors and coverage. Grouping
preserves every source observation.

## 6. Security controls

| Area | Requirement |
| --- | --- |
| Scope and process | Allowlist/exclusions, DNS and redirect revalidation, egress policy, structured arguments, resource budgets, deadlines and cancellation. |
| Credentials and access | Opaque job references, protected resolution, redacted logs/history, restricted artifacts and safe downloads. |
| Approval and audit | Bind actor/project/version/scope/checks/limits/expiry; deny altered, expired, replayed or unauthorized execution. |
| Model isolation | No generic shell/file/fetch authority. Target and scanner text are untrusted data; prompt instructions do not enforce policy. |
| Privacy | Redact/minimize prompts; require consent before external private-evidence upload; record provider/configuration without secrets. |
| Rendering and resilience | Sanitize terminal/Rich/HTML controls; truthful JSON and failure states; provider outage leaves manual mode functional. |
| AD | Read-only operations, least privilege, bounded queries, provenance, pagination and access-gap reporting. |

## 7. Proposed stack

Versions, licenses and compatibility are **unverified** and must be pinned during
implementation.

| Part | Proposed | Owner |
| --- | --- | --- |
| Backend | Python, FastAPI, Pydantic, Uvicorn | youssef |
| Data | PostgreSQL, SQLAlchemy, Alembic | youssef |
| Jobs | Celery, Redis | youssef |
| Terminal | Python, Typer, Rich, prompt_toolkit, HTTPX | protected, OPEN |
| AI assistance | Provider-neutral adapter, typed plan schemas, backend policy gate, human approval | protected module, OPEN; backend enforcement by youssef |
| Reports | JSON, Jinja2 HTML, ReportLab PDF | protected, OPEN |
| Web | ZAP Automation Framework, curated Nuclei, Python adapters/parsers | yahya + ahmed |
| AD | Python, ldap3, read-only rules, isolated Windows lab | yahya + noureldin |
| Delivery | Docker Compose, pinned images/tools/templates, GitHub Actions | youssef coordinates CI |

No browser UI, Node build, Kubernetes, graph database or autonomous-agent shell
is required.

## 8. Ownership guardrails

`tools/check_ownership.py` reads the rules from `HEAD:docs/ownership.json`, not
the working tree, so a staged edit cannot grant itself access. It classifies each
changed path as:

- `own`: the member owns it.
- `shared`: the member is one of several owners.
- `protected`: guardrail files, root files, docs, repository tests, dependency
  files, or any unlisted path.
- `blocked`: another member's lane, or a sensitive/retired path.

The check includes staged, unstaged and untracked files, deletions, and both
sides of renames. During a merge it allows clean incoming files, fails on
discarded incoming changes, classifies manual resolutions, and fails on
unresolved conflicts.

The check enforces lane separation only. It does not block direct commits or
pushes to `main`.

An override is available only for changes the affected members agreed to:
`HORX_OWNERSHIP_OVERRIDE="id,id:reason"`. It must name every affected member,
prints a warning, and never permits sensitive paths. It is not stored in the
repository.

The initial adoption commit is the single bootstrap exception: the rules cannot
exist in `HEAD` before the commit that adds them. The repo owner reviews and
makes that commit before the hook is armed. After that, every commit uses the
hook.

## 9. Open decisions

| Decision | Status | Likely owner |
| --- | --- | --- |
| Who runs and reviews `frontend/`, `tests/frontend/`, `tests/ai/`, `tests/reporting/` | **OPEN** | repo owner |
| How the backend identifies an AI plan (ID, version, signed hash) | **OPEN** | youssef |
| Where redaction, consent and the provider key live | **OPEN** | repo owner + youssef |
| Shared contract location and packaging | **OPEN** | youssef + consumers |
| AI provider and model | **OPEN** | repo owner |
| Concrete request/result/proposal/snapshot schemas | **OPEN** | youssef + consumers |
| Check catalogue and lab inventory | **OPEN** | scanner owners |
| Deadline (16 weeks is only an assumption) | **OPEN** | repo owner |
| GitHub usernames and CODEOWNERS mapping | **OPEN** | repo owner |
| Override governance and member acknowledgement | **OPEN** | repo owner |
| CI ownership enforcement and branch protection | **OPEN** | repo owner + youssef |
| Windows lab topology and test identities | **OPEN** | yahya + noureldin |

## 10. Limits of these guards

The ownership checker and pre-commit hook are local, best-effort guards. They can
be bypassed with shell access, `--no-verify`, a changed hook path, or a direct
push. They do not sandbox AI tools or replace code review.

Recommended repository settings, which must be configured on GitHub by the repo
owner:

- allow direct pushes, but protect `main` from force-push and deletion;
- require the CI check and a passing ownership check;
- require review for shared or protected paths, or enforce it with
  `CODEOWNERS`;
- add `CODEOWNERS` once GitHub usernames are known;
- keep secrets out of CI and use least-privilege tokens;
- review changes to `AGENTS.md`, `.github/`, `.githooks/`, `tools/` and
  `docs/ownership.json` as security-sensitive.
