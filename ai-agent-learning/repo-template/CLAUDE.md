@AGENTS.md

## Claude Code
- Use plan mode for any change touching more than 3 files or a public interface.
- Start a feature with `/implement-spec docs/specs/<name>.md`; open PRs with `/create-pr`.
- Before finishing, run `/code-review` on your diff and fix real issues (skip style).
- Hooks in `.claude/settings.json` format edited files and block finishing while checks fail.
