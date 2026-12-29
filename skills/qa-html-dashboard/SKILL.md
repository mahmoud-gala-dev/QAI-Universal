---
name: qa-html-dashboard
description: "Generates offline multi-file HTML dashboard with inventory, requirements, tests, defects, fixes, evidence and handoff."
---
# qa-html-dashboard

Read the shared project constitution at `.qa-intelligence/QA-CONSTITUTION.md` before execution. Respect repository instructions and host permissions.

Populate the run's report.json per REPORT-CONTRACT.md. Use python .qa-intelligence/scripts/qai.py report <run-folder>. Generator creates index.html and separate pages with shared assets; no web server required. Review data validation and readiness warnings, check cross-links and evidence. Open index and test filters in browser if available; otherwise record static verification. Return exact path; preserve full dashboard folder and evidence. Do not invent results to make dashboard attractive.
