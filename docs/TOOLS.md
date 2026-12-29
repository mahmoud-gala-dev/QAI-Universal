# Tool support — 0.2.0

Use package README and `kit/templates/tools.json`. The core runs real Playwright, local API and read-only SQLite. Optional professional/full bootstrap installs selected JavaScript and Python packages into a separate toolchain; online compatibility and external binary installation have not been verified. No production or third-party tests. Use existing repository-native runners where available.

| Tool | Integration | Verification in this environment |
|---|---|---|
| Playwright | native runner + JSON importer | real isolated Chromium; importer fixture tested |
| axe-core | JSON normalizer | parser tested, live scan not run |
| k6 | threshold JSON normalizer | parser tested, live load not run |
| Lighthouse | audit JSON normalizer | parser tested, live scan not run |
| Semgrep | finding JSON normalizer | parser tested, live scan not run |
| Stryker | mutation JSON normalizer | parser tested, mutation run not executed |
| JUnit | XML normalizer | actual approved subprocess and parser tested |
| Schemathesis, fast-check, Testcontainers, ZAP, OpenTelemetry | generic approved local command + JUnit/JSON where available | external tools not executed here |
| Git | source identity and build fingerprint | local git CLI available; remote network unavailable |
| Gemini | server REST / local control center | mocked provider contract and actual loopback HTTP test; live provider untested |

Do not call a parser test a test of the original tool. Imported results alone cannot pass readiness. Docker, k6 and other system packages require separate setup.
