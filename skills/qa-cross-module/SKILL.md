---
name: qa-cross-module
description: "Use when tracing data propagation, summary totals, caches and side effects across dependent producer and consumer modules."
---
# qa-cross-module

Read `.qa-intelligence/QA-CONSTITUTION.md` and `.qa-intelligence/references/REPORT-CONTRACT.md` before execution. Respect audit mode (`AUDIT_ONLY` by default), authorized test scope, and host permissions. Use stable requirement and case IDs. Keep unexecuted cases `Not run` and attach sanitized evidence to every observed outcome.

## Inputs and preconditions
- Preliminary inventory from `report.json` plus inspected routes, services, events, jobs, or database foreign keys.
- Synthetic entity set that can be uniquely traced across producer and consumer modules.
- Approved consistency expectations (immediate vs. eventual window) if documented.

## Procedure
1. **Map producer → consumer flows:** For each core entity, identify the producer module, stable entity ID, every downstream consumer (lists, dashboards, totals, search indexes, exports, notifications, audit logs), trigger mechanism, and documented consistency window.
2. **Trace full entity lifecycle:**
   - **Create:** Create a synthetic record in the producer and verify it appears with matching fields in all consumers after reload.
   - **Update:** Modify key attributes (amounts, statuses, owners, relations) and confirm caches, summaries, and derived values refresh consistently.
   - **Cancel / Archive / Delete:** Execute soft-delete, cancellation, or restoration and verify orphan prevention, reversed totals, and accurate counts.
3. **Check failure & boundary propagation:** Verify that rejected or failed producer operations do not emit partial consumer updates or stale counters.
4. **Record timing and gaps:** Capture before/after timestamps, exact entity IDs (synthetic only), and mark unobserved async consumers `Blocked` rather than assuming eventual consistency succeeded.

## Checklist
- [ ] Primary key / foreign reference parity across modules
- [ ] Dashboard KPIs and summary totals match underlying detail rows
- [ ] Filtered lists, search results, and exports agree on counts
- [ ] Soft-deleted / cancelled items handled uniformly everywhere
- [ ] Failed upstream transactions leave no dangling downstream side effects

## Output contract
- Return a `producer → consumer` traceability table containing entity ID, operation, expected vs. observed value, timestamps, `testIds`, and `evidenceIds`.
- Add cross-module mismatches as candidate findings in `report.json` with reproduction steps covering both modules, and log undocumented consistency windows in `questions`.
