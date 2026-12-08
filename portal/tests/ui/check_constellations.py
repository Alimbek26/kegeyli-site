"""Constellation of the month page (space/constellations/, _src/spaceconst.py) on the BUILT site, in headless Chrome.
Checks every month in 4 languages: chart drawn, steps ring stars, the where-to-look text, the dome, the
treasures buttons, month strip, quiz to the end; plus 390/1280 px, no JS errors, no sideways scroll.
Run `python3 _src/build.py` first. Usage: python3 portal/tests/ui/check_constellations.py [output folder]"""
import http.server, os, re, socketserver, sys, threading
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-const'
os.makedirs(OUT, exist_ok=True)
problems = []

class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), Quiet); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{port}/'

def expect(ok, msg):
    if not ok: problems.append(msg)

with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path=os.environ.get('CHROME') or None)
    for lang in ('', 'en/', 'uz/', 'ru/'):
        for width in (390, 1280):
            ctx = br.new_context(viewport={'width': width, 'height': 900}, is_mobile=width <= 420, has_touch=width <= 420)
            ctx.route(re.compile(r'^https?://(?!127\.0\.0\.1).*'), lambda r: r.abort())
            p = ctx.new_page(); errs = []
            p.on('pageerror', lambda e: errs.append(str(e)))
            p.on('console', lambda m: m.type == 'error' and 'Failed to load resource' not in m.text and errs.append(m.text))
            p.goto(BASE + lang + 'space/constellations/'); p.wait_for_timeout(600)
            tag = f'{lang or "kaa/"}{width}'
            expect(p.locator('.cn-mo').count() == 12, f'{tag}: 12 months in the strip')
            months = range(1, 13) if width == 1280 else (1, 7)
            for m in months:
                p.locator(f'.cn-mo[data-m="{m}"]').click(); p.wait_for_timeout(120)
                expect(p.locator('#cnChart .cn-lm path').count() > 0, f'{tag} m{m}: figure lines')
                expect(p.locator('#cnChart .cn-st circle').count() > 40, f'{tag} m{m}: stars on chart')
                for k in range(3):
                    p.locator('#cnSteps li').nth(k).click(); p.wait_for_timeout(40)
                    expect(p.locator('#cnHl > *').count() > 0, f'{tag} m{m}: step {k + 1} marks something')
                expect(len(p.inner_text('#cnLook')) > 10 and len(p.inner_text('#cnBest')) > 5, f'{tag} m{m}: where-to-look text')
                expect(p.locator('#cnDome circle').count() > 200, f'{tag} m{m}: dome stars')
                p.locator('#cnTime').fill('40'); p.wait_for_timeout(40)
                expect(re.match(r'^\d\d:\d\d$', p.inner_text('#cnTimeL')) is not None, f'{tag} m{m}: time label')
                b = p.locator('#cnDso button').first; b.click(); p.wait_for_timeout(40)
            expect(p.evaluate('document.documentElement.scrollWidth') <= width + 1, f'{tag}: sideways scroll')
            if width == 1280:
                p.click('#cnQStart')
                for q in range(10):
                    p.wait_for_selector('.cn-qbtn:not([disabled])'); p.locator('.cn-qbtn').first.click(); p.wait_for_timeout(1800)
                expect(p.locator('.cn-qend').count() == 1, f'{tag}: quiz ends')
            p.screenshot(path=f'{OUT}/{(lang or "kaa/").strip("/")}_{width}.png', full_page=True)
            expect(not errs, f'{tag}: JS errors {errs[:3]}')
            ctx.close()
    br.close()
print('\n'.join(problems) if problems else 'constellations: all good')
sys.exit(1 if problems else 0)
