#!/usr/bin/env python3
"""Technical preflight safety guard for QAI runs.

Enforces deterministic checks before running agent-driven QA workflows.
Note: editor permissions remain the OS-level boundary; this script blocks unsafe
QAI plans, configs, and repository states before execution.
"""
import argparse
import json
import re
import sys
from pathlib import Path

import qai

PROD_HOST_HINT = re.compile(r'(?i)(^|\.)(prod|production|live)\b')
SENSITIVE_ENV_RE = re.compile(r'^(?!QAI_TEST_)[A-Z0-9_]*(KEY|TOKEN|SECRET|PASS|PWD|CREDENTIAL)[A-Z0-9_]*$')


def check_plan(path: Path) -> list[str]:
    issues = []
    data = qai.load(path)
    base = data.get('baseUrl', '')
    if base:
        orig = qai.origin(base)
        if not orig or not qai.local_url(orig):
            issues.append(f'{path.name}: baseUrl is not a loopback target ({base})')
        if PROD_HOST_HINT.search(base):
            issues.append(f'{path.name}: baseUrl resembles a production host')

    for extra in data.get('allowedOrigins', []) or []:
        orig = qai.origin(extra)
        if not orig or not qai.local_url(orig):
            issues.append(f'{path.name}: allowedOrigin is not loopback ({extra})')

    if (data.get('captureTrace') is True or data.get('captureVideo') is True) and data.get('syntheticDataOnly') is not True:
        issues.append(f'{path.name}: captureTrace/captureVideo requires syntheticDataOnly=true')

    for case in data.get('cases', []) or []:
        cid = case.get('id', '?')
        auth_env = case.get('authEnv', '')
        if auth_env and not auth_env.startswith('QAI_TEST_'):
            issues.append(f'{path.name} ({cid}): authEnv must start with QAI_TEST_ ({auth_env})')
        for step in case.get('steps', []) or []:
            env_name = step.get('env', '')
            if env_name and (not env_name.startswith('QAI_TEST_') or SENSITIVE_ENV_RE.match(env_name)):
                issues.append(f'{path.name} ({cid}): disallowed env reference ({env_name})')

    return issues


def check_project(root: Path, run: Path | None = None, *, require_clean_git: bool = False) -> dict:
    root = Path(root).resolve()
    blockers: list[str] = []
    warnings: list[str] = []

    marker = root / '.qa-intelligence' / 'installed.json'
    if marker.is_file():
        meta = qai.load(marker)
        if meta.get('skipped'):
            warnings.append(f"Installer preserved {len(meta['skipped'])} conflicting file(s)")
        git_prot = meta.get('gitProtection', {})
        if git_prot.get('state') == 'Needs review':
            blockers.append('Local Git protection needs review (tracked or unprotected QAI files)')
        if git_prot.get('tracked'):
            blockers.append(f"QAI files are tracked in Git: {', '.join(git_prot['tracked'][:5])}")

    if run is not None:
        run = Path(run).resolve()
        for fname in ('plan.json', 'data-plan.json'):
            candidate = run / fname
            if candidate.is_file():
                try:
                    blockers.extend(check_plan(candidate))
                except (OSError, ValueError) as exc:
                    blockers.append(f'{fname}: invalid JSON/plan ({exc})')

    if qai.git(root, 'rev-parse', '--is-inside-work-tree') == 'true':
        branch = qai.git(root, 'branch', '--show-current')
        if branch in ('main', 'master', 'prod', 'production'):
            warnings.append(f'Active branch is protected/default ({branch}); prefer a dedicated QA branch')
        status_out = qai.git(root, 'status', '--porcelain')
        if require_clean_git and status_out:
            blockers.append('Working tree has uncommitted changes (required clean for FIX_AND_VERIFY)')

    return {
        'status': 'BLOCKED' if blockers else 'PASS',
        'blockers': blockers,
        'warnings': warnings,
        'note': 'Technical preflight only; keep editor command-approval prompts enabled.',
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--project', type=Path, default=Path('.'))
    ap.add_argument('--run', type=Path, default=None)
    ap.add_argument('--require-clean-git', action='store_true')
    args = ap.parse_args()
    result = check_project(args.project, args.run, require_clean_git=args.require_clean_git)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 1 if result['status'] == 'BLOCKED' else 0


if __name__ == '__main__':
    sys.exit(main())
