"""Download buttons for certificates on the achievements pages (_src/certdl.py) on the BUILT site, in headless Chrome.
Supabase is faked; the certificates are made from the cards found on the page itself, so no names are written here.
Run `python3 _src/build.py` first (without the portal: KQ_CERT_FILE=<saved answer of cert_public()>).
Usage: python3 portal/tests/ui/check_certdl_site.py [output folder]"""
import http.server, json, os, socketserver, sys, threading, time
from playwright.sync_api import sync_playwright

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-certdl'
os.makedirs(OUT, exist_ok=True)
class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), Quiet)
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{srv.server_address[1]}/'
problems, asked = [], []
def check(ok, what):
    print('ok  ' if ok else 'BAD ', what)
    if not ok: problems.append(what)
SLOTS = "[...document.querySelectorAll('.cdl[data-cn]')].map(e=>[e.dataset.cn,e.dataset.cs,e.dataset.cd])"

def run(b, path, who, w=1200, shot=None, search=None):
    """who: None = signed out, 'staff' = reads all, 'one' = reads the first certificate, 'zero' = reads none"""
    c = b.new_context(viewport={'width': w, 'height': 900}, service_workers='block'); state = {'rows': []}; asked.clear()
    def api(route):
        u = route.request.url
        if '/student_exam_certificates' in u:
            return route.fulfill(json=state['rows'])
        if '/functions/v1/files' in u:
            asked.append(json.loads(route.request.post_data)); return route.fulfill(status=403, json={'error': 'forbidden'})
        return route.fulfill(status=404, json={})
    c.route('**/*', lambda r: r.continue_() if r.request.url.startswith(BASE) else api(r) if 'supabase.co' in r.request.url else r.abort())
    p = c.new_page(); errs = []; p.on('pageerror', lambda e: errs.append(str(e)))
    def find():
        if search: p.fill('#csr-q', search); p.wait_for_timeout(150)
    p.goto(BASE + path, wait_until='domcontentloaded'); find()
    slots = p.evaluate(SLOTS)
    if who:
        state['rows'] = [dict(id=k + 1, subject=s, valid_from=d or None, file_key='x' if k != 1 else None, file_id=None, students={'full_name': n})
                         for k, (n, s, d) in enumerate(slots)][:{'staff': None, 'one': 1, 'zero': 0}[who]]
        p.evaluate("t=>localStorage.setItem('sb-giktgjvhfsijthmogjna-auth-token',JSON.stringify(t))",
                   {'access_token': 'a.b.c', 'refresh_token': 'r', 'expires_at': int(time.time()) + 3600})
        p.reload(wait_until='domcontentloaded'); p.wait_for_timeout(300); find()
    n = p.locator('.cdl .scert-dl').count(); want = {None: 0, 'zero': 0, 'one': 1, 'staff': len(slots) - (len(slots) > 1)}[who]
    check(slots and n == want, f'{path} {who} {w}px: {n} buttons on {len(slots)} cards (expected {want})')
    check(p.locator('#cdl.ok').count() == (1 if n else 0), f'{path} {who}: the line about sign-in')
    if n:
        s = p.locator('.cdl .scert-dl').first; op = p.evaluate("document.querySelectorAll('details[open]').length")
        s.click(); p.wait_for_timeout(150)
        check(len(asked) == 1 and asked[0]['cert_id'] == 1 and asked[0]['action'] == 'cert-download', f'{path} {who}: the right file is asked for')
        check(p.locator('.actoast').count() == 1, f'{path} {who}: a refused download is told')
        check(p.evaluate("document.querySelectorAll('details[open]').length") == op and p.url.split('#')[0] == BASE + path, f'{path} {who}: the press does nothing else')
    check(p.evaluate('document.documentElement.scrollWidth<=innerWidth+1'), f'{path} {w}px: no sideways scroll')
    check(not errs, f'{path}: no script errors {errs[:2]}')
    if shot:
        p.locator('.cdl .scert-dl').first.scroll_into_view_if_needed(); p.wait_for_timeout(4000 if n else 0); p.screenshot(path=f'{OUT}/{shot}.png')
    c.close()

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=os.environ.get('CHROME'))
    S = 'matem'
    for path, q in (('achievements/national/', None), ('achievements/sat/', None), ('achievements/ielts/', None), ('achievements/', S), ('achievements/certificates/', S)):
        run(b, path, 'staff', search=q, shot='staff-' + path.strip('/').replace('/', '-'))
        run(b, path, None, search=q)
    run(b, 'achievements/national/', 'one'); run(b, 'achievements/national/', 'zero')
    run(b, 'en/achievements/sat/', 'staff', 360, 'phone-sat'); run(b, 'ru/achievements/', 'staff', 360, 'phone-hub', S)
    run(b, 'uz/achievements/national/', 'staff', 360, 'phone-national')
    b.close()
print('\nproblems:', problems or 'none'); sys.exit(bool(problems))
