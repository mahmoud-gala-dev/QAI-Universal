---
name: qa-defect-lifecycle
description: "Use when logging defects, root causes, authorized fixes, retest attempts and focused regression links inside report.json."
---
# qa-defect-lifecycle

Read the shared project constitution at `.qa-intelligence/QA-CONSTITUTION.md` before execution. Respect repository instructions and host permissions.

Each confirmed defect has unique ID, source case, module, role, severity, priority, steps, expected/actual, evidence, root cause confidence and status. Keep initial failure. In AUDIT_ONLY propose fixes but do not change app. In FIX_AND_VERIFY change smallest authorized code scope, record files and before/after build (use actual commit or diff hash when dirty), rerun failing case, confirm later successful retest and regression with evidence. Do not mark Fixed verified if regression not passed, or retest missing. Use Fix applied / pending retest, Retest failed, Open, Blocked as appropriate. Separate clarification and UX from confirmed defect count.

FIRST_AUDIT: create validated OpenSpec proposals via qa-openspec for confirmed defects only; no application fix. SECOND_AUDIT: use qa-openspec-remediate and record verification via existing verify-fix gate. Record openspecChangeId, openspecStatus, firstRun, archivePath, archiveCommand and archiveEvidence in issue notes/fields, with stable IDs; distinguish Fixed verified from Archived. Never archive just because a patch exists.
