---
name: qa-bug-memory
description: "Use when checking historical defects across prior QAI runs, running predictive regression review, or linking recurring bugs to permanent regression tests."
---
# qa-bug-memory

Read `.qa-intelligence/QA-CONSTITUTION.md` and `.qa-intelligence/references/REPORT-CONTRACT.md` before execution. Inspect prior `report.json` runs strictly within the authorized project workspace; never overwrite historical run folders.

## Procedure
1. **Run predictive review after importing cases:**
   ```sh
   python .qa-intelligence/scripts/predictive.py RUN
   ```
   This reads earlier sibling runs for the same repository and writes `RUN/regression-review.json` (read-only over history; never alters readiness gates).
2. **Audit `skippedRuns` and suggestions:** Inspect any skipped historical runs (e.g., damaged evidence or schema errors) and review `suggestions[]` ordered by historical run count. Note: run count reflects historical appearances, *not* necessarily independent recurrences.
3. **Match by symptom and requirement (not title alone):** Before linking a historical defect, compare original `requirementIds`, failure symptom, root cause, and module. Historical matches are **never** current failures—execute the linked test on the current build to confirm status.
4. **Preserve institutional memory:** For recurring defects, record in the current issue's `notes`: prior `BUG-*` ID, root cause, escaped assertion, adjacent modules at risk, and the permanent regression `testId` added to prevent recurrence.
5. **Hand off gaps:** Pass `uncoveredRequirements` and `unmappedRequirements` from `regression-review.json` to `qa-requirement-gap`.

## Checklist
- [ ] `predictive.py RUN` executed after `case_catalog.py` import
- [ ] `skippedRuns` reviewed and disclosed
- [ ] Candidate matches verified by symptom + requirement (not title similarity)
- [ ] Historical failures never counted as current-run `Fail` or `Pass`
- [ ] Permanent regression `testId` linked for every recurring confirmed defect
