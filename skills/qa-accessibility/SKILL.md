---
name: qa-accessibility
description: "Check accessibility on changed or selected screens."
---
# qa-accessibility

Read `.qa-intelligence/QA-CONSTITUTION.md` and `.qa-intelligence/references/REPORT-CONTRACT.md` before execution. Respect host permissions.

Use existing axe integration if available and actual keyboard/focus checks. Record WCAG criteria only when verified; tools do not prove full accessibility. Missing tools or browser blocked must be recorded.

- Check keyboard-only completion, visible focus, labels and names, error announcement, contrast, 200% zoom, and RTL reading order when Arabic is in scope.
- Output: page, element, observed behaviour, criterion (only if verified), severity and evidence.
