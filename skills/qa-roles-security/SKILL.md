---
name: qa-roles-security
description: "Verifies authorized access, object/tenant isolation and scoped security-related business rules."
---
# qa-roles-security

Read the shared project constitution at `.qa-intelligence/QA-CONSTITUTION.md` before execution. Respect repository instructions and host permissions.

Only authorized nonproduction test targets. Map role and object ownership matrix, test both UI visibility and server authorization with separate test identities; unauthenticated, wrong role, wrong tenant/facility, expired session where approved. Use safe fixtures and avoid destructive or high-volume security probing. Record denial plus no unintended data change. Report suspected risks without claiming a penetration test or certification. Redact sensitive data.
