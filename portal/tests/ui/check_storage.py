"""Storage dashboard (since sql/153 the Storage tab of portal/control.html; storage.html sends people there; sql/145) in headless Chrome with fake-supabase.js and invented numbers.
Checks: four cards with gauges, the overall strip picks the fullest service, forecasts, Refresh calls storage-monitor with the admin's
token, range chips, the Oracle setup (key shown once, kept on screen during auto refresh), a silent server, a missing sql/145,
teachers sent away, 4 languages at 390 and 1280 px in light and dark. Screenshots go to the output folder.
Usage: CHROME=/usr/bin/google-chrome python3 portal/tests/ui/check_storage.py [output folder]"""
import http.server, json, os, socketserver, sys, threading
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-storage'; os.makedirs(OUT, exist_ok=True)
FAKE = open(os.path.join(HERE, 'fake-supabase.js'), encoding='utf-8').read()
problems = []
def ok(c, what):
    print(('PASS  ' if c else 'FAIL  ') + what); c or problems.append(what)

RPC = r"""
(function () {
  const now = Date.now(), H = 3600e3, D = 24 * H, iso = (t) => new Date(t).toISOString(), GB = 1024 ** 3, MB = 1024 ** 2;
  const S = window.__SM = { sent: [], oracle: window.__ORACLE, ready: false, noSql: window.__NOSQL };
  const hist = [];
  for (let d = 29; d >= 0; d--) {
    const t = iso(now - d * D);
    hist.push({ t, s: 'github', v: { gh: 300 * MB + (29 - d) * 2 * MB } }, { t, s: 'supabase', v: { db: 60 * MB + (29 - d) * 1.5 * MB } },
              { t, s: 'r2', v: { r2: 7.6 * GB + (29 - d) * 0.05 * GB } });
    if (S.oracle) hist.push({ t, s: 'oracle', v: { disk: 20 * GB + (29 - d) * 0.1 * GB, mem: 3 * GB, cpu: 12 } });
  }
  const latest = {
    github: { at: iso(now - 20 * 60e3), ok: true, data: { repo_bytes: 358 * MB, pages_bytes: 410 * MB, repos: [{ name: 'Mysal/site', bytes: 358 * MB,
      runs: [{ name: 'Build site', status: 'completed', result: 'success', at: iso(now - 2 * H), url: 'https://example.com/1' },
             { name: 'Site watch', status: 'completed', result: 'failure', at: iso(now - 5 * H), url: 'https://example.com/2' },
             { name: 'TG news', status: 'in_progress', result: null, at: iso(now - 60e3), url: 'https://example.com/3' }] }] } },
    supabase: { at: iso(now - 20 * 60e3), ok: true, data: { db_bytes: 104 * MB, storage_bytes: 0.12 * MB, storage_files: 6, users: 57, mau: 41,
      tables: [{ name: 'public.pj_marks', bytes: 31 * MB, rows: 65000 }, { name: 'public.qb_questions', bytes: 9 * MB, rows: 4100 }] } },
    r2: { at: iso(now - 20 * 60e3), ok: true, data: { bytes: 9.05 * GB, objects: 12345, class_a: 120000, class_b: 2400000,
      buckets: [{ name: 'kegeyli-public', bytes: 8 * GB, objects: 12000, folders: [{ name: 'tg', bytes: 6 * GB, n: 9000 }, { name: 'library', bytes: 1 * GB, n: 2000 }], biggest: [{ key: 'tg/2025/big-video.mp4', bytes: 180 * MB }] },
                { name: 'kegeyli-private', bytes: 1.05 * GB, objects: 345, folders: [{ name: 'db-backups', bytes: 1 * GB, n: 4 }], biggest: [] }] } },
  };
  if (S.oracle) latest.oracle = { at: iso(now - (S.oracle === 'silent' ? 45 : 2) * 60e3), ok: true, data: { host: 'kq-oracle', os: 'Ubuntu 22.04', uptime_s: 9 * 86400,
    load: [0.3, 0.2, 0.1], cpus: 2, cpu_pct: 14, mem_total: 12 * GB, mem_used: 3.2 * GB, disks: [{ mount: '/', total: 45 * GB, used: 23 * GB }, { mount: '/data', total: 100 * GB, used: 5 * GB }],
    services: [{ name: 'jurnal-api', active: true }, { name: 'caddy', active: true }, { name: 'piima-bot', active: false }], top: [{ name: 'python3', cpu: 9.5, mem: 4.1 }] } };
  const features = window.__NOFX ? undefined : {
    now: { db_at: iso(now - 20 * 60e3), r2_at: iso(now - 20 * 60e3),
      db: { tests: 15 * MB, journal: 14 * MB, audit: 3 * MB, chess: 0.3 * MB, other: 0.2 * MB, system: 2 * MB },
      r2: { tg: 6 * GB, students: 8 * MB, other: 3 * MB, library: 1 * GB },
      unmatched: [{ name: 'public.mystery_table', bytes: 0.2 * MB }], r2_other: [{ name: 'kegeyli-public/general', bytes: 3 * MB }] },
    then: { db_at: iso(now - 29 * D), r2_at: iso(now - 29 * D), db: { tests: 10 * MB, journal: 14 * MB, audit: 3 * MB, system: 2 * MB }, r2: { tg: 5 * GB, students: 8 * MB, library: 1 * GB } } };
  S.cl = [
    { key: 'audit', choices: [180, 365, 730], enabled: false, keep_days: 365, rows: 3698, old: 0, bytes: 3.2 * MB, oldest: iso(now - 18 * D), last_run_at: null, last_deleted: null, total_deleted: 0 },
    { key: 'cron_log', choices: [7, 30, 90], enabled: false, keep_days: 30, rows: 4031, old: 1200, bytes: 0.7 * MB, oldest: iso(now - 40 * D), last_run_at: null, last_deleted: null, total_deleted: 0 }];
  const F = {
    cp_home: () => ({ now: iso(now), tiles: {}, changes: [], me: { tools: ['storage'], mfa_required: false, aal: 'aal1', alerts: {} } }),
    sd_home: (a) => S.noSql ? { __error: { message: 'Could not find the function public.sd_home(p_days) in the schema cache', code: 'PGRST202' } }
      : ({ now: iso(now), oracle_ready: S.ready, limits: { gh_repo: GB, gh_pages: GB, sb_db: 500 * MB, sb_storage: GB, sb_mau: 50000, r2_storage: 10 * GB, r2_class_a: 1e6, r2_class_b: 1e7 },
          latest, features, failed: { github: { at: iso(now - 10 * 60e3), error: 'GitHub 403 on /repos/x' } }, history: a.p_days <= 7 ? hist.slice(-28) : hist }),
    sd_cleanup_info: () => window.__NOCL ? { __error: { message: 'Could not find the function public.sd_cleanup_info', code: 'PGRST202' } } : S.cl,
    sd_cleanup_set: (a) => { const c = S.cl.find(x => x.key === a.p_key); c.enabled = a.p_enabled; c.keep_days = a.p_keep; return null; },
    sd_cleanup_now: (a) => { const c = S.cl.find(x => x.key === a.p_key); const n = c.old; c.rows -= n; c.old = 0; c.last_run_at = iso(now); c.last_deleted = n; return n; },
    sd_oracle_new_key: () => { S.ready = true; return 'kqo_invented0000000000000000000000000000000000'; },
  };
  window.__RPCFN = Object.fromEntries(Object.entries(F).map(([k, f]) => [k, (a) => { S.sent.push([k, a]); return f(a || {}); }]));
})();"""

class Hd(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
class Sv(socketserver.ThreadingTCPServer): allow_reuse_address = True; daemon_threads = True
srv = Sv(('127.0.0.1', 0), Hd); threading.Thread(target=srv.serve_forever, daemon=True).start()
SITE = f'http://127.0.0.1:{srv.server_address[1]}/'
CALLS = []

def open_page(br, lang='en', role='admin', width=1280, scheme='light', oracle='live', nosql=False, nofx=False, nocl=False):
    ctx = br.new_context(viewport={'width': width, 'height': 900}, color_scheme=scheme)
    ctx.route('**/supabase-js*', lambda r: r.fulfill(body=FAKE, content_type='text/javascript'))
    def fn(r):
        if r.request.method == 'OPTIONS':
            return r.fulfill(status=200, headers={'access-control-allow-origin': '*', 'access-control-allow-headers': '*'})
        CALLS.append({'auth': r.request.headers.get('authorization', ''), 'body': r.request.post_data})
        r.fulfill(status=200, content_type='application/json', body='{"ok":true}', headers={'access-control-allow-origin': '*'})
    ctx.route('**/functions/v1/storage-monitor', fn)
    ctx.route('https://fonts.googleapis.com/**', lambda r: r.fulfill(body='', content_type='text/css'))
    ctx.add_init_script(f"window.__ROLE={json.dumps(role)};window.__DATA={{}};window.__ORACLE={json.dumps(oracle)};window.__NOSQL={json.dumps(nosql)};window.__NOFX={json.dumps(nofx)};window.__NOCL={json.dumps(nocl)};localStorage.setItem('portal-lang',{json.dumps(lang)});")
    ctx.add_init_script(RPC)
    p = ctx.new_page(); errs = []
    p.on('pageerror', lambda e: errs.append(str(e)))
    p.on('console', lambda m: m.type == 'error' and 'net::ERR' not in m.text and '404' not in m.text and errs.append(m.text))
    p.goto(SITE + 'portal/storage.html'); p.wait_for_timeout(900)   # old address: lands on control.html#storage
    return ctx, p, errs

with sync_playwright() as pw:
    br = pw.chromium.launch(**({'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}))

    ctx, p, errs = open_page(br)
    txt = p.inner_text('#view')
    ok(p.url.endswith('control.html#storage') and p.get_attribute('[data-tab="storage"]', 'aria-selected') == 'true' and p.is_hidden('#cpPane'), 'the old address opens the Storage tab of the control panel')
    ok(p.locator('.smd-grid > .smd-card').count() == 4, 'four cards')
    ok('Fullest: Cloudflare R2' in p.inner_text('.smd-hero') and 'Close to a limit!' in txt, 'overall strip names R2 (90.5 %) as the fullest')
    ok(p.locator('.smd-hero.smd-bad').count() == 1, 'above 90 % makes the strip red')
    ok('358 MB of 1.00 GB' in txt, 'GitHub repository bar in bytes')
    ok('104 MB of 500 MB' in txt and '41 of 50,000' in txt, 'Supabase database and monthly users')
    ok('120,000 of 1,000,000' in txt, 'R2 Class A operations')
    ok('Full in ~' in txt, 'forecast for a growing service')
    ok('Last check failed: GitHub 403' in p.inner_text('.smd-card:nth-child(1)') and txt.count('Last check failed') == 1, 'a newer failed check shows on its card only')
    ok('Live' in txt and 'stopped' in txt, 'Oracle: live badge and a stopped service')
    fx = p.inner_text('.smd-fx') if p.locator('.smd-fx').count() else ''
    rows = p.eval_on_selector_all('.smd-fx-row', 'els => els.map(e => e.dataset.f)')
    ok('Where the space goes' in fx and rows[0] == 'tg' and rows[-1] == 'other', 'space by feature: biggest first, Other last')
    ok('Telegram news archive' in fx and 'Files 6.00 GB' in fx and '60% of the limit' in fx, 'feature row shows files and share of the R2 limit')
    ok('+1.00 GB' in p.inner_text('[data-f="tg"]') and '+5.00 MB' in p.inner_text('[data-f="tests"]'), 'growth inside the chosen range')
    ok('no change' in p.inner_text('[data-f="journal"]'), 'a feature that did not grow says so')
    ok('Database 2.00 MB' not in p.inner_text('[data-f="system"]') and 'Database 71.5 MB' in p.inner_text('[data-f="system"]'), 'Postgres files outside the tables are counted under System (104 MB total)')
    p.click('.smd-fx summary'); p.wait_for_timeout(150)
    ok('mystery_table' in fx + p.inner_text('.smd-fx') and 'public/general' in p.inner_text('.smd-fx'), 'Other lists the unmatched tables and folders')
    cl = p.inner_text('.smd-cl') if p.locator('.smd-cl').count() else ''
    ok('Clean-up tips' in cl and 'Timer log' in cl and 'Change log (audit)' in cl and 'Keep tidy: off' in cl, 'clean-up card lists the two logs, both off')
    ok('1,200 old lines' in p.inner_text('[data-cl="cron_log"]') and 'No old lines' in p.inner_text('[data-cl="audit"]'), 'clean-up shows what would be freed')
    ok(p.locator('[data-cl-now]').count() == 0, 'no Tidy now while a tip is off')
    p.once('dialog', lambda d: d.dismiss()); p.click('[data-cl="cron_log"] [data-cl-on]'); p.wait_for_timeout(300)
    ok(not [x for x in p.evaluate("window.__SM.sent") if x[0] == 'sd_cleanup_set'] and not p.is_checked('[data-cl="cron_log"] [data-cl-on]'), 'saying no to the question changes nothing')
    p.once('dialog', lambda d: d.accept()); p.click('[data-cl="cron_log"] [data-cl-on]'); p.wait_for_timeout(500)
    sent = [x[1] for x in p.evaluate("window.__SM.sent") if x[0] == 'sd_cleanup_set']
    ok(sent == [{'p_key': 'cron_log', 'p_enabled': True, 'p_keep': 30}] and 'Keep tidy: on' in p.inner_text('[data-cl="cron_log"]'), 'switching on asks first, then saves key + keep days')
    p.select_option('[data-cl="cron_log"] [data-cl-keep]', '7'); p.wait_for_timeout(500)
    ok(p.evaluate("window.__SM.sent.filter(x => x[0] === 'sd_cleanup_set').at(-1)[1].p_keep") == 7, 'changing keep days saves them')
    p.once('dialog', lambda d: d.accept()); p.click('[data-cl="cron_log"] [data-cl-now]'); p.wait_for_timeout(500)
    ok([x for x in p.evaluate("window.__SM.sent") if x[0] == 'sd_cleanup_now'] and '1,200 lines deleted' in p.inner_text('[data-cl="cron_log"]'), 'Tidy now asks, deletes and shows the result')
    p.click('.smd-card:nth-child(1) summary'); p.wait_for_timeout(150)
    ok('Build site' in p.inner_text('.smd-card:nth-child(1)'), 'GitHub details list the latest runs')
    p.screenshot(path=f'{OUT}/en-1280-light.png', full_page=True)
    p.click('#smRefresh'); p.wait_for_timeout(600)
    ok(len(CALLS) == 1 and CALLS[0]['auth'].startswith('Bearer ') and '"collect"' in (CALLS[0]['body'] or ''), 'Refresh calls storage-monitor with the token')
    ok(p.evaluate("window.__SM.sent.filter(x => x[0] === 'sd_home').length") >= 2, 'page reads sd_home again after Refresh')
    p.click('[data-r="7"]'); p.wait_for_timeout(300)
    ok(p.evaluate("window.__SM.sent.filter(x => x[0] === 'sd_home').at(-1)[1].p_days") == 7 and p.get_attribute('[data-r="7"]', 'aria-pressed') == 'true', '7-day range asks for 7 days')
    ok(not errs, f'no page errors {errs}'); ctx.close()

    ctx, p, errs = open_page(br, oracle=None)
    ok(p.locator('.smd-setup').count() == 1, 'Oracle setup card when the server never reported')
    p.click('#smMakeKey'); p.wait_for_timeout(300)
    ok('kqo_invented' in p.inner_text('#smKey') and 'install.sh' in p.inner_text('#smKey'), 'key and install command are shown')
    p.evaluate("SM.load(true)"); p.wait_for_timeout(300)
    ok('kqo_invented' in p.inner_text('#view'), 'auto refresh keeps the one-time key on screen')
    p.screenshot(path=f'{OUT}/en-1280-setup.png', full_page=True)
    ok(not errs, f'no page errors (setup) {errs}'); ctx.close()

    ctx, p, errs = open_page(br, oracle='silent')
    ok('Server silent for 45 minutes' in p.inner_text('#view'), 'a silent server is flagged'); ctx.close()

    ctx, p, errs = open_page(br, nosql=True)
    ok('not in the database yet' in p.inner_text('#view'), 'missing sql/145 explained in plain words'); ctx.close()

    ctx, p, errs = open_page(br, nofx=True)
    ok(p.locator('.smd-fx').count() == 0 and p.locator('.smd-grid > .smd-card').count() == 4 and not errs, 'without sql/151 the page works as before'); ctx.close()
    ctx, p, errs = open_page(br, nocl=True)
    ok(p.locator('.smd-cl').count() == 0 and p.locator('.smd-fx').count() == 1 and not errs, 'without sql/152 there is no clean-up card and no error'); ctx.close()

    ctx, p, errs = open_page(br, role='teacher')
    ok('dashboard.html' in p.url, 'teachers are sent to the dashboard'); ctx.close()

    for lang in ['kaa', 'en', 'uz', 'ru']:
        for w, scheme in [(390, 'light'), (1280, 'dark')]:
            ctx, p, errs = open_page(br, lang=lang, width=w, scheme=scheme)
            wide = p.evaluate("document.documentElement.scrollWidth > innerWidth + 1")
            raw = [k for k in ['sm_', 'undefined', 'NaN'] if k in p.inner_text('#view')]
            ok(not wide and not raw and not errs, f'{lang} {w}px {scheme}: fits, no raw keys {raw} {errs}')
            p.screenshot(path=f'{OUT}/{lang}-{w}-{scheme}.png', full_page=True); ctx.close()
    br.close()

print('\n' + ('ALL PASSED' if not problems else f'{len(problems)} FAILED'))
sys.exit(1 if problems else 0)
