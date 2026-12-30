---
name: qa-regression
description: "Use when retesting fixed defects on a new build, running impacted or full regression suites after code changes, or deciding whether a changed build broke existing behavior."
---
# qa-regression

Read `.qa-intelligence/QA-CONSTITUTION.md` and `.qa-intelligence/references/REPORT-CONTRACT.md` before execution. Never alter assertions, skip failing checks, or overwrite historical failed attempts to make a build appear green.

## Procedure
1. **Confirm build changed:** Record both `beforeBuild` and the new `afterBuild` produced by `qai.py` (`build_id`). A fix claimed on the same build fingerprint cannot pass verification.
2. **Preserve baseline history:** Keep every original failing case ID and its exact assertions unchanged. Append new execution attempts rather than replacing prior `Fail` records.
3. **Execute required scope:**
   - Every linked initially failing case (`testIds`)
   - Every impacted regression case identified by `qa-change-impact` and `regression-review.json` (`.qa-intelligence/scripts/predictive.py RUN`)
   - Applicable baseline suites (unit, build, API, UI, bilingual/RTL if changed)
   Run the QAI runner when appropriate:
   ```sh
   python .qa-intelligence/scripts/qai.py run RUN --case TC-ID
   ```
   (`qai.py run` exits `0` only if all executed cases pass; `1` on `Fail` or `Blocked`.)
4. **Update and verify fixes only with evidence:** After all linked failures and regressions pass on `afterBuild`, invoke `qa-evidence-verifier` and then record the fix via:
   ```sh
   python .qa-intelligence/scripts/qai.py verify-fix RUN BUG-ID --description "..." --files path/to/file --regressions TC-REG-1 TC-REG-2
   ```
   If regression is genuinely unnecessary, pass `--regression-reason "..."` with concrete justification.
5. **Block closure on any gap:** Any `Fail`, `Blocked`, `Not run`, stale `build`, missing evidence, or unexplained baseline failure keeps the issue and OpenSpec change active.

## Red Flags
- **Red flag:** Re-running only one passing test and marking the defect `Fixed verified` while other linked `testIds` remain stale or failed.
- **Red flag:** Editing a failing assertion so it matches the new broken output.

## Checklist
- [ ] `afterBuild` differs from `beforeBuild`
- [ ] Original failing cases executed unchanged with new evidence appended
- [ ] All impacted regressions executed on the final build
- [ ] Newly introduced failures opened as new candidate findings (not buried)
- [ ] `qai.py verify-fix` run only after `qa-evidence-verifier` review
