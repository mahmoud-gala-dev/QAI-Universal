---
name: qa-openspec
description: "Use when mapping approved requirements to tests and creating validated OpenSpec defect proposals for the two-pass QA lifecycle."
---
# qa-openspec

Read project instructions, `.qa-intelligence/QA-CONSTITUTION.md`, `.qa-intelligence/references/OPENSPEC-CLOSED-LOOP.md`, and `.qa-intelligence/references/REPORT-CONTRACT.md`. Respect host permissions. Run all commands in the target project root, never inside the QAI source repository.

## Procedure
1. **Discover OpenSpec environment:** Inspect project config, installed CLI version (on Windows resolve via `shutil.which("openspec")`), schema, existing specs, active changes, and archived history. Never overwrite existing config or initialize without permission. If missing, request approval for `@fission-ai/openspec` and `init`; if unavailable, label proposals draft/unvalidated and block apply/archive.
2. **Create QAI-owned change IDs (`FIRST_AUDIT`):** Use IDs such as `fix-qai-bug-001-short-slug`. Reuse matching owned changes instead of duplicating; never overwrite unrelated changes.
3. **Require complete defect proof:** Include approved source, reproducible failure, expected/actual, source case, build, role, steps, severity, confidence, sanitized evidence, and proposed minimal repair. Write `proposal.md`, `design.md`, `tasks.md`, schema-required delta specs, and `evidence.md`/`verification.md` equivalents.
4. **Preserve approved semantics:** Use `MODIFIED` for existing requirement names; `ADDED` only for already-approved missing specs. Never invent approvals or use `REMOVED`/`RENAMED` to hide bugs.
5. **Validate strictly:** Run `openspec validate <id> --strict` (with `--type change` if required) and log command, version, and exit code. Structural validation is not runtime proof. Archive exclusively via `qa-openspec-archive`.

## Checklist
- [ ] Existing OpenSpec config preserved; CLI resolved cleanly
- [ ] Confirmed defects backed by approved source + reproducible failure + sanitized evidence
- [ ] Delta specs preserve approved business behavior (zero bug hiding)
- [ ] Strict CLI validation executed and exit code recorded
