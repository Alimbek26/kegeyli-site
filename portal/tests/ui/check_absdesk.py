"""Absence requests desk (portal/absence-desk.html, sql/82) in headless Chrome with fake-supabase.js and invented people.
Checks: the page is built as a portal page, inbox (filters, search, accept / not accept with a reason, doctor's note),
by day, statistics, settings (class teachers table for the admin only), install as an app (manifest, card, sheet),
4 languages, 360/1280 px, no JS errors. MAKE_APP_SHOTS=1 also renews the manifest pictures portal/app/abs-shot-*.jpg.
Usage: python3 portal/tests/ui/check_absdesk.py [output folder]"""
import http.server, json, os, re, socketserver, sys, threading
from datetime import date, timedelta
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-absdesk'
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, os.path.join(ROOT, '_src'))
import absdesk
absdesk.build(ROOT)   # writes portal/absence-desk.html (not kept in git) and the redirect at absence-desk/
FAKE = open(os.path.join(HERE, 'fake-supabase.js'), encoding='utf-8').read()
problems = []
D = lambda n: (date.today() + timedelta(days=n)).isoformat()
def item(ref, cls, student, typ, a, b, days, status, **k):
    x = {'ref': ref, 'submitted': D(-1) + ' 07:40', 'cls': cls, 'student': student, 'parent': 'Mısalova Gúlnara', 'relation': 'Anası', 'phone': '+998900000001',
         'type': typ, 'from': D(a), 'to': D(b), 'days': days, 'time': '', 'reason': 'Mısal ushın jazılǵan sebep', 'status': status, 'decidedBy': '', 'decidedAt': '',
         'comment': '', 'pchat': False, 'source': 'Website', 'hasNote': False}
    x.update(k); return x
ITEMS = [item('AB-2612-0004', '7-A', 'Sınaqov Bekzat', 'sick', 0, 3, 4, 'New', hasNote=True),
         item('AB-2612-0003', '7-A', 'Testova Aygúl', 'late', 0, 0, 1, 'New', time='10:30', source='Telegram'),
         item('AB-2612-0002', '9-B', 'Mısalov Azamat', 'family', -2, -1, 2, 'Approved', decidedBy='Klass Basshısı', decidedAt=D(-2) + ' 08:10', comment='Jaqsı'),
         item('AB-2612-0001', '9-B', 'Mısalov Azamat', 'past', -6, -5, 2, 'Rejected', decidedBy='Admin Mısal', decidedAt=D(-4) + ' 09:00', comment='Anıqlama kerek')]
RPC = r"""
window.__RPCFN = { abs_desk: function (a) {
  var adm = window.__ROLE === 'admin', it = window.__ITEMS.filter(function (x) { return adm || x.cls === '7-A'; });
  if (a.p_action === 'list') return { ok: true, items: it, classes: adm ? null : ['7-A'], me: adm ? 'Admin Mısal' : 'Klass Basshısı', role: adm ? 'admin' : 'teacher', tg: adm };
  if (a.p_action === 'decide') return a.p_req.status === 'Rejected' && !(a.p_req.comment || '').trim() ? { ok: false, error: 'comment' } : { ok: true, ref: a.p_req.ref, status: a.p_req.status };
  if (a.p_action === 'note') return { ok: true, data: 'data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg==' };
  if (a.p_action === 'setup') return adm ? { ok: true, heads: { '7-A': [{ name: 'Klass Basshısı', tg: true }], '9-B': [{ name: 'Ekinshi Basshı', tg: false }] } } : { ok: false, error: 'Only an administrator can do this' };
  return { ok: false, error: 'Unknown action' };
} };"""

class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), Quiet); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{port}/'

def open_page(br, lang, role, width, hash=''):
    ctx = br.new_context(viewport={'width': width, 'height': 860}, device_scale_factor=1, is_mobile=width <= 420, has_touch=width <= 420)
    ctx.add_init_script(f"window.__DATA = {{notifications: []}}; window.__ITEMS = {json.dumps(ITEMS)}; window.__ROLE = '{role}'; localStorage.setItem('portal-lang', '{lang}');" + RPC)
    ctx.route(re.compile(r'https://cdn\.jsdelivr\.net/npm/@supabase/.*'), lambda r: r.fulfill(body=FAKE, content_type='application/javascript'))
    ctx.route(re.compile(r'https://fonts\.(googleapis|gstatic)\.com/.*'), lambda r: r.abort())
    p = ctx.new_page(); errs = []
    p.on('pageerror', lambda e: errs.append(str(e)))
    p.on('console', lambda m: m.type == 'error' and 'net::ERR' not in m.text and errs.append(m.text))
    p.goto(BASE + 'portal/absence-desk.html' + hash); p.wait_for_timeout(600)
    return ctx, p, errs
def check(p, errs, label):
    if errs: problems.append(f'{label}: JS error {errs}')
    sw = p.evaluate('document.documentElement.scrollWidth'); vw = p.evaluate('innerWidth')
    if sw > vw + 1: problems.append(f'{label}: page is {sw}px wide on a {vw}px screen (sideways scroll)')
    raw = sorted(set(re.findall(r'\b(?:t|f|st|ty|tg|cls|k|r)_[a-zA-Z0-9_]+\b|\bab_title\b', p.evaluate('document.body.innerText'))))
    if raw: problems.append(f'{label}: untranslated keys {raw}')
def expect(c, m):
    if not c: problems.append(m)
rpcs = lambda p: p.evaluate('(window.__RPC || []).filter(x => x.name === "abs_desk").map(x => x.a)')

with sync_playwright() as pw:
    br = pw.chromium.launch(**({'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}))
    for lang in ('kaa', 'en', 'uz', 'ru'):
        for width in (360, 1280):
            for role in ('admin', 'teacher'):
                ctx, p, errs = open_page(br, lang, role, width)
                expect('absence-desk.html' in (p.get_attribute('#nav a.active', 'href') or ''), f'{lang} {role}: menu item not active')
                expect(len(p.query_selector_all('.abi')) == 2, f'{lang} {width} {role}: inbox should show the 2 new requests')
                for tab in ('inbox', 'today', 'stats', 'settings'):
                    p.locator(f'[data-tab="{tab}"]:visible').first.click(); p.wait_for_timeout(300)
                    check(p, errs, f'{role} {tab} {lang} {width}')
                    if lang in ('kaa', 'en'): p.screenshot(path=f'{OUT}/{role}-{tab}-{lang}-{width}.png', full_page=True)
                expect((p.query_selector('#clt') is not None) == (role == 'admin'), f'{lang} {role}: class teachers table is for the admin only')
                ctx.close()

    # a class teacher sees only the own class; the admin sees all
    ctx, p, errs = open_page(br, 'en', 'teacher', 1280)
    p.click('[data-f="All"]'); p.wait_for_timeout(200)
    expect(len(p.query_selector_all('.abi')) == 2, 'teacher: All should show 2 requests of 7-A')
    # not accepting needs a reason
    p.click('[data-f="New"]'); p.wait_for_timeout(200)
    p.click('#i-AB-2612-0004 [data-a="no"]'); p.wait_for_timeout(200)
    p.click('dialog .df .btn.bad'); p.wait_for_timeout(300)
    expect(not any(x['p_action'] == 'decide' for x in rpcs(p)), 'not accepting without a reason must not be sent')
    p.fill('#dc', 'Anıqlama kerek'); p.click('dialog .df .btn.bad'); p.wait_for_timeout(400)
    d = [x for x in rpcs(p) if x['p_action'] == 'decide']
    expect(d == [{'p_action': 'decide', 'p_req': {'ref': 'AB-2612-0004', 'status': 'Rejected', 'comment': 'Anıqlama kerek'}}], f'decide not sent as expected: {d}')
    expect(len(p.query_selector_all('.abi')) == 1, 'the answered request should leave the New list')
    # accept with a ready-made reply
    p.click('#i-AB-2612-0003 [data-a="ok"]'); p.wait_for_timeout(200)
    p.click('dialog .chip'); p.click('dialog .df .btn.ok'); p.wait_for_timeout(400)
    expect([x['p_req']['status'] for x in rpcs(p) if x['p_action'] == 'decide'][-1] == 'Approved', 'accept not sent')
    check(p, errs, 'teacher decide'); ctx.close()
    # doctor's note and a link from a notice
    ctx, p, errs = open_page(br, 'kaa', 'admin', 1280, '#AB-2612-0004')
    expect(p.query_selector('#i-AB-2612-0004.hl') is not None, 'a link from a notice should open and mark the request')
    expect(len(p.query_selector_all('.abi')) == 4, 'admin with a link: all 4 requests')
    p.click('#i-AB-2612-0004 [data-a="note"]'); p.wait_for_timeout(400)
    expect(p.query_selector('dialog img') is not None, 'the doctor''s note should open in a dialog')
    p.screenshot(path=f'{OUT}/admin-note.png'); check(p, errs, 'admin note'); ctx.close()
    # installable like an app: manifest, icons, promo card, install sheet (with and without the browser's own prompt)
    man = json.load(open(os.path.join(ROOT, 'portal', 'absence.webmanifest'), encoding='utf-8'))
    expect(man['id'] == '/portal/absence-desk' and man['start_url'].startswith('absence-desk.html') and man['display'] == 'standalone', 'manifest: id / start page / display')
    for f in [i['src'] for i in man['icons']] + [x['src'] for x in man['screenshots']] + ['app/abs-apple-touch-icon.png']:
        expect(os.path.exists(os.path.join(ROOT, 'portal', f)) or (f.startswith('app/abs-shot') and os.environ.get('MAKE_APP_SHOTS')), f'manifest: file missing {f}')
    ctx, p, errs = open_page(br, 'en', 'teacher', 360)
    expect(p.get_attribute('link[rel=manifest]', 'href') == 'absence.webmanifest', 'page: manifest link missing')
    expect(p.is_visible('#aba-promo') and p.is_visible('#aba-btn'), 'install: promo card and header button should show')
    p.click('#aba-go'); p.wait_for_timeout(300)
    expect(p.query_selector('dialog .aba-steps') is not None and 'Copy the link' in p.inner_text('dialog'), 'install sheet without a browser prompt: steps + copy link')
    p.screenshot(path=f'{OUT}/install-steps-en-360.png'); p.keyboard.press('Escape'); p.wait_for_timeout(200)
    p.evaluate("""() => { const e = new Event('beforeinstallprompt'); e.prompt = () => { window.__asked = 1; return Promise.resolve(); }; e.userChoice = Promise.resolve({outcome: 'accepted'}); window.dispatchEvent(e); }""")
    p.click('#aba-btn'); p.wait_for_timeout(300)
    expect(p.query_selector('dialog .aba-steps') is None and 'Install' in p.inner_text('dialog .df'), 'install sheet with a browser prompt: one Install button, no steps')
    p.screenshot(path=f'{OUT}/install-en-360.png')
    p.click('dialog .df .btn'); p.wait_for_timeout(400)
    expect(p.evaluate('window.__asked') == 1, 'install: the browser prompt was not started')
    expect(not p.is_visible('#aba-promo') and not p.is_visible('#aba-btn'), 'install: card and button should go away after installing')
    check(p, errs, 'install'); ctx.close()
    ctx, p, errs = open_page(br, 'kaa', 'teacher', 360)
    p.click('#aba-hide'); p.wait_for_timeout(200); p.reload(); p.wait_for_timeout(600)
    expect(not p.is_visible('#aba-promo') and p.is_visible('#aba-btn'), 'install: a closed card stays closed, the header button stays')
    check(p, errs, 'install hide'); ctx.close()
    if os.environ.get('MAKE_APP_SHOTS'):   # pictures for the install dialog (manifest "screenshots"), invented names
        from PIL import Image
        for name, w, h, dsf, tab in (('abs-shot-phone-1', 390, 844, 2, 'inbox'), ('abs-shot-phone-2', 390, 844, 2, 'today'), ('abs-shot-wide', 1280, 800, 1, 'inbox')):
            ctx = br.new_context(viewport={'width': w, 'height': h}, device_scale_factor=dsf, is_mobile=w <= 420, has_touch=w <= 420)
            ctx.add_init_script(f"window.__DATA = {{notifications: []}}; window.__ITEMS = {json.dumps(ITEMS)}; window.__ROLE = 'admin'; localStorage.setItem('portal-lang', 'kaa'); localStorage.setItem('abd-app-hide', '\"1\"');" + RPC)
            ctx.route(re.compile(r'https://cdn\.jsdelivr\.net/npm/@supabase/.*'), lambda r: r.fulfill(body=FAKE, content_type='application/javascript'))
            p = ctx.new_page(); p.goto(BASE + 'portal/absence-desk.html'); p.wait_for_timeout(900)
            if tab != 'inbox': p.locator(f'[data-tab="{tab}"]:visible').first.click(); p.wait_for_timeout(300)
            else: p.click('[data-f="All"]'); p.wait_for_timeout(200)
            p.screenshot(path=f'{OUT}/{name}.png'); Image.open(f'{OUT}/{name}.png').convert('RGB').save(os.path.join(ROOT, 'portal', 'app', name + '.jpg'), quality=78, optimize=True)
            ctx.close()
    # the old address sends people to the portal page
    old = open(os.path.join(ROOT, 'absence-desk', 'index.html'), encoding='utf-8').read()
    expect('/portal/absence-desk.html' in old, 'old address absence-desk/ should redirect to the portal page')
    br.close()

print('\n'.join(problems) if problems else 'Absence desk: all checks passed')
print('Screenshots:', OUT)
sys.exit(1 if problems else 0)
