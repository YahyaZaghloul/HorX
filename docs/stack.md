# Recommended technology stack

Versions, licensing and compatibility must be reviewed, tested and locked. None
of these runtime dependencies is installed or validated by this planning
scaffold.

| Part | Proposed stack | Owner |
| --- | --- | --- |
| Backend | Python, FastAPI, Pydantic, Uvicorn | Youssef Ashraf |
| Database | PostgreSQL, SQLAlchemy, Alembic | Youssef Ashraf |
| Jobs and policy | Celery, Redis, deterministic validation/approval gate | Youssef Ashraf |
| Terminal | Python, Typer, Rich, prompt_toolkit, HTTPX | Protected; no member owner (OPEN reviewer) |
| AI assistance | Provider-neutral adapter, typed proposals, evidence-linked advice, manual fallback | Protected; no member owner (OPEN reviewer); backend enforcement by Youssef Ashraf |
| Report presentation | JSON, Jinja2 HTML, ReportLab PDF | Protected; no member owner (OPEN reviewer) |
| Web | Python adapters/parsers, ZAP Automation Framework, curated Nuclei | Yahya Mohamed + Ahmed Amr |
| AD | Python/ldap3, read-only rules, bounded protocol integrations, isolated Windows lab | Yahya Mohamed + NourEldin |
| Quality | unittest scaffold; pytest/Ruff and CLI subprocess/PTY integration tests as code arrives | Each module owner |
| Delivery | uv, pinned tools/templates/images, Docker Engine/Compose, GitHub Actions | Youssef Ashraf coordinates; each owner supplies requirements/tests |

No browser GUI, Node build, Playwright, Kubernetes, graph database or autonomous
agent shell is required for MVP. HTML reports are optional exports, not a browser
app. Remote CLI/API traffic needs TLS verification; database/broker stay private.
Review Redis and scanner licensing. Optional PingCastle needs its own
platform/license check.
