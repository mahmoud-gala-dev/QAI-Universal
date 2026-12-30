---
name: qa-openspec-audit
description: "Use when running First Audit (AUDIT_ONLY) to discover and reproduce defects, save evidence and propose OpenSpec changes without editing app source."
---
# qa-openspec-audit

Read project instructions, `.qa-intelligence/QA-CONSTITUTION.md`, `.qa-intelligence/references/OPENSPEC-CLOSED-LOOP.md` and `.qa-intelligence/references/REPORT-CONTRACT.md`. Respect host permissions. All commands run in the target project, not the QAI source repository.

Mode FIRST_AUDIT (AUDIT_ONLY). Run qa-orchestrator and applicable specialists through real engineering, Playwright, API, data, authorization, integration and nonfunctional tests; use the target project's existing tooling first. Do not change application code, business rules, dependency versions, app config or production data. Only authorized isolated test setup, test artifacts, reports and proposed OpenSpec changes may be written. Capture initial tracked/untracked application-source state and preserve preexisting user edits; compare at end.
For each confirmed defect with approved expected behavior, stable ID, reproducible failed test and original evidence, invoke qa-openspec to create or update one QAI-owned change (group only documented common root causes with independently verifiable tests). Never turn an unconfirmed suspicion, missing environment, flaky test or business question into a confirmed defect. Preserve unresolved findings separately and report blockers. Use native OpenSpec schema and validation. Do not apply or archive any change. Keep all tasks unchecked except genuinely completed planning tasks; implementation, retest and regression tasks remain unchecked.
Save FIRST-AUDIT manifest and evidence index per the shared contract, baseline passing/failing/blocked test matrix, source fingerprints, architectural constraints, dependency/contract inventory, exact reproduction commands, before screenshots (annotated copies separately), build IDs, and scope. Link BUG IDs, change IDs, requirement IDs and test IDs both ways. Generate the first dashboard and a handoff summary. Stop at the boundary and await a separate explicit SECOND_AUDIT authorization; do not automatically repair. Report confirmed defects, validated proposals, pending proposals, blocked findings, untested scope and exact artifact paths.

Before planning use qa-case-intelligence: discover/import cases and derive approved requirement-based gaps. Store source mappings. Invoke qa-resource-optimizer for reviewed Gemini batch analysis; no API key or consent means pending analysis.
