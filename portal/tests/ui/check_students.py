"""Students page extras and student documents, in headless Chrome with invented people (the repository is public).
Checks: status tabs and counts, summary tiles that filter, graduates view (last class, year, result, university),
missing-information filter, gender filter, birthdays window, filters remembered after a reload, CSV columns,
documents on the student page (admin sees and adds; teacher of another class does not), 4 languages, 360 px.
Usage: python3 portal/tests/ui/check_students.py [output folder for screenshots]"""
import http.server, json, os, re, socketserver, sys, threading
from datetime import date
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-students'
os.makedirs(OUT, exist_ok=True)
TODAY = date.today()
U = lambda n: f'00000000-0000-0000-0000-{n:012d}'

def sample():
    classes = [{'id': 1, 'year_id': '2026/2027', 'name': '10-A', 'grade': 10, 'letter': 'A'},
               {'id': 2, 'year_id': '2026/2027', 'name': '11-A', 'grade': 11, 'letter': 'A'}]
    st = []
    def add(n, name, gender, cid, status='studying', **k):
        st.append({'id': U(n), 'student_code': f'KQM-2026-{n:04d}', 'full_name': name, 'search_key': None, 'status': status,
                   'admission_year': 2024 if cid else None, 'current_class_id': cid, 'profile_id': U(900) if n == 1 else None,
                   'gender': gender, 'left_on': None, 'left_reason': None, **k})
    add(1, 'Testova Aygúl', 'female', 1); add(2, 'Sınaqov Bekzat', 'male', 1); add(3, 'Mısalova Dilnaz', 'female', 2)
    add(4, 'Ulgiev Aman', None, 2)
    # graduates: no class, year and last class in left_reason as the Notion import writes them
    for n, name, g, yr, cls, now in [(11, 'Pitkergenova Aysulıw', 'female', 2025, '11A', 'oqıwda'), (12, 'Bitiriwov Nurbek', 'male', 2025, '11B', 'jumısta'),
                                     (13, 'Grantova Madina', 'female', 2026, '11A', 'oqıwda'), (14, 'Kvotaev Rustem', 'male', 2026, '11C', 'oqıwda'),
                                     (15, 'Qalǵanova Zuhra', 'female', 2024, '11B', None)]:
        add(n, name, g, None, 'graduated', left_on=f'{yr}-06-30',
            left_reason=f'{cls} klass, {yr}-jılı pitkergen; klass basshısı Muǵallimova Gúlnara' + (f'; házir: {now}' if now else ''))
    add(20, 'Kóshiriwova Laylo', 'female', None, 'transferred')
    bday = f'{TODAY.year - 16}-{TODAY.month:02d}-{TODAY.day:02d}' if not (TODAY.month == 2 and TODAY.day == 29) else '2010-03-01'
    priv = [{'student_id': U(1), 'birth_date': bday, 'phone': '+998 90 000 00 01', 'guardian1_phone': '+998 91 000 00 01', 'notes': None},
            {'student_id': U(2), 'birth_date': None, 'phone': None, 'guardian1_phone': '+998 91 000 00 02', 'notes': None},
            {'student_id': U(12), 'birth_date': None, 'phone': None, 'guardian1_phone': None, 'notes': None}]
    unis = [{'id': 1, 'name': 'Sınaq mámleketlik universiteti', 'country': 'O‘zbekiston', 'city': None, 'website': None},
            {'id': 2, 'name': 'Mısal texnika universiteti', 'country': 'O‘zbekiston', 'city': None, 'website': None}]
    app = lambda i, sid, uid, stage, note, prog, yr, dtm: {'id': i, 'student_id': U(sid), 'university_id': uid, 'program': prog, 'intake_year': yr, 'round': 'regular',
        'category': None, 'stage': stage, 'deadline': None, 'submitted_on': None, 'decision_on': None, 'scholarship_amount': None, 'scholarship_currency': None,
        'scholarship_note': note, 'portal_url': None, 'checklist': [], 'notes': f'DTM ball: {dtm}. Notion bazasınan.', 'checked_at': None,
        'created_at': '2026-08-01T10:00:00Z', 'updated_at': '2026-08-01T10:00:00Z'}
    apps = [app(1, 11, 1, 'enrolled', 'Kontrakt', 'Iqtisodiyot (60410100)', 2025, 151.2), app(2, 13, 1, 'enrolled', 'Grant', 'Matematika (60540100)', 2026, 185.7),
            app(3, 14, 2, 'enrolled', 'Kvota', 'Davolash ishi (60910200)', 2026, 110.8), app(4, 12, 2, 'rejected', None, 'Fizika (60530500)', 2025, 98.0)]
    certs = [{'id': 1, 'student_id': U(1), 'subject': 'Matematika', 'cert_type': 'x', 'scope': 'national', 'level': 'B', 'result': None, 'valid_from': '2026-05-01'},
             {'id': 2, 'student_id': U(13), 'subject': 'Matematika', 'cert_type': 'x', 'scope': 'national', 'level': 'A+', 'result': None, 'valid_from': '2025-05-01'}]
    docs = [{'id': 1, 'student_id': U(1), 'kind': 'spravka', 'title': None, 'file_path': 'r2:0b1c2d3e-0000-4000-8000-000000000001', 'file_name': 'spravka.pdf',
             'size_kb': 182, 'source': 'notion:abc', 'created_at': '2026-12-08T10:00:00Z'},
            {'id': 2, 'student_id': U(1), 'kind': 'mandat', 'title': 'Mandat 2026', 'file_path': 'r2:0b1c2d3e-0000-4000-8000-000000000002', 'file_name': 'mandat.pdf',
             'size_kb': 95, 'source': None, 'created_at': '2026-12-07T10:00:00Z'}]
    return {'academic_years': [{'id': '2026/2027', 'starts_on': '2026-09-02', 'ends_on': '2027-05-25', 'is_current': True}],
            'classes': classes, 'students': st, 'teacher_classes': [{'profile_id': '00000000-0000-0000-0000-0000000000c1', 'class_id': 2, 'role': 'head'}],
            'enrollments': [], 'student_private': priv, 'student_exam_certificates': certs, 'universities': unis, 'uni_applications': apps,
            'student_documents': docs, 'student_identity': [], 'audit_log': [], 'student_notes': [], 'student_profile_extra': [], 'notifications': []}

DATA = json.dumps(sample(), ensure_ascii=False)
FAKE = open(os.path.join(HERE, 'fake-supabase.js'), encoding='utf-8').read()
problems = []

class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
srv = socketserver.TCPServer(('127.0.0.1', 0), Quiet); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{port}/portal/'

def open_page(br, page, lang, role, width, keep=None):
    ctx = keep or br.new_context(viewport={'width': width, 'height': 820}, device_scale_factor=1, is_mobile=width <= 420, has_touch=width <= 420)
    if not keep:
        ctx.add_init_script(f"window.__DATA = {DATA}; window.__ROLE = '{role}'; localStorage.setItem('portal-lang', '{lang}');")
        ctx.route(re.compile(r'https://cdn\.jsdelivr\.net/npm/@supabase/.*'), lambda r: r.fulfill(body=FAKE, content_type='application/javascript'))
        ctx.route(re.compile(r'https://fonts\.(googleapis|gstatic)\.com/.*'), lambda r: r.abort())
        ctx.route(re.compile(r'.*/portal/data/students\.json.*'), lambda r: r.fulfill(body='{}', content_type='application/json'))
    p = ctx.new_page(); errs = []
    p.on('pageerror', lambda e: errs.append(str(e)))
    p.on('console', lambda m: m.type == 'error' and 'net::ERR' not in m.text and errs.append(m.text))
    p.goto(BASE + page); p.wait_for_timeout(500)
    return ctx, p, errs

def check(p, errs, label):
    if errs: problems.append(f'{label}: JS error {errs}')
    sw = p.evaluate('document.documentElement.scrollWidth'); vw = p.evaluate('innerWidth')
    if sw > vw + 1: problems.append(f'{label}: page is {sw}px wide on a {vw}px screen (sideways scroll)')
    txt = p.evaluate('document.body.innerText + [...document.querySelectorAll("[placeholder],[title]")].map(e => e.placeholder + " " + e.title).join(" ")')
    raw = sorted(set(re.findall(r'\b(?:sr|sx|sd|sp)_[a-z_]+\b', txt)))
    if raw: problems.append(f'{label}: untranslated keys {raw}')

rows = lambda p: p.eval_on_selector_all('#rows tr', 'r => r.map(x => x.innerText)')
names = lambda p: p.eval_on_selector_all('#rows .sp-link b', 'r => r.map(x => x.textContent)')
def expect(cond, msg):
    if not cond: problems.append(msg)

with sync_playwright() as pw:
    br = pw.chromium.launch()
    for lang in ('kaa', 'en', 'uz', 'ru'):
        for width in (360, 1280):
            ctx, p, errs = open_page(br, 'students.html', lang, 'admin', width)
            check(p, errs, f'students {lang} {width}')
            # status tabs with counts; studying first
            chips = p.eval_on_selector_all('#sxChips [data-st]', 'b => b.map(x => [x.dataset.st, x.innerText])')
            expect([c[0] for c in chips][:2] == ['studying', 'graduated'], f'{lang} {width}: tabs {chips}')
            expect(any(c[0] == 'graduated' and c[1].strip().endswith('5') for c in chips), f'{lang}: graduated count not 5: {chips}')
            expect(len(rows(p)) == 4, f'{lang} {width}: studying shows {len(rows(p))} rows, not 4')
            p.screenshot(path=f'{OUT}/list-{lang}-{width}.png', full_page=True)
            # graduates view
            p.click('#sxChips [data-st=graduated]'); p.wait_for_timeout(200)
            check(p, errs, f'graduates {lang} {width}')
            expect(len(rows(p)) == 5, f'{lang} {width}: graduates rows {len(rows(p))}')
            body = p.inner_text('#listCard')
            expect('Grantova Madina' in body and 'Sınaq mámleketlik universiteti' in body or width == 360, f'{lang} {width}: university not shown for a graduate')
            if width == 360:
                expect(not p.is_visible('#fGender') and p.is_visible('#sxFiltBtn'), f'{lang}: filters not folded on a phone')
                p.click('#sxFiltBtn'); p.wait_for_timeout(100)
            expect(p.is_visible('#fGrad') and not p.is_visible('#fClass'), f'{lang} {width}: graduation-year filter not swapped in')
            if width == 360:
                p.select_option('#fGrad', '2025'); p.wait_for_timeout(150)
                expect(p.inner_text('#sxFiltN').strip() == '1', f'{lang}: filter button does not count the filter on')
                p.select_option('#fGrad', ''); p.wait_for_timeout(150)
            first = rows(p)[0]
            expect('2026' in first, f'{lang} {width}: graduates not newest first: {first[:80]}')
            p.screenshot(path=f'{OUT}/graduates-{lang}-{width}.png', full_page=True)
            ctx.close()

    # tiles filter; filters remembered after reload; missing information; gender; birthdays; CSV
    ctx, p, errs = open_page(br, 'students.html', 'en', 'admin', 1280)
    p.click('#sxChips [data-st=graduated]'); p.wait_for_timeout(150)
    p.click('.sx-tile[data-tk=res][data-tv=grant]'); p.wait_for_timeout(150)
    expect(names(p) == ['Grantova Madina'], f'grant tile: {names(p)}')
    expect(p.is_visible('#sxActive'), 'active-filter line not shown for a tile')
    p.click('.sx-tile[data-tk=res][data-tv=grant]'); p.wait_for_timeout(150)
    expect(len(rows(p)) == 5, 'grant tile did not switch off on a second click')
    p.click('.sx-tile[data-tk=res][data-tv=admitted]'); p.wait_for_timeout(150)
    expect(len(rows(p)) == 3, f'admitted tile: {len(rows(p))} rows, expected 3')
    p.click('#sxClear'); p.wait_for_timeout(150)
    expect(len(rows(p)) == 5 and not p.is_visible('#sxActive'), 'clear filters did not clear')
    p.select_option('#fGrad', '2025'); p.wait_for_timeout(150)
    expect(len(rows(p)) == 2, f'graduation year 2025: {len(rows(p))} rows')
    p.reload(); p.wait_for_timeout(600)
    expect(p.eval_on_selector('#fStatus', 'e => e.value') == 'graduated' and p.eval_on_selector('#fGrad', 'e => e.value') == '2025' and len(rows(p)) == 2,
           'filters not remembered after reload')
    p.click('#sxChips [data-st=studying]'); p.wait_for_timeout(150)
    p.select_option('#fMiss', 'phone'); p.wait_for_timeout(150)
    nm = names(p)
    expect('Sınaqov Bekzat' in nm and 'Testova Aygúl' not in nm, f'missing phone: {nm}')
    expect(p.query_selector('.sx-lack') is not None, 'missing items not named in the row')
    p.screenshot(path=f'{OUT}/missing-en.png', full_page=True)
    p.select_option('#fMiss', ''); p.select_option('#fGender', 'none'); p.wait_for_timeout(150)
    expect(names(p) == ['Ulgiev Aman'], f'gender "not set": {names(p)}')
    p.select_option('#fGender', '')
    expect(p.is_visible('#bdBtn') and p.inner_text('#bdDot').strip() == '1', 'birthday button or "this week" dot missing')
    p.click('#bdBtn'); p.wait_for_timeout(200)
    bd = p.inner_text('#bdList')
    expect('Testova Aygúl' in bd and 'Today' in bd and '16' in bd, f'birthdays list wrong: {bd[:200]}')
    check(p, errs, 'birthdays'); p.screenshot(path=f'{OUT}/birthdays-en.png')
    p.keyboard.press('Escape')
    p.click('#sxChips [data-st=graduated]'); p.wait_for_timeout(150)
    with p.expect_download() as dl: p.click('#dlBtn')
    csv = open(dl.value.path(), encoding='utf-8-sig').read()
    expect('Graduation year' in csv and 'Sınaq mámleketlik universiteti' in csv and 'Grant' in csv and '185.7' in csv, f'CSV missing graduate columns: {csv[:300]}')
    check(p, errs, 'tiles and filters'); ctx.close()

    # teacher (head of 11-A) on a phone: no admin buttons, no "missing phone" for classes they cannot see
    ctx, p, errs = open_page(br, 'students.html', 'kaa', 'teacher', 360)
    check(p, errs, 'teacher list')
    opts = p.eval_on_selector_all('#fMiss option', 'o => o.map(x => x.value)')
    expect('phone' in opts, f'class teacher should get the phone filter: {opts}')
    p.screenshot(path=f'{OUT}/teacher-kaa-360.png', full_page=True); ctx.close()

    # documents on the student page
    for lang, width in (('kaa', 1280), ('ru', 360), ('en', 360)):
        ctx, p, errs = open_page(br, f'student.html?id={U(1)}#personal', lang, 'admin', width)
        p.wait_for_timeout(300)
        check(p, errs, f'documents {lang} {width}')
        expect(p.query_selector('.sd-card') is not None and len(p.query_selector_all('.sd-row')) == 2, f'documents not listed ({lang} {width})')
        expect(p.query_selector('[data-sd=open]') is not None, 'admin cannot open documents')
        p.screenshot(path=f'{OUT}/documents-{lang}-{width}.png', full_page=True)
        if lang == 'kaa':
            p.click('[data-sd=add]'); p.wait_for_timeout(200)
            check(p, errs, 'documents dialog'); p.screenshot(path=f'{OUT}/documents-add-{lang}.png')
            p.click('#sdSave'); p.wait_for_timeout(150)
            expect(p.is_visible('#sdErr'), 'saving without a file gave no message')
            p.keyboard.press('Escape')
        ctx.close()
    # a graduate's page: Graduate card with university, result and DTM; last class and class teacher read from the import text
    for lang, width in (('en', 1280), ('kaa', 360)):
        ctx, p, errs = open_page(br, f'student.html?id={U(13)}', lang, 'admin', width); p.wait_for_timeout(300)
        check(p, errs, f'graduate page {lang} {width}')
        g = p.inner_text('.sp-grad') if p.query_selector('.sp-grad') else ''
        expect('Sınaq mámleketlik universiteti' in g and '185.7' in g and '11-A' in g and 'Muǵallimova' in g, f'graduate card ({lang} {width}): {g[:200]}')
        expect('klass basshısı' not in p.inner_text('#pane'), 'raw import text shown on the graduate page')
        p.screenshot(path=f'{OUT}/graduate-page-{lang}-{width}.png', full_page=True); ctx.close()
    ctx, p, errs = open_page(br, f'student.html?id={U(1)}#personal', 'en', 'teacher', 360)
    p.wait_for_timeout(300)
    expect(p.query_selector('.sd-card') is None, 'a teacher who is not the class head sees documents')
    check(p, errs, 'documents teacher'); ctx.close()
    br.close()

srv.shutdown()
if problems:
    print('\n'.join('FAIL  ' + x for x in problems)); sys.exit(1)
print('ALL PASSED (students page + documents). Screenshots:', OUT)
