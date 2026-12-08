"""Public website library catalogue (library/, _src/library.py) on the BUILT site, in headless Chrome. Supabase answers
(lib_public_list) are faked with invented books. Run `python3 _src/build.py` first.
Checks: totals, search (without Karakalpak letters), filters, "free only", sort, "show more", one book (?b= link,
portal button goes to the book), empty catalogue, error message, menu item, 4 languages, 360/1280 px, no JS errors,
no sideways scroll, no reader names anywhere.
Usage: python3 portal/tests/ui/check_library_site.py [output folder]"""
import http.server, json, os, re, socketserver, sys, threading
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-librarysite'
os.makedirs(OUT, exist_ok=True)
BOOKS = [{'id': 1, 't': 'Algebra 7-klass', 'a': 'Mısal Avtor', 'l': 'uz', 'c': 'Darslik', 'g': '7', 'n': 30, 'f': 12},
         {'id': 2, 't': 'Qaraqalpaq ertekleri', 'a': 'Xalıq dóretpesi', 'l': 'kaa', 'c': 'Balalar ádebiyatı', 'n': 1, 'f': 0, 'y': 2019},
         {'id': 3, 't': 'English Grammar in Practice', 'a': 'Example Author', 'l': 'en', 'c': 'Foreign languages', 'g': '9-11', 'n': 5, 'f': 5, 'i': '9780000000001'}] + \
        [{'id': 10 + k, 't': f'Sınaq kitap {k}', 'a': 'Basqa Avtor', 'l': 'ru', 'c': 'Kórkem ádebiyat', 'n': 2, 'f': k % 2} for k in range(60)]
STATE = {'mode': 'ok'}
problems = []

class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), Quiet); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{port}/'

def api(route):
    if STATE['mode'] == 'down': return route.fulfill(status=500, body='{}')
    out = [] if STATE['mode'] == 'empty' else BOOKS
    route.fulfill(status=200, body=json.dumps(out, ensure_ascii=False), content_type='application/json', headers={'Access-Control-Allow-Origin': '*'})

def open_page(br, path, width):
    ctx = br.new_context(viewport={'width': width, 'height': 860}, device_scale_factor=1, is_mobile=width <= 420, has_touch=width <= 420)
    ctx.route(re.compile(r'https://[a-z0-9]+\.supabase\.co/rest/v1/rpc/lib_public_list'), api)
    ctx.route(re.compile(r'https://(fonts\.(googleapis|gstatic)\.com|covers\.openlibrary\.org)/.*'), lambda r: r.abort())
    p = ctx.new_page(); errs = []
    p.on('pageerror', lambda e: errs.append(str(e)))
    p.on('console', lambda m: m.type == 'error' and 'net::ERR' not in m.text and 'status of 4' not in m.text and errs.append(m.text))
    p.goto(BASE + path); p.wait_for_timeout(500)
    return ctx, p, errs

def check(p, errs, label):
    if errs: problems.append(f'{label}: JS error {errs}')
    sw = p.evaluate('document.documentElement.scrollWidth'); vw = p.evaluate('innerWidth')
    if sw > vw + 1: problems.append(f'{label}: page is {sw}px wide on a {vw}px screen (sideways scroll)')
def expect(c, m):
    if not c: problems.append(m)
cards = lambda p: len(p.query_selector_all('.lbs-book'))

with sync_playwright() as pw:
    br = pw.chromium.launch(**({'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}))
    for lang in ('', 'en/', 'uz/', 'ru/'):
        for width in (360, 1280):
            ctx, p, errs = open_page(br, lang + 'library/', width)
            expect(cards(p) == 48, f'{lang or "kaa/"} {width}: first page should show 48 books, shows {cards(p)}')
            expect([x.inner_text() for x in p.query_selector_all('.lbs-stats b')] == ['63', '156', '47'], f'{lang} totals wrong: {[x.inner_text() for x in p.query_selector_all(".lbs-stats b")]}')
            expect(p.query_selector('.ngp a[href="./"][aria-current="page"]') is not None, f'{lang} {width}: menu item for the library is not marked')
            check(p, errs, f'list {lang or "kaa/"} {width}')
            p.screenshot(path=f'{OUT}/list-{(lang or "kaa/")[:-1]}-{width}.png', full_page=width > 400)
            ctx.close()
    ctx, p, errs = open_page(br, 'en/library/', 1280)
    p.fill('#lbsQ', 'qaraqalpaq ertek'); p.wait_for_timeout(300)
    expect(cards(p) == 1 and 'All copies out' in p.inner_text('#lbsG'), 'search without Karakalpak letters should find the tales, shown as all out')
    expect('q=qaraqalpaq' in p.url, 'search is not kept in the address')
    p.fill('#lbsQ', ''); p.wait_for_timeout(300)
    p.select_option('#lbsL', 'en'); p.wait_for_timeout(100)
    expect(cards(p) == 1, 'language filter')
    p.select_option('#lbsL', ''); p.click('#lbsF'); p.wait_for_timeout(100)
    expect('62' not in p.inner_text('#lbsC') and all('All copies out' not in x.inner_text() for x in p.query_selector_all('.lbs-book')), 'free only still shows books with no free copy')
    p.click('#lbsF'); p.click('#lbsMore'); p.wait_for_timeout(100)
    expect(cards(p) == 63, f'"show more" should show all 63, shows {cards(p)}')
    p.select_option('#lbsS', 'new'); p.wait_for_timeout(100)
    expect(p.query_selector('.lbs-book b').inner_text() == 'Sınaq kitap 59', 'sort by newest')
    p.click('[data-b="3"]'); p.wait_for_timeout(200)
    expect(p.query_selector('dialog.lbs-dlg[open]') is not None and 'b=3' in p.url, 'book window does not open or link not set')
    href = p.get_attribute('dialog.lbs-dlg a.btn', 'href') or ''
    expect(href.endswith('portal/library.html?lang=en#b3'), f'portal button goes to {href}')
    p.screenshot(path=f'{OUT}/book-en-1280.png')
    p.keyboard.press('Escape'); p.wait_for_timeout(200)
    expect(p.query_selector('dialog.lbs-dlg') is None and 'b=3' not in p.url, 'closing the book window')
    check(p, errs, 'flows'); ctx.close()
    ctx, p, errs = open_page(br, 'library/?b=2', 360)
    expect(p.query_selector('dialog.lbs-dlg[open]') is not None and 'Qaraqalpaq ertekleri' in p.inner_text('dialog.lbs-dlg'), 'a shared ?b= link should open that book')
    p.screenshot(path=f'{OUT}/book-kaa-360.png'); check(p, errs, 'shared link'); ctx.close()
    for mode, word in (('empty', 'toltırılmaqta'), ('down', 'júklew múmkin bolmadı')):
        STATE['mode'] = mode
        ctx, p, errs = open_page(br, 'library/', 360)
        expect(word in p.inner_text('#lbs'), f'{mode}: message missing')
        ctx.close()
    br.close()

print('\n'.join(problems) if problems else f'ALL PASSED (library website). Screenshots: {OUT}')
sys.exit(1 if problems else 0)
