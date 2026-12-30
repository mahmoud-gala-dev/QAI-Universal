---
name: qa-tool-manager
description: "Use when checking installed QA tools, diagnosing missing browsers or runners, importing external tool configs, or before installing any optional testing package."
---
# qa-tool-manager

Read `.qa-intelligence/QA-CONSTITUTION.md` and `.qa-intelligence/references/REPORT-CONTRACT.md` before execution. Respect host permissions. **Never download or install packages automatically** — always ask the user first and show the exact command and package list.

## Procedure
1. **Check core environment and tool presence:**
   ```sh
   python .qa-intelligence/scripts/qai.py check
   python .qa-intelligence/scripts/qai.py tools
   ```
   Review `.qa-intelligence/installed.json` and remember: presence in `PATH` is not proof of runtime readiness or version compatibility.
2. **Smoke-test the real browser (when needed):** Use `.qa-intelligence/scripts/browser_check.py` (with isolated `.venv` Python) to confirm Chromium launches cleanly. Check existing repository runners (`npm test`, Playwright config, pytest, etc.) before proposing fallback tools.
3. **Request approval before optional installs:** Only after explicit user consent, run:
   ```sh
   python .qa-intelligence/scripts/bootstrap_tools.py --project . --profile professional --approve-install
   ```
   (or `--profile full`). Inspect `.qa-intelligence/advanced-tools.json` exit codes afterward.
4. **Execute external runners safely:** Use a reviewed config based on `.qa-intelligence/templates/tools.json` with `.qa-intelligence/scripts/qai.py tool-run RUN CONFIG JOB-ID` or import pre-existing outputs via `.qa-intelligence/scripts/qai.py import-results`.

## Output Format
Report a clear table:
| Tool | Version | Status (`Available`/`Missing`/`Blocked`) | Command Run | Exit Code | Blocker / Notes |
|---|---|---|---|---|---|
| `playwright` | `1.57.0` | Available | `qai.py check` | `0` | — |

## Checklist
- [ ] Existing project scripts and configs checked before proposing new tools
- [ ] Explicit user approval obtained before any download/install
- [ ] Actual runtime check executed (manifest presence alone not trusted)
- [ ] Missing tools and OS limits (e.g., Docker/k6/Semgrep on Windows) logged honestly
