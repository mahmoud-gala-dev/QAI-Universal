---
name: qa-root-cause
description: "Use when investigating why a confirmed test failure occurred, tracing the first wrong value across UI/API/DB layers, or separating environment issues from product defects."
---
# qa-root-cause

Read `.qa-intelligence/QA-CONSTITUTION.md` and `.qa-intelligence/references/REPORT-CONTRACT.md` before execution. Operate read-only during `AUDIT_ONLY` mode; never claim certainty without direct disprovable evidence.

## Procedure
1. **Confirm reproducibility first:** Reproduce the failure twice on the same build and clean synthetic fixture (use `qa-false-positive-review` if not yet triaged). Separate environment/network/tool problems from actual product defects.
2. **Correlate layers chronologically:** Inspect browser console/page errors, failed network responses (`execution.json`), API payloads (sanitized), DB state, actual source code, and OpenTelemetry traces (if already configured in the project).
3. **Trace backward to the first wrong value:** Compare the failing path side-by-side against a passing peer path and pinpoint the earliest divergence point:
   `Input → Client state/RTL formatting → HTTP request → Server validation/logic → Persistence/DB → Response → Rendering`.
4. **Assign honest confidence:**
   - **`Confirmed`:** Direct runtime/code evidence demonstrates the mechanism and a disproof check was considered.
   - **`Suspected`:** Plausible hypothesis aligned with observations, but not yet directly verified via isolated check or trace.
   - **`Unknown`:** Insufficient observability or intermittent reproduction.
5. **State the disproof check:** Always name the specific observation, log, or test that would *disprove* your leading hypothesis so developers don't chase the wrong fix.

## `report.json` Mapping & Output Example
Update the relevant `issues[]` entry (`rootCause`, `confidence`, `evidenceIds`, `notes`):
```json
{
  "id": "BUG-calc01",
  "rootCause": "Client sends formatted Arabic-Indic digits; API parser returns NaN -> 0 (line 42 of orders.ts)",
  "confidence": "Confirmed",
  "notes": "Disproof check: sending Western digits '15' via API succeeds and stores 15."
}
```

## Checklist
- [ ] Reproduced twice on the same build before finalizing analysis
- [ ] Environment/setup issues separated from product defects
- [ ] Earliest wrong value identified across layers (UI/API/DB/code)
- [ ] Confidence explicitly set (`Confirmed` / `Suspected` / `Unknown`)
- [ ] Disproof check stated explicitly alongside `evidenceIds`
