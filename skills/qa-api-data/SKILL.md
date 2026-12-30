---
name: qa-api-data
description: "Use when testing backend HTTP/REST/GraphQL endpoints, database constraints, transactions, persistence round-trips, migrations on isolated DBs, or API-to-DB data consistency."
---
# qa-api-data

Read `.qa-intelligence/QA-CONSTITUTION.md` and `.qa-intelligence/references/REPORT-CONTRACT.md` before execution. Operate only on authorized loopback/staging targets and isolated synthetic databases—never run production writes or use privileged setup credentials as normal-user proof.

## When NOT to Use
- Use `qa-roles-security` for RBAC, tenant isolation, and IDOR checks.
- Use `qa-performance` for latency, load, or query benchmark profiling.

## Inputs and Preconditions
- Discovered routes/contracts (`openapi.json`, controllers, schemas, SQL/Prisma models).
- Authorized isolated test API URL and/or local SQLite fixture (for other DB engines, use the project's native test runner via an approved config).
- `.qa-intelligence/templates/data-plan.json` for native loopback/SQLite checks.

## Procedure
1. **Use native runners safely:**
   - For local loopback HTTP and read-only SQLite assertions, run:
     ```sh
     python .qa-intelligence/scripts/qai.py data-run RUN DATA-PLAN.json
     ```
     Mutating HTTP methods (`POST`/`PUT`/`PATCH`/`DELETE`) require explicit per-case `allowMutation: true` inside the plan.
   - For existing repository API/DB suites, inspect and run them via `.qa-intelligence/scripts/qai.py tool-run` or import results with `.qa-intelligence/scripts/qai.py import-results`.
2. **Test beyond HTTP 200:** Assert exact response status, JSON contract fields, schema types, and persisted database state after readback. Verify error paths (`400`/`404`/`409`/`422`) return clean structured errors and leave database rows unchanged.
3. **Check integrity & atomicity:** Test uniqueness constraints (including whitespace/case and soft-deleted collisions), foreign keys, mandatory fields, rollback on mid-transaction failure, and idempotency on duplicate submissions.
4. **Verify Unicode/Arabic & precision round-trips:** Submit Arabic UTF-8 strings, mixed bidi identifiers, decimal/currency boundary values, and ISO timestamps with timezones; verify stored and returned values match without mojibake or truncation.
5. **Sanitize evidence:** Store only redacted snippets and assertion summaries (no raw auth headers, full customer dumps, or secrets). Never treat mocked DB repositories as real persistence proof.

## `report.json` Mapping & Example
Record cases with `layer: "API"` or `layer: "Database"`:
```json
{
  "id": "API-ORD-004",
  "layer": "API",
  "module": "Orders",
  "title": "Duplicate order key returns 409 without creating second row",
  "status": "Pass",
  "expected": "HTTP 409; order count remains 1",
  "actual": "Observed status 409; readback SQL count=1",
  "evidenceIds": ["EV-9f8e7d"]
}
```

## Checklist
- [ ] Success, validation-error, not-found, and conflict paths verified (never HTTP 200 alone)
- [ ] Persistence verified via independent readback/query, not response body alone
- [ ] Uniqueness, FK, transaction rollback, and duplicate submission checked
- [ ] Arabic UTF-8, decimal precision, and timezone values round-tripped intact
- [ ] Zero production writes and zero secrets retained in evidence
