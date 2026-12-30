---
name: qa-ai-analysis
description: "Use when explaining recorded QA findings or drafting repair prompts via optional, consent-gated Gemini analysis in the local control center."
---
# qa-ai-analysis

Read `.qa-intelligence/QA-CONSTITUTION.md` and `.qa-intelligence/references/REPORT-CONTRACT.md` before execution. Respect host permissions.

Generate dashboard, launch local control center only with consent; require user key, model and test connection. Review outbound text; no secrets, customer data or raw images. Distinguish confirmed cause from hypotheses. Never interpret AI suggestion as execution or verified fix.

Default analyze-all workflow: installed ai_batch.py RUN previews outbound finding fields. After exact review and explicit consent use --consent --review-sha HASH --max-calls N with GEMINI_API_KEY securely provided via environment, or use local control center batch preview/analysis. No raw customer code/logs/media by default. No key or consent: pending, continue local testing. Cache identical analysis; cap requests per run and report provider usage.
