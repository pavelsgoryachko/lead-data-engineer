#!/usr/bin/env bash
# PostToolUse hook: format + autofix every Python file Claude edits.
# Claude Code passes the tool call as JSON on stdin.
file=$(jq -r '.tool_input.file_path // empty')
case "$file" in
  *.py) ruff format --quiet "$file" && ruff check --fix --quiet "$file" ;;
esac
exit 0  # never block an edit because of formatting
