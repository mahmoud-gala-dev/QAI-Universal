"""Local Git exclusions for owned QAI files only. Never edit .gitignore or index."""
import subprocess
from pathlib import Path

def git(root,*args):
    return subprocess.run(['git','-C',str(root),*args],capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=30)

def local_exclusions(root,managed):
    root=Path(root).resolve(); result={'state':'Not a Git repository','tracked':[],'notIgnored':[]}
    try: top=git(root,'rev-parse','--show-toplevel')
    except FileNotFoundError: return dict(result,state='Git unavailable')
    if top.returncode: return result
    prefix=root.relative_to(Path(top.stdout.strip()).resolve()).as_posix(); prefix='' if prefix=='.' else prefix+'/'
    paths=['.qa-intelligence/']+[p for p in sorted(managed) if p in {'START-QA.cmd','CHECK-ENVIRONMENT.cmd','INSTALL-ADVANCED.cmd','start-qa.sh'} or (p.startswith(('.claude/skills/qa-','.agents/skills/qa-','.agent/skills/qa-','.cursor/skills/qa-')) and p.endswith('/SKILL.md'))]
    loc=git(root,'rev-parse','--git-path','info/exclude')
    if loc.returncode: raise RuntimeError('Cannot resolve local Git exclude file')
    path=Path(loc.stdout.strip()); path=path if path.is_absolute() else root/path
    path.parent.mkdir(parents=True,exist_ok=True)
    if path.is_symlink(): raise RuntimeError('Refusing symlinked Git exclude file')
    def escape(s): return ''.join('\\'+c if c in '\\*?[] ' else c for c in s)
    rules=['/'+escape(prefix+p) for p in paths]; old=path.read_bytes() if path.exists() else b''
    new=[x for x in rules if x not in old.decode('utf-8',errors='replace').splitlines()]
    if new:
        with path.open('ab') as stream:
            if old and not old.endswith(b'\n'):stream.write(b'\n')
            stream.write(('\n# QAI local files (OpenSpec remains unchanged)\n'+'\n'.join(new)+'\n').encode())
    for p in paths:
        tracked=git(root,'ls-files','-z','--',p)
        if tracked.returncode:raise RuntimeError('Git index check failed')
        result['tracked'] += [x for x in tracked.stdout.split('\0') if x]
        probe=p+'installed.json' if p.endswith('/') else p
        if git(root,'check-ignore','-q','--no-index','--',probe).returncode!=0:result['notIgnored'].append(p)
    result['openspecIgnoredByExistingPolicy']=git(root,'check-ignore','-q','--no-index','--','openspec/changes/qai-probe/proposal.md').returncode==0
    return dict(result,state='Needs review' if result['tracked'] or result['notIgnored'] else 'Protected',patterns=len(rules),excludePath=str(path))
