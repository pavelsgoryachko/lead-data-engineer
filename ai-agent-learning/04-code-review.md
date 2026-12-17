# 4. Code review: quality and patterns

Official references: [Local /code-review](https://code.claude.com/docs/en/code-review-local),
[Code Review](https://code.claude.com/docs/en/code-review),
[Customize with REVIEW.md](https://code.claude.com/docs/en/code-review-customize),
[GitHub Actions review workflow](https://code.claude.com/docs/en/github-actions).

## 4.1 Who reviews what

Machines check what can be checked mechanically; people check intent and design.

| Layer | Checks | Tool |
|-------|--------|------|
| Formatter / linter / types | Style, unused code, common bugs, typing | Ruff, mypy (CI blocks the merge) |
| Tests + coverage | Behaviour, regressions | pytest (CI blocks the merge) |
| AI review | Logic bugs, edge cases, rule violations, security | `/code-review`, Claude review workflow, security review |
| Human review | Does it solve the right problem? Design, naming, trade-offs, ownership | Reviewer + PR template + CODEOWNERS |

Do not spend human (or AI) review time on things the linter already enforces;
that is why `REVIEW.md` says "skip pure style issues".

## 4.2 Review with Claude before you open the PR

```text
/code-review                     # reviews your branch's diff in a fresh subagent
/code-review --fix               # and applies the fixes
```

Or write your own review prompt, as the best-practices page suggests:

```text
use a subagent to review this diff against the issue description; check every
requirement is implemented and edge cases have tests; report gaps that affect
correctness and skip style
```

Keep "skip style": a reviewer asked to find problems always finds *something*,
and fixing every nit adds needless abstraction.

## 4.3 Review rules as code

- **`CLAUDE.md`**: project rules; reviews flag changes that break them.
- **`REVIEW.md`**: review-only rules: what to flag, at what severity, what to skip.
  See [example-agent/REVIEW.md](example-agent/REVIEW.md).
- **`CODEOWNERS`**: who must approve changes to which paths, e.g.
  `/src/data_quality_agent/tools.py @your-team/data-platform`.

## 4.4 Human review checklist

**Correctness**
- [ ] Does it do what the issue/PR says? Any requirement missing?
- [ ] Edge cases: empty input, nulls, duplicates, large files, time zones, retries.
- [ ] Errors handled at the right level; no silent `except: pass`.

**Design & patterns**
- [ ] Single responsibility: each function/module does one thing.
- [ ] Pure logic separated from I/O and from LLM calls (testable without the API).
- [ ] Dependencies injected (e.g. the Claude client), not created deep inside logic.
- [ ] No premature abstraction; duplication removed only when it is real.
- [ ] Idempotent and re-runnable (critical for data pipelines).

**Readability**
- [ ] Clear names; functions short enough to read in one screen.
- [ ] Comments explain *why*, not *what*.

**Tests**
- [ ] New behaviour has tests; tests fail without the change.
- [ ] Tests are deterministic: no network, no real API keys, no sleeps.

**Security & data**
- [ ] No secrets, tokens or real customer data.
- [ ] Untrusted input (user input, files, **LLM output**) is validated.
- [ ] Least privilege for credentials, workflow permissions and file access.

**Operability**
- [ ] Logging is useful and does not leak sensitive data.
- [ ] Config via environment/arguments, not hard-coded.

### Extra checks for AI agents

- [ ] Agent loop has a turn limit and handles every `stop_reason`.
- [ ] Tool inputs validated; file/SQL/shell access sandboxed.
- [ ] Tool errors returned to the model, not raised to the user.
- [ ] Prompts and tool descriptions reviewed like code (they *are* code).
- [ ] Costs bounded: `max_tokens`, turn cap, model choice justified.

## 4.5 Giving and receiving review

- Comment on the code, not the person; prefix optional points with `nit:`.
- Prefer questions ("What happens if `column` is empty?") to orders.
- Approve when it is better than before and safe, not only when it is perfect.
- Authors: reply to every comment (fix, or explain why not), then re-request review.
- AI comments are suggestions: verify each one; dismiss false positives with a reason.

## Exercise

1. On a branch, change `profile_column` to skip the `_safe_path` call. Run
   `/code-review` - does it flag the path-traversal risk? (`REVIEW.md` says it must.)
2. Open the PR and compare the Claude review workflow's comments with your own
   review using the checklist above.
3. Add a rule to `REVIEW.md` that matters for your team and see it applied.
