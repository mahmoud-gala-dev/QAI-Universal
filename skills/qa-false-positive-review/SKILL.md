---
name: qa-false-positive-review
description: "Use when a test fails or a scanner reports a candidate finding and before confirming it as a real Defect or creating an OpenSpec repair proposal."
---
# qa-false-positive-review

Read `.qa-intelligence/QA-CONSTITUTION.md` and `.qa-intelligence/references/REPORT-CONTRACT.md` before execution. Operate in `AUDIT_ONLY` mode; never loosen assertions or hide real failures to reduce finding counts.

## When to Use (& Boundary)
- Use after a failed test, imported static finding (e.g., Semgrep), or exploratory anomaly—**before** promoting `classification: "Defect candidate"` / `"Finding candidate"` to `"Defect"`.
- Hand confirmed defects to `qa-root-cause` or `qa-openspec-audit`; hand evidence integrity audits to `qa-evidence-verifier`.

## Procedure
1. **Reproduce cleanly on the same build:** Re-run the exact unchanged scenario on a clean synthetic fixture (no leftover state from previous tests) and confirm whether the symptom repeats.
2. **Verify expectation authority:** Check whether the expected result cites an `Approved requirement` or only an assumption, imported catalog row, or outdated ticket. Missing/conflicting authority stays `Needs clarification`.
3. **Run a control check:** Test a closely related valid input or passing peer flow under the same role and environment to rule out broken fixtures, expired test tokens, missing migrations, or locale/timezone setup mismatches.
4. **Deduplicate carefully:** Compare root symptom, endpoint/route, and requirement ID (not just title). Link duplicate symptoms to one canonical `BUG-*` ID in `notes` while preserving all linked `testIds` and `evidenceIds`.
5. **Record evidence for and against:** Explicitly state both confirming observations and alternative explanations. Only set `classification: "Defect"` when reproduction succeeds against an approved requirement with valid evidence.

## Decision Table & `report.json` Mapping
| Outcome | `classification` | `status` | Required record |
|---|---|---|---|
| Reproducible violation of approved rule | `Defect` | `Open` | Clean repro + approved source + `evidenceIds` |
| Environment / fixture / tool setup issue | `Environment` | `Blocked` | Exact blocker in `notes` |
| Conflicting or undocumented rule | `Clarification` | `Needs clarification` | Linked entry in `questions[]` |
| Confirmed duplicate | Same as canonical | Keep linked | Canonical `BUG-*` ID noted |
| Invalid/stale test assertion | `Technical` | `Needs clarification` | Exact discrepancy; do not silently rewrite baseline |

```json
{
  "id": "BUG-a1b2c3d4",
  "classification": "Clarification",
  "status": "Needs clarification",
  "confidence": "Unknown",
  "notes": "Reproduced on clean fixture, but spec does not define rounding for half-cents. Added Q-014."
}
```

## Checklist
- [ ] Reproduced on clean synthetic fixture and same `build`
- [ ] Expected behavior tied to an authoritative source (not guessed)
- [ ] Control case executed to rule out environment/role/fixture drift
- [ ] Arabic/RTL or locale mismatch ruled out before blaming business logic
- [ ] Duplicate findings linked to canonical ID without deleting evidence
