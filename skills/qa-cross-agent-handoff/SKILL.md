---
name: qa-cross-agent-handoff
description: "Use when transferring an active QA run across Claude Code, Cursor, Codex, Antigravity or a human reviewer without losing evidence."
---
# qa-cross-agent-handoff

Read `.qa-intelligence/QA-CONSTITUTION.md` and `.qa-intelligence/references/REPORT-CONTRACT.md` before execution. Respect host permissions.

Share actual run folder and report contract, IDs, build, pending tasks and authorization. Do not assume simultaneous write safety. One writer per run. Keep secrets and private session state out of handoff.

Use `qai.py handoff RUN claude cursor --summary TEXT --next-step TEXT` (substitute actual source and target). Give the receiving agent the saved run path, build and hash; handoff snapshots do not grant permissions.

A closed-loop handoff includes first-run manifest path/hash, QAI change IDs, active/archive paths, baseline source/build, authorized repair scope, current phase, linked test IDs, evidence and remaining tasks. Receiver verifies manifest and current build before applying; handoff never grants repair or archive authority.
