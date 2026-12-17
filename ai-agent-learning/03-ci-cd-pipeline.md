# 3. CI/CD pipeline on GitHub

Goal: the same checks run **three times** at increasing cost, so problems are
caught as early (and cheaply) as possible:

```text
while Claude edits      →  Claude Code hooks      (seconds, per file / per turn)
on git commit / push    →  pre-commit             (seconds, per commit)
on every PR             →  GitHub Actions CI      (minutes, clean machine, required to merge)
```

Local checks are for speed; CI is the source of truth because local hooks can be
skipped (`git commit --no-verify`).

## 3.1 Stages and tools

| # | Stage | Tool | Fails when | Config |
|---|-------|------|-----------|--------|
| 1 | Hygiene | `pre-commit-hooks` | trailing whitespace, broken YAML/TOML, merge markers, big files, private keys | `.pre-commit-config.yaml` |
| 2 | Secret scan | `gitleaks` | API keys or tokens in the diff | `.pre-commit-config.yaml` |
| 3 | Formatting | `ruff format` | code is not formatted | `pyproject.toml [tool.ruff]` |
| 4 | Linting | `ruff check` | bugs, unused code, insecure calls (bandit `S` rules), complexity > 10, import order | `pyproject.toml [tool.ruff.lint]` |
| 5 | Type check | `mypy --strict` | type errors | `pyproject.toml [tool.mypy]` |
| 6 | Unit tests | `pytest` | failing test | `pyproject.toml [tool.pytest.ini_options]` |
| 7 | Coverage gate | `pytest-cov` | coverage < 90% | `--cov-fail-under=90` |
| 8 | Build | `python -m build` | package cannot be built/installed | `ci.yml` build job |
| 9 | AI code review | Claude Code Action | (comments, does not block by default) | `claude-code-review.yml`, `REVIEW.md` |
| 10 | AI security review | claude-code-security-review | (comments on findings) | `claude-security-review.yml` |
| 11 | Human review | GitHub branch protection | no approval | repo settings |

Why Ruff: one fast tool replaces black, isort, flake8, pyupgrade and most of
bandit, so local and CI runs stay quick.

## 3.2 Local setup (once per clone)

```bash
cd ai-agent-learning/example-agent       # or your own repo root
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pre-commit install                       # installs pre-commit and pre-push hooks
pre-commit run --all-files               # run everything once
```

- On **commit**: hygiene, gitleaks, Ruff (auto-fixes), mypy.
- On **push**: pytest with the coverage gate (kept off commit to keep commits fast).
- `pre-commit autoupdate` bumps pinned hook versions; do it in its own PR.

> `pre-commit` reads `.pre-commit-config.yaml` from the **git root**. To practise,
> copy `example-agent/` into a new repository (see 3.5).

## 3.3 CI workflow (`.github/workflows/ci.yml`)

[example-agent/.github/workflows/ci.yml](example-agent/.github/workflows/ci.yml):

```text
pre-commit (static checks)  →  test (mypy + pytest on 3.11, 3.12, 3.13)  →  build (wheel + smoke test)
```

Best practices used:

- `permissions: contents: read` - least privilege for the token.
- `concurrency` with `cancel-in-progress` - only the latest commit of a PR runs.
- `timeout-minutes` on every job - no stuck runners eating minutes.
- `needs:` - cheap jobs first; expensive jobs only run if they pass.
- Test **matrix** across supported Python versions, `fail-fast: false`.
- Test results and the built package uploaded as artifacts.
- Pin actions to a major version (`@v6`); for stricter supply-chain security pin
  to a full commit SHA and let Dependabot update it.

## 3.4 Claude in the pipeline

Official guide: [Claude Code GitHub Actions](https://code.claude.com/docs/en/github-actions).

**Setup** - the easy way: run `/install-github-app` inside Claude Code in the
repo; it installs the [Claude GitHub App](https://github.com/apps/claude), adds the
`ANTHROPIC_API_KEY` secret and opens a PR with the workflow files. Manual way:
install the app, add the secret under *Settings → Secrets and variables → Actions*,
copy the workflow files.

| Workflow | Trigger | What it does |
|----------|---------|--------------|
| [claude-code-review.yml](example-agent/.github/workflows/claude-code-review.yml) | PR opened / updated | Runs Anthropic's `code-review` plugin; posts inline comments for real issues |
| [claude-security-review.yml](example-agent/.github/workflows/claude-security-review.yml) | PR | Security-focused review of the diff |
| [claude.yml](example-agent/.github/workflows/claude.yml) | `@claude` in a comment | Claude answers, or pushes fixes to the PR branch |

Cost & safety notes from the docs: each run uses Actions minutes **and** API
tokens; use `--max-turns`, job timeouts and concurrency limits; never commit keys;
give workflows only the permissions they need; secrets are not available to
fork PRs, so these jobs run only for branches in the same repository.

Alternative without workflow files: [Code Review](https://code.claude.com/docs/en/code-review)
(Team/Enterprise plans) reviews every PR automatically once enabled by an admin.

## 3.5 Optional CD stage

For a Python package or service, add a job that runs only on `main` or on a tag:

```yaml
  release:
    if: startsWith(github.ref, 'refs/tags/v')
    needs: build
    environment: production       # GitHub Environment with required reviewers
    permissions:
      id-token: write             # trusted publishing (no long-lived tokens)
      contents: read
```

For data pipelines the "deploy" is usually: build image → push to registry →
update the orchestrator (Airflow/Dagster) in staging → smoke test → promote to prod.

## Exercise

1. Create a new GitHub repo, copy `example-agent/` into its root, push it.
2. `pre-commit install`, then commit a file with trailing spaces and a fake key
   like `-----BEGIN RSA PRIVATE KEY-----` - watch the hooks block it.
3. Open a PR that lowers a test assertion on purpose: CI must go red.
4. Run `/install-github-app` in Claude Code to enable Claude review.
5. In *Settings → Branches*, protect `main` and make `pre-commit`, `test` and
   `build` required checks (guide 5).

The same CI already runs live in this repository via
[`.github/workflows/ai-agent-example-ci.yml`](../.github/workflows/ai-agent-example-ci.yml).
