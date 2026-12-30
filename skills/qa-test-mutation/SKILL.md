---
name: qa-test-mutation
description: "Use when evaluating whether an existing test suite catches real logic bugs by injecting controlled mutants into an isolated disposable copy of source code."
---
# qa-test-mutation

Read `.qa-intelligence/QA-CONSTITUTION.md` and `.qa-intelligence/references/REPORT-CONTRACT.md` before execution. Mutation testing modifies code deliberately—run it **exclusively** inside an isolated disposable copy or authorized mutation runner, never against the live working tree or uncommitted user edits. Never install mutation tools without explicit approval.

## When NOT to Use
- Use `qa-test-quality` first for fast static audit of weak/missing assertions before spending time on mutation runs.

## Inputs and Preconditions
- Green baseline test suite on the untouched copy (do not run mutation testing on a red suite).
- Approved mutation tool (e.g., Stryker for JS/TS, mutmut/cosmic-ray for Python) scoped to critical/changed business rules.
- Explicit timeout and file scope limits.

## Procedure
1. **Verify untouched green baseline:** Confirm the target test suite passes cleanly and record the exact command, build, seed, and tool version.
2. **Scope mutants intentionally:** Target changed or high-risk business logic (pricing, permissions, state guards, boundary comparisons, validation rules) rather than generated code or trivial boilerplate.
3. **Execute & import normalized results:** Run the tool inside the disposable copy. For Stryker JSON output, import into `report.json` with:
   ```sh
   python .qa-intelligence/scripts/qai.py import-results RUN stryker RELATIVE-PATH --label mutation --build CURRENT-BUILD --command "..." --exit-code CODE
   ```
4. **Classify every mutant accurately:** Report `killed`, `survived`, `equivalent`, `timeout`, and `invalid`/`noCoverage` separately. Compute mutation score strictly as:
   `killed / (killed + survived)` (or `N/A` if denominator is `0`).
5. **Convert survivors into concrete gaps:** Link each meaningful surviving mutant to the exact line/operator, missing assertion, and proposed stronger test case. Confirm the untouched workspace hash is unchanged after cleanup.

## `report.json` Mapping & Checklist
Store records under `layer: "Mutation"`:
- [ ] Executed in disposable copy; live workspace untouched
- [ ] Green baseline recorded prior to mutation run
- [ ] Tool, version, seed, and scoped file list recorded
- [ ] Mutant categories separated (`killed`, `survived`, `equivalent`, `timeout`, `noCoverage`)
- [ ] Survivors mapped to concrete missing assertions (never merged with line coverage)
