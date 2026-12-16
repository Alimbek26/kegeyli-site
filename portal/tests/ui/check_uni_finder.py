"""University finder (universities.html#find, sql/97) in headless Chrome with fake-supabase.js and invented universities:
4 languages at 360 and 1280 px, every filter, the "we do not know yet" part, adding from the finder (student and staff), the admin's
fields, and that the tab is absent before sql/97 and for a teacher who does not counsel.
Usage: python3 portal/tests/ui/check_uni_finder.py [output folder] [json file with universities, only for pictures]"""
import http.server, json, os, re, socketserver, sys, threading
from datetime import date, timedelta
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-finder'; os.makedirs(OUT, exist_ok=True)
FAKE = open(os.path.join(HERE, 'fake-supabase.js'), encoding='utf-8').read()
D = lambda n: (date.today() + timedelta(days=n)).isoformat()
NONE = dict(city=None, website=None, deadline=None, apply_url=None, docs=None, tests=None, fee=None, info_note=None, info_checked_on=None, info_by=None,
            subjects=None, cost_year=None, cost_currency=None, scholarship=None, scholarship_note=None, ielts_min=None, sat_min=None, study_langs=None)
U = lambda i, name, country, **k: {**NONE, 'id': i, 'name': name, 'country': country, **k}
UNIS = [U(1, 'Alfa Tech', 'South Korea', city='Busan', website='https://alfa.example', deadline=D(20), apply_url='https://apply.alfa.example', docs=[{'k': 'form'}, {'t': 'Portfolio <b>x</b>'}], subjects=['it', 'eng'],
          cost_year=4000000, cost_currency='KRW', scholarship='full', scholarship_note='Tolıq grant', ielts_min=6, sat_min=1200, study_langs=['en'], info_checked_on=D(0)),
        U(2, 'Beta Medical', 'Turkey', city='Izmir', deadline=D(-20), subjects=['med'], cost_year=12000, cost_currency='USD', scholarship='partial', ielts_min='5.5', study_langs=['tr', 'en'], info_checked_on=D(-90)),
        U(3, 'Gamma <i>Institute</i>', 'O‘zbekiston', city='Nukus', subjects=['it', 'med']),
        U(4, 'Delta College', 'Atlantis', cost_year=900, cost_currency='EUR', scholarship='none', subjects=['biz'])]
S1, A1 = 's-1', '00000000-0000-0000-0000-0000000000a1'
DATA = {'academic_years': [{'id': '2026/2027', 'is_current': True}], 'classes': [dict(id=1, year_id='2026/2027', name='11-A', grade=11, letter='A')],
        'students': [dict(id=S1, full_name='Testova Aygúl', current_class_id=1, profile_id=None, status='studying', student_code='T1', left_reason=None)],
        'universities': UNIS, 'uni_applications': [], 'uni_letters': [], 'teacher_classes': [], 'teachers': [], 'notifications': [], 'announcements': []}
bad = []
def ok(c, m): print(('PASS  ' if c else 'FAIL  ') + m); c or bad.append(m)
class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), Quiet); threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{srv.server_address[1]}/portal/'
def page(br, lang, width, role='admin', url='universities.html#find', data=None):
    ctx = br.new_context(viewport={'width': width, 'height': 800}, is_mobile=width < 420, has_touch=width < 420)
    ctx.add_init_script(f"window.__DATA = {json.dumps({**DATA, **(data or {})}, ensure_ascii=False)}; window.__ROLE = '{role}'; localStorage.setItem('portal-lang', '{lang}');")
    ctx.route(re.compile(r'https://cdn\.jsdelivr\.net/npm/@supabase/.*'), lambda r: r.fulfill(body=FAKE, content_type='application/javascript'))
    ctx.route(re.compile(r'https://fonts\.(googleapis|gstatic)\.com/.*'), lambda r: r.abort())
    p = ctx.new_page(); errs = []
    p.on('pageerror', lambda e: errs.append(str(e)))
    p.goto(BASE + url); p.wait_for_timeout(600)
    return ctx, p, errs
LINKED = lambda p: p.evaluate("([id]) => { MY_SID = id; STUDENTS[id] = { id, full_name: 'Testova Aygúl' }; route(); }", [S1])
def names(p, part): return [x.strip() for x in p.locator(part + ' .un-fc .un-card-h b').all_inner_texts()]
YES, UNK = '#findRes > .un-fcs', '.un-unk'
with sync_playwright() as pw:
    br = pw.chromium.launch()
    for lang in ('kaa', 'en', 'uz', 'ru'):
        for w in (360, 1280):
            ctx, p, errs = page(br, lang, w)
            p.evaluate('document.querySelectorAll("details").forEach(d => d.open = true)')
            raw = re.findall(r'\bun_\w+', p.inner_text('main')); sw = p.evaluate('document.documentElement.scrollWidth - innerWidth')
            ok(not errs and not raw and sw <= 1 and p.locator('.un-fc').count() == 4, f'{lang} {w}px: four universities, no errors {errs} {raw} {sw}')
            p.screenshot(path=f'{OUT}/find-{lang}-{w}.png', full_page=True); ctx.close()
    ctx, p, errs = page(br, 'en', 1280, 'student')
    ok(names(p, YES)[0] == 'Alfa Tech' and p.locator('.un-unk').count() == 0, 'the nearest open deadline comes first')
    ok('<i>' in p.inner_text('#findRes') and p.locator('#findRes i, #findRes .un-fc b b').count() == 0, 'names and documents are shown as text, not as HTML')
    beta = p.locator('.un-fc', has_text='Beta Medical').inner_text()
    ok('days left' not in beta and 'overdue' not in beta, 'a passed deadline is not shown as open')
    def sel(k, v): p.select_option(f'[data-f={k}]', v)
    def clear(): p.click('#findClr')
    p.fill('[data-f=q]', 'nukus'); ok(names(p, YES) == ['Gamma <i>Institute</i>'], 'search by city'); clear()
    p.fill('[data-f=q]', 'korea'); ok(names(p, YES) == ['Alfa Tech'], 'search by country name'); clear()
    sel('c', 'uz'); ok(names(p, YES) == ['Gamma <i>Institute</i>'], 'country'); clear()
    sel('s', 'med'); ok(sorted(names(p, YES)) == ['Beta Medical', 'Gamma <i>Institute</i>'], 'subject'); clear()
    sel('cost', '3000'); ok(sorted(names(p, YES)) == ['Alfa Tech', 'Delta College'] and names(p, UNK) == ['Gamma <i>Institute</i>'], f'cost in different currencies; unknown cost is shown apart {names(p, YES)}'); clear()
    sel('sch', 'full'); ok(names(p, YES) == ['Alfa Tech'] and names(p, UNK) == ['Gamma <i>Institute</i>'], 'full scholarship'); clear()
    sel('sch', 'any'); ok(sorted(names(p, YES)) == ['Alfa Tech', 'Beta Medical'], 'any scholarship'); clear()
    sel('ielts', '5.5'); ok(names(p, YES) == ['Beta Medical'] and len(names(p, UNK)) == 2, 'my IELTS 5.5'); clear()
    sel('sat', '1200'); ok(names(p, YES) == ['Alfa Tech'], 'my SAT 1200')
    sel('s', 'med'); ok(names(p, YES) == [] and sorted(names(p, UNK)) == ['Beta Medical', 'Gamma <i>Institute</i>'], 'two filters together')
    p.reload(); p.wait_for_timeout(500); ok(p.input_value('[data-f=sat]') == '1200', 'the filters stay after a reload'); clear()
    p.locator('[data-pick="1"]').click(); p.wait_for_timeout(200)
    ok(p.locator('dialog.un-dlg').count() == 0, 'a student without a linked record gets a message, not a form')
    LINKED(p); p.locator('[data-pick="1"]').click(); p.wait_for_timeout(250)
    ok(p.input_value('#fUni') == 'Alfa Tech — South Korea' and p.input_value('#fDl') == D(20) and 'apply.alfa' in p.input_value('#fUrl') and p.locator('#fCk .un-ck-row').count() == 2, 'adding copies the deadline, the link and the documents')
    p.screenshot(path=f'{OUT}/add.png'); p.click('.un-dlg button[type=submit]'); p.wait_for_timeout(400)
    w = p.evaluate('(window.__WRITES || []).filter(x => x.name === "uni_applications").pop()')
    ok(w and w['v']['university_id'] == 1 and w['v']['student_id'] == S1 and w['v']['deadline'] == D(20), 'saved on the own list')
    p.evaluate("([id]) => { MY_SID = id; APPS = [{ id: 1, student_id: id, university_id: 1, stage: 'considering', checklist: [] }]; location.hash = '#mine'; location.hash = '#find'; viewFind(); }", [S1])
    ok(p.locator('[data-pick="1"]').count() == 0 and 'On your list' in p.inner_text('#findRes'), 'a university already on the list says so')
    ok(not errs, f'student: no errors {errs}'); ctx.close()
    # staff: choose the student first; the admin's fields
    ctx, p, errs = page(br, 'en', 1280)
    p.locator('[data-pick="1"]').click(); p.fill('#sPick', 'Testova Aygúl — 11-A'); p.click('dialog.un-dlg button[type=submit]'); p.wait_for_timeout(250)
    ok('Testova' in p.inner_text('dialog.un-dlg') and p.input_value('#fUni').startswith('Alfa Tech'), 'staff choose the student, then the same form'); p.locator('dialog [data-x]').first.click()
    p.goto(BASE + 'universities.html?x=1#unis'); p.wait_for_timeout(500); p.click('[data-uni="1"]'); p.wait_for_timeout(200)
    p.locator('.un-finder').scroll_into_view_if_needed(); p.screenshot(path=f'{OUT}/admin.png')
    p.fill('#uIelts', '12'); p.click('.un-dlg button[type=submit]'); ok('IELTS' in p.inner_text('.un-dlg .err'), 'an impossible IELTS score is refused')
    p.fill('#uIelts', '6.5'); p.uncheck('[data-sj=eng]'); p.check('[data-sj=sci]'); p.fill('#uCost', ''); p.click('.un-dlg button[type=submit]'); p.wait_for_timeout(300)
    v = p.evaluate('(window.__WRITES || []).filter(x => x.name === "universities").pop()')['v']
    ok(v['subjects'] == ['it', 'sci'] and v['ielts_min'] == 6.5 and v['cost_year'] is None and v['cost_currency'] is None and v['scholarship'] == 'full' and v['study_langs'] == ['en'] and v['sat_min'] == 1200, f'admin saves the fields {v}')
    ok(not errs, f'admin: no errors {errs}'); ctx.close()
    old = [{k: v for k, v in u.items() if k not in ('subjects', 'cost_year', 'cost_currency', 'scholarship', 'scholarship_note', 'ielts_min', 'sat_min', 'study_langs')} for u in UNIS]
    ctx, p, errs = page(br, 'en', 1280, data={'universities': old})
    ok(p.locator('#tabs a[href="#find"]').count() == 0 and not errs, 'before sql/97 there is no tab and no error'); ctx.close()
    if len(sys.argv) > 2:
        real = json.load(open(sys.argv[2], encoding='utf-8'))
        for lang, w in (('kaa', 1280), ('kaa', 360), ('en', 1280)):
            ctx, p, errs = page(br, lang, w, 'student', data={'universities': real}); p.screenshot(path=f'{OUT}/real-{lang}-{w}.png', full_page=w > 400)
            p.evaluate('document.querySelectorAll("details").forEach(d => d.open = true)'); p.screenshot(path=f'{OUT}/real-open-{lang}-{w}.png', full_page=True); ctx.close()
    br.close()
print('\nAll good' if not bad else f'\n{len(bad)} problem(s)'); sys.exit(1 if bad else 0)
