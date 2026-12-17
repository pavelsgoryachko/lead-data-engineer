# Contributing

## Workflow
1. **Issue** - describe the problem; for features, add a spec from `docs/specs/_template.md`.
2. **Branch** - `git switch -c feat/<short-name>`.
3. **Plan** - with an agent, start in plan mode and review the plan before any code.
4. **Implement** - small commits; hooks and pre-commit keep formatting and checks green.
5. **Verify** - `pre-commit run --all-files && pytest`; run `/code-review` on the diff.
6. **PR** - fill the template, link the issue, open as draft until CI is green.
7. **Review** - CI + AI review + 1 human approval (CODEOWNERS) are required to merge.
8. **Merge** - squash merge, delete the branch.

## Using AI agents
- You are responsible for every line you commit, whoever wrote it. Read the diff.
- Give the agent a spec and a check to run, not just a wish.
- When the agent makes the same mistake twice, add the fix to `AGENTS.md` or a rule.
- When you paste the same procedure a third time, turn it into a skill.
