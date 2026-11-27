# Tests

Run the standard-library planning/scaffold and ownership suites from the repository
root:

```bash
python3 -m unittest discover -s tests -p 'test_*.py' -v
python3 tools/check_ownership.py --validate-rules
```

They check component paths, confirmed ownership, canonical planning metadata, local
links, ignored secret/runtime paths, and the ownership checker's block/rename/merge
behavior. They do not test implemented scanners, AI, backend or CLI behavior. Add
real tests alongside each implementation.

Areas:

- `tests/core/`: Youssef.
- `tests/web/`, `tests/fixtures/web/`: Yahya + Ahmed.
- `tests/ad/`, `tests/fixtures/ad/`: Yahya + NourEldin.
- `tests/integration/`: all four.
- `tests/frontend/`, `tests/ai/`, `tests/reporting/`: protected, no member owner;
  who runs and reviews is OPEN.
- `tests/test_*.py`: protected repository guard tests.

Each check needs vulnerable/clean/error/incomplete cases. Shared tests cover scope,
authorization, credentials, cancellation, false resolution, untrusted terminal text,
AI proposal validation, exact approval binding, privacy and manual fallback. Live
active/AD evaluation runs belong in isolated authorized labs, not public PR CI.
See [AGENTS.md](../AGENTS.md) and [ownership](../docs/ownership.json).
