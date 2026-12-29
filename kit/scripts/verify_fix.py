"""Review and record a fix, never apply code changes automatically."""
from pathlib import Path
import qai

def verify(run,issue_id,description,files,regressions,reason=''):
 run=Path(run);r=qai.load(run/'report.json');i=next(x for x in r['issues'] if x['id']==issue_id);i.update(classification='Defect',status='Fixed verified',appliedFix=description,changedFiles=files,regressionIds=regressions,regressionReason=reason)
 if any(x==issue_id+': fix verification rejected' for x in qai.validate(r,run)):raise ValueError('Fix evidence gate rejected claim; verify prior failure, new build and retest')
 qai.save(run/'report.json',r);qai.render(run);return i
