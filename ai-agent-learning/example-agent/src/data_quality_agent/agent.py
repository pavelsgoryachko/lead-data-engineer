"""A minimal data-quality agent built on the Claude Messages API.

The agent loop is written by hand on purpose, so you can see every step
(see ../../../02-build-an-agent.md):

    1. send the conversation + tool schemas to Claude
    2. if Claude asks for tools -> run them, append the results, go to 1
    3. if Claude is done -> return its final text

In production you may prefer the SDK's Tool Runner, the Claude Agent SDK,
or Managed Agents; this loop is the thing they all automate.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Literal

import anthropic
from anthropic.types.beta import (
    BetaMessage,
    BetaMessageParam,
    BetaToolResultBlockParam,
)

from data_quality_agent.tools import TOOL_SCHEMAS, ToolError, execute_tool

logger = logging.getLogger(__name__)

DEFAULT_MODEL = "claude-opus-5-5"
FALLBACK_BETA = "server-side-fallback-2026-07-01"

Effort = Literal["low", "medium", "high", "xhigh", "max"]

SYSTEM_PROMPT = """\
You are a data-quality assistant for a data engineering team.
Answer the user's question about the CSV files you can access.
Use the tools to look at the data; never guess column names or numbers.
Finish with a short report: what you checked, the issues you found
(nulls, duplicates in key columns, out-of-range values), and a suggested fix
for each issue."""


class AgentError(RuntimeError):
    """The agent could not produce an answer."""


@dataclass
class AgentResult:
    answer: str
    turns: int
    tool_calls: list[str] = field(default_factory=list)


class DataQualityAgent:
    def __init__(
        self,
        data_dir: Path,
        client: anthropic.Anthropic | None = None,
        model: str = DEFAULT_MODEL,
        max_turns: int = 10,
        effort: Effort = "medium",
    ) -> None:
        self.data_dir = data_dir
        # Anthropic() reads ANTHROPIC_API_KEY (or an `ant auth login` profile).
        self.client = client if client is not None else anthropic.Anthropic()
        self.model = model
        self.max_turns = max_turns
        self.effort = effort

    def _call_claude(self, messages: list[BetaMessageParam]) -> BetaMessage:
        return self.client.beta.messages.create(
            model=self.model,
            max_tokens=16000,
            system=SYSTEM_PROMPT,
            tools=TOOL_SCHEMAS,
            messages=messages,
            output_config={"effort": self.effort},
            # If a safety classifier declines, the API retries on a fallback
            # model inside the same call instead of just stopping.
            betas=[FALLBACK_BETA],
            fallbacks="default",
        )

    def _run_tools(self, response: BetaMessage) -> tuple[list[str], BetaMessageParam]:
        """Execute every tool_use block and build ONE user message of results."""
        names: list[str] = []
        results: list[BetaToolResultBlockParam] = []
        for block in response.content:
            if block.type != "tool_use":
                continue
            names.append(block.name)
            tool_input: dict[str, Any] = dict(block.input) if isinstance(block.input, dict) else {}
            try:
                content = execute_tool(self.data_dir, block.name, tool_input)
                results.append({"type": "tool_result", "tool_use_id": block.id, "content": content})
            except ToolError as exc:
                # Report the failure to Claude instead of crashing: it can
                # usually recover (e.g. pick an existing column name).
                results.append(
                    {
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": str(exc),
                        "is_error": True,
                    }
                )
        return names, {"role": "user", "content": results}

    def run(self, question: str) -> AgentResult:
        messages: list[BetaMessageParam] = [{"role": "user", "content": question}]
        tool_calls: list[str] = []

        for turn in range(1, self.max_turns + 1):
            response = self._call_claude(messages)
            logger.info("turn=%s stop_reason=%s", turn, response.stop_reason)

            if response.stop_reason == "refusal":
                raise AgentError("Claude declined this request.")
            if response.stop_reason == "max_tokens":
                raise AgentError("Response hit max_tokens; ask a narrower question.")

            # Always append the FULL content (thinking + tool_use blocks), not
            # only the text: the API needs it to continue the conversation.
            messages.append({"role": "assistant", "content": response.content})

            if response.stop_reason == "tool_use":
                names, tool_message = self._run_tools(response)
                tool_calls.extend(names)
                messages.append(tool_message)
                continue

            if response.stop_reason == "pause_turn":
                continue  # server paused a long turn; send it back to resume

            answer = "\n".join(b.text for b in response.content if b.type == "text")
            return AgentResult(answer=answer.strip(), turns=turn, tool_calls=tool_calls)

        raise AgentError(f"No answer after {self.max_turns} turns.")
