"""Shelf check of the magazine (portal/library-mag-check.js, sql/185) with a pretend camera: a small film of real stickers made with qr.js.
Checks: card, choosing issues, scanning with jsQR (found / recorded as lent / not ours / unknown copy), ticking by hand, unfinished check,
result (missing with the last person, lost, back to the shelf), what is sent, no camera, student sees nothing, 4 languages, 360/1280 px.
Needs ffmpeg and jsqr (npm i jsqr@1.4.0 in /tmp/jq). Usage: python3 portal/tests/ui/check_library_mag_check.py [output folder]"""
import http.server, json, os, re, socketserver, subprocess, sys, threading
from datetime import date, timedelta
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-library-mag-check'; os.makedirs(OUT, exist_ok=True)
FAKE = open(os.path.join(HERE, 'fake-supabase.js'), encoding='utf-8').read(); JSQR = open('/tmp/jq/node_modules/jsqr/dist/jsQR.js', encoding='utf-8').read()
D = lambda n: (date.today() + timedelta(days=n)).isoformat()
problems = []
def expect(c, m):
    if not c: problems.append(m)
ISS = [{'no': 5, 'pub': '2026-12-01', 'pages': 52, 'cover': None, 'read': None, 'color': '#0b2a6b', 'shown': False}, {'no': 4, 'pub': '2026-04-01', 'pages': 50, 'cover': '/photos/jildirim/jildirim-4.webp', 'read': '/jildirim/#n4', 'color': '#2f9e3a', 'shown': True}]
COP = [{'id': n, 'no': 5, 'copy': n, 'b': 1, 'st': 'archive' if n < 3 else 'shelf', 'since': D(-9)} for n in range(1, 15)]
COP[4].update(st='loan', who='TESTOVA AYGÚL', cls='9-A', due=D(-2)); COP += [{'id': 41, 'no': 4, 'copy': 1, 'b': 2, 'st': 'archive', 'since': D(-9)}]
CHECKS = [{'id': 2, 'at': D(-33) + 'T06:00:00Z', 'by': 'Kitapxanashı Mısal', 'issues': [4, 5], 'expected': 14, 'found': 13, 'missing': [{'no': 5, 'copy': 9, 'who': 'SINAQOV BEKZAT', 'lost': False}], 'back': [], 'note': None},
          {'id': 1, 'at': D(-64) + 'T06:00:00Z', 'by': 'Kitapxanashı Mısal', 'issues': [4, 5], 'expected': 14, 'found': 14, 'missing': [], 'back': [{'no': 5, 'copy': 3, 'who': 'X', 'was': 'loan'}], 'note': 'mısal'}]
RPC = r"""window.__RPCFN = (function () { const role = window.__ROLE; return {
  lib_is_librarian: () => role !== 'student', lib_my_student: () => null, lib_avail: () => [], member_cards: () => [],
  lib_mag_home: () => role === 'student' ? { lib: false, issues: [], mine: [] } : window.__LIB, lib_mag_checks: () => window.__NO185 ? { __error: { message: 'not found' } } : window.__CHECKS,
  lib_mag_last: (a) => ({ 9: { who: 'SINAQOV BEKZAT', cls: '10-B', on: '2026-12-01' } }), lib_mag_check_save: () => 3 }; })();"""
class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), Quiet); threading.Thread(target=srv.serve_forever, daemon=True).start()
HOST = f'http://127.0.0.1:{srv.server_address[1]}'; BASE = HOST + '/portal/library.html'
OPT = {'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}

def film(br):   # J5-14 (on the shelf) · J5-05 (lent) · somebody else's code · J5-99 (does not exist) · an empty desk
    p = br.new_page(viewport={'width': 640, 'height': 480}); p.goto(HOST + '/portal/qr.js'); src = open(ROOT + '/portal/qr.js', encoding='utf-8').read(); fs = []
    for k, u in enumerate(['https://kegeyliqm.uz/portal/library.html#j5-14', 'https://kegeyliqm.uz/portal/library.html#j5-5', 'https://example.com/#x', 'https://kegeyliqm.uz/portal/library.html#j5-99', '']):
        p.set_content('<body style="margin:0;background:#8d9aa0;height:480px;display:grid;place-items:center"><div id="q" style="width:230px;transform:rotate(7deg)"></div></body>'); p.evaluate(src + ';window.QR=QR')
        if u: p.evaluate('(u) => { document.getElementById("q").innerHTML = QR.svg(u, { ecl: "M", border: 2 }); }', u)
        f = f'{OUT}/film{k}.png'; p.screenshot(path=f); fs.append(f)
    p.close(); lst = f'{OUT}/film.txt'; open(lst, 'w').write(''.join(f"file '{f}'\nduration 1.6\n" for f in fs) + f"file '{fs[-1]}'\n")
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-r', '10', '-pix_fmt', 'yuvj420p', '-q:v', '3', f'{OUT}/film.mjpeg'], check=True)

def page(br, lang='en', role='teacher', width=1280, extra='', cam=True):
    ctx = br.new_context(viewport={'width': width, 'height': 800}, is_mobile=width <= 420, has_touch=width <= 420, permissions=['camera'] if cam else [])
    data = json.dumps({'notifications': [], 'library_books': [], 'library_loans': [], 'library_requests': [], 'library_staff': []})
    lib = {'lib': True, 'issues': ISS, 'copies': COP, 'batches': [], 'classes': []}
    ctx.add_init_script(f"window.__DATA = {data}; window.__ROLE = '{role}'; window.__LIB = {json.dumps(lib)}; window.__CHECKS = {json.dumps(CHECKS)}; localStorage.setItem('portal-lang', '{lang}'); {extra}" + RPC)
    ctx.route(re.compile(r'https://cdn\.jsdelivr\.net/npm/@supabase/.*'), lambda r: r.fulfill(body=FAKE, content_type='application/javascript'))
    ctx.route(re.compile(r'https://cdn\.jsdelivr\.net/npm/jsqr.*'), lambda r: r.fulfill(body=JSQR, content_type='application/javascript'))
    ctx.route(re.compile(r'https://fonts\.(googleapis|gstatic)\.com/.*'), lambda r: r.abort())
    p = ctx.new_page(); errs = []; p.on('pageerror', lambda e: errs.append(str(e))); p.on('console', lambda m: m.type == 'error' and 'net::ERR' not in m.text and errs.append(m.text))
    p.goto(BASE + '#jildirim'); p.wait_for_timeout(600); return ctx, p, errs
def check(p, errs, label):
    if errs: problems.append(f'{label}: JS error {errs}')
    sw, vw, o = p.evaluate("[document.documentElement.scrollWidth, innerWidth, (() => { const b = document.querySelector('.lmc-b'); return b ? b.scrollWidth - b.clientWidth : 0; })()]")
    if sw > vw + 1 or o > 1: problems.append(f'{label}: sideways scroll {sw}/{vw}, dialog {o}')
    raw = sorted(set(re.findall(r'\bl[bm]_[a-z_0-9]+\b', p.evaluate('document.body.innerText'))));
    if raw: problems.append(f'{label}: untranslated {raw}')
rpcs = lambda p, n: p.evaluate(f'(window.__RPC || []).filter(x => x.name === "{n}").map(x => x.a)')

with sync_playwright() as pw:
    b0 = pw.chromium.launch(**OPT); film(b0); b0.close()
    br = pw.chromium.launch(args=['--use-fake-device-for-media-stream', f'--use-file-for-fake-video-capture={OUT}/film.mjpeg'], **OPT)
    for lang in ('kaa', 'en', 'uz', 'ru'):
        for w in (360, 1280):
            ctx, p, errs = page(br, lang, width=w); p.click('.lmc-row summary'); check(p, errs, f'card {lang} {w}'); p.screenshot(path=f'{OUT}/card-{lang}-{w}.png', full_page=True)
            p.click('#mCheck'); p.wait_for_timeout(200); check(p, errs, f'pick {lang} {w}'); p.screenshot(path=f'{OUT}/pick-{lang}-{w}.png')
            p.click('#cGo'); p.wait_for_timeout(1500); p.click('[data-id="3"]'); check(p, errs, f'scan {lang} {w}'); p.screenshot(path=f'{OUT}/scan-{lang}-{w}.png')
            p.click('#cEnd'); p.wait_for_timeout(300); check(p, errs, f'result {lang} {w}'); p.screenshot(path=f'{OUT}/result-{lang}-{w}.png'); ctx.close()
    # a whole check with the camera
    ctx, p, errs = page(br, width=360)
    expect('Time for a new one' in p.inner_text('#view'), 'card: 33 days after the last check it should say so'); p.click('#mCheck'); p.wait_for_timeout(150); p.click('.lmc-iss input[value="4"]')
    p.evaluate("window.__MSG = []"); p.click('#cGo')
    p.evaluate("new MutationObserver(() => window.__MSG.push(document.getElementById('cMsg')?.textContent)).observe(document.getElementById('cMsg'), { childList: true })"); p.wait_for_timeout(11000)
    msg = set(p.evaluate('window.__MSG')); need = {'J5-14 found', 'J5-05 is here, but recorded as: Lent', 'This is not a magazine sticker', 'Copy J5-99 was not found.'}
    expect(need <= msg, f'camera: not all codes were read: missing {need - msg}')
    expect(p.inner_text('#cN') == '1 of 13' and p.get_attribute('[data-id="14"]', 'aria-pressed') == 'true' and p.query_selector('[data-id="41"]') is None, f'scan: counted wrong {p.inner_text("#cN")}')
    p.screenshot(path=f'{OUT}/scan-real.png')
    for i in (1, 2, 3, 4, 6, 7, 8, 10, 11, 12): p.click(f'[data-id="{i}"]')
    p.click('[data-id="12"]'); p.click('[data-id="12"]'); expect(p.inner_text('#cN') == '11 of 13', 'ticking by hand wrong')
    p.click('#cX'); p.wait_for_timeout(300); expect('12 copies seen' in p.inner_text('#view'), 'unfinished check is not offered'); p.click('#mCheck'); p.wait_for_timeout(300)
    expect(p.inner_text('#cN') == '11 of 13', 'continue: the counted copies are gone'); p.click('#cEnd'); p.wait_for_timeout(300); tx = p.inner_text('.lmc')
    expect('J5-09' in tx and 'Sinaqov Bekzat' in tx and 'J5-13' in tx and 'Never handed out' in tx and '2 missing' in tx, f'result wrong: {tx}')
    expect(p.is_checked('.lmc [data-back="5"]') and not p.is_checked('[data-lost="9"]'), 'result: nothing may be marked as lost by itself')
    p.check('[data-lost="13"]'); p.fill('#cNote', 'mısal'); p.screenshot(path=f'{OUT}/result-real.png'); p.click('#cSave'); p.wait_for_timeout(200); expect('J5-13' in p.inner_text('dialog.ask'), 'lost: no question asked'); p.click('dialog.ask button[value="1"]'); p.wait_for_timeout(500)
    g = rpcs(p, 'lib_mag_check_save'); expect(len(g) == 1 and g[0]['p_issues'] == [5] and sorted(g[0]['p_found']) == [1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12, 14] and g[0]['p_lost'] == [13] and g[0]['p_back'] == [5] and g[0]['p_note'] == 'mısal', f'saved wrong: {g}')
    expect(p.query_selector('dialog[open]') is None and p.evaluate("localStorage.getItem('lm-check')") is None, 'after saving: dialog or draft left'); check(p, errs, 'whole check'); ctx.close()
    # no camera · 185 not run · student
    ctx, p, errs = page(br, extra="navigator.mediaDevices.getUserMedia = () => Promise.reject(new Error('no'));"); p.click('#mCheck'); p.wait_for_timeout(150); p.click('#cGo'); p.wait_for_timeout(300)
    expect('did not open' in p.inner_text('#cMsg') and p.query_selector('.lmc-tiles button') is not None, 'no camera: message or tiles missing'); check(p, errs, 'no camera'); ctx.close()
    ctx, p, errs = page(br, extra='window.__NO185 = 1;'); expect(p.query_selector('#mCheck') is None and p.query_selector('.lm-card') is not None, 'without sql/185 the card must be hidden'); ctx.close()
    ctx, p, errs = page(br, role='student'); expect(p.query_selector('#mCheck') is None and 'Shelf check' not in p.inner_text('main') and not rpcs(p, 'lib_mag_checks'), 'student sees the check'); check(p, errs, 'student'); ctx.close()
    br.close()
print('\n'.join(problems) if problems else f'ALL PASSED (shelf check). Screenshots: {OUT}'); sys.exit(1 if problems else 0)
