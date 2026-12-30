"""Explicit local API and read-only SQLite assertions; no production targets."""
import hashlib, json, os, sqlite3, urllib.request, urllib.error, urllib.parse, uuid
from pathlib import Path
from contextlib import closing
import qai
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*args,**kwargs):return None

def api_case(base,c):
 target=urllib.parse.urljoin(base,c['path']);method=c.get('method','GET').upper()
 if qai.origin(target)!=qai.origin(base) or not qai.local_url(target) or method not in {'GET','HEAD','POST','PUT','PATCH','DELETE'}:raise ValueError('Invalid local API target or method')
 if method not in {'GET','HEAD'} and c.get('allowMutation') is not True:raise ValueError('Mutation requires explicit case approval')
 expected=c['expectedStatus'];body=json.dumps(c['json']).encode() if 'json' in c else None;headers={'Accept':'application/json'}
 if body is not None:headers['Content-Type']='application/json'
 if c.get('authEnv'):
  env=c['authEnv'];
  if not env.startswith('QAI_TEST_'):raise ValueError('Only QAI_TEST_ token variables permitted')
  token=os.environ[env]
  headers['Authorization']='Bearer '+token
 else:token=''
 opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect());req=urllib.request.Request(target,body,headers,method=method)
 with qai.secret_scope(token):
  try:r=opener.open(req,timeout=10)
  except urllib.error.HTTPError as e:r=e
  with r:status=r.code;raw=r.read(1_000_001)
 if len(raw)>1_000_000:raise ValueError('API response too large')
 if status!=expected:return 'Fail',f'Expected status {expected}; observed {status}'
 if 'expectedJson' in c:
  actual=json.loads(raw)
  for k,v in c['expectedJson'].items():
   if not isinstance(actual,dict) or k not in actual or actual[k]!=v:return 'Fail','JSON field assertion failed: '+qai.clean(k)
 return 'Pass',f'Observed status {status}; declared assertions passed (response body not retained)'

def db_case(root,c):
 p=(Path(root)/c['database']).resolve();p.relative_to(Path(root).resolve())
 if not p.is_file():raise ValueError('SQLite fixture absent')
 # SQLite authorizer rejects write, pragma, attach, and functions outside allowlist.
 allowed={sqlite3.SQLITE_SELECT,sqlite3.SQLITE_READ,sqlite3.SQLITE_FUNCTION}
 def auth(code,a,b,db,src):
  if code==sqlite3.SQLITE_FUNCTION and str(b).lower() not in {'count','sum','avg','min','max','coalesce','length','lower','upper','abs','typeof'}:return sqlite3.SQLITE_DENY
  return sqlite3.SQLITE_OK if code in allowed else sqlite3.SQLITE_DENY
 with closing(sqlite3.connect(p.as_uri()+'?mode=ro',uri=True,timeout=3)) as conn:
  conn.set_authorizer(auth);counter=[0]
  def progress():
   counter[0]+=1;return int(counter[0]>1000)
  conn.set_progress_handler(progress,1000);v=conn.execute(c['query'],c.get('params',[])).fetchmany(101)
 if len(v)>100:raise ValueError('SQL query exceeds 100 rows')
 return ('Pass','Declared SQLite result matched') if [list(x) for x in v]==c['expectedRows'] else ('Fail','SQLite row assertion mismatch (data not retained)')

def execute(root,run,plan,only=None):
 root=Path(root).resolve();run=Path(run).resolve();plan=qai.load(plan) if not isinstance(plan,dict) else plan
 if plan.get('authorizedTestEnvironment') is not True:raise ValueError('Explicit test authorization required')
 base=plan.get('baseUrl','');cases=[c for c in plan['cases'] if only is None or c['id']==only];ids=[c['id'] for c in cases]
 if not ids or len(ids)!=len(set(ids)) or any(not qai.SAFE_ID.fullmatch(i) for i in ids):raise ValueError('Invalid case IDs')
 r=qai.load(run/'report.json');build=qai.build_id(root);r['project'].update(build=build,environment='Authorized local API / SQLite fixture');
 for c in cases:
  fingerprint=hashlib.sha256(json.dumps(c,sort_keys=True).encode()).hexdigest();t=next((x for x in r['tests'] if x['id']==c['id']),None)
  if t and t.get('planFingerprint')!=fingerprint:raise ValueError('Changed case; new ID required')
  layer=c['layer'];
  if layer not in {'API','Database'}:raise ValueError('Unsupported data layer')
  if layer=='API' and (not qai.origin(base) or not qai.local_url(base)):raise ValueError('API target must be loopback')
  if layer=='API' and c.get('method','GET').upper() not in {'GET','HEAD'} and c.get('allowMutation') is not True:raise ValueError('Mutation requires explicit case approval')
  auth_env=c.get('authEnv','')
  auth_val=os.environ.get(auth_env,'') if auth_env.startswith('QAI_TEST_') else ''
  with qai.secret_scope(auth_val):
   try:status,actual=api_case(base,c) if layer=='API' else db_case(root,c)
   except Exception as e:status,actual='Blocked',qai.clean(e)
  if t is None:t={'id':c['id'],'title':c.get('title',c['id']),'module':c.get('module',layer),'layer':layer,'required':True,'requirementIds':c.get('requirementIds',[]),'expected':'Declared data assertions','attempts':[],'planFingerprint':fingerprint};r['tests'].append(t)
  folder=run/'evidence'/c['id']/uuid.uuid4().hex;folder.mkdir(parents=True);p=folder/'execution.json';qai.save(p,{'case':c['id'],'date':qai.now(),'build':build,'status':status,'actual':actual});ev=[qai.add_evidence(r,run,p,c['id']+' data assertion','Execution')];t.update(status=status,actual=actual,evidenceIds=ev,reason=actual if status=='Blocked' else '');t['attempts'].append({'date':qai.now(),'build':build,'status':status,'actual':actual,'evidenceIds':ev})
  if status=='Fail':
   i=next((x for x in r['issues'] if c['id'] in x.get('testIds',[])),None)
   if i:i.update(status='Retest failed',actual=actual,evidenceIds=list(dict.fromkeys(i.get('evidenceIds',[])+ev)))
   else:r['issues'].append({'id':'BUG-'+hashlib.sha256(c['id'].encode()).hexdigest()[:10],'title':t['title'],'module':t['module'],'classification':'Defect candidate','severity':'Untriaged','status':'Needs clarification','testIds':[c['id']],'beforeBuild':build,'evidenceIds':ev,'actual':actual,'rootCause':'Unknown','confidence':'Unknown'})
  elif status=='Pass':
   for i in r['issues']:
    if c['id'] in i.get('testIds',[]) and i.get('status')!='Fixed verified':i.update(status='Fix applied / pending retest' if i.get('appliedFix') else 'Needs clarification',afterBuild=build,retestIds=list(dict.fromkeys(i.get('retestIds',[])+[c['id']])),evidenceIds=list(dict.fromkeys(i.get('evidenceIds',[])+ev)))
  qai.save(run/'report.json',r)
 qai.render(run);return [{'id':i,'status':next(t['status'] for t in r['tests'] if t['id']==i)} for i in ids]
