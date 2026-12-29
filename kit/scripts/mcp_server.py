"""Optional official MCP SDK adapter; local workspace only, no arbitrary command tool."""
from pathlib import Path
from mcp.server.fastmcp import FastMCP
from qai import ROOT,new_run,render,run_tests,load
mcp=FastMCP('QAI Universal')
def resolve_run(run_id):
 root=(ROOT/'.qa-intelligence/runs').resolve();p=(root/run_id).resolve();p.relative_to(root)
 if not (p/'report.json').is_file():raise ValueError('Unknown run')
 return p
@mcp.tool()
def qai_new_run()->str:
 """Discover the current project and initialize an evidence run."""
 return str(new_run())
@mcp.tool()
def qai_report(run_id:str)->str:
 """Generate the multi-page HTML dashboard from the run records."""
 return str(render(resolve_run(run_id)))
@mcp.tool()
def qai_run_case(run_id:str,case_id:str)->list:
 """Execute an explicitly approved local Playwright plan case. No code modification."""
 p=resolve_run(run_id);return run_tests(ROOT,p,p/'plan.json',case_id)
@mcp.tool()
def qai_summary(run_id:str)->dict:
 """Read test counts and finding statuses without returning credentials or raw evidence."""
 r=load(resolve_run(run_id)/'report.json');return {'tests':[{k:t.get(k) for k in ('id','title','status')} for t in r['tests']],'issues':[{k:t.get(k) for k in ('id','title','status')} for t in r['issues']]}
if __name__=='__main__':mcp.run(transport='stdio')
