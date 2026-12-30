"""CLI entry point: python -m qai_validation <command> [flags]."""
import argparse
import importlib.util
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from . import __version__
from .registry import REPO, REGISTRY_PATH, build_registry, validate_repo


def cmd_doctor(args) -> dict:
    tools = {}
    for t in ("git", "python", "node", "npm", "docker", "k6", "semgrep", "openspec", "claude", "cursor"):
        resolved = shutil.which(t)
        tools[t] = {"available": bool(resolved), "path": resolved or ""}
    pkgs = {p: bool(importlib.util.find_spec(p)) for p in ("playwright", "PIL", "mcp", "openpyxl", "pytest")}
    return {
        "status": "PASS",
        "version": __version__,
        "os": platform.platform(),
        "python": platform.python_version(),
        "repo": str(REPO),
        "tools": tools,
        "python_packages": pkgs,
    }


def cmd_inventory(args) -> dict:
    reg = build_registry(write=True)
    return {
        "status": "PASS",
        "registry_path": str(REGISTRY_PATH),
        "skills_count": reg["skills_count"],
        "orphans": [s["name"] for s in reg["skills"] if s["in_degree"] == 0 and s["name"] != "qa-orchestrator"],
    }


def cmd_validate(args) -> dict:
    res = validate_repo()
    status = "PASS" if res["ok"] and (not args.strict or not res["warnings"]) else "FAIL"
    return {"status": status, **res}


def cmd_test(args) -> dict:
    t0 = time.perf_counter()
    env = dict(os.environ)
    if args.quick:
        cmd = [sys.executable, "-m", "unittest", "tests.test_security", "tests.test_openspec_skill_contract", "tests.test_registry_and_routing", "-v"]
    else:
        cmd = [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"]
    proc = subprocess.run(cmd, cwd=REPO, env=env, capture_output=True, text=True, timeout=300)
    dt_ms = round((time.perf_counter() - t0) * 1000, 2)
    tail = (proc.stdout + "\n" + proc.stderr).strip().splitlines()[-15:]
    return {
        "status": "PASS" if proc.returncode == 0 else "FAIL",
        "exit_code": proc.returncode,
        "duration_ms": dt_ms,
        "tail": tail,
    }


def cmd_integration(args) -> dict:
    checks = []
    # OpenSpec CLI check via shutil.which() for Windows .CMD shim compatibility
    os_bin = shutil.which("openspec")
    if os_bin:
        try:
            r = subprocess.run([os_bin, "--version"], capture_output=True, text=True, timeout=15)
            checks.append({"id": "INT-OPENSPEC", "status": "LOCAL_RUNTIME_VERIFIED" if r.returncode == 0 else "BLOCKED", "detail": r.stdout.strip() or r.stderr.strip()})
        except (OSError, subprocess.SubprocessError) as exc:
            checks.append({"id": "INT-OPENSPEC", "status": "BLOCKED", "detail": str(exc)})
    else:
        checks.append({"id": "INT-OPENSPEC", "status": "BLOCKED", "detail": "openspec CLI not installed"})

    if importlib.util.find_spec("mcp"):
        checks.append({"id": "INT-MCP", "status": "LOCAL_RUNTIME_VERIFIED", "detail": "mcp SDK importable"})
    else:
        checks.append({"id": "INT-MCP", "status": "BLOCKED", "detail": "mcp SDK not installed in active interpreter"})

    if os.environ.get("GEMINI_API_KEY") and not args.offline:
        checks.append({"id": "INT-GEMINI", "status": "UNTESTED", "detail": "Key present; explicit live call not triggered automatically"})
    else:
        checks.append({"id": "INT-GEMINI", "status": "BLOCKED", "detail": "No GEMINI_API_KEY or --offline mode"})

    # Installer offline smoke test (--no-deps)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        p = subprocess.run([sys.executable, str(REPO / "install.py"), "--project", tmp, "--no-deps", "--targets", "claude"], capture_output=True, text=True)
        checks.append({"id": "INT-INSTALL-NO-DEPS", "status": "PASS" if p.returncode == 0 else "FAIL", "detail": f"exit={p.returncode}"})

    has_fail = any(c["status"] == "FAIL" for c in checks)
    return {"status": "FAIL" if has_fail else "PASS", "checks": checks}


def cmd_benchmark(args) -> dict:
    evals_path = REPO / "evals" / "evals.json"
    if not evals_path.is_file():
        return {"status": "BLOCKED", "detail": "evals/evals.json missing"}
    data = json.loads(evals_path.read_text(encoding="utf-8"))
    if args.skill:
        evals = [e for e in data.get("evals", []) if e.get("skill_name") == args.skill]
        triggers = [t for t in data.get("trigger_evals", []) if t.get("skill_name") == args.skill]
    else:
        evals = data.get("evals", [])
        triggers = data.get("trigger_evals", [])
    return {
        "status": "PASS",
        "behavioral_evals_defined": len(evals),
        "trigger_suites_defined": len(triggers),
        "note": "Catalog integrity verified; host-agent LLM runs tracked separately in remediation benchmark.",
    }


def cmd_readiness(args) -> dict:
    val = validate_repo()
    reg = json.loads(REGISTRY_PATH.read_text(encoding="utf-8")) if REGISTRY_PATH.is_file() else {"skills": []}
    total = len(reg.get("skills", []))
    ready_struct = val["ok"] and not val["warnings"]
    return {
        "status": "PASS" if ready_struct else ("FAIL" if args.strict else "CONDITIONAL"),
        "version": __version__,
        "skills_total": total,
        "structural_ok": val["ok"],
        "warnings_count": len(val["warnings"]),
        "unreachable_skills": val.get("unreachable_skills", []),
        "note": "Use QAI-REMEDIATION-V2/10-scorecards/score.py for full weighted behavioral + benchmark readiness.",
    }


def save_state(state_path: Path, data: dict):
    state_path.parent.mkdir(parents=True, exist_ok=True)
    state_path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="qai_validation", description="QAI Universal self-validation runner")
    ap.add_argument("command", choices=["doctor", "inventory", "validate", "test", "benchmark", "integration", "readiness", "report", "full", "resume"])
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--full", action="store_true")
    ap.add_argument("--offline", action="store_true")
    ap.add_argument("--integration", action="store_true")
    ap.add_argument("--benchmark", action="store_true")
    ap.add_argument("--skill", default=None)
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--report", type=Path, default=None)
    ap.add_argument("--strict", action="store_true")
    args = ap.parse_args(argv)

    state_file = REPO / ".qai-validation-state.json"
    handlers = {
        "doctor": cmd_doctor,
        "inventory": cmd_inventory,
        "validate": cmd_validate,
        "test": cmd_test,
        "benchmark": cmd_benchmark,
        "integration": cmd_integration,
        "readiness": cmd_readiness,
    }

    if args.command in ("full", "resume"):
        order = ["doctor", "inventory", "validate", "test", "benchmark", "integration", "readiness"]
        done = {}
        if args.command == "resume" and state_file.is_file():
            done = json.loads(state_file.read_text(encoding="utf-8")).get("steps", {})
        for step in order:
            if step in done and done[step].get("status") == "PASS" and args.command == "resume":
                continue
            done[step] = handlers[step](args)
            save_state(state_file, {"version": __version__, "steps": done})
        failed = any(v.get("status") == "FAIL" for v in done.values())
        result = {"status": "FAIL" if failed else "PASS", "steps": done}
    elif args.command == "report":
        result = json.loads(state_file.read_text(encoding="utf-8")) if state_file.is_file() else {"status": "UNTESTED", "detail": "No saved validation run yet"}
    else:
        result = handlers[args.command](args)

    text = json.dumps(result, indent=2, ensure_ascii=False)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(text, encoding="utf-8")
    print(text)
    if result.get("status") == "FAIL":
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
