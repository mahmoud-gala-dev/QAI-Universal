---
name: qa-test-quality
description: "Assess test strength and mutation coverage."
---
# qa-test-quality

Read `.qa-intelligence/QA-CONSTITUTION.md` and `.qa-intelligence/references/REPORT-CONTRACT.md` before execution. Respect host permissions.

Read existing assertions, detect skipped tests and weak or mocked checks. Use project-compatible Stryker if available and authorized; record surviving mutants and actual score. Distinguish mutation from line coverage.

- Look for tests without assertions, always-true checks, swallowed errors, arbitrary sleeps, order dependence and mocks that replace the behaviour under test.
- Output: file and test name, why it can pass while the product is broken, and the smallest stronger assertion.
