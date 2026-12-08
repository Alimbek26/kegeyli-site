"""Jet engine simulator page (games/jet-engine/, _src/jet.py) on the BUILT site, in headless Chrome.
Checks: picture + 6 gauges + lamps, start → idle, throttle → thrust, afterburner, experiments 2 and 3 (hung start,
surge), keyboard, the Games page card, 4 languages, 360/1280 px, no JS errors, no sideways scroll.
Run `python3 _src/build.py` first. Usage: python3 portal/tests/ui/check_jet.py [output folder]"""
import http.server, os, re, socketserver, sys, threading
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-jet'
os.makedirs(OUT, exist_ok=True)
problems = []

class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), Quiet); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{port}/'

def open_page(br, path, width):
    ctx = br.new_context(viewport={'width': width, 'height': 900}, device_scale_factor=1, is_mobile=width <= 420, has_touch=width <= 420)
    ctx.route(re.compile(r'https://(fonts\.(googleapis|gstatic)\.com|[a-z0-9]+\.supabase\.co)/.*'), lambda r: r.abort())
    p = ctx.new_page(); errs = []
    p.on('pageerror', lambda e: errs.append(str(e)))
    p.on('console', lambda m: m.type == 'error' and 'net::ERR' not in m.text and 'Failed to load resource' not in m.text and errs.append(m.text))
    p.goto(BASE + path); p.wait_for_timeout(500)
    return ctx, p, errs

def check(p, errs, label):
    if errs: problems.append(f'{label}: JS error {errs}')
    sw = p.evaluate('document.documentElement.scrollWidth'); vw = p.evaluate('innerWidth')
    if sw > vw + 1: problems.append(f'{label}: page is {sw}px wide on a {vw}px screen (sideways scroll)')
def expect(c, m):
    if not c: problems.append(m)
st = lambda p: p.evaluate('(() => { const s = JETSIM.state(); return {n: s.n, lit: s.lit, t4: s.t4, thrust: s.thrust, ab: s.ab, surges: s.surges, msg: s.msg, burnt: s.burnt, fuelOn: s.fuelOn} })()')
adv = lambda p, sec: p.evaluate(f'JETSIM.advance({sec})')

with sync_playwright() as pw:
    br = pw.chromium.launch()
    for lang, pre in (('kaa', ''), ('en', 'en/'), ('uz', 'uz/'), ('ru', 'ru/')):
        for width in (360, 1280):
            ctx, p, errs = open_page(br, pre + 'games/jet-engine/', width)
            expect(p.query_selector('#jeCv') is not None and len(p.query_selector_all('.je-g')) == 6 and len(p.query_selector_all('.je-lamp')) == 7, f'{lang} {width}: picture/gauges/lamps missing')
            expect(p.inner_text('#jeMsg').strip() != '', f'{lang} {width}: no status message')
            p.click('#jeStart'); p.wait_for_timeout(1500)
            p.screenshot(path=f'{OUT}/crank-{lang}-{width}.png')
            adv(p, 20); p.wait_for_timeout(200)
            s = st(p); expect(s['lit'] and abs(s['n'] - 0.52) < 0.02, f'{lang} {width}: start did not reach idle ({s})')
            p.fill('#jePla', '100'); p.dispatch_event('#jePla', 'input'); adv(p, 12); p.wait_for_timeout(300)
            s = st(p); expect(s['thrust'] > 12, f'{lang} {width}: full throttle thrust {s["thrust"]:.1f} kN')
            expect('kN' in p.inner_text('#jgF'), f'{lang} {width}: thrust gauge empty')
            p.check('#jeAb'); adv(p, 2); p.wait_for_timeout(300)
            expect(st(p)['ab'], f'{lang} {width}: afterburner did not light')
            p.screenshot(path=f'{OUT}/ab-{lang}-{width}.png', full_page=width > 400)
            check(p, errs, f'{lang} {width}'); ctx.close()
    # experiment 2: hung start (mechanical, cut-out 30 %) → overheats and burns; with FADEC → aborted
    ctx, p, errs = open_page(br, 'en/games/jet-engine/', 1280)
    p.click('[data-exp="2"]'); p.click('#jeStart'); adv(p, 40); p.wait_for_timeout(300)
    s = st(p); expect(s['burnt'] and 'overheated' in p.inner_text('#jeMsg'), f'experiment 2 (mechanical): expected damage, got {s}')
    expect(p.is_disabled('#jeStart'), 'damaged engine: Start should be disabled')
    p.screenshot(path=f'{OUT}/burnt-1280.png')
    p.click('#jeReset'); p.check('input[name=jeMode][value=fadec]'); p.fill('#jeCut', '30'); p.dispatch_event('#jeCut', 'input')
    p.click('#jeStart'); adv(p, 30); p.wait_for_timeout(300)
    s = st(p); expect(not s['burnt'] and s['msg'] == 'm_abort' and 'aborted' in p.inner_text('#jeMsg'), f'experiment 2 (FADEC): expected abort, got {s}')
    # experiment 3: surge with mechanical control
    p.click('[data-exp="3"]'); p.wait_for_timeout(200)
    s = st(p); expect(s['lit'] and abs(s['n'] - 0.52) < 0.02, f'experiment 3 set-up should leave the engine at idle ({s})')
    p.fill('#jePla', '100'); p.dispatch_event('#jePla', 'input'); adv(p, 1.5); p.wait_for_timeout(100)
    s = st(p); expect(s['surges'] > 0, f'experiment 3: no surge ({s})')
    p.screenshot(path=f'{OUT}/surge-1280.png')
    # keyboard
    p.click('#jeReset'); p.click('body'); p.keyboard.press('s'); adv(p, 20)
    p.keyboard.down('ArrowUp'); p.wait_for_timeout(900); p.keyboard.up('ArrowUp')
    expect(p.evaluate('JETSIM.ctrl.pla') > 0.2, 'keyboard ↑ did not move the throttle')
    p.keyboard.press('x'); p.wait_for_timeout(200); expect(not st(p)['fuelOn'], 'keyboard X did not shut down')
    check(p, errs, 'experiments'); ctx.close()
    # games page card
    ctx, p, errs = open_page(br, 'games/', 360)
    expect(p.query_selector('a.gmcard[href*="jet-engine"]') is not None, 'no simulator card on the Games page'); ctx.close()
    br.close()

print('\n'.join(problems) if problems else f'ALL PASSED (jet engine simulator). Screenshots: {OUT}')
sys.exit(1 if problems else 0)
