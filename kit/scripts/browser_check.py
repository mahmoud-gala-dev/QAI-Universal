import argparse, os
from playwright.sync_api import sync_playwright,expect
ap=argparse.ArgumentParser();ap.add_argument('--all',action='store_true');a=ap.parse_args()
with sync_playwright() as p:
 for name in (['chromium','firefox','webkit'] if a.all else ['chromium']):
  opts={}
  if name=='chromium' and os.getenv('QAI_BROWSER_EXECUTABLE'):opts['executable_path']=os.environ['QAI_BROWSER_EXECUTABLE']
  b=getattr(p,name).launch(**opts);page=b.new_page();page.set_content('<button onclick="this.textContent=\'OK\'">Test</button>');page.get_by_role('button').click();expect(page.get_by_role('button')).to_have_text('OK');b.close();print('Real '+name+' smoke: PASS')
