"""Teacher page tab "Journal" (teacher-journal.js, data from the PIIMA journal copy, sql/86), in headless Chrome with invented
classes and grades (the repository is public; the teacher comes from the public portal/data/teachers.json). Checks: the teacher
sees the tab on their own profile with a summary, one card per journal (average, no-topic and gap badges), the no-topic and gap
lists; the term picker; an admin sees the tab on any teacher; a student does not see it; no journals → plain message;
a failing table → Retry card → Retry recovers. 4 languages, 360 px and 1280 px, no JS errors, no sideways scroll, no raw keys.
Usage: python3 portal/tests/ui/check_teacher_journal.py [output folder for screenshots]"""
import http.server, json, os, re, socketserver, sys, threading
from datetime import datetime
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-tjr'
os.makedirs(OUT, exist_ok=True)
TJ = json.load(open(os.path.join(ROOT, 'portal/data/teachers.json'), encoding='utf-8'))
SLUG = TJ['teachers'][1]['slug']
C1 = '00000000-0000-0000-0000-0000000000c1'
NOW = datetime(2026, 12, 16, 10, 0)   # term 2

def data(journals=True):
    js = [{'id': 21, 'class_id': 1, 'class_name': '7-A', 'subject': 'Algebra', 'group_no': 0, 'teacher_slug': SLUG},
          {'id': 22, 'class_id': 2, 'class_name': '10-B', 'subject': 'Algebra', 'group_no': 1, 'teacher_slug': SLUG}] if journals else []
    lessons, marks, lid = [], [], 700
    for jid, grades in ((21, [[8, 9, 'nb'], [10, 7], [6]]), (22, [[9, 9], [8, 'ex']])):
        for i, gs in enumerate(grades):
            lid += 1
            lessons.append({'id': lid, 'journal_id': jid, 'date': f'2026-12-{i + 2:02d}', 'lesson_no': 1, 'term': 2, 'type_name': 'Sabaq',
                            'topic': None if (jid == 21 and i == 2) else f'Tema {i + 1}', 'max_score': 10})
            for k, g in enumerate(gs):
                marks.append({'lesson_id': lid, 'piima_student_id': 9000 + k, 'grade': None if g in ('nb', 'ex') else str(g), 'absent': g in ('nb', 'ex'), 'excused': g == 'ex'})
    lessons.append({'id': 799, 'journal_id': 21, 'date': '2026-10-05', 'lesson_no': 1, 'term': 1, 'type_name': 'Sabaq', 'topic': None, 'max_score': 10})
    gaps = [{'id': 1, 'journal_id': 22, 'class_id': 2, 'date': '2026-12-03', 'kind': 2, 'lesson_type': 'Sabaq', 'note': None}]
    return {'teachers': [{'slug': SLUG, 'profile_id': C1}], 'teacher_contacts': [], 'staff_records': [], 'notifications': [],
            'pj_journals': js, 'pj_lessons': lessons, 'pj_marks': marks, 'pj_gaps': gaps}

FAKE = open(os.path.join(HERE, 'fake-supabase.js'), encoding='utf-8').read()
problems = []
class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
srv = socketserver.TCPServer(('127.0.0.1', 0), Quiet); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{port}/portal/'

def open_page(br, lang, width, role='teacher', fail=None, own=True, **kw):
    ctx = br.new_context(viewport={'width': width, 'height': 860}, device_scale_factor=1, is_mobile=width <= 420, has_touch=width <= 420)
    ctx.add_init_script(f"window.__DATA = {json.dumps(data(**kw), ensure_ascii=False)}; window.__ROLE = '{role}'; localStorage.setItem('portal-lang', '{lang}');"
                        f"window.__TERR = {json.dumps(fail or {})};")
    ctx.route(re.compile(r'https://cdn\.jsdelivr\.net/npm/@supabase/.*'), lambda r: r.fulfill(body=FAKE, content_type='application/javascript'))
    ctx.route(re.compile(r'https://fonts\.(googleapis|gstatic)\.com/.*'), lambda r: r.abort())
    p = ctx.new_page(); errs = []
    p.clock.install(time=NOW)
    p.on('pageerror', lambda e: errs.append(str(e)))
    p.on('console', lambda m: m.type == 'error' and 'net::ERR' not in m.text and '404' not in m.text and errs.append(m.text))
    p.goto(BASE + ('teacher.html' if own else f'teacher.html?s={SLUG}') + '#journal'); p.wait_for_timeout(1000)
    return ctx, p, errs

def check(p, errs, label):
    if errs: problems.append(f'{label}: JS error {errs}')
    sw = p.evaluate('document.documentElement.scrollWidth'); vw = p.evaluate('innerWidth')
    if sw > vw + 1: problems.append(f'{label}: page is {sw}px wide on a {vw}px screen (sideways scroll)')
    raw = sorted(set(re.findall(r'\b(?:tjr|jr|te)_[a-z_]+\b', p.inner_text('body'))))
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
            expect(p.locator('.sp-tabs [data-tab="journal"].on').count() == 1, f'{L}: Journal tab not shown/selected on own profile')
            cards = p.locator('#tjr .jr-subj')
            expect(cards.count() == 2, f'{L}: {cards.count()} journal cards, want 2')
            c1 = p.inner_text('#tjr .jr-subj >> nth=0')
            expect('7-A' in c1 and '8.0' in c1, f'{L}: 7-A card wrong (want average 8.0): {c1!r}')   # (8+9+10+7+6)/5
            expect(p.locator('#tjr .jr-subj >> nth=0').locator('.badge.rejected').count() == 1, f'{L}: no-topic badge missing on 7-A')
            expect(p.locator('#tjr .jr-subj >> nth=1').locator('.badge.rejected').count() == 1, f'{L}: gap badge missing on 10-B')
            expect(p.get_attribute('#tjr .jr-subj >> nth=0', 'href') == 'journal.html#j/21', f'{L}: card does not open the journal')
            s = p.inner_text('#tjr .tjr-sum')
            expect('8.3' in s, f'{L}: summary average should be 8.3 (8,9,10,7,6,9,9,8): {s!r}')
            expect(p.locator('#tjr details.tjr-list').count() == 2, f'{L}: no-topic and gap lists missing')
            p.screenshot(path=f'{OUT}/teacher-{lang}-{width}.png', full_page=True)
            # whole year: the term-1 lesson without a topic counts too
            p.select_option('#tjr [data-tjr="term"]', '0'); p.wait_for_timeout(200)
            expect(p.inner_text('#tjr details.tjr-list >> nth=0').count('\n') >= 1 and '2' in p.inner_text('#tjr details.tjr-list summary >> nth=0'), f'{L}: whole year should list 2 lessons without topic')
            p.select_option('#tjr [data-tjr="term"]', '2')
            ctx.close()
        # admin on any teacher: tab shown; student: no tab
        ctx, p, errs = open_page(br, lang, 1280, role='admin', own=False)
        check(p, errs, f'{lang} admin')
        expect(p.locator('#tjr .jr-subj').count() == 2, f'{lang}: admin does not see the journal tab')
        ctx.close()
        ctx, p, errs = open_page(br, lang, 1280, role='student', own=False)
        check(p, errs, f'{lang} student')
        expect(p.locator('.sp-tabs [data-tab="journal"]').count() == 0, f'{lang}: student sees the teacher journal tab')
        ctx.close()
        # no journals; failing table → Retry
        ctx, p, errs = open_page(br, lang, 360, journals=False)
        check(p, errs, f'{lang} none')
        expect(p.locator('#tjr .empty').count() == 1, f'{lang}: no-journals message missing')
        ctx.close()
        ctx, p, errs = open_page(br, lang, 360, fail={'pj_marks': {'code': '57014', 'message': 'canceling statement due to statement timeout'}})
        check(p, errs, f'{lang} timeout')
        expect('canceling' not in p.inner_text('#tjr') and p.locator('#tjr .jr-retry').count() == 1, f'{lang}: timeout card wrong')
        p.evaluate('window.__TERR = {}'); p.click('#tjr .jr-retry'); p.wait_for_timeout(600)
        expect(p.locator('#tjr .jr-subj').count() == 2, f'{lang}: Retry did not bring the journals back')
        ctx.close()
    br.close()

print('\n'.join(problems) if problems else f'OK: teacher journal tab (screenshots in {OUT})')
sys.exit(1 if problems else 0)
