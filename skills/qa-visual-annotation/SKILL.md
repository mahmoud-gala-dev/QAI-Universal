---
name: qa-visual-annotation
description: "Use when capturing and annotating failed browser assertion screenshots while preserving unaltered originals and masking sensitive fields."
---
# qa-visual-annotation

Read `.qa-intelligence/QA-CONSTITUTION.md` and `.qa-intelligence/references/REPORT-CONTRACT.md` before execution. Respect audit mode (`AUDIT_ONLY` by default), authorized test scope, and host permissions.

## Inputs and preconditions
- Approved Playwright `plan.json` targeting synthetic data only (`captureScreenshots: true`).
- Declared `maskSelectors` for secrets, tokens, or personal/dynamic regions (password inputs are masked automatically by core).
- Isolated browser execution via `.qa-intelligence/scripts/qai.py run RUN`.

## Procedure
1. **Configure sanitized capture:** Enable `captureScreenshots: true` and specify explicit `maskSelectors` in `plan.json`. Never enable raw trace/video unless `syntheticDataOnly: true` is explicitly confirmed.
2. **Execute the failing case:** Run `.qa-intelligence/scripts/qai.py run RUN --case TC-ID`. When an assertion fails and the target locator has a visible bounding box inside the viewport, core automatically writes both `original.png` and `annotated.png` into `RUN/evidence/<case-id>/<attempt>/`.
3. **Verify annotation accuracy:** Visually inspect `annotated.png` against `original.png` to confirm the highlight box marks the actual failing assertion element (not necessarily root cause), text/badges are readable (including Arabic/RTL layouts), and no PII/secrets leaked outside masks.
4. **Handle missing bounding boxes:** If the failing target is hidden, detached, off-screen, or viewport-less, do not fabricate a drawing; link `original.png` (if captured) plus `execution.json` runtime logs and console/network diagnostics instead.
5. **Preserve evidence integrity:** Never overwrite or edit `original.png`. Keep both `original.png` and `annotated.png` as separate `evidence` records with valid SHA-256 hashes.

## Checklist
- [ ] Synthetic data only and `maskSelectors` declared before capture
- [ ] `original.png` preserved unaltered alongside `annotated.png`
- [ ] Highlight box verified on the intended element (note: marks symptom, not root cause)
- [ ] No sensitive data, tokens, or real user PII visible anywhere in either image
- [ ] Evidence IDs registered in `report.json` with valid hashes

## Output contract
- Return a mapping per failing case: `caseId`, `step`, `build`, `viewport`, `originalEvidenceId`, `annotatedEvidenceId` (or `null` with technical fallback reason), and any visual/masking warnings.
- Store evidence metadata inside `report.json` under `evidence` (`kind: "Screenshot"` / `"Annotated screenshot"`) and link from the test attempt and finding.
