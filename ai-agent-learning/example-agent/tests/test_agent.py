from __future__ import annotations

from pathlib import Path

import pytest

from data_quality_agent.agent import AgentError, DataQualityAgent
from data_quality_agent.cli import main

from .conftest import FakeClient, make_message


def _tool_use(tool_id: str, name: str, tool_input: dict[str, str]) -> dict[str, object]:
    return {"type": "tool_use", "id": tool_id, "name": name, "input": tool_input}


def _text(text: str) -> dict[str, str]:
    return {"type": "text", "text": text}


def test_agent_runs_tools_then_answers(data_dir: Path) -> None:
    client = FakeClient(
        [
            make_message("tool_use", [_tool_use("t1", "list_csv_files", {})]),
            make_message(
                "tool_use",
                [
                    # Two parallel tool calls in one turn.
                    _tool_use("t2", "describe_csv", {"path": "orders.csv"}),
                    _tool_use("t3", "profile_column", {"path": "orders.csv", "column": "amount"}),
                ],
            ),
            make_message("end_turn", [_text("orders.csv has 1 null amount.")]),
        ]
    )
    agent = DataQualityAgent(data_dir, client=client)  # type: ignore[arg-type]

    result = agent.run("Check orders.csv")

    assert result.answer == "orders.csv has 1 null amount."
    assert result.turns == 3
    assert result.tool_calls == ["list_csv_files", "describe_csv", "profile_column"]
    # All results of one turn go back in ONE user message.
    last_request = client.calls[2]["messages"]
    tool_results = last_request[-1]["content"]
    assert [r["tool_use_id"] for r in tool_results] == ["t2", "t3"]


def test_tool_error_is_reported_to_claude(data_dir: Path) -> None:
    client = FakeClient(
        [
            make_message(
                "tool_use",
                [_tool_use("t1", "profile_column", {"path": "orders.csv", "column": "price"})],
            ),
            make_message("end_turn", [_text("The column is called amount.")]),
        ]
    )
    agent = DataQualityAgent(data_dir, client=client)  # type: ignore[arg-type]

    agent.run("Profile price")

    error_result = client.calls[1]["messages"][-1]["content"][0]
    assert error_result["is_error"] is True
    assert "not found" in error_result["content"]


def test_request_uses_model_tools_and_fallbacks(data_dir: Path) -> None:
    client = FakeClient([make_message("end_turn", [_text("ok")])])
    DataQualityAgent(data_dir, client=client, model="claude-sonnet-5-5").run("hi")  # type: ignore[arg-type]
    call = client.calls[0]
    assert call["model"] == "claude-sonnet-5-5"
    assert {t["name"] for t in call["tools"]} == {
        "list_csv_files",
        "describe_csv",
        "profile_column",
    }
    assert call["fallbacks"] == "default"


def test_pause_turn_is_resumed(data_dir: Path) -> None:
    client = FakeClient(
        [make_message("pause_turn", [_text("working")]), make_message("end_turn", [_text("done")])]
    )
    result = DataQualityAgent(data_dir, client=client).run("q")  # type: ignore[arg-type]
    assert result.answer == "done"


@pytest.mark.parametrize(
    ("stop_reason", "message"), [("refusal", "declined"), ("max_tokens", "max_tokens")]
)
def test_bad_stop_reasons_raise(data_dir: Path, stop_reason: str, message: str) -> None:
    client = FakeClient([make_message(stop_reason, [])])
    with pytest.raises(AgentError, match=message):
        DataQualityAgent(data_dir, client=client).run("q")  # type: ignore[arg-type]


def test_max_turns_guard(data_dir: Path) -> None:
    looping = [
        make_message("tool_use", [_tool_use(f"t{i}", "list_csv_files", {})]) for i in range(3)
    ]
    agent = DataQualityAgent(data_dir, client=FakeClient(looping), max_turns=3)  # type: ignore[arg-type]
    with pytest.raises(AgentError, match="No answer after 3 turns"):
        agent.run("q")


def test_cli_prints_answer(
    data_dir: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    client = FakeClient([make_message("end_turn", [_text("All good.")])])
    monkeypatch.setattr("data_quality_agent.agent.anthropic.Anthropic", lambda: client)
    assert main(["Is it clean?", "--data-dir", str(data_dir)]) == 0
    assert "All good." in capsys.readouterr().out


def test_cli_reports_agent_error(
    data_dir: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    client = FakeClient([make_message("refusal", [])])
    monkeypatch.setattr("data_quality_agent.agent.anthropic.Anthropic", lambda: client)
    assert main(["q", "--data-dir", str(data_dir)]) == 1
    assert "declined" in capsys.readouterr().err
