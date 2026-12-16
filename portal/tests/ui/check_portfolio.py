"""Student portfolio (portal/portfolio.html, sql/93) and its check page in headless Chrome with invented people.
Student: empty start, add / edit, errors, PDF builder with the real PDF preview, issued PDF (text + QR code read back);
class teacher: queue, confirm, return, list; 4 languages at 360 and 1280 px: no JS errors, no untranslated keys, no sideways scroll.
The check page part (verify/portfolio/) needs a build and is skipped without one.
Needs: npm i --prefix /tmp/pdflib pdf-lib@1.17.1 @pdf-lib/fontkit@1.1.1 pdfjs-dist@4.10.38 ; optional for the QR code: pip install opencv-python-headless, pdftoppm
Usage: python3 portal/tests/ui/check_portfolio.py [output folder]"""
import http.server, json, os, re, socketserver, subprocess, sys, threading
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-portfolio'; os.makedirs(OUT, exist_ok=True)
NM = '/tmp/pdflib/node_modules/'
FAKE = open(os.path.join(HERE, 'fake-supabase.js'), encoding='utf-8').read()
PDFLIB = open(NM + 'pdf-lib/dist/pdf-lib.esm.min.js', encoding='utf-8').read()
FONTKIT = open(NM + '@pdf-lib/fontkit/dist/fontkit.umd.min.js', encoding='utf-8').read() + '\nexport default globalThis.fontkit;'
D1, C1, S1 = '00000000-0000-0000-0000-0000000000d1', '00000000-0000-0000-0000-0000000000c1', '00000000-0000-0000-0000-000000000001'
CODE = 'K7QM2XPA94HT'
NAT = 'Umumtaʼlim fanini bilish darajasi toʻgʻrisidagi milliy sertifikat'
def it(i, kind, title, status='confirmed', **k):
    r = dict(id=i, student_id=S1, kind=kind, title=title, org=None, role=None, subject=None, level=None, result=None, start_on=None, end_on=None, hours_week=None,
             description=None, link_url=None, proof_file=None, confirmer_id=None, status=status, review_note=None, reviewed_name='Muǵallimova Gúlnara' if status != 'waiting' else None, reviewed_at='2026-12-10T08:00:00Z')
    r.update(k); return r
PHOTO = 'https://pub-9aa19e01d0fe440eb38a5a0065748028.r2.dev/students/testova.webp'
def picture():   # an invented "portrait": coloured shapes, 720x960 WebP
    import io
    from PIL import Image, ImageDraw
    im = Image.new('RGB', (720, 960), '#9fc6d3'); d = ImageDraw.Draw(im); d.ellipse((130, 620, 590, 1250), fill='#24506a'); d.ellipse((235, 230, 485, 560), fill='#d9a27c')
    b = io.BytesIO(); im.save(b, 'WEBP'); return b.getvalue()
PIC = picture()
ITEMS = [
 it(1, 'olympiad', 'Regional Mathematics Olympiad', result='2nd place', level='region', subject='Mathematics', start_on='2026-02-14', org='Ministry of Preschool and School Education', description='Solved five of six problems; the first medal for our class.'),
 it(2, 'olympiad', 'Infomatrix Asia', 'waiting', result='Finalist', level='international', start_on='2025-04-20', proof_file='00000000-0000-0000-0000-00000000f001'),
 it(3, 'project', 'Smart drip irrigation for dry soil', role='Team leader', subject='Engineering', start_on='2025-09-01', end_on='2026-04-30', link_url='https://example.org/drip', description='Built a soil sensor and a valve with Arduino. The school greenhouse now uses about a third less water.'),
 it(4, 'club', 'Jas akademikler', role='Member, biology', start_on='2024-10-01', hours_week=2, description='Prepared and taught two open lessons about desert plants.'),
 it(5, 'volunteer', 'Saxaul planting on the dry Aral seabed', org='Local ecology centre', start_on='2026-03-10', end_on='2026-03-12', role='Volunteer'),
 it(6, 'leadership', 'Class captain', 'returned', start_on='2025-09-02', review_note='Please add what you were responsible for.'),
 it(7, 'book', 'Alpamıs', 'self', org='Karakalpak epic', start_on='2026-01-15'), it(8, 'book', 'A Brief History of Time', 'self', org='Stephen Hawking', start_on='2026-06-01')]
AUTO = {'exams': [{'id': 11, 'subject': 'Ingliz tili', 'type': 'IELTS (Academic)', 'level': None, 'result': '7.0', 'date': '2026-05-16', 'ok': True}, {'id': 12, 'subject': 'Matematika', 'type': NAT, 'level': 'A', 'result': '68', 'date': '2026-04-04', 'ok': True}],
        'school': [{'id': 'KQM-1', 'type': 'Olympiad', 'reason': 'Pán háptesi jeńimpazı', 'date': '2026-01-20'}], 'books': []}
ABOUT = {'student_id': S1, 'headline': 'Future engineer who wants to save water', 'about': 'I grew up in Kegeyli, where summer is hot and water is never certain. That is why I like building simple machines that use less of it. I want to study mechanical engineering and bring the ideas back home.',
         'email': 'aygul@example.org', 'languages': 'Karakalpak, Uzbek, Russian, English (IELTS 7.0)', 'skills': 'Arduino, Python, 3D modelling'}
def data(full, items=None):
    return {'students': [{'id': S1, 'full_name': 'TESTOVA AYGÚL', 'import_key': 'roster:11-A:Testova Aygul', 'current_class_id': 1, 'profile_id': D1, 'status': 'studying'}], 'classes': [{'id': 1, 'name': '11-A', 'grade': 11, 'year_id': 'x'}],
            'portfolio_items': (items or ITEMS) if full else [], 'portfolio_about': [ABOUT] if full else [], 'portfolio_versions': [{'id': 1, 'student_id': S1, 'name': 'KAIST', 'lang': 'ru', 'pick': {'items': [1, 3, 99], 'exams': [11], 'school': [], 'books': [], 'about': True}}] if full else [],
            'portfolio_issues': [], 'notifications': [], 'universities': [], 'uni_applications': []}
RPC = """window.__RPCFN = { portfolio_can: () => !window.__DENY, portfolio_auto: () => window.__AUTO, portfolio_save: () => 50, portfolio_delete: () => null, portfolio_review: () => null, portfolio_revoke: () => null,
  portfolio_confirmers: () => [{ id: '%s', full_name: 'Muǵallimova Gúlnara', subject: 'Matematika' }],
  portfolio_queue: () => window.__EMPTYQ ? [] : window.__DATA.portfolio_items.filter(x => x.status === 'waiting').map(x => ({ item: x, student_id: '%s', full_name: 'TESTOVA AYGÚL', class_name: '11-A' })),
  portfolio_students: () => [['%s', 'TESTOVA AYGÚL', '11-A', true], ['00000000-0000-0000-0000-000000000002', 'SÍNAQOV BEKZAT', '11-B', false]].map(([student_id, full_name, class_name, has_account], i) => ({ student_id, full_name, class_name, has_account, grade: 11, entries: 8 - i * 8, confirmed: 4 - i * 4, waiting: 1, exams: 2, pdfs: 0 })),
  portfolio_issue: (a) => ({ id: 5, code: '%s', issued: '2026-12-16', snap: { ...PFC.snapOf(a.p_pick, { full_name: 'TESTOVA AYGÚL', cls: '11-A' }, window.__DATA.portfolio_about[0], window.__DATA.portfolio_items, window.__AUTO) } }) };""" % (C1, S1, S1, CODE)
problems = []
def expect(c, m):
    print(('PASS  ' if c else 'FAIL  ') + m)
    if not c: problems.append(m)
class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
class Srv(socketserver.ThreadingTCPServer): daemon_threads = True
srv = Srv(('127.0.0.1', 0), Quiet); BASE = f'http://127.0.0.1:{srv.server_address[1]}/'
threading.Thread(target=srv.serve_forever, daemon=True).start()

def open_page(br, path, lang='en', role='student', width=1280, full=True, extra='', items=None, dark=False, photo='ok'):
    ctx = br.new_context(viewport={'width': width, 'height': 900}, is_mobile=width < 500, has_touch=width < 500, accept_downloads=True, color_scheme='dark' if dark else 'light')
    ctx.add_init_script(f"window.__DATA={json.dumps(data(full, items), ensure_ascii=False)};window.__AUTO={json.dumps(AUTO if full else {'exams': [], 'school': [], 'books': []}, ensure_ascii=False)};window.__ROLE='{role}';localStorage.setItem('portal-lang','{lang}');{extra}" + RPC)
    js = lambda b: (lambda r: r.fulfill(body=b, content_type='application/javascript', headers={'Access-Control-Allow-Origin': '*'}))
    ctx.route(re.compile(r'.*npm/@supabase/.*'), js(FAKE)); ctx.route(re.compile(r'.*npm/pdf-lib@.*'), js(PDFLIB)); ctx.route(re.compile(r'.*npm/@pdf-lib/fontkit.*'), js(FONTKIT))
    ctx.route(re.compile(r'.*npm/pdfjs-dist.*'), lambda r: r.fulfill(path=NM + 'pdfjs-dist/build/' + r.request.url.split('/')[-1], content_type='application/javascript', headers={'Access-Control-Allow-Origin': '*'}))
    ctx.route(re.compile(r'https://fonts\.(googleapis|gstatic)\.com/.*'), lambda r: r.abort())
    ctx.route(re.compile(r'.*/portal/data/students\.json.*'), lambda r: r.fulfill(body=json.dumps({'students': {'Testova Aygul': {'ph': PHOTO, 'pp': PHOTO}} if photo else {}}), content_type='application/json'))
    ctx.route(re.compile(r'https://pub-.*r2\.dev/.*'), lambda r: r.abort() if photo == 'broken' else r.fulfill(body=PIC, content_type='image/webp', headers={'Access-Control-Allow-Origin': '*'}))
    p = ctx.new_page(); errs = []
    p.on('pageerror', lambda e: errs.append(str(e)))
    p.on('console', lambda m: m.type in ('error', 'warning') and 'net::ERR' not in m.text and errs.append(m.text))
    p.goto(BASE + path); p.wait_for_timeout(500)
    return ctx, p, errs
def check(p, errs, label):
    if errs: problems.append(f'{label}: JS {errs}')
    sw = p.evaluate('document.documentElement.scrollWidth'); vw = p.evaluate('innerWidth')
    if sw > vw + 1: problems.append(f'{label}: {sw}px wide on {vw}px')
    txt = p.evaluate('document.body.innerText + [...document.querySelectorAll("[placeholder],[title],[aria-label]")].map(e => [e.placeholder, e.title, e.ariaLabel].join(" ")).join(" ")')
    raw = sorted(set(re.findall(r'\b(?:po|tk_n)_[a-z_]+\b', txt)))
    if raw: problems.append(f'{label}: untranslated {raw}')
calls = lambda p, n: p.evaluate(f"(window.__RPC || []).filter(x => x.name === '{n}').map(x => x.a)")

with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path=os.environ.get('CHROME') or None)
    for lang in ('kaa', 'en', 'uz', 'ru'):
        for w in (360, 1280):
            ctx, p, e = open_page(br, 'portal/portfolio.html', lang, width=w); check(p, e, f'student {lang} {w}')
            p.screenshot(path=f'{OUT}/student-{lang}-{w}.png', full_page=True)
            p.click('#mk'); p.wait_for_selector('#bPaper canvas', timeout=30000); check(p, e, f'builder {lang} {w}')
            p.screenshot(path=f'{OUT}/builder-{lang}-{w}.png'); ctx.close()
            ctx, p, e = open_page(br, 'portal/portfolio.html', lang, 'teacher', w); check(p, e, f'queue {lang} {w}'); p.screenshot(path=f'{OUT}/queue-{lang}-{w}.png', full_page=True)
            p.goto(BASE + 'portal/portfolio.html#students'); p.reload(); p.wait_for_timeout(400); check(p, e, f'list {lang} {w}'); p.screenshot(path=f'{OUT}/list-{lang}-{w}.png'); ctx.close()
    print('looked at 4 languages x 2 widths')
    # empty start, adding, errors
    ctx, p, e = open_page(br, 'portal/portfolio.html', full=False, width=360)
    expect(p.locator('.po-tiles button').count() == 7, 'empty portfolio offers the seven kinds'); p.screenshot(path=f'{OUT}/empty-360.png', full_page=True)
    p.click('.po-start [data-add=project]'); p.wait_for_selector('.po-form'); p.screenshot(path=f'{OUT}/form-360.png')
    p.click('.po-form [type=submit]'); expect(p.locator('.po-form .err').is_visible(), 'a name is required')
    p.fill('[name=title]', 'Robot'); p.fill('[name=link_url]', 'javascript:alert(1)'); p.click('.po-form [type=submit]')
    expect('https' in p.inner_text('.po-form .err'), 'a wrong link is refused'); p.fill('[name=link_url]', '')
    p.fill('[name=start_on]', '2026-05-01'); p.fill('[name=end_on]', '2026-01-01'); p.click('.po-form [type=submit]')
    expect(p.locator('.po-form .err').is_visible(), 'end before start is refused'); p.fill('[name=end_on]', '2026-06-01')
    p.keyboard.press('Escape'); p.wait_for_timeout(150); expect(p.locator('dialog.ask').count() == 1 and p.locator('.po-form').count() == 1, 'Esc asks before unsaved text is lost')
    p.click('dialog.ask button[value="0"]'); p.select_option('[name=confirmer_id]', C1); p.click('.po-form [type=submit]'); p.wait_for_timeout(300)
    s = calls(p, 'portfolio_save'); expect(len(s) == 1 and s[0]['p']['title'] == 'Robot' and s[0]['p']['kind'] == 'project' and s[0]['p']['confirmer_id'] == C1 and s[0]['p_id'] is None, 'the entry is saved with the named teacher')
    expect(p.locator('.po-form').count() == 0, 'the form closes after saving'); check(p, e, 'adding'); ctx.close()
    # returned entry, about me
    ctx, p, e = open_page(br, 'portal/portfolio.html')
    expect('Please add what you were responsible for' in p.inner_text('#sec-leadership'), 'the teacher\'s reason is shown'); p.click('#sec-leadership [data-edit]'); p.wait_for_selector('.po-form')
    p.fill('[name=description]', 'Organised the class.'); p.click('.po-form [type=submit]'); p.wait_for_timeout(300); expect(calls(p, 'portfolio_save')[0]['p_id'] == 6, 'a returned entry is corrected')
    p.click('.po-side [data-about]'); p.fill('[name=email]', 'wrong'); p.click('.po-form [type=submit]'); expect(p.locator('.po-form .err').is_visible(), 'a wrong e-mail is refused')
    p.fill('[name=email]', 'a@b.uz'); p.click('.po-form [type=submit]'); p.wait_for_timeout(300); expect(p.evaluate("window.__WRITES.some(w => w.name === 'portfolio_about' && w.v.email === 'a@b.uz')"), 'about me is saved')
    # the PDF
    p.click('#mk'); p.wait_for_selector('#bPaper canvas', timeout=30000)
    expect(p.locator('[data-k=items][value="6"]').count() == 0, 'a returned entry cannot be printed')
    p.click('[data-v="1"]'); expect(p.locator('[data-k=items]:checked').count() == 2 and p.locator('.po-seg [data-l=ru].on').count() == 1, 'a saved choice comes back, deleted entries fall out')
    p.click('[data-all="0"]'); expect(p.locator('#bGo').is_disabled(), 'an empty PDF cannot be made')
    p.click('[data-all="1"]')
    for lg in ('kaa', 'uz', 'ru', 'en'):
        p.click(f'.po-seg [data-l={lg}]'); p.click('[data-flag=contact]') if lg == 'en' else None
        if lg != 'en':
            b = p.evaluate(f"(async () => {{ const r = await PFP.make(PFC.snapOf(PFC.defaultPick(ITEMS, AUTO, ABOUT), ST, ABOUT, ITEMS, AUTO), {{ lang: '{lg}', code: '{CODE}', issued: '2026-12-16' }}); return [[...r.bytes], r.pages]; }})()")
            open(f'{OUT}/pdf-{lg}.pdf', 'wb').write(bytes(b[0]))
    p.fill('#bName', 'MIT')
    with p.expect_download(timeout=30000) as dl: p.click('#bGo')
    dl.value.save_as(f'{OUT}/pdf-en.pdf'); expect(dl.value.suggested_filename == 'Testova-Aygul_MIT_portfolio.pdf', 'clean file name')
    p.wait_for_selector('.po-done'); p.screenshot(path=f'{OUT}/done.png'); expect(p.evaluate("window.__WRITES.some(w => w.name === 'portfolio_versions' && w.op === 'insert' && w.v.name === 'MIT')"), 'the choice is kept under its name'); check(p, e, 'pdf'); ctx.close()
    for lg in ('en', 'kaa', 'uz', 'ru'):
        tx = subprocess.run(['pdftotext', '-layout', f'{OUT}/pdf-{lg}.pdf', '-'], capture_output=True, text=True).stdout
        expect('Testova Aygúl' in tx and 'K7QM-2XPA-94HT' in tx and 'Smart drip irrigation' in tx and 'Class captain' not in tx, f'PDF {lg}: name, code and entries are real text; the returned entry is absent')
        expect(('aygul@example.org' in tx) == (lg == 'en'), f'PDF {lg}: the e-mail only when chosen')
    # photo: shown, printed, switched off, missing, not loading
    size = lambda f: subprocess.run(['pdfimages', '-list', f], capture_output=True, text=True).stdout
    expect(' 600   800 ' in size(f'{OUT}/pdf-en.pdf'), 'the photo is in the PDF (600 x 800)')
    ctx, p, e = open_page(br, 'portal/portfolio.html'); expect(p.locator('.po-ph img').evaluate('i => i.naturalWidth') == 720, 'the photo is on the page, found by the old name')
    p.click('#mk'); p.wait_for_selector('#bPaper canvas', timeout=30000); p.screenshot(path=f'{OUT}/builder-photo.png'); p.click('[data-flag=photo]'); p.wait_for_timeout(1500); p.screenshot(path=f'{OUT}/builder-nophoto.png'); p.click('#bGo'); p.wait_for_selector('.po-done')
    expect(calls(p, 'portfolio_issue')[0]['p_pick']['photo'] is False, 'the photo can be left out'); check(p, e, 'photo off'); ctx.close()
    for w in (360, 1280):
        ctx, p, e = open_page(br, 'portal/portfolio.html', width=w, photo=''); expect(p.locator('.po-ph .po-noph').is_visible() and 'Photo to be added' in p.inner_text('.po-ph'), f'a place for the photo is shown ({w})'); p.screenshot(path=f'{OUT}/nophoto-{w}.png')
        p.click('#mk'); p.wait_for_selector('#bPaper canvas', timeout=30000); check(p, e, 'no photo'); ctx.close()
    ctx, p, e = open_page(br, 'portal/portfolio.html', photo=''); p.click('#mk'); p.wait_for_selector('#bPaper canvas', timeout=30000)
    with p.expect_download(timeout=30000) as dl: p.click('#bGo')
    dl.value.save_as(f'{OUT}/pdf-frame.pdf'); expect('Photo 3×4' in subprocess.run(['pdftotext', f'{OUT}/pdf-frame.pdf', '-'], capture_output=True, text=True).stdout, 'an empty 3x4 frame is printed'); ctx.close()
    ctx, p, e = open_page(br, 'portal/portfolio.html', photo='broken'); expect(p.locator('.po-ph .po-noph').count() == 1, 'a photo that does not load gives way to the frame')
    p.click('#mk'); p.wait_for_selector('#bPaper .empty', timeout=30000); expect('photo' in p.inner_text('#bPaper').lower(), 'the builder says that the photo did not load'); ctx.close()
    # long portfolio
    many = ITEMS + [it(100 + i, 'other', f'Course number {i} with a rather long name that has to continue on a second line of the page', description='Words ' * 60) for i in range(12)]
    ctx, p, e = open_page(br, 'portal/portfolio.html', items=many); p.click('#mk'); p.wait_for_selector('#bPaper canvas', timeout=30000); expect(p.locator('#bPages.warn').count() == 1, 'more than two pages gives a hint')
    b = p.evaluate(f"(async () => {{ const r = await PFP.make(PFC.snapOf(PFC.defaultPick(ITEMS, AUTO, ABOUT), ST, ABOUT, ITEMS, AUTO), {{ lang: 'en', code: '{CODE}', issued: '2026-12-16' }}); return [...r.bytes]; }})()"); open(f'{OUT}/pdf-long.pdf', 'wb').write(bytes(b)); check(p, e, 'long'); ctx.close()
    # text from a pupil is never run as code
    evil = [it(1, 'project', '<img src=x onerror=window.__X=1>', description='<script>window.__X=1</script>', link_url='https://a.b/"><b>')]
    for role in ('student', 'teacher'):
        ctx, p, e = open_page(br, 'portal/portfolio.html', role=role, items=[dict(evil[0], status='waiting')]); p.wait_for_timeout(200); expect(p.evaluate('window.__X') is None, f'{role}: text is shown as text'); ctx.close()
    # teacher
    ctx, p, e = open_page(br, 'portal/portfolio.html', role='teacher'); p.click('[data-ret="2"]'); p.click('.po-form [type=submit]'); expect(p.locator('.po-form .err').is_visible(), 'returning needs a reason')
    p.fill('[name=n]', 'Add the diploma'); p.click('.po-form [type=submit]'); p.wait_for_timeout(200); expect(calls(p, 'portfolio_review') == [{'p_id': 2, 'p_ok': False, 'p_note': 'Add the diploma'}], 'returned with the reason')
    p.click('[data-ok="2"]'); p.wait_for_timeout(200); expect(calls(p, 'portfolio_review')[-1]['p_ok'] is True, 'confirmed')
    p.click('.po-tabs a[href="#students"]'); p.fill('#fq', 'sinaq'); expect(p.locator('.po-stu li').count() == 1, 'search finds a name typed without special letters'); p.fill('#fq', ''); expect(p.locator('.po-stu .po-av img').count() == 1, 'the list shows photos'); p.click('#fn'); expect(p.locator('.po-stu li').count() == 1 and 'nAQOV'.lower() in p.inner_text('.po-stu').lower() and p.inner_text('#fn').endswith(': 1'), 'students without a photo can be listed'); check(p, e, 'teacher'); ctx.close()
    ctx, p, e = open_page(br, f'portal/portfolio.html?id={S1}', role='teacher', extra='window.__DENY=1;'); expect(p.locator('.po-hero').count() == 0, 'a teacher without rights sees no portfolio'); ctx.close()
    ctx, p, e = open_page(br, 'portal/portfolio.html', dark=True); p.screenshot(path=f'{OUT}/student-dark.png', full_page=True); p.click('#mk'); p.wait_for_selector('#bPaper canvas'); p.screenshot(path=f'{OUT}/builder-dark.png'); ctx.close()
    # the check page
    if os.path.exists(os.path.join(ROOT, 'en/verify/portfolio/index.html')):
        doc = {'student': 'TESTOVA AYGÚL', 'cls': '11-A', 'issued': '2026-12-16', 'exams': AUTO['exams'], 'school': AUTO['school'], 'items': [ITEMS[0], ITEMS[2]], 'other': 1}
        for path in ('', 'en/', 'uz/', 'ru/'):
            for w in (360, 1280):
                ctx = br.new_context(viewport={'width': w, 'height': 900}); ctx.route(re.compile(r'https?://(?!127\.0\.0\.1).*'), lambda r: r.abort())
                ctx.route(re.compile(r'.*rpc/portfolio_verify'), lambda r: r.fulfill(body=json.dumps({'ok': True, 'status': 'valid', 'doc': doc} if CODE in (r.request.post_data or '') else {'ok': True, 'status': 'notfound'}), content_type='application/json'))
                p = ctx.new_page(); p.goto(BASE + path + 'verify/portfolio/?c=' + CODE); p.wait_for_selector('.lv-ok', timeout=15000); tx = p.inner_text('#pv-res')
                expect('Testova Aygúl' in tx and 'Regional Mathematics Olympiad' in tx and 'undefined' not in tx and (path != 'en/' or 'Mathematics – A · 68' in tx) and p.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'), f'check page /{path} {w}')
                if path == 'en/': p.locator('#pv-res').screenshot(path=f'{OUT}/verify-{w}.png')
                if w == 1280: p.fill('#pv-c', 'AAAABBBBCCCC'); p.click('#pv-f button'); p.wait_for_selector('.lv-bad', timeout=5000)
                ctx.close()
    br.close()
print('\n'.join(['PROBLEMS:'] + problems) if problems else 'ALL GOOD'); sys.exit(1 if problems else 0)
