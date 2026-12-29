---
name: qa-test-mutation
description: "Measure whether tests detect intentional changes in isolated copies."
---
# qa-test-mutation

Read .qa-intelligence/QA-CONSTITUTION.md and .qa-intelligence/references/REPORT-CONTRACT.md. Respect audit mode and authorized test scope. Use stable requirement and case IDs. Keep unexecuted cases Not run and attach evidence to observed outcomes.

Use an approved mutation tool in a disposable copy only. Require a green baseline. Select changed business rules, record tool and seed, then classify killed, survived, equivalent, timeout and invalid mutants separately. Report killed / (killed + survived), or N/A for zero denominator. Link survivors to missing assertions and rerun against untouched source.
