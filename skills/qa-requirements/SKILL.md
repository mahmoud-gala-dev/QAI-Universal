---
name: qa-requirements
description: "Use when extracting approved requirements, acceptance criteria, business rules, OpenSpec mappings and unresolved policy decisions."
---
# qa-requirements

Read `.qa-intelligence/QA-CONSTITUTION.md` and `.qa-intelligence/references/REPORT-CONTRACT.md` before execution. Respect repository instructions and host permissions. **Never promote observed code behavior into an approved requirement.**

## Procedure
1. **Read authoritative sources first:** Inspect PRD/SRS/BRD documents, approved tickets, user stories, acceptance criteria, addenda, and approved OpenSpec specs. Preserve existing external IDs.
2. **Classify authority rigorously:** For every entry in `report.json` `requirements[]`, assign:
   - `Approved requirement` — backed by an authoritative document/spec
   - `Observed implementation only` — inferred from code (never treated as approval)
   - `Needs clarification` — missing, ambiguous, or conflicting policy
3. **Reconcile catalogs & conflicts:** Delegate catalog ingestion to `qa-case-intelligence`. Record every source path/section and log conflicting policies in `questions[]` with both citations and required owner decision.
4. **Map coverage honestly:** Ensure every `Approved requirement` with `required: true` links to applicable test cases or is explicitly flagged as a gap by `qa-requirement-gap`.

## Checklist
- [ ] Every requirement cites a real authoritative source (path + section/ID)
- [ ] Observed implementation strictly separated from approved requirements
- [ ] Conflicting or missing rules logged in `questions[]`
- [ ] External IDs preserved and linked to `qa-case-intelligence` / `qa-test-design`
