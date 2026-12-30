---
name: qa-developer-self-test
description: "Use when a developer requests a narrow pre-QA ticket check following Developer QA Agent v1.1 before handing off to independent QA."
---
# qa-developer-self-test

Read `.qa-intelligence/QA-CONSTITUTION.md`, `.qa-intelligence/references/Developer-QA-Agent-v1.1.md`, and `.qa-intelligence/references/REPORT-CONTRACT.md` in full before execution. Respect audit mode (`AUDIT_ONLY` by default unless `FIX_AND_VERIFY` is explicitly authorized), repository instructions, and host permissions.

## Scope boundary
- This workflow is **narrow pre-QA verification** for a ticket, PR, or changed feature.
- Never treat developer self-testing as independent QA, full-product acceptance, or release certification.
- Do not modify application source code unless the user explicitly authorizes repair scope.

## Procedure
1. **Initialize a run:** Create a dedicated run with `.qa-intelligence/scripts/qai.py new` (never overwrite previous runs). Record ticket/PR scope, target branch, and current `build`.
2. **Apply the eight v1.1 stages:** Follow `.qa-intelligence/references/Developer-QA-Agent-v1.1.md` sequentially:
   - Scope & changed-file review, requirements/acceptance criteria confirmation, targeted engineering checks (lint/typecheck/build/unit), API/data checks (`.qa-intelligence/scripts/qai.py data-run`), real Playwright UI journeys (`.qa-intelligence/scripts/qai.py run`), regression/edge checks (including Arabic/RTL when affected), before/after evidence recording, and honest handoff readiness.
3. **Preserve before/after findings:** Record every failure discovered during self-test in `report.json` `issues`, even if fixed in the same authorized session. Use `.qa-intelligence/scripts/qai.py verify-fix` only when a later build retest and regressions pass.
4. **Generate the dashboard & handoff:** Run `.qa-intelligence/scripts/qai.py validate RUN` and `.qa-intelligence/scripts/qai.py report RUN` to build `dashboard/index.html` and all companion pages. If the user explicitly asks for the single-file companion report defined in v1.1, save it alongside without replacing `dashboard/index.html`.
5. **Create cross-agent handoff:** When passing work to independent QA or another agent, emit an immutable snapshot via `.qa-intelligence/scripts/qai.py handoff RUN <source> human --summary ... --next-step ...`.

## Checklist
- [ ] `.qa-intelligence/references/Developer-QA-Agent-v1.1.md` read in full and scope explicitly bounded
- [ ] Actual engineering, API/data, and Playwright checks executed (no fake passes)
- [ ] Original failures preserved with sanitized evidence and changed `build` recorded
- [ ] `dashboard/index.html` generated and `validate` warnings reviewed
- [ ] Explicit note stating this is developer self-test, not independent QA certification

## Output contract
- Return exact `dashboard/index.html` path, tested `build`, scope exclusions, test counts (`Pass`/`Fail`/`Blocked`/`Not run`), open findings, QA follow-up items, and readiness verdict (`READY FOR QA` only when the gate strictly allows it).
