---
name: qa-orchestrator
description: "Use when coordinating a full or scoped software QA audit, running the two-pass OpenSpec FIRST_AUDIT or SECOND_AUDIT workflow, or producing a complete multi-page QAI evidence dashboard."
---
# qa-orchestrator

Read `.qa-intelligence/QA-CONSTITUTION.md` and `.qa-intelligence/references/REPORT-CONTRACT.md` before execution. Respect repository instructions, host permissions, and explicit user authorization.

## Core Execution Modes
- **`AUDIT_ONLY` (default):** Discovery, test design, authorized execution, evidence capture, dashboard generation, and optional OpenSpec proposals. Never edits application source code, deploys, commits, or merges.
- **`FIRST_AUDIT`:** Two-pass OpenSpec Phase 1 (`qa-openspec-audit`). Runs full discovery and tests, produces validated OpenSpec change proposals, generates dashboard, and **stops before any source edit**.
- **`SECOND_AUDIT` (`FIX_AND_VERIFY`):** Requires explicit user instruction naming repair scope and archive authorization (`qa-openspec-remediate`). Applies minimal reviewed fixes, reanalyzes the entire project and full applicable regression after every patch, verifies evidence, and invokes `qa-openspec-archive` only when every gate passes.
- **Ambiguous requests** always default to `AUDIT_ONLY` / `FIRST_AUDIT`.

## Setup & Core Commands
Use the isolated `.qa-intelligence/.venv` interpreter (`PY`). Check `.qa-intelligence/installed.json` first; if missing or failed, ask the user before running any installer.
```sh
PY .qa-intelligence/scripts/qai.py check
PY .qa-intelligence/scripts/qai.py tools
PY .qa-intelligence/scripts/qai.py new
PY .qa-intelligence/scripts/case_catalog.py RUN CASES.tsv
PY .qa-intelligence/scripts/predictive.py RUN
PY .qa-intelligence/scripts/qai.py run RUN
PY .qa-intelligence/scripts/qai.py data-run RUN DATA-PLAN.json
PY .qa-intelligence/scripts/qai.py validate RUN
PY .qa-intelligence/scripts/qai.py report RUN
PY .qa-intelligence/scripts/qai.py handoff RUN SOURCE TARGET --summary "..." --next-step "..."
```
- `qai.py run` exits `0` when all executed cases pass and `1` if any case is `Fail` or `Blocked`.
- Video capture stays off by default (`captureVideo: false`). Use Gemini analysis (`ai_batch.py` or local control center via `START-QA`) only after explicit reviewed consent and a valid API key.
- Local Git protection covers owned QAI paths only; OpenSpec stays under the repository's native tracking policy.

## Audit Workflow (Logical Order)
1. **Discovery & Environment:** Run `qa-project-discovery`, `qa-tool-manager`, and `qa-resource-optimizer` (read `.qa-intelligence/templates/resource-policy.json`).
2. **Requirements, Catalogs & Memory:** Run `qa-case-intelligence` (import TSV/CSV/JSON as `Not run`), `qa-bug-memory` (`predictive.py`), `qa-requirement-gap`, and `qa-tester-simulator`.
3. **Design & Specialist Execution:** Invoke applicable specialists (`qa-business-logic`, `qa-state-transition`, `qa-cross-module`, `qa-edge-cases`, `qa-playwright`, `qa-api-data`, `qa-roles-security`, `qa-concurrency`, `qa-arabic-localization`, `qa-accessibility`, `qa-performance`, `qa-visual-regression`, `qa-test-quality`, `qa-test-mutation`, `qa-independent-exploration`). Document every exclusion explicitly—never silently switch a full audit to a smoke check.
4. **Triage & Root Cause:** Route every failure or static candidate through `qa-false-positive-review` and `qa-root-cause` *before* confirming a `Defect` or opening an OpenSpec proposal.
5. **Phase Routing (OpenSpec Closed Loop):** Follow `.qa-intelligence/references/OPENSPEC-CLOSED-LOOP.md`:
   - Phase 1 → `qa-openspec-audit` (`FIRST_AUDIT`)
   - Phase 2 → `qa-openspec-remediate` (`SECOND_AUDIT`) → `qa-architecture-guard` → `qa-change-impact` → `qa-regression` → `qa-evidence-verifier` → `qa-openspec-archive`
6. **Final Verification & Handoff:** Run `qa-evidence-verifier`, `qa-release-gate`, `qai.py validate RUN`, and `qai.py report RUN`. Return the exact `dashboard/index.html` path, readiness gate, counts, coverage scope, blockers, and limitations.

## Skill Routing & Non-Overlap Matrix
| Area | Primary Owner | Boundary (Avoid Overlap) |
|---|---|---|
| Repo & runtime inventory | `qa-project-discovery` | Files/routes/roles/stack only — does not design tests |
| Case sources & catalog import | `qa-case-intelligence` | Authoritative specs, CSV/TSV/JSON import, derivation |
| Uncovered/conflicting specs | `qa-requirement-gap` | Reconciles `regression-review.json` gaps & `questions[]` |
| Non-functional umbrella | `qa-nonfunctional` | Use only for light cross-cutting triage; delegate deep checks to `qa-accessibility`, `qa-performance`, `qa-roles-security` |
| Finding validity | `qa-false-positive-review` | Runs *before* confirming a `Defect` |
| Artifact & fix integrity | `qa-evidence-verifier` | Checks hashes, `execution.json`, `Fixed verified` proofs |
| Release handoff verdict | `qa-release-gate` | Consumes verified evidence; never deploys or certifies |

## Final Output Checklist
- [ ] Run folder preserved (never overwrite prior runs)
- [ ] Exact `dashboard/index.html` path, `build`, `environment`, and `readiness` reported
- [ ] Real counts computed from `report.json` (not estimated)
- [ ] Exclusions, blockers, `Not run` items, and remaining questions stated explicitly
