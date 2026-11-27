# Core backend

**Owner: Youssef Ashraf (`youssef`).** See [AGENTS.md](../AGENTS.md).

Own APIs, PostgreSQL persistence/migrations, access control, scope, credential
resolution, evidence services, job scheduling/progress/cancellation, ingestion,
coverage and retest lifecycle. Implement the independent allowlist/schema/policy
checks for AI proposals and bind approval to the exact actor/project/scope/checks,
limits, plan version and expiry. Never trust frontend/model claims of approval.

Workers execute authorized scanner adapters outside HTTP request handlers. Keep
resource budgets, network boundaries, idempotency, timeouts and cleanup explicit.
No raw secrets in broker payloads. Late/replayed or cancelled jobs cannot silently
restart. Lost authentication/permissions and skipped/failed checks are not clean.

First slice: one real Web and one real read-only AD result via the same API and the
manual terminal. Include an unauthorized proposal and an altered-approved-plan
test. The terminal consumer is protected with no member owner; coordinate its
interface through the shared contracts.

Tests: `tests/core/`, `tests/integration/`; cooperate with the protected AI
boundary tests. Concrete schemas and application behavior remain unimplemented.
See [architecture](../../ARCHITECTURE.md) and [integration](../../docs/integration.md).
