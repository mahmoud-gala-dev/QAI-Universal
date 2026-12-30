---
name: qa-performance
description: "Use when measuring scoped performance and responsiveness in an isolated test environment against documented thresholds or baselines."
---
# qa-performance

Read `.qa-intelligence/QA-CONSTITUTION.md` and `.qa-intelligence/references/REPORT-CONTRACT.md` before execution. Respect audit mode (`AUDIT_ONLY` by default), authorized test scope, and host permissions. Never run stress or load tests against production, staging without explicit limits, or shared external services. Do not invent performance thresholds.

## Inputs and preconditions
- Approved isolated loopback/staging target with explicit concurrency, duration, and request-rate caps.
- Existing project scripts and tools (k6, Lighthouse, browser performance timing, SQL query explainers). Check `.qa-intelligence/scripts/qai.py tools` before invoking anything; never auto-install tools.
- Documented SLA/SLO thresholds from requirements or an agreed baseline (if absent, report measurements as informational, not Pass/Fail).

## Procedure
1. **Define workload and environment:** Record CPU/OS context, build fingerprint, database/fixture data volume (e.g., row counts), cache state, and exact command/scenario parameters.
2. **Warm up and measure repeatedly:** Run at least 1 warm-up pass, then execute at least 3 measured runs per scenario (or the approved k6/Lighthouse profile). Report **median**, **p95** (when sample size supports it), and **worst** values—never cherry-pick a single best run.
3. **Break down latency:** Separate DNS/network latency, server/API response time (TTFB), payload size, and client rendering/hydration time (LCP, CLS, INP when available).
4. **Watch for regressions and bottlenecks:** Note oversized bundles, unpaginated list endpoints, N+1 query patterns observed in local logs, and memory growth across repeated interactions.
5. **Import normalized evidence:** When using k6 or Lighthouse JSON output, import via `.qa-intelligence/scripts/qai.py import-results` and verify build fingerprint matches.

## Checklist
- [ ] Isolated test environment and explicit rate/duration caps confirmed
- [ ] Data volume and build fingerprint documented
- [ ] Warm-up completed and >= 3 repetitions recorded (median + worst)
- [ ] Thresholds cited from an approved source (not fabricated)
- [ ] Network, server, and rendering times reported separately

## Output contract
- Record cases in `report.json` with `layer: "Performance"`.
- Output environment metadata, data volume, exact command, threshold source, raw vs. summary metrics, `evidenceIds`, and any `Not run` / `Blocked` scenarios (with reason).
