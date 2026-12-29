---
name: qa-bug-memory
description: "Preserve issue history across runs and handoffs."
---
# qa-bug-memory

Read `.qa-intelligence/QA-CONSTITUTION.md` and `.qa-intelligence/references/REPORT-CONTRACT.md` before execution. Respect host permissions.

Review prior report.json records only within authorized workspace; match same requirement and symptoms, not just title. Preserve stable IDs and attempt history; do not overwrite old runs. Record recurring issues.

## Predictive review
Run python .qa-intelligence/scripts/predictive.py RUN after importing cases. Review regression-review.json by run count. Compare the original symptom and requirement before accepting a match. Record root cause, escaped assertion, adjacent modules and a permanent regression case ID in the current issue notes. Review skippedRuns separately. Historical matches never count as current failures.
