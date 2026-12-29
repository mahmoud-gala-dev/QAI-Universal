---
name: qa-prompt-generator
description: "Produce copyable, issue-specific repair prompts."
---
# qa-prompt-generator

Read `.qa-intelligence/QA-CONSTITUTION.md` and `references/REPORT-CONTRACT.md` before execution. Respect host permissions.

Use dashboard finding copy prompt; include actual requirement, exact observed vs expected, repro, linked evidence and confidence. Ask authorized coding agent to make smallest fix and rerun original and regression checks; no merge or deploy. Do not invent code paths.
