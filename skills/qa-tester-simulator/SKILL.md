---
name: qa-tester-simulator
description: "Use when brainstorming risk-based test scenarios from multiple tester and user personas, uncovering interrupted/recovery journeys, or expanding coverage beyond happy paths."
---
# qa-tester-simulator

Read `.qa-intelligence/QA-CONSTITUTION.md` and `.qa-intelligence/references/REPORT-CONTRACT.md` before execution. Hypotheses generated from persona walkthroughs remain **candidates** until validated against approved requirements and executed with evidence.

## Procedure
1. **Walk each high-risk feature from 6 distinct perspectives:**
   - **Junior tester:** Obvious UI flows, empty submits, misclicks, typos, confusing labels
   - **Senior QA:** Race conditions, stale tabs, cross-role/IDOR, state corruption, regression neighbors
   - **Business analyst:** Ambiguous policies, rounding/exceptions, missing acceptance criteria
   - **End user (incl. Arabic/RTL):** Slow/mobile viewport, keyboard navigation, mixed bidi input, browser Back/Forward
   - **Data engineer:** Duplicates, partial saves, export/reimport parity, soft-deleted references
   - **Integration owner:** Timeout, `500`/offline response, retry idempotency, webhook ordering
2. **Design 3 journeys per high-risk role:**
   - **Normal journey:** Complete valid flow end-to-end and verify persistence after reload
   - **Interrupted journey:** Browser refresh mid-form, Back button after submit, partial input, network drop/cancel
   - **Recovery journey:** Resume after error, retry failed save, sign back in after expiry without losing valid data or creating duplicates
3. **Rank and convert to traceable cases:** Prioritize by `(business impact × historical failure likelihood)` using `regression-review.json` when available. Record minimal reproducer and expected postconditions. Import structured cases via `.qa-intelligence/scripts/case_catalog.py RUN CASES.tsv` (they start `Not run`).

## Checklist
- [ ] All 6 personas applied to high-risk modules
- [ ] Normal, interrupted, and recovery journeys drafted per key role
- [ ] Mobile/RTL/Arabic user experience included when in scope
- [ ] Unsourced expectations logged in `questions[]` (never assumed bugs)
- [ ] Derived scenarios marked `Not run` until executed with evidence
