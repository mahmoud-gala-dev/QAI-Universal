---
name: qa-case-intelligence
description: "Use when discovering authoritative test-case sources, importing CSV/TSV/JSON catalogs and deriving traceable executable scenarios without inventing requirements."
---
# qa-case-intelligence

Read `.qa-intelligence/QA-CONSTITUTION.md` and `.qa-intelligence/references/REPORT-CONTRACT.md` before execution. Respect project instructions and authorization. **Treat code as observed behavior and existing tests as coverage evidence — never as authority overriding approved requirements.**

## Procedure
1. **Inventory authoritative sources:** Collect BRD/SRS/PRD, approved tickets, acceptance criteria, approved OpenSpec specs, existing test catalogs, API contracts, DB constraints, roles, routes, UI, and recent Git changes. Record conflicting or missing rules as `questions[]`, never assumed expectations.
2. **Import human-authored catalogs safely:** For CSV, TSV, or JSON (including bilingual Arabic headers), run:
   ```sh
   python .qa-intelligence/scripts/case_catalog.py RUN CASES.tsv
   ```
   Inspect column mapping, `unmappedRequirementIds`, and `conflicts`. Historical `Pass` values are never current execution; imported definitions start as **`Not run`**. For PDF/DOCX/XLSX/ticket systems, normalize via authorized readers first.
3. **Derive traceable executable scenarios:** Cover positive, negative, boundary, equivalence, state transition, business rule, duplicate/concurrency, role/tenant isolation, persistence, integration, Arabic/RTL, and recovery cases as applicable. Preserve original external IDs and link executable IDs separately.
4. **Maintain full traceability:** Link `requirement -> case -> attempt -> evidence -> defect -> OpenSpec -> fix -> retest`. Never equate raw case count with product coverage.

## Output Contract
Store `source`, `authority`, `externalId`, `catalogFingerprint`, `requirementIds`, and `unmappedRequirementIds` in `report.json` `tests[]`. Keep unsourced expectations labeled `Needs clarification`.

## Checklist
- [ ] Authoritative specs ranked above observed code and imported rows
- [ ] Catalogs imported as `Not run` with conflicts inspected
- [ ] Bilingual Arabic/English headers verified when present
- [ ] Unmapped requirements handed to `qa-requirement-gap`
- [ ] Zero fabricated expectations or historical passes
