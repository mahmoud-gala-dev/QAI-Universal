"""Explicit real environment acceptance; never substitute mocks for live checks.

Run using installed QAI Python on a machine with browser binaries, MCP, OpenSpec CLI,
and optionally GEMINI_API_KEY + QAI_GEMINI_MODEL for the live cloud smoke test.
"""
import asyncio
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE / 'kit/scripts'))


class External(unittest.TestCase):
    def test_live_browser_http(self):
        from playwright.sync_api import sync_playwright, expect

        class H(BaseHTTPRequestHandler):
            def do_GET(self):
                self.send_response(200)
                self.send_header('Content-Type', 'text/html')
                self.end_headers()
                self.wfile.write(b'<button onclick="this.textContent=\'OK\'">Save</button>')

            def log_message(self, *args):
                pass

        srv = ThreadingHTTPServer(('127.0.0.1', 0), H)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        self.addCleanup(srv.server_close)
        self.addCleanup(srv.shutdown)
        with sync_playwright() as pw:
            opts = {}
            exe = os.getenv('QAI_BROWSER_EXECUTABLE')
            if exe:
                opts['executable_path'] = exe
            browser = pw.chromium.launch(**opts)
            page = browser.new_page()
            page.goto(f'http://127.0.0.1:{srv.server_port}', timeout=10000)
            page.get_by_role('button').click()
            expect(page.get_by_role('button')).to_have_text('OK')
            browser.close()

    def test_mcp_protocol(self):
        try:
            from mcp import ClientSession, StdioServerParameters
            from mcp.client.stdio import stdio_client
        except ImportError:
            self.skipTest('mcp SDK not installed in this Python interpreter')

        async def check(root):
            subprocess.run([sys.executable, str(BASE / 'install.py'), '--project', root, '--no-deps'], check=True, capture_output=True)
            script = Path(root) / '.qa-intelligence/scripts/mcp_server.py'
            params = StdioServerParameters(command=sys.executable, args=[str(script)], cwd=root)
            async with stdio_client(params) as (read, write):
                async with ClientSession(read, write) as session:
                    await session.initialize()
                    tools = await session.list_tools()
                    self.assertIn('qai_new_run', [x.name for x in tools.tools])
                    result = await session.call_tool('qai_new_run', {})
                    self.assertFalse(result.isError)

        with tempfile.TemporaryDirectory() as tmp:
            asyncio.run(check(tmp))

    def test_four_editor_skill_discovery_layout(self):
        """Install into all 4 editor conventions and verify every SKILL.md is valid and discoverable."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            env = dict(os.environ, QAI_HOME=str(root / 'qai-home'))
            subprocess.run(
                [sys.executable, str(BASE / 'install.py'), '--project', str(root), '--no-deps', '--targets', 'all'],
                check=True, capture_output=True, env=env,
            )
            expected_count = len(list((BASE / 'skills').glob('*/SKILL.md')))
            self.assertEqual(expected_count, 46)
            for rel_dir in ('.claude/skills', '.agents/skills', '.agent/skills', '.cursor/skills'):
                found = sorted((root / rel_dir).glob('*/SKILL.md'))
                self.assertEqual(len(found), expected_count, rel_dir)
                names = set()
                for skill_file in found:
                    text = skill_file.read_text(encoding='utf-8')
                    m_name = re.search(r'^name:\s*(.+?)\s*$', text, re.M)
                    m_desc = re.search(r'^description:\s*"?(.*?)"?\s*$', text, re.M)
                    self.assertIsNotNone(m_name, str(skill_file))
                    self.assertIsNotNone(m_desc, str(skill_file))
                    self.assertTrue(m_desc.group(1).startswith('Use when'), f'{skill_file}: description missing Use when')
                    names.add(m_name.group(1))
                self.assertEqual(len(names), expected_count, rel_dir)

    def test_live_openspec_cli(self):
        openspec_bin = shutil.which('openspec') or shutil.which('openspec.cmd') or shutil.which('openspec.ps1')
        if not openspec_bin:
            self.skipTest('OpenSpec CLI not installed on PATH')
        cmd = ['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', openspec_bin, '--version'] if openspec_bin.lower().endswith('.ps1') else [openspec_bin, '--version']
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=20)
        self.assertEqual(proc.returncode, 0, proc.stderr or proc.stdout)
        self.assertTrue((proc.stdout or proc.stderr).strip())

    def test_live_gemini(self):
        import server
        key = os.getenv('GEMINI_API_KEY')
        model = os.getenv('QAI_GEMINI_MODEL', 'gemini-2.5-flash')
        if not key:
            self.skipTest('GEMINI_API_KEY not configured; set GEMINI_API_KEY (and optionally QAI_GEMINI_MODEL) for live check')
        self.assertTrue(server.gemini(key, model, 'Reply with QAI connection OK.').strip())


if __name__ == '__main__':
    unittest.main()
