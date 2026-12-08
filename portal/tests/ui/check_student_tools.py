"""Student tools, in headless Chrome with invented people and an invented timetable (the repository is public):
1) dashboard card "Today's lessons" (dash-today.js): student's class, current lesson, a substitute from changes.json,
   the next school day after lessons, a teacher's own lessons;
2) student page tab "DTM points" (student-dtm.js): saved field, points, target, what-if; no field → try one;
3) counsellor page (counsel.js, sql/64): student books a time, sees next steps; counsellor sees meetings and marks them.
4 languages, 360 px and 1280 px, no JS errors, no sideways scroll, no untranslated keys.
Usage: python3 portal/tests/ui/check_student_tools.py [output folder for screenshots]"""
import http.server, json, os, re, socketserver, sys, threading
from datetime import datetime, timedelta
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-tools'
os.makedirs(OUT, exist_ok=True)
U = lambda n: f'00000000-0000-0000-0000-{n:012d}'
A1, D1 = '00000000-0000-0000-0000-0000000000a1', '00000000-0000-0000-0000-0000000000d1'
WED = datetime(2026, 12, 9, 10, 5)     # a Wednesday in term, during lesson 2
SUBJ = {'Matematika': ['Matematika', 'Mathematics', 'Matematika', 'Математика', '#0b5f78'],
        'Fizika': ['Fizika', 'Physics', 'Fizika', 'Физика', '#1d4ed8'],
        'Inglis til': ['Ingliz tili', 'English', 'Ingliz tili', 'Английский язык', '#7c3aed'],
        'Biologiya': ['Biologiya', 'Biology', 'Biologiya', 'Биология', '#15803d']}
TT = {'date': '01.12.2026', 'bells': [['9:00', '9:45'], ['9:50', '10:35'], ['10:40', '11:25'], ['11:35', '12:20']], 'subj': SUBJ,
      'teachers': {'Testova A': ['testova-aygul', ['Testova Aygúl'] * 4], 'Sinaqov B': ['sinaqov-bekzat', ['Sınaqov Bekzat'] * 4],
                   'Misalova C': ['misalova-cholpan', ['Mısalova Sholpan'] * 4]},
      'classes': {'5-A': {'wed': {'1': [['Matematika', 'Testova A']], '2': [['Fizika', 'Sinaqov B']], '3': [['Inglis til', 'Misalova C']], '4': [['Biologiya', 'Sinaqov B']]},
                          'thu': {'1': [['Biologiya', 'Sinaqov B']], '2': [['Matematika', 'Testova A']]}},
                  '11-A': {'wed': {'2': [['Matematika', 'Testova A']]}}},
      'cal': {'terms': [['2', '2026-11-10', '2026-12-27'], ['3', '2027-01-11', '2027-03-19']], 'breaks': [['winter', '2026-12-28', '2027-01-10', ['Qısqı kanikul', 'Winter holiday', 'Qishki ta’til', 'Зимние каникулы']]],
              'off': [['2026-12-08', ['Konstituciya kúni', 'Constitution Day', 'Konstitutsiya kuni', 'День Конституции']]]}}
CHANGES = [{'d': '2026-12-09', 'k': 'sub', 'c': '5-A', 'p': 3, 't': 'Testova A', 'o': 'Misalova C'}]
NAT = 'Umumtaʼlim fanini bilish darajasi toʻgʻrisidagi milliy sertifikat'
CT = {'cols': {k: [v] * 4 for k, v in {'ma': 'Matematika', 'en': 'English', 'fiz': 'Fizika', 'kim': 'Ximiya', 'bio': 'Biologiya', 'tar': 'Tariyx', 'geo': 'Geografiya',
                                          'kaa': 'Qaraqalpaq tili', 'uz': 'Ózbek tili', 'ru': 'Rus tili', 'ielts': 'IELTS', 'sat': 'SAT'}.items()},
      'blocks': {k: [v] * 4 for k, v in {'ma': 'Matematika', 'fiz': 'Fizika', 'kim': 'Ximiya', 'bio': 'Biologiya', 'en': 'Shet tili', 'tar': 'Tariyx', 'geo': 'Geografiya',
                                            'ona': 'Ana tili', 'uzb': 'Ózbek tili', 'rus': 'Rus tili', 'huq': 'Huqıqtanıw'}.items()},
      'pairs': [['ma', 'fiz'], ['ma', 'en'], ['bio', 'kim']], 'classes': {}, 'dflt': {}, 'teachers': {}, 'short': {}}

def data(plan=True):
    classes = [{'id': 1, 'year_id': '2026/2027', 'name': '11-A', 'grade': 11, 'letter': 'A'}, {'id': 2, 'year_id': '2026/2027', 'name': '5-A', 'grade': 5, 'letter': 'A'}]
    st = [{'id': U(1), 'student_code': 'KQM-2024-0001', 'full_name': 'Testova Aygúl', 'status': 'studying', 'admission_year': 2024, 'current_class_id': 1,
           'profile_id': D1, 'gender': 'female', 'left_on': None, 'left_reason': None, 'import_key': None}]
    far = '2099-01-01'
    certs = [{'id': 1, 'student_id': U(1), 'subject': 'Matematika', 'cert_type': NAT, 'scope': 'national', 'level': 'A', 'result': '68', 'valid_from': '2026-05-01', 'valid_to': far},
             {'id': 2, 'student_id': U(1), 'subject': 'Fizika', 'cert_type': NAT, 'scope': 'national', 'level': 'B', 'result': '56', 'valid_from': '2026-05-01', 'valid_to': far},
             {'id': 3, 'student_id': U(1), 'subject': 'Tarix', 'cert_type': NAT, 'scope': 'national', 'level': 'C', 'result': '47', 'valid_from': '2026-05-01', 'valid_to': '2027-03-01'}]
    soon = (WED + timedelta(days=1)).replace(hour=14, minute=0)
    slots = [{'id': 1, 'cns_id': A1, 'starts_at': (WED - timedelta(days=1)).replace(hour=14).isoformat(), 'minutes': 20, 'place': 'Room 7', 'status': 'booked',
              'student_profile': D1, 'student_id': U(1), 'student_name': 'Testova Aygúl', 'student_class': '11-A', 'kind': 'uni', 'topic': 'Grant', 'booked_at': None,
              'cancel_note': None, 'next_steps': None, 'steps_at': None, 'created_at': '2026-12-01T00:00:00Z'},
             {'id': 2, 'cns_id': A1, 'starts_at': soon.isoformat(), 'minutes': 20, 'place': 'Room 7', 'status': 'open', 'student_profile': None, 'student_id': None,
              'student_name': None, 'student_class': None, 'kind': None, 'topic': None, 'booked_at': None, 'cancel_note': None, 'next_steps': None, 'steps_at': None, 'created_at': '2026-12-01T00:00:00Z'}]
    return {'academic_years': [{'id': '2026/2027', 'starts_on': '2026-09-02', 'ends_on': '2027-05-25', 'is_current': True}], 'classes': classes, 'students': st,
            'teacher_classes': [], 'enrollments': [], 'student_private': [], 'student_exam_certificates': certs, 'universities': [], 'uni_applications': [],
            'uni_letters': [], 'student_documents': [], 'student_identity': [], 'audit_log': [], 'student_notes': [], 'student_profile_extra': [], 'notifications': [],
            'announcements': [], 'events': [], 'forum_threads': [],
            'cert_plans': [{'student_id': U(1), 'block1': 'ma', 'block2': 'fiz', 'native': 'kaa'}] if plan else [],
            'cert_mock_scores': [{'mock_id': 1, 'student_id': U(1), 'score': 26}, {'mock_id': 2, 'student_id': U(1), 'score': 28}],
            'cert_mocks': [{'id': 1, 'group_id': 5, 'taken_on': '2026-11-01', 'max_score': 30}, {'id': 2, 'group_id': 5, 'taken_on': '2026-12-01', 'max_score': 30}],
            'cert_groups': [{'id': 5, 'subject': 'tar'}],
            'teachers': [{'slug': 'testova-aygul', 'profile_id': A1}],
            'cns_staff': [{'profile_id': A1, 'room': 'Room 7', 'about': 'Universitet hám grant boyınsha járdem beremen.', 'created_at': '2026-12-01T00:00:00Z'}],
            'cns_slots': slots}

RPC = """window.__RPCFN = {
  cns_is: () => window.__ROLE === 'admin',
  cns_me: () => window.__ROLE === 'student' ? [{ student_id: '%s', full_name: 'Testova Aygúl', class_name: '11-A', grade: 11 }] : [],
  cns_open_slots: () => window.__DATA.cns_slots.filter(s => s.status === 'open'),
  cns_my_meetings: () => window.__DATA.cns_slots.filter(s => s.student_profile === '%s').map(s => ({ ...s, status: 'done', next_steps: '1) IELTS sınaǵına jazıl', steps_at: '2026-12-08T10:00:00Z' })),
  cns_book: () => null, cns_slot_set: () => null, cns_set_steps: () => null, cns_cancel: () => null,
  member_cards: (a) => a.ids.map(id => ({ id, full_name: id === '%s' ? 'Alimbek Maslahatshı' : 'Kimdur' }))
};""" % (U(1), D1, A1)

FAKE = open(os.path.join(HERE, 'fake-supabase.js'), encoding='utf-8').read()
problems = []
class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
srv = socketserver.TCPServer(('127.0.0.1', 0), Quiet); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{port}/portal/'

def open_page(br, page, lang, role, width, when=WED, plan=True):
    ctx = br.new_context(viewport={'width': width, 'height': 860}, device_scale_factor=1, is_mobile=width <= 420, has_touch=width <= 420)
    ctx.add_init_script(f"window.__DATA = {json.dumps(data(plan), ensure_ascii=False)}; window.__ROLE = '{role}'; localStorage.setItem('portal-lang', '{lang}');" + RPC)
    ctx.route(re.compile(r'https://cdn\.jsdelivr\.net/npm/@supabase/.*'), lambda r: r.fulfill(body=FAKE, content_type='application/javascript'))
    ctx.route(re.compile(r'https://fonts\.(googleapis|gstatic)\.com/.*'), lambda r: r.abort())
    ctx.route(re.compile(r'.*/portal/data/students\.json.*'), lambda r: r.fulfill(body='{}', content_type='application/json'))
    ctx.route(re.compile(r'.*/portal/data/timetable\.json.*'), lambda r: r.fulfill(body=json.dumps(TT, ensure_ascii=False), content_type='application/json'))
    ctx.route(re.compile(r'.*/portal/data/cert-teachers\.json.*'), lambda r: r.fulfill(body=json.dumps(CT, ensure_ascii=False), content_type='application/json'))
    ctx.route(re.compile(r'.*/changes\.json.*'), lambda r: r.fulfill(body=json.dumps(CHANGES), content_type='application/json'))
    p = ctx.new_page(); errs = []
    p.clock.install(time=when)
    p.on('pageerror', lambda e: errs.append(str(e)))
    p.on('console', lambda m: m.type == 'error' and 'net::ERR' not in m.text and '404' not in m.text and errs.append(m.text))
    p.goto(BASE + page); p.wait_for_timeout(700)
    return ctx, p, errs

def check(p, errs, label):
    if errs: problems.append(f'{label}: JS error {errs}')
    sw = p.evaluate('document.documentElement.scrollWidth'); vw = p.evaluate('innerWidth')
    if sw > vw + 1: problems.append(f'{label}: page is {sw}px wide on a {vw}px screen (sideways scroll)')
    txt = p.evaluate('document.body.innerText + [...document.querySelectorAll("[placeholder],[title]")].map(e => e.placeholder + " " + e.title).join(" ")')
    raw = sorted(set(re.findall(r'\b(?:cs|sdm|db|sp|pr|tk_n)_[a-z_]+\b', txt)))
    if raw: problems.append(f'{label}: untranslated keys {raw}')
def expect(cond, msg):
    if not cond: problems.append(msg)

with sync_playwright() as pw:
    br = pw.chromium.launch()
    for lang in ('kaa', 'en', 'uz', 'ru'):
        for width in (360, 1280):
            # 1) dashboard: today's lessons for a student (class 5-A in the fake profile)
            ctx, p, errs = open_page(br, 'dashboard.html', lang, 'student', width)
            check(p, errs, f'dashboard {lang} {width}')
            expect(p.is_visible('#todayCard'), f'{lang} {width}: today card not shown')
            rows = p.eval_on_selector_all('#todayCard .ttd-row', 'r => r.map(x => x.className)')
            expect(len(rows) == 4, f'{lang} {width}: today card rows {rows}')
            expect('done' in rows[0] and 'now' in rows[1] and 'later' in rows[2], f'{lang} {width}: lesson states {rows}')
            body = p.inner_text('#todayCard')
            expect('Testova Aygúl' in body.split('\n')[-1] or 'Testova Aygúl' in body, f'{lang}: substitute teacher not shown')
            expect('30' in p.inner_text('#todayCard .ttd-row.now'), f'{lang}: minutes left not shown: {p.inner_text("#todayCard .ttd-row.now")}')
            expect(p.locator('#todayCard .ttd-chg').count() == 1, f'{lang}: "timetable changes" line missing')
            p.screenshot(path=f'{OUT}/today-{lang}-{width}.png', full_page=False)
            ctx.close()
        # after lessons: tomorrow
        ctx, p, errs = open_page(br, 'dashboard.html', lang, 'student', 1280, when=datetime(2026, 12, 9, 15, 0))
        check(p, errs, f'dashboard after school {lang}')
        expect(p.locator('#todayCard .ttd-row').count() == 2 and p.locator('#todayCard .ttd-row.later').count() == 2, f'{lang}: after school, tomorrow not shown')
        ctx.close()
        # Saturday before the winter holiday: first day after it, with the holiday named... (calendar: 26 Dec is Saturday)
        ctx, p, errs = open_page(br, 'dashboard.html', lang, 'student', 1280, when=datetime(2026, 12, 26, 9, 0))
        expect(p.locator('#todayCard .ttd-note').count() == 1, f'{lang}: weekend note missing')
        ctx.close()

        # 2) student page: DTM tab (saved field ma + fiz)
        for width in (360, 1280):
            ctx, p, errs = open_page(br, 'student.html#dtm', lang, 'student', width)
            p.wait_for_timeout(500)
            check(p, errs, f'dtm {lang} {width}')
            expect(p.locator('.sp-tabs [data-tab=dtm]').count() == 1, f'{lang} {width}: DTM tab missing for grade 11')
            big = p.inner_text('.sdm-big b') if p.locator('.sdm-big b').count() else ''
            # maths 68 → 93 · physics 56 → 56/65×63 = 54.28 · Qaraqalpaq none · maths compulsory 11 · history expires before admission → 0 = 158.28
            expect(big == '158.3', f'{lang} {width}: DTM points {big!r}, expected 158.3')
            expect(p.locator('.sdm-places li').count() == 5, f'{lang}: five places not listed')
            expect(p.locator('.sdm-warn').count() == 1, f'{lang}: expiring history certificate not warned')
            p.screenshot(path=f'{OUT}/dtm-{lang}-{width}.png', full_page=True)
            if width == 1280:
                p.fill('#sdmT', '165'); p.dispatch_event('#sdmT', 'change'); p.wait_for_timeout(150)
                expect('6.7' in p.inner_text('.sdm-goal'), f'{lang}: target 165 → need 6.7, got {p.inner_text(".sdm-goal")!r}')
                p.fill('#sdmT', '185'); p.dispatch_event('#sdmT', 'change'); p.wait_for_timeout(150)
                expect(p.locator('.sdm-goal.x').count() == 1, f'{lang}: target 185 should be out of reach by the test alone')
                p.click('.sdm summary >> nth=0'); p.select_option('#sdmWc', 'kaa'); p.fill('#sdmWv', '70'); p.wait_for_timeout(150)
                expect('+11' in p.inner_text('#sdmWr'), f'{lang}: what-if Qaraqalpaq 70 → +11, got {p.inner_text("#sdmWr")!r}')
            ctx.close()
        # no saved field: try one (kept on the device only)
        ctx, p, errs = open_page(br, 'student.html#dtm', lang, 'student', 360, plan=False)
        p.wait_for_timeout(400)
        check(p, errs, f'dtm no field {lang}')
        expect(p.locator('#sdmF').count() == 1 and p.locator('.sdm-big').count() == 0, f'{lang}: no-field picker not shown')
        p.select_option('#sdmF', 'ma|fiz'); p.wait_for_timeout(200)
        expect(p.locator('.sdm-big').count() == 1 and p.locator('.sdm-trying').count() == 1, f'{lang}: trying a field does not show points')
        expect(not any(w.get('name') == 'cert_plans' for w in (p.evaluate('window.__WRITES') or [])), f'{lang}: trying a field wrote to the database')
        ctx.close()

        # 3) counsellor page: student
        for width in (360, 1280):
            ctx, p, errs = open_page(br, 'counsel.html', lang, 'student', width)
            check(p, errs, f'counsel student {lang} {width}')
            expect(p.locator('.cs-time').count() == 1, f'{lang} {width}: free time not shown')
            expect('Alimbek Maslahatshı' in p.inner_text('#hero'), f'{lang}: counsellor card missing')
            p.click('.cs-time'); p.wait_for_timeout(150)
            expect(p.locator('dialog.cs-dlg .cs-kinds input').count() == 6, f'{lang}: topic choices missing')
            p.click('dialog.cs-dlg [value=exams] + .pill'); p.fill('dialog.cs-dlg [name=topic]', 'IELTS'); p.click('#bOk'); p.wait_for_timeout(250)
            calls = [c for c in (p.evaluate('window.__RPC') or []) if c['name'] == 'cns_book']
            expect(calls and calls[-1]['a'] == {'p_slot': 2, 'p_kind': 'exams', 'p_topic': 'IELTS'}, f'{lang}: booking call {calls}')
            p.screenshot(path=f'{OUT}/counsel-student-{lang}-{width}.png', full_page=True)
            p.goto(BASE + 'counsel.html#mine'); p.wait_for_timeout(500)
            check(p, errs, f'counsel mine {lang} {width}')
            expect('IELTS sınaǵına' in p.inner_text('#view'), f'{lang}: next steps not shown to the student')
            p.screenshot(path=f'{OUT}/counsel-mine-{lang}-{width}.png', full_page=True)
            ctx.close()
        # counsellor (admin account)
        for width in (360, 1280):
            ctx, p, errs = open_page(br, 'counsel.html', lang, 'admin', width)
            check(p, errs, f'counsel staff {lang} {width}')
            expect(p.locator('.cs-warnc .cs-slot').count() == 1, f'{lang} {width}: past booking not in "to mark"')
            expect(p.locator('#aSlot').count() == 1, f'{lang}: "open free times" button missing')
            p.click('.cs-warnc [data-set=done]'); p.wait_for_timeout(200)
            calls = [c for c in (p.evaluate('window.__RPC') or []) if c['name'] == 'cns_slot_set']
            expect(calls and calls[-1]['a'] == {'p_slot': 1, 'p_status': 'done'}, f'{lang}: mark done call {calls}')
            p.screenshot(path=f'{OUT}/counsel-staff-{lang}-{width}.png', full_page=True)
            p.click('#aSlot'); p.wait_for_timeout(150)
            expect(p.locator('dialog.cs-dlg [name=times]').count() == 1, f'{lang}: slot dialog missing')
            p.keyboard.press('Escape')
            p.goto(BASE + 'counsel.html#staff'); p.wait_for_timeout(500)
            check(p, errs, f'counsel staff tab {lang} {width}')
            expect(p.locator('#csOwn').count() == 1, f'{lang}: own card form missing for the counsellor')
            ctx.close()
        # teacher: own lessons on the dashboard (admin account joined to a teacher page in the fake data)
        ctx, p, errs = open_page(br, 'dashboard.html', lang, 'admin', 1280)
        check(p, errs, f'dashboard teacher {lang}')
        t = p.inner_text('#todayCard') if p.is_visible('#todayCard') else ''
        expect('11-A' in t and '5-A' in t, f'{lang}: teacher card should list 5-A and 11-A lessons: {t[:200]!r}')
        ctx.close()
    br.close()

print('\n'.join(problems) if problems else 'all checks passed')
print(f'screenshots: {OUT}')
sys.exit(1 if problems else 0)
