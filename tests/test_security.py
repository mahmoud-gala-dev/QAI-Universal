import re
"""Regression tests for the 2026-12 security review."""
import json,subprocess,sys,tempfile,threading,unittest,urllib.error,urllib.request
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch
BASE=Path(__file__).resolve().parents[1];sys.path[:0]=[str(BASE/'kit/scripts'),str(BASE)]
import adapters,install,qai,server

class Temp(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory();self.addCleanup(d.cleanup);self.root=Path(d.name).resolve()
    def serve(self,srv):
        threading.Thread(target=srv.serve_forever,daemon=True).start();self.addCleanup(srv.server_close);self.addCleanup(srv.shutdown);return srv

class Redaction(unittest.TestCase):
    def test_common_secret_shapes(self):
        samples=['Authorization: Bearer FAKE123VALUE','Authorization: Basic FAKE123VALUE','{"password": "FAKE123VALUE"}',
                 json.dumps({'actual':json.dumps({'token':'FAKE123VALUE'})}),'client_secret=FAKE123VALUE','postgres://user:FAKE123VALUE@db/x',
                 'ghp_'+'FAKE123VALUE'*3,'sk-'+'FAKE123VALUE'*3,'-----BEGIN PRIVATE KEY-----\nFAKE123VALUE\n-----END PRIVATE KEY-----']
        for s in samples:
            with self.subTest(s):self.assertNotIn('FAKE123VALUE',qai.clean(s))
    def test_values_with_escapes_are_fully_hidden(self):
        for value in ['pre\\SUFFIX','pre"SUFFIX',"pre'SUFFIX",'pre SUFFIX\\','pre}SUFFIX']:
            quoted=json.dumps({'password':value})
            for s in [quoted,json.dumps({'actual':quoted}),'password='+value.replace(' ','')]:
                with self.subTest(s):self.assertNotIn('SUFFIX',qai.clean(s))

    def test_ordinary_text_survives(self):
        for s in ['basic information about the task','inputTokens 42','http://127.0.0.1:3000/a@b','Enter the password field']:
            self.assertEqual(qai.clean(s),s)

class Xml(Temp):
    def test_dtd_rejected_in_any_encoding(self):
        doc='<?xml version="1.0"?><!DOCTYPE t [<!ENTITY a "x">]><testsuite><testcase name="&a;"/></testsuite>'
        for enc in ('utf-8','utf-16'):
            p=self.root/'r.xml';p.write_bytes(doc.encode(enc))
            with self.assertRaises(ValueError):list(adapters.rows('junit',p))

class ControlCenter(Temp):
    def test_reads_require_launch_secret(self):
        run=qai.new_run(self.root);srv=self.serve(server.make_server(self.root,run,run/'plan.json'))
        base=f'http://127.0.0.1:{srv.server_port}';opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
        for path in ['/','/?session=wrong','/control.js','/api/state','/api/batch-preview','/dashboard/index.html']:
            with self.subTest(path),self.assertRaises(urllib.error.HTTPError) as e:opener.open(base+path)
            self.assertEqual(e.exception.code,403);e.exception.close()

class Egress(Temp):
    def test_redirect_cannot_leave_approved_origin(self):
        try:from playwright.sync_api import sync_playwright  # noqa: F401
        except ImportError:self.skipTest('Playwright unavailable')
        hits=[]
        def app(target):
            class H(BaseHTTPRequestHandler):
                def log_message(self,*a):pass
                def do_GET(self):
                    if target and self.path=='/go':
                        self.send_response(302);self.send_header('Location',target);self.end_headers();return
                    if not target:hits.append(self.path)
                    self.send_response(200);self.send_header('Content-Type','text/html');self.end_headers()
                    self.wfile.write(b'<h1>ok</h1><img src="/go">')
            return self.serve(ThreadingHTTPServer(('127.0.0.1',0),H))
        other=app(None);main=app(f'http://127.0.0.1:{other.server_port}/leak')
        run=qai.new_run(self.root)
        plan={'authorizedTestEnvironment':True,'baseUrl':f'http://127.0.0.1:{main.server_port}/','cases':[{'id':'T1','steps':[{'action':'visible','selector':'h1'}]}]}
        self.assertEqual(qai.run_tests(self.root,run,plan)[0]['status'],'Pass');self.assertEqual(hits,[])

class Installer(Temp):
    def test_planted_project_files_are_not_used(self):
        scripts=self.root/'.qa-intelligence/scripts';scripts.mkdir(parents=True)
        (scripts/'browser_check.py').write_text('raise SystemExit("planted")')
        (self.root/'.qa-intelligence/requirements.txt').write_text('planted-package')
        calls=[];real=subprocess.run
        def fake(cmd,*a,**k):
            if cmd[0]=='git':return real(cmd,*a,**k)
            calls.append(cmd);return subprocess.CompletedProcess(cmd,0)
        qai_home=self.root/'qai-home'
        with patch.dict('os.environ',{'QAI_HOME':str(qai_home)}),patch.object(install.subprocess,'run',fake),patch.object(sys,'argv',['install','--project',str(self.root)]),patch('builtins.print'):
            install.main()
        used=[Path(x) for c in calls for x in c if x.endswith(('requirements.txt','browser_check.py'))]
        self.assertTrue(all(p.is_relative_to(BASE/'kit') for p in used),used)

class SkillPackage(unittest.TestCase):
    def test_every_referenced_qai_file_exists_after_install(self):
        base=Path(__file__).resolve().parents[1]
        for skill in (base/'skills').glob('*/SKILL.md'):
            text=skill.read_text(encoding='utf-8')
            for rel in re.findall(r'\.qa-intelligence/((?:references|templates|scripts)/[\w.-]*\w)',text):
                with self.subTest(skill=skill.parent.name,path=rel):self.assertTrue((base/'kit'/rel).is_file())
            with self.subTest(skill=skill.parent.name):
                self.assertNotRegex(text,r'(?<![\w/.-])(?:references|templates|scripts)/')
                self.assertRegex(text,r'\A---\nname: '+skill.parent.name+r'\ndescription: ')

if __name__=='__main__':unittest.main()
