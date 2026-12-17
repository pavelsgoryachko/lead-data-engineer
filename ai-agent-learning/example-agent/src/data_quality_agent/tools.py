"""Tools the agent can call.

Each tool is a plain Python function plus a JSON schema that tells Claude
when and how to call it. The functions are deliberately free of any Claude
code, so they can be unit-tested on their own.

Security note: every tool resolves paths through ``_safe_path`` so the model
can only read CSV files inside the configured data directory (no ``../``
escapes). Treat everything the model sends as untrusted input.
"""

from __future__ import annotations

import csv
import json
from collections import Counter
from collections.abc import Callable
from pathlib import Path
from typing import Any

from anthropic.types.beta import BetaToolParam

MAX_ROWS = 100_000  # hard cap so a huge file cannot exhaust memory


class ToolError(Exception):
    """An error that is reported back to Claude as ``is_error: true``."""


def _safe_path(data_dir: Path, relative: str) -> Path:
    """Resolve ``relative`` inside ``data_dir`` or raise ``ToolError``."""
    root = data_dir.resolve()
    candidate = (root / relative).resolve()
    if not candidate.is_relative_to(root):
        raise ToolError(f"Path '{relative}' is outside the data directory.")
    if candidate.suffix.lower() != ".csv":
        raise ToolError("Only .csv files can be read.")
    if not candidate.is_file():
        raise ToolError(f"File '{relative}' does not exist.")
    return candidate


def _read_rows(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        columns = list(reader.fieldnames or [])
        rows: list[dict[str, str]] = []
        for index, row in enumerate(reader):
            if index >= MAX_ROWS:
                break
            rows.append(row)
    return columns, rows


def _to_float(value: str) -> float | None:
    try:
        return float(value)
    except ValueError:
        return None


# --- tool implementations ---------------------------------------------------


def list_csv_files(data_dir: Path) -> dict[str, Any]:
    """List the CSV files the agent is allowed to read."""
    root = data_dir.resolve()
    files = sorted(str(p.relative_to(root)) for p in root.rglob("*.csv"))
    return {"files": files}


def describe_csv(data_dir: Path, path: str) -> dict[str, Any]:
    """Return the columns and row count of one CSV file."""
    columns, rows = _read_rows(_safe_path(data_dir, path))
    return {"path": path, "columns": columns, "row_count": len(rows)}


def profile_column(data_dir: Path, path: str, column: str) -> dict[str, Any]:
    """Return basic data-quality statistics for one column."""
    columns, rows = _read_rows(_safe_path(data_dir, path))
    if column not in columns:
        raise ToolError(f"Column '{column}' not found. Available: {columns}")

    values = [row.get(column) or "" for row in rows]
    non_empty = [v for v in values if v.strip()]
    numbers = [n for n in (_to_float(v) for v in non_empty) if n is not None]

    profile: dict[str, Any] = {
        "column": column,
        "row_count": len(values),
        "null_count": len(values) - len(non_empty),
        "distinct_count": len(set(non_empty)),
        "duplicate_count": len(non_empty) - len(set(non_empty)),
        "top_values": Counter(non_empty).most_common(5),
    }
    if numbers and len(numbers) == len(non_empty):
        profile.update({"type": "numeric", "min": min(numbers), "max": max(numbers)})
    else:
        profile["type"] = "text"
    return profile


# --- schemas Claude sees ----------------------------------------------------
# ``strict: True`` makes the API guarantee the input matches the schema.

TOOL_SCHEMAS: list[BetaToolParam] = [
    {
        "name": "list_csv_files",
        "description": (
            "List the CSV files available for analysis. Call this first when "
            "you do not know which files exist."
        ),
        "input_schema": {
            "type": "object",
            "properties": {},
            "required": [],
            "additionalProperties": False,
        },
        "strict": True,
    },
    {
        "name": "describe_csv",
        "description": (
            "Get the column names and row count of a CSV file. Use the "
            "relative path returned by list_csv_files."
        ),
        "input_schema": {
            "type": "object",
            "properties": {"path": {"type": "string", "description": "Relative CSV path."}},
            "required": ["path"],
            "additionalProperties": False,
        },
        "strict": True,
    },
    {
        "name": "profile_column",
        "description": (
            "Compute data-quality statistics for one column: nulls, distinct "
            "values, duplicates, top values, and min/max for numeric columns."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Relative CSV path."},
                "column": {"type": "string", "description": "Column name."},
            },
            "required": ["path", "column"],
            "additionalProperties": False,
        },
        "strict": True,
    },
]

_REGISTRY: dict[str, Callable[..., dict[str, Any]]] = {
    "list_csv_files": list_csv_files,
    "describe_csv": describe_csv,
    "profile_column": profile_column,
}


def execute_tool(data_dir: Path, name: str, tool_input: dict[str, Any]) -> str:
    """Run a tool by name and return its result as a JSON string.

    Raises ``ToolError`` for unknown tools, bad input or failed reads, so
    the caller can send the message back to Claude with ``is_error: true``.
    """
    func = _REGISTRY.get(name)
    if func is None:
        raise ToolError(f"Unknown tool '{name}'.")
    try:
        result = func(data_dir, **tool_input)
    except TypeError as exc:  # wrong/missing arguments
        raise ToolError(f"Invalid input for '{name}': {exc}") from exc
    except (OSError, csv.Error, UnicodeDecodeError) as exc:
        raise ToolError(f"Could not read file: {exc}") from exc
    return json.dumps(result)
