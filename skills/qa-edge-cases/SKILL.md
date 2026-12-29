---
name: qa-edge-cases
description: "Find missing boundary and state transition tests."
---
# qa-edge-cases

Read `.qa-intelligence/QA-CONSTITUTION.md` and `.qa-intelligence/references/REPORT-CONTRACT.md` before execution. Respect host permissions.

Derive input partitions, limits, role/branch and state decision tables from actual approved spec; use existing fast-check if appropriate; record seeds, failure reproduction and expected rule.

- Cover empty, null, minimum, maximum, just outside each limit, very long text, Unicode/Arabic, duplicates, dates/timezones and repeated submission where the field or rule applies.
- Output: one case per partition with input, expected rule and its source; mark expectations without a source as questions.
