# Web scanner lane

**Shared owners: Yahya Mohamed (`yahya`) and Ahmed Amr (`ahmed`).**

Read the root [AGENTS.md](../../AGENTS.md) first. It is binding.

| Member | Files |
| --- | --- |
| `ahmed` | `adapters/nuclei.py`, `parsers/nuclei.py`, `checks/configuration/` |
| `yahya` | `adapters/zap.py`, `parsers/zap.py`, `authentication.py`, `checks/active/` |
| both | other `scanners/web/` files, `tests/web/`, `tests/fixtures/web/` |

Ahmed owns only the Web baseline: headers/cookies, sensitive files, directory
listing, verbose errors, CORS, curated Nuclei, later TLS. He does not own the
terminal, AI, reporting or backend.

Yahya owns the ZAP adapter/parser, authentication, bounded discovery, reflected
XSS, SQL injection and path traversal, and shares AD with NourEldin.

Shared files require coordination before editing. Do not add a second entry
point, duplicate finding identity, or reformat the other owner's files. Keep
source observations when tools overlap. Active checks are opt-in and
scope-bound. A 200 response, banner or reflection is not proof. Session loss and
failed checks are coverage gaps, not clean results.
