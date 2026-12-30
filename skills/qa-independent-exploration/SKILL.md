---
name: qa-independent-exploration
description: "Use when performing unscripted exploratory QA from senior tester, BA and end-user perspectives to uncover edge cases and hidden workflow risks."
---
# qa-independent-exploration

Read `.qa-intelligence/QA-CONSTITUTION.md` and `.qa-intelligence/references/REPORT-CONTRACT.md` before execution. Respect audit mode (`AUDIT_ONLY` by default), authorized test scope, and host permissions. Never claim AI exploration replaces independent human QA judgment.

## Procedure
1. **Form independent expectations first:** Read approved requirements, user stories, and UI labels *before* reading implementation logic so you are not anchored to developer assumptions.
2. **Adopt four distinct lenses:**
   - **End user:** Clarity of flows, confusing labels, error recovery, empty states, loading feedback, mobile viewport (`375×667`), and Arabic/RTL usability when applicable.
   - **Senior tester:** Reload/back-button mid-flow, partial drafts, double-clicks, stale tabs, expired sessions, copy-paste weird strings, boundary lengths, and unexpected navigation sequences.
   - **Business analyst:** Missing policy rules, conflicting wording across screens, unhandled exceptions/approvals, and unintended side effects between modules.
   - **Adversarial user (safe, authorized only):** Direct URL navigation to restricted views, editing IDs in URL/query, unexpected MIME/file types, and bypassing client-side disabled buttons on synthetic test data.
3. **Prioritize and execute feasible probes:** Rank hypotheses by business impact and likelihood. Run scoped checks with real Playwright interaction (`.qa-intelligence/scripts/qai.py run` or project Playwright) on authorized loopback/staging fixtures.
4. **Classify findings cleanly:** Route suspected bugs through `qa-false-positive-review` before confirming them as `Defect`. Log UX polish separately as observations, missing policies in `report.json` `questions`, and link duplicates to existing canonical IDs.

## Checklist
- [ ] Expectations drafted independently from approved specs before inspecting code
- [ ] Alternate roles, interrupted flows (back/reload), and rapid actions probed
- [ ] Arabic/RTL layout and mixed bidi strings checked when in scope
- [ ] Exploratory cases logged with stable IDs and sanitized evidence (no duplicate issues)
- [ ] Business ambiguities routed to `questions`, not misreported as confirmed defects

## Output contract
- Return exploratory charter summary: personas used, journeys probed, new cases added (`testIds`), `Defect candidate` items vs. UX observations vs. open `questions`, `evidenceIds`, and explicit areas left unexplored.
