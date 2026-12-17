# 2. Build an agent

Official references: [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents),
[Building agents with the Claude Agent SDK](https://www.anthropic.com/engineering/building-agents-with-the-claude-agent-sdk),
[Writing effective tools for agents](https://www.anthropic.com/engineering/writing-tools-for-agents),
[Effective context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents).

## 2.1 Do you need an agent at all?

Anthropic's first rule is **start with the simplest thing that works** and add
complexity only when it clearly improves results.

| Level | What it is | Example (data engineering) |
|-------|------------|----------------------------|
| Single LLM call | One prompt, one answer | Summarise a failed Airflow log |
| Workflow | Code decides the steps; the LLM fills them in | Extract schema → generate DDL → validate with a linter |
| Agent | The LLM decides which tool to call next, in a loop, until done | "Find why yesterday's load has fewer rows and propose a fix" |

Build an agent only when the task is multi-step, hard to specify upfront, worth
the extra cost/latency, and errors can be caught (tests, review, rollback).

### Workflow patterns (from *Building effective agents*)

| Pattern | Idea |
|---------|------|
| Prompt chaining | Fixed sequence of LLM steps, with checks between them |
| Routing | Classify the input, send it to a specialised prompt/model |
| Parallelization | Run independent sub-tasks at once, or vote on one answer |
| Orchestrator-workers | One LLM splits the task, workers do the parts |
| Evaluator-optimizer | One LLM generates, another critiques, repeat |

## 2.2 The agent loop

Every agent - Claude Code included - is this loop:

```text
gather context  →  take action (call a tool)  →  verify the result  →  repeat
```

With the Claude Messages API it looks like this
([example-agent/src/data_quality_agent/agent.py](example-agent/src/data_quality_agent/agent.py)):

```python
messages = [{"role": "user", "content": question}]
for turn in range(max_turns):                     # 1. always cap the loop
    response = client.beta.messages.create(model=..., tools=TOOL_SCHEMAS, messages=messages, ...)
    messages.append({"role": "assistant", "content": response.content})  # 2. keep ALL blocks
    if response.stop_reason == "tool_use":
        results = [run(block) for block in response.content if block.type == "tool_use"]
        messages.append({"role": "user", "content": results})           # 3. one message, all results
        continue
    return final_text(response)                    # 4. end_turn → answer
```

Rules the example follows (and its tests check):

- Cap the number of turns, so a confused agent cannot loop forever.
- Append the **full** `response.content` back, not only the text.
- Return **all** tool results of a turn in **one** user message.
- When a tool fails, send the error back with `is_error: true`; Claude usually recovers.
- Handle `stop_reason` values explicitly: `tool_use`, `end_turn`, `pause_turn`,
  `max_tokens`, `refusal`.
- Treat tool input from the model as untrusted (see `_safe_path` in
  [tools.py](example-agent/src/data_quality_agent/tools.py)).

## 2.3 Designing tools (from *Writing effective tools for agents*)

- **Few, well-named tools** that match how a person would do the task
  (`profile_column`, not `run_sql_query_generic`).
- **Descriptions are prompts.** Say what the tool does, when to use it, and what
  the arguments mean.
- **Strict schemas** (`strict: true`, `additionalProperties: false`) so the input
  always matches.
- **Return meaningful, compact results** (JSON with only what is needed) and
  **helpful errors** ("Column 'price' not found. Available: [...]").
- Keep tool code free of LLM code, so it is unit-testable on its own.

## 2.4 Four ways to build a Claude agent

| Approach | You write | Good for |
|----------|-----------|----------|
| **Messages API, manual loop** (this example) | The loop + tools | Learning; full control, approvals, custom logging |
| **Messages API, Tool Runner** (`client.beta.messages.tool_runner`) | Only the tool functions | Your own tools without writing the loop |
| **[Claude Agent SDK](https://code.claude.com/docs/en/agent-sdk/overview)** (`claude-agent-sdk`) | A prompt + options | Claude Code's harness as a library: built-in file, bash, search tools, subagents, hooks |
| **Managed Agents** (Claude Platform, beta) | Agent config + your tools | Anthropic hosts the loop and a sandbox; long-running, scheduled agents |

Start with the manual loop to understand the mechanics, then move to the Agent SDK
or Managed Agents for real projects.

## 2.5 The example: data-quality agent

A small agent that answers questions like *"Is orders.csv ready to load into the
warehouse?"* by profiling CSV columns (nulls, duplicates, ranges) and reporting
issues with suggested fixes. The sample file contains a duplicate order, a null
amount, a null customer, a negative amount and inconsistent status casing.

```bash
cd ai-agent-learning/example-agent
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest                                   # 24 tests, no API key needed

export ANTHROPIC_API_KEY=...             # or sign in with the `ant` CLI
dq-agent "Is orders.csv ready to load? Check keys and amounts." -v
```

The agent uses `claude-opus-5-5` by default (`--model` to change). It sends
`fallbacks="default"` (server-side fallback beta) so that if a safety classifier
declines a request, the API retries it on a fallback model instead of just stopping.

## Exercises

1. **Read the loop.** Follow one question through `agent.py` and `tools.py`.
   Which test proves tool results go back in one message?
2. **Add a tool** `check_date_format(path, column, fmt)` that counts values not
   matching a date format. Function + strict schema + registry entry + tests.
   Ask Claude Code to do it in plan mode first, then review its plan.
3. **Add a guard**: refuse files bigger than N MB with a clear `ToolError`.
4. **Evaluate**: write 5 questions with known answers about `orders.csv`, run the
   agent on each, and score the answers. This is the start of an eval set.
5. **Port it** to the Tool Runner or the Agent SDK and compare the code size.
