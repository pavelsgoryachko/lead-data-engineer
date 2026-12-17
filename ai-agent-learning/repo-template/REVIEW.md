# Review instructions

Flag as important:
- Behaviour changes without tests; tests weakened or skipped.
- Secrets, tokens, personal or customer data in code, tests, fixtures or logs.
- Untrusted input (user input, files, API responses, LLM output) used without validation.
- Changes that contradict an accepted ADR in `docs/adr/` or the linked spec.
- Missing error handling on I/O, network or database calls.

Skip:
- Formatting and import order (Ruff enforces them in CI).
- Generated files and lock files.
