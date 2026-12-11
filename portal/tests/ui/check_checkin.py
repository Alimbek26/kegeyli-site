"""Teacher check-in page (portal/checkin.html) in headless Chrome, with a pretend bot behind it and an invented
teacher (the repository is public). Checks: connecting the phone with a code (wrong code, right code), "Arrived"
too far from the school and at the school, leaving early (asks first), a phone that was switched off by a new
pairing, location not allowed, the poster with the QR code, 4 languages, 360 px wide, no JS errors.
Usage: python3 portal/tests/ui/check_checkin.py"""
import http.server, json, os, socketserver, sys, threading
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
SCHOOL = (42.7800, 59.6100)            # invented point
KEY = 'ab' * 32
BOT = {'paired': None, 'arrive': None, 'leave': None, 'log': [], 'revoked': False}
FAILS = []


def ok(cond, what):
    print(('  ok   ' if cond else '  FAIL ') + what)
    if not cond:
        FAILS.append(what)


def state():
    return {'name': 'Testova A.', 'day': '11.12.2026', 'now': '09:05', 'from': '09:00', 'to': '23:59',
            'arrive': BOT['arrive'], 'atWork': bool(BOT['arrive'] and not BOT['leave']), 'leave': BOT['leave']}


def bot(d):
    """The same answers the Apps Script gives (webHandle_)."""
    BOT['log'].append(d)
    if not d.get('dev'):
        return {'ok': False, 'err': 'key'}
    if d.get('a') == 'pair':
        if d.get('code') != '123456':
            return {'ok': False, 'err': 'code'}
        BOT['paired'] = d['dev']
        return dict(ok=True, k=KEY, **state())
    if d.get('k') != KEY or d.get('dev') != BOT['paired'] or BOT['revoked']:
        return {'ok': False, 'err': 'key'}
    if d.get('a') in ('arrive', 'leave'):
        if abs(d['lat'] - SCHOOL[0]) > 0.001:
            return {'ok': False, 'err': 'far', 'dist': 1840, 'radius': 150}
        BOT['arrive' if d['a'] == 'arrive' else 'leave'] = '09:05' if d['a'] == 'arrive' else '09:40'
        return dict(ok=True, done=d['a'], time=BOT[d['a']], **state())
    return dict(ok=True, **state())


class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=ROOT, **k)

    def log_message(self, *a):
        pass


def main():
    srv = socketserver.TCPServer(('127.0.0.1', 0), Quiet)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f'http://127.0.0.1:{srv.server_address[1]}/portal/checkin.html'
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path=os.environ.get('CHROME') or None, args=['--no-sandbox'])

        def new(geo=SCHOOL, allow=True):
            ctx = br.new_context(viewport={'width': 360, 'height': 740},
                                 geolocation={'latitude': geo[0], 'longitude': geo[1], 'accuracy': 12},
                                 permissions=['geolocation'] if allow else [])
            pg = ctx.new_page()
            errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'favicon' not in m.text and 'logo' not in m.text else None)
            pg.route('https://script.google.com/**', lambda r: r.fulfill(
                status=200, content_type='application/json', headers={'Access-Control-Allow-Origin': '*'},
                body=json.dumps(bot(json.loads(r.request.post_data or '{}')))))
            return ctx, pg, errs

        print('1) connecting the phone')
        ctx, pg, errs = new()
        pg.goto(base)
        pg.wait_for_selector('#wciCode')
        ok('Telefonıńızdı qosıń' in pg.content(), 'asks for the code when the phone is not connected (Karakalpak by default)')
        pg.fill('#wciCode', '99x99 99'); ok(pg.input_value('#wciCode') == '999999', 'the code box keeps digits only')
        pg.click('#wciPair button'); pg.wait_for_selector('.wci-msg.bad')
        ok('Kod nadurıs' in pg.inner_text('.wci-msg.bad'), 'a wrong code is refused with a clear message')
        pg.fill('#wciCode', '123456'); pg.click('#wciPair button'); pg.wait_for_selector('#wciIn')
        ok('Testova A.' in pg.inner_text('.wci-name'), 'the right code shows the teacher\'s name')
        ok(pg.evaluate("localStorage.getItem('kq-wci-k')") == KEY, 'the key is kept on the phone')
        ok(KEY not in pg.url and '123456' not in pg.url, 'neither the code nor the key is put in the address')
        ok(pg.is_enabled('#wciIn') and not pg.is_enabled('#wciOut'), 'before arriving only "Keldim" can be pressed')

        print('2) arriving and leaving at the school')
        pg.click('#wciIn'); pg.wait_for_selector('.wci-msg.ok')
        ok('09:05' in pg.inner_text('.wci-msg.ok'), '"Keldim" is recorded and the time is shown')
        sent = [d for d in BOT['log'] if d.get('a') == 'arrive'][-1]
        ok(abs(sent['lat'] - SCHOOL[0]) < 1e-6 and sent.get('acc') == 12, 'the location and its accuracy are sent to the bot')
        ok(not pg.is_enabled('#wciIn') and pg.is_enabled('#wciOut'), 'after arriving only "Kettim" can be pressed')
        pg.click('#wciOut'); pg.wait_for_selector('#wciYes')
        ok(not [d for d in BOT['log'] if d.get('a') == 'leave'], 'leaving before the lessons end asks first, nothing is sent yet')
        pg.click('#wciNo'); pg.wait_for_selector('#wciOut'); pg.click('#wciOut'); pg.click('#wciYes'); pg.wait_for_selector('.wci-msg.ok')
        ok('09:40' in pg.inner_text('.wci-msg.ok'), '"Kettim" is recorded after confirming')
        w = pg.evaluate('[document.documentElement.scrollWidth, window.innerWidth]')
        ok(w[0] <= w[1], 'no sideways scroll at 360 px')

        print('3) languages')
        for lg, word in (('uz', 'Dars vaqti'), ('en', 'Lesson hours'), ('ru', 'Время уроков'), ('kaa', 'Sabaq waqtı')):
            pg.click(f'button[data-lang="{lg}"]')
            txt = pg.inner_text('#wciApp')
            ok(word in txt and 'e_' not in txt and '{' not in txt, f'{lg}: translated, no raw keys')
        pg.reload(); pg.wait_for_selector('.wci-name')
        ok('Testova A.' in pg.inner_text('.wci-name'), 'after a reload the phone is still connected')

        print('4) a phone that was switched off')
        BOT['revoked'] = True
        pg.reload(); pg.wait_for_selector('#wciCode')
        ok('endi qosılmaǵan' in pg.inner_text('.wci-msg.bad') and pg.evaluate("localStorage.getItem('kq-wci-k')") is None,
           'an old phone goes back to the code screen and forgets its key')
        ok(not errs, 'no JS errors so far' + (': ' + '; '.join(errs[:3]) if errs else ''))
        ctx.close()

        print('5) far from the school')
        BOT.update(revoked=False, arrive=None, leave=None)
        ctx, pg, errs = new(geo=(41.3, 69.25))
        pg.goto(base); pg.fill('#wciCode', '123456'); pg.click('#wciPair button'); pg.wait_for_selector('#wciIn')
        pg.click('#wciIn'); pg.wait_for_selector('.wci-msg.bad')
        ok('1840' in pg.inner_text('.wci-msg.bad') and '150' in pg.inner_text('.wci-msg.bad'), 'too far: the distance and the allowed radius are shown')
        ok(pg.is_enabled('#wciIn'), 'the button can be pressed again')
        ok(not errs, 'no JS errors' + (': ' + '; '.join(errs[:3]) if errs else ''))
        ctx.close()

        print('6) location not allowed')
        ctx, pg, errs = new(allow=False)
        pg.goto(base); pg.fill('#wciCode', '123456'); pg.click('#wciPair button'); pg.wait_for_selector('#wciIn')
        n = len(BOT['log'])
        pg.click('#wciIn'); pg.wait_for_selector('.wci-msg.bad')
        ok('ruxsat berilmegen' in pg.inner_text('.wci-msg.bad'), 'says that the browser may not see the location')
        ok(not [d for d in BOT['log'][n:] if d.get('a') == 'arrive'], 'nothing is sent without a location')
        ctx.close()

        print('7) poster')
        ctx, pg, errs = new()
        n = len(BOT['log'])
        pg.goto(base + '?poster=1'); pg.wait_for_selector('.wci-qr svg')
        ok(pg.locator('.wci-qr svg rect, .wci-qr svg path').count() > 0, 'the QR code is drawn')
        ok('kegeyliqm.uz/portal/checkin.html' in pg.inner_text('.wci-poster'), 'the address is printed under it')
        ok(len(BOT['log']) == n, 'the poster does not talk to the bot')
        ok(not errs, 'no JS errors' + (': ' + '; '.join(errs[:3]) if errs else ''))
        ctx.close()
        br.close()
    srv.shutdown()
    print('\n' + ('ALL OK' if not FAILS else f'{len(FAILS)} FAILED: ' + '; '.join(FAILS)))
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
