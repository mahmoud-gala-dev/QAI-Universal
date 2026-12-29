"""Cross-agent handoff: immutable snapshots, references only, never transfer secrets."""
import json,hashlib,re,uuid
from pathlib import Path
import qai
AGENTS={'claude','antigravity','codex','cursor','human'}
def create(run,source,target,summary,next_step):
 run=Path(run);r=qai.load(run/'report.json')
 if source not in AGENTS or target not in AGENTS or source==target:raise ValueError('Invalid agent handoff')
 if not summary.strip() or not next_step.strip():raise ValueError('Summary and next step required')
 record={'id':'HANDOFF-'+uuid.uuid4().hex,'date':qai.now(),'from':source,'to':target,'build':r['project']['build'],'reportHash':hashlib.sha256((run/'report.json').read_bytes()).hexdigest(),'summary':qai.clean(summary),'nextStep':qai.clean(next_step),'openIssueIds':[i['id'] for i in r['issues'] if i.get('status')!='Fixed verified'],'blockedTestIds':[t['id'] for t in r['tests'] if t.get('status') in {'Blocked','Not run','Fail'}],'mode':r['project'].get('mode','AUDIT_ONLY')}
 p=run/'handoffs'/(record['id']+'.json');qai.save(p,record);return p
