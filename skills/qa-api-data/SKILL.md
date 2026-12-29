---
name: qa-api-data
description: "Tests real APIs, persistence, constraints, atomicity, integration contracts and data consistency."
---
# qa-api-data

Read the shared project constitution at `.qa-intelligence/QA-CONSTITUTION.md` before execution. Respect repository instructions and host permissions.

Discover actual endpoints and contracts; run existing API tests or Playwright request context under test users. Verify error paths and rejected-request side effects; HTTP 200 alone is insufficient. Use isolated DB or permitted readback, never production writes or privileged setup credentials as normal-user evidence. Check uniqueness, transactional integrity, migrations only on authorized isolated DB, related records and affected integrations. Record sanitized request/response snippets, actual outcomes and evidence.
