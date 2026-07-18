# pr-review-bot

A sample Python app (cart + inventory) plus an automated PR review bot that runs in GitHub Actions.

- `app/` — application code under review
- `tests/` — application test suite
- `bot/` — the PR review engine (explore → plan → reviewers → report)
- `bot_tests/` — TDD tests for the bot itself
- `.claude/agents/` — Claude Code subagent definitions used during development
- `docs/` — review logic, architecture, context strategy, submission

Run tests: `pytest tests/ bot_tests/`
