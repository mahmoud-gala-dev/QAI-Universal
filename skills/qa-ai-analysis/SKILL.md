---
name: qa-ai-analysis
description: "Use when explaining recorded QA findings or drafting repair prompts via optional, consent-gated Gemini analysis in the local control center."
---
# qa-ai-analysis

Read `.qa-intelligence/QA-CONSTITUTION.md` and `.qa-intelligence/references/REPORT-CONTRACT.md` before execution. Respect host permissions. **Never interpret AI output as runtime execution or a verified fix.**

## Inputs and Preconditions
- Completed or in-progress run folder with `report.json` and generated dashboard.
- User-supplied `GEMINI_API_KEY` (stored in environment or local control center memory only — never written to `report.json` or logs) and explicit consent to transmit reviewed finding summaries.

## Procedure
1. **Preview outbound payload first:** Run `.qa-intelligence/scripts/ai_batch.py RUN` (without `--consent`) or click *Preview* in the local control center (`START-QA`). Inspect every field to ensure zero secrets, raw source code, customer data, or screenshots are included.
2. **Verify consent and unified request cap:** After reviewing the exact text and hash, invoke:
   ```sh
   python .qa-intelligence/scripts/ai_batch.py RUN --consent --review-sha HASH --max-calls 30
   ```
   All endpoints (`/api/connect`, `/api/analyze`, `/api/batch-analyze`) share the session cap (`QAI_SESSION_AI_LIMIT`, default `30`).
3. **Handle missing credentials or failures gracefully:** If no key, consent, or quota is available, leave findings `Pending` with recorded `aiError` and continue local deterministic QA.
4. **Distinguish confirmed cause from hypothesis:** Label AI explanations as advisory; confirm root causes via `qa-root-cause` and verify fixes via `qa-evidence-verifier`.

## Checklist
- [ ] Outbound payload previewed and stripped of secrets/PII before sending
- [ ] Explicit consent obtained and `review-sha` matched
- [ ] Identical payloads served from cache without redundant API calls
- [ ] Provider errors (`aiError` / `lastError`) recorded transparently without leaking keys
- [ ] AI suggestions never treated as execution evidence or `Fixed verified`
