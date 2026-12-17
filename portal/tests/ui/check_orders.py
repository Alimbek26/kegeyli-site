"""Orders (portal/orders.html, sql/103) in headless Chrome with fake-supabase.js and invented people.
Checks: register, new order, room in the class, warnings about dates, number, the order and the application as PDF (one page, Karakalpak text, the QR code
read back from the picture) and Word (same text, both pictures), parents' names never sent to the database, upload of the signed copy (asks first), cancel,
refusals in plain words, teachers sent away, 4 languages at 360 and 1280 px without sideways scroll or untranslated keys; the public page verify/order/ (needs a build).
Needs: npm i --prefix /tmp/pdflib pdf-lib@1.17.1 @pdf-lib/fontkit@1.1.1; pip install opencv-python-headless; poppler (pdftotext, pdftoppm)
Usage: python3 portal/tests/ui/check_orders.py [output folder]"""
import base64, http.server, json, os, re, socketserver, subprocess, sys, threading, zipfile
import cv2
from datetime import date, timedelta
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-orders'; os.makedirs(OUT, exist_ok=True)
FAKE = open(os.path.join(HERE, 'fake-supabase.js'), encoding='utf-8').read()
PDFLIB = '/tmp/pdflib/node_modules/pdf-lib/dist/pdf-lib.esm.min.js'
FONTKIT = open('/tmp/pdflib/node_modules/@pdf-lib/fontkit/dist/fontkit.umd.min.js', encoding='utf-8').read() + '\nexport default globalThis.fontkit;'
CODE = 'K7QM2XPA94HT'; problems = []
D = lambda n: (date.today() + timedelta(days=n)).isoformat()
def ok(c, what):
    print(('PASS  ' if c else 'FAIL  ') + what); c or problems.append(what)
RPC = r"""
(function () {
  const C = [{ id: 1, name: '11-A', grade: 11, n: 20, head: 'Basshıeva Aydın' }, { id: 2, name: '11-B', grade: 11, n: 18, head: 'Basshıev Bahadır' }, { id: 3, name: '10-A', grade: 10, n: 24, head: null }];
  const P = { 2: Array.from({ length: 6 }, (_, i) => ({ id: '00000000-0000-0000-0000-00000000000' + i, name: ['Mısalov Arslan', 'Úlgiev Timur', 'Sınawov Arman', 'Testova Aygúl', 'Joldasov Islam', 'Orazova Mádina'][i] })) };
  const DB = window.__OR = { sent: [], o: {}, n: 0 }, fail = (m) => ({ __error: { message: m } });
  const mk = (id, p) => ({ id, kind: 'class_transfer', status: 'draft', no: null, date: null, effective: p.effective, to_id: p.to, to: C.find(c => c.id === p.to).name, code: null, scan: null, cancel_note: null,
    data: { track: p.track || null, to_head: C.find(c => c.id === p.to).head, pupils: p.pupils.map(q => ({ ...q, from_id: 2, from: '11-B', head: C[1].head })) } });
  if (window.__SEED) for (let i = 1; i <= 6; i++) DB.o[++DB.n] = { ...mk(i, { effective: '2026-09-0' + i, to: 1, pupils: [P[2][i - 1]] }), status: ['signed', 'cancelled', 'issued'][i % 3], no: String(40 + i), date: '2026-09-0' + i, code: 'K7QM2XPA94HT' };
  const F = { ord_home: () => (window.__ROLE !== 'admin' ? fail('ord: no rights') : { today: window.__T, limit: 24, next: window.__SEED ? 47 : null, classes: C, director: 'Feruza Direktorova Mısalovna', deputies: [{ name: 'Nurnazar Orınbasarov', job: 'Direktordıń oqıw isleri boyınsha orınbasarı' }], orders: JSON.parse(JSON.stringify(Object.values(DB.o).reverse())) }),
    ord_pupils: (a) => P[a.p_class] || [],
    ord_save: (a) => { const id = a.p_id || ++DB.n; DB.o[id] = { ...mk(id, a.p), no: DB.o[id]?.no || null, code: DB.o[id]?.code || null }; return id; },
    ord_issue: (a) => { if (!/^\d/.test(a.p_no)) return fail('ord: number'); if (a.p_no === '46') return fail('ord: number taken'); if (!DB.o[a.p_id].data.track) return fail('ord: track'); if (DB.o[a.p_id].data.pupils.some(q => q.applied > a.p_date)) return fail('ord: applied later'); Object.assign(DB.o[a.p_id], { status: 'issued', no: a.p_no, date: a.p_date, code: 'K7QM2XPA94HT' }); return null; },
    ord_reopen: (a) => { DB.o[a.p_id].status = 'draft'; return null; }, ord_delete: (a) => { delete DB.o[a.p_id]; return null; },
    ord_sign: (a) => { const o = DB.o[a.p_id]; o.status = 'signed'; o.scan = a.p_file; return o.data.pupils.length; },
    ord_cancel: (a) => { if (a.p_note.trim().length < 3) return fail('ord: reason'); Object.assign(DB.o[a.p_id], { status: 'cancelled', cancel_note: a.p_note }); return null; } };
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
    ctx.add_init_script(f"window.__ROLE={json.dumps(role)};window.__SEED={json.dumps(seed)};window.__DATA={{}};window.__T={json.dumps(D(0))};localStorage.setItem('portal-lang',{json.dumps(lang)});"); ctx.add_init_script(RPC)
    p = ctx.new_page(); errs = []
    p.on('pageerror', lambda e: errs.append(str(e)))
    p.on('console', lambda m: m.type == 'error' and 'net::ERR' not in m.text and '404' not in m.text and errs.append(m.text))
    p.goto(SITE + 'portal/orders.html' + hash_); p.wait_for_timeout(500)
    return ctx, p, errs
TO_B64 = "async ([w, k]) => { const o = HOME.orders[0], d = HOME.deputies[0], par = PARENTS[o.id] || {}; const docs = w === 'order' ? [ORD.order(o, { director: ORD.init(HOME.director), deputy: ORD.init(d.name), parents: par })] : o.data.pupils.map(p => ORD.application(o, p, par[p.id], ORD.init(HOME.director))); const r = k === 'pdf' ? new Blob([await ORD.toPdf(docs, 'x')]) : await ORD.toWord(docs, 'x'); return await new Promise(ok => { const f = new FileReader(); f.onload = () => ok(f.result.split(',')[1]); f.readAsDataURL(r); }); }"
def paper(p, what, kind):
    f = f'{OUT}/{what}.{kind}'; open(f, 'wb').write(base64.b64decode(p.evaluate(TO_B64, [what, kind]))); return f
def answer(body): return lambda r: r.fulfill(status=200, content_type='application/json', body=json.dumps(body), headers={'access-control-allow-origin': '*', 'access-control-allow-headers': '*'})
def shot(pdf):
    subprocess.run(['pdftoppm', '-r', '260', '-png', pdf, pdf[:-4]], check=True)
    return sorted(os.path.join(OUT, x) for x in os.listdir(OUT) if x.startswith(os.path.basename(pdf)[:-4] + '-') and x.endswith('.png'))
def qr(files): return [cv2.QRCodeDetector().detectAndDecode(cv2.imread(f)[-700:, :1200])[0] for f in files]

with sync_playwright() as pw:
    br = pw.chromium.launch(**({'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}))
    ctx, p, errs = open_page(br)
    p.click('a[href="#new"]'); p.wait_for_selector('#fFrom'); p.click('#fSave'); p.wait_for_timeout(150)
    ok('Klastı tańlań' in p.inner_text('body'), 'an empty order is not saved, said in plain words')
    ok(p.eval_on_selector('.toast.err span', 'e => getComputedStyle(e).color') == 'rgb(255, 255, 255)', 'the red message can be read')
    p.select_option('#fFrom', label='11-B'); p.wait_for_selector('.or-who input')
    ok(p.eval_on_selector('#fTo', 'e => e.selectedOptions[0].text') == '11-A (20/24)', 'the only parallel class is chosen by itself')
    p.check('.or-who label:nth-child(1) input'); p.check('.or-who label:nth-child(2) input')
    ok('22/24' in p.inner_text('#fRoom'), 'room in the class is counted')
    for i, n in enumerate(['Mısalov Arslan Mısal ulı', 'Úlgiev Timur Úlgi ulı']): p.locator('[data-n]').nth(i).fill(n)
    p.fill('#fEff', D(-17)); p.click('#fSave'); p.wait_for_timeout(150); ok(p.locator('#iGo').count() == 0 and 'Baǵdardı tańlań' in p.inner_text('#toasts'), 'the direction must be chosen')
    p.select_option('#fTrack', 'natural'); p.screenshot(path=f'{OUT}/form.png', full_page=True); p.click('#fSave'); p.wait_for_selector('#iGo')
    ok('bos orın' in p.inner_text('#iAppl'), 'a missing application date is pointed out')
    p.locator('[data-p]').nth(0).fill('Z. Mısalova')
    with p.expect_download() as dl: p.click('[data-make="appl-docx"]')
    ok(dl.value.suggested_filename.startswith('Arza-11-A-'), 'the application is printed before the order has a number'); dl.value.save_as(f'{OUT}/draft-appl.docx')
    x = zipfile.ZipFile(f'{OUT}/draft-appl.docx').read('word/document.xml').decode(); ok('tábiyiy pánler' in x and 'Z. Mısalova' in x and 'anıq' not in x, 'it has the direction and the parent')
    p.wait_for_timeout(300); ok(p.locator('[data-p]').nth(0).input_value() == 'Z. Mısalova', "the parent's name stays on the page")
    p.locator('[data-a]').nth(0).fill(D(-9)); p.locator('[data-a]').nth(0).dispatch_event('change'); p.locator('[data-a]').nth(1).fill(D(-8)); p.locator('[data-a]').nth(1).dispatch_event('change')
    ok('bir jumıs kúni' in p.inner_text('#iAppl'), 'a late order gets a warning')
    ok(p.evaluate("[due('2026-12-17'), due('2026-12-18'), due('2026-12-19'), due('2026-12-31')].join()") == '2026-12-18,2026-12-19,2026-12-21,2027-01-01', 'one working day: Sunday does not count')
    ok(p.is_visible('#iLate') and not p.is_visible('#iBack'), 'a move before the order is pointed out')
    p.fill('#iDate', D(-17)); p.dispatch_event('#iDate', 'change'); ok(p.is_visible('#iBack'), 'a past order date gets a warning'); ok('bad' in p.get_attribute('#iAppl', 'class') and 'keyin' in p.inner_text('#iAppl'), 'an application after the order is an error'); p.screenshot(path=f'{OUT}/number.png', full_page=True)
    p.fill('#iDate', D(0)); p.dispatch_event('#iDate', 'change'); p.fill('#iNo', '46'); p.click('#iGo'); p.wait_for_timeout(200); ok('paydalanılǵan' in p.inner_text('body'), 'a used number is refused in plain words')
    p.fill('#iNo', '48'); p.click('#iGo'); p.wait_for_selector('[data-make]')
    p.screenshot(path=f'{OUT}/page-issued.png', full_page=True)
    ok(p.evaluate("['Sarsenbaev Daniyar','Nurnazar Uteniyazov','Feruza Nizamatdinova Usnatdinovna','Mısalov Arslan Mısal ulı','Tajimuratova Ziyada','Erkin','Amin Aman'].map(x => ORD.init(x).replace('\u00a0', ' ')).join('|')") == 'D. Sarsenbaev|N. Uteniyazov|F. Nizamatdinova|A. Mısalov|Z. Tajimuratova|Erkin|A. Amin', 'initials for both name orders')
    f = paper(p, 'order', 'pdf'); txt = subprocess.run(['pdftotext', '-layout', f, '-'], capture_output=True, text=True).stdout; pics = shot(f)
    ok(len(pics) == 1, 'the order is one page'); ok(all(x in txt for x in ['№ 48', 'Mısalov Arslan Mısal ulı', '11-B', '11-A', 'ótkerilgen dep esaplansın', 'tábiyiy pánler', str(int(D(-9)[8:])) + '-', str(int(D(-8)[8:])) + '-', 'N.\u00a0Orınbasarovqa'.replace('\u00a0', txt[txt.find('N.') + 2] if 'N.' in txt else ' '), 'Z. Mısalova', 'K7QM-2XPA-94HT', 'Direktorova']), 'the order says what was entered')
    ok(qr(pics) == ['https://kegeyliqm.uz/verify/order/?c=' + CODE], f'the QR code on the PDF opens the check page {qr(pics)}')
    many = p.evaluate('''async () => { const o = JSON.parse(JSON.stringify(HOME.orders[0])); o.data.pupils = Array.from({ length: 7 }, (_, i) => ({ ...o.data.pupils[0], id: 'x' + i })); const b = await ORD.toPdf([ORD.order(o, {})], 'x'); let s = ''; b.forEach(c => { s += String.fromCharCode(c); }); return btoa(s); }''')
    open(f'{OUT}/seven.pdf', 'wb').write(base64.b64decode(many)); sv = shot(f'{OUT}/seven.pdf'); ok(len(sv) == 2 and qr(sv)[1].endswith(CODE), 'seven pupils: two pages, the QR code with the list')
    a = paper(p, 'appl', 'pdf'); ok(len([x for x in shot(a) if re.search(r'appl-\d', x)]) == 2, 'one application per pupil')
    for w, n in (('order', 2), ('appl', 0)):
        z = zipfile.ZipFile(paper(p, w, 'docx')); x = z.read('word/document.xml').decode(); ok(len([i for i in z.namelist() if 'media/' in i]) == n and 'Mısalov Arslan Mısal ulı' in x, f'Word {w}: text and pictures')
        import xml.dom.minidom; xml.dom.minidom.parseString(x)
    with p.expect_download() as dl: p.click('[data-make="order-docx"]')
    ok(dl.value.suggested_filename == f'Buyriq-48-{D(0)}.docx', 'the Word button downloads a file')
    with p.expect_popup() as pop: p.click('[data-make="order-pdf"]')
    ok('Mısalova' not in json.dumps(p.evaluate('window.__OR.sent'), ensure_ascii=False) and D(-9) in json.dumps(p.evaluate('window.__OR.sent')), "a parent's name is never sent to the database")
    p.evaluate("() => { window.__UP = null; r2Upload = async (f, o) => { window.__UP = o; return { id: '00000000-0000-0000-0000-0000000000aa' }; }; }")
    scan = {'name': 'scan.pdf', 'mimeType': 'application/pdf', 'buffer': b'%PDF-1.4 x'}
    p.set_input_files('#oUp', scan); p.wait_for_selector('dialog.ask'); p.screenshot(path=f'{OUT}/ask.png'); p.click('dialog.ask button[value="0"]'); p.wait_for_timeout(150)
    ok(p.evaluate('window.__UP') is None, 'nothing is uploaded before the yes')
    p.set_input_files('#oUp', {'name': 'x.txt', 'mimeType': 'text/plain', 'buffer': b'x'}); p.wait_for_timeout(150); ok(p.locator('dialog.ask').count() == 0, 'a wrong file type is refused')
    p.set_input_files('#oUp', scan); p.click('dialog.ask button[value="1"]'); p.wait_for_selector('#oScan')
    ok(p.evaluate('window.__UP.purpose') == 'student-docs' and p.locator('.or-signed').count() == 1 and 'ERP' in p.inner_text('#view'), 'the signed copy goes to the admins-only folder and the order is signed')
    p.click('#oCancel'); p.click('dialog [type=submit]'); p.wait_for_timeout(150); ok(p.locator('dialog[open]').count() == 1, 'cancelling asks for a reason')
    p.fill('#cWhy', 'qáte jazılǵan'); p.click('dialog [type=submit]'); p.wait_for_selector('.or-cancelled'); ok(p.locator('[data-make]').count() == 0, 'a cancelled order cannot be printed')
    ok(not errs, f'no script errors {errs}'); ctx.close()
    ctx, p, errs = open_page(br, role='teacher'); ok('orders.html' not in p.url, 'a teacher is sent away'); ctx.close()
    for lang in ('kaa', 'en', 'uz', 'ru'):
        for w in (360, 1280):
            ctx, p, errs = open_page(br, lang=lang, width=w, seed=True, scheme='dark' if w == 360 and lang == 'en' else 'light'); bad = []
            for h in ('', '#new', '#o6', '#o4', '#o2'):
                p.evaluate('h => { location.hash = h; }', h); p.wait_for_timeout(250)
                if re.search(r'\bor_\w+', p.inner_text('#view')): bad.append(h + ' key')
                if p.evaluate('document.documentElement.scrollWidth > innerWidth + 1'): bad.append(h + ' scroll')
                if lang in ('kaa', 'en'): p.screenshot(path=f'{OUT}/{lang}-{w}-{h.strip("#") or "list"}.png', full_page=True)
            ok(not bad and not errs, f'{lang} {w}px {bad} {errs}'); ctx.close()
    if os.path.exists(os.path.join(ROOT, 'en/verify/order/index.html')):
        for st, word in (('valid', 'register'), ('pending', 'Not confirmed'), ('cancelled', 'cancelled'), ('notfound', 'Not found')):
            ctx = br.new_context(viewport={'width': 360, 'height': 800}); body = {'ok': True, 'status': st, 'order': None if st == 'notfound' else {'no': '48', 'date': '2026-12-17', 'kind': 'class_transfer', 'n': 2, 'cancelled': '2026-12-18' if st == 'cancelled' else None}}
            ctx.route('**/rpc/ord_verify', answer(body)); p = ctx.new_page(); p.goto(SITE + f'en/verify/order/?c={CODE}', wait_until='domcontentloaded'); p.wait_for_selector('#ov-res h3')
            ok(word.lower() in p.inner_text('#ov-res').lower() and p.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'), f'public page: {st}'); p.screenshot(path=f'{OUT}/verify-{st}.png'); ctx.close()
    br.close()
print(f'{len(problems)} problems'); sys.exit(1 if problems else 0)
