---
name: qa-business-logic
description: "Use when verifying approved business invariants, formulas, rounding and boundary constraints across UI, API and import entry points."
---
# qa-business-logic

Read `.qa-intelligence/QA-CONSTITUTION.md` and `.qa-intelligence/references/REPORT-CONTRACT.md` before execution. Respect audit mode (`AUDIT_ONLY` by default), authorized test scope, and host permissions. Use stable requirement and case IDs. Keep unexecuted cases `Not run` and attach sanitized evidence to every observed outcome.

## Inputs and preconditions
- Approved business rules, policies, formulas, validation limits, and role exceptions.
- List of all entry points that mutate or compute the rule (UI form, REST/GraphQL API, bulk import, background job).
- Synthetic datasets with exact expected outputs derived independently from the specification (not copied from application code).

## Procedure
1. **Extract rule definitions:** For each business rule, record its authoritative source, scope, units/precision, rounding mode, timezone assumptions, role exceptions, and conflict policy.
2. **Design boundary inputs:** For every numeric, date, length, or count constraint test: minimum - 1, minimum, nominal value, maximum, maximum + 1, zero, negative, empty/null, and precision edge values (e.g., `0.005`, large values, duplicate keys).
3. **Compare across entry points:** Submit the same synthetic boundary inputs through UI, API, and import/batch entry points where applicable. Check that server-side validation enforces the rule even when client-side validation is bypassed.
4. **Verify persistence and recalculation:** Reload the record and confirm stored values, derived totals, and side effects match the specification. For uniqueness rules, test create duplicate, edit existing record keeping its own key, and restore/unarchive collisions.
5. **Distinguish bug vs. ambiguity:** If code contradicts an approved rule, log a `Defect candidate` with independent calculation proof. If no approved rule exists, log an entry in `questions`.

## Checklist
- [ ] Totals, discounts, taxes, and rounding verified with independent expected values
- [ ] Boundary values (`min-1`, `min`, `max`, `max+1`) checked server-side
- [ ] Uniqueness handles case/whitespace normalization, self-updates, and soft-deleted rows
- [ ] Date/time windows handle inclusive vs. exclusive bounds and DST/timezone edges
- [ ] Consistency across UI, API, and import/export paths

## Output contract
- Return a `rule × entry point` matrix mapping each invariant to `testIds`, inputs, expected vs. actual results, and `evidenceIds`.
- Persist verified cases and findings in `report.json` with exact source citations.
