---
name: qa-project-discovery
description: "Inventories complete project architecture, modules, routes, roles, APIs, database, dependencies and environment for QA."
---
# qa-project-discovery

Read the shared project constitution at `.qa-intelligence/QA-CONSTITUTION.md` before execution. Respect repository instructions and host permissions.

Read repo instructions, manifests, lockfiles, route definitions, models/migrations, API contracts, configuration names (not secret values), docs and git read-only metadata. Record project identity, branch, commit/build, environment, stack, architecture, every known module and route, screens, API methods, roles, data entities and integrations. For monorepos inspect workspaces. Each inventory record has source and coverage status; unresolved items are explicit gaps. Record known test environment and safe data accounts by alias. Never dump .env, tokens or customer data. Do not confuse inventory with tests.
