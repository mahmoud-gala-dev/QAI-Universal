import json,subprocess,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import Mock
BASE=Path(__file__).resolve().parents[1];sys.path.insert(0,str(BASE/'kit/scripts'));sys.path.insert(0,str(BASE))
import qai,case_catalog,ai_batch,git_local
class V04(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name);self.run=qai.new_run(self.root)
 def test_case_catalog_tsv_no_fake_pass_and_repeat(self):
  p=self.root/'CASES.tsv';p.write_text('ID\tTitle\tExpected Result\tStatus\nTC-1\tCreate asset\tSaved\tPass\n',encoding='utf-8');a=case_catalog.import_cases(self.run,p);self.assertEqual(a['imported'],1);t=qai.load(self.run/'report.json')['tests'][0];self.assertEqual(t['status'],'Not run');self.assertEqual(t['expected'],'Saved');self.assertEqual(case_catalog.import_cases(self.run,p)['unchanged'],['TC-1']);p.write_text('ID\tTitle\tExpected Result\nTC-1\tCreate asset\tDeleted\n',encoding='utf-8');self.assertEqual(case_catalog.import_cases(self.run,p)['conflicts'],['TC-1']);self.assertEqual(qai.load(self.run/'report.json')['tests'][0]['expected'],'Saved')
 def test_case_catalog_json(self):
  p=self.root/'cases.json';qai.save(p,{'cases':[{'id':'TC-2','title':'Login','expected':'Access denied','requirementIds':['REQ-X'],'steps':['Open','Submit']}]});case_catalog.import_cases(self.run,p);t=qai.load(self.run/'report.json')['tests'][0];self.assertEqual(t['unmappedRequirementIds'],['REQ-X']);self.assertEqual(t['steps'],['Open','Submit'])
 def test_local_ignore_keeps_openspec_and_project(self):
  subprocess.run(['git','init',str(self.root)],check=True,capture_output=True);g=self.root/'.gitignore';g.write_text('existing.txt\n');p=git_local.local_exclusions(self.root,{'.claude/skills/qa-regression/SKILL.md':'x','START-QA.cmd':'x'});self.assertEqual(p['state'],'Protected');self.assertFalse(p['openspecIgnoredByExistingPolicy']);self.assertEqual(g.read_text(),'existing.txt\n');self.assertNotEqual(git_local.git(self.root,'check-ignore','-q','--no-index','--','openspec/changes/test/proposal.md').returncode,0);self.assertNotEqual(git_local.git(self.root,'check-ignore','-q','--no-index','--','.claude/skills/other/SKILL.md').returncode,0)
 def test_tracked_files_warning(self):
  subprocess.run(['git','init',str(self.root)],check=True,capture_output=True);p=self.root/'START-QA.cmd';p.write_text('old');git_local.git(self.root,'add','START-QA.cmd');r=git_local.local_exclusions(self.root,{'START-QA.cmd':'x'});self.assertIn('START-QA.cmd',r['tracked']);self.assertEqual(r['state'],'Needs review')
 def test_batch_consent_budget_and_cache(self):
  d=qai.load(self.run/'report.json');d['issues']=[{'id':'BUG-1','title':'A','status':'Needs clarification'},{'id':'BUG-2','title':'B','status':'Needs clarification'}];qai.save(self.run/'report.json',d);h=ai_batch.preview(self.run,'model')['reviewSha256'];mock=Mock(return_value={'text':'analysis','usage':{'promptTokenCount':10,'candidatesTokenCount':5}})
  with self.assertRaises(ValueError):ai_batch.analyze(self.run,'secret','model',h,provider=mock)
  self.assertEqual(mock.call_count,0);r=ai_batch.analyze(self.run,'secret','model',h,consent=True,max_calls=1,provider=mock);self.assertEqual((r['analyzed'],r['pending']),(1,1));r=ai_batch.analyze(self.run,'secret','model',h,consent=True,max_calls=2,provider=mock);self.assertEqual((r['analyzed'],r['cached']),(1,1));self.assertEqual(r['usage']['inputTokens'],20)
 def test_dashboard_material_pages(self):
  p=qai.render(self.run);s=p.read_text(encoding='utf-8');self.assertIn('chartgrid',s);self.assertIn('langToggle',s);self.assertIn('themeToggle',s);self.assertTrue((p.parent/'pages/openspec.html').is_file());self.assertTrue((p.parent/'pages/resources.html').is_file())
