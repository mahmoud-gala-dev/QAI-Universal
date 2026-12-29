---
name: qa-performance
description: "Measure performance and scoped load behavior."
---
# qa-performance

Read `.qa-intelligence/QA-CONSTITUTION.md` and `.qa-intelligence/references/REPORT-CONTRACT.md` before execution. Respect host permissions.

Use existing k6/Lighthouse or timing scripts with approved isolated test environment and explicit limits. Record workload, baseline, thresholds, duration and actual measurements. No production stress. Do not invent thresholds.

- Warm up first, repeat each measurement at least three times and report median and worst value; separate network, server and rendering time.
- Output: environment, data volume, command, thresholds with their source, measurements and Not run items.
