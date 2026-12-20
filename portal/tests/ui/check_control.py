"""Control panel (portal/control.html, sql/150) in headless Chrome with fake-supabase.js and invented numbers.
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
  };
  window.__RPCFN = Object.fromEntries(Object.entries(F).map(([k, f]) => [k, (a) => { C.sent.push(k); return f(a || {}); }]));
})();"""

class Hd(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
class Sv(socketserver.ThreadingTCPServer): allow_reuse_address = True; daemon_threads = True
srv = Sv(('127.0.0.1', 0), Hd); threading.Thread(target=srv.serve_forever, daemon=True).start()
SITE = f'http://127.0.0.1:{srv.server_address[1]}/'
CALLS, FNSTATUS = [], [200]
CAL = json.dumps({'cal': {'breaks': [['winter', '2026-12-21', '2027-01-17', ['Q', 'W', 'Q', 'З']]]}})

def open_page(br, lang='en', role='admin', width=1280, scheme='light', mode='', due='2026-12-19', page='control.html'):
    ctx = br.new_context(viewport={'width': width, 'height': 900}, color_scheme=scheme, service_workers='block')
    ctx.route('**/supabase-js*', lambda r: r.fulfill(body=FAKE, content_type='text/javascript'))
    ctx.route('**/data/timetable.json*', lambda r: r.fulfill(body=CAL, content_type='application/json'))
    def fn(r):
        if r.request.method == 'OPTIONS': return r.fulfill(status=200, headers={'access-control-allow-origin': '*', 'access-control-allow-headers': '*'})
        CALLS.append({'auth': r.request.headers.get('authorization', ''), 'body': r.request.post_data})
        r.fulfill(status=FNSTATUS[0], content_type='application/json', body='{"ok":true}', headers={'access-control-allow-origin': '*'})
    ctx.route('**/functions/v1/storage-monitor', fn)
    ctx.route('https://fonts.googleapis.com/**', lambda r: r.fulfill(body='', content_type='text/css'))
    ctx.add_init_script(f"window.__ROLE={json.dumps(role)};window.__DATA={{}};window.__MODE={json.dumps(mode)};window.__DUE={json.dumps(due)};localStorage.setItem('portal-lang',{json.dumps(lang)});")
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
    p.click('#cp-jobs summary')
    li = p.locator('#cp-jobs li').all_inner_texts()
    ok('late books' in li[0] and 'did not start on time' in li[0], 'jobs: the late one comes first, in plain words')
    ok(any('brand-new-job' in x and 'has not had its turn' in x for x in li), 'jobs: an unknown job shows its own name')
    p.evaluate('load(true)'); p.wait_for_timeout(200)
    ok(p.evaluate("document.querySelector('#cp-jobs details').open"), 'auto refresh keeps the opened details open')
    ok('<1%' in p.evaluate("document.querySelector('#cp-storage').textContent") and p.get_attribute('#cp-storage .cpn-go', 'href') == 'storage.html', 'storage: list and link')
    ch = p.inner_text('.cpn-ch')
    ok('changed: 3' in ch and 'phone, address' in ch and 'System' in ch and 'brand_new_list' in ch and '<b>x</b>' in ch, 'recent changes: person, list, number, fields')
    ok([x.split() [-1] for x in p.locator('.cpn-wait').all_inner_texts()] == ['5', '2'], 'waiting work: menu numbers, biggest first')
    nav = p.evaluate("[...document.querySelectorAll('#nav > a')].map(a => a.getAttribute('href'))")
    ok('control.html' in nav and 'storage.html' not in nav, 'menu: Control panel is there, Storage is opened from it')
    p.screenshot(path=f'{OUT}/en-1280-light.png', full_page=True)
    p.click('#cpCheck'); p.wait_for_timeout(400)
    ok(len(CALLS) == 1 and CALLS[0]['auth'].startswith('Bearer ') and '"collect"' in (CALLS[0]['body'] or ''), 'Check now calls storage-monitor with the token')
    ok(p.is_enabled('#cpCheck') and 'Check now' in p.inner_text('#cpCheck'), 'the button comes back')
    FNSTATUS[0] = 500; p.click('#cpCheck'); p.wait_for_timeout(400); FNSTATUS[0] = 200
    ok('did not answer (500)' in p.inner_text('body') and p.is_enabled('#cpCheck'), 'a failed check is said in words')
    p.evaluate("window.__CP.mode = 'down'; load(true)"); p.wait_for_timeout(200)
    ok(p.locator('.cpn-tile').count() == 7, 'a lost connection keeps the last state on screen')
    ok(not errs, f'no page errors {errs}')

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
    ctx, p, errs = open_page(br, page='storage.html')
    ok(p.locator('#nav a.active[href="storage.html"]').count() == 1, 'Storage has its own menu line while it is open'); ctx.close()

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
            p.screenshot(path=f'{OUT}/{lang}-{w}-{scheme}.png', full_page=True); ctx.close()
    br.close()
print('\n' + ('ALL PASSED' if not problems else f'{len(problems)} FAILED'))
sys.exit(1 if problems else 0)
