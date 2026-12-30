"""Offline presentation helpers: zero external assets, CSP-safe SVG charts."""
import json
import math
import re
from collections import Counter

AR = {
    'index': 'نظرة عامة',
    'project': 'معلومات المشروع',
    'architecture': 'الهيكل',
    'modules': 'الوحدات',
    'requirements': 'المتطلبات',
    'business-rules': 'قواعد العمل',
    'roles': 'الصلاحيات',
    'test-cases': 'حالات الاختبار',
    'defects': 'جميع النتائج',
    'fixed-defects': 'الإصلاحات المؤكدة',
    'open-defects': 'المفتوحة والمعلقة',
    'playwright': 'اختبارات المتصفح',
    'api': 'واجهات API',
    'database': 'قاعدة البيانات',
    'security': 'الأمان',
    'performance': 'الأداء',
    'integration': 'التكامل',
    'regression': 'الانحدار',
    'coverage': 'التغطية',
    'evidence': 'معرض الأدلة',
    'execution-logs': 'سجل التنفيذ',
    'change-history': 'تاريخ التغييرات',
    'questions': 'الأسئلة',
    'recommendations': 'التوصيات',
    'release-readiness': 'الجاهزية',
    'tools': 'الأدوات',
    'agent-handoffs': 'تسليم المهام',
    'accessibility': 'إمكانية الوصول',
    'mutation': 'اختبار الطفرات',
    'ai-settings': 'إعدادات Gemini',
    'ai-analysis': 'تحليل الذكاء الاصطناعي',
    'prompt-center': 'مركز البرومبتات',
    'openspec': 'دورة OpenSpec',
    'resources': 'الموارد',
}

GROUPS = [
    ('Workspace', 'مساحة العمل', ['index', 'project', 'architecture', 'modules', 'requirements', 'business-rules', 'roles']),
    ('Quality', 'الجودة', ['test-cases', 'defects', 'open-defects', 'fixed-defects', 'openspec', 'regression', 'coverage', 'release-readiness']),
    ('Test engines', 'محركات الاختبار', ['playwright', 'api', 'database', 'security', 'performance', 'integration', 'accessibility', 'mutation', 'tools']),
    ('Evidence & AI', 'الأدلة والذكاء الاصطناعي', ['evidence', 'execution-logs', 'change-history', 'questions', 'recommendations', 'agent-handoffs', 'ai-settings', 'ai-analysis', 'prompt-center', 'resources']),
]


def tr(en, ar, e):
    return f'<span data-en="{e(en)}" data-ar="{e(ar)}">{e(en)}</span>'


AR_TEXT = {
    'Discovery only; no full product coverage claimed': 'حصر أولي فقط؛ لا يوجد ادعاء بتغطية المنتج بالكامل.',
    'Local test (not yet confirmed)': 'بيئة اختبار محلية (غير مؤكدة بعد)',
    'Isolated HTML fixture (not live application)': 'ملف HTML معزول للاختبار (وليس تطبيقًا حيًا)',
    'Automatic inventory is preliminary; agent must map approved requirements and validate complete scope.': 'الحصر التلقائي أولي؛ يجب على الوكيل ربط المتطلبات المعتمدة والتحقق من اكتمال النطاق.',
    'File candidate; behavior not verified': 'ملف مرشح؛ لم يُتحقق من السلوك بعد',
    'Not analyzed': 'لم يُحلّل بعد',
    'Imported definition; not execution evidence': 'تعريف مستورد؛ ليس دليل تنفيذ فعلي',
    'External runner assertion / check': 'فحص/توكيد من أداة خارجية',
    'Failed assertion; confirm approved requirement and reproduce before classifying as defect.': 'فشل توكيد؛ تأكد من المتطلب المعتمد وأعد الإنتاج قبل تصنيفه كعيب.',
    'Passing retest recorded; fix classification requires documented change, prior failure and regression evidence.': 'سُجِّلت إعادة اختبار ناجحة؛ تصنيف الإصلاح يتطلب توثيق التعديل والفشل السابق وأدلة الانحدار.',
    'One isolated synthetic browser case; not a live HTTP application or full product': 'حالة متصفح اصطناعية معزولة واحدة؛ وليست تطبيق HTTP حيًا أو منتجًا كاملًا.',
    'Actual Chromium browser interaction on isolated HTML; no live HTTP navigation.': 'تفاعل فعلي عبر متصفح Chromium مع صفحة HTML معزولة دون تنقل HTTP حي.',
    'Gemini API and four editor handshakes not tested. Only the original isolated case was retested. No product regression claimed.': 'لم يُختبر اتصال Gemini API ولا التكامل مع المحررات الأربعة. أُعيد اختبار الحالة المعزولة الأصلية فقط دون ادعاء انحدار شامل.',
    'Gemini API and four editor handshakes not tested.': 'لم يُختبر اتصال Gemini API ولا التكامل مع المحررات الأربعة.',
    'Only the original isolated case was retested. No product regression claimed.': 'أُعيد اختبار الحالة المعزولة الأصلية فقط دون ادعاء انحدار شامل للمنتج.',
    'Recorded usage only; not an invoice.': 'الاستخدام المسجّل فقط؛ وليس فاتورة مالية.',
    'Enabled after explicit reviewed consent': 'مفعّل بعد مراجعة وموافقة صريحة فقط',
    'Deep Audit': 'تدقيق عميق',
    'Not established': 'غير محدد بعد',
    'Unknown': 'غير معروف',
    'Untriaged': 'غير مصنّف',
    'Defect candidate': 'مرشح عيب',
    'Finding candidate': 'مرشح نتيجة',
    'Needs clarification': 'يحتاج توضيحًا',
    'Fix applied / pending retest': 'تم الإصلاح / بانتظار إعادة الاختبار',
    'Retest failed': 'فشلت إعادة الاختبار',
    'Fixed verified': 'تم الإصلاح والتحقق',
    'Blocked': 'محظور',
    'Pass': 'ناجح',
    'Fail': 'فاشل',
    'Not run': 'لم يُنفّذ',
}


def tr_known(text, e):
    raw = str(text)
    stripped = raw.strip()
    if stripped in AR_TEXT:
        return tr(raw, AR_TEXT[stripped], e)
    return e(raw)


def nav(slug, pages, pre, e, counts=None, fail_keys=None):
    titles = dict(pages)
    titles['index'] = 'Overview'
    counts = counts or {}
    fail_keys = fail_keys or set()
    out = (
        '<div class="brand">'
        '<div class="brand-mark">'
        '<span class="brand-badge">QAI</span>'
        '<div><p class="brand-title">QAI Universal</p><span class="brand-sub">v0.5.0</span></div>'
        '</div></div>'
        '<input id="navSearch" class="nav-search" type="search" '
        'aria-label="Filter pages" placeholder="Filter pages..." '
        'data-en-placeholder="Filter pages..." data-ar-placeholder="ابحث في الصفحات...">'
    )
    for en, ar, keys in GROUPS:
        out += '<div class="navgroup">' + tr(en, ar, e) + '</div>'
        for k in keys:
            if k not in titles:
                continue
            href = pre + ('index.html' if k == 'index' else f'pages/{k}.html')
            active = ' active' if k == slug else ''
            badge = ''
            if k in counts and counts[k] > 0:
                fail_cls = ' has-fail' if k in fail_keys else ''
                badge = f'<span class="nav-count{fail_cls}">{counts[k]}</span>'
            out += f'<a class="{active.strip()}" href="{href}">{tr(titles[k], AR.get(k, titles[k]), e)}{badge}</a>'
    return out


def fields(obj, e):
    def val(v):
        if isinstance(v, list) and all(not isinstance(x, (dict, list)) for x in v):
            if not v:
                return '—'
            is_short_tags = all(len(str(x)) <= 42 for x in v)
            cls = ' class="tag-list"' if is_short_tags else ''
            return f'<ul{cls}>' + ''.join('<li>' + tr_known(x, e) + '</li>' for x in v) + '</ul>'
        if isinstance(v, (dict, list)):
            return '<pre>' + e(json.dumps(v, ensure_ascii=False, indent=2)) + '</pre>'
        return tr_known(v, e) if v not in ('', None) else '—'

    items = ''.join(
        f'<div class="{"wide" if isinstance(v, dict) or (isinstance(v, list) and any(isinstance(x, (dict, list)) or len(str(x)) > 42 for x in v)) or len(str(v)) > 110 else ""}">'
        f'<dt>{e(re.sub(r"([a-z])([A-Z])", r"\1 \2", str(k)).title())}</dt>'
        f'<dd>{val(v)}</dd></div>'
        for k, v in obj.items()
    )
    return f'<dl>{items}</dl>'


def chip(s, e):
    s = str(s or '')
    if not s:
        return ''
    t = s.lower()
    if t in ('pass', 'fixed verified', 'archived'):
        color = 'pass'
    elif t in ('fail', 'critical', 'high', 'retest failed'):
        color = 'fail'
    elif any(x in t for x in ('block', 'open', 'pending', 'clarification', 'untriaged')):
        color = 'blocked'
    else:
        color = ''
    return f'<span class="pill {color}">{tr_known(s, e)}</span>'


def _donut_card(count, e):
    total = sum(count.get(k, 0) for k in ('Pass', 'Fail', 'Blocked', 'Not run', 'N/A'))
    executed = count.get('Pass', 0) + count.get('Fail', 0)
    pass_rate = round(100 * count.get('Pass', 0) / executed) if executed else 0
    radius = 52
    circumference = 2 * math.pi * radius
    segments = [
        ('Pass', 'ناجح', count.get('Pass', 0), 'pass'),
        ('Fail', 'فاشل', count.get('Fail', 0), 'fail'),
        ('Blocked', 'محظور', count.get('Blocked', 0), 'blocked'),
        ('Not run', 'لم يُنفّذ', count.get('Not run', 0), 'neutral'),
    ]
    circles = ''
    offset = 0.0
    if total > 0:
        for label_en, _, val, cls in segments:
            if val <= 0:
                continue
            length = (val / total) * circumference
            circles += (
                f'<circle class="donut-seg {cls}" cx="70" cy="70" r="{radius}" '
                f'stroke-dasharray="{length:.2f} {circumference:.2f}" '
                f'stroke-dashoffset="{-offset:.2f}" '
                f'transform="rotate(-90 70 70)"/>'
            )
            offset += length

    legend = ''.join(
        f'<div class="legend-item">'
        f'<span class="legend-key"><span class="dot {cls}"></span>{tr(label_en, label_ar, e)}</span>'
        f'<b>{val}</b></div>'
        for label_en, label_ar, val, cls in segments
    )
    center_lbl = f'{pass_rate}%' if executed else '—'
    return (
        '<section><h2>' + tr('Test outcomes', 'نتائج الاختبارات', e) + '</h2>'
        '<div class="donut-wrap">'
        '<svg class="donut-svg" viewBox="0 0 140 140" role="img" aria-label="Test outcome breakdown">'
        f'<circle class="donut-track" cx="70" cy="70" r="{radius}"/>{circles}'
        f'<text class="donut-center-num" x="70" y="68" text-anchor="middle">{center_lbl}</text>'
        f'<text class="donut-center-lbl" x="70" y="84" text-anchor="middle" data-en="{"pass rate" if executed else "no runs"}" data-ar="{"نسبة النجاح" if executed else "بلا تنفيذ"}">{"pass rate" if executed else "no runs"}</text>'
        '</svg>'
        f'<div class="legend-list">{legend}</div>'
        '</div></section>'
    )


def charts(tests, issues, e):
    def bars(title, ar, items, empty_en='No records yet', empty_ar='لا توجد سجلات بعد'):
        if not items or all(v == 0 for _, v, _ in items):
            return '<section><h2>' + tr(title, ar, e) + '</h2><p class="muted">' + tr(empty_en, empty_ar, e) + '</p></section>'
        top = max((v for _, v, _ in items), default=0) or 1
        rows_html = ''.join(
            f'<div class="chartrow"><span>{e(k)}</span><b>{v}</b></div>'
            f'<svg class="bar" viewBox="0 0 100 8" preserveAspectRatio="none" role="img" aria-label="{e(k)}: {v}">'
            f'<rect class="track" width="100" height="8" rx="4"/>'
            f'<rect class="mark {c}" width="{100 * v / top:.4f}" height="8" rx="4"/></svg>'
            for k, v, c in items
        )
        return '<section><h2>' + tr(title, ar, e) + '</h2>' + rows_html + '</section>'

    count = Counter(x.get('status') for x in tests)
    sev = Counter(x.get('severity') or 'Untriaged' for x in issues)
    mods = Counter(x.get('module') or 'Unknown' for x in issues)
    lifecycle = Counter(x.get('status') or 'Unknown' for x in issues)

    return (
        '<div class="chartgrid">'
        + _donut_card(count, e)
        + bars(
            'Severity', 'خطورة النتائج',
            [(k, v, 'fail' if k in ('High', 'Critical') else 'blocked') for k, v in sev.most_common()],
            'No findings recorded', 'لا توجد نتائج مسجّلة',
        )
        + bars(
            'Findings by module', 'النتائج حسب الوحدة',
            [(k, v, '') for k, v in mods.most_common(10)],
            'No module findings yet', 'لا توجد نتائج مرتبطة بالوحدات',
        )
        + bars(
            'Repair lifecycle', 'دورة الإصلاح',
            [(k, v, 'pass' if k == 'Fixed verified' else 'fail' if k == 'Retest failed' else 'blocked') for k, v in lifecycle.most_common()],
            'No active lifecycle items', 'لا توجد عناصر في دورة الإصلاح',
        )
        + '</div>'
    )
