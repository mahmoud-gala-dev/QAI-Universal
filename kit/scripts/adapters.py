"""Local, explicitly approved test execution and normalized evidence imports.
Never expose these command runners through the dashboard or MCP.
"""
import hashlib, json, os, re, shutil, subprocess, sys, tempfile, uuid, xml.etree.ElementTree as ET
from xml.parsers import expat
from pathlib import Path
import qai

FORMATS={'junit','playwright','axe','k6','lighthouse','semgrep','stryker','json-cases'}
TOOLS={'playwright':('node','npx','playwright'),'axe':('node','npm'),'k6':('k6',),'lighthouse':('node','npx','lighthouse'),'semgrep':('semgrep',),'stryker':('node','npx'),'schemathesis':('schemathesis',),'testcontainers':('docker',),'fast-check':('node','npm'),'otel':('docker',),'zap':('docker','zap.sh','zap.bat')}
def digest(x):return hashlib.sha256(x.encode()).hexdigest()[:20]
def inside(root,name):
 p=(Path(root).resolve()/name).resolve(); p.relative_to(Path(root).resolve());return p

def tool_status():
 return [{'id':'TOOL-'+n,'name':n,'status':'Available' if all(shutil.which(x) for x in tools) else 'Missing / check project-local executable','commands':{x:bool(shutil.which(x)) for x in tools},'details':'Presence only, not a runtime test or installation guarantee'} for n,tools in TOOLS.items()]

def forbid_dtd(raw):
 # Check through the XML parser so that UTF-16 and other encodings cannot hide a DTD.
 def forbidden(*args):raise ValueError('DTD/entity forbidden')
 parser=expat.ParserCreate();parser.StartDoctypeDeclHandler=forbidden;parser.Parse(raw,True)

def rows(fmt,p):
 if fmt not in FORMATS:raise ValueError('Unsupported import format')
 if p.stat().st_size>20_000_000:raise ValueError('Result file exceeds 20 MB')
 if fmt=='junit':
  raw=p.read_bytes()
  forbid_dtd(raw)
  for t in ET.fromstring(raw).iter('testcase'):
   failed=t.find('failure');error=t.find('error');skipped=t.find('skipped');status='Fail' if failed is not None else 'Blocked' if error is not None else 'Not run' if skipped is not None else 'Pass'
   detail=next((x for x in [failed,error,skipped] if x is not None),None)
   yield str(t.get('classname',''))+'::'+str(t.get('name','')),status,(detail.get('message','') or detail.text or status) if detail is not None else 'JUnit reports pass','Other'
  return
 d=qai.load(p)
 if fmt=='playwright':
  def walk(suites,prefix=''):
   for s in suites:
    part=prefix+'/'+s.get('title','')
    for sp in s.get('specs',[]):
     for t in sp.get('tests',[]):
      results=t.get('results',[]);final=results[-1].get('status') if results else None;overall=t.get('status');expected=t.get('expectedStatus','passed');state='Pass' if final=='passed' and expected=='passed' and overall!='flaky' and all(x.get('status')=='passed' for x in results) else 'Not run' if final in (None,'skipped') else 'Blocked' if final=='interrupted' else 'Fail'
      yield part+'/'+sp.get('title','')+' ['+t.get('projectName','')+']',state,'Playwright reported '+str([x.get('status') for x in results])+'; expected='+str(expected)+'; outcome='+str(overall),'UI'
    yield from walk(s.get('suites',[]),part)
  yield from walk(d['suites']);return
 if fmt=='axe':
  for key,status in [('violations','Fail'),('passes','Pass'),('incomplete','Blocked'),('inapplicable','N/A')]:
   for x in d.get(key,[]):yield str(x['id']),status,str(x.get('description',''))+'; affected nodes: '+str(len(x.get('nodes',[]))),'Accessibility'
 elif fmt=='k6':
  for metric,x in d['metrics'].items():
   for threshold,value in x.get('thresholds',{}).items():
    ok=value.get('ok') if isinstance(value,dict) else value
    yield metric+' '+threshold,'Pass' if ok is True else 'Fail' if ok is False else 'Blocked','k6 threshold '+str(ok),'Performance'
 elif fmt=='lighthouse':
  for name,x in d['audits'].items():
   mode=x.get('scoreDisplayMode');score=x.get('score');status='N/A' if mode=='notApplicable' else 'Blocked' if score is None else 'Pass' if score==1 else 'Fail'
   yield name,status,'Lighthouse score '+str(score)+'; '+str(x.get('displayValue','')),'Performance'
 elif fmt=='semgrep':
  for x in d.get('results',[]):
   yield str(x.get('check_id'))+' '+str(x.get('path'))+':'+str(x.get('start',{}).get('line')),'Fail','Static finding; manual triage required','Static'
  for idx,x in enumerate(d.get('errors',[])):yield 'Scanner error '+str(idx),'Blocked',str(x.get('message','Scanner error')),'Static'
 elif fmt=='stryker':
  for f,x in d['files'].items():
   for m in x.get('mutants',[]):
    status=m.get('status');yield f+' mutant '+str(m['id']),'Pass' if status=='Killed' else 'Fail' if status in ('Survived','NoCoverage') else 'Blocked','Mutation result '+str(status),'Mutation'
 elif fmt=='json-cases':
  for x in d['cases']:
   if x['status'] not in qai.STATUSES:raise ValueError('Invalid case status')
   yield x['id'],x['status'],x.get('actual','Reported by external runner'),x.get('layer','Other')

def import_results(root,run,fmt,source,*,label,build,command,exit_code,requirements=None,execution_evidence=None):
 # Imported reports are claims by external tools, not trusted runtime evidence by themselves.
 root=Path(root).resolve();run=Path(run).resolve();p=inside(root,source);r=qai.load(run/'report.json');build_now=qai.build_id(root)
 if build!=build_now:raise ValueError('Result build does not match current project fingerprint')
 entries=list(rows(fmt,p));requirement_ids=set(x['id'] for x in r['requirements']);requirements=requirements or {}
 if any(not set(v)<=requirement_ids for v in requirements.values()):raise ValueError('Unknown requirement mapping')
 if execution_evidence and exit_code!=0 and all(x[1] in ('Pass','N/A','Not run') for x in entries):entries.append(('Runner exit mismatch','Blocked','Nonzero exit without reported failure','Other'))
 if not entries:entries=[('No case records','Blocked','No executable case or threshold result reported','Other')]
 names=[x[0] for x in entries]
 if len(names)!=len(set(names)):raise ValueError('Duplicate case identity in import; provide disambiguated report')
 folder=run/'evidence'/'imports'/uuid.uuid4().hex;folder.mkdir(parents=True);record=folder/'normalized.json';safe=[{'name':qai.clean(n),'status':s,'actual':qai.clean(a),'layer':qai.clean(l)} for n,s,a,l in entries];qai.save(record,{'format':fmt,'sourceHash':hashlib.sha256(p.read_bytes()).hexdigest(),'build':build,'command':qai.clean(command),'exitCode':exit_code,'cases':safe,'provenance':'External runner report; verify freshness and source independently'});eid=qai.add_evidence(r,run,record,label+' normalized results','Imported report');
 for idx,(name,status,actual,layer) in enumerate(entries):
  cid='EXT-'+digest(label+'\0'+name);t=next((x for x in r['tests'] if x['id']==cid),None)
  if t is None:t={'id':cid,'title':qai.clean(name),'module':qai.clean(label),'layer':qai.clean(layer),'expected':'External runner assertion / check','required':True,'requirementIds':requirements.get(name,[]),'attempts':[]};r['tests'].append(t)
  # External reports cannot provide gate approval until manually verified. Record outcome, not a core Pass.
  verified=bool(execution_evidence)
  evs=[eid]+([execution_evidence] if verified else [])
  t.update(status='Blocked' if status=='Pass' and not verified else status,reportedStatus=status,actual=qai.clean(actual),evidenceIds=evs,reason='External report requires independent execution evidence review' if status=='Pass' and not verified else qai.clean(actual),provenance='Executed approved command; normalized result' if verified else 'Imported, not independently verified')
  t['attempts'].append({'date':qai.now(),'build':build,'status':t['status'],'reportedStatus':status,'actual':t['actual'],'evidenceIds':evs})
  if status=='Fail' and not any(cid in i.get('testIds',[]) for i in r['issues']):r['issues'].append({'id':'BUG-'+digest(cid),'title':t['title'],'module':t['module'],'classification':'Finding candidate','severity':'Untriaged','status':'Needs clarification','testIds':[cid],'evidenceIds':[eid],'actual':t['actual'],'rootCause':'Unknown','confidence':'Unknown'})
 r['logs'].append({'id':'LOG-'+uuid.uuid4().hex,'date':qai.now(),'command':qai.clean(command),'cwd':'.','exitCode':exit_code,'result':'Imported results; no execution claim','evidenceIds':[eid]});r['project']['build']=build;qai.save(run/'report.json',r);qai.render(run);return {'imported':len(entries),'format':fmt,'reportedCounts':dict(__import__('collections').Counter(x[1] for x in entries))}

def run_command(root,run,config,job_id):
 """Only a local operator invokes a pre-reviewed configuration; no shell, no network target discovery."""
 root=Path(root).resolve();run=Path(run).resolve();cfg=qai.load(config)
 if cfg.get('authorizedTestEnvironment') is not True or cfg.get('acknowledgeProjectCodeExecution') is not True:raise ValueError('Explicit execution approval required')
 jobs=[j for j in cfg['jobs'] if j['id']==job_id]
 if len(jobs)!=1:raise ValueError('Unknown or duplicate job')
 j=jobs[0];argv=j['argv'];cwd=inside(root,j.get('cwd','.'));timeout=j.get('timeoutSeconds',300)
 if not isinstance(argv,list) or not argv or not all(isinstance(x,str) and x and '\x00' not in x for x in argv) or not isinstance(timeout,int) or not 1<=timeout<=1800:raise ValueError('Invalid command configuration')
 if j.get('result'):
  rp=inside(root,j['result']);
  if rp.exists():raise ValueError('Result path already exists; choose a new output file for this run')
 before=qai.build_id(root);started=qai.now();env={k:v for k,v in os.environ.items() if k.upper() in {'PATH','HOME','USERPROFILE','SYSTEMROOT','TEMP','TMP','TMPDIR','APPDATA','LOCALAPPDATA','LANG','LC_ALL','COMSPEC','PATHEXT'}}
 try:
  with tempfile.TemporaryFile() as out:
   proc=subprocess.run(argv,cwd=cwd,env=env,stdout=out,stderr=subprocess.STDOUT,timeout=timeout,shell=False,check=False);code=proc.returncode;out.seek(0);output=qai.clean(out.read(12000).decode(errors='replace'))
 except (OSError,subprocess.TimeoutExpired) as e:code=None;output=qai.clean(e)
 after=qai.build_id(root);r=qai.load(run/'report.json');folder=run/'evidence'/'commands'/uuid.uuid4().hex;folder.mkdir(parents=True);file=folder/'execution.json';qai.save(file,{'argv':[qai.clean(x) for x in argv],'started':started,'finished':qai.now(),'exitCode':code,'output':output,'beforeBuild':before,'afterBuild':after});eid=qai.add_evidence(r,run,file,'Command '+job_id,'Command execution');r['logs'].append({'id':'LOG-'+uuid.uuid4().hex,'date':started,'command':qai.clean(' '.join(argv)),'cwd':str(cwd.relative_to(root)),'exitCode':code,'result':'Completed' if code is not None else 'Blocked','evidenceIds':[eid]});qai.save(run/'report.json',r);qai.render(run)
 # Output files may affect the source fingerprint. Use a gitignored output directory excluded by build_id.
 if j.get('result') and rp.is_file() and before==after and code is not None:return import_results(root,run,j['format'],j['result'],label=job_id,build=before,command=' '.join(argv),exit_code=code,execution_evidence=eid)
 return {'exitCode':code,'resultImported':False,'reason':'No fresh result, execution blocked, or source fingerprint changed'}
