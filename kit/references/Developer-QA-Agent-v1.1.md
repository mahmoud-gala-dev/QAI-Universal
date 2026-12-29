# Developer QA Agent — Execute, Verify & Deliver
**Version 1.1 | Developer pre-QA verification | Full-stack / Playwright | Medmaintain pilot**

## START HERE — Execution instruction for the coding agent

Treat this file as an execution runbook. When the developer asks you to apply this file to the open project, begin immediately. Discover the project, inspect its requirements and code, run the relevant checks and real tests, investigate failures, then produce the HTML handoff described below. Do not return only a plan, a checklist, a sample test, or a prose summary. Continue through all stages that are feasible in the available environment.

The developer owns implementation verification for the current change and its directly affected paths. The purpose is to deliver a reliable, testable build and eliminate avoidable implementation defects before handoff. This is not a request to execute the complete product QA campaign.

### Responsibility boundary
| Developer self-test (this run) | Independent QA / BA (handoff) |
|---|---|
| Current ticket acceptance criteria, changed code, functional happy/negative paths and validation | Independent requirements coverage and assessment of product behavior across the intended scope |
| Unit/API/Playwright checks of the change; direct authorization, persistence and affected integration checks | Independent exploratory testing of complex workflows, combined roles/branches, unusual business scenarios and wider integration risks |
| Reproduce and verify assigned fixes; focused regression of impacted paths | Independent retest, broader risk-based regression, acceptance evidence and release assessment |
| Report technical issues and raise unclear rules | BA/PO decides and approves business rules; QA evaluates approved rules and residual risks |

Perform meaningful developer checks, including high-risk validations and security relevant to the change. Do not omit a necessary implementation check just because QA will also verify it. Do not automatically expand into unrelated modules, whole-system exhaustive exploration, a full security assessment, comprehensive UAT, or product-level release certification. Record these as recommended QA follow-up when relevant. Any wider QA campaign needs a separately defined scope; limited developer verification must never be presented as full product coverage.

### Default run scope when no ticket is given
1. Use the project/repository currently open in the workspace. Read the repo's instructions and existing test conventions.
2. Identify the current change from the developer's request, active branch, diff, relevant recent commits and existing ticket references. Inspect read-only; do not switch branches, reset, discard, or overwrite someone else's work.
3. If there is no identifiable change, run the existing project smoke suite or a small, representative set of critical smoke checks. Record the selected scope and what remains for QA. Do not automatically audit every module or start a full product test campaign. If a broader scope is explicitly requested, keep its independent QA work separately identified.
4. Reuse an authorized local or test/staging environment, known test users and existing safe fixtures. Discover actual configuration. If no usable environment or account is available, run the local checks that are possible and record the unavailable paths as Blocked. Ask for essential missing information once, with the exact blocker. Continue independent work.
5. Only modify application code if the developer has authorized implementation fixes in the active scope. Otherwise, record confirmed defects and proposed fixes. Adding targeted tests within the requested scope is encouraged. Preserve existing files and unrelated work.
6. Never deploy, change Production/customer data, send real notifications, perform real payments, alter permissions outside the test authorization, or create/update tracker tickets without explicit authority. Do not inspect or expose unrelated browser profiles, credentials, tokens or private data.

**Output is mandatory:** a standalone HTML report with the actual work performed, even if some checks are blocked. Save it at a new run-specific path, e.g. `qa-handoff/YYYY-MM-DD-HHMMSS/Developer-Self-Test-Report.html`. Reuse the repository's established QA report location if applicable. Never overwrite a prior run. Use the actual run date and time.

---

## Stage 1 — Discover and understand the project (do this first)

Read the relevant PRD/SRS, acceptance criteria, approved addenda, diagrams, existing test suites, repository structure, package scripts, API/schema definitions and known bug records available in the workspace.

Record:
- Project, feature/module, ticket or change identifier, repository/branch/commit/build, target environment, authorized accounts/roles (identifiers only).
- Changed components and affected modules, user journeys, backend endpoints and data relationships.
- What each function is supposed to do, who can use it, its preconditions, postconditions, mandatory/optional/read-only fields, state transitions and validation rules.
- Whether the existing implementation and approved requirements disagree. Approved, scope-specific newer decisions prevail where their authority is clear. Do not invent answers when sources conflict.
- Current test infrastructure, actual scripts and data setup. Read project tests before adding tests.

Classify each expected outcome as **Approved requirement**, **Observed implementation only**, or **Needs clarification**. An observed behavior cannot be turned into an acceptance requirement merely because it exists in the code.

Map the change to specific requirement IDs or document sections. When no ID exists, create a local traceability label with the source and section. Do not fabricate stakeholder approval.

Deliverable: a concise scope and dependency map included in the HTML report.

## Stage 2 — Think like a tester and design the cases

For every changed function or explicitly selected smoke function, answer:
1. Who performs it and why?
2. What is the expected business outcome? What should persist or change?
3. Which rules control the action? What inputs are valid or invalid?
4. What should happen for missing data, duplicates, invalid selections, wrong roles, wrong facility/branch and wrong state?
5. What can go wrong with double clicks, rapid actions, reload, Back, interrupted requests, stale state or concurrency?
6. Which other modules should change? Which existing behavior must remain unchanged?
7. Can the developer prove success independently from the success toast?

Use applicable techniques:
| Technique | Application |
|---|---|
| Positive / happy path | Complete the real user flow and verify its outcome |
| Negative | Invalid inputs or prohibited actions; reject with no unintended side effects |
| Equivalence partitioning | Representative classes of valid and invalid data |
| Boundary value analysis | Just below, at and just above actual limits |
| Decision tables | Combinations of role, conditions and rules |
| State transition testing | Allowed and forbidden lifecycle changes; repeat operations |
| Error guessing | Double submit, reload, stale state, retries, failed requests |
| Integration | Check downstream records, computed values and data consistency |
| Risk-based exploration | Explore highest-impact uncertainty directly related to the implementation change |
| Regression | Verify original defect and neighboring affected behavior |

Create a practical test inventory with stable IDs. For each test record function, source/AC, role, data, preconditions, steps, expected outcome, layer and risk/priority. Mark irrelevant checks N/A with reasons. Avoid duplicating identical tests across layers without a purpose. For each changed function cover meaningful positive, negative, validation, access and persistence cases as applicable; include a targeted integration and focused regression where affected.

Prioritize business-critical paths, data integrity, authorization, deploy/build blockers and changed shared components. Severity is impact; priority is the urgency of correction. Do not equate them.

## Stage 3 — Run engineering checks (actual execution)

Use the repository's existing package manager and scripts; discover rather than guess commands.

1. Review the diff and relevant code for accidental changes, unfinished paths, unsafe assumptions, inconsistent validation and migration/contract changes.
2. Run relevant lint, type checks and build.
3. Run affected unit tests. Add tests for deterministic business rules and targeted bug regressions where suitable.
4. Run affected integration / database tests, using a safe isolated test database and fixture setup. Validate persistence, rollback/atomicity, constraints, transactions and data integrity as applicable.
5. Record every executed command, cwd, environment, result/exit code, report and limitations. A successful build does not imply that functional tests passed.

For a missing dependency, service or tool, diagnose and use the available project-approved setup. Do not silently change global tooling or CI configuration. Continue checks that can run.

## Stage 4 — Verify real API behavior

Use existing API tests or Playwright APIRequestContext, using actual endpoints and contracts found in the project.

Cover applicable tests:
- Success, invalid/missing inputs, boundaries, duplicate and concurrency handling.
- Authenticated vs unauthenticated behavior; role, object, facility and branch authorization with separately authenticated test users.
- Request/response contract, pagination, search and filters where relevant.
- State transitions, related records, data readback and rejected-request side effects.
- Error handling and leakage of sensitive data.

Verify the actual business outcome with a readback or test DB assertion where appropriate. HTTP 200 alone is not proof of success. Do not assume a specific status code absent a contract. Never use privileged setup credentials to claim normal-user authorization works.

## Stage 5 — Execute real Playwright tests

Use the actual project configuration and browser/API fixtures. If Playwright Test is already configured, create or extend the proper scoped spec files and run them. Use the project's existing equivalent tooling for other checks. If automation cannot run, do not manufacture a test log; execute available approved alternatives and label the evidence accordingly.

Implementation rules:
- Use observed accessible roles, labels, stable test IDs and existing page objects. Do not invent selectors, endpoint paths, response shapes or credentials.
- Prefer web-first assertions and deterministic, independent data. Avoid arbitrary sleeps, force-clicks and arbitrary retries used to hide failures.
- Assert independent expected behavior from the specification. Never loosen or remove checks simply to make a failing test pass.
- Test the actual main journey and important failure paths. Read persisted records after page reload where relevant.
- Verify UI and server enforcement for permission cases. A hidden button is insufficient.
- Keep state isolated per case. Test setup, browser context and cleanup must respect authorization.
- Add focused tests for affected UX states (loading, empty, failure, disabled controls, error messages, keyboard/mobile/RTL/language) where relevant.
- Save failure screenshots, traces, relevant console/network evidence and automated test report. Redact tokens, secrets, emails and personal/customer data as needed.
- Label mocked results, code-only inspections, browser exploration, manual runs and executable automation separately. Only runtime checks that actually exercised the expected outcome count as runtime Pass.

Typical commands *only when applicable to the actual repository*:
```bash
npx playwright test path/to/affected.spec.ts
npx playwright show-report
```

Do not stop after generating tests. Execute them and collect outcomes. If the repo already has a Playwright setup, preserve its conventions. Do not install a second framework just to follow this file.

## Stage 6 — Investigate failures and fix within scope

For each observed failure:
- Record expected vs actual, exact steps, test data, role, environment/build and evidence.
- Classify: Functional defect / Business rule violation / UX finding / Data issue / Technical investigation / Requirement clarification / Test or environment issue.
- Link to the known issue ID if it exists; avoid duplicate findings.
- Identify FE, BE, Data or integration responsibility only from evidence. Record **Confirmed** or **Suspected — developer validation needed** for root cause, or **Unknown**. State what supports the diagnosis.
- If implementation fixes are authorized, prefer the smallest correct fix within the active task. Do not change business rules or acceptance criteria without approval. Keep before/after evidence and rerun the failing case on the new build.
- Run focused regression after fixes. An unrelated issue is recorded for triage rather than silently expanding scope.
- Mark blocked/untested work honestly. Do not remove tests, swallow errors, hardcode data, fake screenshots, or claim a skipped test passed.

Maintain an actual issue list even if the developer fixes all findings during the run. Distinguish **Detected**, **Fixed and retest passed**, **Retest failed**, **Open**, **Blocked** and **Needs clarification**. A fixed implementation issue does not mean an existing tracker issue is closed.

## Stage 7 — Apply the pre-QA readiness gate

This is a proposed developer handoff gate; apply team-approved criteria where they exist.

- [ ] Scope, approved expected outcomes and actual build identified.
- [ ] Relevant build/static/unit checks passed.
- [ ] Main flow and relevant negative/boundary validations passed.
- [ ] Affected API, persistence and authorization verified.
- [ ] Affected Playwright journeys and focused regression executed.
- [ ] Blocking implementation defects fixed and successfully retested.
- [ ] Known issues, unclear decisions, unexecuted tests and remaining risks disclosed.
- [ ] Evidence and reproducible test instructions available to QA.

Choose **READY FOR QA** when applicable required checks passed and no unresolved blocking issue or required unexecuted check remains. Choose **NOT READY** if a mandatory check is Fail / Blocked / Not run, or the build is unusable. Choose **EXCEPTION REQUESTED** only when reporting a departure for team lead/PO decision; any granted exception needs a real documented approval, never an invented name or decision.

READY FOR QA applies only to the stated change/smoke scope and the handoff criteria. It is not an independent QA verdict, acceptance of the module or release readiness. QA determines the wider test strategy, coverage, exploratory scope and independent acceptance recommendation.

---

# Stage 8 — Required deliverable: one HTML handoff

Generate a readable, professional, standalone offline HTML file populated with the run's actual collected data. Use simple responsive HTML/CSS/JS, no external CDNs, no online services. Support section navigation and readable printing. Include searchable/filterable test and issue tables (status, module, role, layer, severity filters as applicable) and stable internal links between requirements, tests, issues and evidence. Use accessible buttons, clear headings and status text; color alone must not communicate outcome.

Include the following sections in this order.

## A. Executive overview

- Project, change/ticket, developer if supplied, actual date/time, environment, branch/commit/build, and scope.
- Readiness status and one paragraph explaining why.
- Counts derived directly from the test records. Include planned applicable, executed (Pass + Fail), Pass, Fail, Blocked, Not run, and N/A separately. N/A excluded from applicable total; each case counted once by final status. Preserve initial failure and retest attempts in its history. If a case is blocked after partial execution, explain that in its history; do not count it as fully executed.
- Distinct defect total split by open/fixed/retest failed and severity. Keep business questions, UX observations, data issues and blockers separate.
- Most important risks and next steps. Do not show invented completion percentages. If showing a pass percentage, label the denominator; e.g., Pass / executed. If showing coverage, define the planned applicable scope.

## B. Feature overview, flow and impact

- Explain the purpose of the tested module(s), user roles, links to dependent modules and workflow/state diagram **as actually documented**.
- Identify affected screens and paths, routes/URLs (exclude secrets), APIs and changed code/components.
- Business rules, validations, sources and open decisions. Flag known differences between approved and observed behavior. Show what was out of scope.

## C. Execution log

For every action actually performed include:
| Step | What was done & why | Actual command / action | Result | Evidence |
|---|---|---|---|---|

Capture executed developer checks: lint, build, unit, integration, API, Playwright, manual and regression. Include command, exit status, timestamp, relevant output and report. A planned action belongs in the test plan, not the executed log.

## D. Test case matrix and individual details

Every case has:
- Test ID, feature, source / AC, environment, build, module, role, risk, test layer.
- Preconditions, fixture identifiers (sanitized), user navigation path, route/URL, relevant endpoint and method when known.
- Steps to reproduce/execute **in order**, expected behavior, observed actual behavior, status, evidence and linked issue.
- Attempt history with initial failure, fix/retest results and changed build, if applicable.

Test results: **Pass / Fail / Blocked / Not run / N/A**. Do not mark a check Pass based on an assumed result, a screenshot of a different case, inspection alone, an HTTP 200 alone or a generated script that never ran. Leave actual result blank or explicitly unobserved for not-run checks. For N/A provide a reason.

## E. Issues & fixes workspace

For each issue include:
- Unique local ID / existing tracker ID, descriptive title, module, portal, role, page/screen and route.
- Classification, component/layer, severity, priority, impact, affected requirement.
- Preconditions / input data, numbered reproduction steps, Expected, Actual.
- Root cause (confidence + evidence), code/API references where demonstrated, suggested fix or fix actually applied.
- Before/after evidence, exact retest result, status and remaining risk.
- Acceptance criteria for the correction and affected regression cases.

Show open defects first. Keep resolved defects visible in a separate filter/list. Keep business clarifications, UX, data issues and environment blockers in separate tables with no duplicate defect count.

## F. Business questions and decisions

| ID | Unclear rule / question | Source conflict or evidence | Impact if unanswered | Proposed options (if useful) | Confirmed answer / owner / date | Affected tests |
|---|---|---|---|---|---|---|

Where no real approval exists, answer = Pending. Make any recommendation explicit as a proposal. Reuse existing IDs. One question can affect multiple test cases without becoming multiple independent defects.

## G. Evidence gallery

- Embed relevant sanitized screenshots as locally embedded data images where feasible so the HTML opens offline by itself. Show informative captions (case/issue ID, action, expected/actual, date). Link from test/issue details to the image.
- Include concrete API evidence and code references, with secrets redacted. Escape all user-controlled HTML, log text and API strings; do not execute them.
- If traces, videos, raw logs or Playwright HTML reports cannot reasonably be embedded, keep them in the same run folder as companion artifacts and add working relative links. Explicitly explain which evidence requires those companion files. Never invent a file link. Avoid embedding sensitive raw logs. If no visual evidence exists, state why.
- Do not include live session cookies, authentication state, access tokens, passwords, personal or customer-identifying data.

## H. QA handoff and next steps

Include a clearly labeled **Developer coverage vs independent QA follow-up** table. For each relevant feature/dependency, show the developer checks actually executed, their evidence, remaining QA scenarios or wider risks, owner and reason. Explicitly distinguish implementation verification from independent product acceptance. Do not mark a scenario passed on behalf of QA.

Provide the exact build/environment to retest, required roles and test data setup (no secrets), fixed issues and their regression scope, remaining risks, blocked cases and questions, recommended independent QA focus, and readiness gate checklist. Explicitly state what was not tested.
 
Save and validate the HTML:
1. Ensure the file exists and opens. If a local browser is available, verify navigation, at least one search/filter, evidence expansion and legibility on desktop/mobile. If unavailable, run reasonable static checks and report limitations.
2. Verify counts, issue IDs, cross-links, attachments and original vs retest results. Ensure no missing local assets are represented as embedded.
3. Scan the report and artifacts for credentials and personal data. Do not fabricate or modify evidence to obtain a better-looking result.
4. Return the report path and compact result summary. The report must be understandable to a QA engineer who was not present during development.

---

## Final response to the developer

When this run ends, respond with:
- Project / build / environment / tested scope.
- Tests planned, executed, passed, failed, blocked, not run.
- Confirmed defects found, defects corrected and retested, open defects.
- Outstanding business questions and important risks.
- Readiness: READY FOR QA / NOT READY / EXCEPTION REQUESTED.
- **Exact path to the generated HTML report**, plus any companion evidence folder.
- One useful next action.

Do not ask the developer to execute routine checks that you are able and authorized to perform. If some stages cannot execute, complete the independently feasible ones, generate the report, and provide the specific blocker instead of claiming success.
