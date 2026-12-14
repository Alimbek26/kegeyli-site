"""New Year on the website (_src/newyear.py) in headless Chrome. Needs a build (python3 _src/build.py).
Checks: the home card in 4 languages, phone and dark mode (countdown, snow, switches); music on a tap (Web Audio), next
song, choices kept for the next visit; snow settling on the card, sparkles from the star, Santa's sleigh and presents;
the wish tree with a pretend database (invented names); fireworks when the countdown reaches zero and on 1 January;
the light snow + round switch on another page; nothing at all in February; no snow with 'reduce motion'.
Usage: python3 portal/tests/ui/check_newyear_site.py [output folder]"""
import functools, http.server, json, os, socketserver, sys, threading
from playwright.sync_api import sync_playwright

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-newyear'
os.makedirs(OUT, exist_ok=True)


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


srv = socketserver.TCPServer(('127.0.0.1', 0), functools.partial(Q, directory=ROOT))
threading.Thread(target=srv.serve_forever, daemon=True).start()
B = f'http://127.0.0.1:{srv.server_address[1]}/'
bad = []
WISHES = [{'id': 3, 'name': 'Testova Aygul', 'body': 'I wish everyone a year of good books!', 'created_at': '2026-12-12T08:00:00Z'},
          {'id': 2, 'name': 'Sinaqov B.', 'body': 'Jańa jılda hámmege densawlıq!', 'created_at': '2026-12-11T08:00:00Z'},
          {'id': 1, 'name': 'Misalova', 'body': 'IELTS 8.0 ✨', 'created_at': '2026-12-10T08:00:00Z'}]
SENT = []


def ex(c, m):
    if not c: bad.append(m)


def ctx_for(br, wishes=True, **kw):
    ctx = br.new_context(**kw)
    ctx.route(lambda u: not u.startswith(B), lambda r: r.abort())
    if wishes:
        ctx.route('**/rest/v1/rpc/ny_wishes_list', lambda r: r.fulfill(json=WISHES))
        def add(r):
            b = json.loads(r.request.post_data); SENT.append(b)
            if 'bad' in b['p_body']: return r.fulfill(status=400, json={'message': 'polite'})
            r.fulfill(json=[{'id': 9, 'name': b['p_name'], 'body': b['p_body'], 'created_at': '2026-12-20T07:00:00Z'}])
        ctx.route('**/rest/v1/rpc/ny_wish_add', add)
    return ctx


with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path=os.environ.get('CHROME') or None, args=['--autoplay-policy=no-user-gesture-required'])
    for name, w, h, scheme, path in [('desk', 1280, 860, 'light', ''), ('phone', 380, 800, 'light', 'uz/'), ('dark', 1280, 860, 'dark', 'en/'), ('ru', 1280, 860, 'light', 'ru/')]:
        ctx = ctx_for(br, viewport={'width': w, 'height': h}, color_scheme=scheme)
        p = ctx.new_page(); errs = []
        p.on('pageerror', lambda e: errs.append(str(e)))
        p.clock.install(time='2026-12-20T07:00:00Z')   # inside the dates, whatever today is
        p.goto(B + path); p.wait_for_timeout(1500)
        ex(p.is_visible('#ny'), f'{name}: card not visible')
        st = p.evaluate('KQNY.state()'); ex(st['snow'] and st['home'] and st['flakes'] >= 36, f'{name}: snow {st}')
        ex(p.query_selector('.ny-tg') is None, f'{name}: the home page uses the card switch, not the round one')
        ex(p.evaluate('document.documentElement.scrollWidth<=innerWidth+1'), f'{name}: sideways scroll')
        txt = p.inner_text('#ny'); ex('{y}' not in txt and '2027' in txt and 'undefined' not in txt, f'{name}: title {txt[:80]}')
        ex(p.is_visible('#nyWishB') and '3' in p.inner_text('#nyWishB') and not p.is_visible('#nyFire') and not p.is_visible('#nyNext'), f'{name}: buttons {p.inner_text(".ny-btns")}')
        p.screenshot(path=f'{OUT}/ny-{name}.png')
        # wish tree
        p.click('#nyWishB'); p.wait_for_timeout(500)
        box = p.eval_on_selector('.ny-wt-tree', 'e => { const r = e.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom] }')
        orn = p.eval_on_selector_all('.ny-o', 'els => els.map(e => { const r = e.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom, r.width] })')
        ex(len(orn) == 3 and all(o[0] >= box[0] and o[1] >= box[1] and o[2] <= box[2] and o[3] <= box[3] and o[4] >= 14 for o in orn), f'{name}: ornaments {orn} in {box}')
        ex(p.evaluate('document.documentElement.scrollWidth<=innerWidth+1'), f'{name}: sideways scroll with the wish tree open')
        p.screenshot(path=f'{OUT}/ny-{name}-tree.png')
        if name == 'desk':
            a = p.inner_text('.ny-cd span:last-child b'); p.wait_for_timeout(1300); ex(a != p.inner_text('.ny-cd span:last-child b'), 'countdown not ticking')
            # wishes: read one, write one, a refused one
            p.click('.ny-o >> nth=0', force=True); p.wait_for_timeout(200)
            ex(p.is_visible('.ny-wt-bub') and any(x['body'] in p.inner_text('.ny-wt-bub') for x in WISHES), f'wish bubble: {p.inner_text(".ny-wt-bub")}')
            p.click('.ny-wt-send'); p.wait_for_timeout(200); ex(p.inner_text('.ny-wt-m') != '' and not SENT, 'an empty wish must not be sent')
            p.fill('.ny-wt input', 'Úlgiev Aziz'); p.fill('.ny-wt textarea', 'Happy New Year, <b>school</b>!'); p.click('.ny-wt-send'); p.wait_for_timeout(1100)
            ex(SENT and SENT[0]['p_name'] == 'Úlgiev Aziz' and len(SENT[0]['p_token']) == 32, f'wish not sent: {SENT}')
            ex(len(p.query_selector_all('.ny-o')) == 4 and '<b>school</b>' in p.inner_text('.ny-wt-bub') and p.query_selector('.ny-wt-bub b b') is None, 'new wish: ornament + text shown as plain text')
            ex('4' in p.inner_text('#nyWishB') and p.inner_text('.ny-wt-m').startswith('Rahmet'), f'new wish: count/message {p.inner_text(".ny-wt-m")}')
            p.fill('.ny-wt textarea', 'bad words'); p.click('.ny-wt-send'); p.wait_for_timeout(500)
            ex(len(p.query_selector_all('.ny-o')) == 4 and 'sıpayı' in p.inner_text('.ny-wt-m'), f'refused wish: {p.inner_text(".ny-wt-m")}')
            p.click('#nyWishB'); p.wait_for_timeout(200); ex(not p.is_visible('#nyWt'), 'the wish tree should close')
            # star sparkles, Santa, presents, snow on the card
            p.evaluate("document.querySelector('.ny-tree [data-star]').dispatchEvent(new MouseEvent('click', {bubbles: true}))"); p.wait_for_timeout(120)
            ex(p.evaluate('KQNY.state()')['sparks'] > 10, 'star: sparkles expected')
            p.evaluate('KQSNOW.santa()'); p.wait_for_timeout(3200); st = p.evaluate('KQNY.state()')
            ex(st['santa'] and st['gifts'] >= 1, f'Santa should be flying and dropping presents: {st}')
            p.screenshot(path=f'{OUT}/ny-santa.png')
            p.wait_for_timeout(7000); st = p.evaluate('KQNY.state()')
            ex(not st['santa'] and st['ledges'] >= 1 and st['pile'] > 5, f'after the flight: Santa gone, snow settled on the card: {st}')
            p.mouse.move(600, 300); p.mouse.move(640, 320); p.wait_for_timeout(300)
            # music: play, next song, stop; the choices are kept
            p.click('#nyMusic'); p.wait_for_timeout(1200); st = p.evaluate('KQNY.state()'); ex(st['music'] and st['ctx'] == 'running' and st['song'] == 'Jingle Bells', f'music {st}')
            ex(p.get_attribute('#nyMusic', 'aria-pressed') == 'true' and 'ny-on' in p.get_attribute('#ny', 'class') and p.inner_text('#nyNow') == '♪ Jingle Bells', 'music button state')
            p.click('#nyNext'); p.wait_for_timeout(600); ex(p.inner_text('#nyNow') == '♪ We Wish You a Merry Christmas', f'next song: {p.inner_text("#nyNow")}')
            p.click('#nyNext'); p.click('#nyNext'); p.wait_for_timeout(300); ex(p.evaluate('KQNY.state()')['song'] == 'Jingle Bells', 'three songs in a circle')
            p.click('#nyMusic'); p.wait_for_timeout(300); ex(not p.evaluate('KQNY.state()')['music'] and not p.is_visible('#nyNext') and p.inner_text('#nyNow') == '', 'music should stop')
            p.click('#nySnow'); p.wait_for_timeout(200); ex(not p.evaluate('KQNY.state()')['snow'] and p.evaluate("localStorage.getItem('kq-ny-snow')") == '0', 'snow off')
            p.click('#nyMusic'); p.reload(); p.wait_for_timeout(800)
            ex(not p.evaluate('KQNY.state()')['snow'] and not p.evaluate('KQNY.state()')['music'], 'after reload: snow stays off, music waits for a tap')
            p.mouse.click(600, 700); p.wait_for_timeout(600); ex(p.evaluate('KQNY.state()')['music'], 'music should start at the first tap when chosen before')
        ex(not errs, f'{name}: js errors {errs}')
        ctx.close()

    # another page: lighter snow and the round switch
    ctx = ctx_for(br, viewport={'width': 1280, 'height': 800}); p = ctx.new_page(); errs = []
    p.on('pageerror', lambda e: errs.append(str(e)))
    p.clock.install(time='2026-12-20T07:00:00Z'); p.goto(B + 'en/about/'); p.wait_for_timeout(900)
    st = p.evaluate('KQSNOW.state()'); ex(st['snow'] and not st['home'] and 20 <= st['flakes'] <= 55, f'other page: light snow {st}')
    ex(p.is_visible('.ny-tg') and p.get_attribute('.ny-tg', 'aria-pressed') == 'true' and p.query_selector('#ny') is None, 'other page: round switch, no card')
    p.screenshot(path=f'{OUT}/ny-other-page.png')
    p.click('.ny-tg'); p.wait_for_timeout(200)
    ex(not p.evaluate('KQSNOW.state()')['snow'] and p.evaluate("localStorage.getItem('kq-ny-snow')") == '0', 'other page: the switch stops the snow and remembers it')
    p.goto(B + 'en/'); p.wait_for_timeout(700); ex(p.get_attribute('#nySnow', 'aria-pressed') == 'false' and not p.evaluate('KQNY.state()')['snow'], 'the same switch on the home page')
    ex(not errs, f'other page: js errors {errs}'); ctx.close()

    # without the database part: no wish button, everything else works
    ctx = ctx_for(br, wishes=False, viewport={'width': 1280, 'height': 800}); p = ctx.new_page()
    p.clock.install(time='2026-12-20T07:00:00Z'); p.goto(B); p.wait_for_timeout(900)
    ex(p.is_visible('#ny') and not p.is_visible('#nyWishB'), 'no database part: the wish button stays hidden'); ctx.close()

    # the countdown reaches zero: fireworks and the greeting
    ctx = ctx_for(br, viewport={'width': 1280, 'height': 800}); p = ctx.new_page()
    p.clock.install(time='2026-12-31T18:59:56Z'); p.goto(B + 'en/'); p.wait_for_timeout(800)
    ex(p.inner_text('#nyH') == 'Until New Year 2027' and p.query_selector('.hbd-cv') is None, f'23:59:56: {p.inner_text("#nyH")}')
    p.wait_for_timeout(5200)
    ex(p.inner_text('#nyH') == 'Happy New Year 2027!' and not p.is_visible('.ny-cd') and p.is_visible('#nyFire') and p.query_selector('.hbd-cv') is not None, f'midnight: {p.inner_text("#nyH")}')
    p.wait_for_timeout(1500); p.screenshot(path=f'{OUT}/ny-midnight.png'); ctx.close()
    # 1 January: greeting, fireworks once per visit, the button
    ctx = ctx_for(br, viewport={'width': 1280, 'height': 800}); p = ctx.new_page()
    p.clock.install(time='2027-01-01T06:00:00Z'); p.goto(B + 'en/'); p.wait_for_timeout(1600); t = p.inner_text('#nyH')
    ex(t == 'Happy New Year 2027!' and not p.is_visible('.ny-cd') and p.query_selector('.hbd-cv') is not None and p.is_visible('#nyFire'), f'1 January: {t}')
    p.reload(); p.wait_for_timeout(1600); ex(p.query_selector('.hbd-cv') is None, '1 January: fireworks only once per visit'); ctx.close()
    # February: nothing at all; ?ny=1 shows it
    ctx = ctx_for(br, viewport={'width': 1280, 'height': 800}); p = ctx.new_page()
    p.clock.install(time='2027-02-03T10:00:00Z'); p.goto(B); p.wait_for_timeout(600)
    ex(p.query_selector('#ny') is None and p.query_selector('.ny-cv') is None, 'February: card should be gone')
    p.goto(B + 'en/about/'); p.wait_for_timeout(500); ex(p.query_selector('.ny-tg') is None and p.query_selector('.ny-cv') is None and not p.evaluate('KQSNOW.state()')['on'], 'February: no snow on other pages')
    p.goto(B + '?ny=1'); p.wait_for_timeout(600); ex(p.is_visible('#ny') and not p.is_visible('.ny-cd'), '?ny=1 preview')
    ctx.close()
    # reduced motion
    ctx = ctx_for(br, viewport={'width': 1280, 'height': 800}, reduced_motion='reduce'); p = ctx.new_page()
    p.clock.install(time='2026-12-20T07:00:00Z'); p.goto(B); p.wait_for_timeout(600)
    ex(not p.evaluate('KQNY.state()')['snow'] and p.get_attribute('#nySnow', 'aria-pressed') == 'false', 'reduced motion: snow off by default'); ctx.close()
    br.close()
print('\n'.join(bad) or 'OK: New Year checks passed'); sys.exit(1 if bad else 0)
