"""Parents' absence form on the website (absence/, _src/absence.py) in headless Chrome with a pretend database.
Needs a build first (python3 _src/build.py). Checks: a request is sent to abs_report and its status link works, the
form is its own installable app (manifest of each language, icons, install card with and without the browser's own
prompt, the card stays closed, the link at the bottom brings it back), no JS errors, 360 px.
MAKE_APP_SHOTS=1 also renews the manifest pictures files/absence-app/shot-*.jpg (invented names).
Usage: python3 portal/tests/ui/check_absence_site.py [output folder]"""
import http.server, json, os, re, socketserver, sys, threading
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-absence'
os.makedirs(OUT, exist_ok=True)
problems = []
def expect(c, m):
    if not c: problems.append(m)
if not os.path.exists(os.path.join(ROOT, 'en', 'absence', 'index.html')):
    print('Build the site first: python3 _src/build.py'); sys.exit(1)

class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), Quiet); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{port}/'
calls = []
def rpc(route):
    r = route.request
    if r.method == 'OPTIONS': return route.fulfill(status=200, headers={'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': '*'})
    calls.append((r.url.split('/rpc/')[1], json.loads(r.post_data)))
    out = {'ok': True, 'ref': 'AB-2612-0020', 'key': 'TESTKEY2', 'days': 1} if 'abs_report' in r.url else {'ok': True, 'found': True, 'req': {
        'ref': 'AB-2612-0020', 'cls': '7-A', 'student': 'Sınaqov Bekzat', 'type': 'late', 'from': '2026-12-15', 'to': '2026-12-15', 'days': 1, 'time': '10:30',
        'status': 'Approved', 'decidedAt': '2026-12-15 10:00', 'comment': 'Jaqsı', 'submitted': '2026-12-15 09:00'}}
    route.fulfill(status=200, body=json.dumps(out), content_type='application/json', headers={'Access-Control-Allow-Origin': '*'})
def ctx_new(br, w=360, h=800, dsf=1):
    ctx = br.new_context(viewport={'width': w, 'height': h}, device_scale_factor=dsf, is_mobile=w <= 420, has_touch=w <= 420)
    ctx.route(re.compile(r'https://[a-z0-9]+\.supabase\.co/.*'), lambda r: rpc(r) if '/rpc/abs_' in r.request.url else r.fulfill(status=200, body='[]', content_type='application/json', headers={'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': '*'}))
    ctx.route(re.compile(r'https://(fonts\.|counter\.|mc\.|www\.google|accounts\.)[^/]*/.*'), lambda r: r.abort())
    p = ctx.new_page(); errs = []
    p.on('pageerror', lambda e: errs.append(str(e)))
    return ctx, p, errs
FAKE_PROMPT = """() => { const e = new Event('beforeinstallprompt'); e.prompt = () => { window.__asked = 1; return Promise.resolve(); }; e.userChoice = Promise.resolve({outcome: 'accepted'}); window.dispatchEvent(e); }"""

with sync_playwright() as pw:
    br = pw.chromium.launch(**({'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}))
    # each language is its own app that opens the form of that language
    for lp, lang, name in (('', 'kaa', 'Kelmew arzası'), ('en/', 'en', 'Absence request'), ('uz/', 'uz', 'Kelmaslik arizasi'), ('ru/', 'ru', 'Заявка об отсутствии')):
        man = json.load(open(os.path.join(ROOT, lp, 'absence', 'app.webmanifest'), encoding='utf-8'))
        expect(man['id'] == '/' + lp + 'absence/' and man['short_name'] == name and man['scope'] == './' and man['display'] == 'standalone', f'{lang}: manifest id / name / scope')
        for f in [i['src'] for i in man['icons']] + [x['src'] for x in man['screenshots']]:
            expect(os.path.exists(os.path.join(ROOT, f.lstrip('/'))) or ('shot-' in f and os.environ.get('MAKE_APP_SHOTS')), f'{lang}: manifest file missing {f}')
        html = open(os.path.join(ROOT, lp, 'absence', 'index.html'), encoding='utf-8').read()
        expect('<link rel="manifest" href="app.webmanifest">' in html and 'manifest.webmanifest"' not in html.replace('app.webmanifest"', ''), f'{lang}: the form page must link only its own manifest')
    home = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    expect('manifest.webmanifest"' in home and 'app.webmanifest' not in home, 'other pages keep the site app')

    # install card: steps without the browser's prompt, one tap with it
    ctx, p, errs = ctx_new(br)
    p.goto(BASE + 'en/absence/'); p.wait_for_timeout(800)
    expect(p.is_visible('#ab-app') and not p.is_visible('#ab-applink'), 'install card should show on the first visit')
    p.click('#ab-app-go'); p.wait_for_timeout(200)
    expect(p.is_visible('.ab-app-s') and 'Open the browser menu' in p.inner_text('#ab-app'), 'without a browser prompt the card shows the steps')
    p.screenshot(path=f'{OUT}/card-steps-en-360.png')
    p.evaluate(FAKE_PROMPT); p.wait_for_timeout(200)
    expect(not p.is_visible('.ab-app-s'), 'with a browser prompt the steps are not needed')
    p.click('#ab-app-go'); p.wait_for_timeout(400)
    expect(p.evaluate('window.__asked') == 1 and not p.is_visible('#ab-app') and not p.is_visible('#ab-applink'), 'install: prompt started, card and link gone afterwards')
    sw = p.evaluate('document.documentElement.scrollWidth'); expect(sw <= 361, f'page is {sw}px wide on a 360px screen')
    expect(not errs, f'JS errors: {errs}'); ctx.close()
    ctx, p, errs = ctx_new(br)
    p.goto(BASE + 'absence/'); p.wait_for_timeout(800)
    p.click('#ab-app-x'); p.wait_for_timeout(200); p.reload(); p.wait_for_timeout(800)
    expect(not p.is_visible('#ab-app') and p.is_visible('#ab-applink'), 'a closed card stays closed; the link at the bottom shows')
    p.click('#ab-applink'); p.wait_for_timeout(500)
    expect(p.is_visible('#ab-app') and p.is_visible('.ab-app-s'), 'the link brings the card back with the steps')
    p.screenshot(path=f'{OUT}/card-kaa-360.png')
    expect(not errs, f'JS errors: {errs}'); ctx.close()

    # the form still sends a request and the status link works
    ctx, p, errs = ctx_new(br, 1100, 900)
    p.goto(BASE + 'en/absence/'); p.wait_for_timeout(800)
    p.select_option('#ab-cls', index=1); p.wait_for_timeout(200); p.select_option('#ab-st', index=1)
    p.evaluate("document.querySelector('input[type=radio][value=late]').closest('label').click()"); p.wait_for_timeout(200)
    p.fill('#ab-time', '10:30'); p.fill('#ab-reason', 'Shıpakerge baradı'); p.fill('#ab-parent', 'Mısalova Gúlnara'); p.fill('#ab-phone', '+998900000001')
    p.check('#ab-agree'); p.click('#ab-send'); p.wait_for_timeout(800)
    expect('AB-2612-0020' in (p.inner_text('#ab-main') or ''), 'the request number should show after sending')
    expect(calls and calls[0][0] == 'abs_report' and calls[0][1]['p_form']['type'] == 'late', f'abs_report not called as expected: {calls[:1]}')
    p.goto(BASE + 'en/absence/?ref=AB-2612-0020&k=TESTKEY2'); p.wait_for_timeout(800)
    expect('Accepted' in p.inner_text('#ab-status'), 'status link should show the answer')
    expect(not errs, f'JS errors: {errs}'); ctx.close()

    if os.environ.get('MAKE_APP_SHOTS'):
        from PIL import Image
        for name, w, h, dsf in (('shot-phone-1', 390, 844, 2), ('shot-wide', 1280, 800, 1)):
            ctx, p, errs = ctx_new(br, w, h, dsf)
            p.add_init_script("localStorage.setItem('ab_app_hide', '\"1\"'); localStorage.setItem('kq-ny-snow', '0');")
            p.goto(BASE + 'absence/#ab-f'); p.wait_for_timeout(900)
            p.evaluate("document.getElementById('ab-f').scrollIntoView({block: 'start'}); window.scrollBy(0, -70)"); p.wait_for_timeout(300)
            p.screenshot(path=f'{OUT}/{name}.png'); Image.open(f'{OUT}/{name}.png').convert('RGB').save(os.path.join(ROOT, 'files', 'absence-app', name + '.jpg'), quality=78, optimize=True)
            ctx.close()
    br.close()

print('\n'.join(problems) if problems else 'Absence form: all checks passed')
print('Screenshots:', OUT)
sys.exit(1 if problems else 0)
