---
name: qa-cross-agent-handoff
description: "Use when transferring an active QA run across Claude Code, Cursor, Codex, Antigravity or a human reviewer without losing evidence."
---
# qa-cross-agent-handoff

Read `.qa-intelligence/QA-CONSTITUTION.md` and `.qa-intelligence/references/REPORT-CONTRACT.md` before execution. Respect host permissions. **One writer per run** — never assume simultaneous multi-agent write safety.

## Procedure
1. **Verify clean run state:** Confirm `report.json` is saved, dashboard/validation warnings are known, and zero secrets, tokens, or private session state exist in the run directory.
2. **Generate an immutable handoff snapshot:**
   ```sh
   python .qa-intelligence/scripts/qai.py handoff RUN SOURCE TARGET --summary "TEXT" --next-step "TEXT"
   ```
   Supported identifiers: `claude`, `antigravity`, `codex`, `cursor`, `human`.
3. **Include closed-loop context (when applicable):** Provide the `FIRST_AUDIT` manifest path and SHA-256 hash, QAI OpenSpec change IDs, active/archive paths, baseline build, authorized repair scope, current phase, linked `testIds`, evidence refs, and remaining tasks.
4. **Receiver verification:** The receiving agent verifies the manifest hash and current `build` before acting. **A handoff snapshot never grants repair, deploy, or archive authority.**

## Checklist
- [ ] Single-writer discipline confirmed before transfer
- [ ] Immutable `HANDOFF-*.json` created with SHA-256 `reportHash`
- [ ] Zero credentials, cookies, or raw tokens included
- [ ] Authorization boundaries explicitly preserved across transfer
