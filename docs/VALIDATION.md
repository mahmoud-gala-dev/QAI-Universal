# QAI Universal 0.2.0 — actual engineering validation

> Historical record for 0.2.0. Current security review and test status: [SECURITY-REVIEW-2026-12.md](SECURITY-REVIEW-2026-12.md).

Status: **locally verified core; NOT READY for unconditional production certification**. This is a substantive upgrade of 0.1.0, not a claim of universal coverage. Environment: Linux, Python 3.13.5, Playwright 1.57.0, Pillow 12.3.0, system Chromium. Test commands and raw outputs are included.

## Results
- `QAI_BROWSER_EXECUTABLE=/usr/bin/chromium python -m unittest discover -s tests -v`: 44/44 passed, 0 failures, 0 skips. See `core-test-results.txt`.
- `QAI_BROWSER_EXECUTABLE=/usr/bin/chromium python kit/scripts/browser_check.py`: real Chromium smoke PASS.
- `python tests/accept_external.py`: 3 cases: 2 execution errors/blocked (Chromium HTTP navigation `ERR_BLOCKED_BY_ADMINISTRATOR`; missing `mcp` SDK), 1 skipped (no live Gemini key/model). See `external-test-results.txt`.
- Actual local HTTP API fixture and local control HTTP endpoints worked through the Python HTTP client. This is **not** proof of actual browser navigation to an HTTP application. The browser regression, screenshot annotation, trace, and dashboard filtering tests use isolated browser content. No attempt was made to bypass the browser restriction.
- Gemini request handling and integration were tested with a mocked response, not with Google live. All advanced importers were tested against synthetic format examples. A fresh approved subprocess and normalized JUnit import executed; live third-party scanners, performance and mutation suites were not executed.
- File installation into 4 host skill path conventions, preservation of edited files, uninstall, config snippets, handoffs and structural readiness are tested. Actual editor discovery, permission approval and MCP registration in each host remain untested. Windows/macOS native installers not executed. No claim of production release acceptance.

## Important design decisions
Preserve existing project dependencies and user-modified files; keep tools isolated and actual installation opt-in. For full tool profiles, additional software (Node, Docker, k6, OS dependencies) and internet may be necessary. Raw trace/video require explicitly synthetic data and are not redacted. API requests and database reads are limited to the explicitly authorized test scope. External command execution is trusted local operator execution, not a sandbox. No arbitrary command execution from dashboard/MCP. No deployment or merge by default. A source fingerprint is limited to selected source file types and bounds; it cannot prove deployed binary identity, database state, or full product completeness. Evidence hashes detect modifications relative to recorded hashes, not independently authenticate the originating runner. One writer per run. No automated secret detection guarantees. User-supplied project-specific pilot passage should be kept out of a public repo; public publishing helper removes that passage only.

## Publication
The full local source package is provided. At time of validation the GitHub repository was accessible through the authenticated connector, but direct Git network access in this container was unavailable. Do not assume a remote source commit exists unless separately verified. See README and acceptance matrix.
