# 5. Pull request & merge

On GitHub a "merge request" is called a **pull request (PR)**.
References: [Common workflows → Create pull requests](https://code.claude.com/docs/en/common-workflows),
[About protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches),
[About merge methods](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/about-merge-methods-on-github).

## 5.1 Flow

```text
issue → branch → small commits → local gate → push → PR → CI green → reviews → squash merge → delete branch
```

## 5.2 Branch and commit conventions

- One branch per change: `feat/date-format-tool`, `fix/null-amount-check`.
- Small PRs (roughly < 400 changed lines) get faster, better reviews.
- [Conventional Commits](https://www.conventionalcommits.org/): `feat: add check_date_format tool`,
  `fix: reject paths outside data dir`, `test: ...`, `docs: ...`, `ci: ...`.

## 5.3 Create the PR

With Claude Code:

```text
> commit these changes with a conventional message, push the branch,
  and open a PR using .github/pull_request_template.md
```

With the GitHub CLI:

```bash
git switch -c feat/date-format-tool
git add -A && git commit -m "feat: add check_date_format tool"
git push -u origin feat/date-format-tool
gh pr create --fill --base main      # body comes from the PR template
```

A good PR description ([template](example-agent/.github/pull_request_template.md)):
**what & why** (link the issue: `Closes #12`), **how it was tested** (commands +
result), **checklist**, **notes for reviewers** (risky parts). Open it as a
**draft** while CI and AI review run; mark *Ready for review* when green.

## 5.4 Protect `main` (one-time repo setup)

*Settings → Branches → Add rule* (or *Rules → Rulesets*) for `main`:

- [x] Require a pull request before merging
- [x] Require approvals: 1 (2 for critical repos); dismiss stale approvals on new commits
- [x] Require review from Code Owners (if you use `CODEOWNERS`)
- [x] Require status checks to pass: `pre-commit`, `test (3.11)`, `test (3.12)`, `test (3.13)`, `build`
- [x] Require branches to be up to date before merging
- [x] Require conversation resolution before merging
- [x] Block force pushes and deletions

Claude's review comments are advisory by default; the **human approval and the CI
checks** are the merge gate.

## 5.5 Handle review feedback

- Push fixes as new commits (easier to re-review); don't force-push during review.
- Mention `@claude` in a PR comment to have Claude make a requested change
  (needs the `claude.yml` workflow), then review its commit like any other.
- Resolve each conversation once addressed; re-request review.

## 5.6 Merge

| Method | Use when |
|--------|----------|
| **Squash and merge** (recommended default) | One clean commit per PR on `main`; PR title becomes the commit message |
| Rebase and merge | Each commit is meaningful and should stay |
| Merge commit | You need the exact branch history (release branches) |

After merging: delete the branch, make sure the issue closed, and watch the `main`
pipeline (and the deploy, if you have CD).

## Final exercise (capstone)

1. Open an issue: *"Add check_date_format tool to data-quality agent"*.
2. In Claude Code: plan mode → implement → hooks + pre-commit green → `/code-review`.
3. Push and open a draft PR with the template filled in.
4. CI green, Claude review comments addressed, security review clean.
5. Get one human approval, squash-merge, delete the branch.

You have now used every stage of the pipeline end to end.
