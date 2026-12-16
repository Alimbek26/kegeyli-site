"""Journal extras in headless Chrome with invented classes, teachers and pupils (the repository is public):
1) dashboard card "Homework" (dash-homework.js): a student on Wed 9 Dec 2026 15:00 sees Thursday's subjects in timetable order,
   Matematika = Algebra + Geometriya, "no homework noted", other recent homework folded below; no card for staff;
2) journal.html#abs (pj_abs_view, sql/90): reported absences with the "grade instead of NB" warning; the "NB without a
   report" part only when the answer lists head classes; period picker asks again;
3) journal.html#overview (pj_overview, sql/91), admin: class × subject table, weekly filling, grade spread with flags;
   the tab is not offered to teachers.
4 languages, 360 px and 1280 px, no JS errors, no sideways scroll, no raw label keys.
Usage: python3 portal/tests/ui/check_journal_more.py [output folder for screenshots]"""
import http.server, json, os, re, socketserver, sys, threading
from datetime import datetime
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-journal-more'
os.makedirs(OUT, exist_ok=True)
FAKE = open(os.path.join(HERE, 'fake-supabase.js'), encoding='utf-8').read()
problems = []
def expect(c, m):
    if not c: problems.append(m)

SUBJ = {'Matematika': ['Matematika', 'Mathematics', 'Matematika', 'Математика', '#0b7a8f'],
        'Biologiya': ['Biologiya', 'Biology', 'Biologiya', 'Биология', '#15803d'],
        'Fizika': ['Fizika', 'Physics', 'Fizika', 'Физика', '#1d4ed8'],
        'Texnologiya': ['Texnologiya', 'Technology', 'Texnologiya', 'Технология', '#555555']}
TT = {'date': '01.12.2026', 'bells': [['9:00', '9:45'], ['9:50', '10:35'], ['10:40', '11:25'], ['11:35', '12:20']], 'subj': SUBJ,
      'teachers': {'Testova A': ['testova-aygul', ['Testova Aygúl'] * 4]},
      'classes': {'5-A': {'wed': {'1': [['Matematika', 'Testova A']], '2': [['Fizika', 'Testova A']]},
                          'thu': {'1': [['Biologiya', 'Testova A']], '2': [['Matematika', 'Testova A']], '3': [['Texnologiya', 'Testova A']]}}},
      'cal': {'terms': [['2', '2026-11-10', '2026-12-27']], 'breaks': [], 'off': []}}
JOURNALS = [{'id': 21, 'class_id': 2, 'class_name': '5-A', 'subject': 'Algebra', 'teacher_name': 'TESTOVA AYGUL', 'teacher_slug': 'testova-aygul', 'group_no': 0, 'assessed': True},
            {'id': 22, 'class_id': 2, 'class_name': '5-A', 'subject': 'Geometriya', 'teacher_name': 'TESTOVA AYGUL', 'teacher_slug': 'testova-aygul', 'group_no': 0, 'assessed': True},
            {'id': 23, 'class_id': 2, 'class_name': '5-A', 'subject': 'Biologiya', 'teacher_name': 'SINAQOV BEKZAT', 'teacher_slug': 'sinaqov-bekzat', 'group_no': 0, 'assessed': True},
            {'id': 24, 'class_id': 2, 'class_name': '5-A', 'subject': 'Fizika', 'teacher_name': 'SINAQOV BEKZAT', 'teacher_slug': 'sinaqov-bekzat', 'group_no': 0, 'assessed': True},
            {'id': 25, 'class_id': 2, 'class_name': '5-A', 'subject': 'Ingliz tili', 'teacher_name': 'MISALOVA SHOLPAN', 'teacher_slug': 'misalova-sholpan', 'group_no': 2, 'assessed': True}]
LESSONS = [{'id': 1, 'journal_id': 21, 'date': '2026-12-08', 'lesson_no': 1, 'homework': 'ex 5', 'term': 2},
           {'id': 2, 'journal_id': 21, 'date': '2026-12-09', 'lesson_no': 1, 'homework': '§12, ex 7–9', 'term': 2},
           {'id': 3, 'journal_id': 22, 'date': '2026-12-04', 'lesson_no': 2, 'homework': None, 'term': 2},
           {'id': 4, 'journal_id': 23, 'date': '2026-12-09', 'lesson_no': 3, 'homework': 'p. 32, questions 1–4', 'term': 2},
           {'id': 5, 'journal_id': 24, 'date': '2026-12-09', 'lesson_no': 2, 'homework': 'Test review', 'term': 2},
           {'id': 6, 'journal_id': 25, 'date': '2026-12-09', 'lesson_no': 4, 'homework': 'GROUP 2 ONLY', 'term': 2}]
DATA = {'academic_years': [], 'classes': [], 'students': [], 'teacher_classes': [], 'enrollments': [], 'notifications': [], 'announcements': [],
        'events': [], 'forum_threads': [], 'student_exam_certificates': [], 'cert_plans': [], 'teachers': [], 'cns_staff': [], 'cns_slots': [],
        'pj_students': [{'piima_id': 9001, 'class_id': 2, 'full_name': 'TESTOVA AYGUL', 'group_no': 1}],
        'pj_journals': JOURNALS, 'pj_lessons': LESSONS, 'pj_marks': [], 'pj_gaps': [], 'pj_sync': [{'id': 1, 'finished_at': '2026-12-09T09:00:00Z', 'ok': True}]}
ABS = {'today': '2026-12-09', 'from': '2026-11-25', 'admin': True, 'heads': ['5-A'], 'subj': ['5-A'],
       'reported': [{'cls': '5-A', 'student': 'SINAQOVA MADINA', 'type': 'sick', 'from': '2026-12-08', 'to': '2026-12-10', 'days': 3, 'time': '', 'status': 'Approved', 'source': 'Website',
                     'graded': 2, 'graded_subj': [{'subject': 'Algebra', 'date': '2026-12-08'}, {'subject': 'Fizika', 'date': '2026-12-09'}]},
                    {'cls': '5-A', 'student': 'MISALOV DOSTON', 'type': 'family', 'from': '2026-12-14', 'to': '2026-12-14', 'days': 1, 'time': '', 'status': 'New', 'source': 'Telegram', 'graded': 0, 'graded_subj': []}],
       'unreported': [{'cls': '5-A', 'student': 'ORNEKOV ALISHER', 'date': '2026-12-07', 'nb': 4, 'excused': 1, 'lessons': 5}]}
OVER = {'term': 2, 'from': '2026-10-19', 'today': '2026-12-09',
        'cells': [{'cls': c, 'subject': s, 'avg': a, 'n': 40} for c, row in {'5-A': [9.1, 6.2, 4.4], '10-B': [7.5, 8.9, 5.8], '11-A': [8.6, 7.1, 9.4]}.items()
                  for s, a in zip(['Algebra', 'Fizika', 'Biologiya'], row)],
        'spread': [{'slug': 'testova-aygul', 'name': 'TESTOVA AYGUL', 'b': [0, 2, 8, 190], 'avg': 9.4, 'n': 200},
                   {'slug': 'sinaqov-bekzat', 'name': 'SINAQOV BEKZAT', 'b': [60, 50, 30, 20], 'avg': 5.6, 'n': 160},
                   {'slug': 'misalova-sholpan', 'name': 'MISALOVA SHOLPAN', 'b': [10, 40, 60, 50], 'avg': 7.4, 'n': 160}],
        'weeks': [{'slug': s, 'name': n, 'week': w, 'lessons': 10, 'topic': tp, 'gradable': 8, 'graded': g}
                  for s, n, vals in [('testova-aygul', 'TESTOVA AYGUL', [(10, 8), (9, 8), (10, 7)]), ('sinaqov-bekzat', 'SINAQOV BEKZAT', [(5, 2), (4, 1), (6, 3)])]
                  for w, (tp, g) in zip(['2026-11-23', '2026-11-30', '2026-12-07'], vals)]}

class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
srv = socketserver.TCPServer(('127.0.0.1', 0), Quiet); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{port}/portal/'

def open_page(br, page, lang, role, width, abs_=ABS):
    ctx = br.new_context(viewport={'width': width, 'height': 900}, device_scale_factor=1, is_mobile=width <= 420, has_touch=width <= 420)
    rpc = ("window.__RPCFN = { pj_abs_view: (a) => { window.__ABSARG = a; return " + json.dumps(abs_, ensure_ascii=False) + "; },"
           " pj_overview: (a) => { window.__OVARG = a; return " + json.dumps(OVER, ensure_ascii=False) + "; } };")
    ctx.add_init_script(f"window.__DATA = {json.dumps(DATA, ensure_ascii=False)}; window.__ROLE = '{role}'; localStorage.setItem('portal-lang', '{lang}');" + rpc)
    ctx.route(re.compile(r'https://cdn\.jsdelivr\.net/npm/@supabase/.*'), lambda r: r.fulfill(body=FAKE, content_type='application/javascript'))
    ctx.route(re.compile(r'https://fonts\.(googleapis|gstatic)\.com/.*'), lambda r: r.abort())
    ctx.route(re.compile(r'.*/portal/data/timetable\.json.*'), lambda r: r.fulfill(body=json.dumps(TT, ensure_ascii=False), content_type='application/json'))
    ctx.route(re.compile(r'.*/changes\.json.*'), lambda r: r.fulfill(body='[]', content_type='application/json'))
    p = ctx.new_page(); errs = []
    p.clock.install(time=datetime(2026, 12, 9, 15, 0))
    p.on('pageerror', lambda e: errs.append(str(e)))
    p.on('console', lambda m: m.type == 'error' and 'net::ERR' not in m.text and '404' not in m.text and 'Failed to load resource' not in m.text and errs.append(m.text))
    p.goto(BASE + page); p.wait_for_timeout(900)
    return ctx, p, errs

def check(p, errs, label):
    if errs: problems.append(f'{label}: JS error {errs[:2]}')
    if p.evaluate('document.documentElement.scrollWidth') > p.evaluate('innerWidth') + 1: problems.append(f'{label}: sideways scroll')
    if re.search(r'\b(jr|jo)_[a-z_]+\b', p.inner_text('body')): problems.append(f'{label}: raw label key on the page')

with sync_playwright() as pw:
    br = pw.chromium.launch(**({'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}))
    for lang in ('kaa', 'en', 'uz', 'ru'):
        for width in (360, 1280):
            tag = f'{lang}-{width}'
            # 1) homework card
            ctx, p, errs = open_page(br, 'dashboard.html', lang, 'student', width)
            card = p.query_selector('#hwCard')
            expect(card and card.is_visible(), f'{tag}: homework card not shown')
            if card and card.is_visible():
                rows = [r.inner_text() for r in p.query_selector_all('#hwCard .hwk-row')]
                expect(len(rows) == 3, f'{tag}: expected 3 subjects for Thursday, got {len(rows)}')
                if len(rows) == 3:
                    expect('p. 32' in rows[0], f'{tag}: biology homework first')
                    expect('§12, ex 7–9' in rows[1] and 'Geometriya' in rows[1] and 'ex 5' not in rows[1], f'{tag}: maths = latest algebra + geometry')
                    expect('GROUP 2 ONLY' not in p.inner_text('#hwCard'), f'{tag}: other group’s journal shown')
                expect('Test review' in (p.text_content('#hwCard details') if p.query_selector('#hwCard details') else ''), f'{tag}: physics not in "other subjects"')
                expect(p.query_selector('#hwCard a[href="journal.html"]') is not None, f'{tag}: no link to the journal')
            p.screenshot(path=f'{OUT}/{tag}-dashboard.png', full_page=True)
            check(p, errs, f'{tag} dashboard'); ctx.close()
            # 2) absences tab (admin)
            ctx, p, errs = open_page(br, 'journal.html#abs', lang, 'admin', width)
            v = p.inner_text('#view')
            expect('Sinaqova Madina' in v or 'SINAQOVA MADINA' in v, f'{tag}: reported pupil missing')
            expect(p.query_selector('.jr-absr.warn .jr-absw') is not None and 'Algebra' in v, f'{tag}: "grade instead of NB" warning missing')
            expect('Ornekov Alisher' in v or 'ORNEKOV ALISHER' in v, f'{tag}: unreported NB missing')
            p.select_option('#absDays', '30'); p.wait_for_timeout(300)
            expect(p.evaluate('window.__ABSARG && window.__ABSARG.p_days') == 30, f'{tag}: period not asked again')
            p.screenshot(path=f'{OUT}/{tag}-absences.png', full_page=True)
            check(p, errs, f'{tag} absences'); ctx.close()
            # 3) overview (admin)
            ctx, p, errs = open_page(br, 'journal.html#overview', lang, 'admin', width)
            expect(len(p.query_selector_all('.jo-heat tbody tr')) == 3, f'{tag}: heat table rows')
            expect(p.query_selector('.jo-heat td.g2') is not None, f'{tag}: low average not marked')
            expect(len(p.query_selector_all('.jo-fill tbody tr')) == 2, f'{tag}: fill table rows')
            first = p.query_selector('.jo-fill tbody tr th')
            expect(first and 'sinaqov' in first.inner_text().lower(), f'{tag}: lowest filling not first')
            expect(len(p.query_selector_all('.jo-sr')) == 3 and len(p.query_selector_all('.jo-sr .badge')) == 2, f'{tag}: spread rows / flags')
            p.screenshot(path=f'{OUT}/{tag}-overview.png', full_page=True)
            check(p, errs, f'{tag} overview'); ctx.close()
    # teachers: no overview tab; no homework card for staff; no unreported part without head classes
    ctx, p, errs = open_page(br, 'journal.html#abs', 'en', 'teacher', 1280, abs_={**ABS, 'admin': False, 'heads': [], 'unreported': []})
    expect(not p.query_selector('#tabs a[href="#overview"]'), 'teacher: overview tab offered')
    expect(len(p.query_selector_all('#view section.card')) == 1, 'teacher without own class: "NB without a report" part shown')
    check(p, errs, 'teacher absences'); ctx.close()
    ctx, p, errs = open_page(br, 'dashboard.html', 'en', 'teacher', 1280)
    expect(not (p.query_selector('#hwCard') and p.query_selector('#hwCard').is_visible()), 'teacher: homework card shown')
    check(p, errs, 'teacher dashboard'); ctx.close()
    br.close()

srv.shutdown()
print('\n'.join(problems) if problems else f'journal extras OK (screenshots in {OUT})')
sys.exit(1 if problems else 0)
