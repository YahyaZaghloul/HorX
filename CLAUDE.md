@AGENTS.md

## Claude Code

The imported [AGENTS.md](AGENTS.md) is binding. Confirm the member with
`git config --local horx.member` before editing; never guess.

Claude-specific settings must not weaken the root rules. Keep personal settings
in `CLAUDE.local.md` (ignored) or user settings. Do not commit generated
settings, hooks that bypass the ownership check, or changes to protected paths.
