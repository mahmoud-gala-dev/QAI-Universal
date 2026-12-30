#!/usr/bin/env python3
"""Project-scoped installation; only replace unchanged QAI-owned files."""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

from git_local import local_exclusions

BASE = Path(__file__).resolve().parent
TARGET_DIRS = {
    'claude': '.claude/skills',
    'agents': '.agents/skills',
    'agent': '.agent/skills',
    'cursor': '.cursor/skills',
}


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def local_git(root: Path, *args: str) -> str:
    try:
        result = subprocess.run(['git', '-C', str(root), *args], capture_output=True, text=True, timeout=30)
        return result.stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ''


def resolve_targets(raw: str | None, old_targets: list[str] | None, is_update: bool) -> list[str]:
    if raw is None:
        if is_update and isinstance(old_targets, list) and old_targets:
            selected = [str(t).strip().lower() for t in old_targets]
        else:
            return list(TARGET_DIRS.keys())
    else:
        parts = [p.strip().lower() for p in raw.split(',') if p.strip()]
        if not parts:
            raise ValueError('--targets cannot be empty')
        if 'all' in parts:
            return list(TARGET_DIRS.keys())
        selected = list(dict.fromkeys(parts))

    unknown = [t for t in selected if t not in TARGET_DIRS]
    if unknown:
        allowed = ', '.join(['all', *TARGET_DIRS.keys()])
        raise ValueError(f"Unknown target(s): {', '.join(unknown)}. Allowed: {allowed}")
    return selected


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--project', default='.', type=Path)
    ap.add_argument('--no-deps', action='store_true')
    ap.add_argument('--update', action='store_true')
    ap.add_argument('--reuse-venv', action='store_true')
    ap.add_argument('--browsers', choices=['chromium', 'all'], default='chromium')
    ap.add_argument(
        '--targets',
        default=None,
        help='Comma-separated editor skill targets: all, claude, agents, agent, cursor (default: all)',
    )
    ap.add_argument('--offline', action='store_true', help='Fail cleanly without network; require --wheelhouse or --no-deps')
    ap.add_argument('--wheelhouse', default=None, type=Path, help='Local directory of pre-downloaded Python wheels for offline install')
    ap.add_argument('--doctor', action='store_true', help='Run read-only environment preflight check and exit')
    ap.add_argument('--uninstall', action='store_true')
    args = ap.parse_args()

    if args.doctor:
        info = {
            'version': '0.6.0-rc.1',
            'python': sys.version.split()[0],
            'os': os.name,
            'git': shutil.which('git') or '',
            'openspec': shutil.which('openspec') or '',
            'node': shutil.which('node') or '',
            'projectExists': args.project.exists(),
        }
        print(json.dumps(info, indent=2))
        return 0

    root = args.project.resolve()
    root.mkdir(parents=True, exist_ok=True)
    dest = root / '.qa-intelligence'

    def safe(out: Path) -> Path:
        cur = out
        while cur != root:
            if cur.is_symlink():
                raise RuntimeError('Refusing symlink destination ' + str(cur))
            cur = cur.parent
        return out

    safe(dest)
    dest.mkdir(exist_ok=True)
    marker = safe(dest / 'installed.json')
    old = json.loads(marker.read_text(encoding='utf-8')) if marker.exists() else {}
    managed = old.get('hashes', {})
    written: list[str] = []
    skipped: list[str] = []
    hashes = dict(managed)

    if args.uninstall:
        for rel, expected_hash in managed.items():
            out = root / rel
            out.resolve().relative_to(root)
            safe(out)
            if out.is_file() and sha(out) == expected_hash:
                out.unlink()
                written.append(rel)
            elif out.exists():
                skipped.append(rel)
        marker.unlink(missing_ok=True)
        print(
            'Removed unchanged managed files:', len(written),
            'Preserved edited files:', skipped,
            'Preserved runs and venv.',
        )
        return 0

    try:
        targets = resolve_targets(args.targets, old.get('targets'), args.update)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 2

    def put(src: Path, out: Path) -> None:
        rel = out.relative_to(root).as_posix()
        safe(out)
        if out.exists():
            if out.is_file() and sha(out) == sha(src):
                return
            if not (args.update and out.is_file() and managed.get(rel) == sha(out)):
                skipped.append(rel)
                return
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, out)
        written.append(rel)
        hashes[rel] = sha(out)

    for p in (BASE / 'kit').rglob('*'):
        if p.is_file() and '__pycache__' not in p.parts:
            put(p, dest / p.relative_to(BASE / 'kit'))

    for target in targets:
        loc = TARGET_DIRS[target]
        for p in (BASE / 'skills').rglob('SKILL.md'):
            put(p, root / loc / p.relative_to(BASE / 'skills'))

    for script_name in ('START-QA.cmd', 'CHECK-ENVIRONMENT.cmd', 'INSTALL-ADVANCED.cmd', 'start-qa.sh'):
        put(BASE / script_name, root / script_name)

    try:
        git_status = local_exclusions(root, hashes)
    except (OSError, RuntimeError, ValueError, subprocess.SubprocessError) as exc:
        git_status = {'state': 'Needs review', 'error': str(exc)}
    print('Local Git protection:', git_status)

    venv = safe(dest / '.venv')
    py = venv / ('Scripts/python.exe' if os.name == 'nt' else 'bin/python')
    steps: list[dict] = []

    def step(name: str, cmd: list) -> bool:
        try:
            code = subprocess.run([str(c) for c in cmd], check=False, timeout=1200).returncode
        except (OSError, subprocess.TimeoutExpired):
            code = -1
        steps.append({'name': name, 'exitCode': code})
        return code == 0

    # Run only this package's own files: the target project may contain planted look-alikes.
    # -I keeps the current directory and PYTHON* variables out of the module search path.
    # Kept outside the project so that project files cannot vouch for their own environment.
    record = Path(os.environ.get('QAI_HOME') or Path.home() / '.qai') / 'venvs.json'
    try:
        trusted = [str(x) for x in json.loads(record.read_text(encoding='utf-8'))]
    except (OSError, ValueError, TypeError):
        trusted = []

    committed = bool(local_git(root, 'ls-files', '--', '.qa-intelligence/.venv'))
    if not args.no_deps and args.offline and not args.wheelhouse:
        steps.append({
            'name': 'Refused: --offline requires --wheelhouse PATH (or use --no-deps for file copy only)',
            'exitCode': 1,
        })
    elif not args.no_deps and committed:
        steps.append({
            'name': 'Refused: .qa-intelligence/.venv is committed in the project; delete it and reinstall',
            'exitCode': 1,
        })
    elif not args.no_deps and venv.exists() and str(venv) not in trusted and not args.reuse_venv:
        steps.append({
            'name': (
                'Refused: existing .qa-intelligence/.venv was not created by this installer on this computer; '
                'delete it, or pass --reuse-venv if you created it'
            ),
            'exitCode': 1,
        })
    elif not args.no_deps:
        if py.exists() or step('Create isolated Python environment', [sys.executable, '-I', '-m', 'venv', venv]):
            record.parent.mkdir(parents=True, exist_ok=True)
            record.write_text(json.dumps(sorted({*trusted, str(venv)}), indent=1), encoding='utf-8')
            pip_cmd = [py, '-I', '-m', 'pip', 'install']
            if args.wheelhouse:
                pip_cmd += ['--no-index', '--find-links', str(args.wheelhouse.resolve())]
            pip_cmd += ['-r', BASE / 'kit/requirements.txt']
            if step('Install Playwright, Pillow and MCP', pip_cmd):
                if args.offline:
                    steps.append({'name': 'Browser binary download skipped in --offline mode (use PLAYWRIGHT_BROWSERS_PATH)', 'exitCode': None})
                else:
                    browsers = ['chromium', 'firefox', 'webkit'] if args.browsers == 'all' else ['chromium']
                    step('Install browser binaries', [py, '-I', '-m', 'playwright', 'install', *browsers])
        if py.exists():
            smoke_args = [py, '-I', BASE / 'kit/scripts/browser_check.py', *(['--all'] if args.browsers == 'all' else [])]
            step('Browser smoke check', smoke_args)
    else:
        steps.append({'name': 'Dependencies skipped by request', 'exitCode': None})

    # Never overwrite user's active MCP configuration; generate merge-ready snippets only.
    config = {'mcpServers': {'qai': {'command': str(py), 'args': [str(dest / 'scripts/mcp_server.py')]}}}
    snippet = safe(dest / 'mcp-config.example.json')
    snippet.write_text(json.dumps(config, indent=2), encoding='utf-8')

    codex = safe(dest / 'codex-config.example.toml')
    codex.write_text(
        '[mcp_servers.qai]\n'
        + f'command = {json.dumps(str(py))}\n'
        + f'args = [{json.dumps(str(dest / "scripts/mcp_server.py"))}]\n',
        encoding='utf-8',
    )

    marker.write_text(
        json.dumps(
            {
                'version': '0.6.0-rc.1',
                'targets': targets,
                'gitProtection': git_status,
                'hashes': hashes,
                'managed': sorted(hashes),
                'skipped': skipped,
                'steps': steps,
            },
            indent=2,
        ),
        encoding='utf-8',
    )
    print('Installed:', len(written), 'targets:', targets, 'conflicts:', skipped)
    print('Setup:', steps)
    failed = bool(skipped) or git_status.get('state') == 'Needs review' or any(s['exitCode'] not in (0, None) for s in steps)
    return int(failed)


if __name__ == '__main__':
    sys.exit(main())
