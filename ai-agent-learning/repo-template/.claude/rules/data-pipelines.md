---
paths:
  - "src/**/pipelines/**"
  - "src/**/sql/**"
  - "**/*.sql"
---

# Data pipeline rules

- Every job is idempotent: re-running it for the same partition gives the same result.
- Partition by date; never full-refresh a large table without an explicit flag.
- Validate schema and row counts at boundaries; fail loudly, do not silently drop rows.
- No `SELECT *` in production queries; name the columns.
- Never log row-level personal data.
