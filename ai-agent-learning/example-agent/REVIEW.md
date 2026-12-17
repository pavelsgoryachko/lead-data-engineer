# Review instructions

Flag, as important:
- A tool that reads files without going through `_safe_path`.
- Model output or tool input used without validation (it is untrusted).
- The agent loop losing content blocks, splitting tool results across messages,
  or missing a `max_turns` guard.
- API keys, tokens or real customer data in code, tests or sample data.
- New behaviour without a unit test.

Skip:
- Pure style issues: Ruff and the formatter already enforce them in CI.
- `sample_data/` contents (intentionally dirty test data).
