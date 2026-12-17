"""Maǵlıwmatnama (portal/spravka.html, sql/109) in headless Chrome with fake-supabase.js and invented people.
Checks: choosing a pupil and a staff member, names and jobs from the records, preview, number, PDF (one page, text, QR code read back) and Word in both languages,
cancel, refusals in plain words, teachers sent away, 4 languages at 360 and 1280 px; the public page verify/spravka/ (needs a build). Needs the same tools as check_orders.py.
Usage: python3 portal/tests/ui/check_spravka.py [output folder]"""
import base64, http.server, json, os, re, socketserver, subprocess, sys, threading, xml.dom.minidom, zipfile
import cv2, zxingcpp
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-spravka'; os.makedirs(OUT, exist_ok=True)
FAKE = open(os.path.join(HERE, 'fake-supabase.js'), encoding='utf-8').read()
PDFLIB = '/tmp/pdflib/node_modules/pdf-lib/dist/pdf-lib.esm.min.js'
FONTKIT = open('/tmp/pdflib/node_modules/@pdf-lib/fontkit/dist/fontkit.umd.min.js', encoding='utf-8').read() + '\nexport default globalThis.fontkit;'
CODE = 'K7QM2XPA94HT'; problems = []
def ok(c, what):
    print(('PASS  ' if c else 'FAIL  ') + what); c or problems.append(what)
RPC = r"""
(function () {
  const DIR = 'Feruza Direktorova Mısalovna', T = '2026-12-18', DB = window.__SP = { sent: [], l: [] }, fail = (m) => ({ __error: { message: m } });
  const kid = (i, name, father, cls, birth = '2010-03-12') => ({ id: '00000000-0000-0000-0000-00000000000' + i, name, father, cls, birth, since: null });
  const P = { director: DIR, year: '2026–2027', student: [kid(1, 'Mısalov Arslan', 'Mısal ulı', '11-A'), kid(2, 'Úlgieva Aygúl', 'Úlgi', '10-B'), kid(3, 'Sanasız Bala', null, '9-A', null), ...Array.from({ length: 12 }, (_, i) => kid('9' + i, 'Kópshilikov Bala' + i, null, '8-A'))],
    staff: [{ id: 901, name: 'MÍSALOVA AYGÚL O‘KTAMOVNA', birth: '1980-05-01', position: null, subject: 'Biologiya', jobs: [{ job: 'Yuqori sinf o‘qituvchisi', emp: 'Asosiy ish joyi' }] }, { id: 902, name: 'ESAPSHIEV BERDAQ SINAW ULI', birth: '1975-01-02', position: null, subject: null, jobs: [{ job: 'Hovlibon', emp: 'Asosiy ish joyi' }] }] };
  const mk = (id, p) => { const r = P[p.kind].find(x => String(x.id) === String(p.id)); return { id, kind: p.kind, no: +p.no, day: T, status: 'issued', code: 'K7QM2XPA94HT', by: 'Admin', data: { name: p.name, birth: r.birth, cls: r.cls, year: p.kind === 'student' ? P.year : null, job: p.job, since: p.since, place: p.place, lang: p.lang, director: DIR } }; };
  if (window.__SEED) for (let i = 1; i <= 7; i++) DB.l.unshift({ ...mk(i, i % 3 ? { kind: 'student', id: P.student[i].id === undefined ? 0 : P.student[0].id, no: 50 + i, name: 'Mısalov Arslan Mısal ulı', lang: 'kaa' } : { kind: 'staff', id: 901, no: 50 + i, name: 'Mısalova Aygúl O‘ktamovna', job: 'biologiya pániniń muǵallimi', lang: 'kaa' }), ...(i === 2 ? { status: 'cancelled', cancel_note: 'qáte' } : {}) });
  const F = { spv_home: () => ({ today: T, next: DB.l.length ? Math.max(...DB.l.map(x => x.no)) + 1 : null, papers: DB.l }), spv_people: () => P,
    spv_issue: ({ p }) => { if (!/^[1-9]\d*$/.test(p.no)) return fail('spv: number'); if (p.no === '46') return fail('spv: number taken'); if (p.kind === 'staff' && !p.job.trim()) return fail('spv: job'); DB.l.unshift(mk(DB.l.length + 1, p)); return DB.l.length; },
    spv_cancel: (a) => { if (a.p_note.trim().length < 3) return fail('spv: reason'); Object.assign(DB.l.find(x => x.id === a.p_id), { status: 'cancelled', cancel_note: a.p_note }); return null; } };
  window.__RPCFN = Object.fromEntries(Object.entries(F).map(([k, f]) => [k, (a) => { DB.sent.push([k, a]); return f(a); }]));
})();"""
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
class S(socketserver.ThreadingTCPServer): allow_reuse_address = True; daemon_threads = True
srv = S(('127.0.0.1', 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
SITE = f'http://127.0.0.1:{srv.server_address[1]}/'
def open_page(br, hash_='', lang='kaa', role='admin', width=1280, seed=False, scheme='light'):
    ctx = br.new_context(viewport={'width': width, 'height': 900}, color_scheme=scheme, accept_downloads=True)
    ctx.route('**/supabase-js*', lambda r: r.fulfill(body=FAKE, content_type='text/javascript'))
    ctx.route('**/pdf-lib@**', lambda r: r.fulfill(path=PDFLIB, content_type='text/javascript')); ctx.route('**/fontkit@**', lambda r: r.fulfill(body=FONTKIT, content_type='text/javascript'))
    ctx.add_init_script(f"window.__ROLE={json.dumps(role)};window.__SEED={json.dumps(seed)};window.__DATA={{}};localStorage.setItem('portal-lang',{json.dumps(lang)});"); ctx.add_init_script(RPC)
    p = ctx.new_page(); errs = []
    p.on('pageerror', lambda e: errs.append(str(e)))
    p.on('console', lambda m: m.type == 'error' and 'net::ERR' not in m.text and '404' not in m.text and errs.append(m.text))
    p.goto(SITE + 'portal/spravka.html' + hash_); p.wait_for_timeout(500)
    return ctx, p, errs
def paper(p, what, kind):
    js = "async (k) => { const b = [SPD.blocks(HOME.papers[0])]; const u = k === 'pdf' ? await ORD.toPdf(b, 'x') : new Uint8Array(await (await ORD.toWord(b, 'x')).arrayBuffer()); let s = ''; u.forEach(c => { s += String.fromCharCode(c); }); return btoa(s); }"
    f = f'{OUT}/{what}.{kind}'; open(f, 'wb').write(base64.b64decode(p.evaluate(js, kind))); return f
def answer(body): return lambda r: r.fulfill(status=200, content_type='application/json', body=json.dumps(body), headers={'access-control-allow-origin': '*', 'access-control-allow-headers': '*'})
def check_paper(p, what, words):
    f = paper(p, what, 'pdf'); txt = ' '.join(subprocess.run(['pdftotext', '-layout', f, '-'], capture_output=True, text=True).stdout.split())
    subprocess.run(['pdftoppm', '-r', '200', '-png', f, f[:-4]], check=True); pics = [x for x in os.listdir(OUT) if re.match(re.escape(what) + r'-\d+\.png', x)]
    miss = [w for w in words if w not in txt.replace('\u00a0', ' ')]; ok(len(pics) == 1 and not miss, f'{what}: one page with the right words {miss}')
    q = zxingcpp.read_barcodes(cv2.imread(f'{OUT}/{pics[0]}')); ok([x.text for x in q] == ['https://kegeyliqm.uz/verify/spravka/?c=' + CODE], f'{what}: the QR code opens the check page')
    z = zipfile.ZipFile(paper(p, what, 'docx')); x = z.read('word/document.xml').decode(); xml.dom.minidom.parseString(x); foot = ''.join(z.read(n).decode() for n in z.namelist() if 'footer' in n)
    ok(len([i for i in z.namelist() if 'media/' in i]) == 2 and words[0] in x and 'verify/spravka' in foot and 'Buyrıq' not in x + foot, f'{what}: Word has the same words and pictures')

with sync_playwright() as pw:
    br = pw.chromium.launch(**({'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}))
    ctx, p, errs = open_page(br)
    ok('Ele maǵlıwmatnama joq' in p.inner_text('#view'), 'empty register'); p.click('a[href="#new"]'); p.wait_for_selector('#nQ')
    p.fill('#nQ', 'kopsh'); ok(p.locator('.spv-hits button').count() == 8 and '4' in p.inner_text('#nQh'), 'search without special letters, at most 8 shown')
    p.fill('#nQ', 'sanasiz'); p.click('.spv-hits button'); ok('tuwılǵan sánesi joq' in p.inner_text('#nRest') and p.locator('#fGo').count() == 0, 'no birth date: said at once')
    p.click('#nOther'); p.fill('#nQ', 'ulgi'); p.click('.spv-hits button'); ok(p.input_value('#fName') == 'Úlgieva Aygúl' and '«Úlgi»' in p.inner_text('#fNameH'), 'an unclear patronymic is shown, not added')
    p.click('#nOther'); p.fill('#nQ', 'arslan 11'); p.click('.spv-hits button'); ok(p.input_value('#fName') == 'Mısalov Arslan Mısal ulı', 'the patronymic is added from the record')
    ok(p.input_value('#fNo') == '' and 'jurnal' in p.inner_text('#nRest'), 'the first number is typed by hand'); s = p.inner_text('#nSheet').replace('\u00a0', ' ')
    ok('11-A klasında' in s and '2010-jıl 12-mart' in s and '2026–2027-oqıw jılında' in s, 'live preview'); p.fill('#fPlace', 'Kegeyli rayonlıq xalıqqa bilim beriw bólimi'); ok('bilim beriw bólimi' in p.inner_text('#nSheet'), 'the preview follows the typing')
    p.fill('#fPlace', ''); p.click('#fGo'); p.wait_for_timeout(200); ok('Nomerdi san menen' in p.inner_text('#toasts'), 'no number: said in plain words')
    p.fill('#fNo', '46'); p.click('#fGo'); p.wait_for_timeout(200); ok('paydalanılǵan' in p.inner_text('#toasts'), 'a used number is refused'); p.fill('#fNo', '57'); p.screenshot(path=f'{OUT}/form-student.png', full_page=True)
    p.click('#fGo'); p.wait_for_selector('[data-make]'); p.screenshot(path=f'{OUT}/page-student.png', full_page=True)
    sent = p.evaluate('window.__SP.sent.filter(x => x[0] === "spv_issue").pop()[1].p'); ok('birth' not in sent and 'cls' not in sent, 'the page never sends the birth date or class')
    check_paper(p, 'student-kaa', ['Mısalov Arslan Mısal ulı', '№ 57', '18.12.2026', '11-A klasında', 'talap etilgen orınǵa', 'F.M.Direktorova', 'mektebiniń direktorı', 'Maǵlıwmatnamanı tekseriw', 'K7QM-2XPA-94HT'])
    with p.expect_download() as dl: p.click('[data-make="docx"]')
    ok(dl.value.suggested_filename == 'Maglumatnama-57-2026-12-18.docx', 'the Word button downloads a file')
    with p.expect_popup(): p.click('[data-make="pdf"]')
    p.evaluate("location.hash = '#new'"); p.wait_for_selector('#nQ'); p.click('[data-k="staff"]'); p.fill('#nQ', 'berdaq'); p.click('.spv-hits button')
    ok(p.input_value('#fName') == 'Esapshiev Berdaq Sinaw uli' and p.input_value('#fJob') == '' and 'Hovlibon' in p.inner_text('#fJobH'), 'an unknown job is left for the person to type'); p.click('#fGo'); p.wait_for_timeout(200); ok('Lawazımın jazıń' in p.inner_text('#toasts'), 'and asked for')
    p.click('#nOther'); p.fill('#nQ', 'misalova oktam'); p.click('.spv-hits button')
    ok(p.input_value('#fName') == 'Mısalova Aygúl O‘ktamovna' and p.input_value('#fJob') == 'biologiya pániniń muǵallimi' and p.input_value('#fNo') == '58', 'staff: the name in normal letters, the job, the next number')
    p.select_option('#fLang', 'uz'); ok(p.input_value('#fJob') == 'yuqori sinf o‘qituvchisi', 'the job follows the language'); p.fill('#fSince', '2023-09-01'); p.screenshot(path=f'{OUT}/form-staff.png', full_page=True); p.click('#fGo'); p.wait_for_selector('[data-make]')
    check_paper(p, 'staff-uz', ['Mısalova Aygúl O‘ktamovna', '№ 58', 'yuqori sinf o‘qituvchisi', '2023-yil 1-sentabr', 'maktabi direktori', '(imzo)', 'Ma’lumotnomani tekshirish'])
    p.click('#pCancel'); p.click('dialog [type=submit]'); p.wait_for_timeout(150); ok('Sebebin' in p.inner_text('#toasts'), 'cancelling needs a reason'); p.fill('#cWhy', 'qáte jazılǵan'); p.click('dialog [type=submit]'); p.wait_for_timeout(300)
    ok('Biykarlanǵan' in p.inner_text('.or-head') and p.locator('[data-make]').count() == 0, 'a cancelled paper cannot be printed'); ok(not errs, f'no errors {errs}'); ctx.close()
    ctx, p, _ = open_page(br, role='teacher'); p.wait_for_timeout(400); ok('spravka.html' not in p.url, 'a teacher is sent away'); ctx.close()
    for lang in ('kaa', 'en', 'uz', 'ru'):
        for w in (360, 1280):
            ctx, p, errs = open_page(br, lang=lang, width=w, seed=True, scheme='dark' if lang == 'ru' else 'light'); bad = []
            for h in ('', '#new', '#p7', '#p2', '#p99'):
                p.evaluate('h => { location.hash = h; }', h); p.wait_for_timeout(250)
                if h == '#new': p.click('[data-k="staff"]'); p.fill('#nQ', 'misal'); p.click('.spv-hits button')
                if re.search(r'\bspv_\w+', p.inner_text('#view')): bad.append(h + ' key')
                if p.evaluate('document.documentElement.scrollWidth > innerWidth + 1'): bad.append(h + ' scroll')
                p.screenshot(path=f'{OUT}/{lang}-{w}-{h.strip("#") or "list"}.png', full_page=True)
            ok(not bad and not errs, f'{lang} {w}px {bad} {errs}'); ctx.close()
    if os.path.exists(os.path.join(ROOT, 'en/verify/spravka/index.html')):
        for st, word in (('valid', 'register'), ('cancelled', 'cancelled'), ('notfound', 'Not found')):
            body = {'ok': True, 'status': st, 'paper': None if st == 'notfound' else {'no': 57, 'date': '2026-12-18', 'kind': 'student', 'name': 'Mısalov A.', 'cancelled': '2026-12-19' if st == 'cancelled' else None}}
            ctx = br.new_context(viewport={'width': 360, 'height': 800}); ctx.route('**/rpc/spv_verify', answer(body))
            p = ctx.new_page(); p.goto(SITE + f'en/verify/spravka/?c={CODE}', wait_until='domcontentloaded'); p.wait_for_selector('#sv-res h3'); r = p.inner_text('#sv-res')
            ok(word.lower() in r.lower() and (st == 'notfound' or 'Mısalov A.' in r) and p.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'), f'public page: {st}'); p.screenshot(path=f'{OUT}/verify-{st}.png'); ctx.close()
    else: print('SKIP  public page (no build)')
    br.close()
print(f'{len(problems)} problems'); sys.exit(1 if problems else 0)
