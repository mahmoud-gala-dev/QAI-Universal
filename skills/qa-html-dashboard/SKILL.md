---
name: qa-html-dashboard
description: "Generates offline multi-file HTML dashboard with inventory, requirements, tests, defects, fixes, evidence and handoff."
---
# qa-html-dashboard

Read the shared project constitution at `.qa-intelligence/QA-CONSTITUTION.md` before execution. Respect repository instructions and host permissions.

Populate the run's report.json per REPORT-CONTRACT.md. Use python .qa-intelligence/scripts/qai.py report <run-folder>. Generator creates index.html and separate pages with shared assets; no web server required. Review data validation and readiness warnings, check cross-links and evidence. Open index and test filters in browser if available; otherwise record static verification. Return exact path; preserve full dashboard folder and evidence. Do not invent results to make dashboard attractive.

For FIRST_AUDIT and SECOND_AUDIT follow OPENSPEC-CLOSED-LOOP.md: store OpenSpec identifiers, active/archive statuses, before/after build and paths in issue fields and notes. Use existing defects, fixed-defects, open-defects, change-history, regression, evidence and execution-logs pages. Add project fields with phase and first-run reference, and handoff rows for active/blocked/archived changes. Reconcile counts and verify the rendered details. Keep original report immutable. The existing HTML generator remains the renderer; no claim of a new native OpenSpec control page.
