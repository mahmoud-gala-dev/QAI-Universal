---
name: qa-architecture-guard
description: "Use when reviewing planned defect fixes to protect existing code structure, public interfaces, user work and baseline behavior before editing source."
---
# qa-architecture-guard

Read project instructions, `.qa-intelligence/QA-CONSTITUTION.md`, `.qa-intelligence/references/OPENSPEC-CLOSED-LOOP.md` and `.qa-intelligence/references/REPORT-CONTRACT.md`. Respect host permissions. All commands run in the target project, not the QAI source repository.

Before any repair, inspect repository instructions, actual git status/diff including untracked files, module boundaries, routes, interfaces, public API schemas, auth policies, database schema, migrations, dependency manifests/locks and existing test suite. Record baseline build, paths/hashes and approved patch allowlist for each change. Preserve preexisting staged/unstaged/untracked edits; no reset, clean, checkout of user files, bulk formatter, dependency upgrades or unrelated refactoring.
Plan smallest correct fix at existing architectural boundary. Verify all changed paths against scope, distinguish preexisting edits from this repair, compare public contracts and dependencies before/after, review diff and run appropriate build/static/unit/integration/UI regression. Preserve original assertion semantics and test fixture contracts. New regression tests allowed without relaxing old ones. If compatibility, architecture, migration, permission, dependency or scope change is essential, mark NEEDS_APPROVAL and stop that change until approved; never silently alter approved requirements. For non-Git projects use a source inventory and hashes; if preservation cannot be demonstrated, do not claim guard passed. A clean diff alone is not proof of behavior preservation. Write actual guard result, changed files, before/after build and evidence references into the change verification and second report. Any unexplained source change blocks archive.
