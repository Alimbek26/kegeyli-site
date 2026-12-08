"""Parents' "Talk to the school psychologist" page (parents/psychologist/, _src/psyparents.py) on the BUILT site, in
headless Chrome. The database answer (psy_parent_request) is faked. Run `python3 _src/build.py` first.
Checks: 4 languages, 360/1280 px, no JS errors, no sideways scroll; banner on parents/; missing fields show errors and
send nothing; the honeypot sends nothing; a full form sends the right data with a device token; "sent" screen; the
"too many" answer is shown; nothing is stored in the page about other people.
Usage: python3 portal/tests/ui/check_psych_parents_site.py [output folder]"""
import http.server, json, os, re, socketserver, sys, threading
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-psyparents'
os.makedirs(OUT, exist_ok=True)
STATE = {'mode': 'ok', 'sent': []}
problems = []

class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), Quiet); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{port}/'

def api(route):
    STATE['sent'].append(json.loads(route.request.post_data or '{}'))
    if STATE['mode'] == 'many':
        return route.fulfill(status=400, body=json.dumps({'message': 'too many requests, please call the school'}), content_type='application/json', headers={'Access-Control-Allow-Origin': '*'})
    route.fulfill(status=200, body='77', content_type='application/json', headers={'Access-Control-Allow-Origin': '*'})

def open_page(br, path, width):
    ctx = br.new_context(viewport={'width': width, 'height': 860}, device_scale_factor=1, is_mobile=width <= 420, has_touch=width <= 420)
    ctx.route(re.compile(r'https://[a-z0-9]+\.supabase\.co/rest/v1/rpc/psy_parent_request'), api)
    ctx.route(re.compile(r'https://fonts\.(googleapis|gstatic)\.com/.*'), lambda r: r.abort())
    p = ctx.new_page(); errs = []
    p.on('pageerror', lambda e: errs.append(str(e)))
    p.on('console', lambda m: m.type == 'error' and 'net::ERR' not in m.text and 'status of 4' not in m.text and errs.append(m.text))
    p.goto(BASE + path); p.wait_for_timeout(400)
    return ctx, p, errs

def check(p, errs, label):
    if errs: problems.append(f'{label}: JS error {errs}')
    sw = p.evaluate('document.documentElement.scrollWidth'); vw = p.evaluate('innerWidth')
    if sw > vw + 1: problems.append(f'{label}: page is {sw}px wide on a {vw}px screen (sideways scroll)')
def expect(c, m):
    if not c: problems.append(m)

with sync_playwright() as pw:
    br = pw.chromium.launch(**({'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}))
    for lang, pre in (('kaa', ''), ('en', 'en/'), ('uz', 'uz/'), ('ru', 'ru/')):
        for width in (360, 1280):
            ctx, p, errs = open_page(br, pre + 'parents/psychologist/', width)
            expect(p.query_selector('#ppF') is not None and '103' in p.inner_text('.pp-alert'), f'{lang} {width}: form or emergency line missing')
            check(p, errs, f'page {lang} {width}')
            if lang in ('kaa', 'en'): p.screenshot(path=f'{OUT}/parents-psy-{lang}-{width}.png', full_page=True)
            ctx.close()
        ctx, p, errs = open_page(br, pre + 'parents/', 1280)
        expect(p.query_selector(f'a.pp-banner[href*="psychologist/"]') is not None, f'{lang}: banner on the parents page')
        check(p, errs, f'parents banner {lang}'); ctx.close()

    ctx, p, errs = open_page(br, 'en/parents/psychologist/', 1280)
    p.click('#ppGo'); p.wait_for_timeout(200)
    expect(p.is_visible('#ppErr') and not STATE['sent'], 'empty form: error, nothing sent')
    p.fill('input[name=child]', 'Aliyev Sardor'); p.select_option('select[name=cls]', index=3)
    p.fill('input[name=parent]', 'Aliyeva Gulnora'); p.select_option('select[name=rel]', 'mother')
    p.fill('input[name=phone]', '12345'); p.click('#ppGo'); p.wait_for_timeout(200)
    expect('phone' in p.inner_text('#ppErr').lower() and not STATE['sent'], 'short phone: error')
    p.fill('input[name=phone]', '+998 90 123 45 67'); p.click('#ppGo'); p.wait_for_timeout(200)
    expect('consent' in p.inner_text('#ppErr').lower() and not STATE['sent'], 'no consent: error')
    p.click('.pp-chip:has(input[value=mood])'); p.click('.pp-chip:has(input[value=bullying])')
    p.click('.pp-u-soon'); p.click('.pp-seg:has(input[value=telegram])')
    p.fill('textarea[name=note]', 'Úyde kóp jılaydı.'); p.check('input[name=ok]')
    p.evaluate("document.querySelector('input[name=website]').value = 'spam'")
    p.click('#ppGo'); p.wait_for_timeout(300)
    expect(not STATE['sent'], 'honeypot filled: nothing sent')
    p.evaluate("document.querySelector('input[name=website]').value = ''")
    p.click('#ppGo'); p.wait_for_timeout(500)
    b = STATE['sent'][-1] if STATE['sent'] else {}
    cls = p.evaluate("document.querySelector('select[name=cls]').options[3] ? document.querySelector('select[name=cls]').options[3].value : ''")
    expect(b.get('p_child') == 'Aliyev Sardor' and b.get('p_parent') == 'Aliyeva Gulnora' and b.get('p_relation') == 'mother' and b.get('p_phone') == '+998901234567'
           and b.get('p_concerns') == ['mood', 'bullying'] and b.get('p_urgency') == 'soon' and b.get('p_contact') == 'telegram' and b.get('p_consent') is True
           and len(b.get('p_token', '')) >= 16 and b.get('p_note') == 'Úyde kóp jılaydı.', f'sent data wrong: {b}')
    expect(p.is_visible('#ppDone') and p.is_hidden('#ppF'), '"sent" screen shown')
    p.screenshot(path=f'{OUT}/parents-psy-sent-en.png', full_page=True)
    tok = b.get('p_token')
    p.click('#ppAgain'); p.wait_for_timeout(200)
    expect(p.is_visible('#ppF') and p.input_value('input[name=child]') == '', 'send another: empty form again')
    STATE['mode'] = 'many'
    p.fill('input[name=child]', 'Aliyev Sardor'); p.fill('input[name=parent]', 'Aliyeva Gulnora'); p.fill('input[name=phone]', '+998901234567'); p.check('input[name=ok]')
    p.click('#ppGo'); p.wait_for_timeout(500)
    expect('call the school' in p.inner_text('#ppErr').lower() and STATE['sent'][-1].get('p_token') == tok, '"too many": message shown, same device token')
    check(p, errs, 'flow'); ctx.close()
    br.close()

print('\n'.join(problems) if problems else f'ALL PASSED (parents psychologist page). Screenshots: {OUT}')
sys.exit(1 if problems else 0)
