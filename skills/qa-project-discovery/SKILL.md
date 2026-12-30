---
name: qa-project-discovery
description: "Use when starting a QA audit to map repository structure, stack, modules, routes, APIs, roles, data entities, integrations, dependencies, and test environment."
---
# qa-project-discovery

Read `.qa-intelligence/QA-CONSTITUTION.md` and `.qa-intelligence/references/REPORT-CONTRACT.md` before execution. Operate strictly read-only on repository source and metadata; never dump `.env` values, tokens, keys, or customer data.

## Boundary (vs. Adjacent Skills)
- **`qa-project-discovery` (this skill)** inventories *what exists* in the codebase and environment (`inventory[]`).
- **`qa-case-intelligence`** discovers/imports *test cases and authoritative specs* (`tests[]`, `requirements[]`).
- **`qa-requirement-gap`** reconciles missing/conflicting *mappings* between requirements and tests.

## Procedure
1. **Initialize run (if not yet created):**
   ```sh
   python .qa-intelligence/scripts/qai.py new
   ```
   Remember that automatic discovery is only a preliminary file-path scan (`inventoryComplete: false`).
2. **Inspect project metadata:** Read repo instructions (`README.md`, workspace configs), manifests/lockfiles (`package.json`, `pyproject.toml`, `go.mod`, `Cargo.toml`, etc.), and read-only Git info (branch, HEAD, dirty state). For monorepos, inspect each workspace.
3. **Map application surface:** Enumerate modules, UI routes/screens, API methods/endpoints, auth roles, DB models/migrations, external integrations, background jobs, and localization/RTL setup (Arabic/English support).
4. **Record safe environment details:** List test URLs, fixture databases, and test account **aliases** (never raw passwords/tokens). Note auth source files explicitly (e.g., `passwordReset.ts`, `credentialsController.js`).
5. **Preserve honesty:** Set `inventoryComplete: true` **only** after verifying the full declared scope. Mark unresolved or dynamically registered areas as `status: "Unknown"` or `"Discovered"` — discovery never counts as a tested `Pass`.

## `report.json` Mapping & Checklist
Populate `project` (`name`, `branch`, `build`, `stack`, `architecture`, `environment`, `scope`, `inventoryComplete`) and `inventory[]` (`id`, `type`, `name`, `module`, `source`, `details`, `status`):
- [ ] All modules, routes, APIs, roles, and data entities listed with `source` paths
- [ ] Monorepo workspaces and i18n/Arabic support checked
- [ ] Test account aliases documented without exposing secrets or `.env` values
- [ ] Preliminary file scan distinguished from verified architectural inventory
