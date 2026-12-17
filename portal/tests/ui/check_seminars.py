"""Seminars (portal/seminars.html, sql/101) in headless Chrome with fake-supabase.js and invented people.
Checks: schedule, search, topic written by the trainer, unsaved-text warning, attendance (saved in order, refused tap taken back), new seminar,
cancel, totals, my seminars, what a teacher may not see, 4 languages, 360/1280 px, no untranslated keys.
Usage: python3 portal/tests/ui/check_seminars.py [output folder]   (SEM_DATA=<sem_home json> = screenshots with that data instead)"""
import http.server, json, os, re, socketserver, sys, threading
from datetime import date, timedelta
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-seminars'
os.makedirs(OUT, exist_ok=True)
FAKE = open(os.path.join(HERE, 'fake-supabase.js'), encoding='utf-8').read()
problems = []
D = lambda n: (date.today() + timedelta(days=n)).isoformat()

# a small stand-in for sql/101 that remembers what it is told
RPC = r"""
(function () {
  const mng = window.__ROLE === 'admin', me = mng ? 'adm' : 't0', X = window.__D;
  const people = [{ slug: 'adm', name: 'Basshıev Mısal', role: 'Mektep másláhátshisi', kind: 'leader', account: true }]
    .concat(Array.from({ length: 14 }, (_, i) => ({ slug: 't' + i, name: 'Muǵallimov Mısal ' + (i + 1), role: 'Matematika', kind: 'teacher', account: i < 2 })));
  const s = (id, held_on, tr, x) => ({ id, year: '2026-2027', held_on, held_at: '10:00', topic: null, topic_tr: null, about: null, about_tr: null, files: [], cancelled: false, guests: null, tr, came: [], ...x });
  const DB = window.__SEM = { s: [
    s(1, X.old, ['t0'], { topic: 'Qızıqlı biologiya', topic_tr: { en: 'Fascinating biology', uz: 'Qiziqarli biologiya', ru: 'Занимательная биология' }, about: 'Qısqasha', came: ['t1', 't2', 't3', 't0'], files: [{ path: 'https://example.org/a.pdf', name: 'Prezentaciya.pdf', size: 90000, type: 'application/pdf' }] }),
    s(2, X.old2, ['t1', 't2'], { topic: 'VARK modeli', came: ['t0', 't3'] }), s(3, X.week, ['t3'], { topic: 'Racional awqatlanıw' }), s(4, X.today, ['t4'], {}),
    s(5, X.soon, ['t0'], {}), s(6, X.later, ['t5'], { cancelled: true, topic: 'Biykar tema' })].concat(Array.from({ length: 7 }, (_, i) => s(20 + i, X.far, ['t' + (6 + i)], {}))) };
  const fail = (m) => ({ __error: { message: m } }), P = (x) => people.find(p => p.slug === x), get = (i) => DB.s.find(x => x.id === i);
  window.__RPCFN = {
    sem_home: () => { if (window.__REAL) return JSON.parse(JSON.stringify(window.__REAL));
      return { manage: mng, me, today: X.today, people: mng ? people : null, seminars: JSON.parse(JSON.stringify(DB.s)).sort((a, b) => a.held_on < b.held_on ? -1 : 1).map(x => ({ ...x, tr: undefined,
      trainers: x.tr.map(P).map(p => ({ slug: p.slug, name: p.name, role: p.role })), lead: x.tr.includes(me), mine: x.came.includes(me), count: x.came.length, came: mng ? x.came : null, guests: mng ? x.guests : null })) }; },
    sem_save: (a) => { const p = { ...a.p }; if (p.held_on && new Date(p.held_on + 'T12:00:00').getDay() === 0) return fail('sem: sunday'); if (p.trainers && !p.trainers.length) return fail('sem: trainer');
      if (p.trainers) { p.tr = p.trainers; delete p.trainers; } let x = get(a.p_id); if (!x) { x = s(90, p.held_on, p.tr, {}); DB.s.push(x); } if ('topic' in p) x.topic_tr = null; Object.assign(x, p); return x.id; },
    sem_mark: (a) => { if (window.__REFUSE) return fail('sem: no rights'); const x = get(a.p_id); x.came = x.came.filter(y => y !== a.p_slug).concat(a.p_came ? [a.p_slug] : []); return null; },
    sem_delete: (a) => { DB.s = DB.s.filter(x => x.id !== a.p_id); return null; } };
})();"""

class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
class S(socketserver.ThreadingTCPServer): allow_reuse_address = True; daemon_threads = True
srv = S(('127.0.0.1', 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{srv.server_address[1]}/portal/'
monday = lambda n: (lambda d: (d + timedelta(days=d.weekday() == 6)).isoformat())(date.today() + timedelta(days=n))
DAYS = {'old': D(-40), 'old2': D(-30), 'week': D(-5), 'today': D(0), 'soon': monday(6), 'later': monday(12), 'far': monday(60)}

def open_page(br, hash_='', lang='kaa', role='admin', width=1280, scheme='light', real=None):
    ctx = br.new_context(viewport={'width': width, 'height': 900}, color_scheme=scheme)
    ctx.route('**/supabase-js*', lambda r: r.fulfill(body=FAKE, content_type='text/javascript'))
    ctx.add_init_script(f"window.__ROLE={json.dumps(role)};window.__DATA={{}};window.__D={json.dumps(DAYS)};window.__REAL={json.dumps(real)};localStorage.setItem('portal-lang',{json.dumps(lang)});")
    ctx.add_init_script(RPC)
    p = ctx.new_page(); errs = []
    p.on('pageerror', lambda e: errs.append(str(e)))
    p.on('console', lambda m: m.type == 'error' and 'net::ERR' not in m.text and '404' not in m.text and errs.append(m.text))
    p.goto(BASE + 'seminars.html' + hash_); p.wait_for_selector('#view h1, #view .empty'); p.wait_for_timeout(250)
    return ctx, p, errs
def check(p, errs, label):
    if errs: problems.append(f'{label}: JS error {errs}')
    sw, vw = p.evaluate('[document.documentElement.scrollWidth, innerWidth]')
    if sw > vw + 1: problems.append(f'{label}: page is {sw}px wide on a {vw}px screen')
    raw = sorted(set(re.findall(r'\bsem_[a-z_0-9]+\b|undefined|\bnull\b|NaN|\{[a-z]\}', p.evaluate('document.body.innerText'))))
    if raw: problems.append(f'{label}: untranslated or empty values {raw}')
def expect(c, m):
    if not c: problems.append(m)
calls = lambda p, name: p.evaluate(f'(window.__RPC || []).filter(x => x.name === "{name}").map(x => x.a)')
text = lambda p, s: p.inner_text(s)

with sync_playwright() as pw:
    br = pw.chromium.launch(**({'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}))
    if os.environ.get('SEM_DATA'):
        real = json.load(open(os.environ['SEM_DATA'], encoding='utf-8')); ids = {s['held_on']: s['id'] for s in real['seminars']}
        for name, h, w, role in (('1-schedule', '', 1280, 'admin'), ('2-attendance', f"#s{ids['2026-11-28']}", 1280, 'admin'), ('3-by-teacher', '#people', 1280, 'admin'), ('4-phone', '', 390, 'admin'), ('5-next', f"#s{ids['2026-12-19']}", 1280, 'admin')):
            ctx, p, errs = open_page(br, h, os.environ.get('SEM_LANG', 'kaa'), role, w, real=real); check(p, errs, name)
            p.screenshot(path=f'{OUT}/{name}.png', full_page=name == '4-phone'); ctx.close()
        print(problems or 'screenshots made'); sys.exit(bool(problems))
    for lang in ('kaa', 'en', 'uz', 'ru'):
        for width in (360, 1280):
            for role, views in (('admin', ['', '#s1', '#s4', '#s5', '#s6', '#my', '#people']), ('teacher', ['', '#s1', '#s2', '#s5', '#my'])):
                for v in views:
                    ctx, p, errs = open_page(br, v, lang, role, width)
                    check(p, errs, f'{role} {v or "list"} {lang} {width}')
                    if lang in ('kaa', 'ru'): p.screenshot(path=f'{OUT}/{role}-{v[1:] or "list"}-{lang}-{width}.png', full_page=True)
                    ctx.close()
    ctx, p, errs = open_page(br, '#s1', 'kaa', 'admin', 1280, 'dark'); p.screenshot(path=f'{OUT}/admin-s1-dark.png', full_page=True); ctx.close()

    # schedule
    ctx, p, errs = open_page(br)
    expect('seminars.html' in (p.get_attribute('#nav a.active', 'href') or ''), 'menu item not active')
    expect('Búgingi seminar' in text(p, '.sem-next'), 'today\'s seminar should be shown on top')
    expect(len(p.query_selector_all('.sem-row')) == 9, f'6 upcoming + 3 past rows, got {len(p.query_selector_all(".sem-row"))}')
    expect(p.query_selector('.sem-row[href="#s4"]') is None, 'the next seminar should not be repeated in the list')
    expect('Qatnasıw jazılmaǵan' in text(p, '.sem-row[href="#s3"]'), 'past seminar without attendance should say so')
    p.click('#semAll'); expect(len(p.query_selector_all('.sem-row')) == 12, 'show all (the next seminar is on top, not repeated)')
    p.fill('#semFind', 'qizıqli'); expect(len(p.query_selector_all('.sem-row')) == 1, 'search without special letters'); p.fill('#semFind', '')
    # attendance
    p.goto(BASE + 'seminars.html#s3'); p.wait_for_selector('.sem-person')
    for i in range(4): p.click(f'.sem-person[data-s=t{i + 5}]')
    p.click('.sem-person[data-s=t6]'); p.wait_for_timeout(300)
    expect(text(p, '#semCnt') == '3' and sorted(p.evaluate('window.__SEM.s.find(x => x.id === 3).came')) == ['t5', 't7', 't8'], 'attendance: four taps and one taken back')
    expect(not p.is_visible('#semDel'), 'no delete button once somebody is marked')
    p.evaluate('window.__REFUSE = true'); p.click('.sem-person[data-s=t9]'); p.wait_for_timeout(300); p.evaluate('window.__REFUSE = false')
    expect(text(p, '#semCnt') == '3' and p.get_attribute('.sem-person[data-s=t9]', 'aria-pressed') == 'false' and 'ruqsat' in text(p, '#toasts'), 'a refused tap must be taken back and explained')
    # topic for a trainer without an account; unsaved text
    p.goto(BASE + 'seminars.html#s4'); p.wait_for_selector('#semForm')
    expect('akkauntı joq' in text(p, '.sem-note'), 'trainer without an account: note for the manager')
    p.fill('#semTopic', 'Jańa tema'); p.click('.sem-backl'); p.wait_for_selector('dialog.ask'); p.click('dialog.ask button[value="0"]'); p.wait_for_timeout(200)
    expect(p.url.endswith('#s4') and p.input_value('#semTopic') == 'Jańa tema', 'staying must keep the unsaved text')
    p.click('#semSave'); p.wait_for_timeout(300)
    expect(calls(p, 'sem_save')[-1] == {'p_id': 4, 'p': {'topic': 'Jańa tema'}} and text(p, '#semH') == 'Jańa tema', 'saving sends only what changed')
    p.click('.sem-backl'); p.wait_for_selector('.sem-next'); expect('Jańa tema' in text(p, '.sem-next'), 'the new topic is on the schedule')
    # new seminar
    sunday = date.today() + timedelta(days=6 - date.today().weekday() + 7)
    p.click('#semNew'); p.fill('#dDay', sunday.isoformat()); p.select_option('#dT1', 't7'); p.click('dialog button[type=submit]'); p.wait_for_timeout(200)
    expect('Ekshembi' in text(p, '.sem-err'), 'Sunday should be refused with a plain message')
    p.fill('#dDay', (sunday + timedelta(days=6)).isoformat()); p.screenshot(path=f'{OUT}/new-dialog.png'); p.click('dialog button[type=submit]'); p.wait_for_timeout(400)
    expect(p.url.endswith('#s90') and 'Mısal 8' in text(p, '.sem-one') and 'seminar kúni' in text(p, '#semAtt'), 'new seminar opens, attendance waits for the day')
    p.click('#semOff'); p.click('dialog.ask button[value="1"]'); p.wait_for_timeout(400); expect('Biykar' in text(p, '#semBs') and p.query_selector('#semAtt') is None, 'cancelled seminar')
    p.click('#semDel'); p.click('dialog.ask button[value="1"]'); p.wait_for_selector('.sem-next'); expect(p.query_selector('.sem-row[href="#s90"]') is None, 'deleted seminar is gone')
    # totals: t0 led 1 (1), attended 2 and not 3 -> 1 of 2 (own seminar not counted); cancelled and future never counted
    p.goto(BASE + 'seminars.html#people'); p.wait_for_selector('.sem-table')
    rows = {r.query_selector('b').inner_text(): r.inner_text() for r in p.query_selector_all('#semTB tr')}
    expect(re.search(r'\b1\b[\s\S]*1 / 2', rows['Muǵallimov Mısal 1']) is not None, f'totals: {rows["Muǵallimov Mısal 1"]!r}')
    expect('2 / 2' in rows['Muǵallimov Mısal 4'], f'totals, seminar led without other attendance: {rows["Muǵallimov Mısal 4"]!r}')
    p.select_option('#semSort', 'low'); expect('0 / ' in p.inner_text('#semTB tr >> nth=0'), 'lowest first')
    check(p, errs, 'manager'); ctx.close()
    # an ordinary teacher
    ctx, p, errs = open_page(br, '', 'kaa', 'teacher')
    expect(p.query_selector('#semNew') is None and '#people' not in p.inner_html('.sem-tabs') and 'jazılmaǵan' not in text(p, '.sem-row[href="#s3"]').replace('Tema ele jazılmaǵan', ''), 'teacher: no manager tools')
    p.goto(BASE + 'seminars.html#s2'); p.wait_for_timeout(300)
    expect(p.query_selector('#semForm, #semAtt, #semOff, #semUp') is None and 'Mısal 4' not in text(p, '#view'), 'teacher: reads another seminar, no attendance names')
    p.goto(BASE + 'seminars.html#s5'); p.wait_for_selector('#semForm'); expect(p.query_selector('#semEdit, #semOff, #semAtt') is None and p.is_visible('#semUp'), 'the trainer writes topic and files only')
    p.goto(BASE + 'seminars.html#my'); p.wait_for_selector('.sem-stats'); v = text(p, '.sem-stats')
    expect(re.match(r'1\n[\s\S]*1 / 1', v) is not None, f'my numbers: {v!r}')
    p.goto(BASE + 'seminars.html#people'); p.wait_for_timeout(300); expect(p.query_selector('.sem-table') is None, 'teacher cannot open the totals')
    check(p, errs, 'teacher'); ctx.close(); br.close()
print('\n'.join('PROBLEM  ' + x for x in problems) or 'All seminar checks passed'); sys.exit(bool(problems))
