"""Explicit real environment acceptance; never substitute mocks for live checks.
Run using installed QAI Python on a machine with browser binaries and MCP.
"""
import asyncio,json,os,sys,tempfile,unittest,threading
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
BASE=Path(__file__).resolve().parents[1];sys.path.insert(0,str(BASE/'kit/scripts'))
class External(unittest.TestCase):
 def test_live_browser_http(self):
  from playwright.sync_api import sync_playwright,expect
  class H(BaseHTTPRequestHandler):
   def do_GET(self):self.send_response(200);self.send_header('Content-Type','text/html');self.end_headers();self.wfile.write(b'<button onclick="this.textContent=\'OK\'">Save</button>')
   def log_message(self,*a):pass
  srv=ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=srv.serve_forever,daemon=True).start();self.addCleanup(srv.server_close);self.addCleanup(srv.shutdown)
  with sync_playwright() as pw:
   opts={};exe=os.getenv('QAI_BROWSER_EXECUTABLE');
   if exe:opts['executable_path']=exe
   b=pw.chromium.launch(**opts);p=b.new_page();p.goto('http://127.0.0.1:'+str(srv.server_port),timeout=10000);p.get_by_role('button').click();expect(p.get_by_role('button')).to_have_text('OK');b.close()
 def test_mcp_protocol(self):
  from mcp import ClientSession, StdioServerParameters
  from mcp.client.stdio import stdio_client
  async def check(root):
   import subprocess
   subprocess.run([sys.executable,str(BASE/'install.py'),'--project',root,'--no-deps'],check=True,capture_output=True)
   script=Path(root)/'.qa-intelligence/scripts/mcp_server.py';params=StdioServerParameters(command=sys.executable,args=[str(script)],cwd=root)
   async with stdio_client(params) as (read,write):
    async with ClientSession(read,write) as session:
     await session.initialize();tools=await session.list_tools();self.assertIn('qai_new_run',[x.name for x in tools.tools]);result=await session.call_tool('qai_new_run',{});self.assertFalse(result.isError)
  with tempfile.TemporaryDirectory() as d:asyncio.run(check(d))
 def test_live_gemini(self):
  import server
  key=os.getenv('GEMINI_API_KEY');model=os.getenv('QAI_GEMINI_MODEL')
  if not key or not model:self.skipTest('Live Gemini key/model not configured')
  self.assertTrue(server.gemini(key,model,'Reply with QAI connection OK.').strip())
if __name__=='__main__':unittest.main()
