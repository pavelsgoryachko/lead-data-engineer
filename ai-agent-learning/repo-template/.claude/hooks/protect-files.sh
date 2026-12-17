#!/usr/bin/env bash
# PreToolUse hook: block edits to files agents must never change.
# Exit code 2 blocks the tool call and shows stderr to Claude.
INPUT=$(cat)
FILE_PATH=$(echo "$INPUT" | jq -er '.tool_input.file_path // ""') || { echo "Blocked: can't read hook input" >&2; exit 2; }
FILE_PATH="${FILE_PATH//\\//}"
NAME=$(basename "$FILE_PATH")

block() { echo "Blocked: '$FILE_PATH' is protected ($1). Ask a human to change it." >&2; exit 2; }

case "$NAME" in
  .env|.env.*) block "environment file" ;;
esac
case "$FILE_PATH" in
  */.git/*|.git/*) block "git internals" ;;
  */secrets/*|secrets/*) block "secrets directory" ;;
  */.github/CODEOWNERS|.github/CODEOWNERS) block "code owners" ;;
esac
exit 0
