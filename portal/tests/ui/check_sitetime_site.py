"""Timetable, bell times, one-day changes and school year from the portal on the website (_src/timelive.py, sql/212).
The sample is made from the values in the code (next school year, one class, one subject and two bells more), so no name is typed here:
  python3 portal/tests/ui/check_sitetime_site.py sample /tmp/time.json
  KQ_TIME_FILE=/tmp/time.json python3 _src/build.py      (best in a copy of the repository: a build rewrites timetable.json and portal/data)
  python3 portal/tests/ui/check_sitetime_site.py <folder of the build> [output folder]"""
import http.server, json, os, re, subprocess, sys, threading
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.abspath(os.path.join(HERE, '..', '..', '..', '_src'))
if len(sys.argv) > 2 and sys.argv[1] == 'sample':
    d = json.loads(subprocess.run([sys.executable, os.path.join(SRC, 'timelive.py')], capture_output=True, text=True, check=True).stdout); C = d['table']['classes']
    for k in ('table', 'subj', 'bells', 'cal'): d[k]['rev'] = 5
    d['table']['from'] = '2027-09-02'; C['5-D'] = json.loads(json.dumps(C['5-A'])); a = sorted(d['names'])[0]; C['5-D']['fri']['8'] = [['x-chess', a]]; C['5-D']['fri']['9'] = [['x-chess', a]]
    d['subj']['list'].append(['x-chess', 'Shaxmat', 'Chess', '', '', '#123456'])
    d['bells']['list'] = [['08:30', '09:15'], ['09:20', '10:05'], ['10:10', '10:55'], ['11:00', '11:45'], ['11:50', '12:35'], ['13:00', '13:45'], ['13:50', '14:35'], ['14:40', '15:25'], ['15:30', '16:15']]
    d['cal'].update(year='2027/2028', terms=[['2027-09-02', '2027-11-03'], ['2027-11-10', '2027-12-26'], ['2028-01-10', '2028-03-19'], ['2028-03-29', '2028-05-25']], off=[{'d': '2027-10-01', 'k': 'teachers'}, {'d': '2028-02-07', 'n': ['Úlgi kúni', 'Sample day', '', '']}])
    d['changes'] = []; json.dump(d, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False); sys.exit()
from playwright.sync_api import sync_playwright
ROOT = os.path.abspath(sys.argv[1]); OUT = sys.argv[2] if len(sys.argv) > 2 else '/tmp/kq-shots-sitetime-site'; os.makedirs(OUT, exist_ok=True); problems = []
def ok(c, what):
    print(('PASS  ' if c else 'FAIL  ') + what); c or problems.append(what)
rd = lambda *p: open(os.path.join(ROOT, *p), encoding='utf-8').read()

t = json.loads(rd('timetable.json')); P = json.loads(rd('portal/data/timetable.json')); copy = json.loads(rd('portal/data/site-time.json'))
ok(t['date'] == '02.09.2027' and t['classes']['5-D']['fri']['9'][0][0] == 'x-chess', 'timetable.json: new class, new subject, ninth lesson')
ok(P['bells'][0] == ['8:30', '9:15'] and len(P['bells']) == 9 and '5-D' in json.dumps(P), 'the file for the portal: bells and class'); ok(copy['table']['rev'] == 5, 'the spare copy')
for l, w, n in (('', 'Shaxmat', 'Úlgi kúni'), ('en/', 'Chess', 'Sample day'), ('uz/', 'Shaxmat', 'Úlgi kúni'), ('ru/', 'Shaxmat', 'Úlgi kúni')):
    s = rd(l + 'timetable/index.html'); ok(w in s and '5-D' in s and '8:30' in s, f'timetable page {l or "kaa"}')
    s = rd(l + 'calendar/index.html'); ok('2027/2028' in s and n in s and '2026/2027' not in re.sub(r'<(header|footer).*?</\1>', '', s, flags=re.S), f'calendar page {l or "kaa"}')
    s = rd(l + 'documents/index.html'); ok('timetable/#5-d' in s, f'documents {l or "kaa"}: the old PDF files are not offered')
ics = [os.path.join(d, f) for d, _, fs in os.walk(ROOT) if '/_src' not in d and '/portal' not in d for f in fs if f.endswith('.ics') and 'DTSTART;VALUE=DATE:20270902' in open(os.path.join(d, f), encoding='utf-8').read()]; ok(ics, f'calendar files for the phone: {len(ics)}')

class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start(); SITE = f'http://127.0.0.1:{srv.server_address[1]}/'
NEW = [{'d': '2027-09-06', 'k': 'cancel', 'c': '5-D', 'p': 2, 'n': 'Kabinet 12'}]
with sync_playwright() as pw:
    br = pw.chromium.launch(**({'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}))
    for name, live, w in (('live', True, 1200), ('phone', True, 390), ('portal-away', False, 1200)):
        cx = br.new_context(viewport={'width': w, 'height': 900}, service_workers='block'); hits = []
        def route(r):
            u = r.request.url
            if u.endswith('/rpc/tc_changes'): hits.append(u); return r.fulfill(json=NEW, headers={'access-control-allow-origin': '*'}) if live else r.abort()
            return r.continue_() if u.startswith(SITE) else r.fulfill(status=204, headers={'access-control-allow-origin': '*', 'access-control-allow-headers': '*'}) if r.request.method == 'OPTIONS' else r.abort()
        cx.route('**/*', route); cx.add_init_script("try{localStorage.setItem('ttmode','class');localStorage.setItem('ttcls','5-D')}catch(e){}")
        p = cx.new_page(); errs = []; p.on('pageerror', lambda e: errs.append(str(e))); p.clock.install(time='2027-09-06T04:30:00Z'); p.goto(SITE + 'en/timetable/', wait_until='domcontentloaded'); p.clock.run_for(1500); p.wait_for_timeout(400); p.clock.run_for(500)
        b = ' '.join(p.inner_text('.ttmain').split()); ok(len(hits) == 1 and ('Kabinet 12' in b) == live and '9:20' in b and not errs, f'{name}: a cancelled lesson {"is shown at once" if live else "is not known, the page works"} {errs}')
        ok(p.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'), f'{name}: nothing sticks out'); p.screenshot(path=f'{OUT}/timetable-{name}.png'); cx.close()
print('ALL PASS' if not problems else f'{len(problems)} FAIL'); sys.exit(bool(problems))
