"""Student page, tab "Keyingi qádem" (student-next.js) and its card on the dashboard (dash-next.js), with invented students in headless Chrome.
Usage: python3 portal/tests/ui/check_student_next.py [screenshot folder]"""
import http.server, json, os, re, socketserver, sys, threading
from datetime import date, timedelta
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-nx'; os.makedirs(OUT, exist_ok=True)
T = date.today(); d = lambda n: (T + timedelta(days=n)).isoformat()
ME = '00000000-0000-0000-0000-0000000000d1'
NAT = 'Umumtaʼlim fanini bilish darajasi toʻgʻrisidagi milliy sertifikat'; IE = 'IELTS (Academic)'
CT = {'cols': {'ma': ['Matematika', 'Mathematics', 'Matematika', 'Математика'], 'en': ['Inglis tili', 'English', 'Ingliz tili', 'Английский язык'], 'fiz': ['Fizika', 'Physics', 'Fizika', 'Физика'], 'kim': ['Ximiya', 'Chemistry', 'Kimyo', 'Химия'],
               'bio': ['Biologiya', 'Biology', 'Biologiya', 'Биология'], 'tar': ['Tariyx', 'History', 'Tarix', 'История'], 'geo': ['Geografiya', 'Geography', 'Geografiya', 'География'], 'kaa': ['Qaraqalpaq tili', 'Karakalpak', 'Qoraqalpoq tili', 'Каракалпакский язык'],
               'uz': ['Ózbek tili', 'Uzbek', 'O‘zbek tili', 'Узбекский язык'], 'ru': ['Rus tili', 'Russian', 'Rus tili', 'Русский язык'], 'ielts': ['IELTS'] * 4, 'sat': ['SAT'] * 4},
      'classes': {}, 'dflt': {}, 'teachers': {}, 'short': {}, 'pairs': [['ma', 'fiz'], ['ma', 'en'], ['bio', 'kim']]}
CT['blocks'] = {k: CT['cols'][k] for k in ('ma', 'fiz', 'kim', 'bio', 'en', 'tar', 'geo')}
# invented students only: this repository is public
NAMES = [('s1', 'Testova Aygúl', 1), ('s2', 'Sınaqov Azat', 1), ('s3', 'Úlgieva Dana', 2), ('s4', 'Mısalov Erjan', 3)]
students = [{'id': i, 'student_code': 'KQM-0000-' + i, 'full_name': n, 'status': 'studying', 'admission_year': 2024, 'current_class_id': c, 'profile_id': ME, 'gender': None, 'left_on': None, 'left_reason': None, 'import_key': None, 'father_name': None, 'admitted_on': None} for i, n, c in NAMES]
def cert(i, s, ty, subj, res, lv, to): return {'id': i, 'student_id': s, 'subject': subj, 'cert_type': ty, 'scope': 'international' if ty == IE else 'national', 'level': lv, 'result': res, 'cert_number': 'TEST ' + str(i), 'valid_from': d(-200), 'valid_to': to, 'file_id': None, 'file_key': None, 'issued_by': None, 'note': None}
certs = [cert(1, 's1', NAT, 'Matematika', '58.5', 'B', d(700)), cert(2, 's1', NAT, 'Tarix', '49', 'C', d(700)), cert(3, 's1', IE, 'Ingliz tili', '7.5', 'C1', d(-20)),
         cert(4, 's2', NAT, 'Matematika', '72', 'A+', d(600)), cert(5, 's2', NAT, 'Fizika', '66', 'A', d(600)), cert(6, 's2', NAT, 'Tarix', '51', 'C+', d(60)),
         cert(7, 's4', NAT, 'Matematika', '61', 'B+', d(500))]
journals, lessons, marks, L = [], [], [], 0
def subject(jid, cls, name, by):   # by = { piima id: (before, now) }
    global L
    journals.append({'id': jid, 'class_id': cls, 'subject': name, 'teacher_name': 'TEST USTAZ', 'teacher_slug': None, 'group_no': None})
    for k, n in enumerate((-80, -70, -60, -50, -20, -14, -8)):
        L += 1; lessons.append({'id': L, 'journal_id': jid, 'date': d(n), 'lesson_no': k + 1, 'term': 2, 'type_name': '', 'topic': 'Sınaq tema', 'homework': None, 'max_score': 10})
        for p, (a, b) in by.items(): marks.append({'lesson_id': L, 'piima_student_id': p, 'grade': str(a if n < -30 else b), 'absent': False, 'excused': False})
subject(1, 1, 'Fizika', {101: (9, 7), 102: (9, 9)}); subject(2, 1, 'Ingliz tili', {101: (8, 9.5), 102: (8, 8)}); subject(3, 2, 'Biologiya', {103: (8, 9.2)}); subject(4, 3, 'Kimyo', {104: (7, 5.5)})
DATA = {'academic_years': [{'id': '2026/2027', 'starts_on': '2026-09-02', 'ends_on': '2027-05-25', 'is_current': True}],
        'classes': [{'id': 1, 'year_id': '2026/2027', 'name': '11-A', 'grade': 11, 'letter': 'A'}, {'id': 2, 'year_id': '2026/2027', 'name': '10-B', 'grade': 10, 'letter': 'B'}, {'id': 3, 'year_id': '2026/2027', 'name': '9-A', 'grade': 9, 'letter': 'A'}, {'id': 4, 'year_id': '2026/2027', 'name': '8-A', 'grade': 8, 'letter': 'A'}],
        'students': students, 'student_exam_certificates': certs, 'teacher_classes': [], 'enrollments': [], 'student_private': [], 'universities': [], 'uni_applications': [], 'uni_letters': [], 'student_documents': [], 'student_identity': [], 'audit_log': [], 'student_notes': [], 'student_profile_extra': [], 'notifications': [],
        'cert_plans': [{'student_id': 's1', 'block1': 'ma', 'block2': 'en', 'native': 'kaa'}, {'student_id': 's2', 'block1': 'ma', 'block2': 'fiz', 'native': 'kaa'}, {'student_id': 's4', 'block1': 'ma', 'block2': 'fiz', 'native': 'kaa'}],
        'cert_tracks': [{'student_id': 's2', 'subject': 'kaa', 'status': 'registered', 'exam_date': d(9), 'teacher_slug': None, 'helped_slug': None, 'note': None}],
        'cert_groups': [{'id': 5, 'subject': 'en', 'title': 'Multilevel', 'active': True}], 'cert_group_members': [], 'cert_mock_scores': [], 'cert_mocks': [],
        'pj_students': [{'piima_id': 101, 'class_id': 1, 'group_no': None, 'student_id': 's1'}, {'piima_id': 102, 'class_id': 1, 'group_no': None, 'student_id': 's2'}, {'piima_id': 103, 'class_id': 2, 'group_no': None, 'student_id': 's3'}, {'piima_id': 104, 'class_id': 3, 'group_no': None, 'student_id': 's4'}],
        'pj_journals': journals, 'pj_lessons': lessons, 'pj_marks': marks}
# with sql/195: chosen universities (invented) and own target scores
def uni(i, name, country, city, ie, sat, dl, tests=None): return {'id': i, 'name': name, 'country': country, 'city': city, 'ielts_min': ie, 'sat_min': sat, 'deadline': dl, 'tests': tests}
UNIS = [uni(1, 'Test University One', 'United States', 'Springfield', 7, None, d(10), 'SAT shárt emes'), uni(2, 'Test University Two', 'South Korea', 'Busan', 6, 1240, d(40)), uni(3, 'Test College Three', 'Hungary', 'Eger', None, None, None), uni(4, 'Test Institute Four', 'Italy', 'Pisa', 5.5, None, d(-9))]
goal = lambda s, u, p, ie=None, sat=None: {'student_id': s, 'university_id': u, 'place': p, 'ielts_goal': ie, 'sat_goal': sat}
SAT = dict(cert(9, 's2', 'Digital Scholastic Assessment Test (Digital SAT)', 'SAT', '1310', None, d(900)), scope='international')
UDATA = dict(DATA, universities=UNIS, student_exam_certificates=certs + [SAT, cert(10, 's2', IE, 'Ingliz tili', '6.5', 'B2', d(300))],
             uni_goals=[goal('s1', 1, 1, 7.5, 1450), goal('s1', 2, 2), goal('s1', 3, 3), goal('s2', 2, 1), goal('s4', 2, 1)])
if __name__ == '__main__':
    problems = []
    def need(ok, what):
        print(('PASS ' if ok else 'FAIL ') + what)
        if not ok: problems.append(what)
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
        def log_message(self, *a): pass
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), Quiet); port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    FAKE = open(os.path.join(HERE, 'fake-supabase.js'), encoding='utf-8').read()
    def page(br, sid, width=1280, lang='en', role='student', data=DATA, dark=False, tab='next'):
        ctx = br.new_context(viewport={'width': width, 'height': 900}, is_mobile=width <= 420, has_touch=width <= 420, color_scheme='dark' if dark else 'light', service_workers='block')
        ctx.add_init_script(f"window.__DATA = {json.dumps(data, ensure_ascii=False)}; window.__ROLE = '{role}'; localStorage.setItem('portal-lang', '{lang}');")
        ctx.route(re.compile(r'https://cdn\.jsdelivr\.net/npm/@supabase/.*'), lambda r: r.fulfill(body=FAKE, content_type='application/javascript'))
        ctx.route(re.compile(r'https://fonts\.(googleapis|gstatic)\.com/.*'), lambda r: r.abort())
        ctx.route('**/data/cert-teachers.json', lambda r: r.fulfill(body=json.dumps(CT, ensure_ascii=False), content_type='application/json'))
        p = ctx.new_page(); errs = []; p.on('pageerror', lambda e: errs.append(str(e)))
        if tab is None: return ctx, p, errs
        p.goto(f'http://127.0.0.1:{port}/portal/student.html?id={sid}#{tab}'); p.wait_for_selector('.sp-tabs', timeout=9000)
        if tab == 'next': p.wait_for_selector('.nx-tasks, #pane .sp-grid', timeout=9000)
        p.wait_for_timeout(900); return ctx, p, errs
    def dash(br, sid, width=1280, lang='en', role='student', data=DATA, dark=False):   # the dashboard, signed in as one student
        x = json.loads(json.dumps(data))
        for q in x['students']: q['profile_id'] = ME if q['id'] == sid else None
        ctx, p, errs = page(br, sid, width, lang, role, x, dark, None)
        p.goto(f'http://127.0.0.1:{port}/portal/dashboard.html'); p.wait_for_selector('#mainView:not([hidden])', timeout=9000); p.wait_for_timeout(1500); return ctx, p, errs
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path=os.environ.get('CHROME') or None)
        ctx, p, errs = page(br, 's1'); need(p.locator('.nx-path li').count() == 5 and 'Compulsory' in p.inner_text('.nx-path'), 'the way to the goal has five named places'); h = p.locator('.nx-task h3').all_text_contents(); txt = p.inner_text('#nxBox')
        need(len(h) == 3 and 'English' in h[0] and 'Get a new' in h[0], f'three tasks; the expired IELTS subject first {h}')
        need('Multilevel' in txt and p.locator('.nx-task a[href*="certificates/groups"]').count() == 1, 'the preparation group of that subject is offered')
        need('Physics: grades have dropped' in txt and '9 → 7' in txt and '8 → 9.5' in txt, 'a falling subject is a task, a rising one is praised')
        a = p.text_content('.nx-pts'); p.screenshot(path=f'{OUT}/a.png', full_page=True)
        p.click('.nx-set'); p.wait_for_selector('.sdm-big'); sure = p.text_content('.sdm-big b'); need(f'give {sure} of 150' in a, f'the same points as the DTM tab {sure}')
        p.fill('#sdmT', '120'); p.dispatch_event('#sdmT', 'change'); p.click('[data-tab="next"]'); p.wait_for_selector('.nx-tasks'); need('of 120' in p.text_content('.nx-pts'), 'a new target counts at once')
        p.click('.nx-task [data-go="journal"]'); p.wait_for_timeout(500); need(p.locator('.sp-tabs .on').get_attribute('data-tab') == 'journal' and not errs, f'the button opens the journal {errs[:1]}'); ctx.close()
        ctx, p, errs = page(br, 's2'); h = p.locator('.nx-task h3').all_text_contents()
        need('exam' in h[0] and 'Karakalpak' in h[0] and 'in 9 days' in p.text_content('.nx-task') and any('Renew' in x and 'History' in x for x in h), f'a booked exam, then a certificate that runs out {h}'); need('Goal reached' in p.text_content('.nx-pts'), 'goal reached'); p.screenshot(path=f'{OUT}/b.png', full_page=True); ctx.close()
        ctx, p, errs = page(br, 's3'); need(p.locator('.nx-start').count() == 1 and 'Choose a field' in p.text_content('.nx-task'), 'without a field: start with a goal'); p.screenshot(path=f'{OUT}/c.png', full_page=True); ctx.close()
        ctx, p, errs = page(br, 's4'); need('ask for help' in p.inner_text('#nxBox') and str(T.year + (3 if T.month > 7 else 2)) in p.text_content('.nx-early') and 'Mathematics' in p.text_content('.nx-early'), 'grade 9: low grades, and a certificate that ends before the own admission'); ctx.close()
        young = json.loads(json.dumps(DATA)); young['students'][0]['current_class_id'] = 4
        ctx, p, errs = page(br, 's1', data=young); need(p.locator('[data-tab="next"]').count() == 0 and not errs, 'grade 8: no tab'); ctx.close()
        other = json.loads(json.dumps(DATA)); other['pj_marks'] = []; other['students'][0]['profile_id'] = None
        ctx, p, errs = page(br, 's1', role='teacher', data=other); need('not visible here' in p.text_content('.nx-foot') and 'student sees the same' in p.text_content('.nx-h') and not errs, 'a teacher sees the page, and is told when grades are not visible'); ctx.close()
        for lang in ('kaa', 'uz', 'ru'):
            for sid in ('s1', 's2', 's3', 's4'):
                ctx, p, errs = page(br, sid, 390, lang); tx = p.inner_text('#nxBox')
                need(p.evaluate('document.documentElement.scrollWidth <= innerWidth') and not errs and not re.search(r'nx_|\{\w\}|undefined|NaN', tx), f'phone {lang} {sid}: no sideways scroll, every word there {errs[:1]}')
                if lang == 'kaa' and sid == 's1': p.screenshot(path=f'{OUT}/phone.png', full_page=True)
                ctx.close()
        # the card on the dashboard: the same steps in the same order as the tab, each line opens its place
        for sid in ('s1', 's2', 's3', 's4'):
            ctx, p, errs = page(br, sid); tab = [x.strip() for x in p.locator('.nx-task h3').all_text_contents()]; ctx.close()
            ctx, p, errs = dash(br, sid); got = [x.strip() for x in p.locator('.nxd-tx b').all_text_contents()]
            need(got == tab and len(got) == (2 if sid == 's3' else 3) and not errs, f'dashboard {sid}: the same steps as the tab {got} {errs[:1]}'); p.screenshot(path=f'{OUT}/dash-{sid}.png'); ctx.close()
        ctx, p, errs = dash(br, 's1'); link = p.locator('.nxd-row a[href="student.html#journal"]'); need(link.count() == 1, 'the falling grades line leads to the journal')
        link.click(); p.wait_for_selector('.sp-tabs .on', timeout=9000); p.wait_for_timeout(600); need(p.locator('.sp-tabs .on').get_attribute('data-tab') == 'journal' and not errs, f'and opens it {errs[:1]}'); ctx.close()
        ctx, p, errs = dash(br, 's1', data=young); need(p.locator('#nextCard').is_hidden() and not errs, f'dashboard, grade 8: no card {errs[:1]}'); ctx.close()
        ctx, p, errs = dash(br, 'nobody'); need(p.locator('#nextCard').is_hidden() and not errs, f'account without a record: no card {errs[:1]}'); ctx.close()
        for role in ('teacher', 'admin'): ctx, p, errs = dash(br, 's1', role=role); need(p.locator('#nextCard').is_hidden() and not errs, f'{role}: no card {errs[:1]}'); ctx.close()
        for lang in ('kaa', 'uz', 'ru'):
            for sid in ('s1', 's3'):
                ctx, p, errs = dash(br, sid, 390, lang); tx = p.inner_text('#nextCard')
                need(p.evaluate('document.documentElement.scrollWidth <= innerWidth') and not errs and tx and not re.search(r'nxd?_|\{\w\}|undefined|NaN', tx), f'dashboard phone {lang} {sid} {errs[:1]}')
                if lang == 'kaa': p.locator('#nextCard').screenshot(path=f'{OUT}/dash-phone-{sid}.png')
                ctx.close()
        ctx, p, errs = dash(br, 's1', dark=True); p.locator('#nextCard').screenshot(path=f'{OUT}/dash-dark.png'); ctx.close()
        # my universities (sql/195)
        ctx, p, errs = page(br, 's1'); need(p.locator('.ugl-h').count() == 0 and not errs, 'before sql/195: no section, no error'); ctx.close()
        ctx, p, errs = page(br, 's1', data=UDATA); c = [' '.join(x.split()) for x in p.locator('.ugl-c').all_inner_texts()]; h = p.locator('.nx-task h3').all_text_contents()
        need(len(c) == 3 and 'expired / 7.5' in c[0] and 'own target' in c[0] and '/ 1450' in c[0] and 'Apply by' in c[0], f'own targets above the minimum count {c[0]}')
        need('university minimum' in c[1] and '/ 1240' in c[1] and c[2].count('No minimum saved') == 2, 'the minimum is used without an own target; nothing saved is said, not guessed')
        need('Test University One: send the application' in h[0] and 'in 10 days' in p.text_content('.nx-task'), f'the deadline is the first step {h}'); p.screenshot(path=f'{OUT}/uni-a.png', full_page=True)
        # choosing: search, limit of three, own target, save
        p.evaluate("window.__RPCFN = { ug_save: a => { const g = window.__DATA.uni_goals; for (let i = g.length; i--;) if (g[i].student_id === a.p_student) g.splice(i, 1); a.p_list.forEach((x, i) => g.push({ student_id: a.p_student, university_id: x.u, place: i + 1, ielts_goal: x.ielts, sat_goal: x.sat })); return a.p_list.length; } }")
        p.click('[data-ugl]'); p.wait_for_selector('.ugl-dlg[open]'); need(p.locator('.ugl-dlg [data-u]:disabled').count() == 1 and p.locator('#uglF').is_visible(), 'three chosen: the fourth cannot be pressed'); p.screenshot(path=f'{OUT}/uni-dlg.png')
        p.click('[data-rm="0"]'); p.fill('#uglQ', 'italy'); need(p.locator('#uglL [data-u]').count() == 1, 'search by country'); p.click('[data-u="4"]'); p.select_option('select[data-i="2"][data-k="ielts"]', '7'); p.click('#uglS'); p.wait_for_selector('.ugl-dlg', state='detached'); p.wait_for_timeout(600)
        sent = p.evaluate("window.__RPC.filter(x => x.name === 'ug_save').pop().a"); need(sent == {'p_student': 's1', 'p_list': [{'u': 2, 'ielts': None, 'sat': None}, {'u': 3, 'ielts': None, 'sat': None}, {'u': 4, 'ielts': 7, 'sat': None}]}, f'saved in this order {sent}')
        need('Test Institute Four' in p.inner_text('.ugl-g') and 'Test University One' not in p.inner_text('#nxBox') and not errs, f'the page and the steps follow at once {errs[:1]}'); ctx.close()
        ctx, p, errs = page(br, 's2', data=UDATA); need(p.locator('.ugl-c.done').count() == 1 and 'Scores reached' in p.inner_text('.ugl-c'), 'both scores reached'); p.screenshot(path=f'{OUT}/uni-b.png', full_page=True); ctx.close()
        ctx, p, errs = page(br, 's3', data=UDATA); need(p.locator('.ugl-empty [data-ugl]').count() == 1, 'nothing chosen: an invitation'); p.screenshot(path=f'{OUT}/uni-c.png', full_page=True); ctx.close()
        ctx, p, errs = page(br, 's4', data=UDATA); tx = p.inner_text('#nxBox'); need('This year' in p.inner_text('.ugl-dl') and 'send the application' not in tx and 'Take the IELTS' in tx, 'grade 9: this year\'s deadline is only information'); ctx.close()
        ctx, p, errs = page(br, 's1', role='admin', data=UDATA); need(p.locator('[data-ugl]').count() == 1 and 'The student’s universities' in p.inner_text('.ugl-h'), 'an admin sees and can change them'); ctx.close()
        ctx, p, errs = page(br, 's1', role='teacher', data=UDATA); need(p.locator('[data-ugl]').count() == 0 and not errs, 'a teacher who is not the class teacher gets no button'); ctx.close()
        ctx, p, errs = page(br, 's1', data=UDATA); tab = [x.strip() for x in p.locator('.nx-task h3').all_text_contents()]; ctx.close(); ctx, p, errs = dash(br, 's1', data=UDATA)
        got = [x.strip() for x in p.locator('.nxd-tx b').all_text_contents()]; need(got == tab and 'send the application' in got[0] and not errs, f'the dashboard has the university steps too {got} {errs[:1]}'); ctx.close()
        for lang in ('kaa', 'uz', 'ru'):
            for sid in ('s1', 's3'):
                ctx, p, errs = page(br, sid, 390, lang, data=UDATA); tx = p.inner_text('#nxBox')
                if sid == 's1' and lang == 'kaa': p.screenshot(path=f'{OUT}/uni-phone.png', full_page=True)
                p.click('[data-ugl]'); p.wait_for_selector('.ugl-dlg[open]'); tx += p.inner_text('.ugl-dlg'); wide = p.evaluate("document.querySelector('.ugl-db').scrollWidth <= document.querySelector('.ugl-db').clientWidth && document.documentElement.scrollWidth <= innerWidth")
                need(wide and not errs and not re.search(r'ugl_|nx_|un_co|\{\w\}|undefined|NaN', tx), f'universities, phone {lang} {sid} {errs[:1]}')
                if sid == 's1' and lang == 'kaa': p.screenshot(path=f'{OUT}/uni-phone-dlg.png')
                ctx.close()
        ctx, p, errs = page(br, 's1', dark=True, data=UDATA); p.locator('.ugl-g').screenshot(path=f'{OUT}/uni-dark.png'); ctx.close()
        ctx, p, errs = page(br, 's1', dark=True); p.screenshot(path=f'{OUT}/dark.png', full_page=True); ctx.close(); br.close()
    print('\n' + ('ALL GOOD' if not problems else f'{len(problems)} problem(s)')); sys.exit(bool(problems))
