"""Offline presentation helpers: no AI or external asset calls."""
import json,re
from collections import Counter
AR={'index':'نظرة عامة','project':'معلومات المشروع','architecture':'الهيكل','modules':'الوحدات','requirements':'المتطلبات','business-rules':'قواعد العمل','roles':'الصلاحيات','test-cases':'حالات الاختبار','defects':'الأخطاء','fixed-defects':'الإصلاحات','open-defects':'الأخطاء المفتوحة','playwright':'اختبارات المتصفح','api':'واجهات API','database':'قاعدة البيانات','security':'الأمان','performance':'الأداء','integration':'التكامل','regression':'الانحدار','coverage':'التغطية','evidence':'الأدلة','execution-logs':'سجل التنفيذ','change-history':'تاريخ التغييرات','questions':'الأسئلة','recommendations':'التوصيات','release-readiness':'الجاهزية','tools':'الأدوات','agent-handoffs':'تسليم المهام','accessibility':'إمكانية الوصول','mutation':'اختبار الطفرات','ai-settings':'إعدادات Gemini','ai-analysis':'تحليل الذكاء الاصطناعي','prompt-center':'البرومبتات','openspec':'دورة OpenSpec','resources':'الموارد'}
GROUPS=[('Workspace','مساحة العمل',['index','project','architecture','modules','requirements','business-rules','roles']),('Quality','الجودة',['test-cases','defects','open-defects','fixed-defects','openspec','regression','coverage','release-readiness']),('Test engines','محركات الاختبار',['playwright','api','database','security','performance','integration','accessibility','mutation','tools']),('Evidence & AI','الأدلة والذكاء الاصطناعي',['evidence','execution-logs','change-history','questions','recommendations','agent-handoffs','ai-settings','ai-analysis','prompt-center','resources'])]
def tr(en,ar,e):return f'<span data-en="{e(en)}" data-ar="{e(ar)}">{e(en)}</span>'
def nav(slug,pages,pre,e):
    titles=dict(pages);titles['index']='Overview';out=''
    for en,ar,keys in GROUPS:
        out+='<div class="navgroup">'+tr(en,ar,e)+'</div>'
        for k in keys:
            if k in titles:out+=f'<a class="{"active" if k==slug else ""}" href="{pre}{"index.html" if k=="index" else "pages/"+k+".html"}">'+tr(titles[k],AR.get(k,titles[k]),e)+'</a>'
    return out

def fields(obj,e):
    def val(v):
        if isinstance(v,list) and all(not isinstance(x,(dict,list)) for x in v):return '<ul>'+''.join('<li>'+e(x)+'</li>' for x in v)+'</ul>' if v else '—'
        if isinstance(v,(dict,list)):return '<pre>'+e(json.dumps(v,ensure_ascii=False,indent=2))+'</pre>'
        return e(v) if v not in ('',None) else '—'
    return '<dl>'+''.join(f'<div class="{"wide" if isinstance(v,(dict,list)) or len(str(v))>130 else ""}"><dt>{e(re.sub(r"([a-z])([A-Z])",r"\1 \2",k).title())}</dt><dd>{val(v)}</dd></div>' for k,v in obj.items())+'</dl>'
def chip(s,e):
    s=str(s or '');t=s.lower();color='pass' if t in ('pass','fixed verified','archived') else 'fail' if t in ('fail','critical','high','retest failed') else 'blocked' if any(x in t for x in ('block','open','pending')) else ''
    return f'<span class="pill {color}">{e(s)}</span>' if s else ''
def charts(tests,issues,e):
    def bars(title,ar,items):
        top=max((v for k,v,c in items),default=0) or 1
        return '<section><h2>'+tr(title,ar,e)+'</h2>'+(''.join(f'<div class="chartrow"><span>{e(k)}</span><b>{v}</b></div><svg class="bar" viewBox="0 0 100 8" preserveAspectRatio="none" role="img" aria-label="{e(k)}: {v}"><rect class="track" width="100" height="8" rx="3"/><rect class="mark {c}" width="{100*v/top:.4f}" height="8" rx="3"/></svg>' for k,v,c in items) or 'No records')+'</section>'
    count=Counter(x.get('status') for x in tests);sev=Counter(x.get('severity') or 'Untriaged' for x in issues);mods=Counter(x.get('module') or 'Unknown' for x in issues)
    return '<div class="chartgrid">'+bars('Test outcomes','نتائج الاختبارات',[(k,count[k],c) for k,c in [('Pass','pass'),('Fail','fail'),('Blocked','blocked'),('Not run',''),('N/A','')]])+bars('Severity','خطورة الأخطاء',[(k,v,'fail' if k in ('High','Critical') else 'blocked') for k,v in sev.items()])+bars('Findings by module','الأخطاء حسب الوحدة',[(k,v,'') for k,v in mods.most_common(12)])+bars('Repair lifecycle','دورة الإصلاح',[(k,v,'pass' if k=='Fixed verified' else 'blocked') for k,v in Counter(x.get('status') or 'Unknown' for x in issues).items()])+'</div>'
