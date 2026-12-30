---
name: qa-roles-security
description: "Use when auditing authentication, authorization, RBAC, tenant or object ownership isolation, session expiry, or sensitive-data exposure in a non-production test environment."
---
# qa-roles-security

Read `.qa-intelligence/QA-CONSTITUTION.md` and `.qa-intelligence/references/REPORT-CONTRACT.md` before execution. Operate only on authorized local or staging targets with synthetic test identities.

## When NOT to Use
- Use `qa-api-data` for functional persistence, uniqueness, or schema checks unrelated to access control.
- Never claim a formal penetration test, SOC2/OWASP certification, or run destructive/high-volume fuzzing.

## Inputs and Preconditions
- Role and permission matrix from approved specifications (distinguish documented rules from UI hiding).
- Separate isolated test accounts per role and per tenant/facility, referenced only via `QAI_TEST_*` environment aliases.
- Local API base URL (`127.0.0.1` / `localhost`) or approved staging target.

## Procedure
1. **Build the access matrix:** Enumerate `role × resource/endpoint × action (read/create/update/delete/export)` including unauthenticated, low-privilege, wrong-tenant, and admin identities.
2. **Test server-side enforcement:** UI-hidden buttons never prove authorization. Call protected API endpoints directly with each unauthorized identity—including cross-object ID substitution (IDOR) and cross-tenant requests—using `.qa-intelligence/scripts/qai.py data-run RUN DATA-PLAN.json` (remember `allowMutation: true` per mutating test case).
3. **Verify zero side effects on denial:** Confirm rejected calls return appropriate denial codes (`401`/`403`/`404` per spec), do not leak sensitive fields in error bodies, and leave persisted state and counts unchanged.
4. **Check session & bilingual boundaries:** Test expired/revoked tokens, logout invalidation, and role-gated Arabic/RTL routes or exports (e.g., ensuring Arabic CSV/PDF exports apply the same tenant filters as the UI).
5. **Scrub and classify:** Record suspected findings as `classification: "Finding candidate"` or `"Defect candidate"` until confirmed against approved policy. Never save tokens, cookies, raw auth headers, or PII in evidence.

## `report.json` Mapping & Example
Store test cases with `layer: "Security"` and roles in `inventory[]` (`type: "Role"`).
```json
{
  "id": "SEC-IDOR-001",
  "module": "Orders",
  "title": "Tenant B user cannot read Tenant A order by ID",
  "role": "tenant-b-viewer",
  "layer": "Security",
  "requirementIds": ["REQ-AUTH-02"],
  "expected": "HTTP 403 or 404 with no Tenant A fields exposed",
  "actual": "HTTP 403; DB row count and audit state unchanged",
  "status": "Pass",
  "evidenceIds": ["EV-abc123"]
}
```

## Guardrails & Red Flags
- **Red flag:** Testing authorization only as an admin account or only checking whether a button is hidden.
- **Red flag:** Saving a real token, cookie, or `.env` snippet inside `evidence/`.
- **Checklist:**
  - [ ] Unauthenticated, wrong-role, wrong-tenant, and expired-session cases checked server-side
  - [ ] Cross-object IDOR tested for read, update, delete, and export endpoints
  - [ ] Denied mutations confirmed to leave database state untouched
  - [ ] Bilingual/RTL screens and exports respect the same authorization filter
