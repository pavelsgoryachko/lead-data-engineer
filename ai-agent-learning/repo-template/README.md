# my-project

<!-- One paragraph: what it does, for whom. -->

## Quick start

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pre-commit install
pytest
```

## Working with AI agents

This repo is set up for AI-assisted development (Claude Code and other agents):

| File / folder | Purpose |
|---------------|---------|
| `AGENTS.md` | Always-on instructions for any coding agent |
| `CLAUDE.md` | Imports `AGENTS.md` + Claude Code specifics |
| `REVIEW.md` | What AI code review should flag / skip |
| `.claude/settings.json` | Shared permissions + hooks (format on edit, quality gate) |
| `.claude/rules/` | Rules that load only for matching paths |
| `.claude/skills/` | Team procedures: `/implement-spec`, `/write-tests`, `/create-pr`, `/new-adr` |
| `.claude/agents/` | Subagents: `code-reviewer`, `test-writer` |
| `docs/specs/`, `docs/adr/` | Specs agents implement from; architecture decisions |
| `.github/` | CI, Claude review workflows, issue/PR templates, CODEOWNERS, Dependabot |

See [CONTRIBUTING.md](CONTRIBUTING.md) for the development workflow.
