---
name: qa-openspec-remediate
description: "Use when explicitly authorized to execute SECOND_AUDIT (FIX_AND_VERIFY), apply approved OpenSpec defect changes, retest affected behavior and regressions, and gate archive."
---
# qa-openspec-remediate

Read repository instructions, `.qa-intelligence/QA-CONSTITUTION.md`, `.qa-intelligence/references/OPENSPEC-CLOSED-LOOP.md`, and `.qa-intelligence/references/REPORT-CONTRACT.md` before execution. Run commands in the target project root, never inside the QAI source repository.

## Authorization & Preconditions
- **Mode:** `SECOND_AUDIT` (`FIX_AND_VERIFY`).
- Require explicit user instruction authorizing **both** the named repair scope and archive eligibility, plus the exact `FIRST_AUDIT` run folder/manifest. Installing QAI or requesting `FIRST_AUDIT` is *not* repair authorization.
- Read the frozen first report, all authorized change artifacts, failing tests, original evidence, baseline build, and current `git status`. Do not touch unrelated OpenSpec changes or alter prior evidence.

## Execution Procedure
1. **Create a separate `SECOND_AUDIT` run:** Initialize a fresh run via `.qa-intelligence/scripts/qai.py new`. Preserve original failed attempts by copying sanitized evidence and stable IDs into this run before appending new retests (never overwrite `FIRST_AUDIT`).
2. **Validate & reproduce per change:** Order authorized changes by dependency and risk. Revalidate each proposal with native OpenSpec and reproduce the original failure on the current build:
   - If already passing, record `Already passing / needs independent provenance` (not a verified QAI fix).
   - If drift invalidates the baseline, preserve history and replan with approval.
3. **Guard architecture & scope:** Run `qa-architecture-guard` and `qa-change-impact` before editing. If structural, public contract, or schema/migration changes are required, pause that change and request scoped approval.
4. **Apply minimal reviewed fixes:** Edit only files allowed by the approved OpenSpec change. Preserve approved behavior, tests, security controls, and public contracts. No commits, pushes, deploys, or merges unless separately authorized.
5. **Mandatory full reanalysis after every correction:** After *each* individual source patch:
   - Refresh inventory and requirements-to-case mapping (`qa-case-intelligence`, `qa-resource-optimizer`)
   - Re-examine all modules and execute the unchanged original failing case, all linked failures, and full applicable regression + engineering suites on the new build
   - Check for newly introduced defects (keep out-of-scope discoveries as proposed changes)
   - Never reuse a runtime pass from an earlier build; after two failed repair attempts for the same root cause, mark `Blocked` and explain
6. **Verify and record closure evidence:** Run `qa-evidence-verifier`, then record verified defects with:
   ```sh
   python .qa-intelligence/scripts/qai.py verify-fix RUN BUG-ID --description "..." --files path/to/file --regressions TC-REG-1
   ```
   Run `qai.py validate RUN` and `qai.py report RUN`. Optional Gemini analysis (`ai_batch.py`) runs only after reviewed consent.
7. **Gated archive:** Invoke `qa-openspec-archive` **only** for explicitly authorized IDs whose linked tests, regressions, architecture guard, and strict OpenSpec validation all pass on the final build. Any failed, blocked, or stale check keeps the change active.

## Output Template (`report.json` + Summary)
Include `project.phase: "SECOND_AUDIT"`, `project.firstRun`, and per-issue `openspecChangeId`, `openspecStatus`, `beforeBuild`, `afterBuild`, `changedFiles`, `retestIds`, `regressionIds`, and `architectureGuard`. Return:
- Final `dashboard/index.html` path
- First-vs-second delta table (verified / active / blocked / newly discovered)
- Archived vs. active OpenSpec change inventory (based strictly on actual CLI logs)

## Checklist
- [ ] Explicit scoped authorization confirmed before any source edit
- [ ] `FIRST_AUDIT` run untouched; separate `SECOND_AUDIT` run created
- [ ] `qa-architecture-guard` and `qa-change-impact` run per patch
- [ ] Full reanalysis & regression executed on final build after each fix
- [ ] `qa-evidence-verifier` passed before calling `qai.py verify-fix` or `qa-openspec-archive`
