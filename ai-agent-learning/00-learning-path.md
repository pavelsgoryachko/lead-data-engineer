# 0. Learning path & official courses

All resources below are free and public. Official Anthropic sources come first;
course catalogues change often, so if a link moves, search the course title in the
[Anthropic Academy catalogue](https://anthropic.skilljar.com/) (also reachable from
[anthropic.com/learn](https://www.anthropic.com/learn)).

## Suggested order (about 4-6 weeks, a few hours a week)

| Week | Focus | Outcome |
|------|-------|---------|
| 1 | Claude Code basics | Claude Code installed, used daily on a real repo, a good `CLAUDE.md` |
| 2 | Prompting + Claude API | You can call the API, use tools, and read a response |
| 3 | Agent design | You understand workflows vs agents and can write an agent loop |
| 4 | Extend Claude Code | Hooks, skills, subagents, MCP in your own project |
| 5 | CI/CD + review | Pipeline from [guide 3](03-ci-cd-pipeline.md) and [guide 4](04-code-review.md) running on GitHub |
| 6 | Capstone | Your own agent shipped through the full pipeline to a merged PR |

## Step 1 - Claude Code (start here)

| Resource | Type | Why |
|----------|------|-----|
| [Claude Code 101](https://anthropic.skilljar.com/) (Anthropic Academy) | Course | First steps, core concepts |
| [Claude Code in Action](https://anthropic.skilljar.com/) (Anthropic Academy; also on [Coursera](https://www.coursera.org/learn/claude-code-in-action)) | Course | Real workflows: context, custom commands, hooks, GitHub integration |
| [Claude Code overview](https://code.claude.com/docs/en/overview) and [Quickstart](https://code.claude.com/docs/en/quickstart) | Docs | Install and first session |
| [Best practices for Claude Code](https://code.claude.com/docs/en/best-practices) | Docs | **Most important page.** Tell Claude what it can't see, give it a check to run, enforce rules with hooks |
| [Common workflows](https://code.claude.com/docs/en/common-workflows) | Docs | Explore code, fix bugs, refactor, tests, create PRs |
| [How Claude remembers your project (CLAUDE.md)](https://code.claude.com/docs/en/memory) | Docs | Project memory |
| [Extend Claude Code](https://code.claude.com/docs/en/features-overview) | Docs | When to use CLAUDE.md vs skills vs subagents vs hooks vs MCP vs plugins |

## Step 2 - Claude API and prompting

| Resource | Type | Why |
|----------|------|-----|
| [Claude with the Anthropic API](https://anthropic.skilljar.com/claude-with-the-anthropic-api) (Anthropic Academy) | Course | API, tool use, RAG, MCP, Claude Code - the most complete developer course |
| [Claude Platform 101](https://anthropic.skilljar.com/claude-platform-101) (Anthropic Academy) | Course | Newer platform course: tools, skills, MCP, context management, Managed Agents |
| [anthropics/courses](https://github.com/anthropics/courses) | Notebooks | API fundamentals, prompt engineering, real-world prompting, prompt evaluations, tool use |
| [anthropics/prompt-eng-interactive-tutorial](https://github.com/anthropics/prompt-eng-interactive-tutorial) | Notebooks | Interactive prompt-engineering exercises |
| [anthropics/claude-cookbooks](https://github.com/anthropics/claude-cookbooks) | Recipes | Copy-paste patterns: tool use, agents, evals |

## Step 3 - How to design agents (read these, they are short)

| Resource | Why |
|----------|-----|
| [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents) | Foundational: workflows vs agents, the 5 workflow patterns, "start simple" |
| [Building agents with the Claude Agent SDK](https://www.anthropic.com/engineering/building-agents-with-the-claude-agent-sdk) | The agent loop: gather context → take action → verify work → repeat |
| [Writing effective tools for agents](https://www.anthropic.com/engineering/writing-tools-for-agents) | Tool naming, descriptions, returning useful errors, token efficiency |
| [Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) | Context is a finite budget; keep only high-signal tokens |

## Step 4 - Build with the SDKs and extend Claude Code

| Resource | Type | Why |
|----------|------|-----|
| [Agent SDK overview](https://code.claude.com/docs/en/agent-sdk/overview) and [quickstart](https://code.claude.com/docs/en/agent-sdk/quickstart) | Docs | Claude Code as a library (Python/TypeScript) |
| [anthropics/claude-agent-sdk-python](https://github.com/anthropics/claude-agent-sdk-python) | Code | Python Agent SDK + examples |
| [anthropics/claude-quickstarts](https://github.com/anthropics/claude-quickstarts) | Code | Deployable starter apps, including agents |
| [Introduction to Model Context Protocol](https://anthropic.skilljar.com/) (Anthropic Academy) | Course | Build MCP servers/clients to connect tools and data |
| [Introduction to Agent Skills](https://anthropic.skilljar.com/introduction-to-agent-skills) (Anthropic Academy) and [anthropics/skills](https://github.com/anthropics/skills) | Course + code | Package team procedures as skills |
| [Hooks guide](https://code.claude.com/docs/en/hooks-guide), [Skills](https://code.claude.com/docs/en/skills), [Subagents](https://code.claude.com/docs/en/sub-agents) | Docs | Extending Claude Code |

## Step 5 - CI/CD, code review, PRs

| Resource | Why |
|----------|-----|
| [Claude Code GitHub Actions](https://code.claude.com/docs/en/github-actions) | Official setup for `@claude` and automated PR review |
| [anthropics/claude-code-action](https://github.com/anthropics/claude-code-action) | The action + [examples](https://github.com/anthropics/claude-code-action/tree/main/examples) + [security notes](https://github.com/anthropics/claude-code-action/blob/main/docs/security.md) |
| [anthropics/claude-code-security-review](https://github.com/anthropics/claude-code-security-review) | AI security review of PR diffs |
| [Code Review](https://code.claude.com/docs/en/code-review), [Customize with REVIEW.md](https://code.claude.com/docs/en/code-review-customize), [Local /code-review](https://code.claude.com/docs/en/code-review-local) | Managed PR review and local review |
| [GitHub Actions docs](https://docs.github.com/en/actions) | Workflows, secrets, permissions |
| [About protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches) | Required checks and reviews before merge |
| [pre-commit](https://pre-commit.com/), [Ruff](https://docs.astral.sh/ruff/), [mypy](https://mypy.readthedocs.io/), [pytest](https://docs.pytest.org/) | Tool docs used in the pipeline |

## Optional - broader, vendor-neutral agent courses

| Resource | Why |
|----------|-----|
| [Hugging Face Agents Course](https://huggingface.co/learn/agents-course) ([repo](https://github.com/huggingface/agents-course)) | Agent fundamentals across frameworks, free certificate |
| [Microsoft AI Agents for Beginners](https://github.com/microsoft/ai-agents-for-beginners) | Lesson-based intro to agent patterns |

## Progress checklist

- [ ] Claude Code installed; used for at least one real task in this repo
- [ ] Wrote a `CLAUDE.md` for a project (commands, conventions, gotchas)
- [ ] Finished *Claude Code in Action*
- [ ] Read *Building effective agents* and can explain workflow vs agent
- [ ] Ran `example-agent` tests and read the agent loop line by line
- [ ] Added a new tool to `example-agent` with tests (exercise in guide 2)
- [ ] Pipeline running on GitHub: pre-commit, CI, Claude review
- [ ] Opened a PR, addressed review comments, merged with green checks
