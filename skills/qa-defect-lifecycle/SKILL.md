---
name: qa-defect-lifecycle
description: "Use when logging defects, root causes, authorized fixes, retest attempts and focused regression links inside report.json."
---
# qa-defect-lifecycle

Read `.qa-intelligence/QA-CONSTITUTION.md` and `.qa-intelligence/references/REPORT-CONTRACT.md` before execution. Respect `AUDIT_ONLY` vs. explicitly authorized `FIX_AND_VERIFY` boundaries.

## Procedure
1. **Log reproducible defects completely:** Assign each confirmed defect a unique `BUG-*` ID, `testIds`, `module`, `role`, `severity`, `priority`, `steps`, `expected`, `actual`, sanitized `evidenceIds`, `rootCause`, `confidence`, and `status`. Keep `Clarification` and `UX` items separate from confirmed `Defect` counts.
2. **Preserve initial failure history:** Never overwrite or delete original `Fail` attempts when updating an issue after a fix.
3. **Track authorized lifecycle states accurately:**
   - **`FIRST_AUDIT` (`AUDIT_ONLY`):** Propose fixes and create validated OpenSpec proposals via `qa-openspec` for confirmed defects only — zero app code edits.
   - **`SECOND_AUDIT` (`FIX_AND_VERIFY`):** Apply smallest authorized fix via `qa-openspec-remediate`, record `changedFiles`, `beforeBuild`, `afterBuild`, retest unchanged failing cases, and run impacted regressions.
   - Use honest intermediate states: `Open`, `Fix applied / pending retest`, `Retest failed`, `Blocked`, `Needs clarification`.
4. **Verify closure strictly:** Record `Fixed verified` only through `.qa-intelligence/scripts/qai.py verify-fix RUN BUG-ID ...` after `qa-evidence-verifier` review. Distinguish `Fixed verified` from `Archived` (`openspecChangeId`, `openspecStatus`, `archivePath`, `archiveCommand`, `archiveEvidence`).

## Checklist
- [ ] Unique `BUG-*` ID linked to `testIds`, `requirementIds`, and `evidenceIds`
- [ ] Initial `Fail` attempt preserved permanently
- [ ] `Clarification`/`UX` separated from confirmed `Defect` counts
- [ ] `Fixed verified` gated by changed build + passing retests + regressions
- [ ] `Archived` tracked separately from `Fixed verified`
