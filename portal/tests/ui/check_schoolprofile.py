"""School profile for universities (portal/schoolprofile.html, sql/214) in headless Chrome, invented pupils. Needs pdftotext, opencv-python-headless and
npm i --prefix /tmp/pdflib pdf-lib@1.17.1 @pdf-lib/fontkit@1.1.1. Usage: CHROME=/usr/bin/google-chrome python3 portal/tests/ui/check_schoolprofile.py [folder]"""
import http.server, json, os, random, re, socketserver, subprocess, sys, threading
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-spr'; os.makedirs(OUT, exist_ok=True); LIB = '/tmp/pdflib/node_modules/'
R = random.Random(4); NAT = 'Umumtaʼlim fanini bilish'; problems = []
cls = [dict(id=i + 1, year_id='Y', name=n, grade=int(n.split('-')[0])) for i, n in enumerate(['9-A', '9-B', '10-A', '11-A', '11-B'])]
st = [dict(id=f'p{i}', full_name=f'Testov Mısal{i}', status='studying', current_class_id=i % 5 + 1, left_on=None) for i in range(100)] + [dict(id=f'g{i}', full_name=f'Sınaqov Joq{i}', status='graduated', current_class_id=None, left_on='2026-06-20') for i in range(10)]
certs = [(f'p{i}', NAT, s, R.choice(['A+', 'A', 'B', 'C']), '60') for i in range(40) for s in ('Matematika', 'Fizika')] + [(f'p{i}', 'IELTS (Academic)', 'Ingliz tili', 'B2', '6.5') for i in range(5)] + [(f'p{i}', 'Digital SAT', 'SAT', None, '1210') for i in range(3)]
DATA = dict(students=st, classes=cls, academic_years=[dict(id='Y', is_current=True)], teachers=[dict(slug=f't{i}', kind='teacher') for i in range(12)], notifications=[],
    student_exam_certificates=[dict(zip(('student_id', 'cert_type', 'subject', 'level', 'result'), c), id=i) for i, c in enumerate(certs)], uni_applications=[dict(id=i, student_id=f'g{i}', stage='enrolled') for i in range(7)],
    pj_journals=[dict(id=1, class_id=4, subject='Algebra', assessed=True)], pj_lessons=[dict(id=n, journal_id=1, max_score=10) for n in (1, 2, 3)], pj_marks=[dict(lesson_id=n, piima_student_id=k, grade='9', absent=False) for n in (1, 2, 3) for k in range(20)])
def need(ok, what):
    print(('PASS ' if ok else 'FAIL ') + what)
    if not ok: problems.append(what)
class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), Quiet); port = srv.server_address[1]; threading.Thread(target=srv.serve_forever, daemon=True).start()
FAKE = open(os.path.join(HERE, 'fake-supabase.js'), encoding='utf-8').read(); JS = dict(content_type='application/javascript', headers={'Access-Control-Allow-Origin': '*'})
# a pretend spr_desk() (sql/215) that keeps the versions in the page
RPC = '''(() => { const V = []; const fix = () => { const c = window.supabase && window.supabase.createClient; if (!c || c.kq) return; window.supabase.createClient = (...a) => { const s = c(...a), r = s.rpc.bind(s);
  s.rpc = (n, a) => { if (n !== 'spr_desk') return r(n, a); const q = a.req, li = () => V.map(({ data, ...x }) => x);
    if (a.action === 'save') { const k = (d) => JSON.stringify({ ...d, F: { ...d.F, size: 0 } }); if (!V[0] || k(V[0].data) !== k(q.data)) V.unshift({ id: V.length + 1, year: q.year, at: '2026-12-27T05:00:00Z', by: 'Admin', code: 'K7QM2XPA94H' + 'TUVW'[V.length], data: JSON.parse(JSON.stringify(q.data)) }); return Promise.resolve({ data: { id: V[0].id, code: V[0].code, items: li() }, error: null }); }
    if (a.action === 'get') return Promise.resolve({ data: { item: V.find(x => x.id === q.id) }, error: null }); return Promise.resolve({ data: { items: li() }, error: null }); }; return s; }; window.supabase.createClient.kq = 1; };
  let S; Object.defineProperty(window, 'supabase', { configurable: true, get: () => S, set: (v) => { S = v; fix(); } }); })();'''
def scan(f):   # what a phone reads from page 1
    import cv2
    subprocess.run(['pdftoppm', '-r', '200', '-f', '1', '-l', '1', '-png', f, f[:-4]], check=True); im = cv2.imread(f[:-4] + '-1.png'); return cv2.QRCodeDetector().detectAndDecode(im[int(im.shape[0] * .8):])[0]
def page(br, width=1360, lang='en', role='admin'):
    ctx = br.new_context(viewport=dict(width=width, height=950), service_workers='block', accept_downloads=True)
    ctx.add_init_script(f"window.__DATA = {json.dumps(DATA, ensure_ascii=False)}; window.__ROLE = '{role}'; {RPC} localStorage.setItem('portal-lang', '{lang}');")
    ctx.route(re.compile(r'https://cdn\.jsdelivr\.net/npm/@supabase/.*'), lambda r: r.fulfill(body=FAKE, content_type='application/javascript')); ctx.route(re.compile(r'https://(fonts|accounts|api)\..*'), lambda r: r.abort())
    ctx.route(re.compile(r'.*/npm/pdf-lib@.*'), lambda r: r.fulfill(path=LIB + 'pdf-lib/dist/pdf-lib.esm.min.js', **JS))
    ctx.route(re.compile(r'.*/npm/@pdf-lib/fontkit.*'), lambda r: r.fulfill(body=open(LIB + '@pdf-lib/fontkit/dist/fontkit.umd.min.js', encoding='utf-8').read() + '\nexport default globalThis.fontkit;', **JS))
    p = ctx.new_page(); errs = []; p.on('pageerror', lambda e: errs.append(str(e))); p.goto(f'http://127.0.0.1:{port}/portal/schoolprofile.html'); p.wait_for_selector('#sprP svg, #view .empty', state='attached', timeout=12000); p.wait_for_timeout(300); return ctx, p, errs
def pdf(p, name):
    with p.expect_download() as d: p.click('#sprPdf')
    f = f'{OUT}/{name}.pdf'; d.value.save_as(f); return d.value.suggested_filename, subprocess.run(['pdftotext', '-layout', f, '-'], capture_output=True, text=True).stdout
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path=os.environ.get('CHROME') or None); ctx, p, errs = page(br)
    need(p.locator('#sprP svg').count() == 2 and not errs, f'two pages, no errors {errs[:1]}'); need('No College Board code' in p.inner_text('#sprC') and 'say 7' in p.inner_text('#sprC'), 'missing code and different numbers are said'); p.screenshot(path=f'{OUT}/a.png')
    p.fill('[data-f=ceeb]', '654321'); p.wait_for_timeout(400); need('No College Board code' not in p.inner_text('#sprC') and '654321' in p.inner_html('#sprP'), 'the code is on the paper while typing')
    name, tx = pdf(p, 'a4'); need(name == 'kegeyli-school-profile-2026-2027.pdf' and '654321' in tx and 'Kegeyli rayonı' in tx and 'National subject certificates' in tx, 'the PDF has the text as text'); need(not re.search('Testov|Sınaqov|Mısal|undefined|NaN', tx), 'no pupil is named in the PDF')
    need(p.locator('[data-v]').count() == 1 and 'K7QM-2XPA-94HT' in tx, 'the download saved the version; the code is on the paper'); got = scan(f'{OUT}/a4.pdf'); need(got == 'https://kegeyliqm.uz/en/verify/profile/?c=K7QM2XPA94HT', f'the QR code can be scanned: {got}')
    pdf(p, 'again'); need(p.locator('[data-v]').count() == 1, 'the same profile again: no second version')
    with p.expect_download() as d: p.click('[data-a=draft]')
    d.value.save_as(f'{OUT}/draft.pdf'); need(d.value.suggested_filename.endswith('-draft.pdf') and p.locator('[data-v]').count() == 1 and not scan(f'{OUT}/draft.pdf'), 'a draft has no code and saves nothing'); p.click('#s-v > summary'); p.fill('[data-f=ceeb]', '111111'); p.wait_for_timeout(300); p.click('[data-v]'); p.wait_for_timeout(300)
    need('654321' in p.inner_html('#sprP') and p.locator('[data-f]').count() == 0, 'the old version is as it was and cannot be edited'); p.click('[data-a=back]'); p.wait_for_timeout(200); need('111111' in p.inner_html('#sprP'), 'back to the current one'); p.fill('[data-f=year]', 'soon'); p.click('#sprPdf'); p.wait_for_timeout(300); need('2026–2027' in p.inner_text('#toasts') and p.locator('[data-v]').count() == 1, 'a wrong school year is said in words'); p.fill('[data-f=year]', '2026–2027'); p.wait_for_timeout(300)
    p.click('#s-parts > summary'); p.click('[data-p=olymp]'); p.wait_for_timeout(300); need('Olympiads' not in p.inner_html('#sprP'), 'a part switched off is gone')
    p.click('[data-size=Letter]'); need('letter' in pdf(p, 'letter')[0] and 'Page size:       612 x 792' in subprocess.run(['pdfinfo', f'{OUT}/letter.pdf'], capture_output=True, text=True).stdout, 'US Letter')
    p.reload(); p.wait_for_selector('#sprP svg'); need('111111' in p.inner_html('#sprP') and 'Olympiads' not in p.inner_html('#sprP'), 'what was typed stays'); ctx.close()
    ctx, p, errs = page(br, role='teacher'); need(p.locator('#sprP').count() == 0, 'a teacher who is not a counsellor sees nothing'); ctx.close()
    for lang in ('kaa', 'en', 'uz', 'ru'):
        ctx, p, errs = page(br, 390, lang); tx = p.inner_text('main'); need(p.evaluate('document.documentElement.scrollWidth <= innerWidth') and not errs and not re.search(r'spr_|\{\w\}|undefined|NaN', tx), f'phone {lang} {errs[:1]}'); ctx.close()
    br.close()
print('\n' + ('ALL GOOD' if not problems else f'{len(problems)} problem(s)')); sys.exit(bool(problems))
