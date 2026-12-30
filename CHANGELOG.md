# Changelog — QAI Universal

## 0.6.0-rc.1 (Candidate — `feature/qai-v0.6.0-readiness-hardening`)
- Added single-source-of-truth machine-readable skill registry (`kit/skills-registry.json`) for all 46 skills.
- Routed all 11 previously orphan skills explicitly inside `qa-orchestrator` (`in_degree > 0`, zero unexplained unreachable skills).
- Standardized all remaining 13 skills with `##` headings, checklists, explicit guardrails, and `"Use when..."` SDO descriptions (**46/46** uniform).
- Added reusable self-validation framework (`python -m qai_validation` + `VALIDATE-QAI.cmd` / `VALIDATE-QAI.sh`).
- Hardened `install.py` with `--doctor`, `--offline`, and `--wheelhouse PATH` support and `0.6.0-rc.1` version alignment.
- Aligned `REPORT-CONTRACT.md` layers with dashboard pages (`Security`, `Performance`, `Accessibility`, `Mutation`).
- Upgraded `.github/workflows/core.yml` with cross-OS/Python matrix and strict registry validation (status: `IMPLEMENTED_NOT_EXECUTED` until run on GitHub Actions).
- Documented Windows `shutil.which("openspec")` `.CMD` shim resolution and ignored `debug.log` / `.qai-validation-state.json`.

## 0.5.0
- Hardened `build_id()` / `source_files()` to retain auth source code files (e.g., `passwordReset.ts`) while still excluding secret configs/keys.
- Unified Gemini session request cap (`QAI_SESSION_AI_LIMIT`, default `30`) across `/api/connect`, `/api/analyze`, and `/api/batch-analyze`.
- Recorded sanitized error details (`aiError` / `lastError`) on Gemini batch failures.
- Added runtime `secret_scope()` redaction for `QAI_TEST_*` values and active API keys.
- Added non-zero exit code (`1`) on `Fail`/`Blocked` for `qai.py run` (CI compatibility).
- Added `--targets` selective editor installation in `install.py`.
- Added predictive regression review (`predictive.py`) and bilingual catalog imports (`case_catalog.py`).

## 0.4.0 / 0.3.0 / 0.2.0
- Added two-pass OpenSpec closed loop (`FIRST_AUDIT` → `SECOND_AUDIT` → `archive`), offline Material-inspired RTL dashboard, Gemini batch consent UI, native API/SQLite checks, and external result importers.
