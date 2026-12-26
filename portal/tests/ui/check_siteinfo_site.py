"""Contact details and admission dates from the portal on the website (_src/infolive.py, sql/208). Needs a build made with invented values:
  KQ_INFO_FILE=portal/tests/ui/sample-siteinfo.json python3 _src/build.py   (restore the changed data files afterwards: git checkout -- portal/data timetable.json '*.ics')
Usage: python3 portal/tests/ui/check_siteinfo_site.py [output folder]"""
import http.server, json, os, re, sys, threading
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, '_src')); os.environ['KQ_INFO_FILE'] = os.path.join(HERE, 'sample-siteinfo.json')
import infolive as I
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-siteinfo-site'; os.makedirs(OUT, exist_ok=True); problems = []
def ok(c, what):
    print(('PASS  ' if c else 'FAIL  ') + what); c or problems.append(what)
rd = lambda *p: open(os.path.join(ROOT, *p), encoding='utf-8').read()

# the values typed in the code are the first values of the database
seed = rd('portal/sql/208-site-info.sql')
for k in ('phone', 'email', 'tg', 'tg2', 'hot', 'form', 'map', 'from', 'to', 'days'): ok(str(I._D[k]) in seed, f'the same first value in sql/208: {k}')
ok(all(a in seed for a in I._D['addr'].values()) and all(str(v) in seed for k, v in I._DA.items() if isinstance(v, str)), 'the same address and dates in sql/208')

# no old detail on any page (news, "What's new" and the leaders keep their texts, only the header and footer change)
OLD = [x for x in I._P if len(x) > 6]; RX = re.compile('|'.join(map(re.escape, sorted(OLD, key=len, reverse=True))) + '|' + I._D['from'] + '[–-]' + I._D['to'])
LG = {'kaa': '', 'en': 'en/', 'uz': 'uz/', 'ru': 'ru/'}; SKIPDIR = re.compile(r'^(portal|_src|files|photos|node_modules|\.git)(/|$)'); bad, n = {}, 0
for d, ds, fs in os.walk(ROOT):
    rel = os.path.relpath(d, ROOT).replace('\\', '/'); rel = '' if rel == '.' else rel + '/'
    ds[:] = [x for x in ds if not SKIPDIR.match(rel + x)]
    if 'index.html' not in fs or re.match(r'^((en|uz|ru)/)?news/archive/', rel): continue
    s = rd(rel + 'index.html'); n += 1; sub = re.sub(r'^(en|uz|ru)/', '', rel)
    if sub.startswith(I.SKIP) and '<main' in s: s = s[:s.find('<main')] + s[s.rfind('</main>'):]
    for m in RX.findall(s): bad.setdefault(m, []).append(rel)
ok(n > 1000 and not bad, f'{n} pages without old details ' + json.dumps({k: [len(v), v[:3]] for k, v in bad.items()}, ensure_ascii=False))
for l, p in LG.items():
    s = rd(p + 'contact/index.html'); ok(all(x in s for x in (I.PHONE_TXT, I.EMAIL, I.C['addr'][l], '09:00–18:00', I.TG)), f'contact page {l}')
    a = rd(p + 'admission/index.html'); ok(all(x in a for x in (I.ADM['apply'], I.ADM['mygov'], '2028')) and not re.search(r'(15|4)[ -](May|June|may|iyun|мая|июня)[ ,]+2027', a), f'admission page {l}')
    ok(I.FORM_KEY in a or any(I.FORM_KEY in rd(m) for m in re.findall(r'js/[0-9a-f]+\.js', a)), f'the form sends to the new mailbox {l}')
c = json.loads(rd('portal/data/site-info.json')); ok(c['contact']['phone'] == I.PHONE and c['admission']['open'] == I.ADM['open'] and c['contact']['rev'] == 4, 'the copy for the portal page')
ld = [json.loads(x) for x in re.findall(r'<script type="application/ld\+json">(.*?)</script>', rd('en/index.html'), re.S)]; t = json.dumps(ld, ensure_ascii=False); ok(I.PHONE in t and 'Mo-Fr 09:00-18:00' in t, 'data for Google')

class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start(); SITE = f'http://127.0.0.1:{srv.server_address[1]}/'
with sync_playwright() as pw:
    br = pw.chromium.launch(**({'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}))
    for name, now, strip in (('before', '2028-05-01T06:00:00Z', True), ('open', '2028-06-01T06:00:00Z', True), ('after', '2028-06-20T06:00:00Z', False), ('winter', '2028-01-20T06:00:00Z', False)):
        cx = br.new_context(viewport={'width': 1200, 'height': 900}, service_workers='block'); cx.route(lambda u: not u.startswith(SITE), lambda r: r.abort()); p = cx.new_page(); errs = []; p.on('pageerror', lambda e: errs.append(str(e))); p.clock.install(time=now)
        p.goto(SITE + 'en/admission/', wait_until='domcontentloaded'); p.clock.run_for(1500); p.wait_for_timeout(300)
        on = p.evaluate("[...document.querySelectorAll('.ast')].some(e=>e.offsetHeight>0)"); card = ' '.join(p.inner_text('.admcd').split()) if p.locator('.admcd').count() else ''
        ok(on == strip and '2028' in card and not errs, f'{name}: strip {on}; card: {card[:230]} {errs}'); p.screenshot(path=f'{OUT}/admission-{name}.png'); cx.close()
    cx = br.new_context(viewport={'width': 390, 'height': 800}, service_workers='block'); cx.route(lambda u: not u.startswith(SITE), lambda r: r.abort()); p = cx.new_page(); p.goto(SITE + 'ru/contact/', wait_until='domcontentloaded'); p.wait_for_timeout(400); ok(not p.evaluate('document.documentElement.scrollWidth > innerWidth'), 'contact page on a phone'); p.screenshot(path=f'{OUT}/contact-ru-phone.png', full_page=True); br.close()
print('ALL PASS' if not problems else f'{len(problems)} FAIL'); sys.exit(bool(problems))
