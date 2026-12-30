"""Regression tests for readiness hardening fixes."""
import http.cookiejar
import json
import os
import subprocess
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path
from unittest.mock import Mock, patch

BASE = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(BASE / 'kit/scripts'), str(BASE)]

import ai_batch
import install
import qai
import server


class HardeningTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()

    def test_build_id_tracks_auth_source_code_but_skips_secret_configs(self):
        (self.root / 'src').mkdir()
        reset_file = self.root / 'src' / 'passwordReset.ts'
        creds_file = self.root / 'src' / 'credentialsController.js'
        reset_file.write_text('export const reset = () => 1;\n', encoding='utf-8')
        creds_file.write_text('export const login = () => true;\n', encoding='utf-8')
        (self.root / 'secrets.json').write_text('{"k":"v"}', encoding='utf-8')
        (self.root / 'credentials.yaml').write_text('a: b\n', encoding='utf-8')
        (self.root / 'password.txt').write_text('nope\n', encoding='utf-8')
        (self.root / '.env').write_text('KEY=1\n', encoding='utf-8')
        (self.root / '.env.local').write_text('KEY=2\n', encoding='utf-8')
        (self.root / 'server.key').write_text('private\n', encoding='utf-8')

        discovered = {p.relative_to(self.root).as_posix() for p in qai.source_files(self.root)}
        self.assertIn('src/passwordReset.ts', discovered)
        self.assertIn('src/credentialsController.js', discovered)
        for excluded in ('secrets.json', 'credentials.yaml', 'password.txt', '.env', '.env.local', 'server.key'):
            self.assertNotIn(excluded, discovered)

        before = qai.build_id(self.root)
        reset_file.write_text('export const reset = () => 2;\n', encoding='utf-8')
        after_code_edit = qai.build_id(self.root)
        self.assertNotEqual(before, after_code_edit)

        (self.root / 'secrets.json').write_text('{"k":"changed"}', encoding='utf-8')
        self.assertEqual(after_code_edit, qai.build_id(self.root))

    def test_runtime_secret_scope_redacts_exact_values(self):
        secret = 'MyUntypicalRuntimeValue987'
        with qai.secret_scope(secret):
            cleaned = qai.clean(f'echoed back: {secret}')
            self.assertNotIn(secret, cleaned)
            self.assertIn('[REDACTED]', cleaned)
        self.assertIn(secret, qai.clean(f'echoed back: {secret}'))

    def test_batch_failure_records_sanitized_reason_without_leaking_key(self):
        run = qai.new_run(self.root)
        report = qai.load(run / 'report.json')
        report['issues'] = [
            {'id': 'BUG-1', 'title': 'A', 'status': 'Needs clarification'},
            {'id': 'BUG-2', 'title': 'B', 'status': 'Needs clarification'},
        ]
        qai.save(run / 'report.json', report)
        review = ai_batch.preview(run, 'gemini-2.5-flash')
        fake_key = 'MY-SECRET-GEMINI-KEY-1234'

        def failing_provider(key, model, prompt):
            raise RuntimeError(f'HTTP 429 quota exceeded while using {key}')

        result = ai_batch.analyze(
            run, fake_key, 'gemini-2.5-flash', review['reviewSha256'],
            consent=True, max_calls=5, provider=failing_provider,
        )
        self.assertEqual((result['failed'], result['pending']), (1, 1))
        self.assertIsNotNone(result['lastError'])
        self.assertEqual(result['lastError']['type'], 'RuntimeError')
        self.assertIn('429', result['lastError']['message'])
        self.assertNotIn(fake_key, result['lastError']['message'])

        saved_text = (run / 'report.json').read_text(encoding='utf-8')
        self.assertNotIn(fake_key, saved_text)
        saved_issue = qai.load(run / 'report.json')['issues'][0]
        self.assertIn('RuntimeError', saved_issue['aiStatus'])
        self.assertEqual(saved_issue['aiError']['type'], 'RuntimeError')

    def test_unified_session_cap_applies_to_batch_analyze(self):
        run = qai.new_run(self.root)
        report = qai.load(run / 'report.json')
        report['issues'] = [
            {'id': 'BUG-1', 'title': 'One', 'status': 'Needs clarification'},
            {'id': 'BUG-2', 'title': 'Two', 'status': 'Needs clarification'},
        ]
        qai.save(run / 'report.json', report)

        with patch.dict(os.environ, {'QAI_SESSION_AI_LIMIT': '2'}):
            srv = server.make_server(self.root, run, run / 'plan.json')
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        self.addCleanup(srv.server_close)
        self.addCleanup(srv.shutdown)

        base = f'http://127.0.0.1:{srv.server_port}'
        opener = urllib.request.build_opener(
            urllib.request.ProxyHandler({}),
            urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()),
        )
        opener.open(srv.launch_url).close()
        js = opener.open(base + '/control.js').read().decode()
        token = json.loads(js[len('const TOKEN='):].split(';', 1)[0])

        def post(path, payload):
            req = urllib.request.Request(
                base + path,
                json.dumps(payload).encode(),
                {'Content-Type': 'application/json', 'X-QAI-Token': token, 'Origin': base},
            )
            try:
                with opener.open(req) as resp:
                    return resp.code, json.load(resp)
            except urllib.error.HTTPError as exc:
                return exc.code, json.load(exc)

        with (
            patch('server.gemini', return_value='OK'),
            patch('server.gemini_details', return_value={'text': 'analysis', 'usage': {'promptTokenCount': 5, 'candidatesTokenCount': 5}}),
        ):
            code, _ = post('/api/connect', {'key': 'fake-key', 'model': 'gemini-2.5-flash'})
            self.assertEqual(code, 200)
            preview = json.loads(opener.open(base + '/api/batch-preview').read().decode())
            # Session limit is 2 and /api/connect consumed 1, so only 1 of the 2 findings may run.
            code, batch = post('/api/batch-analyze', {
                'reviewSha256': preview['reviewSha256'],
                'consent': True,
                'maxCalls': 10,
            })
            self.assertEqual(code, 200)
            self.assertEqual((batch['analyzed'], batch['pending']), (1, 1))
            self.assertEqual((batch['sessionCalls'], batch['sessionLimit']), (2, 2))
            # Subsequent request must be rejected by the unified session cap.
            code, err = post('/api/analyze', {'id': 'BUG-2', 'text': 'hello', 'consent': True})
            self.assertEqual(code, 400)
            self.assertIn('limit reached', err['error'])

    def test_qai_run_cli_exit_code_reflects_test_outcome(self):
        if os.getenv('QAI_SKIP_BROWSER'):
            self.skipTest('Browser explicitly skipped')
        fixture = self.root / 'fixture.html'
        fixture.write_text('<p id="msg">actual</p>', encoding='utf-8')
        run = qai.new_run(self.root)
        fail_plan = self.root / 'fail.json'
        qai.save(fail_plan, {
            'fixtureHtml': 'fixture.html',
            'authorizedTestEnvironment': True,
            'cases': [{'id': 'TC-FAIL', 'steps': [{'action': 'text', 'selector': '#msg', 'value': 'expected'}]}],
        })
        proc_fail = subprocess.run(
            [sys.executable, str(BASE / 'kit/scripts/qai.py'), '--project', str(self.root), 'run', str(run), '--plan', str(fail_plan)],
            capture_output=True, text=True,
        )
        self.assertEqual(proc_fail.returncode, 1)
        self.assertEqual(json.loads(proc_fail.stdout)[0]['status'], 'Fail')

        pass_plan = self.root / 'pass.json'
        qai.save(pass_plan, {
            'fixtureHtml': 'fixture.html',
            'authorizedTestEnvironment': True,
            'cases': [{'id': 'TC-PASS', 'steps': [{'action': 'text', 'selector': '#msg', 'value': 'actual'}]}],
        })
        proc_pass = subprocess.run(
            [sys.executable, str(BASE / 'kit/scripts/qai.py'), '--project', str(self.root), 'run', str(run), '--plan', str(pass_plan)],
            capture_output=True, text=True,
        )
        self.assertEqual(proc_pass.returncode, 0)
        self.assertEqual(json.loads(proc_pass.stdout)[0]['status'], 'Pass')

    def test_installer_selective_targets_and_validation(self):
        cmd = [sys.executable, str(BASE / 'install.py'), '--project', str(self.root), '--no-deps']
        proc = subprocess.run(cmd + ['--targets', 'claude,cursor'], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertTrue((self.root / '.claude/skills/qa-orchestrator/SKILL.md').is_file())
        self.assertTrue((self.root / '.cursor/skills/qa-orchestrator/SKILL.md').is_file())
        self.assertFalse((self.root / '.agents/skills/qa-orchestrator/SKILL.md').exists())
        self.assertFalse((self.root / '.agent/skills/qa-orchestrator/SKILL.md').exists())

        installed = qai.load(self.root / '.qa-intelligence/installed.json')
        self.assertEqual(installed['targets'], ['claude', 'cursor'])

        # --update without --targets preserves the saved selection.
        proc_upd = subprocess.run(cmd + ['--update'], capture_output=True, text=True)
        self.assertEqual(proc_upd.returncode, 0, proc_upd.stderr)
        self.assertFalse((self.root / '.agents/skills/qa-orchestrator/SKILL.md').exists())

        bad = subprocess.run(cmd + ['--targets', 'invalid-editor'], capture_output=True, text=True)
        self.assertEqual(bad.returncode, 2)
        self.assertIn('Unknown target', bad.stderr)

    def test_gemini_details_handles_timeout_and_url_error(self):
        with patch('server.urllib.request.urlopen', side_effect=TimeoutError('timed out')):
            with self.assertRaises(RuntimeError) as exc:
                server.gemini_details('secret-key', 'gemini-2.5-flash', 'hi')
            self.assertIn('timed out', str(exc.exception))
            self.assertNotIn('secret-key', str(exc.exception))

        with patch('server.urllib.request.urlopen', side_effect=urllib.error.URLError('dns failed')):
            with self.assertRaises(RuntimeError) as exc:
                server.gemini_details('secret-key', 'gemini-2.5-flash', 'hi')
            self.assertIn('network error', str(exc.exception))
            self.assertNotIn('secret-key', str(exc.exception))

    def test_safety_guard_blocks_unsafe_plan_and_passes_safe_plan(self):
        import safety_guard
        run = qai.new_run(self.root)
        unsafe = run / 'plan.json'
        qai.save(unsafe, {
            'baseUrl': 'https://prod.example.com',
            'captureTrace': True,
            'cases': [{'id': 'TC-1', 'steps': [{'action': 'fill', 'selector': '#k', 'env': 'GEMINI_API_KEY'}, {'action': 'visible', 'selector': '#k'}]}],
        })
        res_bad = safety_guard.check_project(self.root, run)
        self.assertEqual(res_bad['status'], 'BLOCKED')
        self.assertGreaterEqual(len(res_bad['blockers']), 3)

        qai.save(unsafe, {
            'baseUrl': 'http://127.0.0.1:3000',
            'captureTrace': False,
            'cases': [{'id': 'TC-1', 'steps': [{'action': 'fill', 'selector': '#k', 'env': 'QAI_TEST_USER'}, {'action': 'visible', 'selector': '#k'}]}],
        })
        res_ok = safety_guard.check_project(self.root, run)
        self.assertEqual(res_ok['status'], 'PASS')
        self.assertEqual(res_ok['blockers'], [])


if __name__ == '__main__':
    unittest.main()
