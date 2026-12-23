"""University match for counsellors of other schools: match.html (match.js) and the switch on bank.html#guests (bank-guests.js), sql/182.
Invented names only (the repository is public). Signed out → sign-up → waiting → approved but off → on: add a student (certificates, averages),
add a university from the list, run the match (the Edge Function is pretended), save a category. Admin: switch on/off. 4 languages, 360 px and
1280 px, no JS errors, no raw keys. Usage: CHROME=/usr/bin/google-chrome python3 portal/tests/ui/check_match_guests.py [output folder]"""
import http.server, json, os, re, socketserver, sys, threading
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-match'
os.makedirs(OUT, exist_ok=True)
FAKE = open(os.path.join(HERE, 'fake-supabase.js'), encoding='utf-8').read()
RPC = r"""
window.__G = window.__G || { out: false, state: 'none', students: [], left: 5 };
Object.defineProperty(window, 'supabase', { configurable: true, get() { return this.__sbx; }, set(v) {
  const mk = v.createClient; this.__sbx = { createClient: (...a) => { const c = mk(...a), G = window.__G, au = c.auth, gs = au.getSession, si = au.signInWithPassword;
    au.getSession = async () => G.out ? { data: { session: null } } : gs();
    au.signInWithPassword = async (x) => { const r = await si(x); if (!r.error) G.out = false; return r; };
    au.signOut = async () => { G.out = true; return {}; };
    au.signUp = async (x) => { window.__RPC = (window.__RPC || []).concat([{ name: 'auth.signUp', a: x }]); return { data: { user: { id: 'n' }, session: null }, error: null }; };
    return c; } }; } });
const UNIS = [{ id: 1, name: 'Sınaq University <b>One</b>', country: 'Testland', city: 'Testville', req: true, deadline: '2027-01-15' }, { id: 2, name: 'Other College', country: 'Elsewhere', city: null, req: false, deadline: null }];
const facts = (s) => ({ grade: s.grade, certificates: s.certs, averages: s.avgs, note: s.note, applications: s.apps.map(a => ({ id: a.id, university: UNIS.find(u => u.id === a.university_id).name, country: 'Testland', program: a.program, intake_year: a.intake_year,
  deadline: a.university_id === 1 ? '2027-01-15' : null, now_category: a.category, requirements: a.university_id === 1 ? { ielts_min: 6.5, tests: 'SAT' } : {} })) });
window.__RPCFN = {
  gm_home: () => { const G = window.__G; return G.state !== 'ok' ? { state: G.state, account: G.state === 'none' ? null : { school: 'Sınaq mektebi №1', full_name: 'Sınaqova Gúlnara' } }
    : { state: 'ok', account: { school: 'Sınaq mektebi №1', full_name: 'Sınaqova Gúlnara' }, day_left: G.left, per_day: 5, students: G.students.map(s => ({ ...s, facts: facts(s), runs: s.last ? 1 : 0 })) }; },
  gx_register: () => { window.__G.state = 'waiting'; return null; },
  gm_unis: () => UNIS,
  gm_student_save: (a) => { const G = window.__G; if (a.p_id) { Object.assign(G.students.find(s => s.id === a.p_id), { label: a.p_label.trim(), grade: a.p_grade, certs: a.p_certs, avgs: a.p_avgs, note: a.p_note }); return a.p_id; }
    G.students.push({ id: 11, label: a.p_label.trim(), grade: a.p_grade, certs: a.p_certs, avgs: a.p_avgs, note: a.p_note, apps: [], last: null }); return 11; },
  gm_student_delete: (a) => { window.__G.students = window.__G.students.filter(s => s.id !== a.p_id); return true; },
  gm_app_add: (a) => { const s = window.__G.students.find(s => s.id === a.p_student); if (s.apps.some(x => x.university_id === a.p_university)) throw new Error('already in the list'); s.apps.push({ id: 100 + s.apps.length, university_id: a.p_university, program: a.p_program, intake_year: a.p_year, category: null }); return 100; },
  gm_app_delete: (a) => { window.__G.students.forEach(s => { s.apps = s.apps.filter(x => x.id !== a.p_id); }); return true; },
  gm_apply: (a) => { window.__G.students.forEach(s => s.apps.forEach(x => { if (x.id === a.p_app) x.category = a.p_category; })); return true; },
  gx_admin: () => ({ settings: { trial: '30', per_day: '5', max_copies: '200', pay_text: '', match_per_day: '5' }, accounts: window.__GA }),
  gx_match_set: (a) => { window.__GA.find(x => x.id === a.p_profile).match_on = a.p_on; return null; },
  gx_admin_set: (a) => { const x = window.__GA.find(x => x.id === a.p_profile); x.status = a.p_status; if (x.match_asked) x.match_on = true; return null; }, menu_counts: () => ({ guests: window.__GA.filter(x => x.status === 'waiting').length }), gx_admin_settings: () => null, qb_access: () => [{ subject: 'ma', lang: '' }], qb_overview: () => [], qb_list: () => [], qx_list: () => [],
};
window.__GA = [{ id: 'g1', full_name: 'Sınaqova <i>Gúlnara</i>', school: 'Sınaq mektebi №1', region: 'Nókis', phone: null, email: 'g@example.com', status: 'approved', credits: 0, note: null, created_at: '2026-12-18T08:00:00Z', tests: 0, used: 0, paid: 0, match_on: false, match_students: 0, match_runs: 0, match_cost: 0 },
  { id: 'g2', full_name: 'Úlgiyev Bekbol', school: 'Úlgi mektebi', region: null, phone: null, email: 'b@example.com', status: 'waiting', credits: 0, note: null, created_at: '2026-12-17T08:00:00Z', tests: 0, used: 0, paid: 0, match_on: false, match_asked: true, match_students: 0, match_runs: 0, match_cost: 0 }];
// the Edge Function: the page's fetch to /functions/v1/essay-coach is answered here
const _fetch = window.fetch;
window.fetch = async (url, o) => {
  if (String(url).includes('/functions/v1/essay-coach')) {
    const b = JSON.parse(o.body); window.__RPC = (window.__RPC || []).concat([{ name: 'fn.match', a: b }]);
    const s = window.__G.students.find(s => s.id === b.student);
    s.last = { id: 5, created_at: '2026-12-23T10:00:00Z', model: b.model || 'claude-haiku-5-5', lang: b.lang, result: { summary: 'Balanced <b>list</b>.', profile: 'Strong maths, no IELTS yet.',
      apps: s.apps.map((a, i) => ({ id: a.id, fit: i === 0 ? 'reach' : 'unknown', why: 'IELTS 6.5 is required.', missing: i === 0 ? ['IELTS 6.5'] : [], next: 'Book IELTS before 15.01.2027' })), gaps: ['Add a safety university'] } };
    return new Response(JSON.stringify({ ok: true, id: 5, result: s.last.result }), { status: 200, headers: { 'Content-Type': 'application/json' } });
  }
  return _fetch(url, o);
};
"""
class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
srv = socketserver.TCPServer(('127.0.0.1', 0), Quiet); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{port}/portal/'
problems = []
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
    raw = sorted(set(re.findall(r'\b(?:gm|gx|um|ec|qb)_[a-z_0-9]+\b', txt)))
    if raw: problems.append(f'{label}: untranslated keys {raw}')
    if 'undefined' in txt or 'NaN' in txt or '[object' in txt: problems.append(f'{label}: "undefined", "NaN" or "[object" on the page')

with sync_playwright() as pw:
    br = pw.chromium.launch(**({'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}))
    for lang in ('kaa', 'en', 'uz', 'ru'):
        for width in (360, 1280):
            L = f'{lang} {width}'
            # 1. signed out → sign up (gx_school + gm_match in the metadata, link back to match.html)
            ctx, p, errs = open_page(br, lang, width, 'match.html', 'pending', {'out': True, 'state': 'none', 'students': [], 'left': 5})
            check(p, errs, f'out {L}'); expect(p.locator('.gx-steps li').count() == 4 and p.is_hidden('#gmOut'), f'{L}: intro')
            p.screenshot(path=f'{OUT}/out-{lang}-{width}.png', full_page=True)
            p.click('[data-m=up]'); p.wait_for_timeout(150); p.fill('#fN', 'Sınaqova Gúlnara'); p.fill('#fS', 'Sınaq mektebi №1'); p.fill('#fE', 'G@Example.com'); p.fill('#fW', 'long-enough-1')
            p.click('.gx-go'); p.wait_for_timeout(300); check(p, errs, f'signed up {L}')
            s = calls(p, 'auth.signUp'); expect(len(s) == 1 and s[0]['email'] == 'g@example.com' and s[0]['options']['data']['gx_school'] == 'Sınaq mektebi №1' and s[0]['options']['data']['gm_match'] is True
                   and s[0]['options']['emailRedirectTo'].endswith('/portal/match.html'), f'{L}: sign-up {s}')
            # back from the e-mail link: the details are registered, then "waiting"
            p.evaluate("window.__USER_EXTRA = { user_metadata: { full_name: 'Sınaqova Gúlnara', gx_school: 'Sınaq mektebi №1', gx_region: 'Nókis', phone: '' } }")
            p.fill('#fE', 'g@example.com'); p.fill('#fW', 'test-password'); p.click('.gx-go'); p.wait_for_timeout(500); check(p, errs, f'waiting {L}')
            expect(len(calls(p, 'gx_register')) == 1 and calls(p, 'gx_register')[0]['p_match'] is True and p.locator('.gx-msg').count() == 1 and 'Sınaq mektebi' in p.inner_text('#view'), f'{L}: waiting card'); ctx.close()
            # 2. approved but the match is off
            ctx, p, errs = open_page(br, lang, width, 'match.html', 'guest', {'out': False, 'state': 'off', 'students': [], 'left': 5})
            check(p, errs, f'off {L}'); expect(p.locator('.gx-msg').count() == 1 and p.locator('[data-gm=add]').count() == 0, f'{L}: off card'); p.screenshot(path=f'{OUT}/off-{lang}-{width}.png'); ctx.close()
            # 3. on: empty, add a student with certificates and averages
            ctx, p, errs = open_page(br, lang, width, 'match.html', 'guest', {'out': False, 'state': 'ok', 'students': [], 'left': 5})
            check(p, errs, f'empty {L}'); expect(p.locator('[data-gm=add]').count() == 1 and p.locator('.gm-st').count() == 0 and 'Sınaq mektebi' in p.inner_text('#view'), f'{L}: empty list')
            p.click('[data-gm=add]'); p.wait_for_timeout(200); check(p, errs, f'form {L}')
            p.click('.gm-dlg [data-ok]'); p.wait_for_timeout(150); expect(p.is_visible('.gm-dlg .ask-err'), f'{L}: empty label accepted')
            p.fill('.gm-dlg [name=lb]', ' Sınaqova Aygúl '); p.select_option('.gm-dlg [name=gr]', '11')
            p.click('.gm-dlg [data-addc]'); p.click('.gm-dlg [data-addc]'); p.wait_for_timeout(100)
            rows = p.locator('.gm-dlg [data-cert]'); expect(rows.count() == 2 and rows.first.locator('[name=cs]').is_hidden() and rows.first.locator('[name=cr]').is_visible(), f'{L}: IELTS row shows a score box only')
            rows.first.locator('[name=cr]').fill('7.0'); rows.nth(1).locator('select').select_option('National subject certificate'); p.wait_for_timeout(50)
            expect(rows.nth(1).locator('[name=cs]').is_visible() and rows.nth(1).locator('[name=cl]').is_visible() and rows.nth(1).locator('[name=cr]').is_hidden(), f'{L}: subject certificate row shows subject + level')
            rows.nth(1).locator('[name=cs]').fill('Maths'); rows.nth(1).locator('[name=cl]').fill('B+')
            p.click('.gm-dlg [data-adda]'); p.fill('.gm-dlg [data-avg] [name=as]', 'Maths'); p.fill('.gm-dlg [data-avg] [name=aa]', '9.2'); p.fill('.gm-dlg [name=nt]', 'wants engineering')
            p.screenshot(path=f'{OUT}/form-{lang}-{width}.png'); p.click('.gm-dlg [data-ok]'); p.wait_for_timeout(500); check(p, errs, f'saved {L}')
            sv = calls(p, 'gm_student_save'); expect(len(sv) == 1 and sv[0]['p_label'] == ' Sınaqova Aygúl ' and sv[0]['p_grade'] == 11 and sv[0]['p_certs'] == [{'type': 'IELTS', 'subject': None, 'level': None, 'result': '7.0'}, {'type': 'National subject certificate', 'subject': 'Maths', 'level': 'B+', 'result': None}]
                   and sv[0]['p_avgs'] == [{'subject': 'Maths', 'avg10': '9.2'}] and sv[0]['p_note'] == 'wants engineering', f'{L}: save {sv}')
            expect(p.locator('.gm-st').count() == 1 and p.locator('.gm-st[open]').count() == 1 and p.locator('.um-tags li').count() == 2 and p.locator('[data-gm=go]').count() == 0, f'{L}: student card, no run button without universities')
            # 4. add a university from the school's list (search, pick), the second one too
            p.click('[data-gm=uni]'); p.wait_for_timeout(250); check(p, errs, f'uni dialog {L}')
            expect(p.locator('.gm-u').count() == 2 and '<b>One</b>' in p.inner_text('.gm-ulist'), f'{L}: university list or escaping')
            p.fill('#gmQ', 'other'); p.wait_for_timeout(100); expect(p.locator('.gm-u').count() == 1, f'{L}: search')
            p.click('.gm-dlg [data-ok]'); p.wait_for_timeout(150); expect(p.is_visible('.gm-dlg .ask-err'), f'{L}: saving without a pick')
            p.fill('#gmQ', ''); p.wait_for_timeout(100); p.locator('.gm-u').first.click(); p.fill('.gm-dlg [name=pg]', 'Engineering'); p.click('.gm-dlg [data-ok]'); p.wait_for_timeout(500); check(p, errs, f'uni added {L}')
            ad = calls(p, 'gm_app_add'); expect(ad == [{'p_student': 11, 'p_university': 1, 'p_program': 'Engineering', 'p_year': 2027}] or (len(ad) == 1 and ad[0]['p_university'] == 1), f'{L}: add {ad}')
            p.click('[data-gm=uni]'); p.wait_for_timeout(250); p.locator('.gm-u').nth(1).click(); p.click('.gm-dlg [data-ok]'); p.wait_for_timeout(500)
            expect(p.locator('.gm-app').count() == 2 and p.locator('[data-gm=go]').count() == 1 and 'IELTS 6.5' in p.inner_text('.gm-st'), f'{L}: two universities with requirements')
            p.click('[data-gm=uni]'); p.wait_for_timeout(250); p.locator('.gm-u').first.click(); p.click('.gm-dlg [data-ok]'); p.wait_for_timeout(300)
            expect(p.is_visible('.gm-dlg .ask-err'), f'{L}: the same university twice is not refused'); p.click('.gm-dlg [data-close]'); p.wait_for_timeout(100)
            # 5. run the match (pretended Edge Function), result, save a category
            p.click('[data-gm-lang="en"]'); p.wait_for_timeout(100); p.click('[data-gm=go]'); p.wait_for_timeout(800); check(p, errs, f'run {L}')
            fn = calls(p, 'fn.match'); expect(fn == [{'action': 'match', 'guest': True, 'student': 11, 'lang': 'en', 'model': None}], f'{L}: function call {fn}')
            expect(p.locator('.gm-sum').count() == 1 and '<b>list</b>' in p.inner_text('.gm-sum') and p.locator('.gm-res').count() == 2 and p.locator('.um-miss li').count() == 1 and p.locator('.gm-gaps li').count() == 1, f'{L}: result drawn')
            expect(p.locator('[data-gm=save]').count() == 1, f'{L}: one save button (unknown has none)')
            p.screenshot(path=f'{OUT}/result-{lang}-{width}.png', full_page=True)
            p.click('[data-gm=save]'); p.wait_for_timeout(500); check(p, errs, f'apply {L}')
            expect(calls(p, 'gm_apply') == [{'p_app': 100, 'p_category': 'reach'}] and p.locator('[data-gm=save]').count() == 0 and p.locator('.gm-app .um-fit').count() == 1, f'{L}: category saved')
            # 6. remove a university, edit, delete the student
            p.locator('[data-gm=unidel]').nth(1).click(); p.wait_for_timeout(150); p.click('dialog.ask button[value="1"]'); p.wait_for_timeout(400)
            expect(calls(p, 'gm_app_delete') == [{'p_id': 101}] and p.locator('.gm-app').count() == 1, f'{L}: university removed')
            p.click('[data-gm=edit]'); p.wait_for_timeout(200); expect(p.input_value('.gm-dlg [name=lb]') == 'Sınaqova Aygúl' and p.locator('.gm-dlg [data-cert]').count() == 2 and p.locator('.gm-dlg [data-avg]').count() == 1, f'{L}: edit form filled')
            p.locator('.gm-dlg [data-cert] [data-rm]').first.click(); p.click('.gm-dlg [data-ok]'); p.wait_for_timeout(400)
            sv = calls(p, 'gm_student_save'); expect(len(sv) == 2 and sv[1]['p_id'] == 11 and len(sv[1]['p_certs']) == 1, f'{L}: edit saved {sv[-1:]}')
            p.click('[data-gm=del]'); p.wait_for_timeout(150); p.click('dialog.ask button[value="1"]'); p.wait_for_timeout(400)
            expect(calls(p, 'gm_student_delete') == [{'p_id': 11}] and p.locator('.gm-st').count() == 0, f'{L}: student deleted')
            p.click('#gmOut'); p.wait_for_timeout(300); expect(p.locator('.gx-steps').count() == 1, f'{L}: log out'); ctx.close()
            # 7. admin: the switch on bank.html#guests
            ctx, p, errs = open_page(br, lang, width, 'guests.html', 'admin', {})
            check(p, errs, f'admin {L}'); expect(p.locator('.qb-grow').count() == 2 and p.locator('[data-a=match]').count() == 1 and 'match.html' in p.inner_text('#view'), f'{L}: admin list, one switch (approved only), link')
            p.click('[data-a=match]'); p.wait_for_timeout(150); p.click('dialog.ask button[value="1"]'); p.wait_for_timeout(400); check(p, errs, f'switch {L}')
            expect(calls(p, 'gx_match_set') == [{'p_profile': 'g1', 'p_on': True}], f'{L}: switch on {calls(p, "gx_match_set")}')
            p.screenshot(path=f'{OUT}/admin-{lang}-{width}.png', full_page=True)
            p.click('[data-a=match]'); p.wait_for_timeout(400); expect(calls(p, 'gx_match_set')[-1] == {'p_profile': 'g1', 'p_on': False}, f'{L}: switch off without a question')
            expect(p.locator('#nav a[href="guests.html"]').count() == 1, f'{L}: menu item')
            p.click('[data-g=g2] [data-a=approved]'); p.wait_for_timeout(150); expect('Claude API' in p.inner_text('dialog.ask'), f'{L}: approval says the match is switched on')
            p.click('dialog.ask button[value="1"]'); p.wait_for_timeout(400); check(p, errs, f'approve {L}')
            expect(calls(p, 'gx_admin_set') == [{'p_profile': 'g2', 'p_status': 'approved'}] and p.locator('[data-g=g2] [data-a=match]').count() == 1, f'{L}: approved in one step')
            p.goto(BASE + 'bank.html#guests'); p.wait_for_timeout(900); expect(p.url.endswith('guests.html'), f'{L}: old address {p.url}'); ctx.close()
    # a school teacher who opens match.html is sent to the portal
    ctx, p, errs = open_page(br, 'uz', 1280, 'match.html', 'teacher', {'out': False, 'state': 'member', 'students': [], 'left': 0})
    check(p, errs, 'member'); expect(p.locator('.gx-msg a[href="dashboard.html"]').count() == 1, 'school teacher on match.html'); ctx.close()
    br.close()
print('\n'.join('FAIL  ' + x for x in problems) if problems else 'PASS  university match for other schools: 4 languages, 2 widths, sign-up, off, students, universities, run, save, admin switch'); sys.exit(bool(problems))
