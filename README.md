# QAI Universal — Cross-Agent Quality Assurance Intelligence

## Safe use on a project
The skills are instructions, not a sandbox: your agent keeps whatever permissions you give it.
- Keep command approval on in the editor; do not use auto-run / skip-permissions modes.
- Work on a committed branch or a copy, with test data and local or staging URLs only.
- Never give the agent production credentials. Review project test commands before they run.
- The installer refuses a `.qa-intelligence/.venv` it did not create on this computer (`--reuse-venv` overrides).
- Review the installed skills and MCP snippets before enabling them.

**0.6.0-rc.1 · unified skill registry, self-validation CLI & offline install options**. A project-scoped universal Agent Skills package, Python execution engine, optional MCP adapter and offline multi-page evidence dashboard. Designed for Claude Code, Antigravity, Codex and Cursor. This is not a certified full-product QA suite. See [CHANGELOG.md](CHANGELOG.md) for release history and `docs/VALIDATION.md` for historical test results.

## Install from Git / تثبيت
Prerequisites: Git, Python 3.11+ (3.12 recommended), permission to install dependencies and download Chromium. On Linux you may also need browser system libraries (`python -m playwright install-deps chromium` only with approval). No globally installed Node tools are required by the core; existing project Playwright CLI/Test and advanced tools remain available to the agent if installed.

From a **target project root** (do not clone into an unrelated source tree if you want to keep it clean):

```sh
# Clone the published QAI repository into a separate directory. Replace the URL with its actual published URL.
git clone --branch main https://github.com/mahmoud-gala-dev/QAI-Universal.git ../QAI-Universal
python ../QAI-Universal/install.py --project .
```

Windows PowerShell: `& ..\QAI-Universal\INSTALL.cmd --project .` (or `py -3 ..\QAI-Universal\install.py --project .`). macOS/Linux: `../QAI-Universal/install.sh --project .`. Use `--targets claude,cursor` (choices: `all`, `claude`, `agents`, `agent`, `cursor`; default `all`) to install skills only for the editors you actually use; `--update` preserves the saved selection. `--no-deps` is **only** for copying files, not a successful toolchain install. Re-run `--update` to replace unchanged files previously installed by QAI; existing edits or older installs without recorded hashes are preserved and reported as conflicts. Use `--uninstall` to remove only unchanged managed files; runs and venv are retained. Installation creates project-local `.qa-intelligence/` and copies `SKILL.md` into the selected target paths (`.claude/skills`, `.agents/skills`, `.agent/skills` for legacy Antigravity compatibility, `.cursor/skills`). Reload the editor. Agents may deduplicate copies differently; no claim of tested discovery in each editor. Do not disable permission prompts.

The installer creates an isolated Python venv, installs Playwright/Pillow/MCP, downloads Chromium (or all three with `--browsers all`) and runs browser smoke checks. A nonzero setup status is a real blocker. No Python install or administrator elevation happens automatically. See `installed.json`. Installer adds owned QAI paths to local Git info/exclude, leaves .gitignore and OpenSpec unchanged, and reports tracked/unprotected paths. Review installed.json gitProtection before pushing. Ignore rules cannot hide tracked files or prevent force-add. Never commit secrets or real customer data.

## One instruction to any coding agent

> Use the installed qa-orchestrator skill and QAI constitution. Execute a full project audit in AUDIT_ONLY mode. Inventory every module, screen, API, role, requirement, and data model; distinguish observed and approved behavior. Run actual repository tests and approved Playwright scenarios, record blockers and defects with evidence, produce an offline dashboard and start the local control center if authorized. Do not edit app code, deploy or merge. Read `.qa-intelligence/README.md` and the report contract. Return the actual report path, coverage scope, counts, and limitations.

For repair, separately authorize `FIX_AND_VERIFY` and name the defects. AI analysis does not constitute a fix. Use the installed developer-pre-QA runbook for narrow ticket checks, not full-product acceptance.

## Manual workflow
Use the isolated interpreter below (Windows: `.qa-intelligence\.venv\Scripts\python.exe`; Unix: `.qa-intelligence/.venv/bin/python`). In commands, `PY` means that interpreter, not a literal command.

1. `PY .qa-intelligence/scripts/qai.py new` — prints a unique run folder. Source inventory is preliminary, not a semantic architecture audit.
2. Copy `.qa-intelligence/templates/plan.json` to `RUN/plan.json`. Agent/user defines actual approved test cases, approved loopback URL, selectors and assertion. Set `authorizedTestEnvironment=true` only after authorization. Start the actual test app with its own commands. No automatic production browsing. Set `captureScreenshots=true` only with synthetic data, and specify masks. For a real existing Playwright suite prefer the project's runner and use the command/import adapters documented below.
3. `PY .qa-intelligence/scripts/qai.py run RUN` or add `--case TC-001`. The fallback browser runner executes a finite plan, not arbitrary shell commands. It exits `0` when all executed cases pass and `1` if any case is `Fail` or `Blocked` (suitable for CI). It marks failed assertion targets on separate PNG files. Case changes require a new ID; history is preserved across attempts.
4. `PY .qa-intelligence/scripts/qai.py report RUN` — open `RUN/dashboard/index.html`. Offline pages are actual generated HTML. Keep entire run folder together.
5. `PY .qa-intelligence/scripts/qai.py serve RUN` or `START-QA.cmd RUN` / `./start-qa.sh RUN` — opens a loopback-only control center. Enter a Gemini API key and supported model, test connection, inspect/edit the outbound prompt, consent to sending, analyze a finding, copy the result or the offline repair prompt, and rerun a saved plan case. No automatic cloud upload or code execution by Gemini. Key is in process memory, not report or browser storage. A unified session request cap (`QAI_SESSION_AI_LIMIT`, default `30`) applies across `/api/connect`, `/api/analyze`, and `/api/batch-analyze`; your provider's billing still applies. Restart clears the session. Avoid entering production or personal data.
6. When a fix is applied, record actual changed files, fix description, prior and new build, retest and impacted regression IDs in report.json. A `Fixed verified` claim must meet the evidence gate. Record source evidence and human review; validation is structural, not proof of truth.

## MCP (optional)
Use the generated instructions in `docs/MCP.md`. The adapter is intentionally limited to new run, render, case execution and summary. The installer writes merge-ready JSON and TOML config examples under .qa-intelligence; never overwrites active MCP settings. Host permission prompts apply. This release does not automate MCP settings in four editors or guarantee host support. If MCP isn't available, use shell commands from Skills; functionality does not depend on MCP.

## Tool support and new execution workflows (0.2.0)

- Core: 31 Agent Skills, discovery, isolated Python Playwright, optional raw trace/video for synthetic data, screenshot annotation, report validation, 32 separate HTML pages, Gemini connection and analysis UI, local retest, source-build-aware fix gate, cross-agent handoff snapshots.
- Native data checks: `PY .qa-intelligence/scripts/qai.py data-run RUN DATA-PLAN.json`. See `.qa-intelligence/templates/data-plan.json`. Local HTTP API assertions and read-only SQLite; no production data. API mutations require explicit per-case approval. Other databases need their native test tools.
- Tool presence: `PY .qa-intelligence/scripts/qai.py tools`. For opt-in installation of isolated JavaScript and Python tools, `PY .qa-intelligence/scripts/bootstrap_tools.py --project . --profile professional --approve-install` (or `full`). On Windows use `INSTALL-ADVANCED.cmd --profile professional --approve-install`. Downloads require internet, compatible versions and permission. Docker, k6, external system tools and project-specific plugins may still need setup; inspect advanced-tools.json. The current environment could not verify fresh downloads. Presence is not readiness.
- Execute a locally reviewed command configuration: copy `.qa-intelligence/templates/tools.json` to a run-specific config, edit actual executable/arguments/cwd and fresh result path, explicitly authorize execution, then `PY .qa-intelligence/scripts/qai.py tool-run RUN CONFIG JOB-ID`. **Only invoke locally after reviewing the actual command and project code.** It is not remotely callable; it is not a sandbox. Keep results under .qa-intelligence to avoid polluting build fingerprints. No shell expansion. Fresh result and unchanged build required. A zero exit code alone does not prove a test passed.
- Import an existing report: `PY .qa-intelligence/scripts/qai.py import-results RUN FORMAT RELATIVE-PATH --label LABEL --build CURRENT-BUILD --command COMMAND --exit-code 0`. Formats: junit, playwright, axe, k6, lighthouse, semgrep, stryker, json-cases. Imported passing claims remain Blocked until fresh execution evidence exists. Static findings are candidates, not proven product defects. External report formats depend on installed tool versions. Empty report is not a pass.
- `PY .qa-intelligence/scripts/qai.py verify-fix RUN BUG-ID --description DESCRIPTION --files path/to/changed.py --regressions TC-REG` (or documented `--regression-reason`). All linked failed cases require a later passing attempt on the new build; this records a reviewed fix, never edits application source.
- `PY .qa-intelligence/scripts/qai.py handoff RUN claude cursor --summary SUMMARY --next-step NEXT`. Also supports antigravity, codex and human. Handoff records are immutable snapshots; not automatic control of editors. One writer per run.
- `PY .qa-intelligence/scripts/qai.py validate RUN` returns structural warnings. Check the full dashboard and independently review actual evidence. No claim of full product coverage from preliminary inventory. Read the acceptance report below.

## Validation and publication

Run `python -m unittest discover -s tests -v` from source root using an interpreter with Playwright and Pillow; install core requirements and Chromium first. `python tests/accept_external.py` separately attempts real browser-over-HTTP, MCP handshake and Gemini (requires explicit live credentials); the last can incur API charges. See `docs/VALIDATION.md` and `docs/acceptance-matrix.md`. CI runs the tests and a fresh install on Windows, Linux and macOS.

Unified source is intended for main; use main for new installs after publication. Historical publication scripts target v0.2.0 and are not update commands. Never publish customer reports or credentials. Review source before installation.

## v0.3.0: two-pass OpenSpec QA
This update extends the installed Skills (four new skills, updated orchestration and guards) while retaining the v0.2.0 execution engine. See [workflow contract](kit/references/OPENSPEC-CLOSED-LOOP.md) and [update/run prompts](docs/OPENSPEC-WORKFLOW.md). Run install.py --project . --update from the target project using the new source checkout. Never overwrite locally edited skills; resolve reported conflicts manually. Reload editor. First Audit discovers defects and creates validated OpenSpec changes without application edits. Second Audit requires explicit scoped authority, applies minimal fixes, retests all affected behavior and archives only verified changes. A blocked change remains active. OpenSpec CLI must be available and compatible; install/initialize only with permission. The new workflow is agent-driven, not a fully autonomous service. New live OpenSpec/agent acceptance is not yet verified; earlier core test results refer to v0.2.0.

## v0.4 unified update
Use main and `python ../QAI-Universal/install.py --project . --update` for existing installs. No forced replacement of user edits. Skill count at that release: 37 (now 46). case_catalog.py imports CSV/TSV/JSON definitions as Not run; source hierarchy and derivation in qa-case-intelligence. Material-inspired offline charts, filters, Arabic navigation/RTL, theme toggle, OpenSpec and resource pages; use report RUN to regenerate prior reports. Control center supports reviewed-consent batch Gemini with configurable cap, cache and provider tokens, not autonomous cloud transmission. Default Deep Audit full project reanalysis and full applicable regression after every repair is an agent-driven requirement, not independent semantic engine. Video off by default. Git exclusions apply to owned QAI paths, not OpenSpec. See docs/V04-VALIDATION.md. Install official OpenSpec only with approval.

## v0.5 — 46 skills and local regression review
With the installed Python environment, create a new run, map requirements and import cases using `python .qa-intelligence/scripts/case_catalog.py RUN CASES.tsv`. Use stable IDs for reorder-safe imports. Anonymous cases still use row numbers. Arabic headers include المعرف, العنوان, الخطوات, النتيجة المتوقعة, الدور and المتطلبات. Existing attempts are preserved. Changed definitions with the same ID remain conflicts.

Run `python .qa-intelligence/scripts/predictive.py RUN` with the actual run directory. It writes regression-review.json there. It reads earlier sibling runs in the same authorized project, checks evidence and groups confirmed failures by defect, original test and requirements. Run count measures historical appearances, not independent recurrences. Matches by test ID or shared requirement need human review. Coverage gaps describe mappings only. Review skipped runs and regenerate after changing mappings. No cloud, automatic repair or change to readiness. The specialist workflows require an agent and appropriate project tooling.
