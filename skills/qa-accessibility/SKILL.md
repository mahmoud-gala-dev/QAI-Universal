---
name: qa-accessibility
description: "Use when auditing web accessibility with automated axe/Lighthouse checks plus keyboard navigation, focus states, contrast and Arabic RTL checks."
---
# qa-accessibility

Read `.qa-intelligence/QA-CONSTITUTION.md` and `.qa-intelligence/references/REPORT-CONTRACT.md` before execution. Respect audit mode (`AUDIT_ONLY` by default), authorized test scope, and host permissions. Never install accessibility packages without explicit user approval.

## Inputs and preconditions
- Running local or staging test environment with synthetic data.
- Existing project axe/accessibility tooling (check `qai.py tools` output first); if absent, record automated scan as `Blocked` and proceed with manual/browser checks where permitted.

## Procedure
1. **Run available automated checks:** Execute project-configured axe-core / Lighthouse accessibility checks if available, or import their existing JSON reports with `.qa-intelligence/scripts/qai.py import-results`. Note that automated tools catch only a subset of WCAG issues and never prove full compliance.
2. **Keyboard-only walkthrough:** Navigate key flows using only `Tab`, `Shift+Tab`, `Enter`, `Space`, `Escape`, and arrow keys. Confirm every interactive control is reachable, operable, has a logical tab order, and exhibits no keyboard trap.
3. **Focus and dialog management:** Check visible focus indicators on all controls. Verify modals/drawers trap focus while open, close on `Escape`, and return focus to the triggering element.
4. **Semantics, labels, and errors:** Confirm form inputs have programmatic labels (`<label>`, `aria-label`, or `aria-labelledby`), images have meaningful `alt` (or empty `alt=""` if decorative), landmarks/headings are structured, and validation errors are announced (e.g., `role="alert"` / `aria-describedby`).
5. **Visual and RTL checks:** Test 200% zoom and mobile viewport (375×667) for horizontal overflow or clipped controls. Check color contrast ratios for text and UI states (do not convey meaning by color alone). When Arabic is in scope, verify `dir="rtl"`, `lang="ar"`, mirrored icons, and coherent reading/focus order.

## Checklist
- [ ] Keyboard-only completion of primary user journey
- [ ] Visible focus ring on interactive elements
- [ ] Programmatic labels and error announcements on form fields
- [ ] Contrast verified on normal text, muted text, badges, and buttons
- [ ] 200% zoom and narrow viewport without overlapping/unreachable controls
- [ ] RTL reading and tab order (when Arabic is in scope)

## Output contract
- Record cases in `report.json` with `layer: "Accessibility"`.
- Report each issue with page/route, element selector, observed behavior, WCAG criterion **only when actually verified**, severity, and sanitized screenshot/log `evidenceIds`. Clearly list unexecuted checks as `Not run` or `Blocked`.
