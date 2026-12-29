#!/usr/bin/env python3
"""Project-scoped installation; only replace unchanged QAI-owned files."""
import argparse, hashlib, json, os, shutil, subprocess, sys
from pathlib import Path
from git_local import local_exclusions
BASE=Path(__file__).resolve().parent

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def local_git(root,*args):
 try:return subprocess.run(['git','-C',str(root),*args],capture_output=True,text=True,timeout=30).stdout.strip()
 except (OSError,subprocess.SubprocessError):return ''
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--project',default='.',type=Path);ap.add_argument('--no-deps',action='store_true');ap.add_argument('--update',action='store_true');ap.add_argument('--reuse-venv',action='store_true');ap.add_argument('--browsers',choices=['chromium','all'],default='chromium');ap.add_argument('--uninstall',action='store_true');a=ap.parse_args();root=a.project.resolve();root.mkdir(parents=True,exist_ok=True);dest=root/'.qa-intelligence'
 def safe(out):
  cur=out
  while cur!=root:
   if cur.is_symlink():raise RuntimeError('Refusing symlink destination '+str(cur))
   cur=cur.parent
  return out
 safe(dest);dest.mkdir(exist_ok=True);marker=safe(dest/'installed.json');old=json.loads(marker.read_text()) if marker.exists() else {};managed=old.get('hashes',{});written=[];skipped=[];hashes=dict(managed)
 if a.uninstall:
  for rel,h in managed.items():
   out=root/rel;out.resolve().relative_to(root);safe(out)
   if out.is_file() and sha(out)==h:out.unlink();written.append(rel)
   elif out.exists():skipped.append(rel)
  marker.unlink(missing_ok=True);print('Removed unchanged managed files:',len(written),'Preserved edited files:',skipped,'Preserved runs and venv.');return 0
 def put(src,out):
  rel=out.relative_to(root).as_posix();safe(out)
  if out.exists():
   if out.is_file() and sha(out)==sha(src):return
   if not (a.update and out.is_file() and managed.get(rel)==sha(out)):skipped.append(rel);return
  out.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,out);written.append(rel);hashes[rel]=sha(out)
 for p in (BASE/'kit').rglob('*'):
  if p.is_file() and '__pycache__' not in p.parts:put(p,dest/p.relative_to(BASE/'kit'))
 for loc in ['.claude/skills','.agents/skills','.agent/skills','.cursor/skills']:
  for p in (BASE/'skills').rglob('SKILL.md'):put(p,root/loc/p.relative_to(BASE/'skills'))
 for n in ['START-QA.cmd','CHECK-ENVIRONMENT.cmd','INSTALL-ADVANCED.cmd','start-qa.sh']:put(BASE/n,root/n)
 try:git_status=local_exclusions(root,hashes)
 except (OSError,RuntimeError,ValueError,subprocess.SubprocessError) as e:git_status={'state':'Needs review','error':str(e)}
 print('Local Git protection:',git_status)
 venv=safe(dest/'.venv');py=venv/('Scripts/python.exe' if os.name=='nt' else 'bin/python');steps=[]
 def step(name,cmd):
  try:code=subprocess.run([str(c) for c in cmd],check=False,timeout=1200).returncode
  except (OSError,subprocess.TimeoutExpired):code=-1
  steps.append({'name':name,'exitCode':code});return code==0
 # Run only this package's own files: the target project may contain planted look-alikes.
 # -I keeps the current directory and PYTHON* variables out of the module search path.
 # Kept outside the project so that project files cannot vouch for their own environment.
 record=Path(os.environ.get('QAI_HOME') or Path.home()/'.qai')/'venvs.json'
 try:trusted=[str(x) for x in json.loads(record.read_text(encoding='utf-8'))]
 except (OSError,ValueError,TypeError):trusted=[]
 committed=bool(local_git(root,'ls-files','--','.qa-intelligence/.venv'))
 if not a.no_deps and committed:steps.append({'name':'Refused: .qa-intelligence/.venv is committed in the project; delete it and reinstall','exitCode':1})
 elif not a.no_deps and venv.exists() and str(venv) not in trusted and not a.reuse_venv:steps.append({'name':'Refused: existing .qa-intelligence/.venv was not created by this installer on this computer; delete it, or pass --reuse-venv if you created it','exitCode':1})
 elif not a.no_deps:
  if py.exists() or step('Create isolated Python environment',[sys.executable,'-I','-m','venv',venv]):
   record.parent.mkdir(parents=True,exist_ok=True);record.write_text(json.dumps(sorted({*trusted,str(venv)}),indent=1),encoding='utf-8')
   if step('Install Playwright, Pillow and MCP',[py,'-I','-m','pip','install','-r',BASE/'kit/requirements.txt']):step('Install browser binaries',[py,'-I','-m','playwright','install',*(['chromium','firefox','webkit'] if a.browsers=='all' else ['chromium'])])
  if py.exists():step('Browser smoke check',[py,'-I',BASE/'kit/scripts/browser_check.py',*(['--all'] if a.browsers=='all' else [])])
 else:steps.append({'name':'Dependencies skipped by request','exitCode':None})
 # Never overwrite user's active MCP configuration; generate merge-ready snippets only.
 config={'mcpServers':{'qai':{'command':str(py),'args':[str(dest/'scripts/mcp_server.py')]}}}
 snippet=safe(dest/'mcp-config.example.json');snippet.write_text(json.dumps(config,indent=2),encoding='utf-8')
 codex=safe(dest/'codex-config.example.toml');codex.write_text('[mcp_servers.qai]\ncommand = '+json.dumps(str(py))+'\nargs = ['+json.dumps(str(dest/'scripts/mcp_server.py'))+']\n',encoding='utf-8')
 marker.write_text(json.dumps({'version':'0.5.0','gitProtection':git_status,'hashes':hashes,'managed':sorted(hashes),'skipped':skipped,'steps':steps},indent=2),encoding='utf-8');print('Installed:',len(written),'conflicts:',skipped);print('Setup:',steps);return int(bool(skipped) or git_status.get('state')=='Needs review' or any(s['exitCode'] not in (0,None) for s in steps))
if __name__=='__main__':sys.exit(main())
