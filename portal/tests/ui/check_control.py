"""Control panel (portal/control.html, sql/150 + sql/153) in headless Chrome with fake-supabase.js and invented numbers.
Part 2 (sql/153): tabs (keyboard too), the Storage tab, jobs (run now / pause), backups (list, download through storage-monitor, make one now),
errors, notice log (filters, search), recent changes, team (tools per admin, reset code), security (two-factor rule), Telegram alert switches,
a restricted admin sees only the tabs of his tools, without sql/153 the old panel still works and the new tabs say what to run.
Checks: seven tiles with a light and words, the summary line, every sentence a tile can say (all codes of cp_state in 4 languages), what is wrong is
readable without opening anything, a school holiday switches the journal light off, text from outside is never HTML, "Check now" calls
storage-monitor with the admin's token, a missing sql/150, a lost connection, teachers and students sent away, the menu line,
the Storage page still has its own line while it is open, 390 and 1280 px in light and dark. Screenshots go to the output folder.
Usage: CHROME=/usr/bin/google-chrome python3 portal/tests/ui/check_control.py [output folder]"""
import http.server, json, os, re, socketserver, sys, threading
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-control'; os.makedirs(OUT, exist_ok=True)
FAKE = open(os.path.join(HERE, 'fake-supabase.js'), encoding='utf-8').read()
problems = []
def ok(c, what):
    print(('PASS  ' if c else 'FAIL  ') + what); c or problems.append(what)

RPC = r"""
(function () {
  const M = 60e3, HR = 60 * M, D = 24 * HR, iso = (ms) => new Date(Date.now() - ms).toISOString();
  const job = (name, light, code, ms) => ({ name, light, code, last: ms == null ? null : iso(ms), fails: 0 });
  const C = window.__CP = { sent: [], mode: window.__MODE, tiles: {
    site: { light: 'warn', code: 'problems', at: iso(20 * M), n: 1, items: ['/en/x/: HTTP 404 <img src=x onerror="window.__HACK=1">'], url: 'https://github.com/Mysal/site/issues/1', build_at: iso(2 * HR) },
    backup: { light: 'ok', code: 'ok', at: iso(20 * M), last: iso(9 * HR), bytes: 9400000, n: 4 },
    storage: { light: 'ok', code: 'ok', at: iso(20 * M), pct: 34.2, items: [{ k: 'gh_repo', pct: 34.2 }, { k: 'sb_db', pct: 21 }, { k: 'r2_class_b', pct: 0.4 }] },
    oracle: { light: 'bad', code: 'silent', at: iso(12 * HR), pct: 40, off: [] },
    jobs: { light: 'bad', code: 'jobs', n: 4, bad: 1, items: [job('notify-flush', 'ok', 'ok', 5 * M), job('library-late', 'bad', 'late', 30 * HR), job('brand-new-job', 'none', 'new', null), job('cert-reminders', 'ok', 'ok', 3 * HR)] },
    telegram: { light: 'ok', code: 'ok', n: 0, min: 0, people: 12 },
    journal: { light: 'warn', code: 'old', last: iso(3 * D), due: window.__DUE || '2026-12-19' } } };
  const F = {
    cp_home: () => C.mode === 'nosql' ? { __error: { message: 'Could not find the function public.cp_home in the schema cache', code: 'PGRST202' } }
      : C.mode === 'down' ? { __error: { message: 'TypeError: Failed to fetch' } }
      : { now: iso(5e3), tiles: C.tiles, changes: [
          { at: iso(30 * M), who: 'Mısal Admin', tbl: 'student_private', act: 'update', n: 3, fields: ['phone', 'address'] },
          { at: iso(2 * HR), who: 'SQL Editor', tbl: 'brand_new_list', act: 'insert', n: 12, fields: null },
          { at: iso(3 * HR), who: '<b>x</b>', tbl: 'articles', act: 'delete', n: 1, fields: null }] },
    menu_counts: () => ({ accounts: 2, admission: 5, absence: 0 }),
    cp_history: (a) => {
      if (window.__NOHIST) return { __error: { message: 'Could not find the function public.cp_history', code: 'PGRST202' } };
      const today = new Date(Date.now() + 5 * HR).toISOString().slice(0, 10), day = (i) => new Date(Date.parse(today) - i * D).toISOString().slice(0, 10);
      const days = {};
      ['site', 'backup', 'storage', 'oracle', 'jobs', 'telegram', 'journal'].forEach(id => {
        days[id] = [];
        for (let i = 19; i >= 0; i--) {   // history began 20 days ago
          const r = { d: day(i), ok: 144, warn: 0, bad: 0, none: 0 };
          if (id === 'oracle' && i === 0) { r.ok = 60; r.bad = 7; }
          if (id === 'oracle' && i === 6) { r.ok = 124; r.bad = 20; }
          if (id === 'site' && i % 5 === 1) { r.ok = 100; r.warn = 44; }
          days[id].push(r);
        }
      });
      C.hdays = a.p_days;
      return { today, days, state: { oracle: { light: 'bad', since: iso(65 * M) }, jobs: { light: 'bad', since: iso(3 * HR) }, site: { light: 'warn', since: iso(HR) } } };
    },
    cp_jobs: () => ({ jobs: [
        { name: 'notify-flush', schedule: '*/10 2-16 * * *', active: true, runs7: 600, fails7: 0, last: [{ at: iso(5 * M), status: 'succeeded' }, { at: iso(15 * M), status: 'succeeded' }] },
        { name: 'library-late', schedule: '10 4 * * *', active: true, runs7: 6, fails7: 2, last: [{ at: iso(30 * HR), status: 'failed', msg: 'ERROR: relation "x" <b>does not exist</b>' }] },
        { name: 'cp-alerts', schedule: '*/10 * * * *', active: true, runs7: 900, fails7: 0, last: [] }],
      runs: [{ jobname: 'library-late', by_name: 'Mısal Admin', at: iso(2 * HR), ms: 40, ok: false, error: 'boom' }, { jobname: 'notify-flush', by_name: 'Mısal Admin', at: iso(3 * HR), ok: true, error: 'paused' }] }),
    cp_job_run: (a) => (C.ran = (C.ran || []).concat([a.p_name]), { ok: true, ms: 12 }),
    cp_job_pause: (a) => (C.paused = (C.paused || []).concat([[a.p_name, a.p_active]]), null),
    cp_errors: (a) => ({ days: a.p_days, items: [
        { src: 'page', key: 'k1', at: iso(10 * M), first: iso(2 * D), n: 7, where: '/portal/orders.html', what: 'TypeError: <img src=x onerror="window.__HACK=1">', more: 'orders.js:12', role: 'admin' },
        { src: 'job', at: iso(30 * HR), n: 2, where: 'library-late', what: 'ERROR: relation x' },
        { src: 'telegram', at: iso(5 * HR), n: 1, where: 'task_new', what: '400: Bad Request: message is too long' }] }),
    cp_err_clear: (a) => (C.cleared = (C.cleared || []).concat([a.p_key]), null),
    cp_notices: (a) => ({ days: a.p_days, people: 12, sums: { sent: 40, notg: 7, refused: 1 },
      rows: [{ id: 1, at: iso(10 * M), kind: 'task_new', title: 'Jańa tapsırma <script>', who: 'Muǵallim Mısal', role: 'teacher', st: 'refused', note: '400: message is too long', seen: false },
             { id: 2, at: iso(20 * M), kind: 'reg_cp_alert', title: '🔴 Sayt · Sayt', who: 'Mısal Admin', role: 'admin', st: 'sent', note: null, seen: true },
             { id: 3, at: iso(30 * M), kind: 'par_day', title: 'Bahalar', who: 'Ata Mısal', role: 'parent', st: 'notg', note: null, seen: false }].filter(r => (!a.p_status || r.st === a.p_status) && (!a.p_q || r.who.includes(a.p_q))) }),
    cp_team_list: () => [
      { id: 'a1', name: 'Mısal Admin', email: 'a@x', me: true, tools: null, mfa: true, last_in: iso(HR) },
      { id: 'a2', name: 'Orınbasar Mısal', email: 'b@x', me: false, tools: ['storage', 'errors'], mfa: false, last_in: iso(D), reminded: C.reminded ? iso(M) : null },
      { id: 'a3', name: 'Ekinshi Admin', email: 'c@x', me: false, tools: null, mfa: true, tg: true, last_in: null }],
    cp_team_set: (a) => (C.team = (C.team || []).concat([[a.p_id, a.p_tools]]), null),
    cp_team_mfa_reset: (a) => (C.reset = a.p_id, 1),
    cp_mfa_set: (a) => (C.mfa = a.p_on, []),
    cp_mfa_remind: () => { const n = C.reminded ? 0 : 1; C.reminded = (C.reminded || 0) + 1; return { sent: n, waiting: 1 - n }; },
    cp_alerts_set: (a) => (C.alerts = [a.p_tile, a.p_on], Object.assign({}, C.me.alerts, { [a.p_tile]: a.p_on })),
    cp_backup_log_list: () => [{ at: iso(HR), by_name: 'Mısal Admin', action: 'download', file: 'db-backups/kegeyli-portal-2026-12-20.dump' }],
    auto_post_home: () => window.__NOAUTO ? { __error: { message: 'Could not find the function public.auto_post_home in the schema cache', code: 'PGRST202' } } : { now: C.auto || [{ k: 'teacher_bday', w: 'misal-eki', on: false }], log: [{ k: 'teacher_bday', w: 'misal-eki', on: false, at: iso(HR), by: 'Mısal <b>Admin</b>' }] },
    auto_cert_next: () => window.__NOCERT ? { __error: { message: 'Could not find the function public.auto_cert_next in the schema cache', code: 'PGRST202' } } : {
        opts: C.copts || { intl_on: true, nat_on: true, teachers: true, sat_min: 0, ielts_min: 0, nat: 'A', upto: '2026-12-28' }, day: '2027-01-04',
        rows: [{ w: 'c11', n: 'Oqıwshı <b>Bir', c: '10-A', k: 'sat', s: 'SAT', y: 'Digital SAT', l: null, r: '1300', t: ['misal-bir', 'misal-eki'] }, { w: 'c12', n: 'Oqıwshı Eki', c: '9-B', k: 'nat', s: 'Matematika', y: 'x', l: 'A+', r: '71.2', t: [] }]
          .map(x => ({ ...x, on: !(C.auto || []).some(y => y.k === 'cert' && y.w === x.w && !y.on) })),
        done: [{ id: 7, d: '2026-12-28', n: 'Oqıwshı Úsh', c: '11-A', k: 'ielts', s: 'Ingliz tili', y: 'IELTS', l: 'C1', r: '7.0', t: ['misal-bir'], on: C.shown !== false }] },
    auto_cert_opts_set: (a) => (C.copts = a.p_opts, null), auto_cert_show: (a) => (C.showid = a.p_id, C.shown = a.p_on, null),
    auto_post_set: (a) => { C.autoset = (C.autoset || []).concat([[a.p_kind, a.p_who, a.p_on]]); C.auto = (C.auto || [{ k: 'teacher_bday', w: 'misal-eki', on: false }]).filter(x => x.w !== a.p_who).concat([{ k: a.p_kind, w: a.p_who, on: a.p_on }]); return null; },
    sd_home: () => ({ now: iso(0), limits: {}, latest: {}, history: [] }),
    sd_cleanup_info: () => [],
  };
  C.me = window.__ME === null ? null : Object.assign({ tools: ['storage', 'jobs', 'backups', 'errors', 'notices', 'changes', 'alerts', 'team', 'auto'], mfa_required: false, aal: 'aal2', tg: true, tg_step: false,
    alerts: { site: true, backup: true, storage: true, oracle: true, jobs: true, telegram: true, journal: false } }, window.__ME || {});
  const home = F.cp_home; F.cp_home = (a) => { const r = home(a); if (r && !r.__error && C.me) r.me = C.me; return r; };
  window.__RPCFN = Object.fromEntries(Object.entries(F).map(([k, f]) => [k, (a) => { C.sent.push(k); return f(a || {}); }]));
})();"""

class Hd(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
class Sv(socketserver.ThreadingTCPServer): allow_reuse_address = True; daemon_threads = True
srv = Sv(('127.0.0.1', 0), Hd); threading.Thread(target=srv.serve_forever, daemon=True).start()
SITE = f'http://127.0.0.1:{srv.server_address[1]}/'
CALLS, FNSTATUS, DL = [], [200], []
CAL = json.dumps({'cal': {'breaks': [['winter', '2026-12-21', '2027-01-17', ['Q', 'W', 'Q', 'З']]]}})

def _md(n):
    import datetime
    return ((datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=5)).date() + datetime.timedelta(n)).strftime('%m-%d')
_P = lambda s, n, md, ph=0: {'s': s, 'n': n, 'j': ['a', 'b', 'c', 'd'], 'ph': ph, 'md': md, **({'t': ['Qutlı ' + n, 'Happy ' + n, 'Uz ' + n, 'Ru ' + n], 'x': ['<b>Bir:</b> x<br>y\n\n<img src=x onerror="window.__HACK=1">'] * 4} if md else {})}
AUTO = {'made': '2026-12-26', 'people': [_P('misal-bir', 'Bir Mısal', _md(200)), _P('misal-eki', 'Eki Mısal', _md(5)), _P('misal-ush', 'Úsh Mısal', None), _P('misal-tort', 'Tórt Mısal', _md(0))],
        'posts': [{'d': '2027-01-12', 's': 'misal-bir', 'u': 'javascript:alert(1)'}, {'d': '2027-01-10', 's': 'misal-eki', 'u': '/news/x/'}], 'rules': []}

def open_page(br, lang='en', role='admin', width=1280, scheme='light', mode='', due='2026-12-19', page='control.html', me='{}'):
    ctx = br.new_context(viewport={'width': width, 'height': 900}, color_scheme=scheme, service_workers='block')
    ctx.route('**/supabase-js*', lambda r: r.fulfill(body=FAKE, content_type='text/javascript'))
    ctx.route('**/data/auto-posts.json*', lambda r: r.fulfill(body=json.dumps(AUTO), content_type='application/json'))
    ctx.route('**/data/timetable.json*', lambda r: r.fulfill(body=CAL, content_type='application/json'))
    def fn(r):
        if r.request.method == 'OPTIONS': return r.fulfill(status=200, headers={'access-control-allow-origin': '*', 'access-control-allow-headers': '*'})
        CALLS.append({'auth': r.request.headers.get('authorization', ''), 'body': r.request.post_data})
        act = json.loads(r.request.post_data or '{}').get('action')
        body = {'ok': True}
        if act == 'backups': body = {'ok': True, 'can_start': False, 'files': [{'key': 'db-backups/kegeyli-portal-2026-12-20.dump', 'bytes': 9400000, 'at': '2026-12-20T00:57:00Z'},
            {'key': 'db-backups/kegeyli-portal-2026-12-13.dump', 'bytes': 9100000, 'at': '2026-12-13T00:57:00Z'}],
            'runs': [{'at': '2026-12-20T00:50:00Z', 'status': 'completed', 'result': 'success', 'url': 'https://github.com/x/actions/runs/1'}]}
        if act == 'backup_url': body = {'ok': True, 'url': 'https://acc.r2.cloudflarestorage.com/kegeyli-private/db-backups/kegeyli-portal-2026-12-20.dump?X-Amz-Signature=fake'}
        r.fulfill(status=FNSTATUS[0], content_type='application/json', body=json.dumps(body), headers={'access-control-allow-origin': '*'})
    ctx.route('**/functions/v1/storage-monitor', fn)
    ctx.route('https://acc.r2.cloudflarestorage.com/**', lambda r: (DL.append(r.request.url), r.fulfill(status=200, body='dump', content_type='application/octet-stream', headers={'content-disposition': 'attachment; filename="x.dump"'})))
    ctx.route('https://fonts.googleapis.com/**', lambda r: r.fulfill(body='', content_type='text/css'))
    ctx.add_init_script(f"window.__ROLE={json.dumps(role)};window.__DATA={{}};window.__MODE={json.dumps(mode)};window.__DUE={json.dumps(due)};window.__ME={me};localStorage.setItem('portal-lang',{json.dumps(lang)});")
    ctx.add_init_script(RPC)
    p = ctx.new_page(); errs = []
    p.on('pageerror', lambda e: errs.append(str(e)))
    p.on('console', lambda m: m.type == 'error' and 'net::ERR' not in m.text and '404' not in m.text and '500' not in m.text and errs.append(m.text))
    p.goto(SITE + 'portal/' + page); p.wait_for_timeout(500)
    return ctx, p, errs

with sync_playwright() as pw:
    br = pw.chromium.launch(**({'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}))
    ctx, p, errs = open_page(br)
    txt = p.inner_text('#view')
    ok(p.locator('.cpn-tile').count() == 7 and p.locator('.cpn-tile .cpn-light').count() == 7, 'seven tiles, each with a light and a word')
    ok(p.evaluate("getComputedStyle(document.querySelector('.cpn-grid')).display + getComputedStyle(document.querySelector('#cp-oracle .cpn-dot')).borderRadius") == 'grid50%', 'control.css is loaded')
    ok('4 things need attention' in p.inner_text('.cpn-sum') and p.locator('.cpn-sum.cpn-bad').count() == 1 and p.locator('.cpn-sum a').count() == 4, 'summary: four things, red, with links to the tiles')
    ok('/en/x/: HTTP 404 <img' in p.inner_text('#cp-site') and not p.evaluate('window.__HACK') and p.locator('#view img').count() == 0, 'the broken link is readable at once; text from outside is never HTML')
    ok('No reports are coming' in p.inner_text('#cp-oracle') and 'may still be working' in p.inner_text('#cp-oracle'), 'silent server explained')
    ok(p.locator('.cpn-tile .cpn-hb').count() == 7 and p.locator('#cp-oracle .cpn-hb i').count() == 30 and p.evaluate('window.__CP.hdays') == 30, 'every light has a 30-day strip')
    ok(p.locator('#cp-oracle .cpn-hb-none').count() == 10 and p.locator('#cp-oracle .cpn-hb-bad').count() == 2 and p.locator('#cp-site .cpn-hb-warn').count() == 4, 'grey before the history began, red and amber on the right days')
    ok('20 days · 99% without red' in p.inner_text('#cp-oracle .cpn-hnote') and '20 days · 100% without red' in p.inner_text('#cp-backup .cpn-hnote'), 'days and share without red under the strip')
    p.hover('#cp-oracle .cpn-hb i:last-child'); p.wait_for_timeout(150)
    ok('red for 1 h 10 min' in p.inner_text('#cp-oracle .cpn-hnote'), 'pointing at a bar says how long it was red')
    ok('Red since' in p.inner_text('.cpn-hline') and '(3 h)' in p.inner_text('.cpn-hline') and 'Oracle server' in p.inner_text('.cpn-hline') and 'Automatic jobs' in p.inner_text('.cpn-hline'), 'the head says since when it is red (the oldest red light first) and what')
    p.click('#cp-jobs summary')
    li = p.locator('#cp-jobs li').all_inner_texts()
    ok('late books' in li[0] and 'did not start on time' in li[0], 'jobs: the late one comes first, in plain words')
    ok(any('brand-new-job' in x and 'has not had its turn' in x for x in li), 'jobs: an unknown job shows its own name')
    p.evaluate('load(true)'); p.wait_for_timeout(200)
    ok(p.evaluate("document.querySelector('#cp-jobs details').open"), 'auto refresh keeps the opened details open')
    ok('<1%' in p.evaluate("document.querySelector('#cp-storage').textContent") and p.get_attribute('#cp-storage .cpn-go', 'href') == '#storage', 'storage: list and link to the Storage tab')
    ok([x.split() [-1] for x in p.locator('.cpn-wait').all_inner_texts()] == ['5', '2'], 'waiting work: menu numbers, biggest first')
    nav = p.evaluate("[...document.querySelectorAll('#nav > a')].map(a => a.getAttribute('href'))")
    ok('control.html' in nav and 'storage.html' not in nav, 'menu: Control panel is there, Storage is a tab of it')
    tabs = p.eval_on_selector_all('[data-tab]', 'els => els.map(e => e.dataset.tab)')
    ok(tabs == ['overview', 'storage', 'jobs', 'auto', 'backups', 'errors', 'notices', 'changes', 'team', 'security'], f'ten tabs for a full admin {tabs}')
    ok(p.inner_text('[data-tab="overview"] .cpn-badge') == '4' and p.inner_text('[data-tab="jobs"] .cpn-badge') == '1', 'tab badges: problems on the overview, late jobs')
    ok(p.locator('.cpn-alerts [data-al]').count() == 7 and not p.is_checked('[data-al="journal"]') and p.is_checked('[data-al="site"]'), 'Telegram alerts: seven switches, journal off')
    p.click('.cpn-alerts [data-al="journal"]'); p.wait_for_timeout(200)
    ok(p.evaluate('window.__CP.alerts') == ['journal', True], 'alert switch saves the light and the choice')
    p.screenshot(path=f'{OUT}/en-1280-light.png', full_page=True)
    p.click('#cpCheck'); p.wait_for_timeout(400)
    ok(len(CALLS) == 1 and CALLS[0]['auth'].startswith('Bearer') and '"collect"' in (CALLS[0]['body'] or ''), 'Check now calls storage-monitor with the token')
    ok(p.is_enabled('#cpCheck') and 'Check now' in p.inner_text('#cpCheck'), 'the button comes back')
    FNSTATUS[0] = 500; p.click('#cpCheck'); p.wait_for_timeout(400); FNSTATUS[0] = 200
    ok('did not answer (500)' in p.inner_text('body') and p.is_enabled('#cpCheck'), 'a failed check is said in words')
    p.evaluate("window.__CP.mode = 'down'; load(true)"); p.wait_for_timeout(200)
    ok(p.locator('.cpn-tile').count() == 7, 'a lost connection keeps the last state on screen')
    ok(not errs, f'no page errors {errs}')
    p.evaluate("window.__CP.mode = ''"); CALLS.clear()

    # ---- tabs ----
    p.click('[data-tab="changes"]'); p.wait_for_timeout(200)
    ch = p.inner_text('.cpn-ch')
    ok(p.url.endswith('#changes') and 'changed: 3' in ch and 'phone, address' in ch and 'System' in ch and 'brand_new_list' in ch and '<b>x</b>' in ch, 'Changes tab: person, list, number, fields; address remembers the tab')
    p.focus('[data-tab="changes"]'); p.keyboard.press('ArrowRight'); p.wait_for_timeout(150)
    ok(p.get_attribute('[data-tab="team"]', 'aria-selected') == 'true', 'arrow keys move between tabs')
    p.click('[data-tab="storage"]'); p.wait_for_timeout(300)
    ok(p.is_visible('#cpStorage') and p.is_hidden('#cpPane') and p.locator('#cpStorage .smd-head').count() == 1, 'Storage tab draws the storage dashboard inside the panel')

    p.click('[data-tab="jobs"]'); p.wait_for_timeout(300)
    jt = p.inner_text('#cpPane')
    ok(p.locator('.cpn-job').count() == 3 and 'Library: late books' in jt and 'Errors in 7 days: 2' in jt, 'Jobs tab: one card per job, friendly names, errors counted')
    ok('<b>does not exist</b>' in p.inner_text('[data-job="library-late"] .cpn-err-msg') and not p.evaluate('window.__HACK'), 'job error text is shown as text')
    ok(p.locator('[data-job="cp-alerts"] [data-pause]').count() == 0, 'the alert job has no Pause button')
    p.click('[data-job="notify-flush"] [data-run]'); p.wait_for_timeout(150); p.click('dialog.ask button[value="1"]'); p.wait_for_timeout(300)
    ok(p.evaluate('window.__CP.ran') == ['notify-flush'], 'Run now asks first, then runs that job')
    p.click('[data-job="library-late"] [data-pause]'); p.wait_for_timeout(150); p.click('dialog.ask button[value="0"]'); p.wait_for_timeout(200)
    ok(not p.evaluate('window.__CP.paused'), 'saying no to Pause changes nothing')
    p.click('[data-job="library-late"] [data-pause]'); p.wait_for_timeout(150); p.click('dialog.ask button[value="1"]'); p.wait_for_timeout(300)
    ok(p.evaluate('window.__CP.paused') == [['library-late', False]], 'Pause asks, then pauses that job')
    ok('Done from this page' in p.inner_text('#cpPane') and 'boom' in p.inner_text('#cpPane'), 'history of Run now / Pause is shown')
    p.screenshot(path=f'{OUT}/en-1280-jobs.png', full_page=True)

    p.click('[data-tab="backups"]'); p.wait_for_timeout(400)
    bt = p.inner_text('#cpPane')
    ok(p.locator('[data-dl]').count() == 2 and 'Newest' in bt and 'GH_ACTIONS_TOKEN' in bt and p.is_disabled('#cpBkNow'), 'Backups tab: two files, newest marked, no token = button off with the reason')
    ok(any('"backups"' in (c['body'] or '') and c['auth'].startswith('Bearer') for c in CALLS), 'the list comes from storage-monitor with the token')
    ok('downloaded' in bt and 'succeeded' in bt, 'who downloaded, and the GitHub runs')
    p.click('[data-dl]'); p.wait_for_timeout(150)
    ok('whole database' in p.inner_text('dialog.ask'), 'download warns what the file holds'); p.click('dialog.ask button[value="1"]'); p.wait_for_timeout(600)
    ok(DL and 'X-Amz-Signature' in DL[0] and any('"backup_url"' in (c['body'] or '') and 'kegeyli-portal-2026-12-20.dump' in (c['body'] or '') for c in CALLS), 'download goes to the link storage-monitor made')
    p.goto(SITE + 'portal/control.html#backups'); p.wait_for_timeout(600)
    p.screenshot(path=f'{OUT}/en-1280-backups.png', full_page=True)

    p.click('[data-tab="errors"]'); p.wait_for_timeout(300)
    et = p.inner_text('#cpPane')
    ok(p.locator('.cpn-er').count() == 3 and '7 times' in et and 'Portal page' in et and 'Telegram refused' in et, 'Errors tab: three sources, repeats counted')
    ok('<img src=x' in et and not p.evaluate('window.__HACK') and p.locator('#cpPane img').count() == 0, 'error text from pages is never HTML')
    p.click('[data-fix="k1"]'); p.wait_for_timeout(200)
    ok(p.evaluate('window.__CP.cleared') == ['k1'], 'Fixed clears that page error')
    p.click('[data-chip="days"][data-v="30"]'); p.wait_for_timeout(200)
    ok(p.evaluate("window.__RPC.filter(x => x.name === 'cp_errors').at(-1).a.p_days") == 30, '30 days asks for 30 days')
    p.screenshot(path=f'{OUT}/en-1280-errors.png', full_page=True)

    p.click('[data-tab="notices"]'); p.wait_for_timeout(300)
    nt = p.inner_text('#cpPane')
    ok(p.locator('.cpn-nts li').count() == 3 and 'Telegram refused' in nt and 'No Telegram' in nt and 'Seen in the portal' in nt and '<script>' in nt, 'Notices tab: status per notice, seen, titles as text')
    ok('48' in p.inner_text('[data-st=""]'), 'the All chip counts everything')
    p.click('[data-st="refused"]'); p.wait_for_timeout(250)
    ok(p.locator('.cpn-nts li').count() == 1 and p.get_attribute('[data-st="refused"]', 'aria-pressed') == 'true', 'a status chip filters')
    p.click('[data-st=""]'); p.wait_for_timeout(250)
    p.fill('#cpNtQ', 'Ata'); p.wait_for_timeout(700)
    ok(p.locator('.cpn-nts li').count() == 1 and p.evaluate("document.activeElement.id") == 'cpNtQ', 'search filters by person and keeps the cursor in the box')
    p.screenshot(path=f'{OUT}/en-1280-notices.png', full_page=True)

    p.click('[data-tab="team"]'); p.wait_for_timeout(300)
    ok(p.locator('.cpn-mate').count() == 3 and p.locator('.cpn-me input:not([disabled])').count() == 0, 'Team tab: three admins, your own line cannot be changed')
    ok(p.is_visible('[data-id="a2"] .cpn-tools') and p.is_checked('[data-id="a2"] [data-tool="errors"]') and not p.is_checked('[data-id="a2"] [data-tool="jobs"]'), 'a restricted admin shows the chosen tools')
    p.click('[data-id="a2"] label:has([data-tool="jobs"])'); p.wait_for_timeout(250)
    ok(p.evaluate('window.__CP.team')[-1] == ['a2', ['storage', 'jobs', 'errors']], 'ticking a tool saves the new list')
    p.click('[data-id="a3"] .cpn-all'); p.wait_for_timeout(250)
    ok(p.evaluate('window.__CP.team')[-1][0] == 'a3' and len(p.evaluate('window.__CP.team')[-1][1]) == 9 and p.is_visible('[data-id="a3"] .cpn-tools'), '"Every tool" off shows the list and saves it')
    ok(p.locator('[data-id="a2"] [data-reset]').count() == 0, 'no Reset code for someone without a code')
    ok('No second step' in p.inner_text('[data-id="a2"]') and 'Telegram' in p.inner_text('[data-id="a3"]'), 'team cards show code app / Telegram / neither')
    p.click('[data-id="a3"] [data-reset]'); p.wait_for_timeout(150); p.click('dialog.ask button[value="1"]'); p.wait_for_timeout(250)
    ok(p.evaluate('window.__CP.reset') == 'a3', 'Reset code asks, then resets that admin')
    p.screenshot(path=f'{OUT}/en-1280-team.png', full_page=True)

    p.click('[data-tab="security"]'); p.wait_for_timeout(400)
    sc = p.inner_text('#cpPane')
    ok('You have no code yet' in sc and p.get_attribute('#cpPane a.btn', 'href').startswith('mfa.html?setup=1') and 'Without a second step (no code app, no Telegram): 1' in sc and 'Telegram connected' in sc and 'mfa.html?tg=1' in p.inner_html('#cpPane'), 'Security tab: my code, set-up link, Telegram way, who has neither')
    ok(p.is_visible('#cpScRemind'), 'a "Remind them" button for admins without a second step')
    p.locator('.cpn-sec').screenshot(path=f'{OUT}/en-1280-remind.png')
    p.click('#cpScRemind'); p.wait_for_timeout(150)
    ok('Orınbasar Mısal' in p.inner_text('dialog.ask'), 'it asks first and names who gets the reminder'); p.click('dialog.ask button[value="1"]'); p.wait_for_timeout(500)
    ok(p.evaluate('window.__CP.reminded') == 1 and 'Reminders sent: 1' in p.inner_text('body'), 'the reminder is sent and the page says how many')
    p.click('#cpScRemind'); p.wait_for_timeout(150); p.click('dialog.ask button[value="1"]'); p.wait_for_timeout(500)
    ok('already reminded today' in p.inner_text('body'), 'pressing again the same day says everyone was already reminded')
    p.click('[data-tab="team"]'); p.wait_for_timeout(300)
    ok('Reminded' in p.inner_text('[data-id="a2"]'), 'the team card shows when the admin was reminded')
    p.click('[data-tab="security"]'); p.wait_for_timeout(400)
    p.click('.cpn-rule'); p.wait_for_timeout(150)
    ok('(1)' in p.inner_text('dialog.ask'), 'switching the rule on says how many admins still need a code'); p.click('dialog.ask button[value="1"]'); p.wait_for_timeout(400)
    ok(p.evaluate('window.__CP.mfa') is True, 'the rule is switched on')
    p.screenshot(path=f'{OUT}/en-1280-security.png', full_page=True)
    ok(not errs, f'no page errors in the tools {errs}'); ctx.close()

    # Automatic posts (sql/202, control-auto.js)
    ctx, p, errs = open_page(br, page='control.html#auto'); p.wait_for_timeout(300)
    names = p.eval_on_selector_all('[data-kind="teacher_bday"] .cpa-row', 'els => els.map(e => e.dataset.s)')
    ok(names == ['misal-tort', 'misal-eki', 'misal-bir', 'misal-ush'], f'auto: next birthday first, no date last {names}')
    ok(p.locator('[data-kind="teacher_bday"] .cpa-row input:checked').count() == 2 and p.locator('[data-s="misal-ush"] input:disabled').count() == 1 and 'cpa-off' in p.get_attribute('[data-s="misal-eki"]', 'class'), 'auto: on by default, one off, no date = no switch')
    p.click('[data-s="misal-bir"] .cpn-sw'); p.wait_for_timeout(300)
    ok(p.evaluate('window.__CP.autoset') == [['teacher_bday', 'misal-bir', False]] and not p.is_checked('[data-s="misal-bir"] input'), 'auto: one teacher switched off')
    p.click('[data-s="misal-bir"] .cpn-sw'); p.wait_for_timeout(300)
    ok(p.evaluate('window.__CP.autoset.length') == 2 and p.is_checked('[data-s="misal-bir"] input'), 'auto: and on again')
    p.click('[data-s="misal-tort"] .cpn-sw'); p.wait_for_timeout(300)
    ok('from next year' in p.inner_text('body'), 'auto: a change on the birthday itself is explained')
    p.click('[data-f="off"]'); ok(p.locator('[data-kind="teacher_bday"] .cpa-row').count() == 2, 'auto: filter "Switched off"')
    p.click('[data-f="miss"]'); ok(p.locator('[data-kind="teacher_bday"] .cpa-row').count() == 4, 'auto: filter "Something missing"')
    p.click('[data-f="all"]'); p.fill('#cpaQ', 'eki'); ok(p.locator('[data-kind="teacher_bday"] .cpa-row').count() == 1, 'auto: search'); p.fill('#cpaQ', '')
    p.click('[data-see="misal-eki"]'); p.wait_for_timeout(150)
    ok('Happy Eki' in p.inner_text('#cpaDlg') and p.locator('#cpaDlg p b').count() == 1 and p.locator('#cpaDlg p img').count() == 0 and not p.evaluate('window.__HACK'), 'auto: preview, only bold and line breaks')
    p.click('#cpaDlg [data-li="0"]'); ok('Qutlı Eki' in p.inner_text('#cpaDlg'), 'auto: preview in another language'); p.click('#cpaDlg [data-x]')
    hrefs = p.eval_on_selector_all('#cpPane .cpn-log a', 'els => els.map(e => e.getAttribute("href"))')
    ok(hrefs == ['/news/', '/news/x/'] and 'Admin</b>' in p.inner_text('#cpPane'), 'auto: posts made and who changed what, nothing from outside is HTML')
    p.click('[data-kind="teacher_bday"] .cpa-head .cpn-sw'); p.wait_for_timeout(300)
    ok(p.evaluate('window.__CP.autoset.at(-1)') == ['teacher_bday', '', False] and p.locator('[data-kind="teacher_bday"] .cpa-dim').count() == 1, 'auto: the whole kind switched off')
    p.click('[data-tab="jobs"]'); p.wait_for_timeout(300); n = p.evaluate('window.__CP.autoset.length')
    ok(p.evaluate("document.getElementById('cpPane').onchange === null") and n == 4 and not errs, f'auto: other tabs are not touched {errs}'); ctx.close()
    # Certificate posts (sql/203)
    ctx, p, errs = open_page(br, page='control.html#auto'); p.wait_for_timeout(300); K = '[data-kind="cert"] '
    ok(p.locator(K + '.cpa-cert').count() == 3 and '1300' in p.inner_text(K) and '<b>Bir' in p.inner_text(K), 'cert: next post and results already posted')
    p.click(K + 'label:has([data-w="c12"])'); p.wait_for_timeout(300)
    ok(p.evaluate('window.__CP.autoset.at(-1)') == ['cert', 'c12', False] and not p.is_checked(K + '[data-w="c12"]'), 'cert: one student switched off')
    p.select_option(K + '[data-o="sat_min"]', '1300'); p.wait_for_timeout(300)
    ok(p.evaluate('window.__CP.copts.sat_min') == 1300 and p.input_value(K + '[data-o="sat_min"]') == '1300', 'cert: lowest SAT score')
    p.select_option(K + '[data-o="nat"]', 'A+'); p.wait_for_timeout(300); p.click(K + 'label:has([data-o="teachers"])'); p.wait_for_timeout(300)
    ok(p.evaluate('[window.__CP.copts.nat, window.__CP.copts.teachers, window.__CP.copts.sat_min]') == ['A+', False, 1300], 'cert: level and teachers, other rules kept')
    p.click(K + 'label:has([data-o="nat_on"])'); p.wait_for_timeout(300)
    ok(p.evaluate('window.__CP.copts.nat_on') is False and p.locator(K + '[data-o="nat"]').count() == 0, 'cert: national certificates off')
    p.click(K + 'summary'); p.click(K + 'label:has([data-done="7"])'); p.wait_for_timeout(300)
    ok(p.evaluate('[window.__CP.showid, window.__CP.shown]') == [7, False] and p.locator(K + 'details[open]').count() == 1, 'cert: a result taken out of a made post, the list stays open')
    p.click(K + '.cpa-head .cpn-sw'); p.wait_for_timeout(300)
    ok(p.evaluate('window.__CP.autoset.at(-1)') == ['cert', '', False] and not errs, f'cert: all certificate posts off {errs}')
    p.evaluate("window.__NOCERT = 1; CAU.tab(document.getElementById('cpPane'))"); p.wait_for_timeout(300)
    ok(p.locator(K).count() == 0 and p.locator('[data-kind="teacher_bday"]').count() == 1, 'cert: without sql/203 the birthday card still works'); ctx.close()
    ctx, p, errs = open_page(br, page='control.html#auto', mode='')
    p.evaluate("window.__NOAUTO = 1; CAU.tab(document.getElementById('cpPane'))"); p.wait_for_timeout(300)
    ok('202-auto-posts.sql' in p.inner_text('#cpPane'), 'auto: without sql/202 the tab says which file to run'); ctx.close()

    # a restricted admin: only his tools; an alert link opens the tile
    ctx, p, errs = open_page(br, me='{tools: ["storage", "errors"]}', page='control.html#cp-oracle')
    tabs = p.eval_on_selector_all('[data-tab]', 'els => els.map(e => e.dataset.tab)')
    ok(tabs == ['overview', 'storage', 'errors', 'security'], f'restricted admin: only his tabs {tabs}')
    ok(p.locator('.cpn-alerts [data-al]:disabled').count() == 7, 'restricted admin: alert switches read-only')
    ok(p.evaluate("document.querySelector('#cp-oracle').getBoundingClientRect().top < innerHeight"), 'a link to a tile (Telegram alert) shows that tile')
    ok(not errs, f'no page errors (restricted) {errs}'); ctx.close()
    # sql/153 not run yet: the old panel works, new tabs explain
    ctx, p, errs = open_page(br, me='null')
    ok(p.locator('.cpn-tile').count() == 7 and p.locator('.cpn-alerts').count() == 0, 'without sql/153: the panel still works')
    p.click('[data-tab="jobs"]'); p.wait_for_timeout(200)
    ok('153-control-panel-tools.sql' in p.inner_text('#cpPane'), 'without sql/153: a new tab says which file to run')
    ok(not errs, f'no page errors (no 153) {errs}'); ctx.close()

    ctx, p, errs = open_page(br)
    # everything green; nothing collected
    p.evaluate("""window.__CP.mode = ''; Object.values(window.__CP.tiles).forEach(x => { x.light = 'ok'; x.code = 'ok'; }); load()"""); p.wait_for_timeout(200)
    ok('Everything works' in p.inner_text('.cpn-sum') and p.locator('.cpn-sum.cpn-ok').count() == 1, 'all green: Everything works')
    p.evaluate("window.__CP.tiles = {}; load()"); p.wait_for_timeout(200)
    ok('Everything works' not in p.inner_text('#view') and 'No data has arrived yet' in p.inner_text('.cpn-sum'), 'no data is never called working'); ctx.close()

    ctx, p, errs = open_page(br, due='2026-12-26')
    ok('School holiday' in p.inner_text('#cp-journal') and p.locator('#cp-journal.cpn-ok').count() == 1 and '3 things' in p.inner_text('.cpn-sum'), 'school holiday: the journal needs no copy'); ctx.close()
    ctx, p, errs = open_page(br, mode='nosql')
    ok('150-control-panel.sql' in p.inner_text('#view'), 'missing sql/150 explained'); ctx.close()
    for role in ['teacher', 'student']:
        ctx, p, errs = open_page(br, role=role)
        ok('dashboard.html' in p.url and 'cp_home' not in p.evaluate('window.__CP.sent'), f'{role}: sent to the dashboard, nothing asked'); ctx.close()
    ctx, p, errs = open_page(br, page='storage.html'); p.wait_for_timeout(400)
    ok(p.url.endswith('control.html#storage') and p.get_attribute('[data-tab="storage"]', 'aria-selected') == 'true', 'storage.html opens the Storage tab'); ctx.close()

    # every code that cp_state can give has a sentence in 4 languages
    sql = open(os.path.join(ROOT, 'portal/sql/150-control-panel.sql'), encoding='utf-8').read()
    parts = re.split(r"\n  -- \d\. ", sql.split('/* ---------- the lights')[1].split('/* ---------- what the page reads')[0])[1:]
    codes = {}
    for name, part in zip(['site', 'backup', 'storage', 'oracle', 'jobs', 'telegram', 'journal'], parts):
        c = set(re.findall(r"cd := '(\w+)'", part))
        if name == 'jobs': codes['j'] = c - {'ok'}; c = {'ok', 'jobs'}
        codes[name] = c - {'nodata', 'stale'}
    codes['journal'].add('holiday')
    for lang in ['kaa', 'en', 'uz', 'ru']:
        for w, scheme in [(390, 'light'), (1280, 'dark')]:
            ctx, p, errs = open_page(br, lang=lang, width=w, scheme=scheme)
            if w == 390:
                miss = p.evaluate("(c) => Object.entries(c).flatMap(([k, v]) => v.map(x => `cp_${k}_${x}`)).filter(k => !TR[k] || !t(k, {}) || t(k, {}) === k)", {k: sorted(v) for k, v in codes.items()})
                ok(len(codes) == 8 and sum(map(len, codes.values())) > 20 and not miss, f'{lang}: a sentence for every state {miss}')
            p.evaluate("document.querySelectorAll('details').forEach(d => d.open = true)")
            wide = p.evaluate("document.documentElement.scrollWidth > innerWidth + 1")
            raw = [k for k in ['cp_', 'undefined', 'NaN', '{'] if k in p.inner_text('#view')]
            ok(not wide and not raw and not errs, f'{lang} {w}px {scheme}: fits, no raw keys {raw} {errs}')
            p.screenshot(path=f'{OUT}/{lang}-{w}-{scheme}.png', full_page=True)
            for tb in ['jobs', 'backups', 'errors', 'notices', 'changes', 'team', 'security', 'auto']:
                p.click(f'[data-tab="{tb}"]'); p.wait_for_timeout(350)
                p.evaluate("document.querySelectorAll('#cpPane details').forEach(d => d.open = true)")
                wide = p.evaluate("document.documentElement.scrollWidth > innerWidth + 1")
                pt = p.inner_text('#cpPane')
                raw = [k for k in ['undefined', 'NaN', '{'] if k in pt] + re.findall(r'(?<![a-z_.])cp_[a-z]\w*', pt)   # reg_cp_alert (a notice kind) and public.cp_settings (SQL) are real names
                if wide or raw or errs: ok(False, f'{lang} {w}px {scheme} {tb}: fits, no raw keys {raw} {errs}')
                if w == 390 and lang == 'kaa': p.screenshot(path=f'{OUT}/{lang}-{w}-{tb}.png', full_page=True)
            ok(True, f'{lang} {w}px {scheme}: every tab fits, no raw keys'); ctx.close()
    br.close()
print('\n' + ('ALL PASSED' if not problems else f'{len(problems)} FAILED'))
sys.exit(1 if problems else 0)
