---
name: qa-coverage-evidence
description: "Use when auditing requirement-to-test traceability, evidence integrity, untested modules and readiness warnings before generating the dashboard."
---
# qa-coverage-evidence

Read `.qa-intelligence/QA-CONSTITUTION.md` and `.qa-intelligence/references/REPORT-CONTRACT.md` before execution. Respect audit mode (`AUDIT_ONLY` by default) and host permissions. Do not fabricate links, percentages, approvals, or evidence hashes.

## Procedure
1. **Run structural validation first:** Execute `.qa-intelligence/scripts/qai.py validate RUN` and capture every warning (invalid/duplicate IDs, missing evidence files, SHA-256 hash mismatches, inconsistent latest attempts, unknown requirements, or rejected `Fixed verified` claims).
2. **Audit requirement traceability:** Check every `Approved requirement` in `report.json` `requirements`:
   - Confirm at least one required test case references its ID in `requirementIds`.
   - Confirm latest execution status is `Pass` on the **current** `project.build` (stale passes on older builds do not count as current coverage).
   - Separate `Approved requirement` coverage from `Imported case` or exploratory checks.
3. **Audit evidence integrity & redaction:** Verify every `evidence` entry points to a real file inside `RUN/evidence/`, matches its recorded `sha256`, and contains no unredacted credentials, tokens, or real customer PII. Distinguish executed command evidence from imported external claims.
4. **Surface blind spots honestly:** List untested modules from `inventory`, `Blocked` or `Not run` cases with reasons, unmapped test IDs, open `questions`, and confirm `inventoryComplete` is `true` only when the entire in-scope product was actually inventoried.
5. **Compute gate conservatively:** Check readiness strictly from recorded evidence. Never treat screenshots alone or high test counts as universal proof of quality or correctness.

## Checklist
- [ ] `qai.py validate RUN` executed and every warning resolved or explicitly reported
- [ ] All `evidence` files exist inside `RUN/evidence/` with matching SHA-256 hashes
- [ ] Zero secrets/PII visible in saved logs or screenshots
- [ ] Stale passes (older `build`), `Blocked`, and `Not run` items kept visible—not hidden
- [ ] No artificial percentages or invented approvals anywhere in `report.json`

## Output contract
- Return exact coverage ratios (`mapped/approved`, `passing on current build/approved`), untested modules, validation warnings, integrity issues, and the conservative gate status (`READY FOR QA` vs. `NOT READY`).
- Regenerate the dashboard with `.qa-intelligence/scripts/qai.py report RUN` after any recorded audit updates.
