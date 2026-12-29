---
name: qa-change-impact
description: "Analyze impacted behavior before retest."
---
# qa-change-impact

Read `.qa-intelligence/QA-CONSTITUTION.md` and `.qa-intelligence/references/REPORT-CONTRACT.md` before execution. Respect host permissions.

Read Git diff and dependencies without switching branches. Map changes to requirement IDs, shared components and regression cases. Verify changed build and record remaining risk.

For SECOND_AUDIT compare baseline and actual patch against the OpenSpec design allowlist and existing contracts. Identify direct and transitive impacted requirements, routes, data, roles, tests and shared components. List required regression IDs before repair. Recheck final-build results before archive. Invoke qa-architecture-guard if scope or contract changes.
