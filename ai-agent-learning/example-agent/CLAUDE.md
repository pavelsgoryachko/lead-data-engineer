# data-quality-agent

Small Claude agent (Python, Anthropic SDK) that profiles CSV files and reports data-quality issues.

## Commands
- Install: `pip install -e ".[dev]" && pre-commit install`
- Check everything (run before saying a task is done): `pre-commit run --all-files && pytest -q`
- Run the agent: `dq-agent "Is orders.csv ready to load?" --data-dir sample_data -v`

## Layout
- `src/data_quality_agent/tools.py` - tool functions + JSON schemas (no API calls here)
- `src/data_quality_agent/agent.py` - the agent loop (Messages API, manual tool loop)
- `tests/` - unit tests; the Claude client is faked in `tests/conftest.py`, tests never call the API

## Conventions
- Every new tool needs: a function, a `strict: True` schema in `TOOL_SCHEMAS`, a registry entry, tests.
- Tool functions must resolve paths through `_safe_path` (no reads outside the data dir).
- Tool failures raise `ToolError`; the loop sends them back to Claude with `is_error: true`.
- Keep coverage >= 90% (enforced by pytest). Strict mypy must pass.

## Gotchas
- Append the full `response.content` to `messages`, never only the text.
- All `tool_result` blocks of one turn go back in ONE user message.
