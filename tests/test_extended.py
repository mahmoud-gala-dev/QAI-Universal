import json, os, re, sqlite3, subprocess, sys, tempfile, threading, unittest, urllib.request, urllib.error
from pathlib import Path
from contextlib import closing
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from unittest.mock import patch
BASE=Path(__file__).resolve().parents[1];sys.path.insert(0,str(BASE/'kit/scripts'))
import qai, adapters, data_checks, server

class Case(unittest.TestCase):
 def setUp(self):self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name);self.run=qai.new_run(self.root)
 def data(self):return qai.load(self.run/'report.json')
 def put(self,n,obj):p=self.root/n;p.parent.mkdir(parents=True,exist_ok=True);qai.save(p,obj);return p
 def import_(self,fmt,obj):p=self.put('.qa-intelligence/result.json',obj);return adapters.import_results(self.root,self.run,fmt,str(p.relative_to(self.root)),label=fmt,build=qai.build_id(self.root),command='synthetic importer fixture',exit_code=0)
 def test_plan_requires_assertion(self):
  with self.assertRaises(ValueError):qai.validate_plan_cases([{'id':'TC','steps':[{'action':'click','selector':'button'}]}])
 def test_plan_rejects_javascript(self):
  with self.assertRaises(ValueError):qai.validate_plan_cases([{'id':'TC','steps':[{'action':'eval','value':'1'},{'action':'visible','selector':'p'}]}])
 def test_plan_rejects_secret_env(self):
  with self.assertRaises(ValueError):qai.validate_plan_cases([{'id':'TC','steps':[{'action':'fill','selector':'input','env':'GEMINI_API_KEY'},{'action':'visible','selector':'p'}]}])
 def test_plan_rejects_duplicate(self):
  c={'id':'TC','steps':[{'action':'visible','selector':'p'}]}
  with self.assertRaises(ValueError):qai.validate_plan_cases([c,c])
 def test_plan_accepts_checked(self):qai.validate_plan_cases([{'id':'TC','steps':[{'action':'check','selector':'input'},{'action':'checked','selector':'input'}]}])
 def test_import_axe(self):
  self.import_('axe',{'violations':[{'id':'contrast','nodes':[{}]}],'passes':[{'id':'label'}],'incomplete':[{'id':'manual'}],'inapplicable':[{'id':'unused'}]});self.assertEqual([t['status'] for t in self.data()['tests']],['Fail','Blocked','Blocked','N/A']);self.assertEqual(len(self.data()['issues']),1)
 def test_import_playwright_flaky(self):
  self.import_('playwright',{'suites':[{'title':'test','specs':[{'title':'case','tests':[{'projectName':'chromium','status':'flaky','results':[{'status':'failed'},{'status':'passed'}]}]}]}]});self.assertEqual(self.data()['tests'][0]['status'],'Fail')
 def test_import_k6_thresholds(self):
  self.import_('k6',{'metrics':{'duration':{'thresholds':{'p(95)<200':{'ok':False},'avg<100':{'ok':True}}}}});self.assertEqual([t['reportedStatus'] for t in self.data()['tests']],['Fail','Pass'])
 def test_import_lighthouse(self):
  self.import_('lighthouse',{'audits':{'ok':{'score':1},'bad':{'score':0.5},'na':{'scoreDisplayMode':'notApplicable'}}});self.assertEqual([t['reportedStatus'] for t in self.data()['tests']],['Pass','Fail','N/A'])
 def test_import_semgrep(self):
  self.import_('semgrep',{'results':[{'check_id':'x','path':'a.py','start':{'line':2}}],'errors':[]});self.assertEqual(self.data()['tests'][0]['layer'],'Static')
 def test_import_stryker(self):
  self.import_('stryker',{'files':{'a.js':{'mutants':[{'id':'1','status':'Killed'},{'id':'2','status':'Survived'}]}}});self.assertEqual([t['reportedStatus'] for t in self.data()['tests']],['Pass','Fail'])
 def test_import_json_cases(self):
  self.import_('json-cases',{'cases':[{'id':'A','status':'Pass'},{'id':'B','status':'Blocked'}]});self.assertEqual([t['status'] for t in self.data()['tests']],['Blocked','Blocked'])
 def test_import_junit(self):
  p=self.root/'.qa-intelligence/result.xml';p.write_text('<testsuite><testcase classname="C" name="a"/><testcase name="b"><failure message="bad"/></testcase><testcase name="c"><skipped/></testcase><testcase name="d"><error/></testcase></testsuite>');self.assertEqual([x[1] for x in adapters.rows('junit',p)],['Pass','Fail','Not run','Blocked'])
 def test_import_xml_dtd_rejected(self):
  p=self.root/'bad.xml';p.write_text('<!DOCTYPE x [<!ENTITY y SYSTEM "file:///etc/passwd">]><x/>');
  with self.assertRaises(ValueError):list(adapters.rows('junit',p))
 def test_import_empty_does_not_pass(self):self.import_('semgrep',{'results':[]});self.assertEqual(self.data()['tests'][0]['status'],'Blocked')
 def test_import_wrong_build(self):
  p=self.put('x.json',{'cases':[]});
  with self.assertRaises(ValueError):adapters.import_results(self.root,self.run,'json-cases','x.json',label='x',build='old',command='x',exit_code=0)
 def test_import_outside_root(self):
  with self.assertRaises(ValueError):adapters.inside(self.root,'../other')
 def test_command_needs_approval(self):
  p=self.put('tools.json',{'jobs':[]});
  with self.assertRaises(ValueError):adapters.run_command(self.root,self.run,p,'a')
 def test_command_actual_execution_import(self):
  cfg=self.put('.qa-intelligence/tools.json',{'authorizedTestEnvironment':True,'acknowledgeProjectCodeExecution':True,'jobs':[{'id':'unit','argv':[sys.executable,'-c',"from pathlib import Path;Path('.qa-intelligence/fresh.xml').write_text('<testsuite><testcase name=\"actual\"/></testsuite>')"],'format':'junit','result':'.qa-intelligence/fresh.xml'}]});result=adapters.run_command(self.root,self.run,cfg,'unit');self.assertEqual(result['reportedCounts'],{'Pass':1});d=self.data();self.assertEqual(d['tests'][0]['status'],'Pass');self.assertEqual(len(d['tests'][0]['evidenceIds']),2);self.assertEqual(qai.validate(d,self.run),[])
  with self.assertRaises(ValueError):adapters.run_command(self.root,self.run,cfg,'unit')
 def test_command_actual_failure(self):
  p=self.put('.qa-intelligence/tools.json',{'authorizedTestEnvironment':True,'acknowledgeProjectCodeExecution':True,'jobs':[{'id':'bad','argv':[sys.executable,'-c','raise SystemExit(7)']}]});r=adapters.run_command(self.root,self.run,p,'bad');self.assertEqual(r['exitCode'],7);self.assertEqual(self.data()['logs'][-1]['exitCode'],7)
 def test_tampered_evidence(self):
  self.import_('json-cases',{'cases':[{'id':'A','status':'Fail'}]});d=self.data();p=self.run/d['evidence'][0]['path'];p.write_text('tampered');self.assertTrue(any('hash mismatch' in w for w in qai.validate(d,self.run)))
 def test_stale_pass_rejected(self):
  d=self.data();d['project'].update(inventoryComplete=True,environment='test',scope='fixture');p=self.run/'evidence/x.txt';p.parent.mkdir();p.write_text('x');eid=qai.add_evidence(d,self.run,p,'x','test');d['tests']=[{'id':'TC','status':'Pass','actual':'x','evidenceIds':[eid],'attempts':[{'build':'old','status':'Pass','evidenceIds':[eid]}]}];self.assertEqual(qai.readiness(d,self.run)[0],'NOT READY')
 def test_open_question_blocks_gate(self):
  d=self.data();d['project'].update(inventoryComplete=True,environment='test',scope='fixture');d['tests']=[{'id':'TC','status':'N/A','reason':'not applicable'}];d['questions']=[{'id':'Q','status':'Pending'}];self.assertEqual(qai.readiness(d,self.run)[0],'NOT READY')
 def test_report_escapes_xss(self):
  d=self.data();d['project']['name']='<script>alert(1)</script>';qai.save(self.run/'report.json',d);path=qai.render(self.run);self.assertIn('&lt;script&gt;',path.read_text(encoding='utf-8'));self.assertNotIn('<script>alert(1)',path.read_text(encoding='utf-8'))
 def test_all_dashboard_links(self):
  self.import_('json-cases',{'cases':[{'id':'A','status':'Fail'}]});
  from html.parser import HTMLParser
  class Links(HTMLParser):
   def __init__(self):super().__init__();self.links=[]
   def handle_starttag(self,tag,attrs):self.links += [v for k,v in attrs if k in ('href','src') and v]
  for p in (self.run/'dashboard').rglob('*.html'):
   l=Links();l.feed(p.read_text(encoding='utf-8'));
   for href in l.links:self.assertTrue((p.parent/href.split('#')[0]).resolve().exists(),href)
 def test_db_readonly_assertions(self):
  p=self.root/'fixture.db';
  with closing(sqlite3.connect(p)) as c:
   c.execute('create table demo(id integer primary key)');c.execute('insert into demo values (1)');c.commit()
  plan={'authorizedTestEnvironment':True,'cases':[{'id':'DB-1','layer':'Database','database':'fixture.db','query':'SELECT count(*) FROM demo','expectedRows':[[1]]},{'id':'DB-2','layer':'Database','database':'fixture.db','query':'SELECT id FROM demo','expectedRows':[[2]]},{'id':'DB-3','layer':'Database','database':'fixture.db','query':'DELETE FROM demo','expectedRows':[]}]};self.assertEqual([x['status'] for x in data_checks.execute(self.root,self.run,plan)],['Pass','Fail','Blocked'])
  with closing(sqlite3.connect(p)) as c:self.assertEqual(c.execute('select count(*) from demo').fetchone()[0],1)
 def test_api_mutation_guard(self):
  with self.assertRaises(ValueError):data_checks.api_case('http://127.0.0.1:8000',{'method':'DELETE','path':'/x','expectedStatus':200})
 def test_api_target_guard(self):
  with self.assertRaises(ValueError):data_checks.api_case('http://127.0.0.1:8000',{'path':'https://example.com','expectedStatus':200})
 def test_api_real_loopback(self):
  class H(BaseHTTPRequestHandler):
   def do_GET(self):self.send_response(200);self.end_headers();self.wfile.write(b'{"status":"ok"}')
   def log_message(self,*a):pass
  srv=ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=srv.serve_forever,daemon=True).start();self.addCleanup(srv.server_close);self.addCleanup(srv.shutdown);base='http://127.0.0.1:'+str(srv.server_port);self.assertEqual(data_checks.api_case(base,{'path':'/health','expectedStatus':200,'expectedJson':{'status':'ok'}})[0],'Pass');self.assertEqual(data_checks.api_case(base,{'path':'/health','expectedStatus':200,'expectedJson':{'status':'bad'}})[0],'Fail')
 def test_gemini_model_validation(self):
  with self.assertRaises(ValueError):server.gemini('test','https://example.com','x')
 def test_gemini_http_mock(self):
  import io
  with patch('server.urllib.request.urlopen',return_value=io.BytesIO(b'{"candidates":[{"content":{"parts":[{"text":"explanation"}]}}]}')) as mock:
   self.assertEqual(server.gemini('fake','gemini-test','x'),'explanation');self.assertEqual(mock.call_args[0][0].get_header('X-goog-api-key'),'fake')
 def test_control_center_http_security_and_mock_ai(self):
  d=self.data();d['issues']=[{'id':'BUG-1','title':'Example','status':'Needs clarification'}];qai.save(self.run/'report.json',d);srv=server.make_server(self.root,self.run,self.run/'plan.json');threading.Thread(target=srv.serve_forever,daemon=True).start();self.addCleanup(srv.server_close);self.addCleanup(srv.shutdown);base='http://127.0.0.1:'+str(srv.server_port);opener=urllib.request.build_opener(urllib.request.ProxyHandler({}));import http.cookiejar;opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()));opener.open(srv.launch_url).close();js=opener.open(base+'/control.js').read().decode();token=json.loads(js[len('const TOKEN='):].split(';',1)[0]);
  def post(path,data,authorized=True):
   headers={'Content-Type':'application/json'}
   if authorized:headers.update({'X-QAI-Token':token,'Origin':base})
   try:
    with opener.open(urllib.request.Request(base+path,json.dumps(data).encode(),headers)) as f:return f.code,json.load(f)
   except urllib.error.HTTPError as e:return e.code,json.load(e)
  self.assertEqual(post('/api/connect',{},False)[0],403)
  with patch('server.gemini',return_value='mock AI answer') as model:
   self.assertEqual(post('/api/connect',{'key':'fake','model':'gemini-test'})[0],200);self.assertEqual(post('/api/analyze',{'id':'BUG-1','text':'x','consent':False})[0],400);self.assertEqual(post('/api/analyze',{'id':'BUG-1','text':'x','consent':True})[0],200);self.assertEqual(model.call_count,2)
  self.assertEqual(self.data()['issues'][0]['aiAnalysis'],'mock AI answer');self.assertNotIn('fake',(self.run/'report.json').read_text(encoding='utf-8'))
 def test_installer_preserves_edits(self):
  command=[sys.executable,str(BASE/'install.py'),'--project',str(self.root),'--no-deps'];subprocess.run(command,check=True,capture_output=True);p=self.root/'.claude/skills/qa-orchestrator/SKILL.md';p.write_text('my edited skill');r=subprocess.run(command+['--update'],capture_output=True);self.assertNotEqual(r.returncode,0);self.assertEqual(p.read_text(encoding='utf-8'),'my edited skill');subprocess.run(command+['--uninstall'],check=True,capture_output=True);self.assertEqual(p.read_text(encoding='utf-8'),'my edited skill');self.assertTrue(self.run.exists())
 def test_mcp_snippets(self):
  subprocess.run([sys.executable,str(BASE/'install.py'),'--project',str(self.root),'--no-deps'],check=True,capture_output=True);data=qai.load(self.root/'.qa-intelligence/mcp-config.example.json');self.assertIn('qai',data['mcpServers']);self.assertFalse((self.root/'.cursor/mcp.json').exists())

class Acceptance(Case):
 def test_handoff_snapshot(self):
  import handoff
  file=handoff.create(self.run,'claude','cursor','summary','run tests');d=qai.load(file);self.assertEqual(d['from'],'claude');self.assertEqual(d['to'],'cursor');self.assertIn('reportHash',d);qai.render(self.run);self.assertIn(d['id'],(self.run/'dashboard/pages/agent-handoffs.html').read_text(encoding='utf-8'))
 def test_advanced_install_requires_approval(self):
  import bootstrap_tools
  with self.assertRaises(ValueError):bootstrap_tools.install(self.root,'full',False)
 def test_trace_requires_synthetic_data(self):
  (self.root/'fixture.html').write_text('<p>Hi</p>')
  with self.assertRaises(ValueError):qai.run_tests(self.root,self.run,{'authorizedTestEnvironment':True,'fixtureHtml':'fixture.html','captureTrace':True,'cases':[{'id':'TC','steps':[{'action':'visible','selector':'p'}]}]})
 def test_browser_trace_and_controls(self):
  if os.getenv('QAI_SKIP_BROWSER'):self.skipTest('Browser explicitly skipped')
  (self.root/'fixture.html').write_text('<label><input type="checkbox">Agree</label><button>Save</button>')
  result=qai.run_tests(self.root,self.run,{'authorizedTestEnvironment':True,'fixtureHtml':'fixture.html','syntheticDataOnly':True,'captureTrace':True,'captureScreenshots':True,'cases':[{'id':'TC','viewport':{'width':375,'height':667},'steps':[{'action':'check','selector':'input'},{'action':'checked','selector':'input'},{'action':'enabled','selector':'button'}]}]});self.assertEqual(result[0]['status'],'Pass');self.assertTrue(any(e['kind']=='Trace' for e in self.data()['evidence']))
 def test_dashboard_browser_filter(self):
  if os.getenv('QAI_SKIP_BROWSER'):self.skipTest('Browser explicitly skipped')
  from playwright.sync_api import sync_playwright,expect
  self.import_('json-cases',{'cases':[{'id':'alpha','status':'Fail'},{'id':'beta','status':'Pass'}]});pagefile=self.run/'dashboard/pages/test-cases.html';js=(self.run/'dashboard/assets/app.js').read_text(encoding='utf-8')
  with sync_playwright() as pw:
   opts={'headless':True};exe=os.getenv('QAI_BROWSER_EXECUTABLE');
   if exe:opts['executable_path']=exe
   browser=pw.chromium.launch(**opts);page=browser.new_page();page.set_content(pagefile.read_text(encoding='utf-8').replace('Content-Security-Policy','X-Test-Policy'));page.add_script_tag(content=js);page.locator('#search').fill('alpha');expect(page.locator('[data-record]:visible')).to_have_count(1);expect(page.locator('[data-record]:visible')).to_contain_text('alpha');browser.close()
 def test_fix_requires_every_linked_test_pass(self):
  d=self.data();p=self.run/'evidence/a.txt';p.parent.mkdir();p.write_text('proof');ev=qai.add_evidence(d,self.run,p,'proof','Execution');a={'status':'Fail','build':'old','evidenceIds':[ev]};b={'status':'Pass','build':'new','evidenceIds':[ev]};d['tests']=[{'id':'A','status':'Pass','actual':'pass','evidenceIds':[ev],'attempts':[a,b]},{'id':'B','status':'Fail','actual':'fail','evidenceIds':[ev],'attempts':[a]}];d['issues']=[{'id':'BUG-X','classification':'Defect','status':'Fixed verified','beforeBuild':'old','afterBuild':'new','retestIds':['A'],'testIds':['A','B'],'regressionReason':'fixture','appliedFix':'x','changedFiles':['x.py']}];self.assertIn('BUG-X: fix verification rejected',qai.validate(d,self.run))

# Acceptance only inherits setup helpers, not Case tests (avoid double-counting).
for name in list(Case.__dict__):
 if name.startswith('test_'):setattr(Acceptance,name,None)
if __name__=='__main__':unittest.main()
