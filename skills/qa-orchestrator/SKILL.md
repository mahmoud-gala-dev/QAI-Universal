---
name: qa-orchestrator
description: "Use when coordinating a full or scoped software QA audit, running the two-pass OpenSpec FIRST_AUDIT or SECOND_AUDIT workflow, or producing a complete multi-page QAI evidence dashboard."
---
# qa-orchestrator

Read `.qa-intelligence/QA-CONSTITUTION.md`, `.qa-intelligence/references/REPORT-CONTRACT.md`, and `.qa-intelligence/skills-registry.json` before execution. Respect repository instructions, host permissions, and explicit user authorization.

## Core Execution Modes
- **`AUDIT_ONLY` (default):** Discovery, test design, authorized execution, evidence capture, dashboard generation, and optional OpenSpec proposals. Never edits application source code, deploys, commits, or merges.
- **`FIRST_AUDIT`:** Two-pass OpenSpec Phase 1 (`qa-openspec-audit`). Runs full discovery and tests, produces validated OpenSpec change proposals, generates dashboard, and **stops before any source edit**.
- **`SECOND_AUDIT` (`FIX_AND_VERIFY`):** Requires explicit user instruction naming repair scope and archive authorization (`qa-openspec-remediate`). Applies minimal reviewed fixes, reanalyzes the entire project and full applicable regression after every patch, verifies evidence, and invokes `qa-openspec-archive` only when every gate passes.
- **Developer pre-QA:** Narrow ticket self-check routed directly to `qa-developer-self-test` (not full-product acceptance).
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
- Video capture stays off by default (`captureVideo: false`). Use Gemini analysis (`qa-ai-analysis` / `ai_batch.py` / `START-QA`) only after explicit reviewed consent and a valid API key.
- Local Git protection covers owned QAI paths only; OpenSpec stays under the repository's native tracking policy.

## Audit Workflow (Context-Aware Order)
Activate **only** the specialist skills relevant to the target project and mode (consult `.qa-intelligence/skills-registry.json` for triggers, dependencies, and risk classes):
1. **Discovery & Environment:** `qa-project-discovery`, `qa-tool-manager`, `qa-resource-optimizer`.
2. **Requirements, Catalogs, Design & Memory:** `qa-requirements`, `qa-case-intelligence`, `qa-test-design`, `qa-bug-memory`, `qa-requirement-gap`, `qa-tester-simulator`.
3. **Engineering & Specialist Execution:** `qa-engineering`, `qa-business-logic`, `qa-state-transition`, `qa-cross-module`, `qa-edge-cases`, `qa-playwright` (plus `qa-visual-annotation` for failed assertion screenshots), `qa-api-data`, `qa-roles-security`, `qa-concurrency`, `qa-arabic-localization`, `qa-accessibility`, `qa-performance`, `qa-visual-regression`, `qa-test-quality`, `qa-test-mutation`, `qa-independent-exploration`, `qa-nonfunctional`. Document every exclusion explicitly — never silently switch a full audit to a smoke check.
4. **Triage, Lifecycle & AI Assistance:** Route failures through `qa-false-positive-review`, `qa-root-cause`, and `qa-defect-lifecycle`. Emit copyable fix prompts via `qa-prompt-generator` or optional consent-gated explanations via `qa-ai-analysis`.
5. **Phase Routing (OpenSpec Closed Loop):** Follow `.qa-intelligence/references/OPENSPEC-CLOSED-LOOP.md`:
   - Phase 1 → `qa-openspec-audit` (`FIRST_AUDIT`) → `qa-openspec`
   - Phase 2 → `qa-openspec-remediate` (`SECOND_AUDIT`) → `qa-architecture-guard` → `qa-change-impact` → `qa-regression` → `qa-evidence-verifier` → `qa-openspec-archive`
6. **Coverage, Reporting, Gate & Handoff:** Run `qa-coverage-evidence`, `qa-evidence-verifier`, `qa-html-dashboard` (`qai.py report RUN`), `qa-release-gate`, and (when transferring editors) `qa-cross-agent-handoff`. Return the exact `dashboard/index.html` path, readiness gate, counts, coverage scope, blockers, and limitations.

## Skill Routing & Non-Overlap Matrix
| Area | Primary Owner | Boundary (Avoid Overlap) |
|---|---|---|
| Repo & runtime inventory | `qa-project-discovery` | Files/routes/roles/stack only — does not design tests |
| Authoritative specs & policies | `qa-requirements` | Approved vs. observed authority; hands catalog import to `qa-case-intelligence` |
| Case sources & catalog import | `qa-case-intelligence` | CSV/TSV/JSON import & source hierarchy |
| Test design derivation | `qa-test-design` | Risk-weighted traceable `Not run` cases |
| Uncovered/conflicting specs | `qa-requirement-gap` | Reconciles `regression-review.json` gaps & `questions[]` |
| Repo build/lint/unit suites | `qa-engineering` | Native CLI suites; distinct from browser E2E (`qa-playwright`) |
| Narrow ticket pre-QA | `qa-developer-self-test` | Developer self-check v1.1 runbook only — not full audit |
| Non-functional umbrella | `qa-nonfunctional` | Lightweight triage only; delegates deep checks to `qa-accessibility`, `qa-performance`, `qa-roles-security` |
| Failed assertion screenshots | `qa-visual-annotation` | Original + annotated PNG on failure; distinct from baseline diff (`qa-visual-regression`) |
| Finding validity | `qa-false-positive-review` | Runs *before* confirming a `Defect` |
| Defect state & lifecycle | `qa-defect-lifecycle` | `BUG-*` tracking, attempts, `Fixed verified` vs. `Archived` |
| Copyable prompts / cloud AI | `qa-prompt-generator` / `qa-ai-analysis` | Offline single-issue prompt vs. consent-gated Gemini batch |
| Coverage & link completeness | `qa-coverage-evidence` | Requirement/module mapping & unexecuted visibility |
| Artifact & fix integrity | `qa-evidence-verifier` | Checks hashes, `execution.json`, `Fixed verified` proofs |
| Multi-page offline report | `qa-html-dashboard` | Generates/validates 34-page HTML from `report.json` |
| Release handoff verdict | `qa-release-gate` | Consumes verified evidence; never deploys or certifies |
| Editor transfer snapshot | `qa-cross-agent-handoff` | Immutable `HANDOFF-*.json`, one writer per run |

## Final Output Checklist
- [ ] Run folder preserved (never overwrite prior runs)
- [ ] Exact `dashboard/index.html` path, `build`, `environment`, and `readiness` reported
- [ ] Real counts computed from `report.json` (not estimated)
- [ ] Exclusions, blockers, `Not run` items, and remaining questions stated explicitly
