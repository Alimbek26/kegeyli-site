"""Login, registration and password-recovery pages in headless Chrome with a stand-in for Supabase Auth
(no network). Checks: 4 languages, phone width, forgot → "check your email", reset link → new password,
expired link, unconfirmed email on login, email typo hint, weak password.
Usage: python3 portal/tests/ui/check_auth.py [output folder for screenshots]"""
import http.server, os, re, socketserver, sys, threading
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-auth'
os.makedirs(OUT, exist_ok=True)

# Fake supabase-js: only what the auth pages use. window.__CALLS records every call.
FAKE = r"""
window.__CALLS = [];
window.supabase = { createClient() {
  const call = (n, a) => window.__CALLS.push([n, a]);
  const h = location.hash, hasToken = /access_token=/.test(h) && !/bad/.test(h);
  let session = hasToken ? { user: { id: 'u1', email: 'test@example.com' } } : null, cbs = [];
  return {
    auth: {
      async getSession() { return { data: { session } }; },
      onAuthStateChange(cb) { cbs.push(cb); if (hasToken) setTimeout(() => cb('PASSWORD_RECOVERY', session), 0); return { data: { subscription: { unsubscribe() {} } } }; },
      async resetPasswordForEmail(e, o) { call('reset', [e, o]); return { data: {}, error: null }; },
      async updateUser(u) { call('update', u); return u.password === 'OldPass#2026' ? { error: { code: 'same_password', status: 422, message: 'New password should be different from the old password.' } } : { data: {}, error: null }; },
      async signOut(o) { call('signOut', o); return {}; },
      async signInWithPassword(c) { call('signIn', c); return { error: c.email.startsWith('new') ? { code: 'email_not_confirmed', status: 400, message: 'Email not confirmed' } : { code: 'invalid_credentials', status: 400, message: 'Invalid login credentials' } }; },
      async resend(o) { call('resend', o); return { error: null }; },
      async signUp(o) { call('signUp', o); return { data: { user: { identities: [{}] }, session: null }, error: null }; },
    },
    from() { const b = { select: () => b, eq: () => b, maybeSingle: async () => ({ data: null }) }; return b; },
  };
} };
"""

class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass

srv = socketserver.TCPServer(('127.0.0.1', 0), Quiet); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{port}/portal/'
fails = []
def need(cond, msg):
    if not cond: fails.append(msg)

with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path=os.environ.get('CHROME') or None)
    def page(lang, width=360):
        ctx = br.new_context(viewport={'width': width, 'height': 800})
        ctx.add_init_script(f"localStorage.setItem('portal-lang', '{lang}');")
        ctx.route(re.compile(r'https://cdn\.jsdelivr\.net/npm/@supabase/.*'), lambda r: r.fulfill(body=FAKE, content_type='application/javascript'))
        ctx.route(re.compile(r'https://fonts\.(googleapis|gstatic)\.com/.*'), lambda r: r.abort())
        p = ctx.new_page(); p.errs = []
        p.on('pageerror', lambda e: p.errs.append(str(e)))
        p.on('console', lambda m: m.type == 'error' and 'net::ERR' not in m.text and p.errs.append(m.text))
        return p
    def tidy(p, name):
        p.wait_for_timeout(250)
        need(not p.errs, f'{name}: JS errors {p.errs}')
        sw = p.evaluate('document.documentElement.scrollWidth'); need(sw <= 361, f'{name}: sideways scroll {sw}px')
        body = p.inner_text('body'); need(not re.search(r'\bpr_[a-z_0-9]+', body), f'{name}: untranslated label')
        p.screenshot(path=f'{OUT}/{name}.png', full_page=True)

    for lang in ('kaa', 'en', 'uz', 'ru'):
        # login: forgot link carries the email; unconfirmed email offers a resend
        p = page(lang); p.goto(BASE + 'index.html')
        p.fill('#email', 'new.student@gmail.com'); p.fill('#password', 'whatever1')
        p.click('#loginBtn'); p.wait_for_selector('#resendConf')
        p.click('#resendConf'); p.wait_for_timeout(150)
        need(any(c[0] == 'resend' for c in p.evaluate('__CALLS')), f'{lang} login: resend not called')
        p.click('#forgotLink'); p.wait_for_url(re.compile(r'forgot\.html\?email='))
        need(p.input_value('#email') == 'new.student@gmail.com', f'{lang} forgot: email not carried')
        tidy(p, f'forgot-{lang}')
        # forgot: typo hint, then send
        p.fill('#email', 'pupil@gmial.com'); p.click('h1'); p.wait_for_selector('#emailFix:not([hidden])')
        p.click('#emailFix button'); need(p.input_value('#email') == 'pupil@gmail.com', f'{lang} forgot: typo fix')
        p.click('#sendBtn'); p.wait_for_selector('#againBtn')
        calls = p.evaluate('__CALLS'); r = [c for c in calls if c[0] == 'reset']
        need(r and r[0][1][0] == 'pupil@gmail.com' and r[0][1][1]['redirectTo'].endswith('/portal/reset.html'), f'{lang} forgot: reset call {r}')
        need(p.is_disabled('#againBtn'), f'{lang} forgot: resend should wait')
        tidy(p, f'forgot-sent-{lang}')
        # reset link → form → save
        p = page(lang); p.goto(BASE + 'reset.html#access_token=abc&type=recovery')
        p.wait_for_selector('#newPwForm')
        need('access_token' not in p.url, f'{lang} reset: token left in address bar')
        p.fill('#pw', '12345678'); p.fill('#pw2', '12345678'); p.click('#saveBtn')
        need(p.is_visible('#err'), f'{lang} reset: weak password accepted')
        p.fill('#pw', 'OldPass#2026'); p.fill('#pw2', 'OldPass#2026'); p.click('#saveBtn'); p.wait_for_timeout(150)
        need(p.inner_text('#err').strip() != '', f'{lang} reset: same-password message')
        tidy(p, f'reset-form-{lang}')
        p.fill('#pw', 'Kegeyli#Tazа2027'); p.fill('#pw2', 'Kegeyli#Tazа2027'); p.click('#saveBtn')
        p.wait_for_selector('a[href="dashboard.html"]')
        calls = p.evaluate('__CALLS')
        need(any(c[0] == 'signOut' and c[1] == {'scope': 'others'} for c in calls), f'{lang} reset: other devices not logged out')
        tidy(p, f'reset-done-{lang}')
        # expired link
        p = page(lang); p.goto(BASE + 'reset.html#error=access_denied&error_code=otp_expired&error_description=x')
        p.wait_for_selector('a[href="forgot.html"]'); tidy(p, f'reset-expired-{lang}')
        # register: typo hint, strength meter, weak password, resend after sign-up
        p = page(lang); p.goto(BASE + 'register.html')
        p.fill('#name', 'Testov Aziz'); p.select_option('#cls', index=1)
        p.fill('#email', 'aziz@mail.rux'); p.click('#name'); p.wait_for_selector('#emailFix:not([hidden])')
        p.click('#emailFix button'); need(p.input_value('#email') == 'aziz@mail.ru', f'{lang} register: typo fix')
        p.fill('#pw', 'qwerty123'); need(p.is_visible('#pwMeter'), f'{lang} register: no strength meter')
        p.fill('#pw2', 'qwerty123'); p.click('#regBtn'); need(p.is_visible('#err'), f'{lang} register: weak password accepted')
        p.fill('#pw', 'Aziz#Kegeyli26'); p.fill('#pw2', 'Aziz#Kegeyli26'); p.click('#regBtn'); p.wait_for_selector('#againBtn')
        su = [c for c in p.evaluate('__CALLS') if c[0] == 'signUp']
        need(su and su[0][1]['options']['emailRedirectTo'].endswith('/portal/dashboard.html'), f'{lang} register: redirect {su}')
        tidy(p, f'register-done-{lang}')
    br.close()

srv.shutdown()
print('\n'.join(fails) if fails else f'auth pages OK (screenshots in {OUT})')
sys.exit(1 if fails else 0)
