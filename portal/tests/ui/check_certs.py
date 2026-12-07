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
DATA = json.dumps({'classes': classes, 'teacher_classes': [], 'teachers': [], 'students': students, 'student_exam_certificates': certs,
  'cert_plans': [{'student_id': 's0', 'block1': 'ma', 'block2': 'fiz', 'native': 'kaa'}],
  'cert_tracks': [{'student_id': 's0', 'subject': 'tar', 'status': 'registered', 'exam_date': d(5), 'teacher_slug': None, 'helped_slug': None, 'note': 'Qosımsha sabaq sárshembi'}],
  'cert_groups': [], 'cert_group_members': [], 'notifications': []}, ensure_ascii=False)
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

def page(br, width, url=None):
    ctx = br.new_context(viewport={'width': width, 'height': 820}, is_mobile=width <= 420, has_touch=width <= 420)
    ctx.add_init_script(f"window.__DATA = {DATA}; window.__ROLE = 'admin'; localStorage.setItem('portal-lang', 'en');")
    ctx.route(re.compile(r'https://cdn\.jsdelivr\.net/npm/@supabase/.*'), lambda r: r.fulfill(body=FAKE, content_type='application/javascript'))
    ctx.route(re.compile(r'https://fonts\.(googleapis|gstatic)\.com/.*'), lambda r: r.abort())
    p = ctx.new_page(); errs = []
    p.on('pageerror', lambda e: errs.append(str(e)))
    p.goto(url or URL); p.wait_for_selector('#rows .ct-c', timeout=8000); p.wait_for_timeout(300)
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
    ctx.close()
    br.close()
srv.shutdown()
print('ALL PASSED' if not problems else f'{len(problems)} FAILED')
sys.exit(1 if problems else 0)
