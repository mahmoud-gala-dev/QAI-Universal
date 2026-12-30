---
name: qa-requirements
description: "Use when extracting approved requirements, acceptance criteria, business rules, OpenSpec mappings and unresolved policy decisions."
---
# qa-requirements

Read the shared project constitution at `.qa-intelligence/QA-CONSTITUTION.md` before execution. Respect repository instructions and host permissions.

Read authoritative PRD/SRS/addenda and existing OpenSpec if present. Build stable local requirement IDs with real source sections; record authority (Approved requirement, Observed implementation only, Needs clarification), module, expected outcome, required flag. Do not make observed code into approved behavior. Resolve only by documented authority; record conflicts as questions. Map every known requirement to cases, include missing docs as gaps. Preserve existing external IDs.

Read user-supplied catalogs and external approved requirements where authorized. Use qa-case-intelligence; record every source and conflict. Existing cases and code never override approved requirements.
