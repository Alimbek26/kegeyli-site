"""Lesson observations (portal/observe.html, sql/53) in headless Chrome with fake-supabase.js and invented people.
Checks: every tab for the admin (observer) and an observed teacher in 4 languages at 360 and 1280 px (no JS errors, no
untranslated keys, no sideways scroll); the admin records an observation (empty form refused, scores and time on task
sent), opens a teacher, filters the log, adds an observer; the teacher sees only "My lessons", the visit is marked seen
and the reply is sent.
Usage: python3 portal/tests/ui/check_observe.py [output folder]"""
import http.server, json, os, re, socketserver, sys, threading
from datetime import date, timedelta
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-observe'
os.makedirs(OUT, exist_ok=True)
FAKE = open(os.path.join(HERE, 'fake-supabase.js'), encoding='utf-8').read()
ADM, TCH = '00000000-0000-0000-0000-0000000000a1', '00000000-0000-0000-0000-0000000000c1'
problems = []
D = lambda n: (date.today() + timedelta(days=n)).isoformat()
TEACHERS = [
  {'slug': 'mugallimova-gulnara', 'full_name': 'Muǵallimova Gúlnara', 'subject': 'Matematika', 'kind': 'teacher', 'position': None, 'profile_id': TCH},
  {'slug': 'fizikov-bekbol', 'full_name': 'FIZIKOV BEKBOL', 'subject': 'Fizika', 'kind': 'teacher', 'position': None, 'profile_id': None},
  {'slug': 'ximiyaeva-zarina', 'full_name': 'Ximiyaeva Zarina', 'subject': 'Ximiya', 'kind': 'teacher', 'position': None, 'profile_id': None},
  {'slug': 'basshi-orinbasar', 'full_name': 'Basshı Orınbasar', 'subject': None, 'kind': 'leader', 'position': 'Orınbasar', 'profile_id': None},
]
def obs(i, slug, days, base, disc=True, reply=None, seen=True):
    sc = {k: max(1, min(4, base + ((i + j) % 3) - 1)) for j, k in enumerate(['A1','A2','A3','B1','B2','B3','C1','C2','C3','C4','D1','D2','D3'])}
    sc['C4'] = 0 if i % 2 else sc['C4']
    return {'id': 100 + i, 'teacher_slug': slug, 'observer_id': ADM, 'observed_on': D(days), 'class_name': '9-A', 'subject': 'Matematika', 'visit_type': ['formal', 'walk', 'peer'][i % 3],
            'scores': sc, 'on_task': [70 + i, 85, 90], 'strengths': 'Maqset taxtada jazılǵan.', 'grow': 'Ashıq sorawlar az.', 'next_step': 'Úsh «Nege?» sorawın tayarlań.',
            'follow_up': D(5) if i == 5 else None, 'discussed': disc, 'teacher_reply': reply, 'replied_at': '2026-12-01T10:00:00Z' if reply else None,
            'seen_at': '2026-12-01T09:00:00Z' if seen else None, 'created_at': '2026-12-01T08:00:00Z'}
OBS = [obs(0, 'mugallimova-gulnara', -60, 2), obs(1, 'fizikov-bekbol', -45, 3), obs(2, 'mugallimova-gulnara', -30, 3, reply='Raxmet!'),
       obs(3, 'ximiyaeva-zarina', -20, 2), obs(4, 'fizikov-bekbol', -10, 2, disc=False), obs(5, 'mugallimova-gulnara', -2, 3, seen=False)]

RPC = r"""
window.__RPCFN = (function () {
  const role = window.__ROLE;
  return {
    obs_is_observer: () => role === 'admin',
    obs_my_slugs: () => role === 'teacher' ? ['mugallimova-gulnara'] : [],
    obs_seen: () => null, obs_reply: () => null,
    member_cards: (a) => a.ids.map(id => ({ id, full_name: id.endsWith('a1') ? 'Alimbek Jumamuratov' : 'Oqıtıwshıev Bekbol', role: 'teacher' }))
  };
})();"""

class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), Quiet); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{port}/portal/'

def open_page(br, lang, role, width, hash=''):
    ctx = br.new_context(viewport={'width': width, 'height': 860}, device_scale_factor=1, is_mobile=width <= 420, has_touch=width <= 420)
    mineonly = [o for o in OBS if o['teacher_slug'] == 'mugallimova-gulnara']
    data = {'notifications': [], 'teachers': TEACHERS, 'obs_staff': [{'profile_id': '00000000-0000-0000-0000-0000000000c2', 'created_at': '2026-12-01T10:00:00Z'}],
            'lesson_observations': OBS if role == 'admin' else mineonly}
    ctx.add_init_script(f"window.__DATA = {json.dumps(data)}; window.__ROLE = '{role}'; localStorage.setItem('portal-lang', '{lang}');" + RPC)
    ctx.route(re.compile(r'https://cdn\.jsdelivr\.net/npm/@supabase/.*'), lambda r: r.fulfill(body=FAKE, content_type='application/javascript'))
    ctx.route(re.compile(r'https://fonts\.(googleapis|gstatic)\.com/.*'), lambda r: r.abort())
    p = ctx.new_page(); errs = []
    p.on('pageerror', lambda e: errs.append(str(e)))
    p.on('console', lambda m: m.type == 'error' and 'net::ERR' not in m.text and errs.append(m.text))
    p.goto(BASE + 'observe.html' + hash); p.wait_for_timeout(600)
    return ctx, p, errs

def check(p, errs, label):
    if errs: problems.append(f'{label}: JS error {errs}')
    sw = p.evaluate('document.documentElement.scrollWidth'); vw = p.evaluate('innerWidth')
    if sw > vw + 1: problems.append(f'{label}: page is {sw}px wide on a {vw}px screen (sideways scroll)')
    raw = sorted(set(re.findall(r'\b(?:ob|tk_n)_[a-z0-9_]+\b', p.evaluate('document.body.innerText'))))
    if raw: problems.append(f'{label}: untranslated keys {raw}')
def expect(c, m):
    if not c: problems.append(m)
rpcs = lambda p, name: p.evaluate(f'(window.__RPC || []).filter(x => x.name === "{name}").map(x => x.a)')
writes = lambda p: p.evaluate('window.__WRITES || []')
tabs_of = lambda p: p.eval_on_selector_all('#tabs a', 'as => as.map(a => a.getAttribute("href").slice(1))')

with sync_playwright() as pw:
    br = pw.chromium.launch(**({'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}))
    want = {'admin': ['overview', 'new', 'teachers', 'log', 'rubric', 'staff'], 'teacher': ['my', 'rubric']}
    for lang in ('kaa', 'en', 'uz', 'ru'):
        for width in (360, 1280):
            for role, tabs in want.items():
                ctx, p, errs = open_page(br, lang, role, width)
                expect(tabs_of(p) == tabs, f'{lang} {role}: tabs {tabs_of(p)}, want {tabs}')
                expect('observe.html' in (p.get_attribute('#nav a.active', 'href') or ''), f'{lang} {role}: menu item not active')
                for tab in tabs + (['t:mugallimova-gulnara', 'o102'] if role == 'admin' else ['o105']):
                    p.goto(BASE + 'observe.html#' + tab); p.wait_for_timeout(300)
                    check(p, errs, f'{role} {tab} {lang} {width}')
                    if lang in ('kaa', 'en'): p.screenshot(path=f'{OUT}/{role}-{tab.replace(":", "_")}-{lang}-{width}.png', full_page=True)
                ctx.close()

    # admin: overview numbers, new observation, log filter, add observer
    ctx, p, errs = open_page(br, 'en', 'admin', 1280)
    expect(len(p.query_selector_all('.ob-heat tbody tr')) == 3, 'overview: 3 teachers in the heatmap')
    expect('Not discussed' in p.inner_text('#view') or 'not discussed' in p.inner_text('#view'), 'overview: the undiscussed observation should be listed')
    p.goto(BASE + 'observe.html#new'); p.wait_for_timeout(300)
    p.click('#fSave'); p.wait_for_timeout(200)
    expect(p.is_visible('#fErr') and not writes(p), 'form: saving an empty form should show an error')
    p.select_option('#fT', 'fizikov-bekbol'); p.wait_for_timeout(100)
    expect(p.input_value('#fS') == 'Fizika', 'form: subject should fill from the teacher')
    p.fill('#fC', '10-B')
    p.click('[data-sc="A1"][data-v="3"]'); p.click('[data-sc="C2"][data-v="1"]'); p.click('[data-sc="C4"][data-v="0"]')
    expect('2.0' in p.inner_text('#sum'), f'form: live average of 3 and 1 should be 2.0: {p.inner_text("#sum")}')
    p.fill('#fR1', '60'); p.dispatch_event('#fR1', 'input')
    p.fill('#fN', 'Plan three open questions')
    p.screenshot(path=f'{OUT}/admin-form-filled-en.png', full_page=True)
    p.click('#fSave'); p.wait_for_timeout(500)
    ins = [w for w in writes(p) if w['name'] == 'lesson_observations' and w['op'] == 'insert']
    v = ins[0]['v'] if ins else {}
    expect(v.get('teacher_slug') == 'fizikov-bekbol' and v.get('scores') == {'A1': 3, 'C2': 1, 'C4': 0} and v.get('on_task') == [60]
           and v.get('class_name') == '10-B' and v.get('next_step') == 'Plan three open questions' and v.get('observed_on') == D(0), f'insert wrong: {v}')
    p.goto(BASE + 'observe.html#log'); p.wait_for_timeout(300)
    expect(len(p.query_selector_all('.ob-table tbody tr')) == 6, 'log: 6 rows')
    p.select_option('#lT', 'fizikov-bekbol'); p.wait_for_timeout(200)
    expect(len(p.query_selector_all('.ob-table tbody tr')) == 2, 'log: teacher filter should leave 2')
    p.goto(BASE + 'observe.html#staff'); p.wait_for_timeout(300)
    p.fill('#sQ', 'usta'); p.wait_for_timeout(400)
    p.click('#sRes [data-add]'); p.wait_for_timeout(300)
    add = [w for w in writes(p) if w['name'] == 'obs_staff' and w['op'] == 'insert']
    expect(add and add[0]['v']['profile_id'] == '00000000-0000-0000-0000-0000000000c3', f'add observer wrong: {add}')
    check(p, errs, 'admin flow'); ctx.close()

    # teacher: sees own, marks seen, replies; cannot see the overview
    ctx, p, errs = open_page(br, 'kaa', 'teacher', 360)
    expect(len(p.query_selector_all('.ob-cards .ob-tc')) == 3, 'teacher: 3 own observations')
    expect(p.query_selector('.ob-tc .badge.new') is not None, 'teacher: the unseen one is marked new')
    p.goto(BASE + 'observe.html#overview'); p.wait_for_timeout(300)
    expect(tabs_of(p) == ['my', 'rubric'] and p.query_selector('.ob-heat') is None, 'teacher: no overview for a teacher')
    p.goto(BASE + 'observe.html#o105'); p.wait_for_timeout(400)
    expect(rpcs(p, 'obs_seen') == [{'p_id': 105}], f'teacher: seen not sent: {rpcs(p, "obs_seen")}')
    expect(p.query_selector('#oDel') is None and p.query_selector('a[href="#e105"]') is None, 'teacher: no edit or delete')
    p.fill('#rTx', 'Raxmet, sınap kóremen'); p.click('#rGo'); p.wait_for_timeout(300)
    expect(rpcs(p, 'obs_reply') == [{'p_id': 105, 'p_text': 'Raxmet, sınap kóremen'}], f'teacher: reply wrong: {rpcs(p, "obs_reply")}')
    p.screenshot(path=f'{OUT}/teacher-reply-kaa-360.png', full_page=True)
    check(p, errs, 'teacher flow'); ctx.close()
    br.close()

print('\n'.join('FAIL  ' + x for x in problems) if problems else 'PASS  observe page: all roles, 4 languages, 2 widths, flows')
sys.exit(1 if problems else 0)
