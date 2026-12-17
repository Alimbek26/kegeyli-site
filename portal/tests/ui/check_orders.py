"""Orders (portal/orders.html, sql/103 and 105) in headless Chrome with fake-supabase.js and invented people.
Checks: register, new order, room in the class, warnings about dates, number, the order and the application as PDF (one page, Karakalpak text, the QR code
read back from the picture) and Word (same text, both pictures), parents' names never sent to the database, upload of the signed copy (asks first), cancel,
refusals in plain words, teachers sent away, 4 languages at 360 and 1280 px without sideways scroll or untranslated keys; the public page verify/order/ (needs a build).
Needs: npm i --prefix /tmp/pdflib pdf-lib@1.17.1 @pdf-lib/fontkit@1.1.1; pip install opencv-python-headless zxing-cpp; poppler (pdftotext, pdftoppm)
Usage: python3 portal/tests/ui/check_orders.py [output folder]"""
import xml.dom.minidom, base64, http.server, json, os, re, socketserver, subprocess, sys, threading, zipfile
import cv2, zxingcpp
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
  const F = { ord_access: () => window.__ORD || null, ord_home: () => (!window.__ORD ? fail('ord: no rights') : { today: window.__T, limit: 24, next: window.__SEED ? 47 : null, classes: C, director: 'Feruza Direktorova Mısalovna', next_staff: null, staff: [{ name: 'Esapshıeva Aygúl', job: 'Buxgalter' }, { name: 'Muǵallimov Berik', job: 'Muǵallim' }, { name: 'Kadrova Dana', job: 'Kadrlar boyınsha qánige' }], deputies: [{ name: 'Nurnazar Orınbasarov', job: 'Direktordıń oqıw isleri boyınsha orınbasarı' }], orders: JSON.parse(JSON.stringify(Object.values(DB.o).reverse())) }),
    ord_pupils: (a) => P[a.p_class] || [],
    ord_text_save: (a) => { const id = a.p_id || ++DB.n, w = DB.o[id] || {}, { kind, effective, ...data } = a.p; data.points = data.points.filter(x => x.trim()); data.rows = data.rows.filter(x => x.some(Boolean)); DB.o[id] = { id, status: 'draft', no: null, date: null, code: null, scan: null, cancel_note: null, to_id: null, to: null, ...w, kind: w.kind || kind, effective, data }; return id; },
    ord_save: (a) => { const id = a.p_id || ++DB.n; DB.o[id] = { ...mk(id, a.p), no: DB.o[id]?.no || null, code: DB.o[id]?.code || null }; return id; },
    ord_issue: (a) => { if (!/^\d/.test(a.p_no)) return fail('ord: number'); if (a.p_no === '46') return fail('ord: number taken'); if (DB.o[a.p_id].kind !== 'class_transfer') { Object.assign(DB.o[a.p_id], { status: 'issued', no: a.p_no, date: a.p_date, code: 'K7QM2XPA94HT' }); return null; } if (!DB.o[a.p_id].data.track) return fail('ord: track'); if (DB.o[a.p_id].data.pupils.some(q => q.applied > a.p_date)) return fail('ord: applied later'); Object.assign(DB.o[a.p_id], { status: 'issued', no: a.p_no, date: a.p_date, code: 'K7QM2XPA94HT' }); return null; },
    ord_reopen: (a) => { DB.o[a.p_id].status = 'draft'; return null; }, ord_delete: (a) => { delete DB.o[a.p_id]; return null; },
    ord_sign: (a) => { const o = DB.o[a.p_id]; o.status = 'signed'; o.scan = a.p_file; return o.kind === 'class_transfer' ? o.data.pupils.length : 0; },
    ord_cancel: (a) => { if (a.p_note.trim().length < 3) return fail('ord: reason'); Object.assign(DB.o[a.p_id], { status: 'cancelled', cancel_note: a.p_note }); return null; } };
  window.__RPCFN = Object.fromEntries(Object.entries(F).map(([k, f]) => [k, (a) => { DB.sent.push([k, a]); return f(a); }]));
})();"""
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
class S(socketserver.ThreadingTCPServer): allow_reuse_address = True; daemon_threads = True
srv = S(('127.0.0.1', 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
SITE = f'http://127.0.0.1:{srv.server_address[1]}/'

def open_page(br, hash_='', lang='kaa', role='admin', width=1280, seed=False, scheme='light', ord_=None):
    ctx = br.new_context(viewport={'width': width, 'height': 900}, color_scheme=scheme, accept_downloads=True)
    ctx.route('**/supabase-js*', lambda r: r.fulfill(body=FAKE, content_type='text/javascript'))
    ctx.route('**/pdf-lib@**', lambda r: r.fulfill(path=PDFLIB, content_type='text/javascript')); ctx.route('**/fontkit@**', lambda r: r.fulfill(body=FONTKIT, content_type='text/javascript'))
    ctx.add_init_script(f"window.__ROLE={json.dumps(role)};window.__ORD={json.dumps(ord_ or ('admin' if role == 'admin' else None))};window.__SEED={json.dumps(seed)};window.__DATA={{}};window.__T={json.dumps(D(0))};localStorage.setItem('portal-lang',{json.dumps(lang)});"); ctx.add_init_script(RPC)
    p = ctx.new_page(); errs = []
    p.on('pageerror', lambda e: errs.append(str(e)))
    p.on('console', lambda m: m.type == 'error' and 'net::ERR' not in m.text and '404' not in m.text and errs.append(m.text))
    p.goto(SITE + 'portal/orders.html' + hash_); p.wait_for_timeout(500)
    return ctx, p, errs
TO_B64 = "async ([w, k]) => { const o = HOME.orders[0], d = HOME.deputies[0], par = PARENTS[o.id] || {}; const sign = ORD.sig(HOME.director); const docs = o.kind !== 'class_transfer' ? [ORD.textOrder(o, { sign })] : w === 'order' ? [ORD.order(o, { director: ORD.init(HOME.director), sign, deputy: ORD.init(d.name), parents: par })] : o.data.pupils.map(p => ORD.application(o, p, par[p.id], ORD.init(HOME.director))); const r = k === 'pdf' ? new Blob([await ORD.toPdf(docs, 'x')]) : await ORD.toWord(docs, 'x'); return await new Promise(ok => { const f = new FileReader(); f.onload = () => ok(f.result.split(',')[1]); f.readAsDataURL(r); }); }"
def paper(p, what, kind):
    f = f'{OUT}/{what}.{kind}'; open(f, 'wb').write(base64.b64decode(p.evaluate(TO_B64, [what, kind]))); return f
def answer(body): return lambda r: r.fulfill(status=200, content_type='application/json', body=json.dumps(body), headers={'access-control-allow-origin': '*', 'access-control-allow-headers': '*'})
def shot(pdf):
    subprocess.run(['pdftoppm', '-r', '260', '-png', pdf, pdf[:-4]], check=True)
    return sorted(os.path.join(OUT, x) for x in os.listdir(OUT) if x.startswith(os.path.basename(pdf)[:-4] + '-') and x.endswith('.png'))
def qr(files): return [(zxingcpp.read_barcodes(cv2.imread(f)) or [type('N', (), {'text': ''})])[0].text for f in files]

with sync_playwright() as pw:
    br = pw.chromium.launch(**({'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}))
    ctx, p, errs = open_page(br)
    p.click('a[href="#new"]'); p.wait_for_selector('.or-kinds a'); ok(p.locator('.or-kinds a').count() == 47, '47 kinds of orders to choose from'); p.screenshot(path=f'{OUT}/kinds.png', full_page=True)
    p.click('a[href="#new-class_transfer"]'); p.wait_for_selector('#fFrom'); p.click('#fSave'); p.wait_for_timeout(150)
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
    ok(len(pics) == 1, 'the order is one page'); ok(all(x in txt for x in ['№ 48', 'Mısalov Arslan Mısal ulı', '11-B', '11-A', 'ótkerilgen dep esaplansın', 'tábiyiy pánler', 'BUYRÍQ', str(int(D(-9)[8:])) + '-', str(int(D(-8)[8:])) + '-', 'N.\u00a0Orınbasarovqa'.replace('\u00a0', txt[txt.find('N.') + 2] if 'N.' in txt else ' '), 'Z. Mısalova', 'K7QM-2XPA-94HT', 'Direktorova']), 'the order says what was entered')
    ok(qr(pics) == ['https://kegeyliqm.uz/verify/order/?c=' + CODE], f'the QR code on the PDF opens the check page {qr(pics)}')
    many = p.evaluate('''async () => { const o = JSON.parse(JSON.stringify(HOME.orders[0])); o.data.pupils = Array.from({ length: 7 }, (_, i) => ({ ...o.data.pupils[0], id: 'x' + i })); const b = await ORD.toPdf([ORD.order(o, {})], 'x'); let s = ''; b.forEach(c => { s += String.fromCharCode(c); }); return btoa(s); }''')
    open(f'{OUT}/seven.pdf', 'wb').write(base64.b64decode(many)); sv = shot(f'{OUT}/seven.pdf'); ok(len(sv) == 2 and qr(sv)[1].endswith(CODE), 'seven pupils: two pages, the QR code with the list')
    a = paper(p, 'appl', 'pdf'); ok(len([x for x in shot(a) if re.search(r'appl-\d', x)]) == 2, 'one application per pupil')
    for w, n in (('order', 2), ('appl', 0)):
        z = zipfile.ZipFile(paper(p, w, 'docx')); x = z.read('word/document.xml').decode(); ok(len([i for i in z.namelist() if 'media/' in i]) == n and 'Mısalov Arslan Mısal ulı' in x, f'Word {w}: text and pictures')
        xml.dom.minidom.parseString(x)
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
    ok(p.evaluate('window.__UP.purpose') == 'orders' and p.locator('.or-signed').count() == 1 and 'ERP' in p.inner_text('#view'), 'the signed copy goes to the orders folder and the order is signed')
    p.click('#oCancel'); p.click('dialog [type=submit]'); p.wait_for_timeout(150); ok(p.locator('dialog[open]').count() == 1, 'cancelling asks for a reason')
    p.fill('#cWhy', 'qáte jazılǵan'); p.click('dialog [type=submit]'); p.wait_for_selector('.or-cancelled'); ok(p.locator('[data-make]').count() == 0, 'a cancelled order cannot be printed')
    ok(not errs, f'no script errors {errs}'); ctx.close()
    # text orders: every kind as a draft on paper, then one from start to end
    ctx, p, errs = open_page(br, '#new-class_heads'); p.wait_for_selector('#xTitle')
    ok(p.locator('#xRows .or-r').count() == 3 and p.locator('#xRows input').nth(1).input_value() == 'Basshıeva Aydın', 'class teachers are filled in from the portal')
    p.evaluate("location.hash = '#new-event'"); p.wait_for_timeout(300); ok(p.is_visible('#xBlank'), 'empty places are counted')
    p.click('.or-pick summary >> nth=0'); p.select_option('#pCls', label='11-B'); p.wait_for_selector('#pWho input'); p.click('#pAll'); p.click('#pGo'); ok(p.locator('#xRows .or-r').count() == 6 and p.locator('#xRows input').nth(1).input_value() == '11-B', 'a whole class goes into the table')
    p.click('#fSave'); p.wait_for_selector('#iGo'); p.click('#iGo'); p.wait_for_timeout(150); ok(p.locator('#iGo').count() == 1 and '____' in p.inner_text('#toasts'), 'no number while places are empty')
    p.evaluate("location.hash = '#new-staffing'"); p.wait_for_timeout(300); old = p.locator('#xPts textarea').nth(0).input_value(); p.fill('#xEff', '2027-01-04'); p.dispatch_event('#xEff', 'change'); ok('2027-jıl 4-yanvardan' in p.locator('#xPts textarea').nth(0).input_value().replace('\u00a0', ' ') and 'dekabr' not in p.locator('#xPts textarea').nth(0).input_value(), 'the date in the words follows the field')
    p.locator('#xPts textarea').nth(1).fill('Shtat birlikleri 29 (jigirma toǵız) birlik etip belgilensin.'); p.screenshot(path=f'{OUT}/text-form.png', full_page=True); p.click('#fSave'); p.wait_for_selector('#iGo')
    dr = paper(p, 'draft', 'pdf'); dt = subprocess.run(['pdftotext', '-layout', dr, '-'], capture_output=True, text=True).stdout; ok('JOBA' in dt and 'Kod:' not in dt, 'a draft print says so and has no QR code')
    p.fill('#iNo', '15'); p.click('#iGo'); p.wait_for_selector('#oUp'); tx = paper(p, 'torder', 'pdf'); tt = subprocess.run(['pdftotext', '-layout', tx, '-'], capture_output=True, text=True).stdout; tp = shot(tx)
    ok(len(tp) == 1 and all(v in tt for v in ['№ 15', 'ILM-FAN', 'KEGEYLI TUMANI', 'KEGEYLI RAYONÍ', '29 (jigirma toǵız)', 'F.M.Direktorova']) and qr(tp) == ['https://kegeyliqm.uz/verify/order/?c=' + CODE], f'the numbered text order is one page with its QR code {qr(tp)}')
    z = zipfile.ZipFile(paper(p, 'torder', 'docx')); x = z.read('word/document.xml').decode(); xml.dom.minidom.parseString(x); ok(len([i for i in z.namelist() if 'media/' in i]) == 2 and 'w:left="1701"' in x and '29 (jigirma toǵız)' in x, 'Word text order')
    p.evaluate("() => { r2Upload = async () => ({ id: '00000000-0000-0000-0000-0000000000ab' }); }"); p.set_input_files('#oUp', scan); p.click('dialog.ask button[value="1"]'); p.wait_for_selector('#oScan'); ok(p.locator('.or-signed').count() == 1, 'the signed text order is kept')
    # a new order from this one
    p.evaluate("() => { const o = HOME.orders.find(x => x.kind === 'staffing'); window.__OR.o[o.id].data.ack.push(['Muǵallim', 'Ketkenov Adam']); window.__OR.o[o.id].data.points.push('Esabat 2026-jıl 25-dekabrge shekem tapsırılsın.'); }")
    before = p.evaluate("JSON.stringify(Object.values(window.__OR.o).find(o => o.no === '15'))"); p.evaluate("location.hash = '#new-staffing'"); p.wait_for_selector('.or-prev a'); ok('№ 15' in p.inner_text('.or-prev'), 'a new order offers the last one of its kind'); p.click('.or-prev a'); p.wait_for_selector('.or-copied')
    ok('№ 15' in p.inner_text('.or-copied') and 'Ketkenov Adam' in p.inner_text('.or-copied') and 'Esapshıeva' not in p.inner_text('.or-copied'), 'the copy says where it comes from and who is not on the staff list')
    ok('29 (jigirma toǵız)' in p.locator('#xPts textarea').nth(1).input_value() and p.input_value('#xEff') == D(0) and p.evaluate("$('xPts').querySelector('textarea').value.includes(ORD.from(HOME.today))"), 'own words stay, the starting date is today')
    ok('20__-jıl «__» ________ ge shekem' in p.locator('#xPts textarea').last.input_value() and p.is_visible('#xBlank'), 'another date is an empty place'); p.screenshot(path=f'{OUT}/copy.png', full_page=True)
    m = p.evaluate('Object.keys(window.__OR.o).length'); p.click('#fSave'); p.wait_for_selector('#iGo'); ok(p.evaluate('Object.keys(window.__OR.o).length') == m + 1 and p.evaluate("JSON.stringify(Object.values(window.__OR.o).find(o => o.no === '15'))") == before and p.input_value('#iNo') != '15', 'saved as a new draft, the old order is unchanged')
    p.evaluate("id => { location.hash = '#o' + id; }", json.loads(before)['id']); p.wait_for_selector('#oCopy'); p.screenshot(path=f'{OUT}/copy-button.png', full_page=True); p.click('#oCopy'); p.wait_for_selector('.or-copied'); ok(True, 'the button on the order page')
    p.evaluate("location.hash = '#copy9999'"); p.wait_for_timeout(200); ok(p.locator('#fSave').count() == 0, 'an unknown order cannot be copied')
    al = json.loads(p.evaluate('''async () => { const r = {}; for (const k of Object.keys(ORK.LIST)) { const d = ORK.draft(k, ORK.ctx(HOME, ORD.from(HOME.today), HOME.today)); if (d.head.length && !d.rows.length) d.rows = [d.head.map(() => 'Mısal'), d.head.map(() => 'Mısalov Arslan Mısal ulı')]; const b = await ORD.toPdf([ORD.textOrder({ kind: k, data: d, no: '7', date: HOME.today, code: 'K7QM2XPA94HT' }, { sign: 'F.Direktorova' })], k); let s = ''; b.forEach(c => { s += String.fromCharCode(c); }); r[k] = btoa(s); } return JSON.stringify(r); }''')); ns = {}
    os.makedirs(f'{OUT}/kinds', exist_ok=True)
    for k, v in al.items(): g = f'{OUT}/kinds/{k}.pdf'; open(g, 'wb').write(base64.b64decode(v)); ns[k] = int(re.search(r'Pages:\s+(\d+)', subprocess.run(['pdfinfo', g], capture_output=True, text=True).stdout).group(1))
    ok(all(n <= 2 for n in ns.values()), f'every kind prints: {ns}')
    ok(not errs, f'no script errors {errs}'); ctx.close()
    ctx, p, errs = open_page(br, role='teacher'); ok('orders.html' not in p.url and p.locator('#nav a[href="orders.html"]').count() == 0, 'a teacher is sent away and has no menu item'); ctx.close()
    ctx, p, errs = open_page(br, role='teacher', seed=True, ord_='director'); p.wait_for_selector('#orList')
    ok(p.locator('a[href="orders.html"]').count() > 0 and p.locator('.or-row').count() == 6, 'the director without an admin account: menu item and register')
    p.evaluate("location.hash = '#new'"); p.wait_for_timeout(300); ok(p.locator('.or-kg').count() == 3 and p.locator('.or-kinds a').count() == 47, 'the director may write every kind')
    p.evaluate("location.hash = '#o2'"); p.wait_for_timeout(300); ok(p.locator('#oUp').count() == 1 and p.locator('#oCancel').count() == 1 and not errs, f'the director closes an order {errs}'); ctx.close()
    for lang in ('kaa', 'ru'):
        ctx, p, errs = open_page(br, role='teacher', seed=True, ord_='hr', lang=lang, width=360 if lang == 'ru' else 1280); p.wait_for_selector('#orList')
        p.evaluate('''() => { const T = (kind) => ({ ...window.__OR.o[2], to_id: null, to: null, kind, by: 'Jazıwshı Adam', data: ORK.draft(kind, ORK.ctx(HOME, ORD.from(HOME.today), HOME.today)) }), o = window.__OR.o; Object.values(o).forEach(x => { x.can = false; x.by = 'Jazıwshı Adam'; });
          o[91] = { ...T('duty'), id: 91, status: 'draft', no: null, can: false }; o[92] = { ...T('duty'), id: 92, can: false }; o[93] = { ...T('staff_leave'), id: 93, can: true }; o[94] = { ...o[2], id: 94, status: 'draft', no: null }; }''')
        bad = []
        def at(h): p.evaluate('h => { location.hash = h; }', h); p.wait_for_timeout(300); re.search(r'\bor_\w+', p.inner_text('#view')) and bad.append(h + ' key'); p.evaluate('document.documentElement.scrollWidth > innerWidth + 1') and bad.append(h + ' scroll'); p.screenshot(path=f'{OUT}/hr-{lang}-{h.strip("#")}.png', full_page=True)
        n = lambda q: p.locator(q).count()
        at('#new'); ok(n('.or-kg') == 1 and n('.or-kinds a') == 14, f'HR {lang}: only staff orders are offered')
        at('#new-duty'); ok(n('#fSave') == 0, 'HR: no school order by its address'); at('#copy92'); ok(n('#fSave') == 0, 'HR: and no copy of one')
        for i in (91, 94, 92, 2): at(f'#o{i}'); ok('Jazıwshı Adam' in p.inner_text('#view') and n('#fSave, #iGo, #oUp, #oRe, #oCancel, #oCopy, [data-a]') == 0 and n('.or-note.info') == 1, f'HR: order {i} can only be read')
        at('#o93'); ok(n('#oUp') == 1 and n('#oCancel') == 1 and n('#oCopy') == 1, 'HR: closes a staff order'); at('#new-staff_leave'); ok(n('#fSave') == 1, 'HR: writes a staff order')
        ok(not bad and not errs, f'HR {lang} {bad} {errs}'); ctx.close()
    for lang in ('kaa', 'en', 'uz', 'ru'):
        for w in (360, 1280):
            ctx, p, errs = open_page(br, lang=lang, width=w, seed=True, scheme='dark' if w == 360 and lang == 'en' else 'light'); bad = []
            p.evaluate("() => { const d = ORK.draft('duty', ORK.ctx(HOME, ORD.from(HOME.today), HOME.today)); d.rows[0][1] = 'Ketkenov Adam'; window.__OR.o[90] = { ...window.__OR.o[1], id: 90, kind: 'duty', status: 'signed', to_id: null, to: null, data: d }; }")
            for h in ('', '#new', '#new-class_transfer', '#new-duty', '#new-staff_leave', '#copy90', '#o90', '#o6', '#o4', '#o2'):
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
