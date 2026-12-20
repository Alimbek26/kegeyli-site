"""Two-factor login (portal/mfa.html, mfa.js, config.js mfaGate; sql/153) in headless Chrome with fake-supabase.js and a pretend Supabase MFA.
Checks: an admin is sent to mfa.html while the rule is on (and only then), first time = QR code + key + first code, a wrong code is said in
words, the right code goes back to the page, ?next= accepts only a portal page, a new phone replaces the old one, teachers are never asked.
Usage: CHROME=/usr/bin/google-chrome python3 portal/tests/ui/check_mfa.py [output folder]"""
import http.server, json, os, socketserver, sys, threading
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-mfa'; os.makedirs(OUT, exist_ok=True)
FAKE = open(os.path.join(HERE, 'fake-supabase.js'), encoding='utf-8').read() + r"""
(function () {   // pretend Supabase MFA: window.__MFA = { factors: [...], aal: 'aal1' }; the right code is 123456
  // kept in sessionStorage like a real signed-in session, so the page after the code still knows it
  const M = window.__MFA = JSON.parse(sessionStorage.getItem('__mfa') || 'null') || Object.assign({ factors: [], aal: 'aal1', log: [] }, window.__MFA0 || {});
  const keep = () => sessionStorage.setItem('__mfa', JSON.stringify(M));
  const make = window.supabase.createClient;
  window.supabase.createClient = (...a) => { const c = make(...a); c.auth.mfa = {
    listFactors: async () => ({ data: { all: M.factors, totp: M.factors.filter(f => f.status === 'verified') }, error: null }),
    getAuthenticatorAssuranceLevel: async () => ({ data: { currentLevel: M.aal }, error: null }),
    enroll: async (o) => { const f = { id: 'f' + (M.factors.length + 1), factor_type: 'totp', status: 'unverified', friendly_name: o.friendlyName }; M.factors.push(f); M.log.push('enroll'); keep();
      return { data: { id: f.id, totp: { qr_code: 'data:image/svg+xml;utf8,<svg xmlns="http://www.w3.org/2000/svg" width="10" height="10"/>', secret: 'ABCDEFGHIJKLMNOP' } }, error: null }; },
    challengeAndVerify: async ({ factorId, code }) => { M.log.push('verify:' + factorId + ':' + code); keep(); if (code !== '123456') return { error: { message: 'Invalid TOTP code entered' } };
      M.factors.find(f => f.id === factorId).status = 'verified'; M.aal = 'aal2'; keep(); return { data: {}, error: null }; },
    unenroll: async ({ factorId }) => { M.log.push('unenroll:' + factorId); M.factors = M.factors.filter(f => f.id !== factorId); keep(); return { data: {}, error: null }; },
  }; return c; };
})();"""
problems = []
def ok(c, what):
    print(('PASS  ' if c else 'FAIL  ') + what); c or problems.append(what)
class Hd(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
class Sv(socketserver.ThreadingTCPServer): allow_reuse_address = True; daemon_threads = True
srv = Sv(('127.0.0.1', 0), Hd); threading.Thread(target=srv.serve_forever, daemon=True).start()
SITE = f'http://127.0.0.1:{srv.server_address[1]}/'

def open_page(br, page, role='admin', needed=True, mfa='{}', lang='en', width=1280, scheme='light'):
    ctx = br.new_context(viewport={'width': width, 'height': 900}, color_scheme=scheme, service_workers='block')
    ctx.route('**/supabase-js*', lambda r: r.fulfill(body=FAKE, content_type='text/javascript'))
    ctx.route('https://fonts.googleapis.com/**', lambda r: r.fulfill(body='', content_type='text/css'))
    ctx.add_init_script(f"window.__ROLE={json.dumps(role)};window.__DATA={{}};window.__MFA0={mfa};localStorage.setItem('portal-lang',{json.dumps(lang)});"
                        f"window.__RPCFN={{ cp_mfa_needed: () => {json.dumps(needed)} && (window.__MFA || {{}}).aal !== 'aal2', cp_home: () => ({{ now: new Date().toISOString(), tiles: {{}}, changes: [] }}) }};")
    p = ctx.new_page(); errs = []
    p.on('pageerror', lambda e: errs.append(str(e)))
    p.goto(SITE + 'portal/' + page); p.wait_for_timeout(700)
    return ctx, p, errs

with sync_playwright() as pw:
    br = pw.chromium.launch(**({'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}))
    # 1. the rule is on, no code yet: the control panel sends the admin to set it up
    ctx, p, errs = open_page(br, 'control.html#jobs')
    ok('mfa.html?next=control.html%23jobs' in p.url, 'an admin without the code is sent to mfa.html, with the way back')
    ok('Set up your code' in p.inner_text('body') and p.locator('.mf-qr img').count() == 1 and 'ABCD EFGH IJKL MNOP' in p.inner_text('#mfKey'), 'first time: QR code and the key in groups of four')
    p.screenshot(path=f'{OUT}/en-1280-setup.png', full_page=True)
    p.fill('#mfCode', '111111'); p.wait_for_timeout(300)
    ok('wrong or too old' in p.inner_text('#mfErr') and p.input_value('#mfCode') == '', 'a wrong code is said in words and the box is emptied')
    p.fill('#mfCode', '123456'); p.wait_for_timeout(800)
    ok(p.url.endswith('control.html#jobs') and p.evaluate('window.__MFA.factors[0].status') == 'verified', 'the right code (typed, sent by itself at 6 digits) goes back to the page')
    ok(not errs, f'no page errors {errs}'); ctx.close()

    # 2. a phone already set up: only the code is asked
    ctx, p, errs = open_page(br, 'dashboard.html', mfa="{factors: [{id: 'old', factor_type: 'totp', status: 'verified'}]}")
    ok('mfa.html' in p.url and 'Enter the code from your phone' in p.inner_text('body') and p.locator('.mf-qr').count() == 0, 'with a code app: only the code is asked')
    p.screenshot(path=f'{OUT}/en-1280-verify.png', full_page=True)
    p.fill('#mfCode', '123456'); p.wait_for_timeout(800)
    ok('dashboard.html' in p.url and 'verify:old:123456' in p.evaluate('window.__MFA.log'), 'the right code opens the dashboard'); ctx.close()

    # 3. ?next= is only a portal page; a left-over unfinished set-up is cleared first
    ctx, p, errs = open_page(br, 'mfa.html?next=https%3A%2F%2Fevil.example%2F', mfa="{factors: [{id: 'half', factor_type: 'totp', status: 'unverified'}]}")
    ok('unenroll:half' in p.evaluate('window.__MFA.log'), 'an unfinished set-up is removed before a new one')
    p.fill('#mfCode', '123456'); p.wait_for_timeout(800)
    ok('evil' not in p.url and 'dashboard.html' in p.url, 'a foreign address in ?next= is never followed'); ctx.close()

    # 4. new phone from the Security tab: after the new code, the old one goes
    ctx, p, errs = open_page(br, 'mfa.html?setup=1&next=control.html%23security', mfa="{aal: 'aal2', factors: [{id: 'old', factor_type: 'totp', status: 'verified'}]}")
    ok('Add a new phone' in p.inner_text('body'), 'setup=1 with a code: a new phone')
    p.fill('#mfCode', '123456'); p.wait_for_timeout(900)
    ok('unenroll:old' in p.evaluate('window.__MFA.log') and 'control.html#security' in p.url, 'after the new phone is confirmed, the old one is removed'); ctx.close()

    # 5. the rule is off / teachers: never asked
    ctx, p, errs = open_page(br, 'dashboard.html', needed=False)
    ok('mfa.html' not in p.url, 'rule off: no code asked'); ctx.close()
    ctx, p, errs = open_page(br, 'dashboard.html', role='teacher')
    ok('mfa.html' not in p.url and 'cp_mfa_needed' not in json.dumps(p.evaluate('window.__RPC || []')), 'teachers are never asked (no question sent)'); ctx.close()

    for lang in ['kaa', 'en', 'uz', 'ru']:
        for w, scheme in [(390, 'light'), (1280, 'dark')]:
            ctx, p, errs = open_page(br, 'mfa.html', lang=lang, width=w, scheme=scheme)
            wide = p.evaluate("document.documentElement.scrollWidth > innerWidth + 1")
            raw = [k for k in ['mf_', 'undefined', 'NaN'] if k in p.inner_text('body')]
            ok(not wide and not raw and not errs, f'{lang} {w}px {scheme}: fits, no raw keys {raw} {errs}')
            p.screenshot(path=f'{OUT}/{lang}-{w}-{scheme}.png', full_page=True); ctx.close()
    br.close()
print('\n' + ('ALL PASSED' if not problems else f'{len(problems)} FAILED'))
sys.exit(1 if problems else 0)
