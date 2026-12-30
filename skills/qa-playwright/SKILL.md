---
name: qa-playwright
description: "Use when controlling authorized local or staging browsers to write and execute real Playwright scenarios and capture sanitized evidence."
---
# qa-playwright

Read the shared project constitution at `.qa-intelligence/QA-CONSTITUTION.md` before execution. Respect repository instructions and host permissions.

Read .qa-intelligence/references/PLAYWRIGHT.md. Use existing project Playwright runner/config first. For fallback, use isolated Python Playwright plan runner. Run real browser journeys with accessible roles, labels or stable IDs; independent expectations, no arbitrary sleeps/force clicks/retries to hide failure. Verify persisted changes after reload and backend readback where appropriate. Test separate authenticated contexts, invalid input, loading/error/empty states, browser/device compatibility where scoped. Capture traces/screenshots only after sanitization; store in run evidence. Never export auth storage, cookies, raw sensitive HAR or personal profiles. Check actual launch and runner exit code. Browser or authorization missing means Blocked. Distinguish static, mocked and real runtime. Record attempts with build and evidence IDs.
