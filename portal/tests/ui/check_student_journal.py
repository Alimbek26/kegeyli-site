"""Student page tab "Journal" (student-journal.js, data from the PIIMA journal copy, sql/86), in headless Chrome with
invented pupils, teachers and grades (the repository is public). Checks: the student sees subject cards with averages,
absences and the summary; a subject opens its lessons and Back returns; the term picker works; a record that is not linked
and a viewer with no visible journal get a plain message; a failing table shows the Retry card and Retry recovers.
4 languages, 360 px and 1280 px, no JS errors, no sideways scroll, no raw label keys.
Usage: python3 portal/tests/ui/check_student_journal.py [output folder for screenshots]"""
import http.server, json, os, re, socketserver, sys, threading
from datetime import datetime
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-sjr'
os.makedirs(OUT, exist_ok=True)
U = lambda n: f'00000000-0000-0000-0000-{n:012d}'
D1 = '00000000-0000-0000-0000-0000000000d1'
NOW = datetime(2026, 12, 16, 10, 0)   # term 2

def data(linked=True, journals=True):
    lessons, marks = [], []
    subjects = [(11, 'Algebra', 'USTAZOVA ZARINA', [8, 9, 'nb', 10]), (12, 'Fizika', 'OQITIWSHIEV BEKBOL', [6, 'ex', 7]), (13, 'Tariyx', 'MISALOVA SHOLPAN', [5, 4])]
    lid = 500
    for jid, _, _, gs in subjects:
        for i, g in enumerate(gs):
            lid += 1
            lessons.append({'id': lid, 'journal_id': jid, 'date': f'2026-12-{i + 2:02d}', 'lesson_no': 1, 'term': 2, 'type_name': 'Sabaq',
                            'topic': f'Tema {i + 1}' if i else None, 'homework': 'Mashq 5' if i == 1 else None, 'max_score': 10})
            marks.append({'lesson_id': lid, 'piima_student_id': 9001, 'grade': None if g in ('nb', 'ex') else str(g), 'absent': g in ('nb', 'ex'), 'excused': g == 'ex'})
    lessons.append({'id': 900, 'journal_id': 11, 'date': '2026-10-01', 'lesson_no': 1, 'term': 1, 'type_name': 'Sabaq', 'topic': 'Old', 'homework': None, 'max_score': 10})
    marks.append({'lesson_id': 900, 'piima_student_id': 9001, 'grade': '2', 'absent': False, 'excused': False})
    return {'academic_years': [{'id': '2026/2027', 'starts_on': '2026-09-02', 'ends_on': '2027-05-25', 'is_current': True}],
            'classes': [{'id': 1, 'year_id': '2026/2027', 'name': '7-A', 'grade': 7, 'letter': 'A'}],
            'students': [{'id': U(1), 'student_code': 'KQM-2024-0001', 'full_name': 'Testova Aygúl', 'status': 'studying', 'admission_year': 2024,
                          'current_class_id': 1, 'profile_id': D1, 'gender': 'female', 'left_on': None, 'left_reason': None, 'import_key': None}],
            'teacher_classes': [], 'enrollments': [], 'student_private': [], 'student_exam_certificates': [], 'universities': [], 'uni_applications': [],
            'uni_letters': [], 'student_documents': [], 'student_identity': [], 'audit_log': [], 'student_notes': [], 'student_profile_extra': [],
            'notifications': [], 'cert_plans': [], 'cert_mock_scores': [], 'cert_mocks': [], 'cert_groups': [], 'teachers': [],
            'pj_students': [{'piima_id': 9001, 'student_id': U(1), 'class_id': 1, 'group_no': None, 'full_name': 'TESTOVA AYGUL'}] if linked else [],
            'pj_journals': [{'id': j, 'class_id': 1, 'class_name': '7-A', 'subject': s, 'teacher_name': t, 'group_no': 0} for j, s, t, _ in subjects] if journals else [],
            'pj_lessons': lessons, 'pj_marks': marks}

FAKE = open(os.path.join(HERE, 'fake-supabase.js'), encoding='utf-8').read()
problems = []
class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
srv = socketserver.TCPServer(('127.0.0.1', 0), Quiet); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{port}/portal/'

def open_page(br, lang, width, role='student', fail=None, **kw):
    ctx = br.new_context(viewport={'width': width, 'height': 860}, device_scale_factor=1, is_mobile=width <= 420, has_touch=width <= 420)
    ctx.add_init_script(f"window.__DATA = {json.dumps(data(**kw), ensure_ascii=False)}; window.__ROLE = '{role}'; localStorage.setItem('portal-lang', '{lang}');"
                        f"window.__TERR = {json.dumps(fail or {})};")
    ctx.route(re.compile(r'https://cdn\.jsdelivr\.net/npm/@supabase/.*'), lambda r: r.fulfill(body=FAKE, content_type='application/javascript'))
    ctx.route(re.compile(r'https://fonts\.(googleapis|gstatic)\.com/.*'), lambda r: r.abort())
    ctx.route(re.compile(r'.*/portal/data/.*\.json.*'), lambda r: r.fulfill(body='{}', content_type='application/json'))
    p = ctx.new_page(); errs = []
    p.clock.install(time=NOW)
    p.on('pageerror', lambda e: errs.append(str(e)))
    p.on('console', lambda m: m.type == 'error' and 'net::ERR' not in m.text and '404' not in m.text and errs.append(m.text))
    p.goto(BASE + 'student.html' + ('' if role == 'student' else f'?id={U(1)}') + '#journal'); p.wait_for_timeout(900)
    return ctx, p, errs

def check(p, errs, label):
    if errs: problems.append(f'{label}: JS error {errs}')
    sw = p.evaluate('document.documentElement.scrollWidth'); vw = p.evaluate('innerWidth')
    if sw > vw + 1: problems.append(f'{label}: page is {sw}px wide on a {vw}px screen (sideways scroll)')
    raw = sorted(set(re.findall(r'\b(?:sjr|jr|sp)_[a-z_]+\b', p.inner_text('body'))))
    if raw: problems.append(f'{label}: untranslated keys {raw}')
def expect(cond, msg):
    if not cond: problems.append(msg)

with sync_playwright() as pw:
    br = pw.chromium.launch()
    for lang in ('kaa', 'en', 'uz', 'ru'):
        for width in (360, 1280):
            L = f'{lang} {width}'
            ctx, p, errs = open_page(br, lang, width)
            check(p, errs, L)
            expect(p.locator('.sp-tabs [data-tab="journal"].on').count() == 1, f'{L}: Journal tab not shown/selected')
            cards = p.locator('#sjr .jr-subj')
            expect(cards.count() == 3, f'{L}: {cards.count()} subject cards, want 3')
            alg = p.inner_text('#sjr .jr-subj >> nth=0')
            expect('9.0' in alg, f'{L}: Algebra average (term 2 only) should be 9.0: {alg!r}')
            expect('Ustazova Zarina' in alg, f'{L}: teacher name not shown in normal case: {alg!r}')
            k = p.inner_text('#sjr .sjr-sum')
            expect('7.0' in k and '2' in k, f'{L}: summary wrong: {k!r}')   # (8+9+10+6+7+5+4)/7 = 7.0, 2 absences
            p.screenshot(path=f'{OUT}/student-{lang}-{width}.png', full_page=True)
            # open a subject, then back
            cards.nth(1).click(); p.wait_for_timeout(300)
            rows = p.locator('#sjr .jr-row')
            expect(rows.count() == 3, f'{L}: Fizika lessons {rows.count()}, want 3')
            expect(p.locator('#sjr .jr-g.nb.ex').count() == 1, f'{L}: excused absence chip missing')
            expect('Mashq 5' in p.inner_text('#sjr'), f'{L}: homework not shown')
            check(p, errs, L + ' subject')
            if width == 360: p.screenshot(path=f'{OUT}/subject-{lang}.png', full_page=True)
            p.click('#sjr [data-sjr="back"]'); p.wait_for_timeout(200)
            expect(p.locator('#sjr .jr-subj').count() == 3, f'{L}: Back did not return to the subjects')
            # whole year: the term-1 grade 2 counts
            p.select_option('#sjr [data-sjr="term"]', '0'); p.wait_for_timeout(200)
            expect('7.3' in p.inner_text('#sjr .jr-subj >> nth=0'), f'{L}: whole-year Algebra average should be 7.3')
            p.select_option('#sjr [data-sjr="term"]', '2')
            ctx.close()

        # teacher who sees no journal of this pupil; record not linked; failing table → Retry
        ctx, p, errs = open_page(br, lang, 1280, role='teacher', journals=False)
        check(p, errs, f'{lang} teacher no access')
        expect(p.locator('#sjr .empty').count() == 1 and p.locator('#sjr .jr-subj').count() == 0, f'{lang}: no-access message missing')
        ctx.close()
        ctx, p, errs = open_page(br, lang, 1280, role='admin', linked=False)
        check(p, errs, f'{lang} not linked')
        expect(p.locator('#sjr .empty').count() == 1, f'{lang}: not-linked message missing')
        ctx.close()
        ctx, p, errs = open_page(br, lang, 360, fail={'pj_marks': {'code': '57014', 'message': 'canceling statement due to statement timeout'}})
        check(p, errs, f'{lang} timeout')
        expect('canceling' not in p.inner_text('#sjr'), f'{lang}: raw database text shown')
        expect(p.locator('#sjr .jr-retry').count() == 1, f'{lang}: no Retry button')
        p.evaluate('window.__TERR = {}'); p.click('#sjr .jr-retry'); p.wait_for_timeout(500)
        expect(p.locator('#sjr .jr-subj').count() == 3, f'{lang}: Retry did not bring the subjects back')
        ctx.close()
    br.close()

print('\n'.join(problems) if problems else f'OK: student journal tab (screenshots in {OUT})')
sys.exit(1 if problems else 0)
