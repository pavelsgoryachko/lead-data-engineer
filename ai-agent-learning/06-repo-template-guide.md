# 6. Organizing a repository for development with AI agents

A ready-to-copy template is in [`repo-template/`](repo-template/). This guide explains
how it is organized and why, so you can adapt it to any project.

Main official references: [Explore the .claude directory](https://code.claude.com/docs/en/claude-directory),
[Extend Claude Code](https://code.claude.com/docs/en/features-overview),
[Best practices](https://code.claude.com/docs/en/best-practices),
[Memory, CLAUDE.md and AGENTS.md](https://code.claude.com/docs/en/memory).

## 6.1 Principles

1. **The repo is the agent's only context.** Anything an agent needs and can't work out
   from the code (commands, conventions, decisions, "never do X") must be written down
   in the repo, not kept in people's heads or chat.
2. **Guidance vs enforcement.** `AGENTS.md`/`CLAUDE.md`, rules and skills are guidance
   the model *usually* follows. Hooks, permissions, CI and branch protection are
   **enforced**. Put every rule that must never be broken in the enforced layer.
3. **Give the agent a check to run.** A single command that returns pass/fail
   (`pre-commit run --all-files && pytest`) lets the agent verify its own work.
4. **Load context only when needed.** Keep always-on files short. Move procedures into
   skills and area-specific rules into path-scoped rules, so they load only when relevant.
5. **Same rules for humans and agents.** One workflow, one CI, one review process.
   AI output is reviewed like any other code, and the person who merges owns it.
6. **Grow the setup from real friction** (see 6.6), not all at once.

## 6.2 Template layout

```text
repo-template/
├── AGENTS.md                  # always-on instructions for ANY coding agent (cross-tool standard)
├── CLAUDE.md                  # "@AGENTS.md" import + Claude Code-specific notes
├── REVIEW.md                  # what AI code review flags / skips
├── README.md                  # for humans; includes an "AI agents" map of the repo
├── CONTRIBUTING.md            # the workflow: issue → spec → plan → code → verify → PR → merge
├── SECURITY.md                # vulnerability reporting + rules for agents and secrets
├── .editorconfig  .gitignore  .pre-commit-config.yaml  pyproject.toml
├── .claude/
│   ├── settings.json          # shared permissions (allow / deny) + hooks   [enforced]
│   ├── hooks/
│   │   ├── protect-files.sh   # PreToolUse: block edits to .env, secrets/, .git/, CODEOWNERS
│   │   ├── format.sh          # PostToolUse: ruff format + fix on every edited .py file
│   │   └── quality-gate.sh    # Stop: can't finish while lint / types / tests fail
│   ├── rules/                 # loaded only when Claude touches matching paths
│   │   ├── testing.md         #   paths: tests/**/*.py
│   │   └── data-pipelines.md  #   paths: src/**/pipelines/**, **/*.sql
│   ├── skills/                # team procedures, run with /name or picked automatically
│   │   ├── implement-spec/    #   /implement-spec docs/specs/x.md  (spec → tests → code → verify)
│   │   ├── write-tests/       #   /write-tests <target>  (runs in the test-writer subagent)
│   │   ├── create-pr/         #   /create-pr  (manual only: commit, push, draft PR)
│   │   └── new-adr/           #   /new-adr "<decision>"
│   └── agents/                # subagents with their own prompt and tool limits
│       ├── code-reviewer.md   #   read-only review against AGENTS.md / REVIEW.md / ADRs
│       └── test-writer.md     #   writes tests, never changes production code
├── .github/
│   ├── workflows/             # ci.yml, claude.yml (@claude), claude-code-review.yml, claude-security-review.yml
│   ├── ISSUE_TEMPLATE/        # bug, feature, agent-task (written so an agent can do it)
│   ├── pull_request_template.md   # includes an "AI assistance" declaration
│   ├── CODEOWNERS             # who must approve; agent config owned by the platform team
│   └── dependabot.yml         # weekly updates for pip and GitHub Actions
├── docs/
│   ├── architecture.md        # one page: components, data flow
│   ├── adr/                   # architecture decision records (why things are the way they are)
│   └── specs/_template.md     # feature spec agents implement from
├── src/my_project/            # code (pure logic separated from I/O)
└── tests/
```

## 6.3 What goes where

| You want to... | Put it in | Loaded / applied | Enforced? |
|----------------|-----------|------------------|-----------|
| Tell every agent the commands, layout, conventions | `AGENTS.md` (Claude reads it through `@AGENTS.md` in `CLAUDE.md`) | Every session | No |
| Add Claude-only instructions | `CLAUDE.md` below the import | Every session | No |
| Rules for one area (tests, SQL, API) | `.claude/rules/*.md` with `paths:` | When matching files are read or edited | No |
| A repeatable multi-step procedure | `.claude/skills/<name>/SKILL.md` | When invoked (`/name`) or relevant | No |
| A specialist with limited tools / own context | `.claude/agents/<name>.md` | When delegated to | Tool limits yes |
| Allow / block commands and files | `.claude/settings.json` → `permissions` | Always | **Yes** |
| Run a script on every edit / before finishing | `.claude/settings.json` → `hooks` | On the event | **Yes** |
| Connect external tools (DB, Jira, GitHub) | `.mcp.json` at the root | Session start, after approval | - |
| Personal settings | `.claude/settings.local.json`, `CLAUDE.local.md` (gitignored) | Only you | - |
| Quality gate for everyone | `.pre-commit-config.yaml` + `.github/workflows/ci.yml` | Commit / PR | **Yes** |
| Merge rules | Branch ruleset + `CODEOWNERS` (GitHub settings) | Every PR | **Yes** |
| Why the code is like this | `docs/adr/` | Read on demand (AGENTS.md points to it) | No |
| What to build | `docs/specs/` + agent-task issue | Read on demand | No |

**AGENTS.md vs CLAUDE.md.** [AGENTS.md](https://agents.md/) is an open, tool-neutral
format read by many coding agents. Claude Code reads `AGENTS.md` when there is no
`CLAUDE.md`, or through an `@AGENTS.md` import inside `CLAUDE.md`. The template uses
the import so there is **one source of truth** plus a few Claude-specific lines.

**Skills.** A skill is a folder with a `SKILL.md` (YAML frontmatter + instructions) and
optional scripts/templates. Key frontmatter fields used in the template:
`description` (when Claude should use it), `argument-hint`, `disable-model-invocation: true`
(only you can trigger it - use for side effects like `/create-pr` or `/deploy`),
`allowed-tools` (pre-approved tools), `context: fork` + `agent` (run in a subagent).
`` !`command` `` lines inject live data (e.g. `git status`) into the prompt.
Skills follow the open [Agent Skills](https://agentskills.io) format.

**Subagents** get their own context window and tool list. Use them for side tasks
that would flood the main conversation (reviews, test writing, research) and to
limit what a task may touch (the reviewer has no `Edit`).

**Monorepos.** Put a short `CLAUDE.md`/`AGENTS.md` in each package and per-package
skills next to the code; see [large codebases](https://code.claude.com/docs/en/large-codebases).

## 6.4 GitHub setup checklist (once per repo)

- [ ] Create the repo from the template (copy `repo-template/`, or mark a repo as a
      [template repository](https://docs.github.com/en/repositories/creating-and-managing-repositories/creating-a-template-repository) and use **Use this template**).
- [ ] Replace `my_project`, `my-project`, CODEOWNERS placeholders; fill `AGENTS.md` Project section.
- [ ] **Ruleset for `main`** (Settings → Rules → Rulesets): require PR, 1 approval,
      Code Owner review, status checks `pre-commit` / `test` / `build`, conversation
      resolution, block force pushes ([rulesets docs](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets)).
- [ ] Merge settings: allow **squash merge** only, auto-delete head branches.
- [ ] Security: enable Dependabot alerts, secret scanning + push protection, code scanning (CodeQL)
      ([GitHub security features](https://docs.github.com/en/code-security/getting-started/github-security-features)).
- [ ] Claude: run `/install-github-app` in Claude Code (installs the app, adds `ANTHROPIC_API_KEY`).
- [ ] Labels: `agent-ready`, `bug`, `enhancement`.
- [ ] Locally: `pip install -e ".[dev]" && pre-commit install`.

## 6.5 Day-to-day flow with the template

```text
agent-task issue  →  docs/specs/<feature>.md  →  /implement-spec docs/specs/<feature>.md
  →  plan (review it!)  →  tests first  →  code (hooks format + gate)  →  code-reviewer subagent or /code-review
  →  /create-pr  →  CI + Claude review + security review + human approval  →  squash merge
```

Small, well-specified tasks can also go straight from an issue to a PR by commenting
`@claude implement this` (needs `claude.yml`), or by running a Claude Code cloud session
on the repository. The same CI and review gates apply.

## 6.6 Grow the setup over time (from the official docs)

| When this happens | Add |
|-------------------|-----|
| Claude gets a convention or command wrong twice | A line in `AGENTS.md` / `CLAUDE.md` |
| You paste the same procedure into chat a third time | A skill |
| You keep typing the same prompt to start a task | A user-invoked skill |
| A rule only matters for some folders | A path-scoped rule |
| A side task floods the conversation | A subagent |
| Something must happen every time, no exceptions | A hook (or permission rule) |
| You copy data from a tool Claude can't see | An MCP server in `.mcp.json` |
| A second repo needs the same setup | Package it as a [plugin](https://code.claude.com/docs/en/plugins/overview) |

A recurring review comment is an `AGENTS.md` or rule edit, not a one-off correction.

## 6.7 Anti-patterns

- A 500-line `CLAUDE.md` copying style rules the linter already enforces.
- "Never do X" only in prose, with no hook, permission or CI check behind it.
- Agents allowed to push to `main`, edit CI or read `.env`.
- Vague issues ("improve performance") handed to an agent with no acceptance criteria.
- Skipping or deleting failing tests to get green, by people or agents.
- Different rules for AI-written code and human-written code.

## 6.8 Learning links

**Claude Code: repository setup**
- [Explore the .claude directory](https://code.claude.com/docs/en/claude-directory) - every file, what it does, when it loads
- [Extend Claude Code](https://code.claude.com/docs/en/features-overview) - CLAUDE.md vs skills vs subagents vs hooks vs MCP vs plugins
- [Memory: CLAUDE.md, AGENTS.md, rules](https://code.claude.com/docs/en/memory)
- [Skills](https://code.claude.com/docs/en/skills) · [Subagents](https://code.claude.com/docs/en/sub-agents) · [Hooks guide](https://code.claude.com/docs/en/hooks-guide) · [Settings](https://code.claude.com/docs/en/settings) · [MCP](https://code.claude.com/docs/en/mcp) · [Plugins](https://code.claude.com/docs/en/plugins/overview)
- [Large codebases and monorepos](https://code.claude.com/docs/en/large-codebases)
- [Best practices](https://code.claude.com/docs/en/best-practices) · [Common workflows](https://code.claude.com/docs/en/common-workflows)
- [Claude Code GitHub Actions](https://code.claude.com/docs/en/github-actions) · [Code Review with REVIEW.md](https://code.claude.com/docs/en/code-review-customize)
- [Steering Claude Code: when to use CLAUDE.md, skills, hooks, and subagents](https://claude.com/blog/steering-claude-code-skills-hooks-rules-subagents-and-more) (Claude blog)

**Anthropic courses and repos**
- [Anthropic Academy](https://anthropic.skilljar.com/): *Claude Code 101*, *Claude Code in Action*, [Introduction to Agent Skills](https://anthropic.skilljar.com/introduction-to-agent-skills)
- [anthropics/skills](https://github.com/anthropics/skills) - example skills to copy from
- [anthropics/claude-plugins-official](https://github.com/anthropics/claude-plugins-official) - official plugins (e.g. `code-review`)
- [anthropics/claude-code-action](https://github.com/anthropics/claude-code-action) - GitHub Action + examples

**Open standards**
- [AGENTS.md](https://agents.md/) - tool-neutral agent instructions file
- [Agent Skills specification](https://agentskills.io) - the format `SKILL.md` follows

**GitHub Skills (free, hands-on courses that run inside your own GitHub repo)** - [skills.github.com](https://skills.github.com)

| Course | Relevant for |
|--------|--------------|
| [Introduction to GitHub](https://github.com/skills/introduction-to-github) | Branches, commits, PRs |
| [Review pull requests](https://github.com/skills/review-pull-requests) | Code review on GitHub |
| [Resolve merge conflicts](https://github.com/skills/resolve-merge-conflicts) | Merging |
| [Change commit history](https://github.com/skills/change-commit-history) | Clean history before merge |
| [Introduction to repository management](https://github.com/skills/introduction-to-repository-management) | Settings, rulesets, templates |
| [Hello GitHub Actions](https://github.com/skills/hello-github-actions) | First workflow |
| [Test with Actions](https://github.com/skills/test-with-actions) | CI running tests |
| [Reusable workflows](https://github.com/skills/reusable-workflows) | Sharing CI across repos |
| [Release-based workflow](https://github.com/skills/release-based-workflow) | Releases / CD |
| [Secure your repository's supply chain](https://github.com/skills/secure-repository-supply-chain) | Dependabot, dependency security |
| [Introduction to secret scanning](https://github.com/skills/introduction-to-secret-scanning) | Push protection for secrets |
| [Introduction to CodeQL](https://github.com/skills/introduction-to-codeql) | Code scanning |
| [Communicate using Markdown](https://github.com/skills/communicate-using-markdown) | READMEs, issues, docs |

**GitHub docs**
- [Creating a template repository](https://docs.github.com/en/repositories/creating-and-managing-repositories/creating-a-template-repository)
- [About rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets) · [About code owners](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners)
- [Issue forms syntax](https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/syntax-for-issue-forms) · [PR templates](https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/creating-a-pull-request-template-for-your-repository)
- [Dependabot configuration](https://docs.github.com/en/code-security/reference/supply-chain-security/dependabot-options-reference)

## Exercise

1. Create a new private repo from `repo-template/`, run `pre-commit install`, push.
2. Configure the ruleset and security settings from 6.4.
3. Open an **agent-task** issue for a small feature, write its spec, and run
   `/implement-spec docs/specs/<feature>.md` in Claude Code.
4. Ask Claude to edit `.env` and to finish with a failing test: confirm both are blocked.
5. Ship it with `/create-pr` and merge after CI, Claude review and your approval.
