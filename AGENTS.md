# AGENTS.md

All AI coding agents working in this repository follow the rules in [CLAUDE.md](CLAUDE.md): stack, commands, layout, coding rules and the definition of done.

Short version:

- Run `uv run ruff format`, `uv run ruff check`, `uv run djlint . --check` and `uv run pytest` before proposing a change.
- No secrets in code or tests. Stripe runs in test mode only.
- Bug fixes start with a failing test. Never skip or delete tests to get CI green.
- One concern per branch and PR. Never push to `main`.
