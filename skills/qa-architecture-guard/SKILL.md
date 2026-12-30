---
name: qa-architecture-guard
description: "Use when reviewing planned defect fixes to protect existing code structure, public interfaces, user work and baseline behavior before editing source."
---
# qa-architecture-guard

Read repository instructions, `.qa-intelligence/QA-CONSTITUTION.md`, `.qa-intelligence/references/OPENSPEC-CLOSED-LOOP.md`, and `.qa-intelligence/references/REPORT-CONTRACT.md`. Respect host permissions. Run all commands in the target project root, never inside the QAI source repository.

## Procedure
1. **Snapshot baseline before any edit:** Inspect `git status` / `git diff` (including untracked files), module boundaries, public API schemas, auth policies, DB schema/migrations, dependency manifests/locks, and existing test suites. For non-Git projects, record a source inventory with SHA-256 hashes.
2. **Verify scope allowlist:** Map every file planned for modification against the approved OpenSpec design allowlist. Preserve preexisting staged/unstaged/untracked user edits — never run `git reset`, `git clean`, bulk formatters, dependency upgrades, or unrelated refactors.
3. **Evaluate architectural boundaries & contracts:** Confirm the planned fix is the smallest correct change at the existing boundary. If compatibility, schema migration, permission model, public contract, or dependency changes are required, mark **`NEEDS_APPROVAL`** and stop that change until explicitly authorized.
4. **Audit post-patch diff & regression:** Compare contracts and dependencies before vs. after, verify original assertion semantics remain intact, and require appropriate build/static/unit/integration/UI regression. Any unexplained source change blocks archive.

## Output Contract
Record actual guard result (`PASS` / `NEEDS_APPROVAL` / `BLOCKED`), `changedFiles`, `beforeBuild`, `afterBuild`, and evidence references inside `issues[].architectureGuard` and the `SECOND_AUDIT` report.

## Checklist
- [ ] Baseline `git status` / hashes captured before editing
- [ ] Preexisting user edits preserved completely untouched
- [ ] Zero unapproved schema, contract, dependency, or scope drift
- [ ] Guard verdict and diff evidence recorded before `qa-openspec-archive`
