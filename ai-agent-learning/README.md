# AI Agent Learning Path (starting with Claude Code)

Goal: learn to **use** an AI coding agent (Claude Code) and to **build** your own agent,
then ship it the way a lead engineer would: local quality gates, CI/CD on GitHub,
human + AI code review, and a clean pull request to merge.

Everything here links to **free, official, publicly available** material first
(Anthropic Academy, Claude Code docs, Anthropic engineering blog, Anthropic GitHub repos).

## How to use this folder

Work through the guides in order. Each one ends with a hands-on exercise on the
runnable [`example-agent/`](example-agent/) project.

| # | Guide | You will learn |
|---|-------|----------------|
| 0 | [Learning path & official courses](00-learning-path.md) | What to study, in which order, and where |
| 1 | [Claude Code: setup and daily workflow](01-claude-code.md) | CLAUDE.md, plan mode, hooks, skills, subagents, permissions |
| 2 | [Build an agent](02-build-an-agent.md) | Workflows vs agents, the agent loop, tool design, the 4 ways to build |
| 3 | [CI/CD pipeline on GitHub](03-ci-cd-pipeline.md) | pre-commit, formatting, linting, type checks, unit tests, coverage, build |
| 4 | [Code review](04-code-review.md) | AI review with Claude, human review checklist, quality and patterns |
| 5 | [Pull request & merge](05-pull-request.md) | Branching, PR template, branch protection, merge strategy |
| 6 | [Organizing a repo for AI agents](06-repo-template-guide.md) | AGENTS.md/CLAUDE.md, rules, skills, subagents, hooks, GitHub setup; uses [`repo-template/`](repo-template/) |

## The pipeline at a glance

This is the end-to-end flow the guides build up. It follows the stages Anthropic
recommends in the Claude Code docs ("give Claude a check to run", "enforce the
rules that can't have exceptions", review by "someone who didn't write the code")
plus standard GitHub practice.

```mermaid
flowchart LR
    A[Plan<br/>issue + plan mode] --> B[Code<br/>Claude Code + you]
    B --> C{Local gate<br/>hooks + pre-commit}
    C -- fail --> B
    C -- pass --> D[Push branch<br/>open PR]
    D --> E{CI<br/>lint, types, tests,<br/>coverage, build}
    E -- fail --> B
    E -- pass --> F{Review<br/>Claude code review<br/>+ security review<br/>+ human approval}
    F -- changes requested --> B
    F -- approved --> G[Merge<br/>squash into main]
    G --> H[Release / deploy<br/>optional CD]
```

| Stage | Where it runs | Tooling in this repo |
|-------|---------------|----------------------|
| Plan | Claude Code | Plan mode, issue, `CLAUDE.md` |
| Code | Your machine | Claude Code + `PostToolUse` format hook |
| Local gate | Your machine | `Stop` hook + `pre-commit` (hygiene, gitleaks, Ruff, mypy, pytest) |
| CI | GitHub Actions | `ci.yml`: pre-commit → test matrix → build |
| AI review | GitHub Actions | `claude-code-review.yml`, `claude-security-review.yml`, `@claude` |
| Human review | GitHub | PR template, `REVIEW.md`, CODEOWNERS, branch protection |
| Merge | GitHub | Required checks + 1 approval, squash merge |

## Folder layout

```text
ai-agent-learning/
├── README.md                  # this file
├── 00-learning-path.md ... 06-repo-template-guide.md
├── repo-template/             # copy-ready skeleton for a new AI-agent-friendly repository
└── example-agent/             # runnable project; copy it to a new repo to practise
    ├── CLAUDE.md              # project memory for Claude Code
    ├── REVIEW.md              # rules for AI code review
    ├── .claude/               # Claude Code settings + hooks (format, quality gate)
    ├── .github/               # CI, Claude review, security review, @claude, PR template
    ├── .pre-commit-config.yaml
    ├── pyproject.toml         # Ruff, mypy, pytest, coverage config
    ├── src/data_quality_agent # the agent (manual tool-use loop on the Claude API)
    ├── tests/                 # unit tests (Claude is faked, no API calls)
    └── sample_data/orders.csv # intentionally dirty data for the agent to find
```

The CI for the example also runs live in this repository:
[`.github/workflows/ai-agent-example-ci.yml`](../.github/workflows/ai-agent-example-ci.yml)
(triggered only when files under `ai-agent-learning/example-agent/` change).
