# Backend

**Owner: Youssef Ashraf (`youssef`).** Read the lane rules in
[AGENTS.md](AGENTS.md) and the root [AGENTS.md](../AGENTS.md).

Planned Python/FastAPI services under `core/`: authentication and project access,
target/scope policy, credential references, scan jobs, evidence/results, lifecycle,
audit and the deterministic AI plan validation/approval/execution boundary.
No backend implementation or dependency manifest exists yet.

The terminal, AI and reporting modules outside this component are protected with
no member owner; who runs and reviews them is OPEN. Youssef provides authorized
snapshots and artifact-access services; consuming those APIs does not make a
consumer a backend owner. Scanners return typed observations rather than writing
database rows directly.

See [architecture](../ARCHITECTURE.md), [plan](../PLAN.md),
[integration](../docs/integration.md), [AI policy](../docs/ai-automation.md) and
[ownership](../docs/ownership.json).
