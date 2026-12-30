---
name: qa-openspec-audit
description: "Use when running First Audit (AUDIT_ONLY) to discover and reproduce defects, save evidence and propose OpenSpec changes without editing app source."
---
# qa-openspec-audit

Read project instructions, `.qa-intelligence/QA-CONSTITUTION.md`, `.qa-intelligence/references/OPENSPEC-CLOSED-LOOP.md`, and `.qa-intelligence/references/REPORT-CONTRACT.md`. Respect host permissions. Run all commands in the target project root, never inside the QAI source repository.

## Mode & Write Boundaries
- **Mode:** `FIRST_AUDIT` (`AUDIT_ONLY`).
- **Allowed writes:** isolated test setup, test artifacts, reports, and proposed OpenSpec changes.
- **Forbidden:** editing application code, business rules, dependencies, app config, or production data. Preserve preexisting user edits and compare tracked/untracked state at start vs. end.

## Procedure
1. **Plan & discover:** Run `qa-case-intelligence` (discover/import catalogs and approved requirement gaps) and `qa-resource-optimizer` (review Gemini batch policy; no key/consent = pending analysis).
2. **Execute audit specialists:** Run `qa-orchestrator` and applicable specialists through real engineering, Playwright, API, data, authorization, integration, Arabic/RTL, and non-functional tests using the target project's native tooling first.
3. **Propose OpenSpec changes (confirmed defects only):** For each reproducible defect backed by an approved requirement and original evidence, invoke `qa-openspec` to create/update one QAI-owned change. Never promote suspicions, missing environments, flaky tests, or business questions into confirmed defects. Keep implementation, retest, and regression tasks unchecked.
4. **Freeze manifest & stop:** Save `FIRST_AUDIT` manifest, evidence index, passing/failing/blocked test matrix, source fingerprints, contract inventory, reproduction commands, screenshots (annotated copies separately), build IDs, and bidirectional links (`BUG ↔ change ↔ requirement ↔ test`). Generate dashboard + handoff summary and **stop awaiting explicit `SECOND_AUDIT` authorization**.

## Checklist
- [ ] Application source unchanged (start vs. end `git status` compared)
- [ ] Proposals validated strictly via `qa-openspec` (none applied or archived)
- [ ] Implementation/retest tasks kept unchecked
- [ ] `FIRST_AUDIT` manifest, dashboard, and blockers delivered clearly
