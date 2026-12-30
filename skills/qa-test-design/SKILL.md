---
name: qa-test-design
description: "Use when designing traceable positive, negative, boundary, state, decision, integration and regression test cases from approved requirements."
---
# qa-test-design

Read `.qa-intelligence/QA-CONSTITUTION.md` and `.qa-intelligence/references/REPORT-CONTRACT.md` before execution. Respect repository instructions and host permissions. **Never invent assertions or equate raw case count with full coverage.**

## Procedure
1. **Start with case intelligence:** Invoke `qa-case-intelligence` and `qa-requirements` before drafting new cases. Keep human-authored catalog definitions separate from execution reports and preserve external IDs.
2. **Derive risk-based scenarios:** For every in-scope requirement cover applicable partitions: happy path, negative/invalid input, mandatory fields, boundary values (`min-1`/`min`/`max`/`max+1`), duplicates/idempotency, state transitions, persistence, role/tenant isolation, pagination/sorting/filtering, concurrency, Arabic/RTL, and downstream effects. Use equivalence classes and decision tables to avoid redundant permutations.
3. **Record complete case metadata:** Assign stable `id`, `module`, `title`, `requirementIds`, `role`, `layer`, `risk`, `required`, `preconditions`, `steps`, `expected`, and initial `status: "Not run"` (or `"N/A"` with explicit `reason`).
4. **Keep expectations immutable:** During execution, update `actual`, `status`, `attempts`, and `evidenceIds` — never rewrite `expected` to hide a bug.

## Checklist
- [ ] `qa-case-intelligence` reviewed before creating new cases
- [ ] Every approved requirement mapped to risk-weighted cases or explicit gap
- [ ] Equivalence classes & boundaries used (no bloated duplicate permutations)
- [ ] Initial status set to `Not run` with clear `expected` outcome
