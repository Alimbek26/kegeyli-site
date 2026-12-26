"""Certificate tracker (certs.html) with invented data in headless Chrome. Fails on JavaScript errors and on
missing behaviour. Usage: python3 portal/tests/ui/check_certs.py [screenshot folder]
Checks: student panel (with previous/next), subject totals, arrow keys, remembered filters, phone layout (no sideways scroll, cards), undo after a quick change, import student search.
(The "/" key already opens the portal-wide search, config.js, so the tracker does not take it.)"""
import http.server, json, os, re, socketserver, sys, threading
from datetime import date, timedelta
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-certs'
os.makedirs(OUT, exist_ok=True)
d = lambda n: (date.today() + timedelta(days=n)).isoformat()
# invented students only: this repository is public
classes = [{'id': 1, 'year_id': '2026/2027', 'name': '10-A', 'grade': 10, 'letter': 'A'}, {'id': 2, 'year_id': '2026/2027', 'name': '11-A', 'grade': 11, 'letter': 'A'}]
names = ['Testov Aziz', 'Úlgieva Dana', 'Mısalov Erjan', 'Sınaqova Malika', 'Orınbaev Islam', 'Nurlanova Zarina']
students = [{'id': f's{i}', 'full_name': n, 'current_class_id': 1 + i % 2, 'status': 'studying', 'profile_id': None} for i, n in enumerate(names)]
NAT = 'Umumtaʼlim fanini bilish darajasi toʻgʻrisidagi milliy sertifikat'
certs = [{'id': 1, 'student_id': 's0', 'subject': 'Matematika', 'scope': 'national', 'cert_type': NAT, 'level': 'A+', 'result': '70.1', 'cert_number': 'UZ26 100001',
          'issued_by': 'Agentlik', 'valid_from': d(-20), 'valid_to': d(1075), 'note': None, 'file_id': 'f1', 'file_key': None, 'eduerp_id': None, 'added_by': None, 'added_at': d(-20) + 'T10:00:00Z'},
         {'id': 2, 'student_id': 's0', 'subject': 'Ingliz tili', 'scope': 'international', 'cert_type': 'IELTS (Academic)', 'level': 'B2', 'result': '6.5', 'cert_number': None,
          'issued_by': 'British Council', 'valid_from': d(-700), 'valid_to': d(30), 'note': None, 'file_id': None, 'file_key': None, 'eduerp_id': None, 'added_by': None, 'added_at': None}]
def cert(i, sid, subj, lv, res):
    return {'id': i, 'student_id': sid, 'subject': subj, 'scope': 'national', 'cert_type': NAT, 'level': lv, 'result': res, 'cert_number': None, 'issued_by': None,
            'valid_from': d(-100), 'valid_to': d(900), 'note': None, 'file_id': None, 'file_key': None, 'eduerp_id': None, 'added_by': None, 'added_at': None}
certs += [cert(10, 's1', 'Tarix', 'C', '49.5'), cert(11, 's3', 'Matematika', 'C+', '54.2'), cert(12, 's5', 'Fizika', 'B', '57'), cert(13, 's5', 'Biologiya', 'B+', '61')]
GROUPS = [{'id': 1, 'subject': 'fiz', 'title': 'Fizika A', 'teacher_slug': None, 'tutor': 'Test Ustaz', 'days': [2, 4], 'start_time': '15:00', 'end_time': '16:30', 'place': 'school', 'room': '12',
           'centre': None, 'address': None, 'map_url': None, 'starts_on': None, 'ends_on': None, 'exam_date': None, 'note': None, 'active': True, 'created_by': None}]
MEMBERS = [{'group_id': 1, 'student_id': 's0'}, {'group_id': 1, 'student_id': 's2'}]
MOCKS = [{'id': 1, 'group_id': 1, 'title': 'Sınaq 1', 'taken_on': d(-14), 'max_score': 100}, {'id': 2, 'group_id': 1, 'title': 'Sınaq 2', 'taken_on': d(-3), 'max_score': 100}]
SCORES = [{'mock_id': 1, 'student_id': 's0', 'score': 72}, {'mock_id': 2, 'student_id': 's0', 'score': 78}, {'mock_id': 1, 'student_id': 's2', 'score': 55}, {'mock_id': 2, 'student_id': 's2', 'score': 65}]
DATA = json.dumps({'classes': classes, 'teacher_classes': [], 'teachers': [], 'students': students, 'student_exam_certificates': certs,
  'cert_plans': [{'student_id': 's0', 'block1': 'ma', 'block2': 'fiz', 'native': 'kaa'}],
  'cert_tracks': [{'student_id': 's0', 'subject': 'tar', 'status': 'registered', 'exam_date': d(5), 'teacher_slug': None, 'helped_slug': None, 'note': 'Qosımsha sabaq sárshembi'}],
  'cert_groups': [], 'cert_group_members': [], 'notifications': []}, ensure_ascii=False)
DATA_OPP = json.dumps({**json.loads(DATA), 'cert_groups': GROUPS, 'cert_group_members': MEMBERS, 'cert_mocks': MOCKS, 'cert_mock_scores': SCORES}, ensure_ascii=False)
DATA_DTM = json.dumps({**json.loads(DATA), 'cert_plans': [{'student_id': 's0', 'block1': 'ma', 'block2': 'fiz', 'native': 'kaa'},
  {'student_id': 's1', 'block1': 'tar', 'block2': 'en', 'native': 'kaa'}],
  'cert_tracks': json.loads(DATA)['cert_tracks'] + [{'student_id': 's1', 'subject': 'en', 'status': 'registered', 'exam_date': d(20), 'teacher_slug': None, 'helped_slug': None, 'note': None}],
  'cert_groups': [{**GROUPS[0], 'id': 7, 'subject': 'kaa', 'title': 'Qaraqalpaq A'}], 'cert_group_members': [{'group_id': 7, 'student_id': 's0'}],
  'cert_mocks': [{'id': 7, 'group_id': 7, 'title': 'Sınaq 1', 'taken_on': d(-20), 'max_score': 100}, {'id': 8, 'group_id': 7, 'title': 'Sınaq 2', 'taken_on': d(-5), 'max_score': 100}],
  'cert_mock_scores': [{'mock_id': 7, 'student_id': 's0', 'score': 66}, {'mock_id': 8, 'student_id': 's0', 'score': 74}]}, ensure_ascii=False)
FAKE = open(os.path.join(HERE, 'fake-supabase.js'), encoding='utf-8').read()
problems = []
def need(ok, what):
    print(('PASS ' if ok else 'FAIL ') + what)
    if not ok: problems.append(what)

class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
srv = socketserver.TCPServer(('127.0.0.1', 0), Quiet); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f'http://127.0.0.1:{port}/portal/certs.html?c=10-A'

def page(br, width, url=None, data=None):
    ctx = br.new_context(viewport={'width': width, 'height': 820}, is_mobile=width <= 420, has_touch=width <= 420)
    ctx.add_init_script(f"window.__DATA = {data or DATA}; window.__ROLE = 'admin'; localStorage.setItem('portal-lang', 'en');")
    ctx.route(re.compile(r'https://cdn\.jsdelivr\.net/npm/@supabase/.*'), lambda r: r.fulfill(body=FAKE, content_type='application/javascript'))
    ctx.route(re.compile(r'https://fonts\.(googleapis|gstatic)\.com/.*'), lambda r: r.abort())
    p = ctx.new_page(); errs = []
    p.on('pageerror', lambda e: errs.append(str(e)))
    p.goto(url or URL); p.wait_for_selector('#rows .ct-c', state='attached', timeout=8000); p.wait_for_timeout(300)
    return ctx, p, errs

with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path=os.environ.get('CHROME') or None)
    # 1. student panel
    ctx, p, errs = page(br, 1280)
    who = p.locator('#rows [data-who]')
    need(who.count() == 3, 'each student name opens a panel (3 students in 10-A)')
    if who.count():
        p.locator('#rows [data-who]', has_text='Testov Aziz').click(); p.wait_for_timeout(300)
        need(p.is_visible('#sp'), 'student panel opens')
        txt = p.text_content('#sp') or ''
        need('Testov Aziz' in txt and 'UZ26 100001' in txt and 'A+' in txt, 'panel lists the student and every certificate with its number')
        need(p.locator('#sp [data-cedit]').count() == 2, 'panel offers edit on each certificate')
        need('?' in p.url and 's=s0' in p.url, 'panel has its own link (s=student)')
        p.screenshot(path=f'{OUT}/panel.png')
        p.keyboard.press('Escape'); p.wait_for_timeout(200)
        need(not p.is_visible('#sp'), 'Escape closes the panel')
    # 2. undo after a quick change
    p.evaluate('window.__WRITES = []')
    cell = p.locator('#rows button.ct-c[data-k="fiz"]').first
    cell.click(button='right'); p.wait_for_timeout(150)
    p.click('#qm [data-q="preparing"]'); p.wait_for_timeout(500)
    need(p.locator('#undo').count() == 1 and p.is_visible('#undo'), 'an Undo button appears after a quick change')
    if p.locator('#undo').count():
        p.click('#undo button'); p.wait_for_timeout(500)
        w = p.evaluate('window.__WRITES')
        need(any(x['name'] == 'cert_tracks' and x['op'] == 'delete' for x in w), 'Undo removes the change it made')
    # 6. subject totals under the table
    p.keyboard.press('Escape')
    need(p.locator('#tf td').count() >= 13, 'a totals row under the table, one cell per subject')
    ma = p.locator('#tf [data-tk="ma"]')
    need(ma.count() == 1 and (ma.text_content() or '').strip().startswith('1'), 'Maths total counts the one Maths certificate')
    # 7. arrow keys move between cells
    first = p.locator('#rows tr').first.locator('button.ct-c').first
    first.focus(); k0 = first.get_attribute('data-k')
    p.keyboard.press('ArrowRight')
    need(p.evaluate("document.activeElement.dataset.k") != k0 and p.evaluate("document.activeElement.classList.contains('ct-c')"), 'ArrowRight moves to the next subject')
    p.keyboard.press('ArrowDown')
    need(p.evaluate("document.activeElement.closest('tr') === document.querySelectorAll('#rows tr')[1]"), 'ArrowDown moves to the next student')
    # 8. previous / next student inside the panel
    p.locator('#rows [data-who]', has_text='Testov Aziz').click(); p.wait_for_timeout(300)
    p.keyboard.press('ArrowLeft'); p.wait_for_timeout(300)
    need('Orınbaev Islam' in (p.text_content('#spT') or ''), 'ArrowLeft in the panel shows the previous student')
    need(p.locator('#sp [data-sp="next"]').count() == 1, 'panel has previous / next buttons')
    p.keyboard.press('Escape')
    # 9. filters are remembered on this device
    p.click('#flags [data-flag="none"]'); p.wait_for_timeout(200)
    p.reload(); p.wait_for_selector('#rows .ct-c', timeout=8000); p.wait_for_timeout(400)
    need(p.locator('#flags [data-flag="none"][aria-pressed="true"]').count() == 1, 'filters are remembered after reload')
    need(not errs, f'no JavaScript errors on desktop {errs[:2]}')
    ctx.close()
    # 10. exam date and teacher's note visible in the cell
    ctx, p, errs = page(br, 1280)
    p.evaluate("localStorage.removeItem('ct-fl')"); p.reload(); p.wait_for_selector('#rows .ct-c'); p.wait_for_timeout(300)
    tar = p.locator('#rows button.ct-c[data-k="tar"].k-b')
    exam = (date.today() + timedelta(days=5)).strftime('%d.%m')
    need(tar.count() == 1 and exam in (tar.text_content() or ''), 'registered cell shows the exam date')
    need(tar.count() == 1 and 'hasnote' in (tar.get_attribute('class') or '') and 'sárshembi' in (tar.get_attribute('title') or ''), 'a cell with a teacher note is marked and shows the note')
    # 11. the address keeps the filters, and a link restores them
    p.click('#flags [data-flag="none"]'); p.wait_for_timeout(200)
    need('f=none' in p.url, 'the page address keeps the chosen filters')
    ctx.close()
    ctx, p, errs = page(br, 1280, URL + '&subj=ma&f=nofield')
    need(p.input_value('#fSubj') == 'ma' and p.locator('#flags [data-flag="nofield"][aria-pressed="true"]').count() == 1, 'a link with filters opens with those filters')
    # 12. saved views
    p.click('#vSave'); p.wait_for_timeout(200)
    p.fill('#vName', 'Matematika joq'); p.click('#vOk'); p.wait_for_timeout(300)
    need(p.locator('.ct-view', has_text='Matematika joq').count() == 1, 'a view can be saved with a name')
    p.reload(); p.wait_for_selector('#rows .ct-c'); p.wait_for_timeout(300)
    need(p.locator('.ct-view', has_text='Matematika joq').count() == 1, 'saved views stay after reload')
    need(not errs, f'no JavaScript errors (views) {errs[:2]}')
    ctx.close()
    # 13. "needed, nobody on it" filter, screen-reader labels, parent sheet, refresh on return
    ctx, p, errs = page(br, 1280, URL + '&f=gap')
    need(p.locator('#flags [data-flag="gap"]').count() == 1, 'a filter for needed subjects nobody is working on')
    need(p.locator('#rows tr').count() == 1 and 'Testov Aziz' in (p.text_content('#rows') or ''), 'gap filter shows only the student with a needed subject and no action')
    lab = p.locator('#rows button.ct-c[data-k="ma"]').first.get_attribute('aria-label') or ''
    need('Testov Aziz' in lab and 'Maths' in lab, 'each cell has a spoken label with student and subject')
    p.evaluate('window.print = () => { window.__PRINTED = true }')
    p.locator('#rows [data-who]', has_text='Testov Aziz').click(); p.wait_for_timeout(300)
    p.click('#sp [data-sp="print"]'); p.wait_for_timeout(300)
    sheet = p.text_content('#psheet') or ''
    need(p.evaluate('window.__PRINTED === true') and 'Testov Aziz' in sheet and 'UZ26 100001' in sheet, 'panel prints a one-page summary for parents')
    p.evaluate("LOADED_AT = 0; document.dispatchEvent(new Event('visibilitychange'))"); p.wait_for_timeout(600)
    need(p.evaluate('Date.now() - LOADED_AT < 5000'), 'returning to the page after a while reloads the data')
    need(not errs, f'no JavaScript errors (round 4) {errs[:2]}')
    ctx.close()
    # 14. sticky header, crosshair, search by field, Excel of the selected students
    ctx, p, errs = page(br, 1280)
    p.evaluate("localStorage.removeItem('ct-fl')"); p.goto(URL); p.wait_for_selector('#rows .ct-c'); p.wait_for_timeout(300)
    p.evaluate("document.body.style.paddingBottom = '1500px'; scrollTo(0, document.querySelector('#th').getBoundingClientRect().top + scrollY + 60)"); p.wait_for_timeout(100)
    hb = p.evaluate("(() => { const h = document.querySelector('header.top').getBoundingClientRect(), t = document.querySelector('#th th').getBoundingClientRect(); return [Math.round(h.bottom), Math.round(t.top)] })()")
    need(abs(hb[0] - hb[1]) <= 2, f'the table header stays visible just under the top bar while scrolling {hb}')
    p.evaluate("document.body.style.paddingBottom = ''; scrollTo(0, 0)")
    p.locator('#rows button.ct-c[data-k="fiz"]').first.hover(); p.wait_for_timeout(100)
    need(p.locator('#th th.hl').count() == 1 and 'PHYS' in (p.locator('#th th.hl').text_content() or '').upper(), 'hovering a cell highlights its subject column')
    p.fill('#q', 'physics'); p.wait_for_timeout(200)
    need(p.locator('#rows tr').count() == 1 and 'Testov Aziz' in (p.text_content('#rows') or ''), 'search also finds students by their field')
    p.fill('#q', ''); p.wait_for_timeout(200)
    p.locator('#rows [data-sel]').first.check(); p.wait_for_timeout(100)
    with p.expect_download() as dl: p.click('#xlsBtn')
    p.wait_for_timeout(200)
    need('1 ' in (p.evaluate("[...document.querySelectorAll('.toast, [role=status]')].map(e=>e.textContent).join(' | ')") or ''), 'Excel exports only the selected students when some are ticked')
    need(not errs, f'no JavaScript errors (round 5) {errs[:2]}')
    ctx.close()
    # 15. Opportunities: who is ready to register (mock tests), who should retake (points to the next level)
    ctx, p, errs = page(br, 1280, URL + '#opps', DATA_OPP)
    p.wait_for_selector('#opReady', timeout=8000); p.wait_for_timeout(400)
    ready = p.text_content('#opReady') or ''
    need('Testov Aziz' in ready and 'Physics' in ready, 'ready list: a student whose last two mocks average above the pass mark')
    need('Mısalov Erjan' in (p.text_content('#opAlmost') or ''), 'almost-ready list: last mock within 10% of the pass mark')
    first = p.locator('#opRetake tbody tr').first.text_content() or ''
    need('Sınaqova Malika' in first and '2.8' in first, 'retake list: closest to the next level first, with the points still needed')
    need('46' not in (p.text_content('#opLv') or '') and '57' in (p.text_content('#opLv') or ''), 'level boundaries are learned from the school\'s own certificates and shown')
    bio = [r for r in p.locator('#opRetake tbody tr').all_text_contents() if 'Biology' in r]
    need(bio and 'A' in bio[0] and 'A+' not in bio[0] and '?' in bio[0], 'retake shows the very next level, with "?" when its boundary is not known yet')
    p.fill('#opTh', '80'); p.dispatch_event('#opTh', 'change'); p.wait_for_timeout(300)
    need('Testov Aziz' not in (p.text_content('#opReady') or '') and 'Testov Aziz' in (p.text_content('#opAlmost') or ''), 'changing the pass mark moves students between lists')
    p.fill('#opTh', '70'); p.dispatch_event('#opTh', 'change'); p.wait_for_timeout(300)
    p.evaluate('window.__WRITES = []')
    p.locator('#opReady [data-reg]').first.click(); p.wait_for_timeout(200)
    p.fill('#mexam', d(30)); p.click('#mok'); p.wait_for_timeout(500)
    w = p.evaluate('window.__WRITES')
    need(any(x['name'] == 'cert_tracks' and x['op'] == 'insert' and x['v'][0]['status'] == 'registered' for x in w), '"Register" marks the student as registered with the exam date')
    p.screenshot(path=f'{OUT}/opps.png', full_page=True)
    need(not errs, f'no JavaScript errors (opportunities) {errs[:2]}')
    ctx.close()
    # 16. DTM points: what the certificates already guarantee out of 189
    ctx, p, errs = page(br, 1280, URL + '#dtm', DATA_DTM)
    p.wait_for_selector('.dtm-ks', timeout=8000); p.wait_for_timeout(300)
    need(p.is_visible('#viewD') and p.get_attribute('#tabD', 'aria-selected') == 'true', 'DTM tab opens from its link (#dtm)')
    rows = p.locator('.dtm-row')
    need(rows.count() == 1 and 'Úlgieva Dana' in (rows.first.text_content() or '') and '81.8' in (rows.first.text_content() or ''),
         'grade 11 first: history C 49.5 as 1st subject (49.5 ÷ 65 × 93 = 70.83) and as compulsory (full 11) = 81.8')
    need(p.locator('.dtm-nb').count() == 2, 'students without a field are listed apart (2 in grade 11)')
    p.evaluate('window.__WRITES = []')
    p.click('[data-dtg="all"]'); p.wait_for_timeout(200)
    names = p.locator('.dtm-who b').all_text_contents()
    need(names[:2] == ['Testov Aziz', 'Úlgieva Dana'], f'all grades, most guaranteed points first {names}')
    top = p.locator('.dtm-row').first.text_content() or ''
    need('104' in top and 'Physics' in top, 'maths A+ = 93 as 1st subject + 11 as compulsory maths = 104; next step names physics (+63)')
    p.locator('[data-dto="0"]').click(); p.wait_for_timeout(200)
    need(p.locator('.dtm-tbl tbody tr').count() == 5, 'opening a student shows all five places of the test with the certificate used')
    need(p.locator('.dtm-alt span').count() >= 1, 'shows other fields with the same certificates')
    need(p.get_attribute('[data-dto="0"]', 'aria-expanded') == 'true', 'the open row is announced to screen readers')
    p.screenshot(path=f'{OUT}/dtm.png', full_page=True)
    goal = p.text_content('.dtm-row.on .dtm-goal') or ''
    need('46' in goal and '55%' in goal, f'target 150: 46 more needed, about 55% of the test still left ({goal})')
    need('Physics 22/30' in (p.text_content('.dtm-few') or ''), 'fewest correct answers to reach the target: 22 of 30 in physics')
    p.select_option('#dtWiC', 'fiz'); p.fill('#dtWiV', '66'); p.wait_for_timeout(200)
    wi = p.text_content('#dtWiR') or ''
    need('167' in wi and '+63' in wi, f'what if: a physics certificate of 66 gives 167 (+63) ({wi[:60]})')
    p.fill('#dtWiV', 'abc'); p.wait_for_timeout(150)
    need(p.locator('#dtWiR .x').count() == 1, 'what if: explains when the typed value is not a score or level')
    p.fill('#dtWiV', '66'); p.wait_for_timeout(150); p.screenshot(path=f'{OUT}/dtm-whatif.png', full_page=True)
    p.select_option('#dtWiF', 'ma|en'); p.fill('#dtWiV', ''); p.wait_for_timeout(150)
    need('104' in (p.text_content('#dtWiR') or ''), 'what if: another field with the same certificates')
    need(p.evaluate("window.__WRITES ? window.__WRITES.length : 0") == 0, 'what if saves nothing')
    gain = p.locator('.dtm-gain li')
    need(gain.count() >= 3 and 'Physics' in (p.text_content('.dtm-gain') or ''), 'school view: which certificates would add the most points')
    need('1 student ·' in (p.text_content('.dtm-gain') or '') and '1 students' not in (p.text_content('.dtm-gain') or ''), 'English singular: "1 student", not "1 students"')
    p.fill('#dtT', '100'); p.dispatch_event('#dtT', 'change'); p.wait_for_timeout(200)
    need('Reach the target (100)' in (p.text_content('.dtm-ks') or '') and p.locator('.dtm-goal.ok').count() >= 1, 'changing the target updates the count and the rows')
    need(p.locator('.dtm-tg').count() >= 2, 'the target is drawn as a line on each bar')
    p.fill('#dtT', '150'); p.dispatch_event('#dtT', 'change'); p.wait_for_timeout(200)
    # targets by field, filters, status of the next step, by class, register
    dana = p.locator('.dtm-row', has_text='Úlgieva Dana').text_content() or ''
    need('Registered' in dana and 'exam' in dana, 'next step shows what is already happening (registered, exam date)')
    p.click('[data-dtf="below"]'); p.wait_for_timeout(150)
    need(p.locator('.dtm-row').count() == 2, 'filter: below target')
    p.click('[data-dtf="ok"]'); p.wait_for_timeout(150)
    need(p.locator('.dtm-row').count() == 0 and 'No students match' in (p.text_content('#dtBody') or ''), 'filter: reached (none yet), with a message')
    p.click('[data-dtf="all"]'); p.wait_for_timeout(150)
    p.click('#dtTfs summary'); p.fill('[data-tf="ma|fiz"]', '100'); p.dispatch_event('[data-tf="ma|fiz"]', 'change'); p.wait_for_timeout(200)
    need('Reach their target' in (p.text_content('.dtm-ks') or '') and 'Target reached (100)' in (p.locator('.dtm-row', has_text='Testov Aziz').text_content() or ''),
         'a target for one field (Maths + Physics = 100) applies only to its students')
    need('46 more' not in (p.text_content('#dtBody') or '') and '68.2 more' in (p.text_content('#dtBody') or ''), '…other fields keep the general target')
    p.fill('[data-tf="ma|fiz"]', ''); p.dispatch_event('[data-tf="ma|fiz"]', 'change'); p.wait_for_timeout(200)
    need(p.evaluate("localStorage.getItem('dtm-tf')") == '{}', 'clearing a field target goes back to the general one')
    p.click('.dtm-cls summary'); p.wait_for_timeout(150)
    need(p.locator('.dtm-ct tbody tr').count() == 2, 'by class: one line per class')
    p.screenshot(path=f'{OUT}/dtm-v3.png', full_page=True)
    p.evaluate('window.__WRITES = []')
    p.locator('.dtm-row', has_text='Testov Aziz').locator('[data-dtr]').click(); p.wait_for_timeout(200)
    p.fill('#mexam', d(40)); p.click('#mok'); p.wait_for_timeout(500)
    w = p.evaluate('window.__WRITES')
    need(any(x['name'] == 'cert_tracks' and x['op'] == 'insert' and x['v'][0]['subject'] == 'fiz' for x in w), '"Register" on the next step marks the student registered in that subject')
    p.wait_for_selector('.dtm-row', timeout=5000); p.wait_for_timeout(200)
    # forecast from mock tests, copy for parents, closest to target
    aziz = p.locator('.dtm-row', has_text='Testov Aziz')
    need('~115 with mocks' in (aziz.text_content() or ''), 'forecast: Qaraqalpaq mocks average 70% would add 11 → ~115')
    need(aziz.locator('.dtm-seg i.fc').count() == 1, 'the forecast is drawn as a striped part of the bar')
    if not p.locator('.dtm-row.on', has_text='Testov Aziz').count():
        aziz.locator('.dtm-who').click(); p.wait_for_timeout(200)
    need('Forecast from mock tests: ~115' in (p.text_content('.dtm-row.on .dtm-fcl') or ''), 'details list the forecast per subject')
    p.evaluate("navigator.clipboard.writeText = async (x) => { window.__CLIP = x }")
    p.click('.dtm-row.on [data-dtc]'); p.wait_for_timeout(200)
    clip = p.evaluate('window.__CLIP') or ''
    need('Testov Aziz (10-A)' in clip and '104 / 189' in clip and '• ' in clip and 'Target 150' in clip and '<' not in clip, 'copy for parents: plain text with the points, target and next step')
    p.evaluate("document.getElementById('dtTfs').open = true"); p.fill('[data-tf="tar|en"]', '85'); p.dispatch_event('[data-tf="tar|en"]', 'change')
    p.select_option('#dtSort', 'gap'); p.wait_for_timeout(200)
    need(p.locator('.dtm-who b').all_text_contents()[:1] == ['Úlgieva Dana'], 'sort "closest to target": 3.2 short of 85 comes before 46 short of 150')
    p.fill('[data-tf="tar|en"]', ''); p.dispatch_event('[data-tf="tar|en"]', 'change'); p.select_option('#dtSort', 'pts'); p.wait_for_timeout(200)
    p.evaluate('window.print = () => { window.__PRINTED = true }')
    p.click('#dtPrint'); p.wait_for_timeout(300)
    rep = p.text_content('#psheet') or ''
    need(p.evaluate('window.__PRINTED === true') and 'DTM points report' in rep and 'Testov Aziz' in rep and 'Úlgieva Dana' in rep and 'Director' in rep and 'By class' in rep,
         'printed report for the director: summary, by class, every student, signatures')
    p.emulate_media(media='print'); p.pdf(path=f'{OUT}/dtm-report.pdf', prefer_css_page_size=True); p.emulate_media(media='screen')
    p.evaluate("document.body.classList.remove('ps-printing'); document.getElementById('psheet').className = 'psheet'")
    p.fill('#dtQ', 'Úlgieva'); p.wait_for_timeout(200)
    need(p.locator('.dtm-row').count() == 1, 'search by name')
    p.fill('#dtQ', '')
    with p.expect_download() as dl:
        p.click('#dtXls')
    need(dl.value.suggested_filename.endswith('.xlsx'), 'Excel of the DTM points')
    p.fill('#dtAdm', '2099-07-01'); p.dispatch_event('#dtAdm', 'change'); p.wait_for_timeout(200)
    need(p.evaluate("localStorage.getItem('dtm-adm')") == '2099-07-01', 'the admission date is remembered')
    need('104' not in (p.locator('.dtm-row').first.text_content() or ''), 'certificates that expire before the admission date stop counting')
    p.evaluate("localStorage.removeItem('dtm-adm')")
    p.click('#tabS'); p.wait_for_timeout(200)
    p.locator('#rows [data-who]', has_text='Testov Aziz').click(); p.wait_for_timeout(300)
    need('104' in (p.text_content('#sp .dtm-pn') or ''), 'the student panel shows the DTM points too')
    p.click('#sp [data-sp="dtm"]'); p.wait_for_timeout(300)
    need(p.is_visible('#viewD') and not p.is_visible('#sp'), 'from the panel, one tap opens the DTM tab')
    p.click('#tabS'); p.wait_for_timeout(200)
    p.locator('#rows [data-who]', has_text='Testov Aziz').click(); p.wait_for_timeout(300)
    p.evaluate('window.print = () => { window.__PRINTED = true }')
    p.click('#sp [data-sp="print"]'); p.wait_for_timeout(300)
    need('104' in (p.text_content('#psheet') or '') and 'DTM' in (p.text_content('#psheet') or ''), 'the parent sheet includes the DTM points')
    need(not errs, f'no JavaScript errors (DTM) {errs[:2]}')
    ctx.close()
    ctx, p, errs = page(br, 360, URL + '#dtm', DATA_DTM)
    p.wait_for_selector('.dtm-ks', timeout=8000); p.click('[data-dtg="all"]'); p.wait_for_timeout(300)
    sw = p.evaluate('document.documentElement.scrollWidth')
    need(sw <= 361, f'DTM tab on a phone: no sideways scrolling ({sw}px)')
    p.locator('[data-dto="0"]').click(); p.evaluate("document.querySelectorAll('.dtm-gain').forEach(d => d.open = true)"); p.wait_for_timeout(300)
    sw = p.evaluate('document.documentElement.scrollWidth')
    need(sw <= 361, f'DTM on a phone with details, what-if and tables open: still fits ({sw}px)')
    p.screenshot(path=f'{OUT}/dtm-phone.png', full_page=True)
    need(not errs, f'no JavaScript errors (DTM phone) {errs[:2]}')
    ctx.close()
    # 18. Universities: every direction of last year scored with its own subjects (real official data, invented students)
    ctx, p, errs = page(br, 1280, URL + '#uni', DATA_DTM)
    p.wait_for_selector('#otTable', timeout=10000); p.wait_for_timeout(300)
    who = p.text_content('.otm-who') or ''
    need('Testov Aziz' in who and '104' in who, f'Universities opens on a student with a field, with their DTM points ({who[:60]})')
    rows = p.locator('#otTable tbody tr')
    need(rows.count() == 100 and p.locator('#otMore').count() == 1, 'long lists show 100 directions, then "Show more"')
    first = rows.first.text_content() or ''
    need('enough' in first, f'best options first: grant or contract already enough ({first[:80]})')
    p.click('#otMore'); p.wait_for_timeout(200)
    need(rows.count() == 200, '"Show more" adds 100')
    p.click('[data-otf="mine"]'); p.wait_for_timeout(300)
    need(rows.count() > 0 and p.locator('#otTable tbody tr.mine').count() == rows.count(), 'their field only: every row is Maths + Physics')
    p.select_option('#otReg', 'Qoraqalpog‘iston Respublikasi'); p.wait_for_timeout(300)
    regs = p.locator('#otTable tbody td:first-child small').all_text_contents()
    need(regs and all('Qoraqalpog' in r for r in regs), f'region filter: Karakalpakstan only ({len(regs)} directions)')
    p.select_option('#otLang', '2'); p.wait_for_timeout(200)
    need(rows.count() > 0 and all('Karakalpak' in x for x in p.locator('#otTable tbody td:nth-child(3)').all_text_contents()), 'language filter: Karakalpak groups')
    with p.expect_download() as dl:
        p.click('#otXls')
    need(dl.value.suggested_filename.endswith('.xlsx'), 'Excel of the list')
    p.screenshot(path=f'{OUT}/uni.png', full_page=False)
    p.select_option('#otReg', ''); p.select_option('#otLang', 'all'); p.click('[data-otf="all"]'); p.wait_for_timeout(200)
    p.click('[data-otm="num"]'); p.wait_for_timeout(200)
    p.fill('#otNum', '189'); p.wait_for_timeout(300)
    chips = p.locator('#otTable tbody tr').first.locator('.otm-c').all_text_contents()
    need(all('enough' in c or c.strip() == '—' for c in chips), 'any score 189: everything is enough')
    p.fill('#otNum', '57'); p.wait_for_timeout(300)
    kp = p.text_content('.otm-ks') or ''
    need(p.locator('.otm-c.ok').count() >= 1 and p.locator('.otm-c.test').count() == 0, 'any score 57: a few contracts only, and no "on the test" (a typed score has no test left)')
    p.click('[data-otm="st"]'); p.wait_for_timeout(200)
    p.click('#tabD'); p.wait_for_selector('.dtm-row'); p.click('[data-dtg="all"]'); p.wait_for_timeout(200)
    p.locator('.dtm-row', has_text='Úlgieva Dana').locator('.dtm-who').click(); p.wait_for_timeout(200)
    p.click('.dtm-row.on [data-dtu]'); p.wait_for_selector('#otTable', timeout=8000); p.wait_for_timeout(300)
    need(p.is_visible('#viewU') and 'Úlgieva Dana' in (p.text_content('.otm-who') or ''), 'from a student in the DTM tab, one tap shows their universities')
    need(not errs, f'no JavaScript errors (Universities) {errs[:2]}')
    ctx.close()
    ctx, p, errs = page(br, 360, URL + '#uni', DATA_DTM)
    p.wait_for_selector('#otTable', timeout=10000); p.wait_for_timeout(300)
    sw = p.evaluate('document.documentElement.scrollWidth')
    need(sw <= 361, f'Universities on a phone: no sideways scrolling ({sw}px)')
    p.screenshot(path=f'{OUT}/uni-phone.png', full_page=False)
    need(not errs, f'no JavaScript errors (Universities phone) {errs[:2]}')
    ctx.close()
    # 19. Report: month, school year, custom period, all time (6 invented certificates over about two years)
    ctx, p, errs = page(br, 1280, URL + '#report')
    p.wait_for_selector('#crDoc .cr-ks', timeout=8000); p.wait_for_timeout(300)
    k1 = lambda: (p.locator('#crDoc .cr-k b').first.text_content() or '').strip()
    month_n = k1()
    p.click('.cr-mode label:has([value=all])'); p.wait_for_timeout(300)
    doc = p.text_content('#crDoc') or ''
    need(k1() == '6' and 'All time' in doc, f'all time: every certificate ever recorded (6, month showed {month_n})')
    need('compared' not in doc.lower() and ' vs ' not in doc and p.locator('#crMonth').is_hidden(), 'all time: no "compared with the period before", no month box')
    need(p.locator('.cr-years tbody tr').count() >= 2, 'all time: a table by school year')
    with p.expect_download() as dl:
        p.click('#crXls')
    need(dl.value.suggested_filename.endswith('.xlsx'), 'Excel of the all-time report')
    p.click('.cr-mode label:has([value=range])'); p.wait_for_timeout(200)
    need(p.is_visible('#crFrom') and p.is_visible('#crTo'), 'custom period: from and to dates appear')
    p.fill('#crFrom', d(-150)); p.dispatch_event('#crFrom', 'change'); p.fill('#crTo', d(0)); p.dispatch_event('#crTo', 'change'); p.wait_for_timeout(300)
    need(k1() == '5', f'custom period (last 150 days): 5 certificates ({k1()})')
    p.fill('#crFrom', d(0)); p.dispatch_event('#crFrom', 'change'); p.fill('#crTo', d(-150)); p.dispatch_event('#crTo', 'change'); p.wait_for_timeout(300)
    need(k1() == '5', 'custom period: dates typed the wrong way round still work')
    p.screenshot(path=f'{OUT}/report-range.png', full_page=False)
    p.click('.cr-mode label:has([value=month])'); p.wait_for_timeout(200)
    need(k1() == month_n and p.is_visible('#crMonth'), 'back to month: as before')
    need(not errs, f'no JavaScript errors (report) {errs[:2]}')
    ctx.close()
    # 17. DTM tab in every language: no label missing (a missing one shows its key, e.g. "dtm_...")
    for lang in ['kaa', 'uz', 'ru']:
        ctx, p, errs = page(br, 1280, URL + '#uni', DATA_DTM)
        p.evaluate(f"localStorage.setItem('portal-lang', '{lang}')"); p.reload(); p.wait_for_selector('#otTable', timeout=10000)
        utxt = p.text_content('#viewU') or ''
        need(not re.findall(r'\\botm_[a-z0-9_]+', utxt), f'Universities tab in {lang}: every label translated')
        p.click('#tabD'); p.wait_for_selector('.dtm-ks', timeout=8000)
        p.click('[data-dtg="all"]'); p.locator('[data-dto="0"]').click(); p.evaluate("document.querySelectorAll('details').forEach(d => d.open = true)"); p.wait_for_timeout(300)
        txt = p.text_content('#viewD') or ''
        raw = re.findall(r'\b(?:dtm|ct|op|pn)_[a-z0-9_]+', txt)
        need(not raw and not errs, f'DTM tab in {lang}: every label translated {raw[:3]} {errs[:1]}')
        ctx.close()
    # 4. phone: cards, no sideways scroll
    ctx, p, errs = page(br, 360)
    sw = p.evaluate('document.documentElement.scrollWidth')
    need(sw <= 361, f'phone: no sideways scrolling (page is {sw}px)')
    need(p.evaluate("getComputedStyle(document.querySelector('#rows tr')).display") == 'grid', 'phone: each student is a card')
    p.screenshot(path=f'{OUT}/phone.png', full_page=True)
    need(not errs, f'no JavaScript errors on phone {errs[:2]}')
    ctx.close()
    # 5. import: student search without the browser's prompt box
    ctx, p, errs = page(br, 1280)
    src = open(os.path.join(ROOT, 'portal', 'certs-import.js'), encoding='utf-8').read()
    need('prompt(' not in src, 'import: student search uses a search box, not prompt()')
    # graduates: old rows with only a subject and a level take the PDF instead of becoming doubles
    got = p.evaluate('''() => {
      IM.stu = [{ id: 'g1', name: 'Testov Pitkergen', cls: '', key: nameKey('Testov Pitkergen') }];
      IM.have = [{ id: 1, student_id: 'g1', cert_type: 'CEFR', subject: 'Ingliz tili', level: 'B2' }, { id: 2, student_id: 'g1', cert_type: 'IELTS (Academic)', subject: 'Ingliz tili', level: 'B2' },
        { id: 3, student_id: 'g1', cert_type: NAT_TYPE, subject: 'Tarix', level: 'A' }];
      const id = (f) => { const r = { ...parseName(f), sid: 'g1', blob: {} }, c = attachTo(r); return c ? c.id : null; };
      return [id('2025-05-20 - CEFR English B2 - Testov Pitkergen.pdf'), id('2025-05-20 - IELTS 6.0 - Testov Pitkergen.pdf'), id('2025-05-20 - National certificate History A - Testov Pitkergen.pdf'),
        id('2025-05-20 - National certificate History A+ - Testov Pitkergen.pdf'), id('2025-05-20 - National certificate Maths A - Testov Pitkergen.pdf'),
        (matchStudent('TESTOV', 'PITKERGEN')[0] || {}).sc, parseName('scan001.pdf')]; }''')
    need(got == [1, 2, 3, None, None, 1, None], f'import: a graduate\'s PDF goes to the right old row, others stay new {got}')
    lang = p.evaluate('''() => { const r = parseCert('26ABC1234567XY\\nAA 1234567\\nTESTOVA\\nAZIZA\\nTESTOV QIZI\\nINGLIZ TILI B2\\n58 52 61\\n48 40\\n15.04.2028 16.04.2026\\nX.TESTOV');
      return [r.kind, r.fam, r.giv, r.subject, r.level, r.result, r.from, r.to, parseName('2025-06-04 - National certificate Maths C+ 51.18 - Testov Aziz.pdf').result]; }''')
    need(lang == ['lang', 'TESTOVA', 'AZIZA', 'Ingliz tili', 'B2', '52', '2026-04-16', '2028-04-15', '51.18'], f'import: a language certificate without labels is read {lang}')
    need(not errs, f'import: no JavaScript errors {errs[:2]}')
    ctx.close()
    # 6. import: warnings before saving (invented names; the "PDF" is plain text, reading and shrinking are replaced)
    base = json.loads(DATA)
    base['students'] += [{'id': 'x1', 'full_name': 'Testnazarova Dilnaz', 'current_class_id': 2, 'status': 'studying', 'profile_id': None},
      {'id': 'x2', 'full_name': 'Testnazarova Ilnora', 'current_class_id': None, 'status': 'transferred', 'profile_id': None}]
    base['student_exam_certificates'] += [{**cert(40, 'x2', 'Tarix', 'B', None), 'valid_from': None, 'valid_to': None},
      {**cert(41, 's1', 'Ingliz tili', 'B2', '6.0'), 'cert_type': 'IELTS (Academic)', 'valid_from': d(-670), 'valid_to': None}]
    ctx, p, errs = page(br, 1280, data=json.dumps(base, ensure_ascii=False))
    p.evaluate("""() => { window.pdfText = async (b) => new TextDecoder().decode(b); window.compressPdf = async (b) => b; window.__UP = 0; window.r2Upload = async () => ({ id: 'up' + (++window.__UP) }); }""")
    nat = lambda fam, giv, subj, lv, day, no: f"Familiyasi: {fam}\nIsmi: {giv}\nSertifikat raqami: UZ26 {no}\nUmumta'lim fani: {subj}\nSertifikat darajasi: {lv}\nBerilgan sanasi: {'.'.join(reversed(day.split('-')))}\n"
    def drop(files):
        n = p.evaluate('IM.rows.length')
        p.set_input_files('#ciFiles', [{'name': f, 'mimeType': 'application/pdf', 'buffer': b.encode()} for f, b in files])
        p.wait_for_function(f'IM.rows.length === {n + len(files)} && !IM.busy', timeout=8000)
    state = lambda: p.evaluate('IM.rows.map(r => rowState(r)[0] + ":" + warnsOf(r).map(w => w.k).join("+"))')
    p.click('#tabI')
    maths = nat('TESTOV', 'AZIZ', 'Matematika', 'A', d(-100), 200001)
    drop([('a.pdf', maths), ('a copy.pdf', maths), ('b.pdf', nat('TESTOV', 'AZIZ', 'Matematika', 'A+', d(-20), 100001)), ('c.pdf', nat('TESTNAZAROVA', 'DILNAZ', 'Fizika', 'B', d(-50), 200002)),
      ('2026-05-06 - National certificate History C+ - Testnazarova Dilnaz.pdf', nat('TESTNAZAROVA', 'ILNORA', 'Tarix', 'C+', d(-60), 200003)), ('e.pdf', nat('NURLANOVA', 'ZARINA', 'Fizika', 'B+', d(-90), 200004)),
      ('f.pdf', nat('MISALOV', 'ERJAN', 'Kimyo', 'B', d(-30), 200005))])
    got = state()
    need(got == ['b:again', 'w:twice', 'o:dup', 'w:alike', 'w:empty+alike+fname', 'w:empty', 'b:'], f'import warnings: twice, in the portal, similar name, other name in the file name, record without a PDF, repeat test {got}')
    need(p.locator('.ci-wr [data-ok]').count() == 5 and 'Import 2 ' in p.text_content('#ciRunT'), 'import warnings: rows that need an answer wait, the others can be imported')
    p.screenshot(path=f'{OUT}/import-warnings.png', full_page=True)
    p.locator('[data-ok]').first.click()
    need(state()[1] == 'b:twice' and 'Import 3 ' in p.text_content('#ciRunT'), 'import warnings: after "It is right" the same row is imported (a warning, not a block)')
    p.locator('[data-ok]').first.click()
    p.evaluate('() => { const r = IM.rows[3]; r.sid = "x2"; r.picked = true; drawRows(); }')
    need(state()[3] == 'w:name', f'import warnings: another student than in the PDF {state()[3]}')
    # the portal changed while the page was open: nothing is saved, the row now says so
    p.evaluate("""() => { __DATA.student_exam_certificates.push({ id: 77, student_id: 's2', subject: 'Kimyo', cert_type: NAT_TYPE, level: 'B', valid_from: IM.rows[6].from, cert_number: 'UZ26 200005', file_id: 'f77' }); }""")
    writes = lambda: p.evaluate("(window.__WRITES || []).filter(w => w.name === 'student_exam_certificates').length")
    p.click('#ciRun'); p.wait_for_function('!IM.busy'); p.wait_for_timeout(200)
    need(writes() == 0 and state()[6] == 'o:dup', f'import: a page left open sees the new record and saves nothing twice {writes()} {state()[6]}')
    p.click('#ciRun'); p.wait_for_function('!IM.busy && IM.rows[0].done', timeout=8000)
    need(writes() == 1 and state()[1] == 'w:twice', f'import: one record is saved, its copy still waits {writes()} {state()}')
    # data check: records of former students without a PDF, IELTS with 90 days left
    p.click('#tabC'); p.wait_for_selector('.cc-list')
    cc = p.evaluate('Object.fromEntries(ccChecks().map(c => [c.id, c.items.map(i => i.t)]))')
    need([x.split(' · ')[0] for x in cc['noscoreleft'] + cc['nofileleft']] == ['Testnazarova Ilnora'] and any('Testov Aziz' in x for x in cc['ielts']) and any('Úlgieva' in x for x in cc['ielts']) and not cc['expiring'], f"data check: former students without a PDF, IELTS ending soon {cc['nofileleft']} {cc['ielts']} {cc['expiring']}")
    p.screenshot(path=f'{OUT}/data-check.png', full_page=True)
    need(not errs, f'import warnings: no JavaScript errors {errs[:2]}')
    ctx.close()
    # 7. the teacher who prepared the student (sql/189): suggestions are offered, only a chosen name is saved
    base = json.loads(DATA)
    base['teachers'] = [{'slug': 'test-bir', 'full_name': 'Sınaqbaev Bir', 'profile_id': None}, {'slug': 'test-eki', 'full_name': 'Sınaqbaev Eki', 'profile_id': None}]
    base['students'] += [{'id': 'g1', 'full_name': 'Pitkergenov Test', 'current_class_id': None, 'status': 'graduated', 'left_reason': '11A klass, 2025-jılı pitkergen', 'profile_id': None}]
    base['student_exam_certificates'] = [{**cert(50, 's0', 'Matematika', 'A', '66'), 'valid_from': d(-20)}, {**cert(51, 's2', 'Tarix', 'B', '58'), 'valid_from': d(-20)},
      cert(52, 's4', 'Fizika', 'C', '47'), cert(53, 'g1', 'Matematika', 'B', '57'), {**cert(54, 's2', 'Kimyo', 'B', '58'), 'valid_from': d(-20), 'teacher_slug': 'test-bir'}]
    for c in base['student_exam_certificates']: c['file_id'] = 'f' + str(c['id'])
    hints = {'from': d(-60), 'j': [['s0', 'ma', 'test-bir'], ['s2', 'tar', 'test-bir'], ['s4', 'fiz', 'test-bir'], ['s2', 'kim', 'test-eki'], ['g1', 'ma', 'test-bir']], 'g': [['s2', 'tar', 'test-eki']]}
    ctx, p, errs = page(br, 1280, data=json.dumps(base, ensure_ascii=False))
    saved = lambda: p.evaluate("(window.__WRITES || []).filter(w => w.name === 'student_exam_certificates').map(w => [w.op, w.v.teacher_slug, w.v.teacher_other])")
    p.click('#tabT'); p.wait_for_timeout(300)
    need('not switched on' in p.text_content('#viewT'), 'teachers: before sql/189 the tab says so and nothing breaks')
    p.evaluate('(h) => { window.__RPCFN = { cert_teacher_hints: () => h }; }', hints)
    p.click('#tabT'); p.wait_for_selector('.cxc-card')
    need(p.text_content('.cxc-ring').replace(' ', '') == '1/3', 'teachers: one of this year\'s three certificates has a teacher (last year and graduates are left out)')
    need(p.locator('.cxc-card').count() == 1 and p.locator('.cxc-card li').count() == 1 and 'Sınaqbaev Bir' in p.text_content('.cxc-card h3'), 'teachers: one card for the suggested teacher')
    need(p.locator('.cxc-pick li').count() == 1 and p.locator('.cxc-pick [data-sug]').count() == 2, 'teachers: two possible teachers are both offered, none is suggested')
    need(saved() == [], 'teachers: opening the tab saves nothing')
    p.screenshot(path=f'{OUT}/teachers-cards.png', full_page=True)
    p.click('[data-ok="test-bir"]'); p.wait_for_selector('.cxc-done')
    need(saved() == [['update', 'test-bir', None]] and p.locator('.cxc-card').count() == 0, f'teachers: one press on the card saves its names {saved()}')
    p.click('[data-undo]'); p.wait_for_selector('.cxc-card')
    need(saved()[-1] == ['update', None, None] and p.locator('.cxc-done').count() == 0, 'teachers: Undo takes the names away and the card comes back')
    p.click('.cxc-ed'); p.click('[data-later]')
    need(p.locator('.cxc-card').count() == 0 and p.locator('.cxc-pick li').count() == 2 and len(saved()) == 2, 'teachers: "Not sure, later" moves the certificate and saves nothing')
    p.select_option('.cxc-pick [data-c="50"] select', 'test-eki'); p.wait_for_timeout(200)
    need(saved()[-1] == ['update', 'test-eki', None] and p.locator('.cxc-pick li').count() == 1, 'teachers: another teacher from the list is saved at once')
    p.click('.cxc-pick [data-sug="test-eki"]'); p.wait_for_timeout(200)
    need('Everything is checked' in p.text_content('#cxTop') and p.text_content('.cxc-ring').replace(' ', '') == '3/3', 'teachers: nothing left to check')
    p.click('[data-m="all"]')
    chips = p.locator('#cxChips [data-f]').all_text_contents()
    need([c.split(': ')[1] for c in chips] == ['5', '2', '3'], f'teachers: all certificates, two empty, three named {chips}')
    p.click('#cxChips [data-f="none"]'); p.locator('#cxRows select').first.select_option('*'); p.locator('#cxRows input[data-k="other"]').fill('Repetitor Test'); p.keyboard.press('Tab'); p.wait_for_timeout(300)
    need(saved()[-1] == ['update', None, 'Repetitor Test'], f'teachers: another person is typed {saved()[-1]}')
    p.screenshot(path=f'{OUT}/teachers.png', full_page=True)
    # "Confirm all" needs a second press
    hints['j'] += [['s1', 'tar', 'test-eki']]; more = json.loads(json.dumps(base)); more['student_exam_certificates'].append({**cert(55, 's1', 'Tarix', 'A', '66'), 'valid_from': d(-9)})
    ctx2, p2, errs2 = page(br, 390, data=json.dumps(more, ensure_ascii=False)); p2.evaluate('(h) => { window.__RPCFN = { cert_teacher_hints: () => h }; }', hints)
    p2.click('#tabT'); p2.wait_for_selector('.cxc-card'); w2 = "(window.__WRITES || []).filter(w => w.name === 'student_exam_certificates').map(w => w.v.teacher_slug)"
    need(p2.evaluate('document.documentElement.scrollWidth <= innerWidth'), 'teachers: no sideways scroll on a phone')
    p2.click('#cxGo'); need(p2.evaluate(w2) == [] and 'Press again' in p2.text_content('#cxGo'), 'teachers: the first press on "Confirm all" saves nothing')
    p2.click('#cxGo'); p2.wait_for_selector('.cxc-done')
    need(sorted(p2.evaluate(w2)) == ['test-bir', 'test-eki'] and p2.locator('.cxc-done').count() == 2, 'teachers: the second press saves every card')
    need(not errs2, f'teachers phone: no JavaScript errors {errs2[:2]}'); ctx2.close(); hints['j'].pop()
    p.evaluate("""() => { window.__WRITES = []; window.pdfText = async (b) => new TextDecoder().decode(b); window.compressPdf = async (b) => b; window.__UP = 0; window.r2Upload = async () => ({ id: 'up' + (++window.__UP) }); }""")
    p.click('#tabI')
    drop([('a.pdf', nat('TESTOV', 'AZIZ', 'Matematika', 'A+', d(-3), 300001)), ('b.pdf', nat('MISALOV', 'ERJAN', 'Tarix', 'A', d(-3), 300002)), ('c.pdf', nat('ORINBAEV', 'ISLAM', 'Fizika', 'B', d(-3), 300003))])
    need(p.evaluate('IM.rows.map(r => r.tch || null)') == [None, None, None] and 'Accept suggested teachers (2)' in p.text_content('#ciGo'), 'import: a suggestion is offered, not chosen by itself')
    p.screenshot(path=f'{OUT}/import-teachers.png', full_page=True, style='.toast, #toast, .toasts { display: none !important } #ciGo, .ci-go { position: static !important }')
    for r in p.locator('#ciRows [data-ok]').all(): r.click()
    p.locator('#ciRows select[data-k="teacher"]').nth(0).select_option('test-eki')
    p.locator('[data-tr][data-sug="test-eki"]').click()
    p.click('#ciRun'); p.wait_for_function('!IM.busy && IM.rows.every(r => r.done)', timeout=8000)
    need(saved() == [['insert', 'test-eki', None], ['insert', 'test-eki', None], ['insert', None, None]], f'import: chosen names are saved, an ignored suggestion is not {saved()}')
    need(not errs, f'teachers: no JavaScript errors {errs[:2]}')
    ctx.close()
    br.close()
srv.shutdown()
print('ALL PASSED' if not problems else f'{len(problems)} FAILED')
sys.exit(1 if problems else 0)
