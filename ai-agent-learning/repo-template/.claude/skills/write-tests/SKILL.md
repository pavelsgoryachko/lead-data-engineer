---
name: write-tests
description: Write or improve pytest unit tests for a module or function. Use when the user asks for tests, more coverage, or edge cases.
argument-hint: "[file or function]"
context: fork
agent: test-writer
---

Write unit tests for `$ARGUMENTS` following `.claude/rules/testing.md`.

Cover: the happy path, empty and null inputs, boundaries, invalid input and error
messages. Run `pytest` and report the coverage of the target module before and after.
