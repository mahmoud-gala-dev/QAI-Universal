---
name: qa-tool-manager
description: "Discover and validate local testing tools."
---
# qa-tool-manager

Read `.qa-intelligence/QA-CONSTITUTION.md` and `references/REPORT-CONTRACT.md` before execution. Respect host permissions.

Use installer status and qai.py check; browser_check launches actual browser. See docs/TOOLS.md in source. Advanced tools require independent compatible setup; use existing scripts first. Record version, actual execution and blockers.

Use `scripts/bootstrap_tools.py --profile professional|full --approve-install` only after approval. Check recorded install exit codes. Use `qai.py tools` and approved `tool-run` configs. No assumption of tool availability from a manifest.
