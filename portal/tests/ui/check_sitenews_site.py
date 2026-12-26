"""News and announcements written in the portal, on the website (_src/newslive.py, _src/ann.py, sql/207). Needs a build with a saved answer:
  KQ_NEWS_FILE=portal/tests/ui/sample-sitenews.json python3 _src/build.py && python3 portal/tests/ui/check_sitenews_site.py [output folder]"""
import http.server, json, os, sys, threading
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-sitenews-site'; os.makedirs(OUT, exist_ok=True); problems = []
def ok(c, what):
    print(('PASS  ' if c else 'FAIL  ') + what); c or problems.append(what)
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
SITE = f'http://127.0.0.1:{srv.server_address[1]}/'
GIF = bytes.fromhex('47494638396101000100800000336699ffffff2c00000000010001000002024401003b')
NOW = '2026-12-26T06:00:00Z'   # 11:00 in Tashkent, a Saturday
def N(i, name, look="info", s="2026-12-26 08:00", e="2026-12-27 18:00", **k): return dict(dict(id=i, look=look, starts=s, ends=e, bar=False, link='', title=dict(kaa=name), text=dict(kaa="Tekst.")), **k)

def page(br, path, live=None, width=1280):
    ctx = br.new_context(viewport={'width': width, 'height': 900}, service_workers='block'); errs = []
    def route(r):
        u = r.request.url
        if '127.0.0.1' in u: return r.continue_()
        if 'rpc/sn_public' in u: return r.fulfill(json=dict(news=[], notices=live)) if live is not None else r.abort()
        if 'r2.dev' in u: return r.fulfill(body=GIF, content_type='image/gif')
        r.abort()
    ctx.route('**/*', route); p = ctx.new_page(); p.clock.set_fixed_time(NOW); p.on('pageerror', lambda e: errs.append(str(e)))
    p.goto(SITE + path); p.wait_for_timeout(500); return ctx, p, errs
wide = lambda p: p.evaluate('document.documentElement.scrollWidth > innerWidth')
SLUG = 'news/2026-12-26-new-years-party-at-our-school-12/'

with sync_playwright() as pw:
    br = pw.chromium.launch(**({'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}))
    # ---- news
    c, p, errs = page(br, SLUG)
    ok('Jańa jıl keshesi' in p.inner_text('h1') and not p.evaluate('window.HACK') and p.locator('.nptext img').count() == 0 and '‹img' in p.inner_text('.nptext'), 'news page: the title, and typed HTML stays text')
    ok(p.locator('.nptext p').count() == 4 and '• qosıqlar' in p.inner_text('.nptext'), 'lines and lists'); ok(p.locator('.ngal .ngi').count() == 5 and p.locator('.npph img').count() == 1, 'photos')
    ok(p.locator('.npost .btns a').first.get_attribute('href').endswith('gallery/'), 'link to a page of the site'); ok(p.locator('#comments').get_attribute('data-post') == '2026-12-26-new-years-party-at-our-school-12', 'comments'); ok(not errs, f'no errors {errs}'); p.screenshot(path=f'{OUT}/news.png'); c.close()
    c, p, errs = page(br, 'ru/' + SLUG); ok('Jańa jıl keshesi' in p.inner_text('h1'), 'an empty Russian text shows the Karakalpak one'); c.close()
    c, p, errs = page(br, 'en/' + SLUG); ok('songs & games' in p.inner_text('.nptext') and 'New Year’s party' in p.inner_text('h1'), 'English'); c.close()
    c, p, errs = page(br, 'news/2026-12-25-11/'); ok(p.locator('.npph').count() == 0 and p.locator('.npost a.btn.p[href="https://example.com/a"]').count() == 1, 'news without a photo, with an outside link'); c.close()
    c, p, errs = page(br, 'news/'); ok(p.locator(f'a[href*="{SLUG}"]').count() > 0, 'in the list of news'); ok(not errs, f'no errors {errs}'); c.close()
    # ---- announcements: baked in, and live
    c, p, errs = page(br, 'announcements/'); ok(p.locator('[data-anbox=now] #n7').count() == 1 and '9:00' in p.inner_text('#n7'), 'announcement from the build when the portal is not reached'); c.close()
    live = [N(9, '<b>Jańa</b> xabar', link='javascript:alert(1)'), N(8, 'Erteńgi imtixan', 'exam', '2026-12-28 08:00', '2026-12-28 12:00', link='exams/'), N(5, 'Eski xabar', 'event', '2026-12-20 08:00', '2026-12-21 08:00')]
    c, p, errs = page(br, 'announcements/', live)
    ok(p.locator('#n7').count() == 0 and p.locator('[data-anbox=now] #n9').count() == 1 and p.locator('[data-anbox=soon] #n8').count() == 1 and p.locator('[data-anbox=past] #n5').count() == 1, 'live: new ones appear, one taken off disappears, soon and past')
    ok('<b>Jańa</b>' in p.inner_text('#n9 h3') and p.locator('#n9 a').count() == 0 and p.locator('#n8 a').get_attribute('href') == '/exams/', 'live: plain text, safe links'); ok('28-dekabr, 08:00 den baslap' in p.inner_text('#n8'), 'live: from when')
    ok(not errs, f'no errors {errs}'); p.screenshot(path=f'{OUT}/announcements.png'); c.close()
    c, p, errs = page(br, 'en/announcements/', [N(9, '', **dict(title=dict(kaa='Qaraqalpaqsha', en='In English')))]); ok(p.inner_text('#n9 h3') == 'In English' and 'until 27 December, 18:00' in p.inner_text('#n9'), 'live: English'); c.close()
    c, p, errs = page(br, 'announcements/', []); ok(p.locator('#n7').count() == 0, 'live: none'); c.close()
    # ---- home page
    c, p, errs = page(br, '', live); ok(p.locator('#anhome #n9').is_visible() and p.locator('#anhome #n8').count() == 0 and p.locator('.hp-tabs button').count() == 3, 'home: the live announcement'); p.locator('#happen').scroll_into_view_if_needed(); p.screenshot(path=f'{OUT}/home.png'); c.close()
    c, p, errs = page(br, '', [N(5, 'Eski', e='2026-12-26 09:00', s='2026-12-26 08:00')]); n = p.locator('#anhome .anitem').count(); vis = p.locator('#anhome').is_visible(); ok(vis == (n > 0) and p.locator('.hp-tabs button').count() == (3 if n else 2), f'home: no empty section ({n})'); ok(not errs, f'no errors {errs}'); c.close()
    c, p, errs = page(br, '', live, 390); ok(not wide(p), 'home on a phone'); c.close()
    c, p, errs = page(br, 'contact/'); ok('9:00' in p.inner_text('#lsnn') or '9:00' in p.inner_text('#lsn'), 'the line at the top of every page'); c.close()
    br.close()
srv.shutdown(); print('\nALL PASS' if not problems else f'\n{len(problems)} PROBLEMS'); sys.exit(bool(problems))
