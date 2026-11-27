# Backend lane

**Owner: Youssef Ashraf (`youssef`).**

Read the root [AGENTS.md](../AGENTS.md) first. It is binding.

- Lane: `backend/` and `tests/core/`.
- Own API, data and migrations, project access, scope, credentials, jobs,
  evidence, AI-plan validation and approval, lifecycle, retest, snapshots,
  runtime and CI.
- Scanners never write database rows. Reports never query the database
  directly. The client and model are untrusted; policy is deny-by-default.
- Do not edit `frontend/`, `scanners/`, shared Web/AD files, protected docs,
  `.github/`, `.githooks/`, `tools/`, or repository tests without the owner and
  the override process.
- Backend contract changes need review from every affected consumer before
  merge.

Run the ownership check and tests before every commit.
