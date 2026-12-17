# AGENTS.md

Instructions for AI coding agents (Claude Code, Copilot, Codex, Cursor, ...).
Humans: see README.md and CONTRIBUTING.md. Keep this file short: facts an agent
needs in EVERY session. Procedures go in `.claude/skills/`, area-specific rules in
`.claude/rules/`.

## Project
<!-- 2-3 lines: what this repo does and who uses it. -->
my-project: <one-line description>.

## Commands
- Setup: `python -m venv .venv && source .venv/bin/activate && pip install -e ".[dev]" && pre-commit install`
- Format + lint: `ruff format . && ruff check --fix .`
- Type check: `mypy`
- Tests: `pytest` (coverage gate 85%)
- Everything CI runs: `pre-commit run --all-files && pytest`

A task is done only when the last command passes. Show its output as evidence.

## Layout
- `src/my_project/` - application code
- `tests/` - unit tests, mirror the `src/` structure
- `docs/specs/` - feature specs; read the spec before implementing a feature
- `docs/adr/` - architecture decisions; do not contradict or edit an accepted ADR, add a new one

## Conventions
- Small, focused changes; one feature or fix per branch and PR.
- Every behaviour change comes with a test.
- Branches: `feat/...`, `fix/...`, `chore/...`. Commits: Conventional Commits.
- Config through environment variables; never hard-code credentials.

## Never
- Commit secrets, `.env` files or real customer data.
- Disable, skip or delete a failing test to make CI green.
- Push to `main` or force-push a shared branch.
