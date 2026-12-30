---
name: qa-visual-regression
description: "Use when capturing deterministic screenshots with synthetic data and comparing them against reviewed, approved visual baselines."
---
# qa-visual-regression

Read `.qa-intelligence/QA-CONSTITUTION.md` and `.qa-intelligence/references/REPORT-CONTRACT.md` before execution. Respect audit mode (`AUDIT_ONLY` by default), authorized test scope, and host permissions. Capture screenshots **only** with synthetic test data and declared masks for secrets/dynamic regions. Never auto-approve replacement baseline images.

## Inputs and preconditions
- Approved baseline screenshot directory (or explicit declaration that no baseline exists yet).
- Declared mask selectors for dynamic content (timestamps, random IDs, live counters, avatars) and explicit pixel/percent tolerance defined by the project.
- Deterministic synthetic fixture dataset and pinned rendering settings.

## Procedure
1. **Stabilize the capture environment:** Pin browser engine and version, viewport dimensions (e.g., `1280×800` desktop and `375×667` mobile), `device_scale_factor: 1`, locale, color scheme (light/dark), font availability, and disable animations (`animations: 'disabled'`).
2. **Wait for deterministic readiness:** Wait for network idle / key landmark visibility and verify fonts/images are loaded before taking the capture. Apply explicit masks (`maskSelectors`).
3. **Compare against approved baselines:** Run diff comparison (pixel diff or project Playwright `toHaveScreenshot` config) using the project's declared tolerance. Do not loosen thresholds to hide regressions.
4. **Preserve three artifacts per diff:** Retain the **baseline**, the **current** capture, and the **diff** image inside the run's `evidence/` folder with SHA-256 hashes recorded in `report.json`.
5. **Triage differences accurately:** Separate real layout/UI defects (overlap, clipping, missing icons, broken RTL alignment, theme bleed) from expected intentional changes or anti-aliasing noise. Missing baselines require human review before acceptance.

## Checklist
- [ ] Synthetic data only and sensitive fields masked
- [ ] Browser, viewport, DPR, locale, theme, and animations pinned
- [ ] Baseline, current, and diff images preserved with hashes
- [ ] Real regressions distinguished from intentional updates/noise
- [ ] Zero automatic baseline overwrites

## Output contract
- Attach sanitized captures and diffs in `report.json` under `evidence` with `kind: "Screenshot"` or `"Annotated screenshot"`.
- Summarize each screen × viewport × theme × locale combination as `Pass`, `Fail` (with diff explanation), `Blocked` (missing baseline or browser), or `Not run`.
