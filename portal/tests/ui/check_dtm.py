"""DTM tests for other schools: the teachers' page dtm.html (dtm.js) and the admin tab bank.html#guests (bank-guests.js), sql/116.
Invented names only (the repository is public). Signed out → create an account → waiting → approved: balance, a new test (cost, parts that are
not ready, too few booklets), the papers of a test. Admin: approve, add booklets, history. 4 languages, 360 px and 1280 px, no JS errors, no raw keys.
Usage: CHROME=/usr/bin/google-chrome python3 portal/tests/ui/check_dtm.py [output folder]"""
import http.server, json, os, re, socketserver, sys, threading
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-dtm'
os.makedirs(OUT, exist_ok=True)
FAKE = open(os.path.join(HERE, 'fake-supabase.js'), encoding='utf-8').read()
# signed-out state, sign-up and the gx_* answers live in the page (window.__G), so a test can change them
RPC = r"""
window.__G = window.__G || { out: false, acc: null, role: 'pending', credits: 30, tests: [] };
Object.defineProperty(window, 'supabase', { configurable: true, get() { return this.__sbx; }, set(v) {
  const mk = v.createClient; this.__sbx = { createClient: (...a) => { const c = mk(...a), G = window.__G, au = c.auth, gs = au.getSession, si = au.signInWithPassword;
    au.getSession = async () => G.out ? { data: { session: null } } : gs();
    au.signInWithPassword = async (x) => { const r = await si(x); if (!r.error) G.out = false; return r; };
    au.signOut = async () => { G.out = true; return {}; };
    au.signUp = async (x) => { window.__RPC = (window.__RPC || []).concat([{ name: 'auth.signUp', a: x }]); return { data: { user: { id: 'n' }, session: null }, error: null }; };
    return c; } }; } });
const book = (no) => ({ no, version: no, lang: 'uz', b1: 'ma', b2: null, parts: ['mam', 'b1'], items: Array.from({ length: 40 }, (_, i) => ({ n: i < 10 ? 11 + i : 21 + i, part: i < 10 ? 'mam' : 'b1', q: i + 1, p: (i + 1) + ' + 1 = ?', o: ['1', '2', '3', '4'], a: i % 4 })) });
window.__RPCFN = {
  gx_me: () => { const G = window.__G; return { role: G.role, per_day: 5, max_copies: 200, max_versions: 3, min_per_version: 10, trial: 30, pay_text: G.acc?.status === 'approved' ? '20 booklets — 20,000 so‘m.\nSend the receipt on Telegram.' : '',
    account: G.acc && { ...G.acc, credits: G.credits, today: G.tests.length, logo: G.logo || null, tg: false, decided_at: G.acc.status === 'approved' ? '2026-12-18T08:00:00Z' : null }, ledger: G.acc?.status === 'approved' ? [{ delta: 30, kind: 'trial', at: '2026-12-18T09:00:00Z', test: null }] : [] }; },
  gx_register: (a) => { window.__G.acc = { full_name: a.p_name, school: a.p_school, region: a.p_region, phone: a.p_phone, status: 'waiting' }; window.__G.role = 'guest'; return null; },
  gx_options: (a) => a.p_lang === 'uz' ? { m: ['ona', 'mam', 'tar'], b: ['ma', 'bio', 'kim'] } : { m: ['mam'], b: [] },
  gx_make: (a) => { const G = window.__G; G.credits -= a.p_copies; G.tests.unshift({ id: 7, title: a.p_title, held_on: a.p_date, parts: a.p_parts, lang: a.p_lang, b1: a.p_b1, b2: a.p_b2, versions: a.p_versions, copies: a.p_copies }); return 7; },
  gx_list: () => window.__G.tests.map(x => ({ ...x, results: (window.__GR || []).length })),
  gx_results_list: () => window.__GR || [],
  gx_find: (a) => ({ booklet: a.p_booklet, item: { n: a.p_n, part: 'mam', q: 5, p: '2 + 2 = ?', o: ['3', '4', '5', '6'], a: 1, ...(window.__GV ? { v: true, a0: 1 } : {}) }, booklets: 2, results: 1, fixes: window.__GV ? [{ action: 'void', answer: null, note: null, results: 1, changed: 1, at: '2026-12-25T10:00:00Z' }] : [] }),
  gx_fix: (a) => { window.__GV = a.p_action === 'void'; return { booklets: 2, results: 1, changed: 1 }; },
  gx_save_result: (a) => { const r = { code: a.p_code, answers: a.p_answers, fixed: a.p_fixed, rights: { mam: 4, b1: 3 }, points: 13.7 }; window.__GR = [r]; return { state: 'saved', points: 13.7, rights: r.rights }; },
  gx_sheet_name: (a) => { window.__GN = a.p_name; return null; },
  gx_result_delete: () => { window.__GR = []; return null; },
  gx_get: () => ({ brand: { school: 'Sınaq mektebi <b>№1</b>', logo: window.__G.logo || null, mark: 'kegeyliqm.uz' }, exam: { id: 'G7', title: 'Sınaq', held_on: '2026-12-25', parts: ['mam', 'b1'], lang: 'uz', versions: 2, copies: 3, b1: 'ma', b2: null },
    booklets: [book(1), book(2)], sheets: [1, 2, 3].map(i => ({ code: 1234560 + i, seat: i, booklet: 1 + i % 2, name: i === 1 ? (window.__GN || '') : '', class: '', lang: 'uz', b1: 'ma', b2: null, parts: ['mam', 'b1'] })) }),
  gx_admin: () => ({ settings: { trial: '30', per_day: '5', max_copies: '200', pay_text: '' }, accounts: window.__GA }),
  gx_admin_set: (a) => { window.__GA.find(x => x.id === a.p_profile).status = a.p_status; return null; },
  gx_admin_topup: (a) => { window.__GA.find(x => x.id === a.p_profile).credits += a.p_booklets; return null; },
  gx_admin_settings: () => null,
  gx_set_logo: (a) => { window.__G.logo = a.p_logo; return null; }, gx_tg_code: () => 'c0de', gx_tg_off: () => null,
  gx_admin_history: () => ({ tests: [{ id: 7, title: 'Sınaq', held_on: '2026-12-25', parts: ['mam', 'b1'], b1: 'ma', b2: null, lang: 'uz', copies: 3 }],
    ledger: [{ delta: 20, kind: 'topup', amount: 20000, note: 'Click', at: '2026-12-18T10:00:00Z', by: 'Admin' }, { delta: 30, kind: 'trial', amount: null, at: '2026-12-18T09:00:00Z', by: 'Admin' }] }),
  qb_access: () => [{ subject: 'ma', lang: '' }], qb_overview: () => [], qb_list: () => [], qx_list: () => [],
};
window.__GA = [{ id: 'g1', full_name: 'Sınaqova <i>Gúlnara</i>', school: 'Sınaq mektebi №1', region: 'Nókis', phone: '+998 90 000 00 00', email: 'g@example.com', status: 'waiting', credits: 0, note: null, created_at: '2026-12-18T08:00:00Z', tests: 0, used: 0, paid: 0 },
  { id: 'g2', full_name: 'Úlgiyev Bekbol', school: 'Úlgi mektebi', region: null, phone: null, email: 'b@example.com', status: 'approved', credits: 12, note: null, created_at: '2026-12-17T08:00:00Z', tests: 1, used: 18, paid: 20000 }];
"""
class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
srv = socketserver.TCPServer(('127.0.0.1', 0), Quiet); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{port}/portal/'
problems = []
import base64, struct, zlib
def _png(w=40, h=20):
    raw = b''.join(b'\x00' + b'\x22\x66\xaa\xff' * w for _ in range(h))
    ch = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    return b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0)) + ch(b'IDAT', zlib.compress(raw)) + ch(b'IEND', b'')
LOGO = _png()
def expect(c, m):
    if not c: problems.append(m)
calls = lambda p, name: [c['a'] for c in (p.evaluate('window.__RPC') or []) if c['name'] == name]

def open_page(br, lang, width, page, role, g):
    ctx = br.new_context(viewport={'width': width, 'height': 860}, device_scale_factor=1, is_mobile=width <= 420, has_touch=width <= 420)
    ctx.add_init_script(f"window.__DATA = {{notifications: []}}; window.__ROLE = '{role}'; window.__G = {json.dumps(g)}; localStorage.setItem('portal-lang', '{lang}');" + RPC)
    ctx.route(re.compile(r'https://cdn\.jsdelivr\.net/npm/@supabase/.*'), lambda r: r.fulfill(body=FAKE, content_type='application/javascript'))
    ctx.route(re.compile(r'https://fonts\.(googleapis|gstatic)\.com/.*'), lambda r: r.abort())
    ctx.route(re.compile(r'.*/portal/data/.*\.json.*'), lambda r: r.fulfill(body='{}', content_type='application/json'))
    p = ctx.new_page(); errs = []
    p.on('pageerror', lambda e: errs.append(str(e)))
    p.on('console', lambda m: m.type == 'error' and 'net::ERR' not in m.text and '404' not in m.text and errs.append(m.text))
    p.goto(BASE + page); p.wait_for_timeout(700)
    return ctx, p, errs
def check(p, errs, label):
    if errs: problems.append(f'{label}: JS error {errs}'); errs.clear()
    sw = p.evaluate('document.documentElement.scrollWidth'); vw = p.evaluate('innerWidth')
    if sw > vw + 1: problems.append(f'{label}: page is {sw}px wide on a {vw}px screen')
    txt = p.evaluate('document.body.innerText + [...document.querySelectorAll("[placeholder],[title],[aria-label]")].map(e => (e.placeholder || "") + " " + e.title + " " + (e.getAttribute("aria-label") || "")).join(" ")')
    raw = sorted(set(re.findall(r'\b(?:gx|qb)_[a-z_0-9]+\b', txt)))
    if raw: problems.append(f'{label}: untranslated keys {raw}')
    if 'undefined' in txt or 'NaN' in txt or '[object' in txt: problems.append(f'{label}: "undefined", "NaN" or "[object" on the page')

with sync_playwright() as pw:
    br = pw.chromium.launch(**({'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}))
    for lang in ('kaa', 'en', 'uz', 'ru'):
        for width in (360, 1280):
            L = f'{lang} {width}'
            # 1. signed out: what it is, sign in, create an account
            ctx, p, errs = open_page(br, lang, width, 'dtm.html', 'pending', {'out': True, 'acc': None, 'role': 'pending', 'credits': 30, 'tests': []})
            check(p, errs, f'out {L}'); expect(p.locator('.gx-steps li').count() == 4 and p.is_hidden('#gxOut'), f'{L}: intro')
            p.screenshot(path=f'{OUT}/out-{lang}-{width}.png', full_page=True)
            p.click('[data-m=up]'); p.wait_for_timeout(150); p.click('.gx-go'); p.wait_for_timeout(150); expect(p.is_visible('#gxF .ask-err'), f'{L}: empty sign-up accepted')
            p.fill('#fN', 'Sınaqova Gúlnara'); p.fill('#fS', 'Sınaq mektebi №1'); p.fill('#fR', 'Nókis'); p.fill('#fE', 'G@Example.com'); p.fill('#fW', 'short')
            p.click('.gx-go'); p.wait_for_timeout(150); expect(not calls(p, 'auth.signUp'), f'{L}: a short password was sent')
            p.fill('#fW', 'long-enough-1'); p.click('.gx-go'); p.wait_for_timeout(300); check(p, errs, f'signed up {L}')
            s = calls(p, 'auth.signUp'); expect(len(s) == 1 and s[0]['email'] == 'g@example.com' and s[0]['options']['data']['gx_school'] == 'Sınaq mektebi №1' and s[0]['options']['emailRedirectTo'].endswith('/portal/dtm.html'), f'{L}: sign-up {s}')
            expect(p.locator('.gx-note').count() == 1 and p.locator('[data-m=in].on').count() == 1, f'{L}: no "check your e-mail" note')
            # 2. signed in from the e-mail link: details from the sign-up are sent, then "waiting"
            p.evaluate("window.__USER_EXTRA = { user_metadata: { full_name: 'Sınaqova Gúlnara', gx_school: 'Sınaq mektebi №1', gx_region: 'Nókis', phone: '' } }")
            p.fill('#fE', 'g@example.com'); p.fill('#fW', 'test-password'); p.click('.gx-go'); p.wait_for_timeout(500); check(p, errs, f'waiting {L}')
            r = calls(p, 'gx_register'); expect(len(r) == 1 and r[0]['p_school'] == 'Sınaq mektebi №1', f'{L}: register {r}')
            expect(p.locator('.gx-msg').count() == 1 and p.is_visible('#gxOut') and 'Sınaq mektebi' in p.inner_text('#view'), f'{L}: waiting card'); p.screenshot(path=f'{OUT}/wait-{lang}-{width}.png')
            ctx.close()
            # 3. approved: balance, payment text, a new test, the papers
            acc = {'full_name': 'Sınaqova Gúlnara', 'school': 'Sınaq mektebi №1', 'region': 'Nókis', 'phone': None, 'status': 'approved'}
            ctx, p, errs = open_page(br, lang, width, 'dtm.html', 'guest', {'out': False, 'acc': acc, 'role': 'guest', 'credits': 30, 'tests': []})
            check(p, errs, f'main {L}'); expect(p.locator('.gx-hi').count() == 1 and p.locator('#gxM [name=vr] option').count() == 3 and p.locator('#gxSet .gx-logo').count() == 2, f'{L}: welcome, versions, settings card')
            p.set_input_files('#gxLogo', files=[{'name': 'logo.png', 'mimeType': 'image/png', 'buffer': LOGO}]); p.wait_for_timeout(700)
            lg = calls(p, 'gx_set_logo'); expect(len(lg) == 1 and lg[0]['p_logo'].startswith('data:image/png;base64,') and p.locator('#gxSet .gx-lp img').count() == 1, f'{L}: logo')
            p.click('#gxHi'); p.wait_for_timeout(100); expect(p.locator('.gx-hi').count() == 0, f'{L}: welcome card stays')
            expect(p.inner_text('#gxCr') == '30' and 'Telegram' in p.inner_text('.gx-pay'), f'{L}: balance or payment text')
            ch = p.locator('#gxP [data-p]'); expect(ch.count() == 5 and p.locator('#gxP [data-p]:disabled').count() == 0 and p.is_disabled('#gxGo') is False, f'{L}: part chips (uz)')
            p.select_option('#gxM [name=lg]', 'ru'); p.wait_for_timeout(300); check(p, errs, f'ru parts {L}')
            expect(p.locator('#gxP [data-p]:disabled').count() == 4, f'{L}: parts that are not ready are not switched off')
            p.select_option('#gxM [name=lg]', 'uz'); p.wait_for_timeout(300); p.click('#gxP [data-p=b1]'); p.wait_for_timeout(100)
            p.select_option('#gxM [name=b1]', 'ma'); p.fill('#gxM [name=cp]', '31'); p.wait_for_timeout(100)
            expect(p.is_disabled('#gxGo') and p.locator('.gx-warn').count() == 1, f'{L}: 31 copies with 30 booklets')
            p.fill('#gxM [name=cp]', '20'); p.wait_for_timeout(100); expect(p.is_disabled('#gxGo') and p.locator('.gx-warn').count() == 1, f'{L}: 20 copies are too few for 3 versions')
            p.select_option('#gxM [name=vr]', '2'); p.wait_for_timeout(100); expect(p.is_enabled('#gxGo') and p.locator('.gx-warn').count() == 0, f'{L}: make button'); p.screenshot(path=f'{OUT}/main-{lang}-{width}.png', full_page=True)
            p.click('#gxGo'); p.wait_for_timeout(700); check(p, errs, f'made {L}')
            m = calls(p, 'gx_make'); expect(len(m) == 1 and m[0]['p_parts'] == ['mam', 'b1'] and m[0]['p_b1'] == 'ma' and m[0]['p_copies'] == 20 and m[0]['p_lang'] == 'uz' and m[0]['p_versions'] == 2, f'{L}: make {m}')
            expect(p.inner_text('#gxCr') == '10' and p.locator('.gx-test').count() == 1 and p.locator('.gx-test [data-o=booklet]').count() == 2, f'{L}: after making')
            for k, sel in (('booklet', '.gx-test [data-o=booklet]'), ('sheets', '.gx-test [data-o=sheets]'), ('keys', '.gx-test [data-o=keys]')):
                p.locator(sel).first.click(); p.wait_for_selector('.qb-paper[data-ready]', timeout=9000); fr = p.frames[-1]; tx = fr.evaluate('document.body.innerText')
                expect(fr.evaluate("document.querySelectorAll('img[src^=\"data:image\"], image[href^=\"data:image\"]').length") > 0 or k == 'keys', f'{L}: {k} without the logo')
                expect(('kegeyliqm.uz · G7' in tx) or k == 'sheets', f'{L}: {k} without the trace line')
                expect(('Sınaq mektebi <b>№1</b>' in tx or k == 'keys') and 'Kegeyli' not in tx, f'{L}: {k} does not carry the guest school')
                if k == 'booklet': expect(fr.evaluate("document.querySelectorAll('.q').length") == 40, f'{L}: booklet questions')
                if k == 'sheets' and lang == 'en': p.screenshot(path=f'{OUT}/sheet-{width}.png')
                expect(p.locator('.qb-paper-w:visible').count() == 0, f'{L}: cut-off warning on a normal paper {k}')
                check(p, errs, f'paper {k} {L}'); p.click('.qb-paper [data-c]'); p.wait_for_timeout(100)
            # a question taller than a whole column would be cut off: the preview says which one
            p.evaluate("(async () => { const D = await rpc('gx_get', { p_id: 7 }), b = JSON.parse(JSON.stringify(D.booklets[0])); b.items[0].p = 'uzun savol '.repeat(900); await BP.open('booklet', { ...D, one: b }, t); })()"); p.wait_for_selector('.qb-paper[data-ready]', timeout=9000)
            expect(p.locator('.qb-paper-w:visible').count() == 1 and p.get_attribute('.qb-paper', 'data-cut') == '1', f'{L}: cut-off warning {p.get_attribute(".qb-paper", "data-cut")}'); p.click('.qb-paper [data-c]'); p.wait_for_timeout(100)
            # step 2: the results page of the test; a sheet typed in by hand, with a name
            p.click('.gx-test a[href="#t7/scan"]'); p.wait_for_timeout(600); check(p, errs, f'scan {L}')
            expect(p.locator('#scDrop input[type=file]').count() == 2 and p.locator('#scRes tbody tr').count() == 3, f'{L}: scan page')
            p.screenshot(path=f'{OUT}/scan-{lang}-{width}.png', full_page=True)
            p.locator('#scRes [data-c]').first.click(); p.wait_for_timeout(250); check(p, errs, f'edit {L}')
            for n, v in ((11, 'A'), (12, 'B'), (31, 'C')): p.click(f'.qb-sd [data-n="{n}"][data-v="{v}"]')
            p.fill('#sdN', 'Sınaqov Bekbol'); p.click('.qb-sd [data-ok]'); p.wait_for_timeout(500); check(p, errs, f'saved {L}')
            sv = calls(p, 'gx_save_result'); expect(len(sv) == 1 and sv[0]['p_test'] == 7 and sv[0]['p_answers'][10:12] == 'AB' and sv[0]['p_answers'][30] == 'C' and len(sv[0]['p_answers']) == 90, f'{L}: save {sv}')
            expect(calls(p, 'gx_sheet_name') == [{'p_code': 1234561, 'p_name': 'Sınaqov Bekbol'}] and 'Sınaqov Bekbol' in p.inner_text('#scRes'), f'{L}: name')
            # a mistake in a question (sql/125): find it, cancel it, the page reads the test again and keeps the card
            expect(p.locator('#gxFix').count() == 1, f'{L}: mistake card'); p.fill('#gxFxF [name=bk]', '1'); p.fill('#gxFxF [name=n]', '11'); p.click('#gxFxF button'); p.wait_for_timeout(300)
            expect(p.locator('#gxFxOut .qb-fxo li').count() == 4 and p.locator('#gxFxOut .qb-fxo li.ok').count() == 1 and p.locator('#gxFxOut [data-fx=undo]').count() == 0, f'{L}: question found')
            p.click('#gxFxOut [data-fx=void]'); p.click('dialog.ask button[value="1"]'); p.wait_for_timeout(700); check(p, errs, f'fix {L}')
            fx = calls(p, 'gx_fix'); expect(fx == [{'p_test': 7, 'p_booklet': 1, 'p_n': 11, 'p_action': 'void', 'p_letter': None, 'p_note': None}], f'{L}: fix {fx}')
            expect(p.locator('#gxFix').count() == 1 and p.locator('#gxFxOut [data-fx=undo]').count() == 1 and p.locator('#gxFxOut [data-fx=void]').count() == 0 and p.locator('#scRes tbody tr').count() == 3, f'{L}: after the fix')
            p.evaluate('window.__GV = false')
            p.click('.qb-backl'); p.wait_for_timeout(500); expect(p.locator('#gxNew').count() == 1, f'{L}: back to the main page')
            p.click('#gxOut'); p.wait_for_timeout(300); expect(p.locator('.gx-steps').count() == 1, f'{L}: log out'); ctx.close()
            # 4. admin tab
            ctx, p, errs = open_page(br, lang, width, 'guests.html', 'admin', {})
            check(p, errs, f'admin {L}'); expect(p.locator('.qb-grow').count() == 2 and '<i>Gúlnara</i>' in p.inner_text('#view'), f'{L}: list or escaping')
            p.screenshot(path=f'{OUT}/admin-{lang}-{width}.png', full_page=True)
            p.locator('.qb-grow').first.locator('[data-a=approved]').click(); p.wait_for_timeout(150); p.click('dialog.ask button[value="1"]'); p.wait_for_timeout(400)
            expect(calls(p, 'gx_admin_set') == [{'p_profile': 'g1', 'p_status': 'approved'}] and p.locator('[data-a=topup]').count() == 2, f'{L}: approve')
            p.locator('.qb-grow').nth(1).locator('[data-a=topup]').click(); p.wait_for_timeout(150); check(p, errs, f'topup {L}')
            p.fill('.qb-dlg [name=bk]', '20'); p.fill('.qb-dlg [name=am]', '20000'); p.fill('.qb-dlg [name=nt]', 'Click'); p.click('.qb-dlg [data-ok]'); p.wait_for_timeout(400)
            t = calls(p, 'gx_admin_topup'); expect(t == [{'p_profile': 'g2', 'p_booklets': 20, 'p_amount': 20000, 'p_note': 'Click'}], f'{L}: top-up {t}')
            p.locator('.qb-grow').nth(1).locator('[data-a=hist]').click(); p.wait_for_timeout(300); check(p, errs, f'history {L}')
            expect(p.locator('.qb-dlg .qb-gh').count() == 3, f'{L}: history rows'); p.screenshot(path=f'{OUT}/hist-{lang}-{width}.png'); p.click('.qb-dlg [data-close]')
            p.click('.qb-gs summary'); p.fill('#gSet [name=pt]', 'Pay by Click'); p.click('#gSet button'); p.wait_for_timeout(300)
            expect(calls(p, 'gx_admin_settings') == [{'p_trial': 30, 'p_per_day': 5, 'p_max_copies': 200, 'p_pay_text': 'Pay by Click', 'p_max_versions': 3, 'p_min_per_version': 10}], f'{L}: settings')
            ctx.close()
    # a school teacher who opens dtm.html is sent to the bank
    ctx, p, errs = open_page(br, 'uz', 1280, 'dtm.html', 'teacher', {'role': 'teacher', 'acc': None, 'credits': 0, 'tests': []})
    check(p, errs, 'member'); expect(p.locator('.gx-msg a[href="bank.html"]').count() == 1 and not calls(p, 'gx_register'), 'school teacher on dtm.html'); ctx.close()
    br.close()
print('\n'.join('FAIL  ' + x for x in problems) if problems else 'PASS  DTM tests for other schools: 4 languages, 2 widths, sign-up, waiting, making a test, papers, admin tab'); sys.exit(bool(problems))
