---
name: qa-root-cause
description: "Investigate root causes without inventing certainty."
---
# qa-root-cause

Read `.qa-intelligence/QA-CONSTITUTION.md` and `.qa-intelligence/references/REPORT-CONTRACT.md` before execution. Respect host permissions.

Reproduce and correlate browser result, approved API evidence, actual code and traces; use existing OpenTelemetry if available. Classify confirmed/suspected/unknown. Preserve failures and separate environment problems from defects.

- Reproduce twice before analysis; narrow to the first wrong value (input, request, server, data, rendering) and compare with a passing path.
- Output: symptom, reproduction, evidence IDs, cause with confidence (confirmed/suspected/unknown) and the check that would disprove it.
