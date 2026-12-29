---
name: qa-regression
description: "Run focused regression and verify changed-build fixes."
---
# qa-regression

Read `.qa-intelligence/QA-CONSTITUTION.md` and `.qa-intelligence/references/REPORT-CONTRACT.md` before execution. Respect host permissions.

Keep original failed case unchanged, run same case after fix, execute impacted regression IDs. Update issues only with actual evidence and changed files. Never loosen assertions to pass.

For SECOND_AUDIT run every linked initial failing case with unchanged assertions and every required impacted regression plus applicable baseline suites on the final build. Preserve before/after evidence and original test IDs. Block archive for Fail, Blocked, Not run, stale build, missing evidence or unexplained new baseline failure. Never substitute a single successful case for all linked tests.
