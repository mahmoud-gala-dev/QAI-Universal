---
name: qa-release-gate
description: "Evaluate scoped handoff readiness conservatively."
---
# qa-release-gate

Read `.qa-intelligence/QA-CONSTITUTION.md` and `.qa-intelligence/references/REPORT-CONTRACT.md` before execution. Respect host permissions.

Run report generator and inspect validation warnings, required tests, approved requirement coverage, blocked and unverified fixes. Do not promote developer readiness to product release acceptance.

Closed-loop gate: a verified defect and a successfully archived change are separate facts. Check required architecture guard, final-build retest and regression, strict validation and archive evidence. Keep unarchived or blocked changes visible. Do not claim cycle complete when any in-scope required change is unresolved, even if a dashboard scope gate says READY FOR QA.

## Predictive review
Reconcile regression-review.json with the final build. For each suggestion record executed test IDs or a reviewed exclusion. List unresolved coverage gaps, stale runs and outstanding decisions separately. Withhold positive recommendations for unresolved required coverage. Report scope, build, evidence links and remaining owners. Never deploy.
