---
name: qa-html-dashboard
description: "Use when generating or reviewing the offline multi-page HTML QA dashboard covering inventory, requirements, tests, defects, evidence and readiness."
---
# qa-html-dashboard

Read `.qa-intelligence/QA-CONSTITUTION.md` and `.qa-intelligence/references/REPORT-CONTRACT.md` before execution. Respect host permissions. **Never hand-edit generated HTML via AI or fabricate counts to make the dashboard look better.**

## Procedure
1. **Populate `report.json` faithfully:** Ensure counts, statuses, layers (`UI`, `API`, `Database`, `Security`, `Performance`, `Accessibility`, `Mutation`, `Unit`, `Build`, `Static`, `Integration`, `Other`), and evidence links follow `REPORT-CONTRACT.md`.
2. **Generate the offline dashboard:**
   ```sh
   python .qa-intelligence/scripts/qai.py report RUN
   ```
   The renderer outputs `dashboard/index.html` and 33 dedicated pages with offline Material-inspired CSS/SVG charts, search/filters, theme toggle, Arabic/RTL navigation toggle, evidence previews, OpenSpec lifecycle, and resources pages (zero external network calls).
3. **Verify closed-loop fields (when applicable):** Include `project.phase`, `project.firstRun`, and issue fields (`openspecChangeId`, `openspecStatus`, `beforeBuild`, `afterBuild`, `archivePath`) plus notes so counts reconcile across `defects`, `fixed-defects`, `open-defects`, `change-history`, `regression`, `evidence`, and `execution-logs`.
4. **Inspect rendered output:** Run `qai.py validate RUN`, verify cross-links and evidence previews (open in a browser when available; otherwise record static link verification), and return the exact `dashboard/index.html` path. Keep the entire run folder together.

## Checklist
- [ ] Generated via `qai.py report RUN` (never rewritten manually)
- [ ] All counts reconciled with `report.json` and validation warnings disclosed
- [ ] Cross-links, search/filters, and offline assets verified
- [ ] Zero external URLs or leaked secrets in generated HTML
- [ ] Exact `dashboard/index.html` path returned
