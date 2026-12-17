# 1. Claude Code: setup and daily workflow

Official references: [Quickstart](https://code.claude.com/docs/en/quickstart),
[Best practices](https://code.claude.com/docs/en/best-practices),
[Common workflows](https://code.claude.com/docs/en/common-workflows),
[Extend Claude Code](https://code.claude.com/docs/en/features-overview).

## 1.1 Install and first session

Follow the [Quickstart](https://code.claude.com/docs/en/quickstart) for the current
install command for your OS, then:

```bash
cd your-repo
claude                    # start an interactive session
> explain the structure of this repo
> /init                   # generates a first CLAUDE.md from the codebase
```

Claude Code also runs in VS Code/JetBrains, the desktop app and the browser
([claude.ai/code](https://claude.ai/code)), all using the same project files below.

## 1.2 The four ideas that matter most (from the official best practices)

1. **Tell Claude what it can't see.** Anything not in the code (deploy steps,
   naming rules, "never touch X") goes into `CLAUDE.md` or the prompt.
2. **Give Claude a check to run.** A test, linter or build that returns pass/fail
   lets Claude close the loop itself. The single most useful line in `CLAUDE.md`
   is the command that runs your checks.
3. **Enforce the rules that can't have exceptions** with hooks and permission
   rules, not with prompts. A prompt is a request; a hook is a guarantee.
4. **Review by someone who didn't write the code**: `/code-review` runs the review
   in a fresh subagent that has not seen your conversation.

## 1.3 Project files Claude Code reads

| File | Purpose | Example in this repo |
|------|---------|----------------------|
| `CLAUDE.md` | Project memory: commands, layout, conventions, gotchas. Keep it short. | [example-agent/CLAUDE.md](example-agent/CLAUDE.md) |
| `.claude/settings.json` | Team-shared permissions and hooks (commit it) | [example-agent/.claude/settings.json](example-agent/.claude/settings.json) |
| `.claude/settings.local.json` | Your personal overrides (do **not** commit) | - |
| `.claude/skills/<name>/SKILL.md` | Reusable team procedures, e.g. "release", "add a dbt model" | - |
| `.claude/agents/<name>.md` | Custom subagents, e.g. a test-writer or reviewer | - |
| `REVIEW.md` | Rules used only by code review | [example-agent/REVIEW.md](example-agent/REVIEW.md) |

A good `CLAUDE.md` has three short sections: **Commands**, **Conventions**,
**Gotchas**. Do not paste style rules a linter already enforces.

## 1.4 Daily workflow: explore → plan → code → verify → commit

```text
1. Explore   "read src/ and explain how a tool call flows through the agent"
2. Plan      Shift+Tab to plan mode → "plan how to add a check_date_format tool"
             review the plan, edit it, then approve
3. Code      Claude edits files; the PostToolUse hook formats each edit
4. Verify    "run pre-commit and pytest, fix anything that fails"
             (the Stop hook enforces this anyway)
5. Review    /code-review   → fresh-context review of your diff
6. Commit    "commit with a conventional message and open a PR"
```

Useful commands: `/init`, `/code-review`, `/context` (what is loaded),
`/hooks`, `/mcp`, `/doctor`, `Esc` to interrupt, `Esc Esc` to rewind.

## 1.5 Hooks: automatic quality gates

Hooks are shell commands Claude Code runs on events. This repo uses two
(see [hooks guide](https://code.claude.com/docs/en/hooks-guide)):

| Event | Script | Effect |
|-------|--------|--------|
| `PostToolUse` on `Edit\|Write` | [format-python.sh](example-agent/.claude/hooks/format-python.sh) | Runs `ruff format` + `ruff check --fix` on each edited `.py` file |
| `Stop` | [quality-gate.sh](example-agent/.claude/hooks/quality-gate.sh) | If Python changed: lint, mypy and pytest must pass; exit code 2 sends Claude back to fix |

## 1.6 Permissions and safety

- Allow-list safe, frequent commands (`pytest`, `ruff`, `mypy`) so you are not
  prompted for each one; deny reads of `.env` and force pushes.
- Never put API keys in `CLAUDE.md`, settings or code. Use environment variables
  locally and **GitHub Secrets** in CI.
- Review every diff before committing. You own the code, not the model.

## Exercise

1. Install Claude Code and open `ai-agent-learning/example-agent/` in it.
2. Ask: *"Read CLAUDE.md and the source, then explain the agent loop."*
3. Run `/init` in another project of yours and trim the generated `CLAUDE.md`
   to Commands / Conventions / Gotchas.
4. Break a test on purpose and ask Claude to finish a change: watch the Stop hook
   block it until tests pass.
