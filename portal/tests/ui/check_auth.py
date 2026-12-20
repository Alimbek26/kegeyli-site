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
  const call = (n, a) => { window.__CALLS.push([n, a]); try { const k = JSON.parse(sessionStorage.getItem('calls') || '[]'); k.push([n, a]); sessionStorage.setItem('calls', JSON.stringify(k)); } catch {} };
  const h = location.hash, hasToken = /access_token=/.test(h) && !/bad/.test(h);
  let session = (hasToken || window.__SESSION) ? { user: { id: 'u1', email: 'test@example.com', user_metadata: window.__META || {} } } : null, cbs = [];
  return {
    auth: {
      async getSession() { return { data: { session } }; },
      onAuthStateChange(cb) { cbs.push(cb); if (hasToken) setTimeout(() => cb('PASSWORD_RECOVERY', session), 0); return { data: { subscription: { unsubscribe() {} } } }; },
      async resetPasswordForEmail(e, o) { call('reset', [e, o]); return { data: {}, error: null }; },
      async updateUser(u) { call('update', u); return u.password === 'OldPass#2026' ? { error: { code: 'same_password', status: 422, message: 'New password should be different from the old password.' } } : { data: {}, error: null }; },
      async signOut(o) { call('signOut', o); return {}; },
      async signInWithPassword(c) { call('signIn', c); return { error: c.email.startsWith('new') ? { code: 'email_not_confirmed', status: 400, message: 'Email not confirmed' } : { code: 'invalid_credentials', status: 400, message: 'Invalid login credentials' } }; },
      async resend(o) { call('resend', o); return { error: null }; },
      async signInWithOAuth(o) { call('oauth', o); return { error: null }; },
      async signUp(o) { call('signUp', o); return { data: { user: { identities: [{}] }, session: null }, error: null }; },
    },
    from() { const b = { select: () => b, eq: () => b, maybeSingle: async () => ({ data: window.__PROFILE || null }) }; return b; },
    async rpc(n, a) { call('rpc:' + n, a);
      if (n === 'reg_grad_years') return { data: [{ grad_year: 2026 }, { grad_year: 2025 }], error: null };
      if (n === 'reg_check_code') return { data: !!window.__NOCODE || (a.p_code || '').trim().toLowerCase() === 'testcode', error: null };
      if (n === 'reg_class_students') return { data: a.p_class === '5-A' && (window.__NOCODE || a.p_code === 'TestCode') ? [{ id: '00000000-0000-0000-0000-000000000001', name: 'Testova Aygúl' }, { id: '00000000-0000-0000-0000-000000000002', name: 'Mısalov Erjan' }] : [], error: null };
      return { data: 'student', error: null }; },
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
        # Supabase public settings: Apple switched on (page shows the Apple button only then)
        ctx.route(re.compile(r'.*/auth/v1/settings$'), lambda r: r.fulfill(body='{"external":{"google":true,"apple":true,"custom:telegram":true}}', content_type='application/json'))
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
        p.fill('#code', 'wrong'); p.click('h1'); p.wait_for_selector('#codeBad:not([hidden])')
        p.fill('#code', 'TestCode'); p.click('h1'); p.wait_for_timeout(150)
        need(not p.is_visible('#codeBad'), f'{lang} register: right code still marked wrong')
        p.select_option('#cls', '6-A'); p.wait_for_timeout(150); p.fill('#name', 'Testov Aziz')
        p.fill('#email', 'aziz@mail.rux'); p.click('#name'); p.wait_for_selector('#emailFix:not([hidden])')
        p.click('#emailFix button'); need(p.input_value('#email') == 'aziz@mail.ru', f'{lang} register: typo fix')
        p.fill('#pw', 'qwerty123'); need(p.is_visible('#pwMeter'), f'{lang} register: no strength meter')
        p.fill('#pw2', 'qwerty123'); p.click('#regBtn'); need(p.is_visible('#err'), f'{lang} register: weak password accepted')
        p.fill('#pw', 'Aziz#Kegeyli26'); p.fill('#pw2', 'Aziz#Kegeyli26'); p.click('#regBtn'); p.wait_for_selector('#againBtn')
        su = [c for c in p.evaluate('__CALLS') if c[0] == 'signUp']
        need(su and su[0][1]['options']['emailRedirectTo'].endswith('/portal/dashboard.html'), f'{lang} register: redirect {su}')
        need(su[0][1]['options']['data']['join_code'] == 'TestCode', f'{lang} register: join_code not sent')
        tidy(p, f'register-done-{lang}')
        # register: Google button, name from the class list (5-A has two names, 6-A none → typed name)
        p = page(lang); p.goto(BASE + 'register.html')
        p.click('.pr-google'); p.wait_for_timeout(100)
        oa = [c for c in p.evaluate('__CALLS') if c[0] == 'oauth']
        need(oa and oa[0][1]['provider'] == 'google' and oa[0][1]['options']['redirectTo'].endswith('/portal/dashboard.html'), f'{lang} google: {oa}')
        p.wait_for_selector('.pr-apple:not([hidden])'); p.click('.pr-apple'); p.wait_for_timeout(100)
        oa = [c for c in p.evaluate('__CALLS') if c[0] == 'oauth']
        need(len(oa) == 2 and oa[1][1]['provider'] == 'apple' and oa[1][1]['options']['redirectTo'].endswith('/portal/dashboard.html')
             and 'queryParams' not in oa[1][1]['options'], f'{lang} apple: {oa}')
        p.wait_for_selector('.pr-telegram:not([hidden])'); p.click('.pr-telegram'); p.wait_for_timeout(100)
        oa = [c for c in p.evaluate('__CALLS') if c[0] == 'oauth']
        need(len(oa) == 3 and oa[2][1]['provider'] == 'custom:telegram' and oa[2][1]['options']['redirectTo'].endswith('/portal/dashboard.html'), f'{lang} telegram: {oa}')
        p.select_option('#cls', '5-A'); p.wait_for_timeout(200)
        need(not p.is_visible('#namePick'), f'{lang} register: class list shown without the code')
        p.fill('#code', 'TestCode'); p.click('h1'); p.select_option('#cls', '6-A'); p.select_option('#cls', '5-A'); p.wait_for_selector('#namePick option:nth-child(3)', state='attached')
        need(not p.is_visible('#name'), f'{lang} register: typed name should hide when list shows')
        p.fill('#email', 'aygul@gmail.com'); p.fill('#pw', 'Aygul#Kegeyli26'); p.fill('#pw2', 'Aygul#Kegeyli26')
        p.click('#regBtn'); need(p.is_visible('#err'), f'{lang} register: no name picked accepted')
        p.select_option('#namePick', '00000000-0000-0000-0000-000000000001'); p.click('#regBtn'); p.wait_for_selector('#againBtn')
        su = [c for c in p.evaluate('__CALLS') if c[0] == 'signUp'][0][1]['options']['data']
        need(su['student_id'] == '00000000-0000-0000-0000-000000000001' and su['full_name'] == 'Testova Aygúl', f'{lang} register pick: {su}')
        p = page(lang); p.goto(BASE + 'register.html'); p.fill('#code', 'TestCode'); p.click('h1'); p.select_option('#cls', '5-A'); p.wait_for_selector('#namePick option:nth-child(3)', state='attached')
        p.select_option('#namePick', '__none'); need(p.is_visible('#name'), f'{lang} register: not-listed shows name box')
        need(p.is_visible('.pr-taken'), f'{lang} register: name-taken help shown')
        p.fill('#phone', '90 123 45 67'); p.click('#email')
        need(p.input_value('#phone') == '+998 90 123 45 67', f'{lang} phone: tidied {p.input_value("#phone")}')
        p.fill('#phone', '90 12'); p.fill('#name', 'Testov Aziz'); p.fill('#email', 'aziz2@gmail.com'); p.fill('#pw', 'Aziz#Kegeyli26'); p.fill('#pw2', 'Aziz#Kegeyli26')
        p.click('#regBtn'); need(p.is_visible('#err') and '+998' in p.inner_text('#err'), f'{lang} phone: short number refused')
        p.fill('#phone', '')
        tidy(p, f'register-pick-{lang}')
        p.select_option('#cls', '6-A'); p.wait_for_timeout(200); need(p.is_visible('#name') and not p.is_visible('#namePick'), f'{lang} register: empty class → typed')
        need(p.evaluate("[...document.querySelectorAll('#cls optgroup option')].map(o => o.value).join()") == 'G2026,G2025', f'{lang} register: graduate years')
        p.select_option('#cls', 'G2026'); p.wait_for_timeout(200)
        gc = [c for c in p.evaluate('__CALLS') if c[0] == 'rpc:reg_class_students' and c[1]['p_class'] == 'G2026']
        need(gc and gc[-1][1]['p_code'] == 'TestCode', f'{lang} register: graduate list asked {gc}')
        # a code is needed but left empty: one question only, then "write the code"; nothing is sent
        asks = lambda p, n: [c[1] for c in p.evaluate('window.__CALLS') if c[0] == 'rpc:' + n]
        p = page(lang); p.goto(BASE + 'register.html'); p.wait_for_timeout(200)
        need(not asks(p, 'reg_check_code'), f'{lang} register: the code was asked for at page start')
        p.select_option('#cls', '5-A'); p.wait_for_timeout(150); p.select_option('#cls', '6-A'); p.wait_for_timeout(150); p.click('#regBtn'); p.wait_for_timeout(150)
        need(len(asks(p, 'reg_check_code')) == 1 and not asks(p, 'reg_class_students'), f'{lang} register without code: too many questions {asks(p, "reg_check_code")}')
        need(p.is_visible('#code') and p.is_visible('#codeBad') and not any(c[0] == 'signUp' for c in p.evaluate('window.__CALLS')), f'{lang} register without code: not stopped')
        tidy(p, f'register-code-needed-{lang}')
        # no code set at the school: the box disappears, the names come, the account is made
        p = page(lang); p.add_init_script('window.__NOCODE = true;'); p.goto(BASE + 'register.html')
        p.select_option('#cls', '5-A'); p.wait_for_selector('#namePick option:nth-child(3)', state='attached')
        need(not p.is_visible('#code') and not p.is_visible('#codeBad'), f'{lang} register, no code set: the box is still there')
        tidy(p, f'register-no-code-{lang}')
        p.select_option('#namePick', index=1); p.fill('#email', 'a@example.com'); p.fill('#pw', 'Saxaul#2026x'); p.fill('#pw2', 'Saxaul#2026x'); p.click('#regBtn'); p.wait_for_timeout(250)
        su = [c for c in p.evaluate('JSON.parse(sessionStorage.getItem("calls") || "[]")') if c[0] == 'signUp']
        need(len(su) == 1 and su[0][1]['options']['data']['class_name'] == '5-A', f'{lang} register, no code set: not sent {su}')
        # the same for a teacher, who picks no class: only the button is pressed
        p = page(lang); p.add_init_script('window.__NOCODE = true;'); p.goto(BASE + 'register.html'); p.click('input[name=role][value=teacher] + .pill')
        p.fill('#name', 'Muǵallimova Gúlnara'); p.fill('#email', 'm@example.com'); p.fill('#pw', 'Saxaul#2026x'); p.fill('#pw2', 'Saxaul#2026x'); p.click('#regBtn'); p.wait_for_timeout(250)
        need(any(c[0] == 'signUp' for c in p.evaluate('JSON.parse(sessionStorage.getItem("calls") || "[]")')), f'{lang} register, no code set: teacher not sent')
        # dashboard: a Google account with no role yet finishes registration
        p = page(lang); p.add_init_script("window.__SESSION = true; window.__PROFILE = {id:'u1', role:'pending', full_name:'Aziz Testov', requested_role:null};")
        p.goto(BASE + 'dashboard.html'); p.wait_for_selector('#finForm')
        p.fill('#fCode', 'TestCode'); p.click('h1'); p.select_option('#fCls', '5-A'); p.wait_for_selector('#fPick option:nth-child(3)', state='attached')
        p.select_option('#fPick', '00000000-0000-0000-0000-000000000002')
        tidy(p, f'finish-{lang}')
        p.click('#fBtn'); p.wait_for_timeout(300)
        rc = [c for c in p.evaluate("JSON.parse(sessionStorage.getItem('calls') || '[]')") if c[0] == 'rpc:reg_complete']
        need(rc and rc[0][1]['p_student'] == '00000000-0000-0000-0000-000000000002' and rc[0][1]['p_role'] == 'student' and rc[0][1]['p_code'] == 'TestCode', f'{lang} finish: {rc}')
        # the same form when the school has no code
        p = page(lang); p.add_init_script('window.__NOCODE = true;'); p.add_init_script("window.__SESSION = true; window.__PROFILE = {id:'u1', role:'pending', full_name:'Aziz Testov', requested_role:null};")
        p.goto(BASE + 'dashboard.html'); p.wait_for_selector('#finForm')
        p.wait_for_selector('#finForm'); p.select_option('#fCls', '5-A'); p.wait_for_selector('#fPick option:nth-child(3)', state='attached')
        need(not p.is_visible('#fCode') and p.is_visible('#fCls'), f'{lang} finish, no code set: the box is still there')
        p.select_option('#fPick', index=1); p.click('#fBtn'); p.wait_for_timeout(250)
        need(any(c[0] == 'rpc:reg_complete' for c in p.evaluate("JSON.parse(sessionStorage.getItem('calls') || '[]')")), f'{lang} finish, no code set: not sent')
        # temporary password: login lands on reset page with its own heading
        p = page(lang); p.add_init_script("window.__SESSION = true; window.__META = {pw_temp: true};")
        p.goto(BASE + 'reset.html'); p.wait_for_selector('#newPwForm')
        need(p.inner_text('h1').strip() == p.evaluate("t('pr_temp_h')"), f'{lang} temp: heading')
        p.fill('#pw', 'Aziz#Kegeyli26'); p.fill('#pw2', 'Aziz#Kegeyli26'); p.click('#saveBtn'); p.wait_for_selector('a[href="dashboard.html"]')
        up = [c for c in p.evaluate('__CALLS') if c[0] == 'update'][0][1]
        need(up.get('data', {}).get('pw_temp', 1) is None, f'{lang} temp: flag not cleared {up}')
        # parents: a link under the login form and a third choice on the registration page (FEATURES.parents on)
        p = page(lang); p.goto(BASE + 'index.html'); p.wait_for_timeout(150)
        need(p.is_visible('.par-door a[href="parent.html"]'), f'{lang} login: no parent link')
        need(p.is_visible('[data-guests] a[href="dtm.html"]'), f'{lang} login: no guest link (other schools, DTM tests)')
        tidy(p, f'login-parent-{lang}')
        p = page(lang); p.goto(BASE + 'register.html'); p.wait_for_timeout(150)
        go = p.query_selector('.seg .seg-go')
        need(go and go.is_visible() and go.get_attribute('href') == 'parent.html#signup', f'{lang} register: no Parent choice')
        gs = p.query_selector('.seg .seg-guest')
        need(gs and gs.is_visible() and gs.get_attribute('href') == 'dtm.html#signup', f'{lang} register: no Guest choice')
        need(abs(go.bounding_box()['y'] - gs.bounding_box()['y']) < 2, f'{lang} register: Parent and Guest not side by side')
        need(p.evaluate("[...document.querySelectorAll('.seg .pill')].every(x => x.scrollWidth <= x.clientWidth)"), f'{lang} register: a choice does not fit')
        tidy(p, f'register-parent-{lang}')
    br.close()

srv.shutdown()
print('\n'.join(fails) if fails else f'auth pages OK (screenshots in {OUT})')
sys.exit(1 if fails else 0)
