"""Opt-in, isolated advanced toolchain installation; preserve project dependencies."""
import argparse,json,os,shutil,subprocess,sys
from pathlib import Path
import qai
from adapters import tool_status

def install(root,profile,approve):
 if not approve:raise ValueError('Explicit --approve-install required; downloads execute package installation code')
 root=Path(root).resolve();dest=root/'.qa-intelligence';dest.mkdir(exist_ok=True);dest.resolve().relative_to(root);out=dest/'toolchain';out.mkdir(exist_ok=True);out.resolve().relative_to(dest.resolve());steps=[]
 def run(name,args):
  try:p=subprocess.run(args,cwd=out,timeout=1200,check=False);code=p.returncode
  except (OSError,subprocess.TimeoutExpired):code=None
  steps.append({'name':name,'exitCode':code})
 npm=shutil.which('npm.cmd' if os.name=='nt' else 'npm')
 packages=['@playwright/test','@playwright/cli','@playwright/mcp','@axe-core/playwright','axe-core','fast-check','lighthouse']
 if profile=='full':packages+=['@stryker-mutator/core','@opentelemetry/sdk-node']
 if npm:run('Isolated JavaScript tool dependencies',[npm,'install','--prefix',str(out),'--save-exact',*packages])
 else:steps.append({'name':'Node/npm','exitCode':None,'reason':'Install Node LTS first'})
 if profile=='full':
  if os.name!='nt':run('Python scanners',[sys.executable,'-m','pip','install','schemathesis','semgrep','testcontainers'])
  else:run('Python API and database tools',[sys.executable,'-m','pip','install','schemathesis','testcontainers']);steps.append({'name':'Semgrep','exitCode':None,'reason':'Use supported Linux/WSL environment or existing project tool'})
 else:run('Python API tools',[sys.executable,'-m','pip','install','schemathesis'])
 for name in ('k6','docker'):
  if not shutil.which(name):steps.append({'name':name,'exitCode':None,'reason':'External system tool absent; install using official instructions with approval'})
 qai.save(dest/'advanced-tools.json',{'profile':profile,'date':qai.now(),'steps':steps,'warning':'Package installation is not evidence of compatibility or test execution. Use project-native dependencies when necessary.'});return steps
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--project',default='.');ap.add_argument('--profile',choices=['professional','full'],default='professional');ap.add_argument('--approve-install',action='store_true');a=ap.parse_args();res=install(a.project,a.profile,a.approve_install);print(json.dumps(res,indent=2));sys.exit(int(any(x['exitCode']!=0 for x in res)))
