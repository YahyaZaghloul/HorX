# Active Directory lane

**Shared owners: Yahya Mohamed (`yahya`) and NourEldin (`noureldin`).**

Read the root [AGENTS.md](../../AGENTS.md) first. It is binding.

- Lane: `scanners/ad/`, `tests/ad/`, `tests/fixtures/ad/`, `docs/coverage.md`.
- Agree the internal task split together. There is no exclusive per-check
  assignment; review each other's changes.
- AD is read-only: no credential dumping, password spraying, or directory
  changes.
- Preserve stable object identity, query provenance, applicable policy,
  timestamp limits, access gaps and collection failures.
- A flag is not proof of compromise, an empty password, or recovered plaintext.
  Unknown enforcement is `inconclusive`, not clean.
- Use only an isolated, snapshot-capable Windows lab with synthetic accounts and
  least-privilege identities. Do not commit real directory exports or secrets.
- Do not auto-scan hosts discovered by the Web engine. Discovery is separate
  from authorization.

Run the ownership check and tests before every commit.
