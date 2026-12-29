---
name: qa-tool-manager
description: "Discover and validate local testing tools."
---
# qa-tool-manager

Read `.qa-intelligence/QA-CONSTITUTION.md` and `.qa-intelligence/references/REPORT-CONTRACT.md` before execution. Respect host permissions.

Use installer status and qai.py check; browser_check launches actual browser. See docs/TOOLS.md in source. Advanced tools require independent compatible setup; use existing scripts first. Record version, actual execution and blockers.

Use `.qa-intelligence/scripts/bootstrap_tools.py --profile professional|full --approve-install` only after approval. Check recorded install exit codes. Use `qai.py tools` and approved `tool-run` configs. No assumption of tool availability from a manifest.

- Ask before any download or installation and show the exact command and packages first.
- Output: tool, version, available/missing, command run, exit code and blocker.
