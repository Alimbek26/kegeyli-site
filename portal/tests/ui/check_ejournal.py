"""Phone journal (portal/ejournal.html): invented class (?demo=1) and a pretend server for sign-in and errors.
Usage: CHROME=/usr/bin/google-chrome python3 portal/tests/ui/check_ejournal.py   (SHOTS=<folder> keeps pictures)"""
import http.server, json, os, socketserver, sys, threading
from playwright.sync_api import sync_playwright
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
SH, FAILS = os.environ.get('SHOTS'), []
def ok(c, w):
    print(('  ok   ' if c else '  FAIL ') + w); FAILS.append(w) if not c else None
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
socketserver.ThreadingTCPServer.daemon_threads = True
srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), Q); threading.Thread(target=srv.serve_forever, daemon=True).start()
B = f'http://127.0.0.1:{srv.server_address[1]}/portal/ejournal.html'
with sync_playwright() as p:
    br = p.chromium.launch(executable_path=os.environ.get('CHROME') or None, args=['--no-sandbox'])
    def new(w=360, h=740, dark=False):
        c = br.new_context(viewport={'width': w, 'height': h}, has_touch=w < 700, device_scale_factor=2, color_scheme='dark' if dark else 'light')
        g = c.new_page(); g.errs = []; g.on('pageerror', lambda e: g.errs.append(str(e)))
        if not os.environ.get('FONTS'): g.route('https://fonts.g*/**', lambda r: r.abort())
        return g
    shot = lambda g, n: g.screenshot(path=f'{SH}/{n}.png') if SH else None
    wide = lambda g: g.evaluate('document.documentElement.scrollWidth - innerWidth')
    print('1) demo: four languages, no sideways scrolling, tap targets')
    for lang in ('kaa', 'en', 'uz', 'ru'):
        g = new(); g.goto(f'{B}?demo=1&lang={lang}'); g.wait_for_selector('.ej-class a'); a = wide(g)
        g.click('.ej-class a'); g.wait_for_selector('.ej-st button:not([disabled])'); b = wide(g)
        g.click('.ej-st li:nth-child(11) button'); c = wide(g)
        small = g.evaluate("[...document.querySelectorAll('button,select')].filter(x=>{const r=x.getBoundingClientRect();return r.width&&(r.height<40||r.width<40)}).length")
        raw = g.evaluate("/\\bej_\\w+/.test(document.title + ' ' + document.body.innerText)")
        ok(max(a, b, c) <= 0 and not small and not raw and not g.errs, f'{lang}: fits 360 px, big buttons, all labels ({a},{b},{c},{small},{raw},{g.errs})')
        g.context.close()
    print('2) grading')
    g = new(); g.goto(B + '?demo=1&lang=kaa'); g.wait_for_selector('.ej-class a'); shot(g, '1-list')
    g.click('.ej-class a'); g.wait_for_selector('.ej-st'); g.click('.ej-st li:nth-child(1) button')
    for k in ('9', '10', 'N', '8'): g.click(f'#dock [data-k="{k}"]')
    ok(g.evaluate("[...document.querySelectorAll('.ej-m.new')].map(x=>x.textContent).join()") == '9,10,NB,8', 'one tap = one grade, then the next pupil')
    ok(g.evaluate("document.querySelector('.ej-st .on i').textContent") == '5', 'the fifth pupil is selected'); g.wait_for_timeout(400); shot(g, '2-pad')
    ok(g.evaluate("document.querySelector('.ej-st .on').getBoundingClientRect().bottom < document.querySelector('.ej-pad').getBoundingClientRect().top"), 'the pad never hides the selected pupil')
    g.reload(); g.wait_for_selector('.ej-m.new'); ok(g.locator('.ej-m.new').count() == 4, 'unsaved grades survive a reload'); ok(g.evaluate("document.querySelector('#top').offsetWidth") == 360, 'the header keeps its full width'); g.wait_for_timeout(300); shot(g, '3-unsaved')
    g.click('[data-k="save"]'); g.wait_for_selector('.ej-toast.on'); ok(g.locator('.ej-m.new').count() == 0 and g.inner_text('.ej-st li:nth-child(2) .ej-m') == '10', 'saved')
    ok(g.evaluate("Object.keys(localStorage).filter(k=>k.startsWith('ej-d-')).length") == 0, 'drafts are cleared after saving')
    g.click('.ej-days .big'); g.wait_for_selector('.ej-st button'); g.click('.ej-st li:nth-child(1) button')
    for k in ('d3', 'd7'): g.click(f'#dock [data-k="{k}"]')
    ok(g.inner_text('.ej-st li:nth-child(1) .ej-m') == '37', 'two-digit grade for a 40-point test'); g.wait_for_timeout(2800); shot(g, '4-test40')
    for k in ('d.', 'd5'): g.click(f'#dock [data-k="{k}"]')
    ok(g.inner_text('.ej-st li:nth-child(1) .ej-m') == '37.5' and g.inner_text('.ej-big-v').startswith('37.5'), 'half points: 37.5')
    for _ in range(2): g.click('#dock [data-k="bksp"]')
    ok(g.inner_text('.ej-st li:nth-child(1) .ej-m') == '37', 'backspace'); ok(wide(g) <= 0, 'the test keypad fits'); shot(g, '4b-test40')
    g.click('#dock [data-k="d1"]'); ok(g.inner_text('.ej-st li:nth-child(1) .ej-m') == '37' and 'bad' in g.get_attribute('#toast', 'class'), 'more than 40 is refused')
    g.click('.ej-days button:nth-child(2)'); ok(g.is_disabled('.ej-st button') and g.is_visible('.ej-lock'), 'a closed day is view-only')
    g.click('[data-tab="table"]'); ok(wide(g) <= 0, 'the table scrolls inside itself'); g.wait_for_timeout(3000); shot(g, '5-table')
    g.click('[data-tab="topics"]'); ok(g.locator('.ej-tr').count() == 12 and g.locator('.ej-miss').count() == 2 and g.locator('.ej-miss:disabled').count() == 1, 'topics: 12 taught, 2 not added (1 closed)'); ok(wide(g) <= 0, 'topics fit'); shot(g, '9-topics')
    g.click('.ej-tr .ej-ib >> nth=0'); g.wait_for_selector('dialog[open]'); ok(g.locator('#ay').count() == 0, 'a lesson with grades keeps its type'); g.fill('#at', 'Corrected topic'); g.wait_for_timeout(2800); shot(g, '9b-edit'); g.click('#ag'); g.wait_for_selector('dialog', state='detached'); ok('Corrected topic' in g.inner_text('.ej-tr >> nth=0'), 'a topic is corrected')
    g.click('[data-p="1"]'); ok(g.locator('.ej-pl').count() == 16 and g.locator('.ej-pl.ok').count() == 12, 'plan: 12 of 16 taught'); shot(g, '9c-plan'); g.click('[data-p="0"]')
    g.click('.ej-miss:not([disabled])'); g.wait_for_selector('dialog[open]'); ok(g.input_value('#at') == 'Arithmetic progressions', 'next untaught topic is filled in'); ok(not g.is_visible('#am'), 'ordinary lesson: no score box')
    g.select_option('#ay', '32'); ok(g.input_value('#am') == '25' and '25' in g.inner_text('#an'), 'BSB: points left this term'); ok(wide(g) <= 0, 'form fits'); shot(g, '9d-bsb'); g.select_option('#ay', '33'); ok(g.input_value('#am') == '40' and g.get_attribute('#am', 'readonly') is not None, 'ChSB is always 40')
    g.select_option('#ay', '31'); g.click('#ag'); g.wait_for_selector('dialog', state='detached'); ok('Arithmetic progressions' in g.inner_text('.ej-les') and g.locator('.ej-st button:not([disabled])').count() == 15, 'the missed lesson is added and ready for grades')
    g.click('[data-tab="final"]'); g.wait_for_selector('.ej-fin'); ok(g.locator('.ej-fin tbody tr').count() == 15 and wide(g) <= 0, 'term grades'); g.wait_for_timeout(2800); shot(g, '9e-final'); ok(not g.errs, f'no errors {g.errs}')
    for w, h, d, n in ((360, 740, True, '6-dark'), (1200, 800, False, '7-desktop')):
        g = new(w, h, d); g.goto(B + '?demo=1&lang=kaa#j-1'); g.wait_for_selector('.ej-st'); g.click('.ej-st li:nth-child(3) button'); g.wait_for_timeout(400); shot(g, n)
    if os.environ.get('MAKE_APP_SHOTS'):   # pictures for the install dialog (manifest "screenshots"), invented names
        from PIL import Image
        for name, w, h, dsf in (('ej-shot-phone-1', 390, 844, 2), ('ej-shot-phone-2', 390, 844, 2), ('ej-shot-wide', 1280, 800, 1)):
            c = br.new_context(viewport={'width': w, 'height': h}, device_scale_factor=dsf); g = c.new_page(); g.add_init_script("localStorage.setItem('ej-app','hide')")
            g.goto(B + '?demo=1&lang=kaa#j-1'); g.wait_for_selector('.ej-st'); g.add_style_tag(content='.ej-demo{display:none}')
            if name.endswith('1'): g.click('.ej-st li:nth-child(1) button'); [g.click(f'#dock [data-k="{k}"]') for k in ('9', '10', '8')]
            else: g.click('[data-tab="%s"]' % ('topics' if name.endswith('2') else 'table'))
            g.wait_for_timeout(900); g.screenshot(path=f'/tmp/{name}.png'); Image.open(f'/tmp/{name}.png').convert('RGB').save(os.path.join(ROOT, 'portal', 'app', name + '.jpg'), quality=80); c.close()
    print('3) sign-in and errors with a pretend server')
    g = new(); st = {'save': 'session', 'req': []}
    L = {'id': 5, 'date': '2026-12-15', 'no': 4, 'term': 2, 'code': '1', 'type': 'X', 'max': 10, 'topic': '<img src=x onerror=alert(1)>', 'hw': '', 'cw': '', 'open': True, 'marks': {}}
    data = lambda: {'journal': {'id': 1, 'cls': '9-A', 'subject': 'Algebra', 'group': 0}, 'students': [{'id': 11, 'name': 'TESTOV <b>A'}], 'lessons': [L], 'today': '2026-12-16'}
    def serve(r):
        H = {'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': '*'}
        if r.request.method == 'OPTIONS': return r.fulfill(status=204, headers=H)
        path, b = r.request.url.split('.uz')[1], json.loads(r.request.post_data or '{}'); st['req'].append((r.request.url, path)); c, d = 200, {}
        if path == '/login': c, d = (200, {'sid': 'S1', 'name': 'TESTOVA AMINA'}) if b['password'] == 'p1' else (403, {'err': 'login'})
        elif path == '/journals': d = {'name': 'TESTOVA AMINA', 'journals': [{'id': 1, 'cls': '9-A', 'degree': 9, 'subject': 'Algebra', 'group': 0}]}
        elif path == '/journal': d = data()
        elif path == '/now': d = {'add': [] if 'lesson' in st else [{'key': 'now:6', 'kind': 'now', 'date': '2026-12-16', 'no': 6, 'term': 2, 'open': True, 'left': 50, 'start': '10:00', 'end': '10:45'}], 'types': [{'id': 31, 'code': '1', 'name': 'Oddiy'}], 'plan': [{'id': 7, 'n': 1, 'term': 2, 'type': 31, 'topic': 'Plan T', 'cw': 'C', 'hw': 'H'}]}
        elif path == '/lesson': st['lesson'] = b; n = {**L, 'id': 6, 'date': '2026-12-16', 'no': 6, 'topic': b['topic']}; d = {'lesson': 6, 'data': {**data(), 'lessons': [L, n]}}
        elif path == '/save':
            if st['save'] == 'session': c, d = 401, {'err': 'session'}
            elif st['save'] == 'failed': d = {'conflict': [], 'failed': [11], 'why': 'piima_error', 'data': data()}
            else: L['marks'] = {'11': b['marks'][0]['v']}; d = {'conflict': [], 'failed': [], 'data': data()}
        r.fulfill(status=c, headers=H, content_type='application/json', body=json.dumps(d))
    g.route('https://jurnal.kegeyliqm.uz/**', serve); g.goto(B + '?lang=kaa'); g.wait_for_selector('#lu'); shot(g, '0-login')
    def enter(pw): g.fill('#lu', 'ustoz'); g.fill('#lp', pw); g.click('#lb')
    enter('xx'); g.wait_for_selector('#le:not([hidden])'); ok('qáte' in g.inner_text('#le'), 'wrong password is explained')
    enter('p1'); g.click('.ej-class a'); g.wait_for_selector('.ej-st button'); g.click('.ej-st button'); g.click('[data-k="9"]'); g.click('[data-k="save"]')
    g.wait_for_selector('#lu'); ok('Sessiya' in g.inner_text('#le'), 'an ended session asks to sign in again')
    enter('p1'); g.wait_for_selector('.ej-m.new'); ok(g.inner_text('.ej-m.new') == '9', 'and the unsaved grade is still there')
    st['save'] = 'failed'; g.click('[data-k="save"]'); g.wait_for_selector('.ej-toast.bad.on'); ok(g.locator('.ej-m.new').count() == 1, 'a grade PIIMA refused stays marked')
    st['save'] = 'ok'; g.click('[data-k="save"]'); g.wait_for_function("!document.querySelector('.ej-m.new')"); ok(g.inner_text('.ej-m') == '9', 'the second try saves it')
    g.click('.ej-add'); g.wait_for_selector('dialog[open]'); ok(g.input_value('#at') == 'Plan T', 'the next topic of the plan is filled in'); shot(g, '8-add')
    g.click('#ag'); g.wait_for_function("document.querySelector('.ej-les h2')?.textContent==='Plan T'"); ok(st['lesson']['plan'] == 7 and st['lesson']['key'] == 'now:6' and st['lesson']['type'] == 31, 'the lesson is added')
    ok(g.locator('.ej-main img, .ej-st b b').count() == 0, 'text from PIIMA is never run as page code')
    ok('p1' not in json.dumps(g.evaluate('({...localStorage})')) and not any('p1' in u for u, _ in st['req']), 'the password is kept nowhere'); ok(not g.errs, f'no errors {g.errs}')
    print('4) installable app')
    m = json.load(open(os.path.join(ROOT, 'portal', 'ejournal.webmanifest')))
    from PIL import Image
    ok(all('%dx%d' % Image.open(os.path.join(ROOT, 'portal', i['src'])).size == i['sizes'] for i in m['icons'] + m['screenshots']), 'icons and pictures exist in the stated sizes')
    g = new(); g.goto(B + '?demo=1&lang=kaa'); g.wait_for_selector('.ej-app'); ok(wide(g) <= 0, 'install card fits'); g.wait_for_timeout(500); shot(g, 'a-card')
    g.click('[data-app="go"]'); g.wait_for_selector('dialog[open] .ej-steps'); ok(g.locator('.ej-steps li').count() == 2, 'without a browser offer: steps'); g.click('dialog .btn')
    g.evaluate("(()=>{const e=new Event('beforeinstallprompt');e.prompt=()=>{window.__p=1};e.userChoice=Promise.resolve({outcome:'accepted'});dispatchEvent(e)})()")
    g.click('[data-app="go"]'); g.wait_for_selector('.ej-app', state='detached'); ok(g.evaluate('window.__p') == 1, 'with an offer: one tap installs and the card goes away')
    g = new(); g.goto(B + '?demo=1&lang=kaa'); g.click('[data-app="hide"]'); g.reload(); g.wait_for_selector('.ej-class a'); ok(g.locator('.ej-app').count() == 0, 'a closed card stays closed')
    br.close()
print('FAILED: ' + '; '.join(FAILS) if FAILS else 'all good'); sys.exit(bool(FAILS))
