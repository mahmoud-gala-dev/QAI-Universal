# Acceptance matrix — v0.2.0

| Capability | Evidence status |
|---|---|
| Installation file copy; four editor directory conventions; safe update/uninstall | PASS (local Linux file operations) |
| Core Chromium launch and real browser fixture assertions | PASS |
| Error detection, original and annotated screenshot, fail→pass retest | PASS |
| Trace recording and mobile viewport | PASS |
| HTML dashboard rendering, links, browser-side search | PASS |
| Evidence hash validation, stale build and incomplete fix rejection | PASS |
| Actual local API GET positive and negative assertions | PASS |
| SQLite positive/negative assertions and write refusal | PASS |
| Approved local command execution, error logging, JUnit import | PASS |
| Playwright JSON / axe / k6 / Lighthouse / Semgrep / Stryker / JUnit / json-cases normalization | PASS on synthetic report fixtures; not original tools' live execution |
| Local control HTTP, consent, forbidden requests, Gemini response parsing | PASS with mocked provider |
| Handoff snapshots and report | PASS on local files |
| Live HTTP application from Chromium | BLOCKED: browser administrator policy |
| MCP protocol handshake | BLOCKED: SDK unavailable |
| Gemini API live | NOT RUN: no credentials |
| Windows / macOS fresh install | NOT RUN |
| Firefox / WebKit execution; video | NOT RUN |
| Actual Claude, Antigravity, Codex, Cursor invocation and permission controls | NOT RUN |
| Fresh advanced package installs and live scanners / mutation / load | NOT RUN |
| Complete autonomous product crawling, semantic requirement extraction, automatic repair | agent-guided, not guaranteed or fully automated |
| Public repository publication and CI | verify separately |

Core 44 passing tests are not a percentage of all conceivable use cases. External errors/skips stay visible. Production readiness requires the external acceptance rows to be exercised on supported target environments.
