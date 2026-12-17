---
name: implement-spec
description: Implement a feature from a spec file in docs/specs/. Use when the user asks to build, implement or start a feature that has (or should have) a spec.
argument-hint: "[path to spec]"
---

Implement the spec at `$ARGUMENTS` (if no path was given, ask for it or offer to
write one from `docs/specs/_template.md`).

1. Read the spec, `AGENTS.md`, and any ADR in `docs/adr/` the spec mentions.
2. If acceptance criteria are ambiguous, list your questions and stop.
3. Propose a short plan: files to change, tests to add, risks. Wait for approval.
4. Write the tests for each acceptance criterion first and confirm they fail.
5. Implement the smallest change that makes them pass.
6. Run `pre-commit run --all-files && pytest` and fix failures.
7. Report: what changed, the command output, and any criterion not met.
