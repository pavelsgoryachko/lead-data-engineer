#!/usr/bin/env bash
# PostToolUse hook: format + autofix each Python file Claude edits.
file=$(jq -r '.tool_input.file_path // empty')
case "$file" in
  *.py) ruff format --quiet "$file" && ruff check --fix --quiet "$file" ;;
esac
exit 0  # formatting never blocks an edit
