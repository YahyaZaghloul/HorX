# Web scanner

**Owners: Yahya Mohamed and Ahmed Amr.** Read [AGENTS.md](AGENTS.md).

| Owner | Work |
| --- | --- |
| Yahya Mohamed | ZAP adapter/parser, bounded discovery, login/session verification, selected reflected-XSS, SQL-injection and traversal checks |
| Ahmed Amr | Baseline configuration/exposure/CORS, curated Nuclei adapter/parser, selected TLS checks later |
| Both | One entry point, profiles, stable finding identity, source-preserving overlaps and integration tests |

Ahmed owns **only** this Web baseline/Nuclei work. He does not own the terminal,
AI, reporting, backend or AD. Yahya owns the ZAP/active/authentication track and
shares AD with NourEldin. Youssef supplies shared backend services. Start with a
narrow check set and one real end-to-end result before expanding breadth.

Planned paths: `adapters/zap.py`, `adapters/nuclei.py`, corresponding `parsers/`,
`checks/configuration/`, `checks/active/`, `authentication.py`, shared entry point,
`profiles.py` and finding identity. These are proposed files, not implemented
modules. Keep tests in `tests/web/` and sanitized fixtures in `tests/fixtures/web/`.

Active checks require explicit opt-in and approved scope. Session loss is a coverage
gap. HTTP 200, a banner or reflected text alone is not proof of exploitation.
Retain evidence and source versions. See [coverage](../../docs/coverage.md) and
[ownership](../../docs/ownership.json).
