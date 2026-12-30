---
name: qa-edge-cases
description: "Use when designing negative, boundary, empty/null, Unicode/Arabic, duplicate, timezone, or extreme-input test cases for forms, APIs, workflows, or business rules."
---
# qa-edge-cases

Read `.qa-intelligence/QA-CONSTITUTION.md` and `.qa-intelligence/references/REPORT-CONTRACT.md` before execution. Operate within authorized test scope and label expectations without an authoritative source as `questions[]`, never invented pass/fail rules.

## Procedure
1. **Extract constraints and decision tables:** Read approved specs, validation schemas, DB column limits, and role branches to identify every input partition and allowed/forbidden range.
2. **Cover all applicable edge partitions:**
   - **Presence & emptiness:** omitted, `null`, `""`, whitespace-only, zero, negative
   - **Boundaries:** `min - 1`, `min`, `max`, `max + 1`, very long text (overflow/truncation/DB limit)
   - **Text & localization:** Arabic/Unicode characters, diacritics, emojis, mixed bidi IDs, Arabic-Indic vs. Western digits, decimal/thousand separators, RTL truncation
   - **Formatting & injection safety (non-destructive):** leading/trailing spaces, special punctuation, HTML/quote escaping (XSS display checks with harmless synthetic strings like `<b>test</b>`)
   - **Time & uniqueness:** leap dates, month/year rollovers, DST/timezone edges, case-insensitive duplicates, soft-deleted key collisions, rapid repeated submissions
3. **Optional property-based checks:** Use existing `fast-check` (if installed and authorized) for invariant testing; record seeds and minimal failing reproducers.
4. **Traceability:** Save designed cases into `report.json` `tests[]` with `status: "Not run"` until actually executed, or import via `.qa-intelligence/scripts/case_catalog.py RUN CASES.tsv`.

## Output Format
| Case ID | Partition | Synthetic Input | Expected Rule | Source / Question |
|---|---|---|---|---|
| `TC-EDGE-01` | `max + 1` length | 256-char Arabic title | Rejected with HTTP 400 validation error | `REQ-FORM-02` |

## Checklist
- [ ] One clear case per boundary/equivalence partition
- [ ] Arabic/Unicode, bidi, and numeric-locale inputs included where text/numbers apply
- [ ] Expectations without approved source recorded in `questions[]`
- [ ] Unexecuted cases left `Not run` (never assumed `Pass`)
