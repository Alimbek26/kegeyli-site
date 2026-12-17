"""Public seminar pages and the portal (_src/seminars.py reading sem_public(), sql/102). Run after a build: python3 _src/build.py
Checks: joining portal rows with photos/attendance by date, odd data, no portal at build time, topics put on an open page, text never read as HTML.
Usage: python3 portal/tests/ui/check_seminars_site.py [output folder]"""
import http.server, json, os, socketserver, subprocess, sys, threading
from playwright.sync_api import sync_playwright
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-semsite'; os.makedirs(OUT, exist_ok=True)
bad = []
def expect(c, m):
    if not c: bad.append(m)
SAVED = json.load(open(ROOT + '/_src/data/seminars.json', encoding='utf-8'))
def load(rows):   # seminars.py in its own process with these portal rows
    f = OUT + '/rows.json'; json.dump(rows, open(f, 'w', encoding='utf-8')) if rows is not None else open(f, 'w').write('broken')
    r = subprocess.run([sys.executable, '-c', 'import sys,json;sys.path.insert(0,"_src");import seminars as S;h=lambda x:"/"+x;b=S.body("kaa",h,str,str);print("@@"+json.dumps([S.SEMINARS,list(S.PSUBS),b]))'],
                       cwd=ROOT, env=dict(os.environ, SEM_JSON=f), capture_output=True, text=True)
    expect(r.returncode == 0, 'build stopped: ' + r.stderr[-300:]); return json.loads(r.stdout.split('@@')[1]) if '@@' in r.stdout else [[], [], '']
at = lambda S, d: [s for s in S if s['date'] == d]

S, P, B = load(SAVED); expect(len(S) == len(SAVED) and len(at(S, '2026-11-28')[0]['attended']) == 21 and at(S, '2026-11-28')[0]['photos'], 'photos and the signed list must stay')
row = lambda d, **k: dict(d=d, at='10:00', topic=None, topic_tr=None, about=None, about_tr=None, who=['Атабек Жоқ'], **{}) | k
S, P, B = load([r for r in SAVED if r['d'] != '2026-12-26'] + [row('2027-02-03', at='14:30', topic='<b>Jańa</b>', who=['Есбергенов Атабек']), row('2026-12-19', topic='Ekinshi', who=['Бегалиева Жарқин']), row('2027-02-04')])
expect(not at(S, '2026-12-26') and not any('2026-12-26' in p for p in P), 'a cancelled seminar must leave the website')
n = at(S, '2027-02-03')[0]; expect(n['time'] == '14:30' and n['subj'] == 'math' and n['topic'] == ['<b>Jańa</b>'] * 4, f'a new seminar: {n}')
expect('&lt;b&gt;Jańa' in B and '<b>Jańa' not in B, 'a topic must be shown as text')
expect(len([p for p in P if '2026-12-19' in p]) == 2, 'two seminars on one day need two addresses'); expect(at(S, '2027-02-04')[0]['who'] == [], 'an unknown trainer must not stop the build')
moved = [dict(r, who=['Бегалиева Жарқин']) if r['d'] == '2026-11-28' else r for r in SAVED]
S, P, B = load(moved); expect('attended' not in at(S, '2026-11-28')[0], 'photos and attendance must not move to another trainer')
S, P, B = load(None); expect(len(S) >= 43, 'no portal and a broken copy: the list in seminars.py is used')

class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
class V(socketserver.ThreadingTCPServer): allow_reuse_address = True; daemon_threads = True
srv = V(('127.0.0.1', 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start(); BASE = f'http://127.0.0.1:{srv.server_address[1]}/'
new = [dict(r, topic='Funkciyalar hám <img src=x onerror=window.HACK=1>', about='Birinshi qatar\nEkinshi qatar', topic_tr={'en': 'Functions'}) if r['d'] == '2026-12-19' else r for r in SAVED]
with sync_playwright() as pw:
    br = pw.chromium.launch()
    def go(path, rows, width=1280):
        ctx = br.new_context(viewport={'width': width, 'height': 900}); errs = []
        ctx.route('**/*', lambda r: r.continue_() if '127.0.0.1' in r.request.url else r.fulfill(json=rows) if rows is not None and 'rpc/sem_public' in r.request.url else r.abort())
        p = ctx.new_page(); p.on('pageerror', lambda e: errs.append(str(e))); p.goto(BASE + path); p.wait_for_timeout(700); expect(not errs, f'{path}: {errs}'); return ctx, p
    c, p = go('teachers/seminars/', new); t = p.inner_text('.smrow[data-d="2026-12-19"] .smtopic'); expect(t.startswith('Funkciyalar hám <img'), f'list: {t}'); expect(not p.evaluate('window.HACK'), 'HTML in a topic was run')
    expect('Funkciyalar' in p.inner_text('.smnext:not([hidden]) h2') or not p.query_selector('.smnext[data-d="2026-12-19"]:not([hidden])'), 'next seminar card'); p.screenshot(path=OUT + '/list.png'); c.close()
    c, p = go('en/teachers/seminars/', new); expect(p.inner_text('.smrow[data-d="2026-12-19"] .smtopic') == 'Functions', 'English page: the translation is used'); c.close()
    c, p = go('teachers/seminars/2026-12-19/', new); expect('Funkciyalar' in p.inner_text('.sphero h2') and 'Ekinshi qatar' in p.inner_text('#spabout'), 'seminar page: topic and description'); p.screenshot(path=OUT + '/page.png'); c.close()
    c, p = go('teachers/seminars/2026-12-19/', SAVED); expect('keyinirek' in p.inner_text('.sphero h2') and not p.is_visible('#spabout'), 'no topic yet: the old text stays'); c.close()
    c, p = go('teachers/seminars/', None); expect(len(p.query_selector_all('.smrow')) == 43, 'portal unreachable: the page still works'); c.close()
    br.close()
print('\n'.join('PROBLEM  ' + x for x in bad) or 'All public seminar checks passed'); sys.exit(bool(bad))
