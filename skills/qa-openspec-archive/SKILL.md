---
name: qa-openspec-archive
description: "Use when archiving explicitly authorized OpenSpec changes after final-build fixes, passing regressions and native OpenSpec validation."
---
# qa-openspec-archive

Read project instructions, `.qa-intelligence/QA-CONSTITUTION.md`, `.qa-intelligence/references/OPENSPEC-CLOSED-LOOP.md`, and `.qa-intelligence/references/REPORT-CONTRACT.md`. Respect host permissions. Run all commands in the target project root, never inside the QAI source repository.

## Authorization & Closure Gates (`SECOND_AUDIT` Only)
Archive **only** explicitly authorized change IDs belonging to the `FIRST_AUDIT` manifest when **every** gate passes:
1. Every linked defect has `Fixed verified` status via `qa-evidence-verifier` review.
2. Every initial failing case passed on the current **final application build** with unchanged expectations and valid evidence.
3. Latest full-project reanalysis record per applied repair and final-build full applicable regression evidence exist per `qa-resource-optimizer` (focused test alone is insufficient).
4. `architecture guard passes`, tasks are legitimately complete, zero unresolved business decisions remain, and native OpenSpec **strict validation** succeeds.

## Procedure
1. **Confirm identity immediately before archive:** Verify current `build` matches all final-build test evidence; stale or missing results block archive.
2. **Preview spec deltas:** Ensure approved behavior was not altered to fit a bug. Never pass `--no-validate`, `--force`, `--skip-specs`, or move directories manually to evade spec synchronization.
3. **Execute native archive:** Discover installed CLI version/help (resolve via `shutil.which("openspec")` on Windows) and run `openspec archive <change-id> --yes`. If unavailable, unsupported, or failing, keep active/pending and report the exact blocker — **never fabricate archive**.
4. **Verify post-archive state:** Check exit status, absence of active folder, actual archive path, intact artifacts/deltas, and re-run native validation + spec diff check. Distinguish `Fixed verified / archive blocked` from `Archived`.

## Checklist
- [ ] All linked defects `Fixed verified` on the final application build
- [ ] Full-project reanalysis & regression passed; architecture guard passes
- [ ] Strict validation and native archive executed without bypass flags
- [ ] Archive path, timestamp, CLI version, command, and exit code recorded
- [ ] Never fabricate archive; report open, verified-unarchived, and archived separately
