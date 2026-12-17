"""Command-line entry point: ``dq-agent "Is orders.csv ready to load?"``."""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

from data_quality_agent.agent import DEFAULT_MODEL, AgentError, DataQualityAgent


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Ask Claude about your CSV data.")
    parser.add_argument("question", help="What you want to know about the data.")
    parser.add_argument("--data-dir", type=Path, default=Path("sample_data"))
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--max-turns", type=int, default=10)
    parser.add_argument("-v", "--verbose", action="store_true")
    args = parser.parse_args(argv)

    logging.basicConfig(level=logging.INFO if args.verbose else logging.WARNING)
    agent = DataQualityAgent(args.data_dir, model=args.model, max_turns=args.max_turns)
    try:
        result = agent.run(args.question)
    except AgentError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(result.answer)
    print(f"\n[{result.turns} turns, tools used: {', '.join(result.tool_calls) or 'none'}]")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
