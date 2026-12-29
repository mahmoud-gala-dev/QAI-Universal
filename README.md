# QAI Universal — Cross-Agent Quality Assurance Intelligence

**0.1.0 · working core / early release**. A project-scoped universal Agent Skills package, Python execution engine, optional MCP adapter and offline multi-page evidence dashboard. Designed for Claude Code, Antigravity, Codex and Cursor. This is not a certified full-product QA suite. Read `docs/VALIDATION.md` for what was actually tested and what remains.

## Install from Git / تثبيت
Prerequisites: Git, Python 3.10+ (3.11/3.12 recommended), permission to install dependencies and download Chromium. On Linux you may also need browser system libraries (`python -m playwright install-deps chromium` only with approval). No globally installed Node tools are required by the core; existing project Playwright CLI/Test and advanced tools remain available to the agent if installed.

From a **target project root** (do not clone into an unrelated source tree if you want to keep it clean):

```sh
# Clone the published QAI repository into a separate directory. Replace the URL with its actual published URL.
git clone https://github.com/mahmoud-gala-dev/QAI-Universal.git ../QAI-Universal
python ../QAI-Universal/install.py --project .
```

Windows PowerShell: `& ..\QAI-Universal\INSTALL.cmd --project .` (or `py -3 ..\QAI-Universal\install.py --project .`). macOS/Linux: `../QAI-Universal/install.sh --project .`. `--no-deps` is **only** for copying files, not a successful toolchain install. Re-run `--update` to replace files owned by QAI; existing unrelated files and skills are not overwritten. Installation creates project-local `.qa-intelligence/` and copies `SKILL.md` into `.claude/skills`, `.agents/skills`, `.agent/skills` (legacy Antigravity compatibility), `.cursor/skills`. Reload the editor. Agents may deduplicate copies differently; no claim of tested discovery in each editor. Do not disable permission prompts.

The installer creates an isolated Python venv, installs Playwright/Pillow/MCP, downloads Chromium and runs a browser smoke check. A nonzero setup status is a real blocker. No Python install or administrator elevation happens automatically. See `installed.json`. Add `.qa-intelligence/runs/`, `.qa-intelligence/.venv/` and any confidential QA output to your project's local Git exclusions before committing; reports can contain business information. Never commit secrets or real customer data.

## One instruction to any coding agent

> Use the installed qa-orchestrator skill and QAI constitution. Execute a full project audit in AUDIT_ONLY mode. Inventory every module, screen, API, role, requirement, and data model; distinguish observed and approved behavior. Run actual repository tests and approved Playwright scenarios, record blockers and defects with evidence, produce an offline dashboard and start the local control center if authorized. Do not edit app code, deploy or merge. Read `.qa-intelligence/README.md` and the report contract. Return the actual report path, coverage scope, counts, and limitations.

For repair, separately authorize `FIX_AND_VERIFY` and name the defects. AI analysis does not constitute a fix. Use the installed developer-pre-QA runbook for narrow ticket checks, not full-product acceptance.

## Manual workflow
Use the isolated interpreter below (Windows: `.qa-intelligence\.venv\Scripts\python.exe`; Unix: `.qa-intelligence/.venv/bin/python`). In commands, `PY` means that interpreter, not a literal command.

1. `PY .qa-intelligence/scripts/qai.py new` — prints a unique run folder. Source inventory is preliminary, not a semantic architecture audit.
2. Copy `.qa-intelligence/templates/plan.json` to `RUN/plan.json`. Agent/user defines actual approved test cases, approved loopback URL, selectors and assertion. Set `authorizedTestEnvironment=true` only after authorization. Start the actual test app with its own commands. No automatic production browsing. Set `captureScreenshots=true` only with synthetic data, and specify masks. For a real existing Playwright suite prefer the project's runner, and import sanitized outcomes in `RUN/report.json` following the contract.
3. `PY .qa-intelligence/scripts/qai.py run RUN` or add `--case TC-001`. The fallback browser runner executes a finite plan, not arbitrary shell commands. It marks failed assertion targets on separate PNG files. Case changes require a new ID; history is preserved across attempts.
4. `PY .qa-intelligence/scripts/qai.py report RUN` — open `RUN/dashboard/index.html`. Offline pages are actual generated HTML. Keep entire run folder together.
5. `PY .qa-intelligence/scripts/qai.py serve RUN` or `START-QA.cmd RUN` / `./start-qa.sh RUN` — opens a loopback-only control center. Enter a Gemini API key and supported model, test connection, inspect/edit the outbound prompt, consent to sending, analyze a finding, copy the result or the offline repair prompt, and rerun a saved plan case. No automatic cloud upload or code execution by Gemini. Key is in process memory, not report or browser storage. The local process has a 30-request cap; your provider's billing still applies. Restart clears the session. Avoid entering production or personal data.
6. When a fix is applied, record actual changed files, fix description, prior and new build, retest and impacted regression IDs in report.json. A `Fixed verified` claim must meet the evidence gate. Record source evidence and human review; validation is structural, not proof of truth.

## MCP (optional)
Use the generated instructions in `docs/MCP.md`. The adapter is intentionally limited to new run, render, case execution and summary. Host permission prompts apply. This release does not automate MCP settings in four editors or guarantee host support. If MCP isn't available, use shell commands from Skills; functionality does not depend on MCP.

## Tool support
- Core implemented: project inventory, plan-based Python Playwright, screenshot annotation with Pillow, evidence hashing, JSON results, offline HTML, Gemini REST and local control center, prompt copy, case retest, optional MCP adapter.
- Agent-guided: approved repository Playwright Test/CLI, API/database, accessibility, k6/Lighthouse, Schemathesis, Semgrep/ZAP, Stryker/fast-check, Testcontainers/OpenTelemetry, OpenSpec. See `docs/TOOLS.md`. These tools are not automatically installed or imported by this release. Skills instruct actual runs and structured result recording. Do not report an unexecuted tool as passed.
- Full intelligent automatic crawl, multi-agent orchestration, automatic fixes, visual diff baseline management, rich QA chat, custom native extensions and direct GitHub/GitLab issue integration are not implemented.

## Repository publication
Source repository: https://github.com/mahmoud-gala-dev/QAI-Universal. Review the actual files and validation status before installation. This is an early release, not a certified complete QA suite.
