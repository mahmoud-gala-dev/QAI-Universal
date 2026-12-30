---
name: qa-test-design
description: "Use when designing traceable positive, negative, boundary, state, decision, integration and regression test cases from approved requirements."
---
# qa-test-design

Read the shared project constitution at `.qa-intelligence/QA-CONSTITUTION.md` before execution. Respect repository instructions and host permissions.

For every in-scope function derive test cases from requirements and risks. Cover happy/negative, mandatory/invalid fields, boundaries, duplicates, state, persistence, roles/ownership, multi-branch isolation, pagination, concurrency and downstream effects as applicable. Record preconditions, steps, expected, layer, risk, required flag and requirement IDs. Avoid duplicates and unbounded permutations; use equivalence classes/decision tables. Initial status Not run; N/A with reason only. Execute by appropriate specialist; update actual and attempts, not expectation. Do not claim exhaustive coverage from case counts.

## Case intelligence (v0.4)
Invoke qa-case-intelligence before test design. Import definitions separately from result reports; preserve source and external IDs. Link approved expectations and executable scenarios. Missing/conflicting authority remains explicit. No invented assertions or imported historical passes.
