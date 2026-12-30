---
name: qa-playwright
description: "Use when writing or executing real local/staging browser E2E tests with Playwright, validating UI persistence, multi-role contexts, RTL layouts and sanitized evidence."
---
# qa-playwright

Read `.qa-intelligence/QA-CONSTITUTION.md`, `.qa-intelligence/references/REPORT-CONTRACT.md`, and `.qa-intelligence/references/PLAYWRIGHT.md` before execution. Respect repository instructions and host permissions.

## Procedure
1. **Prefer repository runner first:** Use existing Playwright config and scripts when present. For fallback isolated execution, run:
   ```sh
   python .qa-intelligence/scripts/qai.py run RUN
   ```
   (`qai.py run` exits `0` only when all executed cases pass; `1` on `Fail` or `Blocked`.)
2. **Write resilient, honest browser checks:** Use accessible roles, labels, or stable IDs; independent assertions; zero arbitrary sleeps, force clicks, or retries hiding real bugs. Verify persisted changes after page reload and backend readback.
3. **Cover essential states:** Test separate authenticated contexts, invalid input, loading/error/empty states, mobile viewport (`375×667`), and Arabic RTL layout when in scope.
4. **Capture sanitized evidence safely:** Store screenshots/logs under `evidence/`. Enable raw trace/video **only** with `syntheticDataOnly: true`. Never export cookies, auth storage, sensitive HARs, or personal browser profiles.
5. **Report honestly:** Record actual browser launch, exit code, `build`, and `evidenceIds`. Distinguish content-only fixture checks from live HTTP E2E tests. Missing browser or authorization stays `Blocked`.

## Checklist
- [ ] Real HTTP target or explicitly labeled isolated fixture verified
- [ ] Zero arbitrary sleeps or force-clicks hiding defects
- [ ] Persisted state confirmed after reload
- [ ] Failed assertion screenshots paired via `qa-visual-annotation` when applicable
- [ ] Zero auth tokens/cookies/personal profiles saved in evidence
