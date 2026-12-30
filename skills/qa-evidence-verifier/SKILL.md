---
name: qa-evidence-verifier
description: "Use when validating run integrity, checking SHA-256 evidence hashes, reviewing purported Fixed verified claims, or before closing an OpenSpec change or issuing a release-readiness summary."
---
# qa-evidence-verifier

Read `.qa-intelligence/QA-CONSTITUTION.md` and `.qa-intelligence/references/REPORT-CONTRACT.md` before execution. Respect host permissions.

**Violating the letter of the evidence gate is violating the spirit of QAI.** Prose checkboxes, verbal assurances, or stale screenshots never substitute for fresh, hash-verified artifacts on the current build.

## Ownership Boundary (vs. Adjacent Skills)
- **`qa-false-positive-review`** runs *before* confirming a finding is a `Defect`.
- **`qa-evidence-verifier` (this skill)** audits the integrity of recorded attempts, hashes, build IDs, and `Fixed verified` proofs.
- **`qa-release-gate`** consumes verified evidence to produce the conservative scoped handoff decision.

## Procedure
1. **Run structural validation first:**
   ```sh
   python .qa-intelligence/scripts/qai.py validate RUN
   ```
   A non-zero exit code means structural warnings exist; inspect every warning individually.
2. **Verify evidence files and hashes:** Confirm every `evidenceId` resolves to an existing sanitized file under `evidence/` whose `sha256` matches actual disk bytes. Reject external paths, symlinks, missing traces, or unredacted secrets/PII.
3. **Audit `Pass`/`Fail` honesty:** Open raw runtime logs (`execution.json`) and screenshots—original vs. annotated—to confirm actual outcomes match recorded `status` and `actual`. Recompute summary counts from `tests[]` and `issues[]`; do not trust handwritten totals.
4. **Verify `Fixed verified` gates:** Confirm every claimed fix has:
   - `classification: "Defect"`, non-empty `appliedFix` and `changedFiles`
   - Different `beforeBuild` and `afterBuild`
   - Initial `Fail` attempt on `beforeBuild` and later `Pass` attempt on `afterBuild` for every linked test in `testIds` (all with valid evidence)
   - Passing `regressionIds` on `afterBuild` (or explicit `regressionReason`)
   Only after passing review should `.qa-intelligence/scripts/qai.py verify-fix RUN BUG-ID ...` record the status.
5. **For OpenSpec closure:** Cross-check both `FIRST_AUDIT` and `SECOND_AUDIT` manifests, original screenshot hashes, architecture guard outcome, and native CLI validation/archive logs. Reject drift, altered assertions, or unapproved spec edits.

## Rationalizations to Reject
| Excuse | Reality |
|---|---|
| "The developer says it's fixed and unit tests passed." | Without prior `Fail` on `beforeBuild` and fresh `Pass` on `afterBuild`, keep it `Fix applied / pending retest`. |
| "Structural `validate` returned 0 warnings." | Structural checks cannot detect semantic dishonesty or weak assertions—spot-check real logs and images. |
| "Only one linked test was rerun; the rest look similar." | Every linked failing test must pass on the final build with evidence. |

## Output Contract
- List checked `testIds`/`issueIds`, recomputed counts, hash mismatches, stale builds, missing artifacts, rejected `Fixed verified` claims, and explicit `PASS` / `REJECT` verdict per item.
- **Checklist:**
  - [ ] `qai.py validate RUN` executed and every warning addressed
  - [ ] Disk existence and SHA-256 confirmed for sampled/critical evidence
  - [ ] Original vs. annotated screenshots and `execution.json` match claims
  - [ ] Every `Fixed verified` defect meets fail-then-pass + changed-build + regression gates
