from __future__ import annotations

import json
from pathlib import Path

import pytest

from data_quality_agent.tools import (
    TOOL_SCHEMAS,
    ToolError,
    describe_csv,
    execute_tool,
    list_csv_files,
    profile_column,
)


def test_list_csv_files(data_dir: Path) -> None:
    assert list_csv_files(data_dir) == {"files": ["orders.csv"]}


def test_describe_csv(data_dir: Path) -> None:
    result = describe_csv(data_dir, "orders.csv")
    assert result["row_count"] == 8
    assert result["columns"][0] == "order_id"


def test_profile_numeric_column_finds_nulls_and_negative(data_dir: Path) -> None:
    result = profile_column(data_dir, "orders.csv", "amount")
    assert result["type"] == "numeric"
    assert result["null_count"] == 1
    assert result["min"] == -15.0


def test_profile_key_column_finds_duplicates(data_dir: Path) -> None:
    result = profile_column(data_dir, "orders.csv", "order_id")
    assert result["duplicate_count"] == 1


def test_profile_text_column(data_dir: Path) -> None:
    result = profile_column(data_dir, "orders.csv", "status")
    assert result["type"] == "text"
    assert result["top_values"][0] == ["shipped", 4] or result["top_values"][0] == ("shipped", 4)


def test_unknown_column_raises(data_dir: Path) -> None:
    with pytest.raises(ToolError, match="not found"):
        profile_column(data_dir, "orders.csv", "missing")


@pytest.mark.parametrize(
    ("path", "message"),
    [
        ("../pyproject.toml", "outside"),
        ("../../README.md", "outside"),
        ("orders.txt", "Only .csv"),
        ("nope.csv", "does not exist"),
    ],
)
def test_path_guard(data_dir: Path, path: str, message: str) -> None:
    with pytest.raises(ToolError, match=message):
        describe_csv(data_dir, path)


def test_execute_tool_returns_json(data_dir: Path) -> None:
    payload = json.loads(execute_tool(data_dir, "describe_csv", {"path": "orders.csv"}))
    assert payload["row_count"] == 8


def test_execute_unknown_tool(data_dir: Path) -> None:
    with pytest.raises(ToolError, match="Unknown tool"):
        execute_tool(data_dir, "drop_table", {})


def test_execute_tool_bad_arguments(data_dir: Path) -> None:
    with pytest.raises(ToolError, match="Invalid input"):
        execute_tool(data_dir, "describe_csv", {"wrong": "x"})


def test_execute_tool_unreadable_file(tmp_path: Path) -> None:
    (tmp_path / "bad.csv").write_bytes(b"\xff\xfe\x00bad")
    with pytest.raises(ToolError, match="Could not read"):
        execute_tool(tmp_path, "describe_csv", {"path": "bad.csv"})


def test_every_schema_has_an_implementation(data_dir: Path) -> None:
    for schema in TOOL_SCHEMAS:
        assert schema["input_schema"]["additionalProperties"] is False
        # Unknown tools raise "Unknown tool"; known ones fail differently or succeed.
        try:
            execute_tool(data_dir, schema["name"], {})
        except ToolError as exc:
            assert "Unknown tool" not in str(exc)
