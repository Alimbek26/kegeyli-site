"""Scanning page of the paper tests (bank.html#tests/<id>/scan, sql/112) in headless Chrome. Invented people and questions only.
The test draws answer sheets with the page's own code (BP.sheet), fills bubbles, tilts the picture and gives it to the page as a photo.
Needs jsqr in /tmp/pdflib (cd /tmp/pdflib && npm i jsqr@1.4.0) or JSQR=<path of jsQR.js>. Usage: python3 portal/tests/ui/check_bank_scan.py [output folder]"""
import base64, http.server, json, os, re, socketserver, sys, threading
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-scan'; os.makedirs(OUT, exist_ok=True)
JS = open(os.environ.get('JSQR', '/tmp/pdflib/node_modules/jsqr/dist/jsQR.js'), encoding='utf-8').read()
FAKE = open(os.path.join(HERE, 'fake-supabase.js'), encoding='utf-8').read()
items = lambda s: [{'n': 11 + i, 'part': 'mam', 'q': i, 'p': f'{i} < {i + 1} = ?', 'o': ['1', '2', '3', '4'], 'a': (i + s) % 4} for i in range(10)]
D = {'exam': {'id': 5, 'title': 'Sample <i>test</i>', 'held_on': '2026-12-25', 'parts': ['mam'], 'lang': 'uz'}, 'booklets': [{'id': n, 'no': n, 'b1': None, 'b2': None, 'lang': 'uz', 'version': n - 100, 'students': 2, 'items': items(n)} for n in (101, 102)],
     'sheets': [{'code': 123456 + i, 'seat': i + 1, 'class': '11-A', 'name': n, 'booklet': 101 + i % 2, 'lang': 'uz', 'b1': None, 'b2': None} for i, n in enumerate(('Testova Aygúl', 'Sınaqov Bekbol', 'Úlgiyeva Zarina'))]}
CERTS = {'b1': {'p': 78.69, 's': True, 'l': 'B · 55'}, 'b2': {'p': 47.25, 's': False, 'l': 'B1'}}
key = {b['no']: {i['n']: 'ABCD'[i['a']] for i in b['items']} for b in D['booklets']}
INIT = """window.__DATA = {notifications: []}; window.__ROLE = 'admin'; window.__D = %s; window.__R = {};
window.__RPCFN = { qb_access: () => [{ subject: 'ma', lang: '' }], qx_list: () => [], qx_get: () => __D, qx_results_list: () => Object.values(__R), qx_result_delete: (a) => { delete __R[a.p_code]; return null; },
  qx_save_result: (a) => { const s = __D.sheets.find(x => x.code === a.p_code), b = __D.booklets.find(x => x.no === s.booklet), k = b.items.filter(i => a.p_answers[i.n - 1] === 'ABCD'[i.a]).length, p = Math.round(k * 11) / 10, o = __R[a.p_code];
    if (o && o.answers === a.p_answers) return { state: 'same', points: o.points, rights: o.rights }; if (o && !a.p_replace) return { state: 'differs', points: o.points, new: p };
    __R[a.p_code] = { code: a.p_code, answers: a.p_answers, fixed: a.p_fixed, rights: { mam: k }, points: p }; return { state: 'saved', points: p, rights: { mam: k } }; } };""" % json.dumps(D, ensure_ascii=False)
# a "photo": the sheet on a dark table, turned a little. m = { question: letters to fill }, x = { question: letter with only a dot }
PHOTO = """async ({ o, m, x, cut }) => { const L = BP.L, logo = 'data:image/gif;base64,R0lGODlhAQABAAAAACw=', im = new Image(); im.src = URL.createObjectURL(new Blob([BP.sheet(o, ['mam'], logo).replace('<svg ', '<svg width="1260" height="1782" ')], { type: 'image/svg+xml' })); await im.decode();
  const c = document.createElement('canvas'), g = c.getContext('2d'); c.width = 1500; c.height = cut ? 1500 : 2000; g.fillStyle = '#5a6b4a'; g.fillRect(0, 0, c.width, c.height); g.translate(150, 70); g.rotate(.03); g.fillStyle = '#f1eee6'; g.fillRect(0, 0, 1260, 1782); g.drawImage(im, 0, 0);
  const at = (n, k) => { const r = (n - 1) % 30; return [(L.cols[(n - 1) / 30 | 0] + L.bx + k * L.dx) * 6, (L.top + r * L.row + (r / 10 | 0) * L.gap) * 6]; }; g.fillStyle = g.strokeStyle = '#1c2f7a'; g.lineWidth = 4;
  for (const n in m) for (const a of m[n]) { const [X, Y] = at(+n, 'ABCD'.indexOf(a)); g.beginPath(); g.arc(X, Y, 14, 0, 7); g.fill(); }
  for (const n in x) { const [X, Y] = at(+n, 'ABCD'.indexOf(x[n])); g.beginPath(); g.arc(X, Y, 6, 0, 7); g.fill(); }
  return c.toDataURL('image/jpeg', .9).split(',')[1]; }"""
problems = []
class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
srv = socketserver.TCPServer(('127.0.0.1', 0), Quiet); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{port}/portal/'

def check(p, errs, label):
    if errs: problems.append(f'{label}: JS error {errs}')
    sw = p.evaluate('document.documentElement.scrollWidth'); vw = p.evaluate('innerWidth')
    if sw > vw + 1: problems.append(f'{label}: page is {sw}px wide on a {vw}px screen')
    txt = p.evaluate('document.body.innerText + [...document.querySelectorAll("[placeholder],[title],[aria-label]")].map(e => (e.placeholder || "") + " " + (e.title || "") + " " + (e.getAttribute("aria-label") || "")).join(" ")')
    raw = sorted(set(re.findall(r'\bqb_[a-z_]+\b', txt)))
    if raw: problems.append(f'{label}: untranslated keys {raw}')
    if 'undefined' in txt or 'NaN' in txt: problems.append(f'{label}: "undefined" or "NaN" on the page')
def expect(c, m):
    if not c: problems.append(m)
calls = lambda p, name: [c['a'] for c in (p.evaluate('window.__RPC') or []) if c['name'] == name]


with sync_playwright() as pw:
    br = pw.chromium.launch(**({'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}))
    for lang in ('kaa', 'en', 'uz', 'ru'):
        for width in (360, 1280):
            L = f'{lang} {width}'; ctx = br.new_context(viewport={'width': width, 'height': 860}, accept_downloads=True); ctx.add_init_script(INIT + f"localStorage.setItem('portal-lang', '{lang}');")
            ctx.route(re.compile(r'jsdelivr\.net/npm/@supabase/.*'), lambda r: r.fulfill(body=FAKE, content_type='application/javascript'))
            ctx.route(re.compile(r'jsdelivr\.net/npm/jsqr.*'), lambda r: r.fulfill(body=JS, content_type='application/javascript', headers={'access-control-allow-origin': '*'}))
            ctx.route(re.compile(r'https://fonts\.(googleapis|gstatic)\.com/.*'), lambda r: r.abort())
            p = ctx.new_page(); errs = []; p.on('pageerror', lambda e: errs.append(str(e)))
            p.goto(BASE + 'bank.html#tests/5'); p.wait_for_timeout(600); check(p, errs, f'test {L}'); p.click('a[href="#tests/5/scan"]'); p.wait_for_selector('#scRes table'); check(p, errs, f'scan {L}')
            def photo(i, m, x={}, booklet=None, code=None, cut=False):
                o = {**D['sheets'][i]}; o['booklet'] = booklet or o['booklet']; o['code'] = code or o['code']
                return {'name': f'photo{i}.jpg', 'mimeType': 'image/jpeg', 'buffer': base64.b64decode(p.evaluate(PHOTO, {'o': o, 'm': {str(k): v for k, v in m.items()}, 'x': {str(k): v for k, v in x.items()}, 'cut': cut}))}
            def give(*f): p.set_input_files('#scPick', list(f)); p.wait_for_function('SC.left === 0 && !SC.scans.some(o => o.state === "read" || o.state === "save")', timeout=60000); p.wait_for_timeout(80)
            res = lambda: p.evaluate('__R')
            k0, k1 = key[101], key[102]
            # all right, and marks in a part outside this test are ignored
            give(photo(0, {**k0, 1: 'AB', 40: 'C'}), photo(1, {**{n: k1[n] for n in range(11, 18)}, 18: 'AD'}, {19: k1[19]}))
            expect(res().get('123456', {}).get('points') == 11 and '123457' not in res(), f'{L}: a clear sheet must be saved by itself, an unclear one must wait: {res()}')
            expect([q for q in p.evaluate("SC.scans.find(o => o.code === 123457).ask.map(q => q.n)")] == [18, 19], f'{L}: unclear questions'); check(p, errs, f'unclear {L}'); p.screenshot(path=f'{OUT}/ask-{lang}-{width}.png', full_page=True)
            p.click('.qb-ask button[data-n="18"][data-v="-"]'); expect('123457' not in res(), f'{L}: saved before every mark was decided'); p.click(f'.qb-ask button[data-n="19"][data-v="{k1[19]}"]'); p.wait_for_timeout(150)
            r = res().get('123457', {}); expect(r.get('points') == 8.8 and r.get('fixed') == [18, 19] and r['answers'][19] == '-', f'{L}: after deciding {r}')
            # the same student again with other answers; a sheet of another test; a photo without the lower part; not a photo
            give(photo(0, {11: k0[11]})); expect(res()['123456']['points'] == 11 and p.locator('[data-a=repl]').count() == 1, f'{L}: an earlier result was replaced silently'); check(p, errs, f'differs {L}')
            p.click('[data-a=repl]'); p.wait_for_timeout(150); expect(res()['123456']['points'] == 1.1, f'{L}: replace')
            give(photo(2, {}, code=999999), photo(2, {}, booklet=102), photo(2, {}, cut=True), {'name': 'x.jpg', 'mimeType': 'image/jpeg', 'buffer': b'nothing'})
            expect(sorted(p.evaluate("SC.scans.filter(o => o.state === 'bad').map(o => o.why)")) == ['marks', 'other', 'other', 'photo'], f'{L}: bad photos {p.evaluate("SC.scans.map(o => [o.state, o.why])")}'); check(p, errs, f'bad {L}'); p.screenshot(path=f'{OUT}/bad-{lang}-{width}.png', full_page=True)
            # by hand
            p.click('[data-a=hand]'); p.wait_for_timeout(100); check(p, errs, f'hand {L}')
            p.click(f'.qb-sd button[data-n="11"][data-v="{k0[11]}"]'); p.click(f'.qb-sd button[data-n="12"][data-v="{k0[12]}"]'); expect(p.inner_text('#sdP') == '2,2', f'{L}: points in the window {p.inner_text("#sdP")}'); p.screenshot(path=f'{OUT}/hand-{lang}-{width}.png')
            p.click('.qb-sd [data-ok]'); p.wait_for_timeout(150); expect(res().get('123458', {}).get('points') == 2.2 and p.locator('#scRes tr.no').count() == 0, f'{L}: by hand {res()}')
            # a question cancelled after the test (sql/114) counts as right in the window, whatever was marked
            p.evaluate("scBook(scSheet(123458).booklet).items.find(i => i.n === 13).v = true"); p.locator('#scRes [data-c="123458"]').click(); p.wait_for_timeout(100)
            expect(p.inner_text('#sdP') == '3,3', f'{L}: cancelled question in the window {p.inner_text("#sdP")}'); p.click('.qb-sd [data-close]'); p.evaluate("delete scBook(scSheet(123458).booklet).items.find(i => i.n === 13).v")
            with p.expect_download() as dl: p.click('#scXls')
            expect(dl.value.suggested_filename.endswith('.xlsx') and os.path.getsize(dl.value.path()) > 3000, f'{L}: Excel'); check(p, errs, f'end {L}')
            p.locator('#scRes [data-c="123458"]').click(); p.click('.qb-sd [data-del]'); p.locator('dialog.ask button').last.click(); p.wait_for_timeout(200); expect('123458' not in res(), f'{L}: delete'); check(p, errs, f'deleted {L}')
            # certificates: student 1 has block I by certificate and sat block II although B1 would give 47.25; a fourth one has nothing to sit
            p.evaluate("(c) => { __D.exam.parts = ['mam', 'b1', 'b2']; __D.exam.certs = 'full'; const s = __D.sheets; Object.assign(s[0], { parts: ['mam', 'b2'], certs: c, b1: 'ma', b2: 'en' }); s[1].certs = {}; s[2].certs = {}; s.push({ code: 123499, seat: 0, class: '11-A', name: 'Tolıqov Temur', booklet: null, lang: 'uz', b1: 'ma', b2: 'en', parts: [], certs: { b1: { p: 93, s: true, l: 'A+' }, b2: { p: 63, s: true, l: 'C1' }, mam: { p: 11, s: true, l: 'A+' } } }); return route(); }", CERTS); p.wait_for_timeout(300); check(p, errs, f'certificates {L}')
            tr = [x.split('\t') for x in p.evaluate("[...document.querySelectorAll('#scRes tbody tr')].map(r => [...r.cells].map(c => c.innerText.replace(/\\s+/g, ' ').trim()).join('\t'))")]
            expect(tr[0][0].startswith('Tolıqov') and tr[0][4:7] == ['—', '167', '167'] and tr[0][7] == '', f'{L}: a student with nothing to sit {tr[0]}')
            me = next(x for x in tr if x[0].startswith('Testova')); expect(me[1] == '1/10' and me[2].startswith('78,7') and me[3] == "0/30*" and me[4:7] == ['1,1', '78,7', '79,8'], f'{L}: test + certificate {me}')
            p.screenshot(path=f'{OUT}/cert-{lang}-{width}.png', full_page=True); p.locator('#scRes [data-c="123456"]').click(); p.wait_for_timeout(100); expect(p.inner_text('#sdP') == '79,8' and p.locator('.qb-sd .qb-ar').count() == 40, f'{L}: window with a certificate {p.inner_text("#sdP")}'); check(p, errs, f'cert window {L}'); p.click('.qb-sd [data-close]')
            with p.expect_download() as dl: p.click('#scXls')
            expect(os.path.getsize(dl.value.path()) > 3000, f'{L}: Excel with certificates'); ctx.close()
    br.close()
print('\n'.join('FAIL  ' + x for x in problems) if problems else 'PASS  scanning page: 4 languages, 2 widths, clear, unclear, repeated and bad photos, by hand, Excel'); sys.exit(bool(problems))
