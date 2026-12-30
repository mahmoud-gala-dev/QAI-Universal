---
name: qa-concurrency
description: "Use when verifying overlapping updates, double-submit protection, race conditions, optimistic locking, inventory/balance contention, or idempotency under simultaneous requests."
---
# qa-concurrency

Read `.qa-intelligence/QA-CONSTITUTION.md` and `.qa-intelligence/references/REPORT-CONTRACT.md` before execution. Use only explicitly authorized isolated fixtures with synthetic data and a bounded concurrency budget (default: two clients).

## When NOT to Use
- Do not use this skill to launch load/stress tests (use `qa-performance` with approved rate caps).
- Never run against production or shared external services.

## Inputs and Preconditions
- Single isolated synthetic record/balance to contend on, with clean reset/cleanup path.
- Approved concurrency contract (e.g., optimistic lock `409 Conflict`, pessimistic serialization, last-write-wins, or idempotency key deduplication). If undefined, record as a gap in `questions[]`.

## Procedure
1. **Run a sequential control first:** Execute the two legitimate operations one after the other on a fresh fixture and confirm expected final state and event count.
2. **Synchronize two overlapping clients:** Trigger two simultaneous requests against the same synthetic record (e.g., double-click UI submit + parallel API calls, or two API clients with identical idempotency key or stale version token). Stop immediately if unexpected load or errors appear.
3. **Inspect final persisted state:** Check row count, balance/inventory invariant, version/etag counter, audit log entries, and emitted side effects after all in-flight work settles.
4. **Assess reproducibility:** Repeat the overlapping scenario (bounded count, e.g., 3 trials) and record exact response codes, timestamps, and final state for every trial. Report intermittent failures honestly as reproducible `1/3` or `inconclusive`—never average them into a `Pass`.

## Output Format & `report.json` Mapping
Store under `layer: "Integration"` or `layer: "API"` with the trial timeline in `actual` and raw sanitized output in `evidence/`:
```json
{
  "id": "CONC-BAL-001",
  "layer": "API",
  "module": "Wallet",
  "title": "Two simultaneous withdrawals cannot overdraw balance 100",
  "expected": "One HTTP 200 and one HTTP 409; final balance >= 0",
  "actual": "Trial 1..3: responses [200, 200], final balance -20",
  "status": "Fail",
  "evidenceIds": ["EV-conc01"]
}
```

## Checklist
- [ ] Isolated synthetic fixture and cleanup confirmed before starting
- [ ] Sequential control passed before overlapping run
- [ ] Concurrency bounded to approved two-client budget
- [ ] Final DB state, audit count, and side effects verified after completion
- [ ] Expected locking/idempotency rule cited from approved spec (else logged in `questions[]`)
