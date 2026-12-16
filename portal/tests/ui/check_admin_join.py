"""Admin panel → "Who has joined" (admin.html#join, admin-join.js) in headless Chrome with fake-supabase.js and invented people:
4 languages at 360 and 1280 px (no JS errors, untranslated keys or sideways scroll), the counts, the lists, choosing a class teacher
(asked first, saved with assign_class_head), copying, the warning without a join code, the printed sheets (one A4 page each, code and
QR code on them, nothing else on paper), and that a teacher never sees the tab.
Usage: python3 portal/tests/ui/check_admin_join.py [output folder]   (pdftotext / pdftoppm are used for the printed pages)"""
import http.server, json, os, re, socketserver, subprocess, sys, threading
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-join'; os.makedirs(OUT, exist_ok=True)
FAKE = open(os.path.join(HERE, 'fake-supabase.js'), encoding='utf-8').read()
A1, C1 = '00000000-0000-0000-0000-0000000000a1', '00000000-0000-0000-0000-0000000000c1'
pid = lambda n: f'00000000-0000-0000-0000-{n:012d}'
names = ['Testova Aygúl', 'MISALOV ERJAN', 'Sınaqova Dana', 'Úlgiev Bekbol', 'Nurlanov Islam']
students = [dict(id=pid(100 * c + i), full_name=n, current_class_id=c, profile_id=pid(9000 + c * 10 + i) if (c == 3 or (c == 1 and i < 2)) else None, status='studying') for c in (1, 2, 3) for i, n in enumerate(names)]
students += [dict(id=pid(990 + i), full_name=f'Uzınatova Uzınsha{i} Qızı', current_class_id=2, profile_id=None, status='studying') for i in range(25)]
students += [dict(id=pid(999), full_name='Ketken Oqıwshı', current_class_id=1, profile_id=None, status='left')]
T = lambda slug, name, heads=(), p=None, kind='teacher', **k: dict(slug=slug, full_name=name, subject=k.get('subject'), position=k.get('position'), kind=kind, head_classes=list(heads), profile_id=p)
DATA = {'academic_years': [{'id': '2026/2027', 'is_current': True}, {'id': '2025/2026', 'is_current': False}],
        'classes': [dict(id=1, year_id='2026/2027', name='5-A', grade=5, letter='A'), dict(id=2, year_id='2026/2027', name='10-B', grade=10, letter='B'), dict(id=3, year_id='2026/2027', name='11-A', grade=11, letter='A'), dict(id=4, year_id='2025/2026', name='11-Z', grade=11, letter='Z')],
        'students': students,
        'teachers': [T('a-bir', 'Muǵallimova Gúlnara', ['5-A'], C1, subject='Matematika'), T('b-eki', 'Ustazov Bekbol', ['10-B'], subject='Fizika'), T('c-ush', 'Aqılbekova Zarina', subject='Ximiya'), T('d-tort', 'Basshı Mısal', kind='leader', position='Direktor')],
        'student_accounts': [dict(id=pid(7001), full_name='Baylanbaǵan Oqıwshı', role='student', class_name='5-A', created_at='2026-12-01T00:00:00Z'), dict(id=pid(7002), full_name='Pitkergen Oqıwshı', role='student', class_name='G2025', created_at='2026-12-01T00:00:00Z')],
        'announcements': [], 'applications': [], 'news_comments': [], 'notifications': []}
bad = []
def ok(c, m): print(('PASS  ' if c else 'FAIL  ') + m); c or bad.append(m)
class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), Quiet); threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{srv.server_address[1]}/portal/'
def page(br, lang, width, role='admin', code='TestKod26', url='admin.html#join'):
    ctx = br.new_context(viewport={'width': width, 'height': 800}, is_mobile=width < 420, has_touch=width < 420, permissions=['clipboard-read', 'clipboard-write'])
    ctx.add_init_script(f"window.__DATA = {json.dumps(DATA, ensure_ascii=False)}; window.__ROLE = '{role}'; localStorage.setItem('portal-lang', '{lang}'); window.print = () => {{ window.__PRINTS = (window.__PRINTS || 0) + 1; }};")
    fake = FAKE.replace("data: 'TestCode'", f"data: {json.dumps(code)}")
    ctx.route(re.compile(r'https://cdn\.jsdelivr\.net/npm/@supabase/.*'), lambda r: r.fulfill(body=fake, content_type='application/javascript'))
    ctx.route(re.compile(r'https://fonts\.(googleapis|gstatic)\.com/.*'), lambda r: r.abort())
    p = ctx.new_page(); errs = []
    p.on('pageerror', lambda e: errs.append(str(e)))
    p.goto(BASE + url); p.wait_for_timeout(700)
    return ctx, p, errs
def pdf(p, name):
    f = f'{OUT}/{name}.pdf'; p.pdf(path=f, prefer_css_page_size=True, print_background=True)
    txt = subprocess.run(['pdftotext', '-layout', f, '-'], capture_output=True, text=True).stdout
    subprocess.run(['pdftoppm', '-r', '60', '-png', f, f[:-4]])
    return txt.rstrip('\f\n').split('\f')
with sync_playwright() as pw:
    br = pw.chromium.launch()
    for lang in ('kaa', 'en', 'uz', 'ru'):
        for w in (360, 1280):
            ctx, p, errs = page(br, lang, w)
            txt = p.inner_text('main'); raw = re.findall(r'\baj_\w+', txt)
            sw = p.evaluate('document.documentElement.scrollWidth - innerWidth')
            ok(not errs and not raw and sw <= 1 and p.locator('.aj-row').count() == 3, f'{lang} {w}px: three classes of this year, no errors {errs} {raw} {sw}')
            p.screenshot(path=f'{OUT}/join-{lang}-{w}.png', full_page=True); ctx.close()
    ctx, p, errs = page(br, 'en', 1280)
    ok([x.strip() for x in p.locator('.aj-tile b').all_inner_texts()] == ['1 of 3', '1 of 4', '7 of 40'], f"totals {p.locator('.aj-tile b').all_inner_texts()}")
    ok([x for x in p.locator('.aj-top h3').all_inner_texts()] == ['5-A', '10-B', '11-A'], 'classes in order')
    row = p.locator('[data-aj-class="1"]')
    ok('2 of 5' in row.inner_text() and 'Not joined yet: 3' in row.inner_text(), 'class 5-A: pupils who left are not counted')
    ok('Everyone has joined' in p.locator('[data-aj-class="3"]').inner_text() and not p.locator('[data-aj-class="3"] [data-aj-sheet]').count(), 'a full class needs no sheet')
    loose = p.locator('.aj-loose').inner_text()
    ok('Baylanbaǵan' in loose and 'Pitkergen' not in loose and 'Alimbek' in loose, 'accounts without a record are listed, graduates are not')
    row.locator('summary').click(); row.locator('[data-aj-copy]').click(); p.wait_for_timeout(150)
    clip = p.evaluate('navigator.clipboard.readText()')
    ok('1. Nurlanov Islam' in clip and 'Testova' not in clip and 'TestKod' not in clip, 'copied list: only missing pupils, no join code')
    # class teacher
    p.select_option('[data-aj-head="3"]', 'c-ush'); p.wait_for_timeout(100)
    ok('Aqılbekova Zarina' in p.inner_text('dialog.ask'), 'asks before changing a class teacher')
    p.click('dialog.ask button[value="0"]'); p.wait_for_timeout(100)
    calls = lambda: p.evaluate('(window.__RPC || []).filter(x => x.name === "assign_class_head").map(x => x.a)')
    ok(not calls() and p.input_value('[data-aj-head="3"]') == '', 'Cancel changes nothing')
    p.select_option('[data-aj-head="3"]', 'c-ush'); p.wait_for_timeout(100); p.click('dialog.ask button[value="1"]'); p.wait_for_timeout(250)
    ok(calls() == [{'p_class': 3, 'p_slug': 'c-ush'}] and p.input_value('[data-aj-head="3"]') == 'c-ush' and 'No account' in p.locator('[data-aj-class="3"]').inner_text(), f'class teacher saved {calls()}')
    # paper
    p.click('[data-aj-sheet="all"]'); p.wait_for_timeout(400)
    pages = pdf(p, 'sheets')
    ok(p.evaluate('window.__PRINTS') == 1 and len(pages) == 2 and '5-A klass' in pages[0] and '10-B klass' in pages[1] and all('TestKod26' in x and 'Who has joined' not in x and 'Testova' not in x for x in pages), f'one page for each class that is not complete, with the code and no names ({len(pages)})')
    p.evaluate('window.dispatchEvent(new Event("afterprint"))')
    ok(not p.evaluate('document.body.classList.contains("aj-printing")'), 'the page comes back after printing')
    p.click('[data-aj-sheet="staff"]'); p.wait_for_timeout(300); pages = pdf(p, 'sheet-staff')
    ok(len(pages) == 1 and '«Muǵallim»' in pages[0], 'staff sheet')
    p.evaluate('window.dispatchEvent(new Event("afterprint"))')
    r2 = p.locator('[data-aj-class="2"]'); r2.locator('summary').click(); r2.locator('[data-aj-list]').click(); p.wait_for_timeout(300); pages = pdf(p, 'list')
    ok(len(pages) == 1 and 'Misalov Erjan' in pages[0] and 'TestKod26' not in pages[0], f'printed list on one page ({len(pages)})')
    ok(not errs, f'no JS errors {errs}'); ctx.close()
    try:
        import cv2
        q = cv2.QRCodeDetector().detectAndDecode(cv2.imread(subprocess.run(f'pdftoppm -r 150 -f 1 -l 1 -png {OUT}/sheets.pdf {OUT}/qr && ls {OUT}/qr*', shell=True, capture_output=True, text=True).stdout.split()[0]))[0]
        ok(q == 'https://kegeyliqm.uz/portal/register.html?lang=kaa', f'QR code on paper opens {q}')
    except ImportError: print('SKIP  QR code (no opencv)')
    ctx, p, errs = page(br, 'kaa', 1280, code=None)
    ok(p.locator('.aj-warn').count() == 1 and p.locator('[data-aj-sheet]:not([disabled])').count() == 0, 'without a join code: warning, sheets are off')
    p.click('[data-aj-code]'); p.wait_for_timeout(400)
    ok(p.evaluate('document.activeElement.id') == 'codeInput', 'the button leads to the code box'); p.screenshot(path=f'{OUT}/nocode.png'); ctx.close()
    ctx, p, errs = page(br, 'kaa', 1280, role='teacher')
    ok(not p.is_visible('[data-tab=join]') and not p.locator('.aj-row').count() and p.is_visible('[data-panel=students]'), 'a teacher does not see the tab'); ctx.close()
    br.close()
print('ALL GOOD' if not bad else f'{len(bad)} FAILED'); sys.exit(bool(bad))
