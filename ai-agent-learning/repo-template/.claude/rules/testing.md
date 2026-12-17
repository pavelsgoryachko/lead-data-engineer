---
paths:
  - "tests/**/*.py"
---

# Testing rules

- Use pytest functions and fixtures, not unittest classes.
- One behaviour per test; name tests `test_<unit>_<behaviour>`.
- Use `@pytest.mark.parametrize` for input/expected tables.
- No network, real credentials, sleeps or wall-clock time; fake external clients.
- A new test must fail without the change it covers.
