---
name: qa-state-transition
description: "Use when exercising allowed, forbidden, repeated and terminal workflow transitions across roles and entry points."
---
# qa-state-transition

Read `.qa-intelligence/QA-CONSTITUTION.md` and `.qa-intelligence/references/REPORT-CONTRACT.md` before execution. Respect audit mode (`AUDIT_ONLY` by default), authorized test scope, and host permissions. Use stable requirement and case IDs. Keep unexecuted cases `Not run` and attach sanitized evidence to every observed outcome.

## Inputs and preconditions
- Approved specification, workflow diagram, or state enum definitions in source code (treat code behavior as observed, not automatically approved).
- Isolated test accounts covering every role permitted or forbidden from triggering transitions.
- Synthetic records initialized in each testable starting state.

## Procedure
1. **Build the transition matrix:** Enumerate every `state × action × role` combination from approved requirements. Mark each cell as `Allowed`, `Forbidden`, or `Unknown`.
2. **Test allowed transitions:** Execute each valid transition via the intended entry point (UI and/or API). Verify the new persisted state after reload or fresh query, actor/timestamp audit fields, and expected side effects.
3. **Test forbidden transitions:** Attempt backward jumps, skipped steps, terminal-state edits, and unauthorized role calls directly against the API as well as the UI. Assert rejection status, unchanged persisted state, unchanged event/audit count, and no partial writes.
4. **Test repeated and out-of-order submissions:** Double-click submit controls, replay the same transition request, and attempt stale-version updates. Confirm idempotency or explicit conflict handling without duplicate records.
5. **Log unknown edges:** Any transition not specified by an approved source goes into `questions` with the exact file/spec gap rather than an assumed Pass or Fail.

## Checklist
- [ ] Initial state validation and creation defaults
- [ ] Every allowed forward/cancel/reopen transition
- [ ] Forbidden transitions blocked server-side (not just hidden in UI)
- [ ] Terminal states immutable across UI, API, and batch/import paths
- [ ] Audit/history entries match actual transition count (no phantom duplicates)

## Output contract
- Record cases in `report.json` with layer (`UI` or `API`), linked `requirementIds`, `status` (`Pass`, `Fail`, `Blocked`, `Not run`, or `N/A` with reason), and evidence IDs pointing to sanitized logs or screenshots.
- Return the `state × action × role` matrix, counts by outcome, confirmed defects vs. defect candidates, and open source-gap questions.
