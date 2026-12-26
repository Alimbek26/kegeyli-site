"""verify/profile/: what a university sees after scanning the QR code of a School Profile. Needs a build (python3 _src/build.py).
Usage: CHROME=/usr/bin/google-chrome python3 portal/tests/ui/check_profile_verify_site.py [folder]"""
import http.server, json, os, re, socketserver, sys, threading
from playwright.sync_api import sync_playwright
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')); OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-pfv'; os.makedirs(OUT, exist_ok=True); problems = []
def need(ok, what):
    print(('PASS ' if ok else 'FAIL ') + what)
    if not ok: problems.append(what)
class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), Quiet); port = srv.server_address[1]; threading.Thread(target=srv.serve_forever, daemon=True).start()
P = dict(year='2026–2027', date='2026-12-27', counselor='Counsellor Example', students=385, classes=17, senior=38, sat_n=7, sat_med=1270, ielts_n=16, ielts_med=6)
ANS = {'K7QM2XPA94HT': dict(ok=True, status='valid', profile=P), 'K7QM2XPA94HU': dict(ok=True, status='valid', profile={**P, 'newer': '2027-01-15'})}
def answer(r):
    q = json.loads(r.request.post_data or '{}'); r.fulfill(json=ANS.get(q.get('p_code'), dict(ok=True, status='notfound')) if r.request.url.endswith('spr_verify') else dict(ok=True, status='notfound'), headers={'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': '*'})
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path=os.environ.get('CHROME') or None)
    def go(path, w=390):
        c = br.new_context(viewport=dict(width=w, height=900), service_workers='block'); c.route(re.compile(r'https://.*'), lambda r: r.abort()); c.route(re.compile(r'.*/rest/v1/rpc/.*'), answer)
        p = c.new_page(); p.errs = []; p.on('pageerror', lambda e: p.errs.append(str(e))); p.goto(f'http://127.0.0.1:{port}/{path}'); p.wait_for_timeout(1500); return p
    p = go('en/verify/profile/?c=K7QM2XPA94HT'); tx = p.inner_text('#pf-res'); need('issued by the school' in tx and '385' in tx and '7 students, median 1270' in tx and 'median 6.0' in tx and '27.12.2026' in tx and 'newer' not in tx, 'genuine: date and figures'); need(p.evaluate('document.documentElement.scrollWidth <= innerWidth') and not p.errs, f'phone, no errors {p.errs[:1]}'); p.screenshot(path=f'{OUT}/phone.png')
    need('newer version, dated 15.01.2027' in go('en/verify/profile/?c=K7QM2XPA94HU').inner_text('#pf-res'), 'an old one says there is a newer'); need('no profile with this code' in go('en/verify/profile/?c=AAAABBBBCCCC').inner_text('#pf-res'), 'unknown code'); need('lv-warn' in go('en/verify/profile/?c=12').inner_html('#pf-res'), 'wrong code')
    for l in ('', 'uz/', 'ru/'): p = go(l + 'verify/profile/?c=K7QM2XPA94HT'); tx = p.inner_text('#pf-res'); need('385' in tx and not re.search(r'undefined|\{\w\}|NaN', tx) and not p.errs, 'language ' + (l or 'kaa'))
    p = go('en/verify/'); p.fill('#vh-c', 'K7QM-2XPA-94HT'); p.click('#vh-f button'); p.wait_for_url(re.compile('verify/profile/'), timeout=8000); need(True, 'the box for all documents finds it'); p = go('en/verify/profile/?c=K7QM2XPA94HT', 1200); p.screenshot(path=f'{OUT}/wide.png'); br.close()
print('\n' + ('ALL GOOD' if not problems else f'{len(problems)} problem(s)')); sys.exit(bool(problems))
