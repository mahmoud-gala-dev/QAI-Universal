import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'kit/scripts'))
import case_catalog
import predictive
import qai


class PredictiveTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.run = qai.new_run(self.root)

    def test_bilingual_reorder_and_conflict(self):
        src = self.root / 'cases.tsv'
        src.write_text('المعرف\tالعنوان\tالمتطلبات\nA\tحفظ\tR1،R2\nB\tفتح\tR3\n', encoding='utf-8-sig')
        self.assertEqual(case_catalog.import_cases(self.run, src)['imported'], 2)
        other = self.root / 'new.csv'
        other.write_text('ID,Title,Requirements\nB,فتح,R3\nA,حفظ,R2;R1\n', encoding='utf-8')
        self.assertEqual(case_catalog.import_cases(self.run, other)['unchanged'], ['B', 'A'])
        other.write_text('ID,Title\nA,Delete\n')
        self.assertEqual(case_catalog.import_cases(self.run, other)['conflicts'], ['A'])
        self.assertEqual(predictive.recommend(self.run)['unmappedRequirements'], ['R1', 'R2', 'R3'])

    def test_legacy_import_preserves_attempts(self):
        src = self.root / 'old.csv'
        src.write_text('ID,Title\nA,Save\n')
        case_catalog.import_cases(self.run, src)
        p = self.run / 'report.json'
        data = qai.load(p)
        t = data['tests'][0]
        del t['catalogFingerprint']
        t['catalogFingerprint'] = case_catalog.digest(t)
        t['attempts'] = [{'status': 'Blocked'}]
        qai.save(p, data)
        src = src.rename(self.root / 'new.csv')
        self.assertEqual(case_catalog.import_cases(self.run, src)['unchanged'], ['A'])
        self.assertEqual(qai.load(p)['tests'][0]['attempts'], t['attempts'])

    def history(self):
        p = self.run / 'report.json'
        data = qai.load(p)
        data['createdAt'] = '2020-01-01T00:00:00+00:00'
        self.ev = self.run / 'evidence' / 'result.txt'
        self.ev.parent.mkdir(exist_ok=True)
        self.ev.write_text('failure')
        qai.add_evidence(data, self.run, self.ev, 'Result', 'Log')
        ids = [data['evidence'][0]['id']]
        data['requirements'] = [dict(id='R1')]
        data['tests'] = [dict(id='A', status='Fail', requirementIds=['R1'], actual='Mismatch',
            evidenceIds=ids, attempts=[dict(status='Fail', build='b1', evidenceIds=ids)])]
        data['issues'] = [dict(id='BUG1', classification='Defect', testIds=['A'], evidenceIds=ids)]
        qai.save(p, data)
        return qai.new_run(self.root)

    def test_review_is_read_only_and_links_requirements(self):
        current = self.history()
        p = current / 'report.json'
        data = qai.load(p)
        data['requirements'] = [dict(id=r, authority='Approved requirement') for r in ('R1','R2')]
        data['tests'] = [dict(id='B', requirementIds=['R1'], status='Not run')]
        qai.save(p, data)
        subprocess.run([sys.executable, predictive.__file__, str(current)], check=True, capture_output=True)
        result = qai.load(current / 'regression-review.json')
        self.assertEqual(result['suggestions'][0]['reviewTestIds'], ['B'])
        self.assertEqual(result['uncoveredRequirements'], ['R2'])
        self.assertEqual(qai.load(p), data)

    def test_reject_damaged_evidence(self):
        current = self.history()
        self.ev.write_text('changed')
        result = predictive.recommend(current)
        self.assertEqual(result['suggestions'], [])
        self.assertEqual(result['skippedRuns'], [self.run.name])

    def test_ignore_candidates_and_other_projects(self):
        current = self.history()
        p = self.run / 'report.json'
        data = qai.load(p)
        data['issues'][0]['classification'] = 'Defect candidate'
        qai.save(p, data)
        self.assertFalse(predictive.recommend(current)['suggestions'])
        data['issues'][0]['classification'] = 'Defect'
        data['project']['repository'] = 'unrelated'
        qai.save(p, data)
        self.assertFalse(predictive.recommend(current)['suggestions'])

    def test_install_specialists(self):
        subprocess.run([sys.executable, str(ROOT / 'install.py'), '--project', str(self.root),
                        '--no-deps'], check=True, capture_output=True)
        for host in ('.agents', '.agent', '.cursor', '.claude'):
            folder = self.root / host / 'skills'
            for src in (ROOT / 'skills').glob('*/SKILL.md'):
                self.assertEqual(src.read_bytes(), (folder / src.parent.name / src.name).read_bytes())
        self.assertTrue((self.root / '.qa-intelligence/scripts/predictive.py').exists())
