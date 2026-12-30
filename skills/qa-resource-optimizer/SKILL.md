---
name: qa-resource-optimizer
description: "Use when planning deep-audit reanalysis scope, caching unchanged source analysis, keeping video off by default and budgeting Gemini batch calls."
---
# qa-resource-optimizer

Read `.qa-intelligence/QA-CONSTITUTION.md`, `.qa-intelligence/references/REPORT-CONTRACT.md`, and `.qa-intelligence/templates/resource-policy.json` before execution. Respect project instructions and authorization.

## Policy & Procedure
1. **Deep-audit reanalysis discipline:** After every applied `SECOND_AUDIT` correction, refresh full inventory and requirement mapping on the current build, inspect all modules, and run full applicable regression. Reuse unchanged **source analysis** only when file hashes verify zero change — **never reuse prior runtime passes**.
2. **Video & trace defaults:** Keep `captureVideo: false` by default (off unless explicitly requested with synthetic data). Store screenshots/traces locally under `evidence/` only.
3. **Budget optional Gemini batch calls:** Preview exact outbound finding fields via `.qa-intelligence/scripts/ai_batch.py RUN` and verify `reviewSha256` before sending. No raw code, screenshots, or customer logs. Enforce the unified session request cap (`QAI_SESSION_AI_LIMIT`, default `30`; adjustable `1..1000`). Cache identical payload/model results; leave pending on outage/budget exhaustion and continue local tests.
4. **Honest usage reporting:** Treat token counts as provider-reported metadata, never currency invoices.

## Checklist
- [ ] Unchanged source hashes verified before reusing static analysis
- [ ] Zero prior runtime `Pass` results reused across changed builds
- [ ] Video recording kept off unless explicitly authorized
- [ ] Outbound Gemini calls gated by preview hash, consent, and unified cap
