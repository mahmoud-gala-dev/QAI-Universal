import os, sys, tempfile, threading, unittest, json, subprocess
from pathlib import Path
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from functools import partial
PACKAGE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(PACKAGE/'kit/scripts'))
import qai
class Tests(unittest.TestCase):
 def test_install_and_report(self):
  with tempfile.TemporaryDirectory() as tmp:
   root=Path(tmp); subprocess.run([sys.executable,str(PACKAGE/'install.py'),'--project',tmp,'--no-deps'],check=True,capture_output=True)
   for loc in ('.claude/skills','.agents/skills','.agent/skills','.cursor/skills'):
    self.assertTrue((root/loc/'qa-orchestrator/SKILL.md').is_file())
   r=qai.new_run(root); p=qai.render(r); self.assertTrue(p.is_file());self.assertEqual(len(list((r/'dashboard/pages').glob('*.html'))),len(qai.PAGES));self.assertEqual(qai.readiness(qai.load(r/'report.json'),r)[0],'NOT READY')
 def test_unsafe_evidence_and_claim(self):
  with tempfile.TemporaryDirectory() as tmp:
   r=qai.new_run(Path(tmp)); data=qai.load(r/'report.json'); data['tests']=[dict(id='TC-X',status='Pass',actual='claimed',evidenceIds=[],attempts=[])];data['issues']=[dict(id='BUG-X',status='Fixed verified')]; self.assertGreaterEqual(len(qai.validate(data,r)),2);self.assertIsNone(qai.safe_evidence(r,'evidence/../report.json'))
 def test_real_browser_fail_then_pass(self):
  if os.getenv('QAI_SKIP_BROWSER'): self.skipTest('Browser explicitly skipped')
  with tempfile.TemporaryDirectory() as tmp:
   root=Path(tmp); p=root/'index.html';p.write_text('<button onclick="document.querySelector(\'#result\').textContent=\'Wrong\'">Save</button><p id="result">Idle</p>',encoding='utf-8'); server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=tmp));threading.Thread(target=server.serve_forever,daemon=True).start()
   try:
    run=qai.new_run(root); data=qai.load(run/'report.json');data['requirements']=[dict(id='REQ-001',module='Demo',title='Save displays Saved',source='Synthetic fixture specification',authority='Approved requirement',required=True)];qai.save(run/'report.json',data)
    plan=dict(fixtureHtml='index.html',authorizedTestEnvironment=True,captureScreenshots=True,cases=[dict(id='TC-001',title='Save result',module='Demo',requirementIds=['REQ-001'],steps=[dict(action='click',selector='button'),dict(action='text',selector='#result',value='Saved')])]);self.assertEqual(qai.run_tests(root,run,plan)[0]['status'],'Fail');before=qai.load(run/'report.json');self.assertTrue(any(e['kind']=='Annotated screenshot' for e in before['evidence']));p.write_text('<button onclick="document.querySelector(\'#result\').textContent=\'Saved\'">Save</button><p id="result">Idle</p>',encoding='utf-8');self.assertEqual(qai.run_tests(root,run,plan)[0]['status'],'Pass');after=qai.load(run/'report.json');self.assertEqual([a['status'] for a in after['tests'][0]['attempts']],['Fail','Pass']);self.assertNotEqual(after['tests'][0]['attempts'][0]['build'],after['tests'][0]['attempts'][1]['build']);self.assertNotEqual(after['issues'][0]['status'],'Fixed verified');i=after['issues'][0];i.update(classification='Defect',severity='Medium',status='Fixed verified',appliedFix='Corrected result text in fixture',changedFiles=['index.html'],regressionReason='Synthetic single-action fixture; no dependent paths');self.assertEqual(qai.validate(after,run),[]);qai.save(run/'report.json',after);qai.render(run)
   finally:server.shutdown();server.server_close()
 def test_external_target_denied(self):
  with tempfile.TemporaryDirectory() as tmp:
   root=Path(tmp);r=qai.new_run(root)
   with self.assertRaises(ValueError):qai.run_tests(root,r,{'baseUrl':'https://example.com','authorizedTestEnvironment':True,'cases':[]})
if __name__=='__main__':unittest.main()
