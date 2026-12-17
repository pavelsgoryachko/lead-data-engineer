#!/usr/bin/env bash
# Stop hook: Claude cannot end its turn while lint, types or tests fail.
# Exit code 2 sends stderr back to Claude as the reason to keep working.
cd "$CLAUDE_PROJECT_DIR" || exit 0
changed=$(git diff --name-only HEAD -- '*.py' 2>/dev/null; git ls-files --others --exclude-standard -- '*.py' 2>/dev/null)
[ -z "$changed" ] && exit 0
{ ruff check . && mypy && pytest -q -p no:cacheprovider; } 1>&2 || exit 2
