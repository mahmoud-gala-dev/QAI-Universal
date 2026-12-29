"""Import human-authored test cases, not test execution results. CSV/TSV/JSON."""
import argparse,csv,hashlib,json,re
from pathlib import Path
import qai
ALIASES={'id':('id','caseid','testcaseid','testid','tcid'),'title':('title','name','testcase','scenario','summary'),'module':('module','feature','component','area'),'expected':('expected','expectedresult','expectedresults','expectedoutcome'),'steps':('steps','teststeps','procedure'),'preconditions':('preconditions','precondition'),'requirementIds':('requirementids','requirementid','requirements'),'role':('role','actor'),'risk':('risk','priority'),'layer':('layer','type')}
def norm(s):return re.sub('[^a-z0-9]','',str(s).lower())
def read_cases(path):
    if path.stat().st_size>10_000_000:raise ValueError('Case file too large')
    if path.suffix.lower()=='.json':
        data=json.loads(path.read_text(encoding='utf-8-sig'));data=data.get('cases',data.get('tests')) if isinstance(data,dict) else data
        if not isinstance(data,list):raise ValueError('JSON requires a cases/tests array')
        return data
    if path.suffix.lower() not in ('.csv','.tsv'):raise ValueError('Supported formats: CSV, TSV, JSON')
    with path.open(encoding='utf-8-sig',newline='') as h:return list(csv.DictReader(h,delimiter='\t' if path.suffix.lower()=='.tsv' else ','))
def import_cases(run,path):
    run=Path(run);path=Path(path);report=qai.load(run/'report.json');existing={x['id']:x for x in report['tests']};req={x['id'] for x in report['requirements']};rows=read_cases(path);new=[];conflicts=[];skipped=[];seen=set()
    if not rows:raise ValueError('No cases found')
    for n,row in enumerate(rows,1):
        if not isinstance(row,dict):raise ValueError('Invalid case row')
        cols={norm(k):v for k,v in row.items() if k is not None};d={}
        for key,aliases in ALIASES.items():
            d[key]=next((cols[a] for a in aliases if a in cols and cols[a] not in (None,'')),None)
        title=qai.clean(d['title'] or '');expected=qai.clean(d['expected'] or '')
        if not title:raise ValueError(f'Row {n}: case title required')
        ext=qai.clean(d['id'] or f'row-{n}'); ident=ext if qai.SAFE_ID.fullmatch(ext) else 'TC-IMPORT-'+hashlib.sha256(ext.encode()).hexdigest()[:16]
        if ident in seen:raise ValueError(f'Duplicate case ID: {ident}')
        seen.add(ident)
        ids=d['requirementIds'] or [];ids=ids if isinstance(ids,list) else [s.strip() for s in re.split('[,;]',str(ids)) if s.strip()];linked=[str(x) for x in ids if str(x) in req]
        steps=d['steps'] or [];steps=steps if isinstance(steps,list) else str(steps).splitlines();steps=[qai.clean(x) for x in steps]
        t=dict(id=ident,externalId=ext,title=title,module=qai.clean(d['module'] or 'Unmapped'),expected=expected,steps=steps,role=qai.clean(d['role'] or ''),risk=qai.clean(d['risk'] or 'Untriaged'),layer=qai.clean(d['layer'] or 'Other'),preconditions=qai.clean(d['preconditions'] or ''),requirementIds=linked,unmappedRequirementIds=[qai.clean(x) for x in ids if str(x) not in req],source=f'{path.name} row {n}',authority='Imported case — verify expected behavior against approved source',required=True,status='Not run',reason='Imported definition; not execution evidence',attempts=[],evidenceIds=[])
        fp=hashlib.sha256(json.dumps(t,sort_keys=True,ensure_ascii=False).encode()).hexdigest();t['catalogFingerprint']=fp
        if ident in existing:
            (skipped if existing[ident].get('catalogFingerprint')==fp else conflicts).append(ident);continue
        new.append(t)
    report['tests'].extend(new);qai.save(run/'report.json',report);qai.render(run)
    return {'imported':len(new),'unchanged':skipped,'conflicts':conflicts,'rows':len(rows),'status':'Not run'}
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('run',type=Path);ap.add_argument('source',type=Path);a=ap.parse_args();print(json.dumps(import_cases(a.run,a.source),ensure_ascii=False,indent=2))
