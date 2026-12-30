---
name: qa-nonfunctional
description: "Use when doing a high-level non-functional triage across accessibility, responsive layout, RTL, compatibility, performance, and resilience before delegating deep checks."
---
# qa-nonfunctional

Read `.qa-intelligence/QA-CONSTITUTION.md` and `.qa-intelligence/references/REPORT-CONTRACT.md` before execution. Respect repository instructions, host permissions, and authorized non-production limits.

## Delegation Boundary (Use Specialists for Depth)
This skill coordinates lightweight cross-cutting triage; delegate deep execution to the dedicated owner:
- **Accessibility / keyboard / WCAG / contrast** → `qa-accessibility`
- **Load, latency, k6, Lighthouse, benchmarks** → `qa-performance`
- **Auth, RBAC, IDOR, tenant isolation** → `qa-roles-security`
- **Arabic RTL, bidi, locale round-trips** → `qa-arabic-localization`
- **Pixel/layout baseline comparisons** → `qa-visual-regression`

## Procedure
1. **Confirm targets & thresholds:** Identify supported browsers/viewports, accessibility targets, recovery expectations, and any *approved* performance thresholds (never invent SLAs).
2. **Check quick cross-cutting baselines:**
   - Responsive check at desktop (`1280×800`) and mobile (`375×667`) viewports
   - RTL layout smoke check when Arabic is in scope
   - Safe fault/recovery handling (empty state, offline/network error, timeout message) on isolated fixtures
3. **Hand off deep audits:** Route specialized checks to the skills listed above. Do not run production load tests or claim WCAG/security compliance from an automated scan alone.
4. **Record gaps honestly:** Missing tools, browsers, or load approvals stay `Blocked` or `Not run` with exact reason in `report.json`.

## Checklist
- [ ] Supported browsers/viewports and approved thresholds documented
- [ ] Deep checks delegated to specialist skills (no duplicate conflicting reports)
- [ ] Recovery/error states checked on synthetic fixtures only
- [ ] Unexecuted or unapproved areas explicitly marked `Blocked` / `Not run`
