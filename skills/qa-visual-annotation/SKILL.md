---
name: qa-visual-annotation
description: "Annotate failed browser assertions with preserved screenshot evidence."
---
# qa-visual-annotation

Read `.qa-intelligence/QA-CONSTITUTION.md` and `.qa-intelligence/references/REPORT-CONTRACT.md` before execution. Respect host permissions.

Use approved plan with synthetic data, captureScreenshots and maskSelectors. Run actual case; core creates original.png and annotated.png when assertion target has a bounding box. Annotate only observed targets; use evidence IDs and preserve originals. If no visible target, record technical evidence instead.

- Verify the annotated image shows the intended element and contains no personal data before linking it.
- Output: original and annotated evidence IDs with the case, step, build and viewport.
