"""Renders portal pages with sample data in headless Chrome: 4 languages, phone (360 px) and desktop width.
Fails on JavaScript errors, sideways scrolling on phones, or untranslated labels.
Usage: python3 portal/tests/ui/check_pages.py [output folder for screenshots]"""
import http.server, json, os, re, socketserver, sys, threading
from datetime import date, timedelta
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots'
os.makedirs(OUT, exist_ok=True)
def build_sample():
    """Invented students (never real names: this repository is public). 17 classes x 22 students."""
    import random
    rnd = random.Random(7)
    sur = ['Testov', 'Úlgiev', 'Mısalov', 'Sınaqov', 'Jańabergenov', 'Orınbaev', 'Ǵayratdinov', 'Qutlımuratov', 'Erejepov',
           'Nurlanov', 'Tóreniyazov', 'Allamuratov', 'Seytmuratov', 'Xojaniyazov', 'Dáwletov', 'Ámetov']
    boys = ['Aziz', 'Erjan', 'Bekbol', 'Nurlan', 'Ánwar', 'Dáwran', 'Islam', 'Muxammed', 'Ǵalımjan', 'Sanjar']
    girls = ['Aygúl', 'Nargúl', 'Dana', 'Gúlnara', 'Ámiyre', 'Sevara', 'Zarina', 'Áziza', 'Biybiraysa', 'Malika']
    classes, students, n = [], [], 0
    for cid, name in enumerate(['5-A', '5-B', '6-A', '6-B', '7-A', '7-B', '7-C', '8-A', '8-B', '9-A', '9-B', '9-C',
                                '10-A', '10-B', '10-C', '11-A', '11-B'], 1):
        g, l = name.split('-')
        classes.append({'id': cid, 'year_id': '2026/2027', 'name': name, 'grade': int(g), 'letter': l})
        for i in range(22):
            n += 1
            girl = rnd.random() < .5
            full = f"{rnd.choice(sur)}{'a' if girl else ''} {rnd.choice(girls if girl else boys)}"
            if name == '5-A' and i == 0: full = 'Testova Aygúl'
            if name == '6-B' and i == 0: full = 'Qutlımuratova Gúlnara'
            students.append({'id': f'00000000-0000-0000-0000-{n:012d}', 'student_code': f'KQM-2026-{n:04d}', 'full_name': full,
                             'search_key': None, 'status': 'graduated' if n % 97 == 0 else 'on_leave' if n % 131 == 0 else 'studying',
                             'admission_year': 2024 if n % 5 == 0 else None, 'current_class_id': cid,
                             'profile_id': '00000000-0000-0000-0000-0000000000d1' if n in (2, 10) else None})
    return json.dumps({'academic_years': [{'id': '2026/2027', 'starts_on': '2026-09-02', 'ends_on': '2027-05-25', 'is_current': True}],
                       'classes': classes, 'students': students,
                       'telegram_links': [],
                       'teacher_classes': [{'profile_id': '00000000-0000-0000-0000-0000000000c1', 'class_id': 10, 'role': 'head'}],
                       'enrollments': [{'id': 1, 'student_id': students[0]['id'], 'class_id': 1, 'from_date': '2026-09-02', 'to_date': None, 'reason': 'imported'}],
                       'student_private': [{'student_id': students[0]['id'], 'birth_date': '2015-03-04', 'phone': '+998 90 000 00 00', 'address': 'Kegeyli, Test kóshesi 1',
                         'guardian1_name': 'Testova Gúlnaz', 'guardian1_relation': 'anası', 'guardian1_phone': '+998 91 000 00 00', 'guardian2_name': None,
                         'guardian2_relation': None, 'guardian2_phone': None, 'previous_school': None, 'notes': None, 'consent_on': '2026-09-05',
                         'consent_by': 'Testova Gúlnaz', 'updated_at': '2026-12-05T08:00:00Z'}],
                       'teachers': [{'slug': json.load(open(os.path.join(ROOT, 'portal/data/teachers.json'), encoding='utf-8'))['teachers'][1]['slug'], 'profile_id': '00000000-0000-0000-0000-0000000000c1'},
                                    {'slug': json.load(open(os.path.join(ROOT, 'portal/data/teachers.json'), encoding='utf-8'))['leaders'][2]['slug'], 'profile_id': '00000000-0000-0000-0000-0000000000a1'}],
                       'teacher_contacts': [{'slug': json.load(open(os.path.join(ROOT, 'portal/data/teachers.json'), encoding='utf-8'))['teachers'][1]['slug'], 'phone': '+998900000009', 'tg': 'test_teacher'}],
                       'student_accounts': [{'id': '00000000-0000-0000-0000-0000000000e1', 'full_name': 'Aygúl Testova', 'class_name': '5-A', 'created_at': '2026-12-04T10:00:00Z', 'role': 'student'},
                                            {'id': '00000000-0000-0000-0000-0000000000e2', 'full_name': 'Gúlnara Qutlımuratova', 'class_name': '6-B', 'created_at': '2026-12-05T09:00:00Z', 'role': 'student'}],
                       'student_profile_extra': [{'student_id': students[0]['id'], 'photo_path': None, 'goal_countries': ['USA', 'South Korea'], 'goal_universities': 'Inha (Tashkent), KAIST',
                         'goal_major': 'Computer science', 'goal_career': 'Programmist', 'exam_plans': 'IELTS 7.0 — 2027 mart', 'olympiad_subjects': ['Matematika', 'Informatika'],
                         'clubs': 'Robototexnika', 'sports': 'Shaxmat', 'hobbies': None, 'languages': 'Qaraqalpaq, ózbek, inglis (B2)', 'volunteering': None,
                         'student_telegram': '@test_student', 'student_email': 'test@example.com', 'parent_telegram': None, 'updated_at': '2026-12-06T10:00:00Z'}],
                       'student_notes': [{'id': 1, 'student_id': students[0]['id'], 'author_id': '00000000-0000-0000-0000-0000000000a1', 'kind': 'meeting', 'body': 'Ata-anası menen sóylesildi: IELTS ushın qosımsha sabaqlar.', 'created_at': '2026-12-05T09:00:00Z'},
                                         {'id': 2, 'student_id': students[0]['id'], 'author_id': '00000000-0000-0000-0000-0000000000c1', 'kind': 'concern', 'body': 'Matematikadan bahaları túsip ketti.', 'created_at': '2026-12-04T09:00:00Z'}],
                       'universities': [{'id': 1, 'name': 'Inha University in Tashkent', 'country': 'Uzbekistan', 'city': 'Tashkent', 'website': 'https://inha.uz'},
                                        {'id': 2, 'name': 'KAIST', 'country': 'South Korea', 'city': 'Daejeon', 'website': None},
                                        {'id': 3, 'name': 'Nazarbayev University', 'country': 'Kazakhstan', 'city': 'Astana', 'website': None},
                                        {'id': 4, 'name': 'Westminster International University in Tashkent', 'country': 'Uzbekistan', 'city': 'Tashkent', 'website': None}],
                       'uni_applications': [
                         {'id': 11, 'student_id': students[0]['id'], 'university_id': 1, 'program': 'Computer Science', 'intake_year': 2027, 'round': 'regular', 'category': 'safety', 'stage': 'preparing', 'deadline': (date.today() + timedelta(days=5)).isoformat(), 'submitted_on': None, 'decision_on': None, 'scholarship_amount': None, 'scholarship_currency': None, 'scholarship_note': None, 'portal_url': None,
                          'checklist': [{'k': 'form', 'done': True}, {'k': 'transcript', 'done': True}, {'k': 'passport', 'done': False}, {'k': 'tests', 'done': False}], 'notes': None, 'checked_at': None, 'created_at': '2026-12-01T10:00:00Z', 'updated_at': '2026-12-06T10:00:00Z'},
                         {'id': 12, 'student_id': students[0]['id'], 'university_id': 2, 'program': 'Electrical Engineering', 'intake_year': 2027, 'round': 'scholarship', 'category': 'reach', 'stage': 'submitted', 'deadline': '2026-11-20', 'submitted_on': '2026-11-18', 'decision_on': None, 'scholarship_amount': None, 'scholarship_currency': None, 'scholarship_note': None, 'portal_url': None,
                          'checklist': [], 'notes': None, 'checked_at': '2026-12-02T10:00:00Z', 'created_at': '2026-11-01T10:00:00Z', 'updated_at': '2026-12-02T10:00:00Z'},
                         {'id': 13, 'student_id': students[0]['id'], 'university_id': 3, 'program': 'Mathematics', 'intake_year': 2027, 'round': 'early', 'category': 'match', 'stage': 'offer', 'deadline': '2026-11-01', 'submitted_on': '2026-10-28', 'decision_on': '2026-12-01', 'scholarship_amount': 12000, 'scholarship_currency': 'USD', 'scholarship_note': '100% oqıw tólemi', 'portal_url': None,
                          'checklist': [], 'notes': None, 'checked_at': '2026-12-03T10:00:00Z', 'created_at': '2026-10-01T10:00:00Z', 'updated_at': '2026-12-03T10:00:00Z'},
                         {'id': 14, 'student_id': students[1]['id'], 'university_id': 4, 'program': 'Business', 'intake_year': 2027, 'round': 'regular', 'category': 'match', 'stage': 'considering', 'deadline': (date.today() + timedelta(days=20)).isoformat(), 'submitted_on': None, 'decision_on': None, 'scholarship_amount': None, 'scholarship_currency': None, 'scholarship_note': None, 'portal_url': None,
                          'checklist': [{'k': 'form', 'done': False}], 'notes': None, 'checked_at': None, 'created_at': '2026-12-05T10:00:00Z', 'updated_at': '2026-12-05T10:00:00Z'}],
                       'uni_letters': [{'id': 21, 'student_id': students[0]['id'], 'teacher_id': '00000000-0000-0000-0000-0000000000a1', 'universities': 'KAIST, Nazarbayev University', 'due_date': (date.today() + timedelta(days=10)).isoformat(),
                                        'message': 'Matematika olimpiadasınıń wálayat jeńimpazıman.', 'status': 'requested', 'teacher_note': None, 'letter_file': None, 'created_at': '2026-12-05T10:00:00Z', 'updated_at': '2026-12-05T10:00:00Z'}],
                       'notifications': [{'id': 1, 'kind': 'task_new', 'title': 'Test tapsırma', 'link': 'tasks.html#t1', 'created_at': '2026-12-06T08:00:00Z', 'read_at': None},
                                         {'id': 2, 'kind': 'report_approved', 'title': 'Test esabat', 'link': 'reports.html#r1', 'created_at': '2026-12-05T08:00:00Z', 'read_at': '2026-12-05T09:00:00Z'}],
                       'audit_log': [{'id': 1, 'at': '2026-12-05T07:00:00Z', 'actor': None, 'actor_name': 'Alimbek Jumamuratov', 'table_name': 'students',
                         'row_id': students[0]['id'], 'action': 'UPDATE', 'changed': {'status': ['on_leave', 'studying']}}]}, ensure_ascii=False)
# public facts for the profile page (data/students.json is made by the site build); invented student, invented numbers
PUBJSON = json.dumps({'subj': {'ma': [['Matematika', 'Mathematics', 'Matematika', 'Математика'], '#0b7a8f', 'MA'], 'en': [['Inglis tili', 'English', 'Ingliz tili', 'Английский'], '#7c3aed', 'EN']},
  'heads': {'5-A': {'n': ['Muǵallimova Gúlnara'] * 4, 'sub': 'mugallimova-gulnara'}},
  'students': {'Testova Aygúl': {'sub': 'classes/5-a/testova-aygul/', 'c': '5-A', 'ph': '', 'test': {'date': '2026-11-02', 'g': 5, 't': 78.4, 'ok': 31, 'qn': 40,
    's': {'en': 86, 'ma': 70.8}, 'rank': 3, 'n': 22, 'cavg': 61.2, 'gavg': 58.9, 'savg': {'en': [64.1, 60.2], 'ma': [58.3, 57.6]}},
    'ach': [{'e': '🥇', 't': ['Test olimpiadası — 1-orın', 'Test Olympiad — 1st place', 'Test olimpiadasi — 1-o‘rin', 'Тестовая олимпиада — 1 место'],
             'd': ['Mısal jetiskenlik', 'Sample achievement', 'Namuna yutuq', 'Пример достижения'], 'date': '2026-11-20', 'link': None}]}}}, ensure_ascii=False)
DATA = build_sample()
FAKE = open(os.path.join(HERE, 'fake-supabase.js'), encoding='utf-8').read()
LANGS = ['kaa', 'en', 'uz', 'ru']
problems = []

class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
srv = socketserver.TCPServer(('127.0.0.1', 0), Quiet); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{port}/portal/'

WX = json.dumps({'current': {'temperature_2m': -3.4, 'weather_code': 71, 'is_day': 1}, 'daily': {'temperature_2m_max': [1.2], 'temperature_2m_min': [-7.8]}})

def open_page(browser, page_name, lang, role, width):
    # phone widths behave like a real phone (touch screen), so touch-only styles are tested too
    ctx = browser.new_context(viewport={'width': width, 'height': 780}, device_scale_factor=1, is_mobile=width <= 420, has_touch=width <= 420)
    ctx.add_init_script(f"window.__DATA = {DATA}; window.__ROLE = '{role}'; localStorage.setItem('portal-lang', '{lang}');")
    ctx.route(re.compile(r'https://cdn\.jsdelivr\.net/npm/@supabase/.*'), lambda r: r.fulfill(body=FAKE, content_type='application/javascript'))
    ctx.route(re.compile(r'https://fonts\.(googleapis|gstatic)\.com/.*'), lambda r: r.abort())
    ctx.route(re.compile(r'.*/portal/data/students\.json.*'), lambda r: r.fulfill(body=PUBJSON, content_type='application/json'))
    ctx.route(re.compile(r'https://api\.open-meteo\.com/.*'), lambda r: r.fulfill(body=WX, content_type='application/json'))
    p = ctx.new_page()
    errs = []
    p.on('pageerror', lambda e: errs.append(str(e)))
    p.on('console', lambda m: m.type == 'error' and 'net::ERR' not in m.text and errs.append(m.text))
    p.goto(BASE + page_name)
    p.wait_for_timeout(500)
    return ctx, p, errs

def check(p, errs, label):
    if errs: problems.append(f'{label}: JS error {errs}')
    sw = p.evaluate('document.documentElement.scrollWidth'); vw = p.evaluate('innerWidth')
    if sw > vw + 1: problems.append(f'{label}: page is {sw}px wide on a {vw}px screen (sideways scroll)')
    txt = p.evaluate('document.body.innerText + [...document.querySelectorAll("[placeholder],[title]")].map(e => e.placeholder + " " + e.title).join(" ")')
    raw = sorted(set(re.findall(r'\b(?:sr|col|sp|te|lk)_[a-z_]+\b', txt)))
    if raw: problems.append(f'{label}: untranslated keys {raw}')

with sync_playwright() as pw:
    br = pw.chromium.launch(**({'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}))
    for lang in LANGS:
        for width in (360, 1280):
            ctx, p, errs = open_page(br, 'students.html', lang, 'admin', width)
            check(p, errs, f'students admin {lang} {width}')
            p.screenshot(path=f'{OUT}/students-admin-{lang}-{width}.png')
            ctx.close()
        # Teacher, phone: read-only, starts on own class (9-A)
        ctx, p, errs = open_page(br, 'students.html', lang, 'teacher', 360)
        check(p, errs, f'students teacher {lang}')
        if p.is_visible('#adminActions') or p.is_visible('#ckAll'): problems.append(f'teacher {lang}: sees admin controls')
        sel = p.eval_on_selector('#fClass', 'e => e.options[e.selectedIndex].text')
        if not sel.startswith('9-A'): problems.append(f'teacher {lang}: did not start on own class (got {sel})')
        p.screenshot(path=f'{OUT}/students-teacher-{lang}-360.png')
        ctx.close()

    # Admin dialogs on a phone
    for lang in ('kaa', 'ru'):
        ctx, p, errs = open_page(br, 'students.html', lang, 'admin', 360)
        p.fill('#q', 'kutlimuratov'); p.wait_for_timeout(300)
        n = p.eval_on_selector_all('#rows tr', 'r => r.length')
        if n < 1: problems.append(f'search "kutlimuratov" found nothing ({lang})')
        p.fill('#q', 'Qutlımuratova'); p.wait_for_timeout(300)
        p.screenshot(path=f'{OUT}/search-{lang}.png')
        p.fill('#q', '')
        p.wait_for_timeout(300)
        boxes = p.query_selector_all('#rows input[type=checkbox]')
        boxes[0].check(); boxes[1].check()
        if not p.is_visible('#bulkBar'): problems.append(f'bulk bar not shown ({lang})')
        p.screenshot(path=f'{OUT}/bulk-{lang}.png')
        p.click('#bulkMove'); p.wait_for_timeout(200)
        check(p, errs, f'bulk dialog {lang}')
        p.screenshot(path=f'{OUT}/bulk-move-dialog-{lang}.png')
        p.click('#bulkForm button[value=cancel]')
        # Import: paste rows with a Russian heading row; one bad class, one duplicate of an existing student
        p.click('#addBtn'); p.wait_for_timeout(200)
        paste = 'Фамилия, имя\tКласс\tГод поступления\tДата рождения\n' \
                'Jańabergenov Aziz\t5а\t2026\t03.04.2015\n' \
                'Orınbaeva Gúlnaz\t6-B\t2026\t\n' \
                'Somebody Unknown\t9-Z\t2026\t\n' \
                'Testova Aygúl\t5-A\t2026\t\n'
        p.fill('#impText', paste); p.click('#impCheck'); p.wait_for_timeout(200)
        txt = p.inner_text('#impPreview')
        if '4' not in txt or p.is_disabled('#impGo'): problems.append(f'import preview wrong ({lang}): {txt[:200]}')
        p.screenshot(path=f'{OUT}/import-preview-{lang}.png')
        p.click('#impGo'); p.wait_for_timeout(300)
        rpc = p.evaluate('window.__RPC.filter(x => x.name === "admit_students").pop().a.p_rows')
        if [r['full_name'] for r in rpc] != ['Jańabergenov Aziz', 'Orınbaeva Gúlnaz'] or rpc[0]['class_name'] != '5-A' or 'birth_date' in rpc[0]:
            problems.append(f'import sent wrong rows ({lang}): {rpc}')
        p.screenshot(path=f'{OUT}/import-done-{lang}.png')
        p.keyboard.press('Escape')
        # Excel file
        p.click('#addBtn'); p.wait_for_timeout(200)
        p.set_input_files('#impFile', os.path.join(HERE, 'sample-admissions.xlsx')); p.wait_for_timeout(500)
        txt = p.inner_text('#impPreview')
        if 'Excelbaev' not in txt: problems.append(f'xlsx not read ({lang}): {txt[:200]}')
        p.screenshot(path=f'{OUT}/import-xlsx-{lang}.png')
        p.keyboard.press('Escape')
        # Classes
        p.click('#classesBtn'); p.wait_for_timeout(300)
        p.screenshot(path=f'{OUT}/classes-{lang}.png')
        p.keyboard.press('Escape')
        # New academic year preview
        p.click('#newYearBtn'); p.wait_for_timeout(200)
        p.click('#nyPreviewBtn'); p.wait_for_timeout(300)
        if not p.is_visible('#nyAgreeLine') or not p.is_disabled('#nyGo'): problems.append(f'new-year safety tick missing ({lang})')
        check(p, errs, f'new year dialog {lang}')
        p.screenshot(path=f'{OUT}/new-year-{lang}.png', full_page=False)
        p.keyboard.press('Escape')
        check(p, errs, f'dialogs {lang}')
        ctx.close()


    # Student profile (phase 1): admin sees everything; teacher no personal details; student opens own record
    first = '00000000-0000-0000-0000-000000000001'
    for lang in LANGS:
        for width in (360, 1280):
            ctx, p, errs = open_page(br, f'student.html?id={first}', lang, 'admin', width)
            p.wait_for_timeout(300)
            check(p, errs, f'profile admin {lang} {width}')
            if 'Testova' not in p.inner_text('h1'): problems.append(f'profile {lang}: name missing')
            p.screenshot(path=f'{OUT}/profile-admin-{lang}-{width}.png', full_page=True)
            for tab in ('personal', 'results', 'ach', 'history'):
                p.click(f'[data-tab={tab}]'); p.wait_for_timeout(150)
                check(p, errs, f'profile tab {tab} {lang} {width}')
                if width == 1280 or lang == 'kaa': p.screenshot(path=f'{OUT}/profile-{tab}-{lang}-{width}.png', full_page=True)
            ctx.close()
    ctx, p, errs = open_page(br, f'student.html?id={first}#personal', 'kaa', 'admin', 1280)
    p.click('[data-act=priv]'); p.wait_for_timeout(200)
    p.fill('#fPriv [name=address]', 'Kegeyli, Jańa kóshe 5'); p.click('#savePriv'); p.wait_for_timeout(300)
    w = p.evaluate('(window.__WRITES || []).filter(x => x.name === "student_private").pop()')
    if not w or w['v'].get('address') != 'Kegeyli, Jańa kóshe 5' or w['v'].get('student_id') != first: problems.append(f'personal details not saved: {w}')
    p.click('[data-tab=overview]'); p.click('[data-act=edit]'); p.wait_for_timeout(200)
    p.screenshot(path=f'{OUT}/profile-edit-dialog.png')
    p.fill('#fMain [name=full_name]', 'Testova Aygúl Erjanovna'); p.click('#saveMain'); p.wait_for_timeout(300)
    w = p.evaluate('(window.__WRITES || []).filter(x => x.name === "students").pop()')
    if not w or w['v'].get('full_name') != 'Testova Aygúl Erjanovna': problems.append(f'main details not saved: {w}')
    p.click('[data-act=sheet]'); p.wait_for_timeout(300); p.check('#sheetPriv'); p.wait_for_timeout(100)
    if 'Testova Gúlnaz' not in p.inner_text('#sheet'): problems.append('sheet: personal details not included when ticked')
    p.screenshot(path=f'{OUT}/profile-sheet.png', full_page=True)
    p.emulate_media(media='print'); p.screenshot(path=f'{OUT}/profile-sheet-print.png', full_page=True)
    check(p, errs, 'profile actions'); ctx.close()
    ctx, p, errs = open_page(br, f'student.html?id={first}#personal', 'en', 'teacher', 360)
    check(p, errs, 'profile teacher')
    if p.query_selector('[data-act=edit]') or 'Testova Gúlnaz' in p.inner_text('body'): problems.append('teacher sees edit button or personal details')
    p.screenshot(path=f'{OUT}/profile-teacher-360.png', full_page=True); ctx.close()
    ctx, p, errs = open_page(br, 'student.html', 'kaa', 'student', 360)
    p.wait_for_timeout(300); check(p, errs, 'profile own student')
    if not p.query_selector('.sp-hero h1') or p.query_selector('[data-act=edit]') or 'sp_my' not in p.evaluate('document.body.innerHTML') and not p.query_selector('.badge'): problems.append('student: own record not shown or can edit')
    p.screenshot(path=f'{OUT}/profile-student-own-360.png', full_page=True); ctx.close()
    ctx, p, errs = open_page(br, 'students.html', 'kaa', 'admin', 1280)
    p.click('#rows tr:first-child td.cl'); p.wait_for_timeout(600)
    if 'student.html' not in p.url: problems.append(f'clicking a row did not open the profile ({p.url})')
    ctx.close()

    # Linking accounts (admin): suggestions put the right student first, and Link sends the right pair
    ctx, p, errs = open_page(br, 'students.html', 'kaa', 'admin', 1280)
    p.wait_for_timeout(300)
    if p.inner_text('#linkDot') != '2': problems.append(f"link badge should be 2, got {p.inner_text('#linkDot')}")
    p.click('#linkBtn'); p.wait_for_timeout(400)
    tops = p.eval_on_selector_all('.lk-acc', 'xs => xs.map(x => x.querySelector(".lk-opt b").textContent)')
    if tops != ['Testova Aygúl', 'Qutlımuratova Gúlnara']: problems.append(f'link suggestions wrong: {tops}')
    p.screenshot(path=f'{OUT}/link-all.png', full_page=True)
    p.click('.lk-acc [data-lka]'); p.wait_for_timeout(400)
    r = p.evaluate('window.__RPC.filter(x => x.name === "link_student_account").pop().a')
    if r['p_profile'] != '00000000-0000-0000-0000-0000000000e1' or r['p_student'] != first: problems.append(f'link sent wrong pair: {r}')
    check(p, errs, 'link all'); ctx.close()
    ctx, p, errs = open_page(br, f'student.html?id={first}', 'en', 'admin', 1280)
    p.click('[data-act=link]'); p.wait_for_timeout(400)
    if 'Aygúl Testova' not in p.inner_text('#lkList .lk-row:first-child'): problems.append('profile link dialog: right account not first')
    p.screenshot(path=f'{OUT}/link-one.png'); check(p, errs, 'link one'); ctx.close()

    # Teachers: list + profile (data from the website file portal/data/teachers.json)
    TJ = json.load(open(os.path.join(ROOT, 'portal/data/teachers.json'), encoding='utf-8'))
    head_t = next(x for x in TJ['teachers'][2:] if x['head'] and x['sched'])
    for lang in LANGS:
        for width in (360, 1280):
            ctx, p, errs = open_page(br, 'teachers.html', lang, 'student', width)
            p.wait_for_timeout(300); check(p, errs, f'teachers list {lang} {width}')
            n = p.eval_on_selector_all('#grid .te-card', 'x => x.length')
            if n != len(TJ['teachers']): problems.append(f'teachers list {lang}: {n} cards, expected {len(TJ["teachers"])}')
            p.screenshot(path=f'{OUT}/teachers-{lang}-{width}.png')
            ctx.close()
            ctx, p, errs = open_page(br, f"teacher.html?s={head_t['slug']}", lang, 'admin', width)
            p.wait_for_timeout(300); check(p, errs, f'teacher profile {lang} {width}')
            p.screenshot(path=f'{OUT}/teacher-{lang}-{width}.png', full_page=True)
            for tab in ('timetable', 'classes', 'ach', 'contact'):
                p.click(f'[data-tab={tab}]'); p.wait_for_timeout(120); check(p, errs, f'teacher tab {tab} {lang} {width}')
                if lang in ('kaa', 'en'): p.screenshot(path=f'{OUT}/teacher-{tab}-{lang}-{width}.png', full_page=True)
            cells = p.eval_on_selector_all('.te-cell', 'x => x.length') if False else None
            ctx.close()
    ctx, p, errs = open_page(br, 'teachers.html', 'kaa', 'admin', 1280)
    p.check('#fHead'); p.wait_for_timeout(200)
    if p.eval_on_selector_all('#grid .te-card', 'x => x.length') != sum(1 for x in TJ['teachers'] if x['head']): problems.append('class-teacher filter wrong')
    p.fill('#q', 'matematika'); p.wait_for_timeout(200); check(p, errs, 'teachers filters'); ctx.close()
    ctx, p, errs = open_page(br, f"teacher.html?s={head_t['slug']}#timetable", 'en', 'admin', 1280)
    if p.eval_on_selector_all('.te-cell', 'x => x.length') != len(head_t['sched']): problems.append('timetable cells != lessons')
    p.click('[data-tab=overview]'); p.click('[data-act=link]'); p.wait_for_timeout(300)
    p.screenshot(path=f'{OUT}/teacher-link.png'); check(p, errs, 'teacher link dialog'); ctx.close()
    ctx, p, errs = open_page(br, 'teacher.html', 'kaa', 'teacher', 360)
    p.wait_for_timeout(300); check(p, errs, 'own teacher profile')
    if TJ['teachers'][1]['n'][0] not in p.inner_text('h1'): problems.append('teacher: own profile not opened')
    p.click('[data-tab=contact]'); p.wait_for_timeout(100)
    if '+998 90 000 00 09' not in p.inner_text('#pane'): problems.append('teacher contacts not shown to a member')
    p.screenshot(path=f'{OUT}/teacher-own-360.png', full_page=True); ctx.close()

    # Administration: section on the list, own profile for the admin account, every leader profile in 4 languages
    LD = TJ['leaders']
    ctx, p, errs = open_page(br, 'teachers.html', 'kaa', 'admin', 1280)
    p.wait_for_timeout(300)
    if p.eval_on_selector_all('#adminGrid .te-card', 'x => x.length') != len(LD): problems.append('administration section: wrong number of cards')
    merged = [x for x in LD if x['teacher']]
    if merged and not p.query_selector(f"#adminGrid a[href='teacher.html?s={merged[0]['teacher']}']"): problems.append('leader who teaches does not link to the teacher profile')
    p.screenshot(path=f'{OUT}/staff-list-kaa-1280.png'); check(p, errs, 'staff list'); ctx.close()
    for lang in LANGS:
        for width in (360, 1280):
            ctx, p, errs = open_page(br, f"teacher.html?a={LD[0]['slug']}", lang, 'student', width)
            p.wait_for_timeout(300); check(p, errs, f'leader profile {lang} {width}')
            for tab in ('duties', 'team', 'contact'):
                p.click(f'[data-ltab={tab}]'); p.wait_for_timeout(100); check(p, errs, f'leader tab {tab} {lang} {width}')
            if lang in ('kaa', 'en'): p.click('[data-ltab=overview]'); p.screenshot(path=f'{OUT}/leader-{lang}-{width}.png', full_page=True)
            ctx.close()
    for x in LD:
        if x['teacher']: continue
        ctx, p, errs = open_page(br, f"teacher.html?a={x['slug']}", 'ru', 'teacher', 1280)
        p.wait_for_timeout(200); check(p, errs, f"leader {x['slug']}"); ctx.close()
    ctx, p, errs = open_page(br, 'teacher.html', 'en', 'admin', 1280)
    p.wait_for_timeout(300); check(p, errs, 'admin own staff profile')
    if LD[2]['n'][1] not in p.inner_text('h1'): problems.append('admin: own staff profile not opened')
    p.click('[data-ltab=team]'); p.wait_for_timeout(100); p.screenshot(path=f'{OUT}/leader-own-team.png', full_page=True); ctx.close()

    # Typed lines in the add dialog ("Name - 11A") are split into name + class
    ctx, p, errs = open_page(br, 'students.html', 'kaa', 'admin', 1280)
    p.click('#addBtn'); p.wait_for_timeout(200)
    p.fill('#impText', 'Jańaov Test - 5A\nYańa Testova, 6-b'); p.click('#impCheck'); p.wait_for_timeout(200)
    if '2' not in p.inner_text('#impGo'): problems.append(f"typed lines not understood: {p.inner_text('#impGo')} / {p.inner_text('#impPreview')[:200]}")
    p.screenshot(path=f'{OUT}/add-typed.png'); check(p, errs, 'add typed'); ctx.close()

    # Add ONE student by hand
    ctx, p, errs = open_page(br, 'students.html', 'kaa', 'admin', 1280)
    p.click('#addOneBtn'); p.wait_for_timeout(200)
    p.fill('#fOne [name=full_name]', 'Qolmenen Testov'); p.select_option('#fOne [name=class_name]', '5-A')
    p.screenshot(path=f'{OUT}/add-one.png')
    p.click('#oneSave'); p.wait_for_timeout(400)
    r = p.evaluate('window.__RPC.filter(x => x.name === "admit_students").pop()')
    if not r or r['a']['p_rows'][0].get('full_name') != 'Qolmenen Testov' or r['a']['p_rows'][0].get('class_name') != '5-A': problems.append(f'add one: wrong call {r}')
    check(p, errs, 'add one'); ctx.close()

    # Header menu: every item keeps its label; what does not fit is in the "More" dropdown; nothing is lost
    for width, lang, role in ((360, 'en', 'admin'), (800, 'ru', 'admin'), (1024, 'en', 'admin'), (1024, 'ru', 'teacher')):
        ctx, p, errs = open_page(br, 'students.html', lang, role, width)
        bar = p.evaluate('[...document.querySelectorAll("#nav > a:not([hidden])")].map(a => a.getAttribute("href"))')
        hid = p.evaluate('[...document.querySelectorAll("#nav > a[hidden]")].map(a => a.getAttribute("href"))')
        if 'students.html' not in bar: problems.append(f'menu {width}px: the current page is not visible in the bar')
        if p.evaluate('document.getElementById("nav").classList.contains("compact")'): problems.append(f'menu {width}px: labels were dropped (icons only)')
        if hid:
            p.click('.nav-more-btn'); p.wait_for_timeout(150)
            inpop = p.evaluate('[...document.querySelectorAll(".nav-more-pop:not([hidden]) a")].map(a => a.getAttribute("href"))')
            if sorted(inpop) != sorted(hid): problems.append(f'menu {width}px: More shows {inpop}, expected {hid}')
            # grouped panel: inside the window, every page has a group, nothing cut off or scrolled
            m = p.evaluate('''(() => { const e = document.querySelector(".nav-more-pop"), b = e.getBoundingClientRect();
              return { in: b.left >= 0 && b.right <= innerWidth, wide: e.classList.contains("wide"), cut: e.scrollWidth > e.clientWidth + 1,
                heads: e.querySelectorAll(".nm-h").length, groups: e.querySelectorAll(".nm-g").length, tall: e.scrollHeight > e.clientHeight + 1 }; })()''')
            if not m['in'] or m['cut'] or m['tall'] or m['groups'] - m['heads'] > 1 or (len(hid) > 6) != m['wide']: problems.append(f'menu {width}px {lang} {role}: {m}')
            if m['wide']:
                p.click('.nm-h'); p.wait_for_timeout(50)
                if p.evaluate('document.querySelector(".nav-more-pop").hidden'): problems.append(f'menu {width}px: a click on a heading closed it')
            p.screenshot(path=f'{OUT}/menu-more-{width}-{lang}-{role}.png')
            p.keyboard.press('Escape')
            if p.evaluate('!document.querySelector(".nav-more-pop").hidden'): problems.append(f'menu {width}px: Escape did not close More')
        check(p, errs, f'menu {width}px'); ctx.close()
    # Wide screens (1100 px and up): left sidebar instead of the top bar. Every page of the bar is in it; the role's
    # everyday pages come first (admins: the admin panel too); the group of the open page is open; certificates share one line.
    PINS = {'admin': ['dashboard.html', 'approvals.html', 'tasks.html', 'students.html', 'journal.html', 'admin.html'],
            'teacher': ['dashboard.html', 'tasks.html', 'journal.html', 'students.html', 'reports.html'],
            'student': ['dashboard.html', 'student.html', 'journal.html', 'tests.html', 'chat.html']}
    for width, lang, role, page in ((1190, 'kaa', 'admin', 'students.html'), (1190, 'ru', 'teacher', 'students.html'), (1440, 'en', 'admin', 'certs.html'),
                                    (1440, 'uz', 'admin', 'students.html'), (1280, 'kaa', 'student', 'library.html')):
        ctx, p, errs = open_page(br, page, lang, role, width)
        m = p.evaluate("""(() => { const s = document.querySelector('aside.side'), at = (a) => a.getAttribute('href').split(/[?#]/)[0];
          if (!s) return null; const b = s.getBoundingClientRect();
          return { vis: b.width > 200 && b.left === 0, navHidden: getComputedStyle(document.getElementById('nav')).display === 'none',
            nav: [...document.querySelectorAll('#nav > a')].map(at).sort(), side: [...new Set([...s.querySelectorAll('a.sd-a')].map(at))].sort(),
            pins: [...s.querySelectorAll('.sd-pin')[0].querySelectorAll('a.sd-a')].map(at),
            on: [...s.querySelectorAll('a.sd-a.on')].map(a => [at(a), !!a.closest('details:not([open])')]),
            groups: s.querySelectorAll('.sd-g').length, mainLeft: document.querySelector('main:not([hidden])')?.getBoundingClientRect().left }; })()""")
        lb = f'sidebar {width}px {lang} {role}'
        if not m: problems.append(f'{lb}: no sidebar'); ctx.close(); continue
        if not m['vis'] or not m['navHidden']: problems.append(f'{lb}: sidebar not shown or top bar still there {m}')
        if m['nav'] != m['side']: problems.append(f'{lb}: pages missing: bar {m["nav"]} / sidebar {m["side"]}')
        if m['pins'] != [h for h in PINS[role] if h in m['nav']]: problems.append(f'{lb}: everyday pages {m["pins"]}')
        if m['on'] != [[page, False]]: problems.append(f'{lb}: open page not marked or hidden {m["on"]}')
        if m['mainLeft'] is not None and m['mainLeft'] < 250: problems.append(f'{lb}: page under the sidebar ({m["mainLeft"]})')
        if role == 'admin' and p.evaluate("document.querySelectorAll('aside.side .sd-sub[data-g=nav_certs] a.sd-a').length") != 2: problems.append(f'{lb}: certificates not on one line')
        site = p.evaluate("[...document.querySelectorAll('aside.side .sd-g[data-g=nav_g_site] a.sd-a')].map(a => a.getAttribute('href'))")
        if role == 'admin' and site != ['sitenews.html', 'sitestaff.html', 'siteinfo.html', 'blog.html', 'articles.html', 'forum.html', 'reviews.html', 'admission.html', 'files.html']: problems.append(f'{lb}: website group {site}')
        if role != 'admin' and site: problems.append(f'{lb}: website group shown to {role}')
        p.screenshot(path=f'{OUT}/sidebar-{width}-{lang}-{role}.png')
        check(p, errs, lb); ctx.close()
    # A group opened by hand stays open on the next page; resizing to a laptop brings the top bar back
    ctx, p, errs = open_page(br, 'students.html', 'en', 'admin', 1280)
    p.click('aside.side .sd-g[data-g=nav_g_work] > summary'); p.wait_for_timeout(100)
    p.goto(BASE + 'tasks.html'); p.wait_for_timeout(500)
    if not p.evaluate("document.querySelector('aside.side .sd-g[data-g=nav_g_work]')?.open"): problems.append('sidebar: opened group did not stay open')
    p.set_viewport_size({'width': 1000, 'height': 780}); p.wait_for_timeout(300)
    if p.query_selector('aside.side') or not p.is_visible('#nav'): problems.append('sidebar: still there at 1000 px')
    p.set_viewport_size({'width': 1300, 'height': 780}); p.wait_for_timeout(300)
    if not p.is_visible('aside.side'): problems.append('sidebar: did not come back at 1300 px')
    check(p, errs, 'sidebar resize'); ctx.close()
    # Round 2 (20 Dec 2026): star a page to keep it at the top; Parents page; Admin → Page use; coloured group icons
    ctx, p, errs = open_page(br, 'students.html', 'en', 'admin', 1280)
    STAR = "document.querySelector('aside.side .sd-fav[data-fav=\"library.html\"]').click()"
    p.evaluate(STAR); p.wait_for_timeout(200)
    if p.evaluate("document.querySelector('aside.side .sd-pin a[href=\"library.html\"]') === null"): problems.append('favourites: starred page not at the top')
    if not p.query_selector('aside.side .sd-gi'): problems.append('sidebar: group icons missing')
    p.screenshot(path=f'{OUT}/sidebar-round2.png')
    p.evaluate(STAR); p.wait_for_timeout(200)
    if p.evaluate("document.querySelector('aside.side .sd-pin a[href=\"library.html\"]') !== null"): problems.append('favourites: star could not be taken off')
    check(p, errs, 'favourites'); ctx.close()
    ctx, p, errs = open_page(br, 'parents.html', 'en', 'admin', 1280)
    p.evaluate("window.__RPCFN = Object.assign(window.__RPCFN || {}, {parent_links_list: (a) => a && a.p_student ? (window.__k = (window.__k || 0) + 1) % 3 === 0 ? [{parent_name: 'Sınaq Ata'}] : [] : []}); load()"); p.wait_for_timeout(800)
    if not p.query_selector('.par-pg-cls .chip.on') or not p.query_selector('.par-pg-tab tr'): problems.append('parents page: no classes or pupils')
    # switching class must work with number ids (classes.id is bigint): the 2nd chip becomes the chosen one and the hash follows
    p.evaluate("document.querySelectorAll('.par-pg-cls .chip')[1].click()"); p.wait_for_timeout(600)
    if p.evaluate("document.querySelectorAll('.par-pg-cls .chip')[1].classList.contains('on') && decodeURIComponent(location.hash.slice(1)) === document.querySelectorAll('.par-pg-cls .chip')[1].textContent") is not True:
        problems.append('parents page: switching class does not work')
    p.evaluate("document.querySelectorAll('.par-pg-cls .chip')[0].click()"); p.wait_for_timeout(600)
    p.screenshot(path=f'{OUT}/parents-page.png', full_page=True)
    check(p, errs, 'parents page'); ctx.close()
    ctx, p, errs = open_page(br, 'admin.html#use', 'en', 'admin', 1280)
    p.evaluate("window.__RPCFN = Object.assign(window.__RPCFN || {}, {pu_stats: () => [{page: 'dashboard', role: 'student', opens: 140, days: 20, last_day: '2026-12-19'}, {page: 'dashboard', role: 'teacher', opens: 60, days: 20, last_day: '2026-12-19'}, {page: 'journal', role: 'teacher', opens: 45, days: 15, last_day: '2026-12-18'}, {page: 'tests', role: 'student', opens: 12, days: 6, last_day: '2026-12-17'}]}); AUS.open()"); p.wait_for_timeout(500)
    if p.evaluate("document.querySelectorAll('#useBox .au-tab tbody tr').length") != 3: problems.append('page use: table rows')
    p.evaluate("document.querySelectorAll('.toast').forEach(t => t.remove())")
    p.screenshot(path=f'{OUT}/admin-page-use.png', full_page=True)
    check(p, errs, 'page use'); ctx.close()
    # Numbers of waiting work in the menu (sql/95): next to the items, a dot on More / Menu, gone when the work is done
    N0 = "window.__RPCFN = Object.assign(window.__RPCFN || {}, {menu_counts: () => window.__MN || {absence: 3, portfolio: 0, certs: 1, tests: 184, reports: 2, accounts: 0}});"
    for width, lang, role in ((1190, 'kaa', 'admin'), (1440, 'ru', 'teacher'), (1024, 'en', 'admin'), (360, 'kaa', 'admin')):
        ctx, p, errs = open_page(br, 'students.html', lang, role, width)
        if p.evaluate('document.querySelectorAll(".mn, .mn-dot").length'): problems.append(f'menu numbers {width}: shown without waiting work')
        p.evaluate(N0); p.evaluate('menuCounts()'); p.wait_for_timeout(300)
        if width >= 1100:   # sidebar: numbers on the lines, a dot on a closed group with waiting work
            got = p.evaluate('''Object.fromEntries([...document.querySelectorAll("aside.side a.sd-a")].filter(a => a.querySelector(".mn")).map(a => [a.getAttribute("href"), a.querySelector(".mn").textContent]))''')
            if got != {'absence-desk.html': '3', 'cert-desk.html': '1', 'tests.html': '99+', 'reports.html': '2'}: problems.append(f'menu numbers {width} {role}: {got}')
            if role == 'admin' and not p.query_selector('aside.side .sd-g[data-g=nav_g_work]:not([open]) > summary > .mn-dot'): problems.append(f'menu numbers {width}: no dot on a closed group')
            p.screenshot(path=f'{OUT}/menu-numbers-{width}.png')
            p.evaluate('window.__MN = {tests: 184}; sb.rpc("abs_desk", {p_action: "decide"})'); p.wait_for_timeout(700)
            if p.query_selector('.mn-dot') or p.evaluate('[...document.querySelectorAll("aside.side a .mn")].some(b => b.textContent !== "99+")'): problems.append(f'menu numbers {width}: did not go down after the work was done')
            check(p, errs, f'menu numbers {width}'); ctx.close(); continue
        small = width < 761
        if not p.query_selector('.tb-more > .mn-dot' if small else '.nav-more-btn > .mn-dot'): problems.append(f'menu numbers {width}: no dot')
        p.click('.tb-more' if small else '.nav-more-btn'); p.wait_for_timeout(300)
        got = p.evaluate('''Object.fromEntries([...document.querySelectorAll(".nav-more-pop:not([hidden]) a, #nav > a:not([hidden]), dialog.sheet a")].filter(a => a.querySelector(".mn")).map(a => [a.getAttribute("href"), a.querySelector(".mn").textContent]))''')
        if got != {'absence-desk.html': '3', 'cert-desk.html': '1', 'tests.html': '99+', 'reports.html': '2'}: problems.append(f'menu numbers {width} {role}: {got}')
        p.screenshot(path=f'{OUT}/menu-numbers-{width}.png')
        if not small:   # reading the numbers again while the panel is open keeps it open and the bar as it was
            p.evaluate('fitNav()')
            if p.evaluate('document.querySelector(".nav-more-pop").hidden || document.getElementById("nav").classList.contains("compact")'): problems.append(f'menu numbers {width}: the open panel was disturbed')
        p.keyboard.press('Escape'); p.wait_for_timeout(100)
        if not small and p.evaluate('document.getElementById("nav").scrollWidth > document.getElementById("nav").clientWidth + 1 || document.getElementById("nav").classList.contains("compact")'): problems.append(f'menu numbers {width}: the bar is too wide')
        p.evaluate('window.__MN = {tests: 184}; sb.rpc("abs_desk", {p_action: "decide"})'); p.wait_for_timeout(700)
        if p.query_selector('.mn-dot') or p.evaluate('[...document.querySelectorAll("#nav a .mn")].some(b => b.textContent !== "99+")'): problems.append(f'menu numbers {width}: did not go down after the work was done')
        check(p, errs, f'menu numbers {width}'); ctx.close()
    ctx, p, errs = open_page(br, 'library.html', 'kaa', 'student', 1190)
    if p.evaluate('(window.__RPC || []).some(x => x.name === "menu_counts")'): problems.append('menu numbers: asked for a student')
    ctx.close()
    # Dashboard: "Waiting for you" = the menu numbers as one list at the top; nothing waiting = one quiet line
    for width, role in ((1280, 'admin'), (360, 'teacher')):
        ctx, p, errs = open_page(br, 'dashboard.html', 'en', role, width)
        if p.is_visible('#waitCard') and p.evaluate('document.querySelectorAll("#waitCard .dwt-list li").length'): problems.append(f'waiting card {width}: rows without waiting work')
        p.evaluate(N0); p.evaluate('menuCounts()'); p.wait_for_timeout(400)
        rows = p.evaluate('[...document.querySelectorAll("#waitCard .dwt-list a")].map(a => [a.getAttribute("href"), a.querySelector(".dwt-n").textContent])')
        if rows != [['absence-desk.html', '3'], ['reports.html', '2'], ['cert-desk.html', '1'], ['tests.html', '99+']]: problems.append(f'waiting card {width} {role}: {rows}')
        top = p.evaluate('[...document.querySelectorAll("main.lift > :not([hidden])")].map(e => e.id || e.className)[0]')
        if top != 'waitCard': problems.append(f'waiting card {width}: not first on the dashboard ({top})')
        p.screenshot(path=f'{OUT}/dashboard-waiting-{width}.png')
        p.evaluate('window.__MN = {}; menuCounts()'); p.wait_for_timeout(400)
        if not p.query_selector('#waitCard.dwt-none') or p.query_selector('#waitCard .dwt-list'): problems.append(f'waiting card {width}: did not empty when the work was done')
        check(p, errs, f'waiting card {width}'); ctx.close()
    ctx, p, errs = open_page(br, 'dashboard.html', 'kaa', 'student', 1280)
    if p.is_visible('#waitCard'): problems.append('waiting card: shown to a student')
    check(p, errs, 'dashboard student'); ctx.close()
    # Sidebar search box opens the same search as Ctrl K
    ctx, p, errs = open_page(br, 'students.html', 'uz', 'teacher', 1280)
    if not p.is_visible('aside.side .sd-search'): problems.append('sidebar search: no box')
    else:
        p.click('aside.side .sd-search'); p.wait_for_timeout(200)
        if not p.query_selector('dialog.gs[open]'): problems.append('sidebar search: the search did not open')
        p.screenshot(path=f'{OUT}/sidebar-search.png')
    check(p, errs, 'sidebar search'); ctx.close()
    # Parent page (sql/147): switched off = a short note; ?preview=1 = the page with a pretend child
    ctx, p, errs = open_page(br, 'parent.html', 'kaa', 'parent', 1280)
    if 'par_off' in p.evaluate('document.body.innerText') or not p.query_selector('.par-msg'): problems.append('parent page: no "not open yet" note while off')
    check(p, errs, 'parent page off'); ctx.close()
    PAR = """window.__RPCFN = Object.assign(window.__RPCFN || {}, {
      parent_children: () => [{student_id: 's1', full_name: 'Sınaqov Bir', class_name: '7-A'}, {student_id: 's2', full_name: 'Sınaqova Eki', class_name: '9-B'}],
      parent_grades: () => [{date: '2026-12-18', subject: 'Matematika', grade: '9', max_score: 10, absent: false, excused: false}, {date: '2026-12-17', subject: 'Matematika', grade: '7', max_score: 10},
        {date: '2026-12-16', subject: 'Fizika', grade: '40', max_score: 50, type_name: 'BSB'}, {date: '2026-12-15', subject: 'Fizika', grade: null, max_score: 10, absent: true, excused: true}],
      parent_homework: () => [{date: '2026-12-18', subject: 'Matematika', homework: '§12, 3-shınıǵıw'}]});"""
    for width, lang in ((1280, 'kaa'), (360, 'ru')):
        ctx, p, errs = open_page(br, 'parent.html?preview=1', lang, 'parent', width)
        p.evaluate(PAR); p.evaluate('start()'); p.wait_for_timeout(400)
        if p.evaluate('document.querySelectorAll(".par-kids [data-kid]").length') != 2: problems.append(f'parent page {width}: children tabs missing')
        if p.evaluate('document.querySelectorAll(".par-subj > li").length') != 2: problems.append(f'parent page {width}: subjects missing')
        if p.evaluate('document.querySelector(".par-subj .par-avg")?.textContent') != '8': problems.append(f'parent page {width}: wrong average')
        if not p.evaluate('FEATURES.parents') and not p.query_selector('.par-pv'): problems.append(f'parent page {width}: no preview banner')
        p.screenshot(path=f'{OUT}/parent-{width}.png', full_page=True)
        check(p, errs, f'parent page {width}'); ctx.close()
    ctx, p, errs = open_page(br, 'parent.html?preview=1', 'en', 'teacher', 1280)
    if not p.query_selector('.par-msg') or p.query_selector('#parC'): problems.append('parent page: a staff account was offered the code box')
    check(p, errs, 'parent page staff'); ctx.close()
    # Student page card "Parent account" (preview): code, print button
    ctx, p, errs = open_page(br, 'student.html?id=00000000-0000-0000-0000-000000000001&preview=1', 'en', 'admin', 1280)
    p.evaluate("window.__RPCFN = Object.assign(window.__RPCFN || {}, {parent_links_list: () => [{parent_id: 'p1', parent_name: 'Sınaq Ata', created_at: '2026-12-19T10:00:00Z'}], parent_code_make: () => 'ABCDE-FGHJK'}); document.querySelector('[data-tab=future]').click(); document.querySelector('[data-tab=overview]').click()")
    p.wait_for_timeout(400)
    if not p.query_selector('.par-st'): problems.append('student page: no parent card in preview')
    else:
        p.click('.par-st [data-par=make]'); p.wait_for_timeout(400)
        if p.evaluate('document.querySelector(".par-st .par-big")?.textContent') != 'ABCDE-FGHJK': problems.append('student page: the code is not shown')
        p.query_selector('.par-st').screenshot(path=f'{OUT}/student-parent-card.png')
        # codes for the whole class: the dialog lists the classmates, a pupil with a parent is not ticked, printing opens one sheet
        p.evaluate("window.__RPCFN.parent_links_list = (a) => (a && a.p_student === MATES[0].id ? [{parent_id: 'p1', parent_name: 'Sınaq Ata', created_at: '2026-12-19T10:00:00Z'}] : []); window.__pops = []; window.open = () => { const d = document.implementation.createHTMLDocument(''); const w = {document: {write: (h) => { d.body.insertAdjacentHTML('beforeend', h); }, open: () => { d.body.innerHTML = ''; }, close() {}}, close() {}, d}; window.__pops.push(w); return w; }; 0")
        if not p.query_selector('.par-st [data-par=class]'): problems.append('student page: no "codes for the whole class" button')
        else:
            p.click('.par-st [data-par=class]'); p.wait_for_timeout(500)
            n = p.evaluate("document.querySelectorAll('dialog.par-cl input[type=checkbox]').length"); want = p.evaluate("MATES.filter(m => m.status === 'studying').length")
            if n != want or n < 2: problems.append(f'class codes: {n} pupils listed, {want} expected')
            if p.evaluate("document.querySelector('dialog.par-cl input[type=checkbox]').checked"): problems.append('class codes: a pupil with a parent is ticked')
            p.query_selector('dialog.par-cl').screenshot(path=f'{OUT}/class-codes-dialog.png')
            p.click('dialog.par-cl [data-cgo]')
            try: p.wait_for_function("!document.querySelector('dialog.par-cl')", timeout=8000)
            except Exception: pass
            slips = p.evaluate("window.__pops.length === 1 ? window.__pops[0].d.querySelectorAll('.g .b').length : -window.__pops.length")
            if slips != want - 1: problems.append(f'class codes: {slips} slips printed, {want - 1} expected')
            if p.query_selector('dialog.par-cl'): problems.append('class codes: dialog still open after printing')
    check(p, errs, 'student parent card'); ctx.close()
    # The avatar menu has the same look on pages that do not load community.css (no square button border)
    ctx, p, errs = open_page(br, 'teachers.html', 'kaa', 'admin', 1280)
    if p.evaluate('getComputedStyle(document.querySelector(".avatar-btn")).borderTopWidth') != '0px': problems.append('avatar button has a border on teachers.html')
    p.click('.avatar-btn'); p.wait_for_timeout(100)
    if not p.query_selector('.menu-pop a[href="teacher.html"]'): problems.append('avatar menu: no link to my own staff page')
    p.screenshot(path=f'{OUT}/avatar-menu.png'); ctx.close()

    # Student profile: goals & interests (staff + own student), notes (staff only), photo button
    for lang in LANGS:
        for width in (360, 1280):
            ctx, p, errs = open_page(br, f'student.html?id={first}#future', lang, 'admin', width); p.wait_for_timeout(300)
            if p.locator('.spx-card').count() != 5:   # goals, universities, letters & documents, interests, contacts
                problems.append(f'profile future {lang} {width}: {p.locator(".spx-card").count()} cards')
            if 'Computer science' not in p.inner_text('#pane'): problems.append(f'profile future {lang}: goals not shown')
            p.screenshot(path=f'{OUT}/profile-future-{lang}-{width}.png', full_page=True)
            check(p, errs, f'profile future {lang} {width}'); ctx.close()
    ctx, p, errs = open_page(br, f'student.html?id={first}#notes', 'kaa', 'admin', 1280); p.wait_for_timeout(300)
    if p.locator('.spn-list li').count() != 2: problems.append('notes: list not shown')
    if not p.query_selector('.sp-photo-btn'): problems.append('profile: no change-photo button for the admin')
    p.screenshot(path=f'{OUT}/profile-notes.png', full_page=True)
    p.goto(BASE + f'student.html?id={first}#future')
    p.wait_for_timeout(400); p.click('[data-act="extra"][data-part="goals"]'); p.wait_for_timeout(200)
    p.screenshot(path=f'{OUT}/profile-goals-edit.png')
    check(p, errs, 'notes'); ctx.close()
    ctx, p, errs = open_page(br, 'student.html#notes', 'kaa', 'student', 360); p.wait_for_timeout(300)
    if p.locator('[data-tab="notes"]').count(): problems.append('a student sees the staff notes tab')
    if p.query_selector('.sp-photo-btn'): problems.append('a student sees the change-photo button')
    check(p, errs, 'own profile, notes hidden'); ctx.close()

    # University applications: staff overview, a student's list, the edit dialog, letters inbox, report; the student's own view
    for lang in LANGS:
        for width in (360, 1280):
            ctx, p, errs = open_page(br, 'universities.html#overview', lang, 'admin', width); p.wait_for_timeout(400)
            if p.locator('.un-stats .stat').count() != 6: problems.append(f'universities overview {lang} {width}: no statistics')
            p.screenshot(path=f'{OUT}/uni-overview-{lang}-{width}.png', full_page=True)
            check(p, errs, f'universities overview {lang} {width}'); ctx.close()
    ctx, p, errs = open_page(br, f'universities.html#s{first}', 'kaa', 'admin', 1280); p.wait_for_timeout(400)
    if p.locator('.un-card').count() != 3: problems.append(f'universities: student list shows {p.locator(".un-card").count()} cards, expected 3')
    p.screenshot(path=f'{OUT}/uni-student.png', full_page=True)
    p.locator('.un-card').first.click(); p.wait_for_timeout(400)
    if not p.query_selector('dialog.un-dlg #fHist:not([hidden])'): problems.append('universities: school history not shown in the dialog')
    p.screenshot(path=f'{OUT}/uni-edit.png')
    p.keyboard.press('Escape'); p.wait_for_timeout(150)
    with p.expect_download() as dl: p.click('#icsBtn')
    ics = open(dl.value.path(), encoding='utf-8').read()
    if 'BEGIN:VEVENT' not in ics or 'Inha University' not in ics or 'TRIGGER:-P7D' not in ics: problems.append('universities: calendar file is wrong')
    if 'KAIST' in ics: problems.append('universities: calendar includes an application that was already submitted')
    # letters moved to the letter desk (letters.html, sql/45; tested in check_letters.py): the old tab opens it
    p.goto(BASE + 'universities.html#letters'); p.wait_for_timeout(600)
    if not p.url.split('#')[0].endswith('/letters.html'): problems.append(f'universities: the letters tab should open letters.html, got {p.url}')
    p.goto(BASE + 'universities.html#report'); p.wait_for_timeout(400)
    if 'Nazarbayev' not in p.inner_text('#view'): problems.append('universities: report misses the offer')
    p.screenshot(path=f'{OUT}/uni-report.png', full_page=True)
    check(p, errs, 'universities staff'); ctx.close()
    # 11th grade without an application, the students table, university details (sql/96)
    g11 = [x for x in json.loads(DATA)['students'] if x['current_class_id'] in (16, 17) and x['status'] == 'studying']
    INFO = json.dumps([{'id': 1, 'name': 'Inha University in Tashkent', 'country': 'Uzbekistan', 'city': 'Tashkent', 'website': 'https://inha.uz', 'deadline': (date.today() + timedelta(days=40)).isoformat(),
                        'apply_url': 'https://apply.example.com', 'docs': [{'k': 'form'}, {'k': 'essay'}, {'t': 'Motivaciya xatı'}], 'tests': 'IELTS 5.5', 'fee': '50 USD', 'info_note': None, 'info_checked_on': date.today().isoformat()},
                       {'id': 2, 'name': 'KAIST', 'country': 'South Korea', 'city': 'Daejeon', 'website': None, 'deadline': '2026-01-10', 'apply_url': None, 'docs': None, 'tests': None, 'fee': None, 'info_note': None, 'info_checked_on': None},
                       {'id': 5, 'name': 'Test davlat universiteti', 'country': 'O‘zbekiston', 'city': None, 'website': None, 'deadline': None, 'apply_url': None, 'docs': None, 'tests': None, 'fee': None, 'info_note': None, 'info_checked_on': None}], ensure_ascii=False)
    for lang in LANGS:
        for width in (360, 1280):
            for tab in ('start', 'students', 'unis'):
                ctx, p, errs = open_page(br, 'universities.html', lang, 'admin', width)
                if tab == 'unis': ctx.add_init_script(f'window.__DATA.universities = {INFO};')
                p.goto(BASE + 'universities.html?x=1#' + tab); p.wait_for_timeout(500)
                if tab == 'start' and p.locator('.un-go-list li').count() != len(g11): problems.append(f'universities start {lang} {width}: {p.locator(".un-go-list li").count()} students, expected {len(g11)}')
                if tab == 'students' and p.locator('.un-table tbody tr').count() != 2: problems.append(f'universities students {lang} {width}: table is empty')
                if tab == 'unis' and p.locator('.un-uni').count() != 3: problems.append(f'universities details {lang} {width}: wrong number of cards')
                raw = re.findall(r'\bun_[a-z_]+\b', p.inner_text('main'))
                if raw: problems.append(f'universities {tab} {lang} {width}: untranslated {raw}')
                p.screenshot(path=f'{OUT}/uni-{tab}-{lang}-{width}.png')
                check(p, errs, f'universities {tab} {lang} {width}'); ctx.close()
    ctx, p, errs = open_page(br, 'universities.html#start', 'en', 'teacher', 1280); p.wait_for_timeout(400)
    if p.locator('#tabs a[href="#start"]').count(): problems.append('universities: a 9-A class teacher sees the 11th grade list')
    ctx.close()
    ctx, p, errs = open_page(br, 'universities.html', 'en', 'admin', 360)
    ctx.add_init_script(f'window.__DATA.universities = {INFO};'); p.goto(BASE + 'universities.html?x=2#start'); p.wait_for_timeout(500)
    p.locator('[data-go]').first.click(); p.wait_for_timeout(200)
    cks = lambda: p.eval_on_selector_all('#fCk .un-ck-row', 'r => r.map(x => x.dataset.k || x.dataset.t)')
    def pick(v): p.fill('#fUni', v); p.dispatch_event('#fUni', 'change'); p.wait_for_timeout(150)
    if len(cks()) != 7: problems.append(f'new application: default documents {cks()}')
    pick('Test davlat universiteti — O‘zbekiston')
    if cks() != ['uzreg', 'passport', 'attestat', 'uzcert', 'uzpermit']: problems.append(f'Uzbek checklist wrong: {cks()}')
    p.screenshot(path=f'{OUT}/uni-new-uz.png')
    pick('Inha University in Tashkent — Uzbekistan')
    if cks() != ['form', 'essay', 'Motivaciya xatı'] or p.input_value('#fDl') != (date.today() + timedelta(days=40)).isoformat() or 'apply.example' not in p.input_value('#fUrl'): problems.append('university details are not copied into a new application')
    p.screenshot(path=f'{OUT}/uni-new-info.png')
    pick('KAIST — South Korea')
    if len(cks()) != 7 or p.input_value('#fDl'): problems.append('a past deadline was copied, or the old one stayed')
    p.fill('#fDl', '2027-05-05'); p.locator('#fCk input').first.check(); pick('Inha University in Tashkent — Uzbekistan')
    if p.input_value('#fDl') != '2027-05-05' or len(cks()) != 7: problems.append('changing the university overwrote what was typed')
    p.click('[data-tpl=uz]')
    if cks()[:5] != ['uzreg', 'passport', 'attestat', 'uzcert', 'uzpermit'] or 'form' not in cks(): problems.append(f'ready-made list lost a ticked document: {cks()}')
    p.click('.un-dlg button[type=submit]'); p.wait_for_timeout(300)
    w = p.evaluate('(window.__WRITES || []).filter(x => x.name === "uni_applications").pop()')
    if not w or w['v']['student_id'] not in [x['id'] for x in g11] or w['v']['university_id'] != 1: problems.append(f'new application saved wrongly: {w}')
    # university details: save, then the question about students' old deadlines
    p.evaluate('APPS[0].deadline = UNIS[1].deadline; location.hash = "#unis"'); p.wait_for_timeout(300)
    p.click('[data-uni="1"]'); p.wait_for_timeout(200); p.screenshot(path=f'{OUT}/uni-edit-info.png')
    p.fill('#uDl', (date.today() + timedelta(days=60)).isoformat()); p.check('#uChecked'); p.click('.un-dlg button[type=submit]'); p.wait_for_timeout(300)
    p.click('dialog.ask button[value="1"]'); p.wait_for_timeout(300)
    ws = p.evaluate('window.__WRITES'); uw = [x['v'] for x in ws if x['name'] == 'universities'][-1]
    if uw.get('info_checked_on') != p.evaluate('localDay()') or [list(c.values())[0] for c in uw['docs']] != ['form', 'essay', 'Motivaciya xatı']: problems.append(f'university details saved wrongly: {uw}')
    if ws[-1]['v'] != {'deadline': (date.today() + timedelta(days=60)).isoformat()}: problems.append('students did not get the new deadline')
    check(p, errs, 'universities details'); ctx.close()
    for width in (360, 1280):
        ctx, p, errs = open_page(br, 'universities.html', 'kaa', 'student', width); p.wait_for_timeout(400)
        p.screenshot(path=f'{OUT}/uni-mine-{width}.png', full_page=True)
        if p.locator('.un-card').count() < 1 and 'baylanısp' not in p.inner_text('#view'): problems.append(f'universities student {width}: neither list nor "not linked" message')
        p.goto(BASE + 'universities.html#letters'); p.wait_for_timeout(400)
        if p.query_selector('#askBtn'):
            p.click('#askBtn'); p.wait_for_timeout(300); p.screenshot(path=f'{OUT}/uni-ask-{width}.png')
        check(p, errs, f'universities student {width}'); ctx.close()

    # Shared header: search (Ctrl+K), bell, phone tab bar, header drawn from the last visit
    ctx, p, errs = open_page(br, 'teachers.html', 'kaa', 'admin', 1280)
    p.wait_for_timeout(300)
    if p.inner_text('.bell-n') != '1': problems.append(f'bell: unread count {p.inner_text(".bell-n")!r}')
    p.click('.bell'); p.wait_for_timeout(200)
    if p.query_selector_all('.bell-pop:not([hidden]) .bell-it') .__len__() != 2: problems.append('bell: list not shown')
    p.screenshot(path=f'{OUT}/bell-1280.png')
    if not any(x['name'] == 'notifications_read' for x in p.evaluate('window.__RPC || []')): problems.append('bell: not marked as read')
    p.keyboard.press('Escape')
    p.keyboard.press('Control+k'); p.wait_for_timeout(600)
    p.fill('dialog.gs input', 'testova ayg'); p.wait_for_timeout(200)
    hits = p.evaluate('[...document.querySelectorAll("dialog.gs .gs-it")].map(a => a.getAttribute("href"))')
    if not any(h.startswith('student.html?id=') for h in hits): problems.append(f'search: student not found {hits}')
    p.screenshot(path=f'{OUT}/search-1280.png')
    p.fill('dialog.gs input', 'kaist'); p.wait_for_timeout(150)
    if 'gs_unis' and not p.evaluate('[...document.querySelectorAll("dialog.gs .gs-it b")].some(b => b.textContent.includes("KAIST"))'): problems.append('search: university not found')
    p.fill('dialog.gs input', 'esabat'); p.wait_for_timeout(150)
    if 'reports.html' not in p.evaluate('[...document.querySelectorAll("dialog.gs .gs-it")].map(a => a.getAttribute("href"))'): problems.append('search: page "Esabatlar" not found')
    p.keyboard.press('Enter'); p.wait_for_timeout(400)
    if 'reports.html' not in p.url: problems.append(f'search: Enter did not open the page ({p.url})')
    check(p, errs, 'search'); ctx.close()
    for lang in LANGS:
        ctx, p, errs = open_page(br, 'students.html', lang, 'admin', 360)
        tabs = p.evaluate('[...document.querySelectorAll(".tabbar a")].map(a => a.getAttribute("href"))')
        if len(tabs) != 4 or 'students.html' not in tabs: problems.append(f'tab bar {lang}: {tabs}')
        p.click('.tb-more'); p.wait_for_timeout(300)
        n = p.evaluate('document.querySelectorAll("dialog.sheet a").length')
        if n < 8: problems.append(f'menu sheet {lang}: only {n} items')
        if n != p.evaluate('document.querySelectorAll("#nav > a").length'): problems.append(f'menu sheet {lang}: pages are missing')
        g = p.evaluate('[document.querySelectorAll("dialog.sheet .sheet-g").length, document.querySelectorAll("dialog.sheet .sheet-g[open]").length]')
        if g != [12, 1]: problems.append(f'menu sheet {lang}: groups {g}')
        p.click('dialog.sheet .sheet-g:last-of-type summary'); p.wait_for_timeout(100)
        if not p.is_visible('dialog.sheet a[href="ejournal.html"]'): problems.append(f'menu sheet {lang}: a group did not open')
        p.screenshot(path=f'{OUT}/sheet-{lang}-360.png')
        p.keyboard.press('Escape'); p.wait_for_timeout(100)
        p.click('.gs-btn'); p.wait_for_timeout(500)
        p.screenshot(path=f'{OUT}/search-{lang}-360.png')
        check(p, errs, f'tab bar {lang}'); ctx.close()
    ctx, p, errs = open_page(br, 'tasks.html', 'kaa', 'admin', 1280)
    if not p.evaluate('JSON.parse(localStorage.getItem("portal-me") || "null")?.role === "admin"'): problems.append('header cache: profile not remembered')
    ctx.close()

    # Accessibility: on phones the header fits and its buttons are big enough to tap; every search box and filter has a name
    for pg in ('students.html', 'universities.html#overview', 'teachers.html', 'admin.html'):
        for lang in LANGS:
            ctx, p, errs = open_page(br, pg, lang, 'admin', 360); p.wait_for_timeout(500)
            r = p.evaluate('''(() => {
              const vis = (e) => { const b = e.getBoundingClientRect(); return b.width > 0 && b.height > 0; };
              const small = [...document.querySelectorAll('header .lang-switch button, header .iconbtn, header .gs-btn, .tabbar a, .tabbar button')].filter(vis)
                .filter(e => { const b = e.getBoundingClientRect(); return b.height < 34 || b.width < 30; }).map(e => e.textContent.trim() || e.className);
              const unnamed = [...document.querySelectorAll('input:not([type=hidden]):not([type=checkbox]):not([type=radio]), select, textarea')].filter(vis)
                .filter(e => !e.getAttribute('aria-label') && !(e.id && document.querySelector('label[for="' + e.id + '"]')) && !e.closest('label')).map(e => e.id || e.outerHTML.slice(0, 60));
              const bar = document.querySelector('header .bar'); return { small, unnamed, overflow: bar.scrollWidth > bar.clientWidth + 1 || document.querySelector('header.top').getBoundingClientRect().height > 76 };
            })()''')
            if r['small']: problems.append(f'a11y {pg} {lang}: too small to tap: {r["small"]}')
            if r['unnamed']: problems.append(f'a11y {pg} {lang}: no name for screen readers: {r["unnamed"]}')
            if r['overflow']: problems.append(f'a11y {pg} {lang}: header does not fit on one row on a phone')
            if pg == 'students.html' and lang == 'kaa': p.screenshot(path=f'{OUT}/a11y-header-360.png', clip={'x': 0, 'y': 0, 'width': 360, 'height': 70})
            check(p, errs, f'a11y {pg} {lang}'); ctx.close()

    # In-portal confirm box (no browser pop-ups): Yes -> true, Cancel/Escape -> false, red button for deleting
    for width in (360, 1280):
        ctx, p, errs = open_page(br, 'students.html', 'kaa', 'admin', width)
        p.evaluate('ask(t("confirm_del_cert"), { key: "confirm_del_cert" }).then(v => { window.__ask = v; }), 0'); p.wait_for_timeout(250)
        if not p.query_selector('dialog.ask[open] .btn.danger'): problems.append(f'confirm box {width}px: no red button for a delete question')
        p.screenshot(path=f'{OUT}/confirm-{width}.png')
        p.click('dialog.ask button[value="1"]'); p.wait_for_timeout(50)
        if p.evaluate('window.__ask') is not True: problems.append(f'confirm box {width}px: Yes did not give true')
        p.evaluate('window.__ask = null, ask("?").then(v => { window.__ask = v; }), 0'); p.wait_for_timeout(100); p.keyboard.press('Escape'); p.wait_for_timeout(50)
        if p.evaluate('window.__ask') is not False or p.query_selector('dialog.ask'): problems.append(f'confirm box {width}px: Escape did not cancel')
        check(p, errs, f'confirm box {width}px'); ctx.close()

    # Dashboard: quick actions for staff, none for students
    for role, width in (('admin', 1280), ('admin', 360), ('teacher', 360), ('student', 360)):
        ctx, p, errs = open_page(br, 'dashboard.html', 'kaa', role, width)
        p.wait_for_timeout(300)
        n = p.evaluate('document.querySelectorAll("#quick:not([hidden]) .qa").length')
        if (role != 'student') != (n > 0): problems.append(f'dashboard {role}: {n} quick actions')
        if role == 'admin' and not p.query_selector('#uniCard:not([hidden]) .db-uni-list li'): problems.append('admin dashboard: no universities card with deadlines')
        if role == 'student' and not p.query_selector('#schoolCard .db-uni'): problems.append('student dashboard: no link to the university list')
        p.screenshot(path=f'{OUT}/dashboard-{role}-{width}.png', full_page=True)
        check(p, errs, f'dashboard {role} {width}px'); ctx.close()

    # Teacher view (Dec 2026): own menu without the admin panel, "My class" card, Telegram reminder,
    # no study timer, welcome card not covered by the tiles; Telegram connect on profile → Notifications
    for lang in ('kaa', 'en'):
        for width in (360, 1280):
            ctx = br.new_context(viewport={'width': width, 'height': 780}, is_mobile=width <= 420, has_touch=width <= 420)
            ctx.add_init_script(f"window.__DATA = {DATA}; window.__ROLE = 'teacher'; window.__USER_EXTRA = {{ created_at: new Date().toISOString() }}; localStorage.setItem('portal-lang', '{lang}');")
            ctx.route(re.compile(r'https://cdn\.jsdelivr\.net/npm/@supabase/.*'), lambda r: r.fulfill(body=FAKE, content_type='application/javascript'))
            ctx.route(re.compile(r'https://fonts\.(googleapis|gstatic)\.com/.*'), lambda r: r.abort())
            p = ctx.new_page(); errs = []
            p.on('pageerror', lambda e: errs.append(str(e)))
            p.goto(BASE + 'dashboard.html'); p.wait_for_timeout(900)
            lb = f'teacher dashboard {lang} {width}'
            if p.query_selector('#nav a[href="admin.html"]'): problems.append(f'{lb}: admin panel in the menu')
            if not p.query_selector('#nav a[href="tasks.html"]'): problems.append(f'{lb}: no tasks in the menu')
            if not p.is_visible('#classCard') or '9-A' not in p.inner_text('#classCard'): problems.append(f'{lb}: no "My class" card for 9-A')
            if p.is_visible('#studyCard'): problems.append(f'{lb}: study timer shown to a teacher')
            if not p.is_visible('#tgNudge'): problems.append(f'{lb}: no Telegram reminder')
            w, s2 = p.query_selector('.pr-wel'), p.query_selector('#stats')
            if not w: problems.append(f'{lb}: no welcome card for a new account')
            elif s2 and s2.is_visible() and w.bounding_box()['y'] + w.bounding_box()['height'] > s2.bounding_box()['y'] + 1: problems.append(f'{lb}: welcome card covered by the tiles')
            p.screenshot(path=f'{OUT}/dashboard-teacher-{lang}-{width}.png', full_page=True)
            check(p, errs, lb)
            p.goto(BASE + 'profile.html#notify'); p.wait_for_timeout(600)
            if not p.is_visible('#vNotify') or not p.query_selector('#pfTg #tgOn'): problems.append(f'teacher profile {lang} {width}: no Telegram connect button on the Notifications tab')
            p.screenshot(path=f'{OUT}/profile-notify-{lang}-{width}.png', full_page=True)
            check(p, errs, f'teacher profile {lang} {width}')
            p.goto(BASE + 'students.html?class=3&miss=any'); p.wait_for_timeout(700)
            if p.eval_on_selector('#fClass', 'e => e.options[e.selectedIndex].text').split(' ')[0] != '6-A': problems.append(f'students ?class= {lang} {width}: class from the link not picked')
            if p.eval_on_selector('#fMiss', 'e => e.value') != 'any': problems.append(f'students ?miss= {lang} {width}: filter from the link not picked')
            ctx.close()

    # Round 3 (20 Dec 2026): welcome strip, dark mode switch, new pages, phone tables as cards, guest door
    ctx, p, errs = open_page(br, 'dashboard.html', 'en', 'student', 1280); p.wait_for_timeout(700)
    if p.evaluate("document.querySelectorAll('#wstStrip .wst-c').length") < 2: problems.append('welcome strip: chips missing')
    if '-3' not in (p.inner_text('#wstStrip') if p.query_selector('#wstStrip') else ''): problems.append('welcome strip: no weather')
    p.screenshot(path=f'{OUT}/r3-dashboard-light.png')
    p.click('.thm-btn'); p.wait_for_timeout(400)
    if p.evaluate("document.documentElement.dataset.theme") != 'dark' or p.evaluate("localStorage.getItem('kq-theme')") != 'dark': problems.append('dark mode: switch did nothing')
    p.screenshot(path=f'{OUT}/r3-dashboard-dark.png')
    p.goto(BASE + 'students.html'); p.wait_for_timeout(500)
    if p.evaluate("document.documentElement.dataset.theme") != 'dark': problems.append('dark mode: not kept on the next page')
    p.click('.thm-btn'); p.wait_for_timeout(300)
    check(p, errs, 'round 3 dashboard'); ctx.close()
    for page_name, role in (('timetable.html', 'student'), ('timetable.html', 'teacher'), ('calendar.html', 'student'), ('help.html', 'teacher'), ('help.html', 'student')):
        for width in (360, 1280):
            for lang in (('kaa', 'en') if width == 360 else ('ru',)):
                ctx, p, errs = open_page(br, page_name, lang, role, width); p.wait_for_timeout(700)
                lb = f'{page_name} {role} {lang} {width}'
                if p.query_selector('#view .skel'): problems.append(f'{lb}: still loading')
                if page_name == 'timetable.html' and not p.query_selector('.tw-grid, .tw-one'): problems.append(f'{lb}: no timetable')
                if page_name == 'calendar.html' and not p.query_selector('.kc-month'): problems.append(f'{lb}: no month')
                if page_name == 'help.html':
                    n = p.evaluate("document.querySelectorAll('.hlp-i').length")
                    if n < 8: problems.append(f'{lb}: {n} questions')
                    p.fill('#hlpQ', 'zzzqqq'); p.wait_for_timeout(150)
                    if not p.query_selector('.empty'): problems.append(f'{lb}: no empty state for a search with no answer')
                    p.fill('#hlpQ', ''); p.wait_for_timeout(150)
                p.screenshot(path=f"{OUT}/r3-{page_name.split('.')[0]}-{role}-{lang}-{width}.png", full_page=True)
                check(p, errs, lb); ctx.close()
    ctx, p, errs = open_page(br, 'students.html', 'en', 'admin', 360); p.wait_for_timeout(500)
    p.screenshot(path=f'{OUT}/r3-students-phone.png', full_page=True)
    check(p, errs, 'phone tables'); ctx.close()

    # Pages that changed (D6): must still open without errors
    for page_name in ('admin.html', 'dashboard.html'):
        ctx, p, errs = open_page(br, page_name, 'kaa', 'teacher', 360)
        if errs: problems.append(f'{page_name}: {errs}')
        ctx.close()
    br.close()
srv.shutdown()
print('\n'.join('FAIL  ' + x for x in problems) or f'PASS  pages render in 4 languages at 360 px and 1280 px without errors (screenshots: {OUT})')
sys.exit(1 if problems else 0)
