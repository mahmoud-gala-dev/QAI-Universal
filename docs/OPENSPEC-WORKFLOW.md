# Update and operate QAI v0.3.0
From a target project, fetch the dedicated branch into a separate checkout:
```sh
git clone --branch qai-v0.3.0 https://github.com/mahmoud-gala-dev/QAI-Universal.git ../QAI-Universal-v030
python ../QAI-Universal-v030/install.py --project . --update
```
Use py -3 on Windows if python unavailable. If already cloned, fetch and inspect branch; preserve local edits, do not reset. Check installer exit and installed.json; resolve conflicts rather than overwrite user modifications. Reload host. Discover OpenSpec CLI, install compatible official release/initialize only with approval. Check Playwright smoke test. Existing engine unchanged; new acceptance checklist is not yet executed.
## Prompt 1
Use QAI qa-openspec-audit, FIRST_AUDIT / AUDIT_ONLY. Discover and test actual project, reproduce confirmed defects, preserve evidence, create and strictly validate native OpenSpec proposals, freeze FIRST-AUDIT.json and HTML dashboard. Do not edit application source, apply or archive. Return paths and counts.
## Prompt 2
I explicitly authorize SECOND_AUDIT / FIX_AND_VERIFY for confirmed QAI changes in the FIRST-AUDIT manifest at [exact path], including native archive of those that pass every gate. Use qa-openspec-remediate, qa-architecture-guard and qa-openspec-archive. Preserve existing code architecture, public contracts, approved behavior, and user edits. Apply smallest fixes, execute original tests and impacted regression on final build, validate evidence, archive only verified changes, retain failed/blocked changes, generate second dashboard and SECOND-AUDIT.json. No deployment, commits, push or merge without separate approval.
