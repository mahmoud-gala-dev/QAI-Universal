---
name: qa-arabic-localization
description: "Use when verifying Arabic RTL layout, bidi isolation, translation completeness, digits, currencies, dates and locale-sensitive data round trips."
---
# qa-arabic-localization

Read `.qa-intelligence/QA-CONSTITUTION.md` and `.qa-intelligence/references/REPORT-CONTRACT.md` before execution. Respect audit mode (`AUDIT_ONLY` by default), authorized test scope, and host permissions. Use synthetic bilingual test data and attach sanitized evidence to every discrepancy.

## Inputs and preconditions
- Running local/staging environment supporting Arabic (`ar`) and reference locale (e.g., English `en`) if bilingual.
- Desktop (`1280×800`) and mobile (`375×667`) viewports, with representative mixed Arabic + Latin + numeric test records.

## Procedure
1. **Run paired locale checks:** Execute the same core user flows against the same synthetic records in both `ar` (RTL) and `en` (LTR) modes so layout and data differences are directly comparable.
2. **Verify RTL layout and bidi rendering:** Confirm `<html lang="ar" dir="rtl">`, mirrored navigation/drawers/directional icons (back/next arrows, NOT media playback icons), logical CSS alignment, and correct bidi isolation (`<bdi>` / `dir="ltr"`) for IDs, emails, URLs, phone numbers, and negative numbers.
3. **Check typography, wrapping, and truncation:** Look for clipped Arabic diacritics/descenders, disconnected Arabic glyphs in PDFs/canvas/exports, broken ellipsis behavior, overlapping badges, and untranslated English fallback strings or raw i18n keys.
4. **Verify locale-sensitive data round trips:** Test Arabic-Indic (`٠١٢٣`) vs. Western (`0123`) digits, decimal/thousand separators, currency precision, Hijri/Gregorian date formatting, calendar pickers, and timezone boundaries. Create → save → reload → export CSV/JSON/PDF → reimport and assert canonical persisted values remain unchanged.
5. **Check keyboard focus and validation messages:** Verify `Tab` order matches visual RTL flow and validation/error messages appear in Arabic with clear field references.

## Checklist
- [ ] `lang="ar"` and `dir="rtl"` set accurately on active pages and dialogs
- [ ] Mixed bidi strings (IDs, URLs, emails, negative values) display in correct order
- [ ] Directional icons mirrored appropriately; no horizontal overflow on mobile
- [ ] No untranslated strings, raw keys, or clipped Arabic glyphs
- [ ] Numbers, currencies, dates, and CSV/PDF exports round-trip without corruption

## Output contract
- Return a field-level discrepancy table with `route`, `locale`, `viewport`, `field/selector`, `expected`, `observed`, `severity`, and `evidenceIds`.
- Persist verified cases and findings in `report.json` with linked `requirementIds` and sanitized screenshots.
