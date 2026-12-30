"""Registry builder and structural/routing validator for QAI Universal skills."""
import ast
import json
import re
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SKILLS_DIR = REPO / "skills"
KIT_DIR = REPO / "kit"
REGISTRY_PATH = KIT_DIR / "skills-registry.json"

RISK_BY_KEYWORD = {
    "security": "Critical",
    "evidence-verifier": "Critical",
    "release-gate": "Critical",
    "openspec-archive": "Critical",
    "openspec-remediate": "Critical",
    "architecture-guard": "Critical",
    "orchestrator": "High",
    "regression": "High",
    "api-data": "High",
    "concurrency": "High",
    "business-logic": "High",
    "state-transition": "High",
    "defect-lifecycle": "High",
    "false-positive": "High",
}

DIRECT_ENTRY = {
    "qa-orchestrator",
    "qa-openspec-audit",
    "qa-openspec-remediate",
    "qa-developer-self-test",
    "qa-tool-manager",
}


def parse_frontmatter(text: str):
    m = re.match(r"\A---\r?\n(.*?)\r?\n---\r?\n(.*)\Z", text, re.S)
    if not m:
        return {}, text, False
    meta = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip().strip('"').strip("'")
    return meta, m.group(2), True


def infer_risk(name: str) -> str:
    for kw, level in RISK_BY_KEYWORD.items():
        if kw in name:
            return level
    return "Medium"


def build_registry(write: bool = True) -> dict:
    skill_files = sorted(SKILLS_DIR.glob("*/SKILL.md"))
    skill_names = {p.parent.name for p in skill_files}
    entries = []
    in_degree = defaultdict(int)

    raw_data = []
    for idx, p in enumerate(skill_files, 1):
        name = p.parent.name
        text = p.read_text(encoding="utf-8")
        meta, body, has_fm = parse_frontmatter(text)
        refs = sorted(s for s in skill_names if s != name and re.search(rf"\b{re.escape(s)}\b", body))
        for tgt in refs:
            in_degree[tgt] += 1
        raw_data.append((idx, p, name, text, meta, body, has_fm, refs))

    for idx, p, name, text, meta, body, has_fm, refs in raw_data:
        desc = meta.get("description", "")
        script_refs = sorted(set(re.findall(r"\.qa-intelligence/scripts/([\w.-]+\.py)", text)))
        qai_refs = sorted(set(re.findall(r"\.qa-intelligence/((?:references|templates|scripts|QA-CONSTITUTION\.md|skills-registry\.json)[\w./-]*)", text)))
        opt_deps = []
        if "gemini" in text.lower():
            opt_deps.append("GEMINI_API_KEY")
        if "openspec" in text.lower():
            opt_deps.append("openspec-cli")
        if "playwright" in text.lower():
            opt_deps.append("playwright")
        if "stryker" in text.lower():
            opt_deps.append("stryker")
        if "k6" in text.lower():
            opt_deps.append("k6")

        modes = ["AUDIT_ONLY"]
        if name in {"qa-openspec-audit"}:
            modes = ["FIRST_AUDIT", "AUDIT_ONLY"]
        elif name in {"qa-openspec-remediate", "qa-openspec-archive", "qa-architecture-guard", "qa-defect-lifecycle"}:
            modes = ["SECOND_AUDIT", "FIX_AND_VERIFY"]
        elif name == "qa-orchestrator":
            modes = ["AUDIT_ONLY", "FIRST_AUDIT", "SECOND_AUDIT", "FIX_AND_VERIFY"]

        routing_class = "entry_point" if name in DIRECT_ENTRY else "orchestrated_specialist"
        langs = ["en", "ar"] if re.search(r"(?i)(arabic|rtl|عربي|bidi)", text) else ["en"]
        entries.append({
            "id": f"SKILL-{idx:03d}",
            "name": name,
            "path": p.relative_to(REPO).as_posix(),
            "version": "0.6.0-rc.1",
            "description": desc,
            "routing_class": routing_class,
            "capabilities": [name.removeprefix("qa-").replace("-", " ")],
            "triggers": [desc],
            "input_contract": "Project root, QA-CONSTITUTION.md, REPORT-CONTRACT.md, and run report.json when applicable",
            "output_contract": "Structured report.json updates, sanitized evidence references, and concise Markdown/table verdict",
            "dependencies": refs,
            "optional_dependencies": sorted(set(opt_deps)),
            "script_integrations": script_refs,
            "qai_refs": qai_refs,
            "execution_modes": modes,
            "supported_languages": langs,
            "risk_class": infer_risk(name),
            "compatible_hosts": ["claude-code", "cursor", "codex", "antigravity"],
            "in_degree": in_degree[name],
        })

    registry = {
        "schema_version": "1.0",
        "package_version": "0.6.0-rc.1",
        "skills_count": len(entries),
        "skills": entries,
    }
    if write:
        REGISTRY_PATH.write_text(json.dumps(registry, indent=2, ensure_ascii=False), encoding="utf-8")
    return registry


def validate_repo() -> dict:
    errors = []
    warnings = []
    skill_files = sorted(SKILLS_DIR.glob("*/SKILL.md"))
    disk_names = {p.parent.name for p in skill_files}

    if not REGISTRY_PATH.is_file():
        errors.append("Missing kit/skills-registry.json")
        return {"ok": False, "errors": errors, "warnings": warnings, "skills_count": len(disk_names)}

    reg = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
    reg_skills = reg.get("skills", [])
    reg_names = [s.get("name") for s in reg_skills]
    reg_ids = [s.get("id") for s in reg_skills]

    if len(reg_names) != len(set(reg_names)):
        errors.append("Duplicate skill names in registry")
    if len(reg_ids) != len(set(reg_ids)):
        errors.append("Duplicate skill IDs in registry")
    if set(reg_names) != disk_names:
        errors.append(f"Registry mismatch with disk: missing={sorted(disk_names - set(reg_names))}, extra={sorted(set(reg_names) - disk_names)}")

    orch_text = (SKILLS_DIR / "qa-orchestrator" / "SKILL.md").read_text(encoding="utf-8")
    unreachable = []
    for s in reg_skills:
        name = s["name"]
        fp = REPO / s["path"]
        if not fp.is_file():
            errors.append(f"{name}: missing SKILL.md at {s['path']}")
            continue
        text = fp.read_text(encoding="utf-8")
        meta, _, has_fm = parse_frontmatter(text)
        if not has_fm or meta.get("name") != name:
            errors.append(f"{name}: invalid frontmatter or mismatched name")
        desc = meta.get("description", "")
        if not desc.startswith("Use when"):
            warnings.append(f"{name}: description does not start with 'Use when'")
        if "## " not in text:
            warnings.append(f"{name}: missing ## headings")
        if "- [ ]" not in text:
            warnings.append(f"{name}: missing checklist (- [ ])")
        if not re.search(r"(?i)(never|do not|don't|must not|read-only|audit_only)", text):
            errors.append(f"{name}: missing explicit safety/scope guardrail")
        if re.search(r"(?<![\w/.-])(?:references|templates|scripts)/", text):
            errors.append(f"{name}: bare references/templates/scripts path found")
        for ref in re.findall(r"\.qa-intelligence/((?:references|templates|scripts)/[\w.-]*\w)", text):
            if not (KIT_DIR / ref).is_file():
                errors.append(f"{name}: broken ref .qa-intelligence/{ref}")
        if ".qa-intelligence/skills-registry.json" in text and not REGISTRY_PATH.is_file():
            errors.append(f"{name}: missing skills-registry.json")
        for dep in s.get("dependencies", []):
            if dep not in disk_names:
                errors.append(f"{name}: invalid dependency '{dep}'")
        if name != "qa-orchestrator" and not re.search(rf"\b{re.escape(name)}\b", orch_text) and s.get("routing_class") != "entry_point":
            unreachable.append(name)

    if unreachable:
        errors.append(f"Unreachable specialist skills (not routed by qa-orchestrator): {unreachable}")

    # Syntax check all Python files in repo
    py_checked = 0
    for pf in sorted(REPO.rglob("*.py")):
        if ".git" in pf.parts or "__pycache__" in pf.parts or ".venv" in pf.parts:
            continue
        try:
            ast.parse(pf.read_text(encoding="utf-8", errors="replace"))
            py_checked += 1
        except SyntaxError as exc:
            errors.append(f"SyntaxError in {pf.relative_to(REPO)}: {exc}")

    return {
        "ok": not errors,
        "skills_count": len(disk_names),
        "python_files_checked": py_checked,
        "unreachable_skills": unreachable,
        "errors": errors,
        "warnings": warnings,
    }
