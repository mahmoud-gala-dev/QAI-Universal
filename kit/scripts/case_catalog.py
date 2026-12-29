"""Import human-authored test cases, not test execution results. CSV/TSV/JSON."""
import unicodedata
import argparse,csv,hashlib,json,re
from pathlib import Path
import qai
ALIASES={'id':('id','caseid','testcaseid','testid','tcid'),'title':('title','name','testcase','scenario','summary'),'module':('module','feature','component','area'),'expected':('expected','expectedresult','expectedresults','expectedoutcome'),'steps':('steps','teststeps','procedure'),'preconditions':('preconditions','precondition'),'requirementIds':('requirementids','requirementid','requirements'),'role':('role','actor'),'risk':('risk','priority'),'layer':('layer','type')}
ARABIC = {
    'id': ('المعرف', 'معرف الحالة', 'رقم الحالة', 'معرف حالة الاختبار'),
    'title': ('العنوان', 'الاسم', 'عنوان الحالة', 'حالة الاختبار', 'اسم الحالة', 'السيناريو'),
    'module': ('الوحدة', 'القسم', 'الموديول'),
    'expected': ('المتوقع', 'النتيجة المتوقعة', 'النتائج المتوقعة'),
    'steps': ('الخطوات', 'خطوات الاختبار', 'خطوات التنفيذ'),
    'preconditions': ('الشروط المسبقة', 'المتطلبات المسبقة'),
    'requirementIds': ('المتطلبات', 'معرف المتطلب', 'معرفات المتطلبات'),
    'role': ('الدور', 'دور المستخدم'),
    'risk': ('المخاطر', 'مستوى المخاطر', 'الأولوية'),
    'layer': ('الطبقة', 'النوع', 'نوع الاختبار'),
}


def norm(value):
    text = unicodedata.normalize('NFKC', str(value)).casefold()
    return ''.join(c for c in text if c.isalnum())


def digest(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def fingerprint(case):
    # Location, execution state and requirement resolution are not author edits.
    definition = {key: case[key] for key in ALIASES if key != 'requirementIds'}
    definition['requirementIds'] = sorted(case['requirementIds'] + case['unmappedRequirementIds'])
    return digest(definition)


def matches(old, incoming):
    if old.get('catalogFingerprint') == incoming['catalogFingerprint']:
        return True
    # Reconstruct the v0.4 import at its original location without changing evidence.
    legacy = dict(incoming, source=old.get('source'))
    legacy.pop('catalogFingerprint')
    return old.get('catalogFingerprint') == digest(legacy)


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
            d[key]=next((cols[a] for a in map(norm, aliases + ARABIC[key]) if a in cols and cols[a] not in (None,'')),None)
        title=qai.clean(d['title'] or '');expected=qai.clean(d['expected'] or '')
        if not title:raise ValueError(f'Row {n}: case title required')
        ext=qai.clean(d['id'] if d['id'] is not None else f'row-{n}'); ident=ext if qai.SAFE_ID.fullmatch(ext) else 'TC-IMPORT-'+hashlib.sha256(ext.encode()).hexdigest()[:16]
        if ident in seen:raise ValueError(f'Duplicate case ID: {ident}')
        seen.add(ident)
        ids=d['requirementIds'] or [];ids=ids if isinstance(ids,list) else [s.strip() for s in re.split('[,;،؛]',str(ids)) if s.strip()];linked=[str(x) for x in ids if str(x) in req]
        steps=d['steps'] or [];steps=steps if isinstance(steps,list) else str(steps).splitlines();steps=[qai.clean(x) for x in steps]
        t=dict(id=ident,externalId=ext,title=title,module=qai.clean(d['module'] or 'Unmapped'),expected=expected,steps=steps,role=qai.clean(d['role'] or ''),risk=qai.clean(d['risk'] or 'Untriaged'),layer=qai.clean(d['layer'] or 'Other'),preconditions=qai.clean(d['preconditions'] or ''),requirementIds=linked,unmappedRequirementIds=[qai.clean(x) for x in ids if str(x) not in req],source=f'{path.name} row {n}',authority='Imported case — verify expected behavior against approved source',required=True,status='Not run',reason='Imported definition; not execution evidence',attempts=[],evidenceIds=[])
        t['catalogFingerprint']=fingerprint(t)
        if ident in existing:
            (skipped if matches(existing[ident], t) else conflicts).append(ident);continue
        new.append(t)
    report['tests'].extend(new);qai.save(run/'report.json',report);qai.render(run)
    return {'imported':len(new),'unchanged':skipped,'conflicts':conflicts,'rows':len(rows),'status':'Not run'}
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('run',type=Path);ap.add_argument('source',type=Path);a=ap.parse_args();print(json.dumps(import_cases(a.run,a.source),ensure_ascii=False,indent=2))
