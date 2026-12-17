---
name: create-pr
description: Commit the current work, push the branch and open a draft pull request with the repo template.
disable-model-invocation: true
allowed-tools: Bash(git add:*) Bash(git commit:*) Bash(git push:*) Bash(gh pr create:*)
---

## Context
- Branch: !`git branch --show-current`
- Status: !`git status --short`
- Diff summary: !`git diff --stat HEAD`

## Task
1. If on `main`, stop and ask for a branch name.
2. Run `pre-commit run --all-files && pytest`; stop if anything fails.
3. Commit with a Conventional Commit message describing the change.
4. Push with `git push -u origin HEAD`.
5. Open a draft PR with `gh pr create --draft`, filling every section of
   `.github/pull_request_template.md`, including the test command output.
6. Reply with the PR URL.
