"""Data check tab of the certificate tracker (certs.html#check) with invented data in headless Chrome.
Usage: python3 portal/tests/ui/check_data_check.py [screenshot folder]"""
import http.server, json, os, re, socketserver, sys, threading
from datetime import date, timedelta
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-dc'; os.makedirs(OUT, exist_ok=True)
T = date.today(); d = lambda n: (T + timedelta(days=n)).isoformat()
def after(iso, years, shift=-1):
    x = date.fromisoformat(iso); return (x.replace(year=x.year + years, day=min(x.day, 28)) + timedelta(days=x.day - min(x.day, 28) + shift)).isoformat()
NAT = 'Umumtaʼlim fanini bilish darajasi toʻgʻrisidagi milliy sertifikat'; LANG = 'Chet tilini bilish darajasini aniqlash boʻyicha milliy sertifikat'
SAT = 'Digital Scholastic Assessment Test (Digital SAT)'; IE = 'IELTS (Academic)'
# invented students only: this repository is public
CL = [('9-A', 9), ('10-A', 10), ('10-B', 10), ('11-A', 11)]
classes = [{'id': i + 1, 'year_id': '2026/2027', 'name': n, 'grade': g, 'letter': n[-1]} for i, (n, g) in enumerate(CL)]
NAMES = ['Testov Aziz', 'Úlgieva Dana', 'Mısalov Erjan', 'Sınaqova Malika', 'Orınbaev Islam', 'Nurlanova Zarina', 'Tájiriybaev Nurlan', 'Úlgiev Baxıt', 'Mısalova Aysha',
         'Sınaqov Timur', 'Testova Gúlnaz', 'Kórinisov Azat', 'Úlgieva Sabina', 'Mısalov Dawran', 'Testov Jasur', 'Sınaqova Dilnaz']
students = [{'id': f's{i}', 'full_name': n, 'current_class_id': 1 + i % 4, 'status': 'studying', 'profile_id': None} for i, n in enumerate(NAMES)]
students.append({'id': 'g1', 'full_name': 'Pitkergenov Test', 'current_class_id': None, 'status': 'graduated', 'left_on': '2026-06-20', 'profile_id': None})
certs = []
def add(s, ty, subj, res, lv, fr, to, **x):
    n = len(certs) + 1
    certs.append({'id': n, 'student_id': s, 'subject': subj, 'scope': 'international' if ty in (IE, SAT) else 'national', 'cert_type': ty, 'level': lv, 'result': res, 'cert_number': f'TEST {100000 + n}', 'issued_by': None,
                  'valid_from': fr, 'valid_to': to, 'note': None, 'file_id': f'f{n}', 'file_key': None, 'eduerp_id': None, 'added_by': None, 'added_at': None, **x})
OK = d(-60)
for i, (r, l) in enumerate([('70.4', 'A+'), ('66.1', 'A'), ('61.2', 'B+'), ('57.3', 'B'), ('52.0', 'C+'), ('47.7', 'C'), ('58.8', 'B'), ('63.3', 'B+'), ('49.1', 'C'), ('72.9', 'A+'), ('55.5', 'B'), ('51.2', 'C+')]):
    add(f's{i}', NAT, ['Matematika', 'Tarix', 'Fizika'][i % 3], r, l, OK, after(OK, 3))
add('s1', SAT, 'SAT', '980', 'A+', d(-200), after(d(-200), 3))                    # 13 level
add('s2', NAT, 'Kimyo', '58.2', 'A', OK, after(OK, 3))                            # 14 band
add('s3', IE, 'Ingliz tili', '7.5', 'C1', d(-750), d(-20))                        # 15 expired
add('s7', IE, 'Ingliz tili', '6.5', 'B2', d(-690), d(40))                         # 16 40 days left
B = d(-57)
for s in ('s0', 's4', 's5', 's6', 's8'): add(s, LANG, 'Ingliz tili', '53', 'B2', B, after(B, 2, 1))   # 17-21 same unusual end date
add('s9', NAT, 'Biologiya', '56', 'B', OK, after(OK, 3), file_id=None)            # 22 no PDF
add('s10', NAT, 'Kimyo', '57', 'B', OK, after(OK, 3), cert_number=None)           # 23 no number
add('g1', NAT, 'Matematika', '57', 'B', OK, after(OK, 3), file_id=None)           # 24 graduate, no PDF
add('g1', NAT, 'Tarix', None, 'A', None, None, file_id=None, cert_number=None)    # 25 graduate, only a level
plans = [{'student_id': f's{i}', 'block1': 'ma', 'block2': 'fiz', 'native': 'kaa'} for i in range(16) if i not in (13, 14)]
DATA = {'classes': classes, 'teacher_classes': [], 'teachers': [{'slug': 'test-bir', 'full_name': 'Sınaqbaev Bir', 'profile_id': None}], 'students': students, 'student_exam_certificates': certs, 'cert_plans': plans,
        'cert_tracks': [], 'cert_groups': [{'id': 1, 'subject': 'fiz', 'title': 'Fizika A', 'teacher_slug': None, 'tutor': 'Test Ustaz', 'days': [2, 4], 'start_time': '15:00', 'end_time': '16:30', 'place': 'school', 'room': None, 'active': True, 'created_by': None}],
        'cert_group_members': [{'group_id': 1, 'student_id': 's0'}], 'notifications': []}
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
    def page(br, width, lang='en', role='admin', dark=False, data=DATA):
        ctx = br.new_context(viewport={'width': width, 'height': 900}, is_mobile=width <= 420, has_touch=width <= 420, color_scheme='dark' if dark else 'light')
        ctx.add_init_script(f"window.__DATA = {json.dumps(data, ensure_ascii=False)}; window.__ROLE = '{role}'; localStorage.setItem('portal-lang', '{lang}');")
        ctx.route(re.compile(r'https://cdn\.jsdelivr\.net/npm/@supabase/.*'), lambda r: r.fulfill(body=FAKE, content_type='application/javascript'))
        ctx.route(re.compile(r'https://fonts\.(googleapis|gstatic)\.com/.*'), lambda r: r.abort())
        p = ctx.new_page(); errs = []; p.on('pageerror', lambda e: errs.append(str(e)))
        p.goto(f'http://127.0.0.1:{port}/portal/certs.html?c=10-A#check'); p.wait_for_selector('.ccx-tiles', timeout=9000); p.wait_for_timeout(1000)
        return ctx, p, errs
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path=os.environ.get('CHROME') or None)
        ctx, p, errs = page(br, 1280)
        got = p.evaluate('Object.fromEntries(ccChecks().map(c => [c.id, c.items.length]))')
        want = {'band': 1, 'level': 1, 'dates': 1, 'expired': 1, 'ielts': 1, 'nofield': 2, 'empty': 1, 'nofile': 1, 'nofileleft': 1, 'noscoreleft': 1, 'groupinfo': 1, 'teachers': 1}
        need({k: v for k, v in got.items() if v} == want, f'every planted mistake is found, nothing else {got}')
        need(p.text_content('#ccN') == '12', f"number on the tab counts high and middle ones {p.text_content('#ccN')}")
        need('58.2 · B' in p.text_content('[data-id="band"]') and 'Mısalov Erjan' in p.text_content('[data-id="band"]'), 'the row shows what is written and what is expected')
        p.screenshot(path=f'{OUT}/desktop.png', full_page=True)
        g = p.locator('[data-id="noscoreleft"]'); need('Pitkergenov Test' in g.inner_text() and '2026' in g.inner_text() and 'Tarix' not in p.text_content('[data-id="nofileleft"]'), 'graduate without a score: own list, year shown, not in two lists')
        need(p.evaluate('ccHero(ccChecks()).includes("23")'), 'the ring still counts only those who study now')
        g.locator('[data-act]').click(); need(p.input_value('#caLevel') == 'A' and 'Pitkergenov Test · 2026' in p.inner_text('#caWho'), 'Fix opens the graduate\'s certificate'); p.keyboard.press('Escape')
        # fix opens the record itself; nothing is written before Save; the list is read again afterwards
        p.evaluate('window.__WRITES = []'); p.click('[data-id="band"] [data-act]')
        need(p.is_visible('#dlgCertAdd') and p.input_value('#caLevel') == 'A' and p.input_value('#caNo') == 'TEST 100014', 'Fix opens this certificate with its present values')
        need(p.evaluate('window.__WRITES.length') == 0, 'opening writes nothing')
        p.evaluate("__DATA.student_exam_certificates.find(c => c.id === 14).level = 'B'"); p.fill('#caLevel', 'B'); p.click('#caSave'); p.wait_for_timeout(700)
        w = p.evaluate('window.__WRITES'); need(len(w) == 1 and w[0]['op'] == 'update' and w[0]['v']['level'] == 'B', f'Save changes this one record {len(w)}')
        need(p.locator('[data-id="band"]').count() == 0 and p.text_content('#ccN') == '11', 'after saving the corrected record is gone from the list')
        # it is right: hidden, survives a reload, comes back when the record changes
        p.click('[data-g="wrong"]'); p.click('[data-id="dates"] [data-okall]'); p.wait_for_timeout(100)
        need(p.locator('[data-id="dates"]').count() == 0 and 'Hidden: 5' in p.text_content('#ccHid'), '"All are right" hides the whole group')
        need(p.evaluate('window.__WRITES.length') == 1, 'hiding writes nothing to the database')
        p.click('#ccHid'); need(p.locator('[data-id="dates"]').count() == 1, 'hidden ones can be seen again'); p.click('#ccHid')
        p.evaluate("__DATA.student_exam_certificates.find(c => c.id === 17).result = '54'"); p.click('#ccRe'); p.wait_for_timeout(400)
        need(p.locator('[data-id="dates"] li').count() == 1, 'a changed record comes back')
        # filters and views
        p.click('[data-g=""]'); p.select_option('#ccCls', '11-A'); need('Sınaqova Malika' in p.text_content('#ccList') and 'Úlgieva Dana' not in p.text_content('#ccList'), 'class filter')
        p.select_option('#ccCls', ''); p.fill('#ccQ', 'dana'); need(p.locator('#ccList .ccx-who').count() == 1, 'name search')
        p.fill('#ccQ', ''); p.click('[data-by="stu"]'); need(p.locator('.ccx-stu').count() >= 6, 'view by student'); p.screenshot(path=f'{OUT}/student.png', full_page=True)
        with p.expect_download() as dl: p.click('#ccXl')
        need(dl.value.suggested_filename.endswith('.xlsx'), 'Excel file')
        need(not errs, f'no JavaScript errors {errs[:2]}'); ctx.close()
        for lang in ('kaa', 'uz', 'ru'):
            ctx, p, errs = page(br, 390, lang)
            need(p.evaluate('document.documentElement.scrollWidth <= innerWidth') and not errs and 'cc_' not in p.inner_text('#viewC'), f'phone, {lang}: no sideways scroll, every label there {errs[:1]}')
            if lang == 'kaa': p.screenshot(path=f'{OUT}/phone.png', full_page=True)
            ctx.close()
        ctx, p, errs = page(br, 1280, dark=True); p.screenshot(path=f'{OUT}/dark.png'); ctx.close()
        ctx, p, errs = page(br, 1280, role='teacher')
        need(p.locator('#ccList [data-act="cert"]').count() == 0 and p.locator('[data-id="nofileleft"]').count() == 0 and not errs, 'a teacher without a class sees the findings but gets no Fix button'); ctx.close()
        # shared marks (sql/191): written once, seen on another device, old marks of this device are handed over
        SRV = '''window.__OK = %s; window.__RPCFN = { cc_ok_list: () => window.__OK, cc_ok_set: (a) => { if (window.__DENY) return { __error: { code: '42501', message: 'only the class teacher or an admin' } };
          a.p_rows.forEach(r => { window.__OK = window.__OK.filter(o => o.c !== r.c || o.k !== r.k); if (a.p_on) window.__OK.push({ ...r, who: 'Test Admin', at: '2026-12-26' }); }); return a.p_rows.length; } };'''
        ctx, p, errs = page(br, 1280); old = p.evaluate("ccFlat(ccChecks().find(c => c.id === 'dates').items).map(i => i.key)")
        p.evaluate(SRV % '[]'); p.evaluate("(k) => localStorage.setItem('cc-ok', JSON.stringify(k))", old); p.click('#ccRe'); p.wait_for_timeout(500)
        need(p.evaluate('window.__OK.length') == 5 and p.evaluate("localStorage.getItem('cc-ok')") is None and p.locator('[data-id="dates"]').count() == 0, 'marks of this device become shared once')
        p.click('[data-id="band"] [data-ok]'); p.wait_for_timeout(200); need(p.evaluate('window.__OK.length') == 6 and p.locator('[data-id="band"]').count() == 0, 'a new mark is saved for everyone')
        p.evaluate('window.__DENY = true'); p.click('[data-id="expired"] [data-ok]'); p.wait_for_timeout(200); need(p.locator('[data-id="expired"]').count() == 1, 'when the database refuses, the finding stays'); p.evaluate('window.__DENY = false')
        ok = p.evaluate('JSON.stringify(window.__OK)'); need(not errs, f'no errors {errs[:1]}'); ctx.close()
        ctx, p, errs = page(br, 1280, role='teacher'); p.evaluate(SRV % ok); p.click('#ccRe'); p.wait_for_timeout(400)
        need(p.locator('[data-id="dates"]').count() == 0 and p.locator('#ccList [data-ok]').count() == 0, 'another person no longer sees them; without a class there is no ✓ button')
        p.click('#ccHid'); need('Checked by Test Admin, 26.12.2026' in p.text_content('#ccList') and not errs, 'the hidden list says who checked and when'); p.screenshot(path=f'{OUT}/shared.png', full_page=True); ctx.close()
        br.close()
    print('\n' + ('ALL GOOD' if not problems else f'{len(problems)} problem(s)')); sys.exit(bool(problems))
