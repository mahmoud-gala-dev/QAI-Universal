---
name: qa-engineering
description: "Use when discovering and running project lint, typecheck, build, unit, integration and migration checks using repository conventions."
---
# qa-engineering

Read `.qa-intelligence/QA-CONSTITUTION.md` and `.qa-intelligence/references/REPORT-CONTRACT.md` before execution. Respect audit mode (`AUDIT_ONLY` by default) and host permissions. Never install packages, upgrade dependencies, modify lockfiles, or run destructive migrations without explicit user approval.

## Inputs and preconditions
- Repository scripts and manifests (`package.json`, `pyproject.toml`, `requirements.txt`, `go.mod`, `Cargo.toml`, `pom.xml`, CI workflows).
- Isolated local test environment and disposable test database (never production URLs or credentials).

## Inputs and preconditions
- Repository scripts/manifests (`package.json`, `pyproject.toml`, `requirements.txt`, `go.mod`, `Cargo.toml`, `pom.xml`, CI workflows).
- Isolated local test environment and disposable test database (never production URLs or credentials).

## Procedure
1. **Discover real project commands:** Inspect manifests, lockfiles, Makefile/Taskfile, and CI config to identify exact lint, format check, typecheck, build, unit test, integration test, and migration dry-run commands. Do not invent commands or overwrite repository configs.
2. **Gate dependency installation:** If dependencies are missing, STOP and ask the user before running `npm install`/`pip install` (install scripts execute third-party code). When authorized, use lockfile-preserving commands only.
3. **Execute safely and record provenance:** Prefer existing project runners; when wrapping results through QAI, use a reviewed config with `.qa-intelligence/scripts/qai.py tool-run` or import generated JUnit/JSON reports with `.qa-intelligence/scripts/qai.py import-results`. Keep outputs inside `.qa-intelligence/` so `build_id` is not polluted.
4. **Separate failure classes:** Distinguish **product/test failures** (failing assertions, type errors, lint violations, build breaks) from **environment blockers** (missing DB, missing runtime/SDK, port conflict, network restriction). Never treat `build passed` as proof of functional correctness.
5. **Continue feasible checks:** If one check is blocked (e.g., Docker unavailable for integration tests), record it as `Blocked` with the exact reason and continue running remaining feasible checks.

## Checklist
- [ ] Commands verified from real repo manifests/CI (not guessed)
- [ ] No unapproved package installs, upgrades, or global changes
- [ ] Database migrations run only against isolated disposable test DBs
- [ ] Sanitized command, `cwd`, timestamp, exit code, and output saved as evidence
- [ ] Test failures separated cleanly from environment blockers

## Output contract
- Record each executed/imported check in `report.json` (`tests`, `logs`, and `evidence`).
- Return a concise summary table: `check`, `command`, `cwd`, `exitCode`, `status` (`Pass`/`Fail`/`Blocked`/`Not run`), `build`, and `evidenceIds`, noting any `git diff` side effects caused by test commands.

## Procedure
1. **Discover real project commands:** Inspect manifests, lockfiles, Makefile/Taskfile, and CI config to identify exact lint, format check, typecheck, build, unit test, integration test, and migration dry-run commands. Do not invent commands or overwrite repository configs.
2. **Gate dependency installation:** If dependencies are missing, STOP and ask the user before running `npm install`/`pip install` (install scripts execute third-party code). When authorized, use lockfile-preserving commands only.
3. **Execute safely and record provenance:** Prefer existing project runners; when wrapping results through QAI, use a reviewed config with `.qa-intelligence/scripts/qai.py tool-run` or import generated JUnit/JSON reports with `.qa-intelligence/scripts/qai.py import-results`. Keep outputs inside `.qa-intelligence/` so `build_id` is not polluted.
4. **Separate failure classes:** Distinguish **product/test failures** (failing assertions, type errors, lint violations, build breaks) from **environment blockers** (missing DB, missing runtime/SDK, port conflict, network restriction). Never treat `build passed` as proof of functional correctness.
5. **Continue feasible checks:** If one check is blocked (e.g., Docker unavailable for integration tests), record it as `Blocked` with the exact reason and continue running remaining feasible checks.

## Checklist
- [ ] Commands verified from real repo manifests/CI (not guessed)
- [ ] No unapproved package installs, upgrades, or global changes
- [ ] Database migrations run only against isolated disposable test DBs
- [ ] Sanitized command, `cwd`, timestamp, exit code, and output saved as evidence
- [ ] Test failures separated cleanly from environment blockers

## Output contract
- Record each executed/imported check in `report.json` (`tests`, `logs`, and `evidence`).
- Return a concise summary table: `check`, `command`, `cwd`, `exitCode`, `status` (`Pass`/`Fail`/`Blocked`/`Not run`), `build`, and `evidenceIds`, noting any `git diff` side effects caused by test commands.
