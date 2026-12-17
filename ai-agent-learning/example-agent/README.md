# data-quality-agent (example)

A small Claude agent that profiles CSV files and reports data-quality issues
(nulls, duplicate keys, out-of-range values) with suggested fixes. It is the
hands-on project for the [AI agent learning path](../README.md).

## Quick start

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest                                    # runs without an API key (Claude is faked)

export ANTHROPIC_API_KEY=...              # or sign in with the `ant` CLI
dq-agent "Is orders.csv ready to load? Check keys and amounts." -v
```

## What is where

| Path | What |
|------|------|
| `src/data_quality_agent/agent.py` | The agent loop on the Claude Messages API |
| `src/data_quality_agent/tools.py` | Tools (pure Python) + their JSON schemas |
| `tests/` | Unit tests for tools and the loop |
| `sample_data/orders.csv` | Deliberately dirty data |
| `CLAUDE.md`, `REVIEW.md`, `.claude/` | Claude Code memory, review rules, hooks |
| `.pre-commit-config.yaml`, `pyproject.toml` | Local quality gate + tool config |
| `.github/` | CI, Claude review, security review, `@claude`, PR template |

To use the pre-commit hooks and the `.github/` workflows, copy this folder to the
root of a new repository (see [guide 3](../03-ci-cd-pipeline.md)).
