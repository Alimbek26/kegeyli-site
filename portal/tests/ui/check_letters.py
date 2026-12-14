"""Recommendation letter desk (portal/letters.html, sql/45) in headless Chrome with fake-supabase.js and invented people.
Checks: every tab for student / teacher / admin (counsellor) in 4 languages at 360 and 1280 px (no JS errors, no
untranslated keys, no sideways scroll); the student asks for a letter through the 4-step form (errors on empty steps,
brag sheet saved); the teacher accepts and uploads a PDF: the page stamps it (number on every page, QR code on the
last page), uploads exactly the stamped bytes and sends their SHA-256 to letter_attach; the QR code in the PDF opens
the verify page with the letter's code; the counsellor's board, table, filters, reminder and Excel; the mistake check before a written letter becomes a PDF
and for an uploaded PDF; the writer saving by itself (pdf.js: npm i --prefix /tmp/pdflib pdfjs-dist@4.10.38).
Needs pdf-lib, fontkit and xlsx (served from local copies): npm i --prefix /tmp/pdflib pdf-lib@1.17.1 @pdf-lib/fontkit@1.1.1 xlsx@0.18.5
Usage: python3 portal/tests/ui/check_letters.py [output folder]"""
import hashlib, http.server, io, json, os, re, socketserver, subprocess, sys, threading
from datetime import date, timedelta
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-letters'
os.makedirs(OUT, exist_ok=True)
FAKE = open(os.path.join(HERE, 'fake-supabase.js'), encoding='utf-8').read()
PDFLIB = os.environ.get('PDFLIB', '/tmp/pdflib/node_modules/pdf-lib/dist/pdf-lib.esm.min.js')
# fontkit (npm i --prefix /tmp/pdflib @pdf-lib/fontkit@1.1.1): its UMD build, served as an ES module
FONTKIT = open(os.environ.get('FONTKIT', '/tmp/pdflib/node_modules/@pdf-lib/fontkit/dist/fontkit.umd.min.js'), encoding='utf-8').read() + '\nexport default globalThis.fontkit;'
SAMPLE = os.environ.get('SAMPLE_PDF', '/tmp/sample-letter-2.pdf')
BADPDF, SCANPDF = '/tmp/sample-letter-bad.pdf', '/tmp/sample-letter-scan.pdf'   # another student's name on page 2; a PDF without text
PDFJS = os.environ.get('PDFJS', '/tmp/pdflib/node_modules/pdfjs-dist/build/')   # npm i --prefix /tmp/pdflib pdfjs-dist@4.10.38
XLSXJS = os.environ.get('XLSXJS', '/tmp/pdflib/node_modules/xlsx/dist/xlsx.full.min.js')   # npm i --prefix /tmp/pdflib xlsx@0.18.5
A1, C1, D1 = '00000000-0000-0000-0000-0000000000a1', '00000000-0000-0000-0000-0000000000c1', '00000000-0000-0000-0000-0000000000d1'
D = lambda n: (date.today() + timedelta(days=n)).isoformat()
CODE = 'K7QM2XPA94HT'
problems = []

if not os.path.exists(SAMPLE):   # a 2-page sample letter, made with the same pdf-lib
    subprocess.run(['node', '--input-type=module', '-e', f"""
import {{ PDFDocument, StandardFonts }} from '{PDFLIB}';
import fs from 'fs';
const d = await PDFDocument.create(); const f = await d.embedFont(StandardFonts.Helvetica);
const make = async (file, extra) => {{ const d = await PDFDocument.create(); const f = await d.embedFont(StandardFonts.Helvetica);
  for (let i = 0; i < 2; i++) {{ const p = d.addPage([595, 842]); for (let k = 0; k < 30; k++) p.drawText(k === 3 && i === 1 && extra ? extra : k === 0 ? 'Letter of recommendation for Aygul Testova' : 'Sample letter line ' + k, {{ x: 72, y: 760 - k * 20, size: 11, font: f }}); }}
  fs.writeFileSync(file, await d.save()); }};
await make('{SAMPLE}');
await make('{BADPDF}', 'I recommend Bekzat for Harvard University. [add an example]');
const e = await PDFDocument.create(); e.addPage([595, 842]); fs.writeFileSync('{SCANPDF}', await e.save());"""], check=True)

def L(id, sid, teacher, status, **kw):
    row = {'id': id, 'student_id': sid, 'teacher_id': teacher, 'status': status, 'universities': None, 'due_date': None, 'message': None,
           'teacher_note': None, 'letter_file': None, 'application_ids': [], 'relationship': None, 'brag': {}, 'waived': True,
           'letter_no': None, 'verify_code': None, 'issued_at': None, 'file_sha256': None, 'file_pages': None, 'revoked_at': None,
           'revoke_note': None, 'sent_on': None, 'sent_note': None, 'reminded_on': None, 'verify_count': 0, 'created_at': '2026-12-01T10:00:00Z'}
    row.update(kw); return row

LETTERS = [
  L(1, 's-1', C1, 'requested', universities='KAIST, Inha University in Tashkent', due_date=D(5), relationship='Matematika, 3 jıl',
    brag={'achievements': 'Respublika olimpiadası, 2-orın\nIELTS 7.0', 'strengths': 'Qızıǵıwshań, jumısqa sheber', 'goals': 'Computer Science'}, application_ids=[11]),
  L(2, 's-2', C1, 'accepted', universities='Nazarbayev University', due_date=D(-2)),
  L(3, 's-1', A1, 'written', universities='KAIST', letter_file='r2:11111111-2222-3333-4444-555555555555', letter_no='KQM-RL-2026-0003',
    verify_code='ABCDEFGHJKLM', issued_at='2026-12-05T09:00:00Z', file_sha256='ab' * 32, file_pages=1, verify_count=2),
  L(4, 's-2', A1, 'sent', universities='Inha', letter_file='r2:11111111-2222-3333-4444-666666666666', letter_no='KQM-RL-2026-0001',
    verify_code='MNPQRSTUVWXY', issued_at='2026-11-20T09:00:00Z', file_sha256='cd' * 32, file_pages=1, sent_on='2026-11-22', sent_note='Common App'),
  L(5, 's-2', C1, 'declined', teacher_note='Bul jılı waqtım joq'),
  L(6, 's-1', A1, 'accepted', kind='transcript', universities='KAIST', due_date=D(10)),
]
DATA = {
  'notifications': [], 'teacher_classes': [], 'letter_signatures': [],
  'uni_letter_drafts': [{'letter_id': 5, 'body': 'Bekzat is an old friend of the maths club. ' * 6, 'data': {'closing': 'Best regards,'}, 'updated_at': '2026-11-30T10:00:00Z'}],
  'classes': [{'id': 1, 'name': '11-A', 'grade': 11, 'year_id': '2026-2027'}, {'id': 2, 'name': '11-B', 'grade': 11, 'year_id': '2026-2027'}],
  'students': [{'id': 's-1', 'full_name': 'TESTOVA AYGÚL', 'current_class_id': 1, 'status': 'studying', 'profile_id': D1},
               {'id': 's-2', 'full_name': 'Sınaqov Bekzat', 'current_class_id': 2, 'status': 'studying', 'profile_id': None}],
  'universities': [{'id': 1, 'name': 'KAIST', 'country': 'South Korea'}, {'id': 2, 'name': 'Inha University in Tashkent', 'country': 'Uzbekistan'}],
  'uni_applications': [{'id': 11, 'student_id': 's-1', 'university_id': 1, 'program': 'Computer Science', 'stage': 'preparing', 'deadline': D(30)},
                       {'id': 12, 'student_id': 's-1', 'university_id': 2, 'program': None, 'stage': 'considering', 'deadline': D(20)}],
}
RPC = r"""
window.__RPCFN = {
  letter_context: () => ({ class: '11-A', apps: [{ uni: 'KAIST', country: 'South Korea', program: 'Computer Science', deadline: '""" + D(30) + r"""' }], others: 1 }),
  letter_issue: () => ({ no: 'KQM-RL-2026-0007', code: '""" + CODE + r"""', student: 'Testova Aygúl', teacher: 'Muǵallimova Gúlnara' }),
  letter_attach: () => null, letter_revoke: () => null, letter_remind: () => null,
  letter_teacher_load: () => [{ teacher_id: '""" + C1 + r"""', open: 6 }]
};"""

class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), Quiet); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{port}/portal/'
PUT = {}

def open_page(br, page, lang, role, width, teacher_head=False):
    ctx = br.new_context(viewport={'width': width, 'height': 860}, device_scale_factor=1, is_mobile=width <= 420, has_touch=width <= 420, accept_downloads=True)
    data = json.loads(json.dumps(DATA))
    # what each person may read (RLS): the student her own letters; a teacher the ones sent to them; the admin all
    data['uni_letters'] = [x for x in LETTERS if role == 'admin' or (role == 'student' and x['student_id'] == 's-1') or (role == 'teacher' and x['teacher_id'] == C1)]
    if role == 'student': data['uni_applications'] = [a for a in data['uni_applications'] if a['student_id'] == 's-1']
    # (the PDF preview is a blob: frame without localStorage: the script must not fail there)
    ctx.add_init_script(f"window.__DATA = {json.dumps(data)}; window.__ROLE = '{role}'; try {{ localStorage.setItem('portal-lang', '{lang}'); }} catch (e) {{}}" + RPC)
    ctx.route(re.compile(r'https://cdn\.jsdelivr\.net/npm/@supabase/.*'), lambda r: r.fulfill(body=FAKE, content_type='application/javascript'))
    ctx.route(re.compile(r'https://cdn\.jsdelivr\.net/npm/pdf-lib.*'), lambda r: r.fulfill(path=PDFLIB, content_type='application/javascript'))
    ctx.route(re.compile(r'https://cdn\.jsdelivr\.net/npm/@pdf-lib/fontkit.*'), lambda r: r.fulfill(body=FONTKIT, content_type='application/javascript'))
    ctx.route(re.compile(r'https://cdn\.jsdelivr\.net/npm/pdfjs-dist@[^/]+/build/(.*)'), lambda r: r.fulfill(path=PDFJS + r.request.url.rsplit('/', 1)[1], content_type='application/javascript'))
    ctx.route(re.compile(r'https://cdn\.jsdelivr\.net/npm/xlsx.*'), lambda r: r.fulfill(path=XLSXJS, content_type='application/javascript'))
    ctx.route('https://r2.test/get', lambda r: r.fulfill(path=SAMPLE, content_type='application/pdf', headers={'Access-Control-Allow-Origin': '*'}))
    ctx.route(re.compile(r'https://fonts\.(googleapis|gstatic)\.com/.*'), lambda r: r.abort())
    def files(r):
        b = json.loads(r.request.post_data or '{}')
        if b.get('action') == 'sign-upload': return r.fulfill(json={'id': '99999999-8888-7777-6666-555555555555', 'upload_url': 'https://r2.test/put', 'headers': {}})
        if b.get('action') == 'confirm': return r.fulfill(json={'id': b['id'], 'status': 'ready'})
        if b.get('action') == 'sign-download': return r.fulfill(json={'url': 'https://r2.test/get'})
        return r.fulfill(json={})
    ctx.route(re.compile(r'.*/functions/v1/files'), files)
    ctx.route(re.compile(r'.*/functions/v1/notify'), lambda r: r.fulfill(json={}))
    def put(r): PUT['body'] = r.request.post_data_buffer; r.fulfill(status=200, body='')
    ctx.route('https://r2.test/put', put)
    p = ctx.new_page(); errs = []
    p.on('pageerror', lambda e: errs.append(str(e)))
    p.on('console', lambda m: m.type == 'error' and 'net::ERR' not in m.text and errs.append(m.text))
    p.goto(BASE + page); p.wait_for_timeout(700)
    return ctx, p, errs

def check(p, errs, label):
    if errs: problems.append(f'{label}: JS error {errs}')
    sw = p.evaluate('document.documentElement.scrollWidth'); vw = p.evaluate('innerWidth')
    if sw > vw + 1: problems.append(f'{label}: page is {sw}px wide on a {vw}px screen (sideways scroll)')
    raw = sorted(set(re.findall(r'\b(?:lt|tk_n)_[a-z0-9_]+\b', p.evaluate('document.body.innerText'))))
    if raw: problems.append(f'{label}: untranslated keys {raw}')
def expect(c, m):
    if not c: problems.append(m)
rpcs = lambda p, name: p.evaluate(f'(window.__RPC || []).filter(x => x.name === "{name}").map(x => x.a)')
writes = lambda p: p.evaluate('window.__WRITES || []')
tabs_of = lambda p: p.eval_on_selector_all('#tabs a', 'as => as.map(a => a.getAttribute("href").slice(1))')

with sync_playwright() as pw:
    br = pw.chromium.launch(**({'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}))
    want = {'student': ['mine', 'guide'], 'teacher': ['inbox', 'guide'], 'admin': ['board', 'inbox', 'report', 'guide']}
    for lang in ('kaa', 'en', 'uz', 'ru'):
        for width in (360, 1280):
            for role, tabs in want.items():
                ctx, p, errs = open_page(br, 'letters.html', lang, role, width)
                expect(tabs_of(p) == tabs, f'{lang} {role}: tabs {tabs_of(p)}, want {tabs}')
                expect('letters.html' in (p.get_attribute('#nav a.active', 'href') or ''), f'{lang} {role}: menu item not active')
                for tab in tabs:
                    p.goto(BASE + 'letters.html#' + tab); p.wait_for_timeout(300)
                    check(p, errs, f'{role} {tab} {lang} {width}')
                    if lang in ('kaa', 'en'): p.screenshot(path=f'{OUT}/{role}-{tab}-{lang}-{width}.png', full_page=True)
                ctx.close()

    # student: sees her 2 letters (never a file button), asks a new one through the 4 steps
    ctx, p, errs = open_page(br, 'letters.html', 'en', 'student', 1280)
    expect(len(p.query_selector_all('.lt-card')) == 3, 'student: 3 letter cards expected')
    expect(len(p.query_selector_all('.lt-ck li')) == 2 and '0 / 1 ready' in p.inner_text('.lt-ck'), f'student: checklist of 2 universities expected: {p.inner_text(".lt-ck") if p.query_selector(".lt-ck") else None}')
    expect(p.query_selector('.lt-card .lt-kind-transcript') is not None, 'student: the transcript request should be labelled')
    expect(p.query_selector('[data-a="view"], [data-a="download"]') is None, 'student must never get a button to open the letter')
    expect('Checked 2 times' in p.inner_text('#view'), 'student: QR check count not shown on the ready letter')
    expect(p.query_selector('[data-edit="1"]') and not p.query_selector('[data-edit="3"]'), 'student: only a waiting request can be edited')
    p.click('#aAsk'); p.wait_for_timeout(300)
    expect(p.query_selector(f'.lt-tcard[data-tid="{C1}"]').is_disabled(), 'student: a teacher with an open request cannot be chosen again')
    p.click('#wNext'); p.wait_for_timeout(150)
    expect(p.is_visible('dialog .err'), 'step 1: no teacher should show an error')
    expect('6 open requests' in p.inner_text('#wTl'), 'student: teacher load not shown')
    p.click('[data-k="counselor"]'); p.wait_for_timeout(100)
    expect(not p.query_selector(f'.lt-tcard[data-tid="{C1}"]').is_disabled(), 'student: another kind may go to the same teacher')
    p.click('[data-k="teacher"]'); p.wait_for_timeout(100)
    p.click(f'.lt-tcard[data-tid="{A1}"]'); p.click('#wNext'); p.wait_for_timeout(200)
    expect(len(p.query_selector_all('.lt-app')) == 2, 'step 2: the student\'s 2 applications should be listed')
    p.click('#wNext'); p.wait_for_timeout(150)
    expect(p.is_visible('dialog .err'), 'step 2: no university should show an error')
    p.click('.lt-app:has([data-aid="11"])'); p.wait_for_timeout(150)
    expect(p.is_visible('#wDs'), 'step 2: a suggested date should appear (2 weeks before the deadline)')
    p.click('#wDs'); expect(p.input_value('#wD') == D(16), f'suggested date wrong: {p.input_value("#wD")}')
    p.click('#wNext'); p.wait_for_timeout(150); p.click('#wNext'); p.wait_for_timeout(150)
    expect(p.is_visible('dialog .err'), 'step 3: an empty brag sheet should show an error')
    p.fill('#wR', 'Counsellor, 2 years'); p.fill('#wb_achievements', 'Olympiad winner'); p.fill('#wb_goals', 'Computer Science')
    p.click('#wNext'); p.wait_for_timeout(200)
    expect('Olympiad winner' in p.inner_text('#wSum') and 'KAIST' in p.inner_text('#wSum'), 'step 4: summary should show what was written')
    p.screenshot(path=f'{OUT}/student-ask-step4-en.png')
    p.click('#wSend'); p.wait_for_timeout(400)
    ins = [w['v'] for w in writes(p) if w['name'] == 'uni_letters' and w['op'] == 'insert']
    expect(ins and ins[0]['teacher_id'] == A1 and ins[0]['student_id'] == 's-1' and ins[0]['application_ids'] == [11] and ins[0]['due_date'] == D(16)
           and ins[0]['brag'] == {'achievements': 'Olympiad winner', 'goals': 'Computer Science'} and ins[0]['waived'] is True and ins[0]['universities'] == 'KAIST' and ins[0]['kind'] == 'teacher',
           f'student request insert wrong: {ins}')
    check(p, errs, 'student flow'); ctx.close()

    # teacher: open the request, see the brag sheet, accept, upload a PDF → stamped, uploaded, fingerprint saved
    ctx, p, errs = open_page(br, 'letters.html#l1', 'en', 'teacher', 1280)
    expect(p.is_visible('dialog.lt-onedlg'), 'teacher: #l1 should open the letter')
    body = p.inner_text('dialog.lt-onedlg')
    expect('Respublika olimpiadası' in body and 'Matematika, 3 jıl' in body and 'KAIST' in body, 'teacher: brag sheet / applications not shown')
    expect('1 other teacher' in body, 'teacher: "asked 1 other teacher" not shown')
    p.click('.lt-outline summary'); p.wait_for_timeout(150)
    ol = p.input_value('[data-outline]')
    expect('Testova Aygúl' in ol and 'Respublika olimpiadası' in ol and 'grade 11' in ol, f'outline not filled: {ol[:200]}')
    p.screenshot(path=f'{OUT}/teacher-letter-en.png', full_page=True)
    p.click('[data-a="accept"]'); p.wait_for_timeout(200); p.fill('#ltx', 'Albette!'); p.click('dialog.ask button[type=submit]'); p.wait_for_timeout(400)
    up = [w['v'] for w in writes(p) if w['name'] == 'uni_letters' and w['op'] == 'update']
    expect(up and up[0] == {'status': 'accepted', 'teacher_note': 'Albette!'}, f'accept wrong: {up}')
    p.goto(BASE + 'letters.html#l1'); p.wait_for_timeout(500)
    # mistake check of an uploaded PDF: another student's name and a university, read from the file's text
    p.set_input_files('dialog.lt-onedlg [data-file]', BADPDF); p.wait_for_timeout(2500)
    expect(p.is_visible('dialog.lt-mc'), 'upload check: the list should open for a PDF with another student’s name')
    rows = p.eval_on_selector_all('dialog.lt-mc .lt-mc-row', 'els => els.map(e => e.dataset.id + ":" + (e.classList.contains("lt-mc-red") ? "red" : "amber") + ":" + e.querySelector("b").textContent + ":" + (e.querySelector(".lt-mc-pg")?.textContent || ""))')
    expect(len(rows) == 3 and rows[0].startswith('name:red') and 'Bekzat' in rows[0] and rows[0].endswith('page 2'), f'upload check: name row wrong: {rows}')
    expect(any(r.startswith('uni:amber') and 'Harvard University' in r for r in rows) and any(r.startswith('ph:amber') for r in rows), f'upload check: rows wrong: {rows}')
    expect(not p.query_selector('dialog.lt-mc [data-show]') and 'lt_mc_' not in p.inner_text('dialog.lt-mc'), 'upload check: no "Show" buttons for a PDF, all labels translated')
    expect(rpcs(p, 'letter_issue') == [], 'upload check: no letter number may be given while the list is open')
    p.screenshot(path=f'{OUT}/teacher-upload-check-en.png')
    p.click('dialog.lt-mc .lt-dlg-f [data-back]'); p.wait_for_timeout(300)
    expect(rpcs(p, 'letter_issue') == [] and p.is_visible('dialog.lt-onedlg [data-drop]') and p.query_selector('dialog.lt-onedlg iframe.lt-frame') is None,
           'upload check: "Choose another file" goes back without a number')
    p.set_input_files('dialog.lt-onedlg [data-file]', BADPDF); p.wait_for_timeout(2000)
    p.click('dialog.lt-mc [data-make]'); p.wait_for_timeout(2500)
    expect(p.query_selector('dialog.lt-onedlg iframe.lt-frame') is not None and rpcs(p, 'letter_issue') == [{'p_id': 1}], 'upload check: "Add QR anyway" goes on to the preview')
    p.click('dialog.lt-onedlg [data-other]'); p.wait_for_timeout(200)
    p.set_input_files('dialog.lt-onedlg [data-file]', SCANPDF); p.wait_for_timeout(2500)   # no text in the file: a note, never a stop
    expect(not p.is_visible('dialog.lt-mc') and p.is_visible('dialog.lt-onedlg .lt-mc-unread') and p.query_selector('dialog.lt-onedlg iframe.lt-frame') is not None,
           'upload check: a PDF without text should go on with a note')
    p.click('dialog.lt-onedlg [data-other]'); p.wait_for_timeout(200)
    p.set_input_files('dialog.lt-onedlg [data-file]', SAMPLE); p.wait_for_timeout(2500)
    expect(not p.is_visible('dialog.lt-mc') and not p.query_selector('dialog.lt-onedlg .lt-mc-unread'), 'upload check: a clean PDF gives no list and no note')
    expect(p.query_selector('dialog.lt-onedlg iframe.lt-frame') is not None, 'upload: the stamped preview should appear')
    expect(rpcs(p, 'letter_issue')[-1:] == [{'p_id': 1}], f'upload: letter_issue not called: {rpcs(p, "letter_issue")}')
    p.screenshot(path=f'{OUT}/teacher-stamp-preview-en.png', full_page=True)
    p.select_option('dialog.lt-onedlg [data-place]', 'bl'); p.wait_for_timeout(1500)
    p.click('dialog.lt-onedlg [data-save]'); p.wait_for_timeout(1500)
    att = rpcs(p, 'letter_attach')
    sent = PUT.get('body') or b''
    expect(att and att[0]['p_id'] == 1 and att[0]['p_file'] == 'r2:99999999-8888-7777-6666-555555555555' and att[0]['p_pages'] == 2,
           f'letter_attach wrong: {att}')
    expect(att and att[0]['p_sha'] == hashlib.sha256(sent).hexdigest(), 'the saved SHA-256 must be the fingerprint of exactly the uploaded bytes')
    open(f'{OUT}/stamped.pdf', 'wb').write(sent)
    # deadlines to the phone calendar
    p.keyboard.press('Escape'); p.goto(BASE + 'letters.html#inbox'); p.wait_for_timeout(400)
    with p.expect_download() as dl: p.click('#aIcs')
    ics = open(dl.value.path(), encoding='utf-8').read()
    expect(ics.count('BEGIN:VEVENT') == 2 and 'TRIGGER:-P3D' in ics and 'Sınaqov Bekzat' in ics, f'calendar file wrong: {ics[:300]}')
    # write on the letterhead: outline filled, signature drawn, PDF made → stamped → saved
    PUT.clear()
    p.goto(BASE + 'letters.html#l2'); p.wait_for_timeout(600)
    p.click('dialog.lt-onedlg [data-a="write"]'); p.wait_for_timeout(600)
    expect(p.is_visible('dialog.lt-writer'), 'writer: the window should open')
    body = p.input_value('#wBody')
    expect('It is my pleasure to recommend' in body and 'Bekzat' in body, f'writer: outline not filled: {body[:120]}')
    p.click('#wLang [data-l="ru"]'); p.wait_for_timeout(100)
    expect(p.input_value('#wTo') == 'В приёмную комиссию' and p.input_value('#wClose') == 'С уважением,', 'writer: Russian defaults not set')
    p.click('#wLang [data-l="uz"]'); p.wait_for_timeout(100)
    expect(p.input_value('#wTo') == 'Qabul komissiyasiga', 'writer: Uzbek defaults not set')
    p.click('#wLang [data-l="en"]'); p.wait_for_timeout(100)
    expect(p.input_value('#wTo') == 'To the Admissions Committee', 'writer: back to English')
    p.select_option('#wReuse', '5'); p.wait_for_timeout(200); p.click('dialog.ask button[value="1"]'); p.wait_for_timeout(200)
    expect('old friend of the maths club' in p.input_value('#wBody') and p.input_value('#wClose') == 'Best regards,', 'writer: reusing an earlier letter failed')
    p.click('#wsEdit'); p.wait_for_timeout(200)
    box = p.query_selector('canvas.lt-pad').bounding_box()
    p.mouse.move(box['x'] + 30, box['y'] + 40); p.mouse.down(); p.mouse.move(box['x'] + 160, box['y'] + 80, steps=8); p.mouse.move(box['x'] + 260, box['y'] + 30, steps=8); p.mouse.up()
    p.fill('#sgTitle', 'Mathematics teacher'); p.click('dialog:has(canvas.lt-pad) button[type=submit]'); p.wait_for_timeout(300)
    sig = [w for w in writes(p) if w['name'] == 'letter_signatures']
    expect(sig and sig[0]['op'] == 'upsert' and sig[0]['v']['image'].startswith('data:image/png;base64,'), 'signature: not saved')
    p.fill('#wBody', 'Too short.'); p.click('#wMake'); p.wait_for_timeout(200)
    expect(p.is_visible('dialog.lt-writer .err'), 'writer: a too short letter should show an error')
    p.fill('#wBody', ('Bekzat Sınaqov is a curious and hard-working student. ' * 12) + '\n\n' + ('Muǵallimova Gúlnara recommends him without reservation. ' * 6))
    p.screenshot(path=f'{OUT}/teacher-writer-en.png', full_page=True)
    # mistake check: another student's name (red), a university not on the list, blanks from the outline, he + she
    good = p.input_value('#wBody')
    p.fill('#wBody', good + ' Aygúl is ready for Harvard University. She has known me for __ years. [one more example]')
    p.click('#wMake'); p.wait_for_timeout(300)
    expect(p.is_visible('dialog.lt-mc'), 'mistake check: the list should open before the PDF is made')
    rows = p.eval_on_selector_all('dialog.lt-mc .lt-mc-row', 'els => els.map(e => e.dataset.id + ":" + (e.classList.contains("lt-mc-red") ? "red" : "amber") + ":" + e.querySelector("b").textContent)')
    expect(len(rows) == 5 and rows[0].startswith('name:red') and 'Aygúl' in rows[0], f'mistake check: another student’s name should be first and red: {rows}')
    expect(any(r.startswith('uni:amber') and 'Harvard University' in r for r in rows) and any(r.startswith('ph:amber') and '__' in r for r in rows)
           and any(r.startswith('pron:amber') for r in rows), f'mistake check: university / blanks / he-she rows missing: {rows}')
    expect('lt_mc_' not in p.inner_text('dialog.lt-mc'), 'mistake check: untranslated label')
    expect(p.query_selector('dialog.lt-onedlg iframe.lt-frame') is None, 'mistake check: no PDF is made while the list is open')
    p.screenshot(path=f'{OUT}/teacher-mistake-check-en.png')
    i18n = open(os.path.join(ROOT, 'portal', 'letters-i18n.js'), encoding='utf-8').read()   # every label in 4 languages
    mc = re.findall(r"^\s*(lt_mc_\w+): L\((.*)\),?$", i18n, re.M)
    bad = [k for k, v in mc if len(re.findall(r"'(?:[^'\\]|\\.)*'", v)) != 4]
    expect(len(mc) >= 20 and not bad, f'mistake check: labels need 4 languages: {bad or len(mc)}')
    p.click('dialog.lt-mc [data-show="0"]'); p.wait_for_timeout(200)
    sel = p.evaluate("(() => { const el = document.querySelector('#wBody'); return [document.activeElement === el, el.value.slice(el.selectionStart, el.selectionEnd)]; })()")
    expect(not p.is_visible('dialog.lt-mc') and sel == [True, 'Aygúl'], f'mistake check: "Show" should select the name in the letter: {sel}')
    p.fill('#wBody', good)
    p.click('#wMake'); p.wait_for_timeout(300)
    rows = p.eval_on_selector_all('dialog.lt-mc .lt-mc-row', 'els => els.map(e => e.dataset.id)')
    expect(rows == ['short'], f'mistake check: only "short letter" should be left: {rows}')
    p.keyboard.press('Escape'); p.wait_for_timeout(150)
    expect(not p.is_visible('dialog.lt-mc') and p.is_visible('dialog.lt-writer'), 'mistake check: Esc goes back to the letter')
    p.click('#wMake'); p.wait_for_timeout(300)
    p.click('dialog.lt-mc [data-make]'); p.wait_for_timeout(3500)
    dr = [w for w in writes(p) if w['name'] == 'uni_letter_drafts']
    expect(dr and dr[-1]['v']['letter_id'] == 2 and 'curious' in dr[-1]['v']['body'], 'writer: the draft should be saved')
    expect(p.query_selector('dialog.lt-onedlg iframe.lt-frame') is not None, 'writer: the made PDF should go to the QR preview')
    p.click('dialog.lt-onedlg [data-save]'); p.wait_for_timeout(1500)
    wpdf = PUT.get('body') or b''
    open(f'{OUT}/written.pdf', 'wb').write(wpdf)
    # the writer saves by itself, saves on Esc, and keeps a spare copy on the device when the save fails
    KEY = f'lt-draft-2-{C1}'
    drafts = lambda: [w['v'] for w in writes(p) if w['name'] == 'uni_letter_drafts' and w['op'] == 'upsert']
    def writer():
        p.goto(BASE + 'letters.html#l2'); p.wait_for_timeout(600)
        p.click('dialog.lt-onedlg [data-a="write"]'); p.wait_for_timeout(600)
    writer(); b0 = len(drafts())
    expect(p.inner_text('#wAuto') == '' and p.evaluate(f"localStorage.getItem('{KEY}')") is None, 'autosave: nothing is saved before a change')
    p.wait_for_timeout(3000)
    expect(len(drafts()) == b0, 'autosave: an untouched writer must not save a draft')
    p.fill('#wBody', 'Bekzat keeps a notebook of every proof he has ever got wrong. ' * 5); p.wait_for_timeout(700)
    sp = json.loads(p.evaluate(f"localStorage.getItem('{KEY}')") or 'null')
    expect(sp and 'notebook' in sp['v']['body'] and len(drafts()) == b0, f'autosave: the spare copy on the device comes first: {str(sp)[:120]}')
    p.wait_for_timeout(2600)
    expect(len(drafts()) == b0 + 1 and 'notebook' in drafts()[-1]['body'] and re.match(r'Saved \d\d:\d\d$', p.inner_text('#wAuto')), f'autosave: the draft should save itself: {p.inner_text("#wAuto")}')
    expect(p.evaluate(f"localStorage.getItem('{KEY}')") is None, 'autosave: the spare copy is removed once the database has the draft')
    p.fill('#wClose', 'With best wishes,'); p.keyboard.press('Escape'); p.wait_for_timeout(600)
    expect(not p.is_visible('dialog.lt-writer') and len(drafts()) == b0 + 2 and drafts()[-1]['data']['closing'] == 'With best wishes,', 'autosave: Esc saves the change, then closes')
    writer()
    p.evaluate("(() => { const f = sb.from.bind(sb); sb.from = (n) => { const b = f(n); if (n === 'uni_letter_drafts' && window.__NONET) b.upsert = async () => ({ error: { message: 'Failed to fetch' } }); return b; }; window.__NONET = true; })()")
    p.fill('#wBody', 'Bekzat built the school weather station on his own. ' * 6); p.wait_for_timeout(3300)
    expect('lt-as-fail' in p.get_attribute('#wAuto', 'class') and 'weather station' in (p.evaluate(f"localStorage.getItem('{KEY}')") or ''), 'autosave: a failed save says so and keeps the text on the device')
    p.click('dialog.lt-writer [data-close]'); p.wait_for_timeout(500)
    expect(p.is_visible('dialog.ask') and p.is_visible('dialog.lt-writer'), 'autosave: closing after a failed save should ask first')
    p.click('dialog.ask button[value="0"]'); p.wait_for_timeout(200)
    expect(p.is_visible('dialog.lt-writer'), 'autosave: "Cancel" keeps the writer open')
    p.click('dialog.lt-writer [data-close]'); p.wait_for_timeout(500); p.click('dialog.ask button[value="1"]'); p.wait_for_timeout(300)
    n0 = len(drafts())
    p.evaluate("window.__NONET = false")
    writer()   # a new visit: the unsaved copy is offered
    expect(p.is_visible('.lt-as-found') and 'weather station' not in p.input_value('#wBody') and 'lt_as_' not in p.inner_text('dialog.lt-writer'), 'autosave: the unsaved copy should be offered, not applied by itself')
    p.screenshot(path=f'{OUT}/teacher-writer-spare-en.png')
    p.click('.lt-as-found [data-as="back"]'); p.wait_for_timeout(3400)
    expect('weather station' in p.input_value('#wBody') and not p.is_visible('.lt-as-found'), 'autosave: "Bring it back" puts the text in the writer')
    expect(len(drafts()) == n0 + 1 and 'weather station' in drafts()[-1]['body'] and p.evaluate(f"localStorage.getItem('{KEY}')") is None, 'autosave: the restored text is saved and the spare copy removed')
    p.keyboard.press('Escape'); p.wait_for_timeout(300)
    p.evaluate(f"localStorage.setItem('{KEY}', JSON.stringify({{ at: Date.now(), v: {{ body: 'old text', lang: 'en' }} }}))")
    writer(); p.click('.lt-as-found [data-as="drop"]'); p.wait_for_timeout(200)
    expect(not p.is_visible('.lt-as-found') and p.evaluate(f"localStorage.getItem('{KEY}')") is None, 'autosave: "Not needed" removes the copy')
    p.keyboard.press('Escape'); p.wait_for_timeout(300)
    expect(not p.is_visible('dialog.lt-writer') and len(drafts()) == n0 + 1, 'autosave: closing an unchanged writer saves nothing')
    check(p, errs, 'teacher flow'); ctx.close()
    try:
        from pypdf import PdfReader
        tx = ''.join(pg.extract_text() or '' for pg in PdfReader(io.BytesIO(wpdf)).pages)
        expect('KEGEYLI DISTRICT SPECIALIZED SCHOOL' in tx and 'qánigelestirilgen' in tx and 'Muǵallimova' in tx and 'VERIFIED RECOMMENDATION' in tx,
               f'written PDF: letterhead / Karakalpak letters / QR box missing: {tx[:300]}')
        subprocess.run(['pdftoppm', '-r', '70', '-png', '-f', '1', '-l', '1', f'{OUT}/written.pdf', f'{OUT}/written'], check=True)
    except ImportError as e: print('skipped', e)

    # the stamped PDF: number + code on every page, QR on the last page that opens the verify page
    try:
        from pypdf import PdfReader
        rd = PdfReader(io.BytesIO(sent))
        texts = [pg.extract_text() or '' for pg in rd.pages]
        expect(len(texts) == 2 and all('KQM-RL-2026-0007' in x and 'K7QM-2XPA-94HT' in x for x in texts), 'stamp: number and code should be on every page')
        expect('VERIFIED RECOMMENDATION' in texts[-1] and 'VERIFIED RECOMMENDATION' not in texts[0], 'stamp: the QR box should be on the last page only')
        expect('line 1' in texts[0] and 'Aygul Testova' in texts[0], 'stamp: the original text must stay')
        expect((rd.metadata or {}).get('/Title') == 'Recommendation letter KQM-RL-2026-0007', f'stamp: PDF title wrong: {rd.metadata}')
        subprocess.run(['pdftoppm', '-r', '150', '-png', '-f', '2', '-l', '2', f'{OUT}/stamped.pdf', f'{OUT}/stamped'], check=True)
        import cv2
        png = [f for f in os.listdir(OUT) if f.startswith('stamped') and f.endswith('.png')][0]
        img = cv2.imread(os.path.join(OUT, png))
        val = cv2.QRCodeDetector().detectAndDecode(img)[0]
        expect(val == 'https://kegeyliqm.uz/verify/letter/?c=' + CODE, f'stamp: the QR code should open the verify page, got {val!r}')
    except ImportError as e:
        print('skipped PDF checks:', e)

    # counsellor (admin): board + table + filter + reminder + withdraw + Excel
    ctx, p, errs = open_page(br, 'letters.html', 'en', 'admin', 1280)
    cols = p.eval_on_selector_all('.lt-col', 'cs => cs.map(c => c.querySelectorAll(".lt-mini").length)')
    expect(cols == [1, 2, 1, 1], f'board: letters per column wrong (declined hidden), got {cols}')
    tl = p.inner_text('.lt-tiles')
    expect('1\nOverdue' in tl, f'board: 1 overdue letter expected: {tl}')
    p.check('#fX'); p.wait_for_timeout(200)
    expect(len(p.query_selector_all('.lt-col')) == 5, 'board: "show declined" should add a column')
    p.select_option('#fT', A1); p.wait_for_timeout(200)
    expect(len(p.query_selector_all('.lt-mini')) == 3, 'board: teacher filter should leave 3 letters')
    p.select_option('#fT', ''); p.wait_for_timeout(200)
    p.click('.lt-seg [data-v="table"]'); p.wait_for_timeout(200)
    expect(len(p.query_selector_all('.lt-table tbody tr')) == 6, 'table: 6 rows expected with closed shown')
    p.screenshot(path=f'{OUT}/admin-table-en.png', full_page=True)
    with p.expect_download() as dl: p.click('#aXl')
    expect(dl.value.suggested_filename.startswith('letters-') and dl.value.suggested_filename.endswith('.xlsx'), 'Excel download missing')
    p.click('.lt-seg [data-v="cols"]'); p.wait_for_timeout(200)
    p.click('[data-open="2"]'); p.wait_for_timeout(500)
    p.click('[data-a="remind"]'); p.wait_for_timeout(400)
    expect(rpcs(p, 'letter_remind') == [{'p_id': 2}], f'remind wrong: {rpcs(p, "letter_remind")}')
    p.goto(BASE + 'letters.html#l3'); p.wait_for_timeout(500)
    expect(p.query_selector('dialog.lt-onedlg .lt-issued .lt-qr svg') is not None, 'issued letter: QR preview missing')
    expect('ABCD-EFGH-JKLM' in p.inner_text('dialog.lt-onedlg'), 'issued letter: code not shown')
    expect(p.query_selector('dialog.lt-onedlg [data-a="delete"]') is None, 'an issued letter must not offer "delete"')
    p.click('[data-a="withdraw"]'); p.wait_for_timeout(200); p.click('dialog.ask button[type=submit]'); p.wait_for_timeout(200)
    expect(not rpcs(p, 'letter_revoke'), 'withdraw without a reason must not be sent')
    p.fill('#ltx', 'Wrong details'); p.click('dialog.ask button[type=submit]'); p.wait_for_timeout(400)
    expect(rpcs(p, 'letter_revoke') == [{'p_id': 3, 'p_note': 'Wrong details', 'p_undo': False}], f'withdraw wrong: {rpcs(p, "letter_revoke")}')
    p.screenshot(path=f'{OUT}/admin-issued-en.png', full_page=True)
    # transcript: grades → GPA → PDF
    p.goto(BASE + 'letters.html#l6'); p.wait_for_timeout(600)
    expect(p.query_selector('dialog.lt-onedlg .lt-outline') is None, 'transcript: no letter outline')
    PUT.clear()
    p.click('dialog.lt-onedlg [data-a="write"]'); p.wait_for_timeout(600)
    p.click('#wLang [data-l="ru"]'); p.wait_for_timeout(100)
    expect(p.input_value('input[data-s="0"]') == 'Математика', 'transcript: subjects should switch to Russian')
    for i, g in enumerate([5, 5, 4]):
        p.select_option(f'select[data-g="0"][data-y="{9 + i}"]', str(g)); p.select_option(f'select[data-g="1"][data-y="{9 + i}"]', '5')
    txt = p.inner_text('#wGpa')
    expect('4.83 / 5' in txt and 'GPA 3.83 / 4.0' in txt, f'transcript GPA wrong: {txt}')
    p.fill('#wGrad', 'June 2027'); p.fill('#wName', 'Alimbek Jumamuratov'); p.fill('#wTitle', 'College counsellor')
    p.screenshot(path=f'{OUT}/admin-transcript-en.png', full_page=True)
    p.click('#wMake'); p.wait_for_timeout(3500)
    p.click('dialog.lt-onedlg [data-save]'); p.wait_for_timeout(1500)
    tpdf = PUT.get('body') or b''
    open(f'{OUT}/transcript.pdf', 'wb').write(tpdf)
    try:
        from pypdf import PdfReader
        tx = ''.join(pg.extract_text() or '' for pg in PdfReader(io.BytesIO(tpdf)).pages)
        expect('ОФИЦИАЛЬНАЯ ВЫПИСКА' in tx and 'Математика' in tx and '3.83' in tx and 'Директор' in tx and 'КЕГЕЙЛИЙСКАЯ' in tx, f'Russian transcript PDF wrong: {tx[:300]}')
        subprocess.run(['pdftoppm', '-r', '70', '-png', '-f', '1', '-l', '1', f'{OUT}/transcript.pdf', f'{OUT}/transcript'], check=True)
    except ImportError as e: print('skipped', e)
    # yearly report
    # transcripts for a class from one Excel/CSV file
    p.keyboard.press('Escape'); p.wait_for_timeout(200)
    p.goto(BASE + 'letters.html#guide'); p.wait_for_timeout(200); p.goto(BASE + 'letters.html#board'); p.wait_for_timeout(400)
    p.click('#aBx'); p.wait_for_timeout(300)
    with p.expect_download() as dl: p.click('#bTpl')
    expect(dl.value.suggested_filename == 'transcripts-11-A.xlsx', f'template name wrong: {dl.value.suggested_filename}')
    csv = os.path.join(OUT, 'grades.csv')
    open(csv, 'w', encoding='utf-8').write('Student,Mathematics 9,Mathematics 10,Mathematics 11,Physics 9,Physics 10,Physics 11\nTestova Aygúl,5,5,4,5,5,5\nSomeone Else,5,5,5,5,5,5\n')
    PUT.clear(); p.set_input_files('#bFile', csv); p.wait_for_timeout(1200)
    rows = p.eval_on_selector_all('#bPrev tbody tr', 'rs => rs.map(r => r.innerText)')
    expect(len(rows) == 2 and '3.83' in rows[0] and 'Not found' in rows[1], f'Excel preview wrong: {rows}')
    p.screenshot(path=f'{OUT}/admin-excel-en.png', full_page=True)
    p.click('#bGo'); p.wait_for_timeout(5000)
    dr = [w['v'] for w in writes(p) if w['name'] == 'uni_letter_drafts' and w['op'] == 'upsert' and w['v']['letter_id'] == 6]
    expect(dr and dr[-1]['data']['rows'][0] == {'s': 'Mathematics', 'g': {'9': 5, '10': 5, '11': 4}} or dr and dr[-1]['data']['rows'][0]['g'] == {9: 5, 10: 5, 11: 4}, f'Excel: grades not saved to the transcript draft: {dr[-1] if dr else None}')
    expect(any(a['p_id'] == 6 for a in rpcs(p, 'letter_attach')), 'Excel: the transcript PDF was not attached')
    expect('ok' in (p.get_attribute('.lt-blog li', 'class') or ''), 'Excel: progress list should show success')
    p.keyboard.press('Escape'); p.wait_for_timeout(200)
    # all documents of a student in one PDF
    p.goto(BASE + 'letters.html#l3'); p.wait_for_timeout(600)
    p.click('#oBundle'); p.wait_for_timeout(300)
    with p.expect_download() as dl: p.click('dialog:has(.lt-xlist) button[type=submit]')
    bpath = os.path.join(OUT, 'bundle.pdf'); dl.value.save_as(bpath)
    try:
        from pypdf import PdfReader
        rd = PdfReader(bpath)
        expect(len(rd.pages) == 3 and 'APPLICATION DOCUMENTS' in (rd.pages[0].extract_text() or '') and 'KQM-RL-2026-0003' in (rd.pages[0].extract_text() or ''),
               f'bundle: cover + 2 pages expected, got {len(rd.pages)}')
        subprocess.run(['pdftoppm', '-r', '70', '-png', '-f', '1', '-l', '1', bpath, f'{OUT}/bundle'], check=True)
    except ImportError as e: print('skipped', e)
    for _ in range(2): p.keyboard.press('Escape'); p.wait_for_timeout(200)
    p.goto(BASE + 'letters.html#report'); p.wait_for_timeout(500)
    expect(len(p.query_selector_all('.lt-bars > div')) == 12 and 'KAIST' in p.inner_text('#view'), 'report: month bars / universities missing')
    p.screenshot(path=f'{OUT}/admin-report-en.png', full_page=True)
    with p.expect_download() as dl: p.click('#rXl')
    expect(dl.value.suggested_filename.startswith('letters-report-'), 'report Excel missing')
    check(p, errs, 'counsellor flow'); ctx.close()

    # old universities link → letter desk
    ctx, p, errs = open_page(br, 'universities.html#letters', 'en', 'teacher', 1280)
    expect(p.url.endswith('/letters.html'), f'universities.html#letters should open the letter desk, got {p.url}')
    ctx.close()
    br.close()

print('\n'.join(problems) if problems else 'OK: letter desk checks passed')
sys.exit(1 if problems else 0)
