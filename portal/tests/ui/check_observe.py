"""Lesson observations (portal/observe.html, sql/53 + 54) in headless Chrome with fake-supabase.js and invented people.
Checks: every tab for the admin (observer) and an observed teacher in 4 languages at 360 and 1280 px (no JS errors, no
untranslated keys, no sideways scroll); the admin records an observation from the timetable (teacher matched by name),
with evidence notes and an earlier next step marked; plans a visit on a lesson from the timetable, fills a month
automatically (every visit on a real lesson) and repairs visits without a lesson or on a missed day; sees the pair
comparison; makes the monthly report as Word (opened with python-docx) and PDF; saves an observation offline and it is
sent when the internet comes back. The teacher sees only "My lessons", rates the lesson before seeing the scores, replies.
Installable app: the install button, card and sheet (steps without a browser offer, one button with it), opening with
the database unreachable (saved teacher list, a new observation is kept on the phone), and the real service worker:
the page opens with the network switched off. MAKE_APP_SHOTS=1 also renews the pictures in portal/app/ for the manifest.
Needs pdf-lib + fontkit copies: npm i --prefix /tmp/pdflib pdf-lib@1.17.1 @pdf-lib/fontkit@1.1.1, and python-docx.
Usage: python3 portal/tests/ui/check_observe.py [output folder]"""
import http.server, json, os, re, socketserver, sys, threading
from datetime import date, timedelta
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-observe'
os.makedirs(OUT, exist_ok=True)
FAKE = open(os.path.join(HERE, 'fake-supabase.js'), encoding='utf-8').read()
PDFLIB = os.environ.get('PDFLIB', '/tmp/pdflib/node_modules/pdf-lib/dist/pdf-lib.esm.min.js')
FONTKIT = open(os.environ.get('FONTKIT', '/tmp/pdflib/node_modules/@pdf-lib/fontkit/dist/fontkit.umd.min.js'), encoding='utf-8').read() + '\nexport default globalThis.fontkit;'
ADM, TCH, OB2 = '00000000-0000-0000-0000-0000000000a1', '00000000-0000-0000-0000-0000000000c1', '00000000-0000-0000-0000-0000000000c2'
problems = []
D = lambda n: (date.today() + timedelta(days=n)).isoformat()
TEACHERS = [
  {'slug': 'mugallimova-gulnara', 'full_name': 'Muǵallimova Gúlnara', 'subject': 'Matematika', 'kind': 'teacher', 'position': None, 'profile_id': TCH},
  {'slug': 'fizikov-bekbol', 'full_name': 'FIZIKOV BEKBOL', 'subject': 'Fizika', 'kind': 'teacher', 'position': None, 'profile_id': None},
  {'slug': 'ximiyaeva-zarina', 'full_name': 'Ximiyaeva Zarina', 'subject': 'Ximiya', 'kind': 'teacher', 'position': None, 'profile_id': None},
  {'slug': 'inglisova-aru', 'full_name': 'Inglisova Aru', 'subject': 'Inglis tili', 'kind': 'teacher', 'position': None, 'profile_id': None},
  # same spelling as a name in the website timetable (timetable.json), to test the matching
  {'slug': 'pirimbetov-a', 'full_name': 'Pirimbetov Azamat', 'subject': 'Matematika', 'kind': 'teacher', 'position': None, 'profile_id': None},
  {'slug': 'basshi-orinbasar', 'full_name': 'Basshı Orınbasar', 'subject': None, 'kind': 'leader', 'position': 'Orınbasar', 'profile_id': None},
]
IDS = ['A1', 'A2', 'A3', 'B1', 'B2', 'B3', 'C1', 'C2', 'C3', 'C4', 'D1', 'D2', 'D3']
def obs(i, slug, days, base, disc=True, reply=None, seen=True, obsr=ADM, **kw):
    sc = {k: max(1, min(4, base + ((i + j) % 3) - 1)) for j, k in enumerate(IDS)}
    sc['C4'] = 0 if i % 2 else sc['C4']
    r = {'id': 100 + i, 'teacher_slug': slug, 'observer_id': obsr, 'observed_on': D(days), 'class_name': '9-A', 'subject': 'Matematika', 'visit_type': ['formal', 'walk', 'peer'][i % 3],
         'scores': sc, 'notes': {'C2': 'Tek 3 oqıwshı juwap berdi'} if i == 2 else {}, 'photos': [], 'lesson_no': 2, 'on_task': [70 + i, 85, 90],
         'strengths': 'Maqset taxtada jazılǵan.', 'grow': 'Ashıq sorawlar az.', 'next_step': 'Úsh «Nege?» sorawın tayarlań.', 'next_status': 'open', 'next_checked_on': None,
         'follow_up': D(5) if i == 5 else None, 'discussed': disc, 'teacher_reply': reply, 'replied_at': '2026-12-01T10:00:00Z' if reply else None, 'pair_of': None,
         'seen_at': '2026-12-01T09:00:00Z' if seen else None, 'created_at': '2026-12-01T08:00:00Z'}
    r.update(kw); return r
OBS = [obs(0, 'mugallimova-gulnara', -60, 2, next_status='done'), obs(1, 'fizikov-bekbol', -45, 3), obs(2, 'mugallimova-gulnara', -30, 3, reply='Raxmet!', next_status='partly'),
       obs(3, 'ximiyaeva-zarina', -20, 2), obs(4, 'fizikov-bekbol', -10, 2, disc=False), obs(5, 'mugallimova-gulnara', -2, 3, seen=False),
       obs(6, 'ximiyaeva-zarina', -20, 3, obsr=OB2, pair_of=103)]
SELF = [{'observation_id': 102, 'scores': {'A1': 4, 'A2': 3, 'C2': 4}, 'reflection': 'Men ózimdi jaqsı dep oyladım', 'created_at': '2026-12-01T10:00:00Z'}]
PLAN = [{'id': 1, 'observer_id': ADM, 'teacher_slug': 'inglisova-aru', 'planned_on': D(0), 'lesson_no': 3, 'class_name': '10-B', 'note': 'Tańlaw', 'done_obs': None},
        {'id': 2, 'observer_id': ADM, 'teacher_slug': 'fizikov-bekbol', 'planned_on': D(-3), 'lesson_no': 1, 'class_name': '9-A', 'note': None, 'done_obs': 104},
        # two visits the "match the plan to the timetable" button must repair: one missed, one without a lesson
        {'id': 3, 'observer_id': ADM, 'teacher_slug': 'ximiyaeva-zarina', 'planned_on': D(-2), 'lesson_no': None, 'class_name': None, 'note': None, 'done_obs': None},
        {'id': 4, 'observer_id': ADM, 'teacher_slug': 'mugallimova-gulnara', 'planned_on': D(9), 'lesson_no': None, 'class_name': None, 'note': None, 'done_obs': None}]
# invented week for portal/data/timetable.json (the real file has real names): every teacher has lessons Mon–Fri
WK = ['mon', 'tue', 'wed', 'thu', 'fri']
PTT = {'date': '01.12.2026', 'bells': [], 'subj': {'Matematika': ['Matematika', 'Mathematics', 'Matematika', 'Математика', '#000'], 'Ximiya': ['Ximiya', 'Chemistry', 'Kimyo', 'Химия', '#000']},
       'teachers': {'Mugallimova G': ['mugallimova-gulnara', []], 'Fizikov B': ['fizikov-bekbol', []], 'Ximiyaeva Z': ['ximiyaeva-zarina', []], 'Inglisova A': ['inglisova-aru', []], 'Pirimbetov A': ['pirimbetov-a', []]},
       'classes': {'9-A': {d: {'1': [['Kelajak soati', 'Mugallimova G']], '2': [['Matematika', 'Mugallimova G']], '3': [['Fizika', 'Fizikov B']], '4': [['Ximiya', 'Ximiyaeva Z']]} for d in WK},
                   '10-B': {d: {'2': [['Ximiya', 'Ximiyaeva Z']], '3': [['Inglis til', 'Inglisova A']], '5': [['Matematika', 'Pirimbetov A']]} for d in WK}}}
def weekday_from(n):
    d = date.today() + timedelta(days=n)
    while d.weekday() > 4: d += timedelta(days=1)
    return d.isoformat()

RPC = r"""
window.__RPCFN = (function () {
  const role = window.__ROLE;
  return {
    obs_is_observer: () => (localStorage.getItem('test-netdown') ? { __error: { message: 'TypeError: Failed to fetch' } } : role === 'admin'),
    obs_my_slugs: () => role === 'teacher' ? ['mugallimova-gulnara'] : [],
    obs_seen: () => null, obs_reply: () => null, obs_self_save: () => null, obs_check_step: () => null,
    member_cards: (a) => a.ids.map(id => ({ id, full_name: id.endsWith('a1') ? 'Alimbek Jumamuratov' : 'Oqıtıwshıev Bekbol', role: 'teacher' }))
  };
})();"""

class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), Quiet); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{port}/portal/'

def open_page(br, lang, role, width, hash='', sw='block', height=860, dsf=1):
    ctx = br.new_context(viewport={'width': width, 'height': height}, device_scale_factor=dsf, is_mobile=width <= 420, has_touch=width <= 420, accept_downloads=True, service_workers=sw)
    mineonly = [o for o in OBS if o['teacher_slug'] == 'mugallimova-gulnara']
    data = {'notifications': [], 'teachers': TEACHERS, 'obs_staff': [{'profile_id': OB2, 'created_at': '2026-12-01T10:00:00Z'}],
            'lesson_observations': OBS if role == 'admin' else mineonly, 'obs_self': SELF if role == 'admin' else [], 'obs_plan': PLAN if role == 'admin' else []}
    ctx.add_init_script(f"window.__DATA = {json.dumps(data)}; window.__ROLE = '{role}'; localStorage.setItem('portal-lang', '{lang}');" + RPC)
    ctx.route(re.compile(r'https://cdn\.jsdelivr\.net/npm/@supabase/.*'), lambda r: r.fulfill(body=FAKE, content_type='application/javascript'))
    ctx.route(re.compile(r'https://cdn\.jsdelivr\.net/npm/pdf-lib.*'), lambda r: r.fulfill(path=PDFLIB, content_type='application/javascript'))
    ctx.route(re.compile(r'https://cdn\.jsdelivr\.net/npm/@pdf-lib/fontkit.*'), lambda r: r.fulfill(body=FONTKIT, content_type='application/javascript'))
    ctx.route(re.compile(r'https://fonts\.(googleapis|gstatic)\.com/.*'), lambda r: r.abort())
    ctx.route(re.compile(r'.*/portal/data/timetable\.json.*'), lambda r: r.fulfill(body=json.dumps(PTT), content_type='application/json'))
    p = ctx.new_page(); errs = []
    p.on('pageerror', lambda e: errs.append(str(e)))
    p.on('console', lambda m: m.type == 'error' and 'net::ERR' not in m.text and 'Failed to load resource' not in m.text and errs.append(m.text))
    p.goto(BASE + 'observe.html' + hash); p.wait_for_timeout(700)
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
    want = {'admin': ['overview', 'new', 'plan', 'teachers', 'log', 'report', 'rubric', 'staff'], 'teacher': ['my', 'rubric']}
    for lang in ('kaa', 'en', 'uz', 'ru'):
        for width in (360, 1280):
            for role, tabs in want.items():
                ctx, p, errs = open_page(br, lang, role, width)
                expect(tabs_of(p) == tabs, f'{lang} {role}: tabs {tabs_of(p)}, want {tabs}')
                expect('observe.html' in (p.get_attribute('#nav a.active', 'href') or ''), f'{lang} {role}: menu item not active')
                for tab in tabs + (['t:mugallimova-gulnara', 'o102', 'o103'] if role == 'admin' else ['o105', 'o102']):
                    p.goto(BASE + 'observe.html#' + tab); p.wait_for_timeout(350)
                    check(p, errs, f'{role} {tab} {lang} {width}')
                    if lang in ('kaa', 'en'): p.screenshot(path=f'{OUT}/{role}-{tab.replace(":", "_")}-{lang}-{width}.png', full_page=True)
                ctx.close()

    # admin: overview, observation from the timetable, notes, earlier next step
    ctx, p, errs = open_page(br, 'en', 'admin', 1280)
    expect(len(p.query_selector_all('.ob-heat tbody tr')) == 3, 'overview: 3 teachers in the heatmap')
    expect('Observer agreement' in p.inner_text('#view'), 'overview: calibration card missing')
    p.goto(BASE + 'observe.html#new'); p.wait_for_timeout(500)
    p.select_option('#ttDay', '1'); p.wait_for_timeout(100); p.select_option('#ttNo', '2'); p.wait_for_timeout(300)
    chips = p.eval_on_selector_all('.ob-tt-c', 'cs => cs.map(c => c.innerText.replace(/\\n/g, " | "))')
    ten_a = [i for i, c in enumerate(chips) if c.startswith('10-A') and 'Pirimbetov' in c]
    expect(ten_a, f'timetable: 10-A lesson 2 with Pirimbetov expected: {chips[:6]}')
    if ten_a:
        p.click(f'.ob-tt-c[data-tt="{ten_a[0]}"]'); p.wait_for_timeout(300)
        expect(p.input_value('#fT') == 'pirimbetov-a' and p.input_value('#fC') == '10-A' and p.input_value('#fL') == '2' and p.input_value('#fS') == 'Matematika',
               f'timetable: form not filled: {p.input_value("#fT")} {p.input_value("#fC")} {p.input_value("#fL")}')
    p.select_option('#fT', 'fizikov-bekbol'); p.wait_for_timeout(200)
    expect(len(p.query_selector_all('.ob-prev-r')) == 2, 'form: 2 earlier open next steps of this teacher expected')
    p.click('[data-chk="104"][data-v="done"]'); p.wait_for_timeout(100)
    p.click('[data-sc="A1"][data-v="3"]'); p.click('[data-sc="C2"][data-v="1"]'); p.click('[data-sc="C4"][data-v="0"]')
    p.click('[data-nt="C2"]'); p.fill('[data-note="C2"]', 'Only yes/no questions')
    expect('2.0' in p.inner_text('#sum'), f'form: live average of 3 and 1 should be 2.0: {p.inner_text("#sum")}')
    p.fill('#fR1', '60'); p.dispatch_event('#fR1', 'input')
    p.fill('#fN', 'Plan three open questions')
    p.screenshot(path=f'{OUT}/admin-form-filled-en.png', full_page=True)
    p.click('#fSave'); p.wait_for_timeout(600)
    ins = [w for w in writes(p) if w['name'] == 'lesson_observations' and w['op'] == 'insert']
    v = ins[0]['v'] if ins else {}
    expect(v.get('teacher_slug') == 'fizikov-bekbol' and v.get('scores') == {'A1': 3, 'C2': 1, 'C4': 0} and v.get('on_task') == [60] and v.get('lesson_no') == 2
           and v.get('class_name') == '10-A' and v.get('notes') == {'C2': 'Only yes/no questions'} and str(v.get('client_key', '')).startswith('k') and v.get('observed_on') == D(0), f'insert wrong: {v}')
    chk = rpcs(p, 'obs_check_step')
    expect(chk and chk[0]['p_id'] == 104 and chk[0]['p_status'] == 'done' and chk[0]['p_in'], f'next step check wrong: {chk}')
    # observation page: self-rating comparison, evidence, next step buttons, pair
    p.goto(BASE + 'observe.html#o102'); p.wait_for_timeout(400)
    expect(p.query_selector('.ob-cmp') is not None and 'Teacher self-rating' in p.inner_text('#view'), 'obs: self-rating comparison missing')
    expect(p.query_selector('.ob-evi') is not None, 'obs: evidence note missing')
    p.click('[data-step="done"]'); p.wait_for_timeout(300)
    expect(any(x['p_id'] == 102 and x['p_status'] == 'done' for x in rpcs(p, 'obs_check_step')), 'obs: marking the next step not sent')
    p.goto(BASE + 'observe.html#o103'); p.wait_for_timeout(400)
    expect('Second observer' in p.inner_text('#view') and p.query_selector('.ob-agree') is not None, 'obs: pair comparison missing')
    # plan: add, auto-fill
    p.goto(BASE + 'observe.html#plan'); p.wait_for_timeout(400)
    expect(p.query_selector('.ob-pday.today') is not None, 'plan: today\'s planned visit missing')
    # the plan knows two visits have no real lesson; one button repairs them (new day for the missed one, lesson for both)
    expect(p.query_selector('#pFix') is not None, 'plan: no "match the plan to the timetable" notice for visits without a lesson')
    if p.query_selector('#pFix'):
        p.click('#pFix'); p.wait_for_timeout(300)
        expect(len(p.query_selector_all('#fxPrev li')) == 2 and len(p.query_selector_all('#fxPrev li.mv')) == 1, f'plan repair: preview wrong: {p.inner_text("#fxPrev")}')
        p.screenshot(path=f'{OUT}/admin-planfix-en.png')
        p.click('#fxOk'); p.wait_for_timeout(500)
        up = [w['v'] for w in writes(p) if w['name'] == 'obs_plan' and w['op'] == 'update' and 'planned_on' in w['v']]
        expect(len(up) == 2 and all(u['lesson_no'] and u['class_name'] and date.fromisoformat(u['planned_on']).weekday() < 5 for u in up), f'plan repair: saved rows wrong: {up}')
        expect(any(u['planned_on'] == D(9) or date.fromisoformat(D(9)).weekday() > 4 for u in up) and all(u['planned_on'] > D(0) for u in up), f'plan repair: days wrong: {up}')
        expect(all(u['lesson_no'] != 1 for u in up), f'plan repair: the class hour was chosen although a subject lesson is free: {up}')
    p.goto(BASE + 'observe.html#plan'); p.wait_for_timeout(300)
    # a single visit: the teacher's lessons on the chosen day are offered; one click fills lesson and class
    day3 = weekday_from(3)
    p.click('#pAdd'); p.wait_for_timeout(200)
    p.select_option('#plT', 'ximiyaeva-zarina'); p.fill('#plD', day3); p.dispatch_event('#plD', 'change'); p.wait_for_timeout(200)
    expect(len(p.query_selector_all('#plSlots [data-slot]')) == 2, f'plan: lessons of the teacher on that day not offered: {p.inner_text("#plSlots")}')
    p.screenshot(path=f'{OUT}/admin-planadd-en.png')
    if p.query_selector('#plSlots [data-slot="1"]'): p.click('#plSlots [data-slot="1"]')
    p.click('#plOk'); p.wait_for_timeout(400)
    pl = [w for w in writes(p) if w['name'] == 'obs_plan' and w['op'] == 'insert']
    expect(pl and pl[0]['v']['teacher_slug'] == 'ximiyaeva-zarina' and pl[0]['v']['planned_on'] == day3 and pl[0]['v']['lesson_no'] == 4 and pl[0]['v']['class_name'] == '9-A' and pl[0]['v']['observer_id'] == ADM, f'plan insert wrong: {pl}')
    # a weekend: the dialog says it is not a school day
    sat = date.today() + timedelta(days=(5 - date.today().weekday()) % 7 or 7)
    p.goto(BASE + 'observe.html#plan'); p.wait_for_timeout(300)
    p.click('#pAdd'); p.wait_for_timeout(200)
    p.select_option('#plT', 'ximiyaeva-zarina'); p.fill('#plD', sat.isoformat()); p.dispatch_event('#plD', 'change'); p.wait_for_timeout(200)
    expect(p.query_selector('#plSlots .ob-red') is not None and not p.query_selector_all('#plSlots [data-slot]'), 'plan: a Saturday is offered as a school day')
    p.keyboard.press('Escape')
    p.goto(BASE + 'observe.html#plan'); p.wait_for_timeout(300)
    if p.query_selector('#pAuto'):
        p.click('#pAuto'); p.wait_for_timeout(300)
        p.fill('#auM', (date.today().replace(day=1) + timedelta(days=40)).strftime('%Y-%m')); p.dispatch_event('#auM', 'change'); p.wait_for_timeout(200)
        p.screenshot(path=f'{OUT}/admin-autoplan-en.png')
        p.click('#auOk'); p.wait_for_timeout(400)
        au = [w for w in writes(p) if w['name'] == 'obs_plan' and w['op'] == 'insert' and isinstance(w['v'], list)]
        expect(au and len(au[0]['v']) >= 1 and all(r['observer_id'] == ADM for r in au[0]['v']), f'auto plan wrong: {au}')
        rows = au[0]['v'] if au else []
        expect(all(r['lesson_no'] and r['class_name'] and date.fromisoformat(r['planned_on']).weekday() < 5 for r in rows), f'auto plan: a visit without a real lesson: {rows}')
        expect(len({(r['planned_on'], r['lesson_no']) for r in rows}) == len(rows), f'auto plan: two visits at the same time: {rows}')
    else: problems.append('plan: auto-plan button missing')
    # report: Word + PDF
    p.goto(BASE + 'observe.html#report'); p.wait_for_timeout(400)
    p.fill('#rA', D(-90)); p.dispatch_event('#rA', 'change'); p.fill('#rB', D(0)); p.dispatch_event('#rB', 'change'); p.wait_for_timeout(300)
    expect(len(p.query_selector_all('.ob-r-t tbody tr')) == 3, 'report: 3 teachers in the table')
    expect('Hold a methods seminar' in p.input_value('#rC'), 'report: conclusions draft missing')
    p.screenshot(path=f'{OUT}/admin-report-en.png', full_page=True)
    with p.expect_download() as dl: p.click('#rDocx')
    try:
        import docx
        d = docx.Document(dl.value.path()); txt = '\n'.join(x.text for x in d.paragraphs)
        cells = [c.text for tb in d.tables for r in tb.rows for c in r.cells]
        expect('LESSON OBSERVATION REPORT' in txt and 'Fizikov Bekbol' in cells and 'Hold a methods seminar' in txt, f'docx content wrong: {txt[:300]}')
        expect(len(d.inline_shapes) == 1, 'docx: logo missing')
        import shutil; shutil.copy(dl.value.path(), f'{OUT}/report.docx')
    except Exception as e: problems.append(f'docx does not open: {e}')
    with p.expect_download(timeout=30000) as dl2: p.click('#rPdf')
    pdf = open(dl2.value.path(), 'rb').read()
    expect(pdf[:5] == b'%PDF-' and len(pdf) > 20000, f'pdf wrong: {len(pdf)} bytes')
    open(f'{OUT}/report.pdf', 'wb').write(pdf)
    check(p, errs, 'admin flow'); ctx.close()

    # installable app: button + card; the sheet shows steps when the browser offers nothing, one button when it does
    for lang, width in (('en', 1280), ('kaa', 390)):
        ctx, p, errs = open_page(br, lang, 'admin', width, height=844)
        expect(p.is_visible('.oa-btn') and p.is_visible('#obApp'), f'app {lang}: install button or card missing')
        p.click('.oa-btn'); p.wait_for_timeout(500)
        expect(len(p.query_selector_all('.oa-dlg .oa-feats li')) == 3 and len(p.query_selector_all('.oa-dlg .oa-steps li')) >= 2 and not p.query_selector('#oaGo'), f'app {lang}: sheet without steps')
        check(p, errs, f'app sheet {lang} {width}'); p.screenshot(path=f'{OUT}/app-sheet-steps-{lang}-{width}.png')
        p.evaluate("(() => { const e = new Event('beforeinstallprompt'); e.prompt = () => { window.__asked = true; }; e.userChoice = Promise.resolve({ outcome: 'accepted' }); window.dispatchEvent(e); })()")
        p.wait_for_timeout(200)
        expect(p.is_visible('#oaGo') and not p.query_selector('.oa-dlg .oa-steps'), f'app {lang}: no install button when the browser offers the install')
        p.screenshot(path=f'{OUT}/app-sheet-install-{lang}-{width}.png')
        p.click('#oaGo'); p.wait_for_timeout(300)
        expect(p.evaluate('window.__asked === true') and not p.query_selector('.oa-dlg') and not p.is_visible('.oa-btn') and not p.is_visible('#obApp'), f'app {lang}: after installing the button, card or sheet stays')
        check(p, errs, f'app installed {lang}'); ctx.close()
    ctx, p, errs = open_page(br, 'en', 'admin', 390)
    p.click('#obApp [data-oa-hide]'); p.wait_for_timeout(150)
    expect(not p.is_visible('#obApp') and p.is_visible('.oa-btn'), 'app: the card does not close, or closing it removed the button too')
    # the database cannot be reached at the start: the saved teacher list opens, a new observation stays on the phone
    p.evaluate("localStorage.setItem('test-netdown', '1')"); p.goto(BASE + 'observe.html#new'); p.reload(); p.wait_for_timeout(900)
    expect('new' in tabs_of(p) and len(p.query_selector_all('#fT option')) > 3, f'offline start: tabs {tabs_of(p)} or the teacher list is missing')
    expect(p.is_visible('#obQueue') and 'Offline mode' in p.inner_text('#obQueue'), 'offline start: no offline notice')
    p.select_option('#fT', 'fizikov-bekbol'); p.click('[data-sc="A1"][data-v="3"]'); p.click('#fSave'); p.wait_for_timeout(700)
    expect(not [w for w in writes(p) if w['name'] == 'lesson_observations'] and '1' in p.inner_text('#obQueue'), f'offline start: the observation was not kept on the phone: {p.inner_text("#obQueue")}')
    check(p, errs, 'offline start'); p.screenshot(path=f'{OUT}/app-offline-start.png'); ctx.close()
    # the real service worker: after one visit the page opens with the network switched off
    ctx, p, errs = open_page(br, 'en', 'admin', 390, sw='allow')
    try:
        p.evaluate('navigator.serviceWorker.ready.then(() => 1)'); p.wait_for_timeout(2500)
        p.reload(); p.wait_for_timeout(800)
        expect(p.evaluate('!!navigator.serviceWorker.controller'), 'service worker: the page is not controlled after a reload')
        ctx.set_offline(True); p.reload(); p.wait_for_timeout(1500)
        expect(p.query_selector('#tabs a') is not None and 'Lesson observation' in p.inner_text('h1'), 'service worker: the page does not open without the network')
        ctx.set_offline(False)
    except Exception as e: problems.append(f'service worker test: {e}')
    ctx.close()
    if os.environ.get('MAKE_APP_SHOTS'):   # pictures for the install dialog (manifest "screenshots"), invented names
        from PIL import Image
        for name, w, h, dsf, tab in (('shot-phone-1', 390, 844, 2, 'overview'), ('shot-phone-2', 390, 844, 2, 'plan'), ('shot-wide', 1280, 800, 1, 'overview')):
            ctx, p, errs = open_page(br, 'kaa', 'admin', w, height=h, dsf=dsf)
            p.evaluate("localStorage.setItem('ob-app-hide', '1')"); p.goto(BASE + 'observe.html#' + tab); p.reload(); p.wait_for_timeout(700)
            p.screenshot(path=f'{OUT}/{name}.png'); Image.open(f'{OUT}/{name}.png').convert('RGB').save(os.path.join(ROOT, 'portal', 'app', name + '.jpg'), quality=78, optimize=True)
            ctx.close()

    # offline: saved on the phone, sent when the internet comes back
    ctx, p, errs = open_page(br, 'en', 'admin', 360, '#new')
    p.select_option('#fT', 'inglisova-aru'); p.click('[data-sc="B1"][data-v="4"]')
    ctx.set_offline(True); p.wait_for_timeout(200)
    p.click('#fSave'); p.wait_for_timeout(700)
    expect(not [w for w in writes(p) if w['name'] == 'lesson_observations'], 'offline: nothing may be sent while offline')
    qtxt = p.inner_text('#obQueue') if p.is_visible('#obQueue') else ''
    expect('1 observation waiting' in qtxt, f'offline: waiting banner missing: {qtxt!r}')
    p.screenshot(path=f'{OUT}/admin-offline-en-360.png', full_page=True)
    ctx.set_offline(False); p.evaluate('window.dispatchEvent(new Event("online"))'); p.wait_for_timeout(1500)
    sent = [w for w in writes(p) if w['name'] == 'lesson_observations' and w['op'] == 'insert']
    expect(sent and sent[0]['v']['teacher_slug'] == 'inglisova-aru' and sent[0]['v']['scores'] == {'B1': 4}, f'offline: queued observation not sent: {sent}')
    expect(not p.is_visible('#obQueue'), 'offline: banner should go away after sending')
    errs[:] = [e for e in errs if 'Failed to fetch' not in e]
    check(p, errs, 'offline flow'); ctx.close()

    # teacher: rates first, then sees scores; replies; no plan
    ctx, p, errs = open_page(br, 'kaa', 'teacher', 360)
    expect(len(p.query_selector_all('.ob-cards .ob-tc')) == 3, 'teacher: 3 own observations')
    p.goto(BASE + 'observe.html#plan'); p.wait_for_timeout(300)
    expect(tabs_of(p) == ['my', 'rubric'] and p.query_selector('.ob-pday') is None, 'teacher: no plan for a teacher')
    p.goto(BASE + 'observe.html#o105'); p.wait_for_timeout(400)
    expect(p.query_selector('.ob-first') is not None and p.query_selector('.ob-hidden') is not None, 'teacher: scores should wait for the self-rating')
    p.click('[data-ss="A1"][data-v="3"]'); p.click('[data-ss="D2"][data-v="2"]'); p.fill('#sR', 'Keyingi ret sorawlar kóbirek')
    p.screenshot(path=f'{OUT}/teacher-selfrate-kaa-360.png', full_page=True)
    p.click('#sGo'); p.wait_for_timeout(400)
    expect(rpcs(p, 'obs_self_save') == [{'p_id': 105, 'p_scores': {'A1': 3, 'D2': 2}, 'p_reflection': 'Keyingi ret sorawlar kóbirek'}], f'teacher: self-rating wrong: {rpcs(p, "obs_self_save")}')
    p.goto(BASE + 'observe.html#o102'); p.wait_for_timeout(400)
    p.click('#sSkip'); p.wait_for_timeout(300)
    expect(p.query_selector('#rTx') is not None, 'teacher: skip should show the observation')
    p.fill('#rTx', 'Raxmet, sınap kóremen'); p.click('#rGo'); p.wait_for_timeout(300)
    expect(rpcs(p, 'obs_reply') == [{'p_id': 102, 'p_text': 'Raxmet, sınap kóremen'}], f'teacher: reply wrong: {rpcs(p, "obs_reply")}')
    expect(rpcs(p, 'obs_check_step') == [] and p.query_selector('[data-step]') is None, 'teacher: cannot mark next steps')
    check(p, errs, 'teacher flow'); ctx.close()
    br.close()

print('\n'.join('FAIL  ' + x for x in problems) if problems else 'PASS  observe page: all roles, 4 languages, 2 widths, timetable, plan, report (Word + PDF), offline, self-rating')
sys.exit(1 if problems else 0)
