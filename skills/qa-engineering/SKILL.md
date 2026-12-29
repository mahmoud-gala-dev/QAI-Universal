---
name: qa-engineering
description: "Executes actual lint, typecheck, build, unit, integration and migration checks using project conventions."
---
# qa-engineering

Read the shared project constitution at `.qa-intelligence/QA-CONSTITUTION.md` before execution. Respect repository instructions and host permissions.

Discover real commands from package scripts, lockfiles, CI and repo instructions. Use existing package manager and isolated test databases. If project dependencies are missing, ask the user before installing (install scripts execute code), then use lockfile-preserving commands; avoid upgrades, global changes, unapproved services, unsafe migrations. Capture sanitized command, cwd, timestamp, exit code, output/evidence. Review diff and changed components. Build success is not functional success. Classify test/environment failure separately. Continue feasible checks.
