---
name: qa-test-quality
description: "Use when reviewing existing unit, integration, or E2E tests for weak assertions, mocks that hide bugs, flakiness, skipped tests, or false confidence despite high code coverage."
---
# qa-test-quality

Read `.qa-intelligence/QA-CONSTITUTION.md` and `.qa-intelligence/references/REPORT-CONTRACT.md` before execution. Do not delete or weaken existing tests during `AUDIT_ONLY` review.

## When NOT to Use
- Use `qa-test-mutation` when you want to *execute* automated mutant injection in an isolated copy.

## Procedure
1. **Scan for structural red flags:** Inspect test files for:
   - Tests with zero assertions or only `expect(result).toBeDefined()` / HTTP `200` checks
   - Always-true assertions, tautologies, or assertions comparing code output against itself
   - Swallowed exceptions (`try/except pass`, ignored rejected promises)
   - Arbitrary sleeps (`waitForTimeout`, `time.sleep`) causing flakiness or hidden races
   - `.skip` / `.only` / `xit` / commented-out tests hiding broken coverage
   - Order dependence or shared mutable state between tests
   - Over-mocking that replaces the exact business logic, validation, or DB constraint under test
2. **Trace coverage claims honestly:** Distinguish line/branch coverage from behavioral strength. A 100% covered function with no outcome assertion has zero defect-detection value.
3. **Check Arabic/edge-case blind spots:** Note if tests only exercise ASCII happy paths and ignore empty/null, boundary, unauthorized-role, or RTL/Unicode inputs.
4. **Recommend minimal stronger assertions:** For every weak test, propose the *smallest* concrete assertion that would actually fail if the product rule broke.

## Output Format
| Test File :: Test Name | Weakness Category | Why It Passes When Broken | Minimal Stronger Assertion |
|---|---|---|---|
| `orders.spec.ts :: creates order` | Weak assertion / Over-mocked | Asserts `200` with mocked DB; skips stored total | Assert exact persisted `total` & `status` via real readback |

## Checklist
- [ ] Skipped/disabled tests enumerated explicitly (never ignored)
- [ ] Assertion-free, tautological, and over-mocked tests flagged
- [ ] Flaky waits/order dependencies identified
- [ ] Concrete stronger assertion provided per finding
- [ ] Optional Stryker/mutation gap handed to `qa-test-mutation` when warranted
