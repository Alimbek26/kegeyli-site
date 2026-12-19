"""Admission requests (portal/admission.html, sql/146) in headless Chrome with fake-supabase.js and invented people.
Checks: list, tiles, search, filter, status, note, add by hand, refusals in plain words, Excel, delete, teachers sent away, 4 languages at 360 and 1280 px.
Usage: python3 portal/tests/ui/check_admission.py [output folder]"""
import http.server, json, os, sys, threading, zipfile
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-admission'; os.makedirs(OUT, exist_ok=True)
FAKE = open(os.path.join(HERE, 'fake-supabase.js'), encoding='utf-8').read(); problems = []
def ok(c, what):
    print(('PASS  ' if c else 'FAIL  ') + what); c or problems.append(what)
RPC = r"""
(function () {
  const N = ['Sınaqov Bekzat Mısal ulı', 'Testova Aygúl', 'Mısalov Arslan', 'Úlgieva Gúlnara', 'Sınaqova Dilnaz', 'Testov Marat', 'Mısalova Uzaqfamiliyalıqızı Aysánem Berdimuratovna'], S = ['new', 'new', 'contacted', 'review', 'accepted', 'rejected', 'new'];
  const DB = window.__IK = { sent: [], l: [], log: {} }, now = '2026-12-18T05:20:00Z', bad = (e) => ({ ok: false, error: e });
  if (window.__SEED) N.forEach((n, i) => { DB.l.unshift({ id: i + 1, code: 'K7QM2XP' + 'ABCDEFG'[i], at: now, upd: now, student: n, phone: i === 4 ? '900000001' : '+99890000000' + (i + 1), grade: i % 2 ? 7 : 5, message: i ? '' : 'Qashan imtihan boladı?\n<b>x</b>', lang: 'uz', source: 'website', status: S[i], notes: 0 }); DB.log[i + 1] = [{ at: now, who: '', action: 'sent', details: '' }]; });
  window.__RPCFN = { ik_desk: ({ p_action: a, p_req: q }) => { DB.sent.push([a, q]);
    if (window.__FAIL) return { __error: { message: 'Failed to fetch' } };
    if (a === 'list') return { ok: true, items: DB.l };
    if (a === 'add') { if (q.student.trim().length < 3) return bad('student'); if (q.phone.replace(/\D/g, '').length < 9) return bad('phone'); if (!q.grade) return bad('grade');
      const id = DB.l.length + 1; DB.l.unshift({ id, code: 'ZZZZ2222', at: now, upd: now, student: q.student, phone: q.phone, grade: +q.grade, message: q.message, lang: 'kaa', source: 'staff', status: 'new', notes: 0 }); DB.log[id] = [{ at: now, who: 'Admin Mısal', action: 'added', details: '' }]; return { ok: true, id, code: 'ZZZZ2222' }; }
    const o = DB.l.find(x => x.id === +q.id); if (!o) return bad('found'); const L = DB.log[o.id];
    if (a === 'status' && q.status !== o.status) { L.unshift({ at: now, who: 'Admin Mısal', action: 'status', details: o.status + '>' + q.status }); o.status = q.status; }
    if (a === 'note') { if (!q.text.trim()) return bad('note'); L.unshift({ at: now, who: 'Admin Mısal', action: 'note', details: q.text }); o.notes++; }
    if (a === 'delete') { DB.l = DB.l.filter(x => x !== o); return { ok: true }; }
    return { ok: true, item: o, log: L }; } };
})();"""
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
SITE = f'http://127.0.0.1:{srv.server_address[1]}/'
def open_page(br, hash_='', lang='kaa', role='admin', width=1280, seed=True, scheme='light', fail=False):
    ctx = br.new_context(viewport={'width': width, 'height': 900}, color_scheme=scheme, accept_downloads=True)
    ctx.route('**/supabase-js*', lambda r: r.fulfill(body=FAKE, content_type='text/javascript'))
    ctx.add_init_script(f"window.__ROLE={json.dumps(role)};window.__SEED={json.dumps(seed)};window.__FAIL={json.dumps(fail)};window.__DATA={{}};localStorage.setItem('portal-lang',{json.dumps(lang)});"); ctx.add_init_script(RPC)
    p = ctx.new_page(); errs = []
    p.on('pageerror', lambda e: errs.append(str(e)))
    p.on('console', lambda m: m.type == 'error' and 'net::ERR' not in m.text and '404' not in m.text and errs.append(m.text))
    p.goto(SITE + 'portal/admission.html' + hash_); p.wait_for_timeout(500)
    return ctx, p, errs

with sync_playwright() as pw:
    br = pw.chromium.launch(**({'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}))
    ctx, p, errs = open_page(br, seed=False); ok('Ele arza joq' in p.inner_text('#view') and p.locator('#iXls').count() == 0, 'empty list'); ctx.close()
    ctx, p, errs = open_page(br, fail=True); ok(p.locator('#again').count() == 1, 'no connection: a button to try again'); ctx.close()
    ctx, p, errs = open_page(br); rows = lambda: p.locator('.ik-row').count()
    ok(rows() == 7 and p.inner_text('[data-st="new"] b') == '3', 'all requests and the numbers'); p.screenshot(path=f'{OUT}/list.png', full_page=True)
    p.click('[data-st="new"]'); ok(rows() == 3, 'a tile filters'); p.click('[data-st="new"]'); ok(rows() == 7, 'and shows all again')
    for q, n in (('sinaqov', 2), ('gulnara', 1), ('90 000 00 02', 1), ('k7qm-2xpc', 1), ('zzz', 0)): p.fill('#iQ', q); ok(rows() == n, f'search: {q}')
    p.click('#iClear'); ok(rows() == 7, 'clear the filters'); p.select_option('#iG', '7'); ok(rows() == 3, 'grade filter')
    with p.expect_download() as dl: p.click('#iXls')
    f = f'{OUT}/list.xlsx'; dl.value.save_as(f); x = zipfile.ZipFile(f).read('xl/worksheets/sheet1.xml').decode(); ok('Testova Aygúl' in x and 'Mısalov Arslan' not in x and '+998 90 000 00 02' in x, 'Excel has the filtered list')
    p.select_option('#iG', ''); p.click('.ik-row[href="#a1"]'); p.wait_for_selector('.ik-steps')
    ok(p.get_attribute('.or-head a.btn', 'href') == 'tel:+998900000001' and '<b>x</b>' in p.inner_text('.ik-msg') and p.locator('.ik-msg b').count() == 0, 'call button; the message is shown as plain text')
    ok('Sınaqova Dilnaz' in p.inner_text('.ik-cols'), 'another child from the same phone, however it was written')
    p.fill('#oTx', 'Anası menen sóylestik'); p.click('[data-s="contacted"]'); p.wait_for_timeout(250)
    ok(p.get_attribute('[data-s="contacted"]', 'aria-pressed') == 'true' and p.locator('.ik-log li').count() == 2 and p.input_value('#oTx') == 'Anası menen sóylestik', 'status saved, the half-written note is kept')
    p.click('#oNote button'); p.wait_for_timeout(250); ok('Anası menen' in p.inner_text('.ik-log') and 'Admin Mısal' in p.inner_text('.ik-log') and p.input_value('#oTx') == '', 'note saved with the name'); p.screenshot(path=f'{OUT}/one.png', full_page=True)
    p.click('#oNote button'); p.wait_for_timeout(200); ok('Belgi bos' in p.inner_text('#toasts'), 'an empty note: said in words')
    p.click('#oDel'); p.click('dialog [data-x]'); ok(p.evaluate('window.__IK.l.length') == 7, 'cancel deletes nothing'); p.click('#oDel'); p.click('dialog [type=submit]'); p.wait_for_timeout(400); ok(rows() == 6 and not p.evaluate('location.hash'), 'deleted, back to the list')
    p.click('#iAdd'); p.click('dialog [type=submit]'); p.wait_for_timeout(150); ok('atın jazıń' in p.inner_text('#toasts'), 'add: a name is needed')
    p.fill('#nS', 'Jańaev Sınaq'); p.fill('#nP', '90 111 22 33'); p.select_option('#nG', '7'); p.screenshot(path=f'{OUT}/add.png'); p.click('dialog [type=submit]'); p.wait_for_selector('.ik-steps'); ok('Jańaev Sınaq' in p.inner_text('h1') and 'tel:+998901112233' == p.get_attribute('.or-head a.btn', 'href'), 'added by hand')
    p.evaluate("location.hash = '#a99'"); p.wait_for_timeout(300); ok('tabılmadı' in p.inner_text('#view'), 'a request that is gone'); ok(not errs, f'no errors {errs}')
    ok(p.locator('#nav a[href="admission.html"]').count() > 0, 'in the menu'); ctx.close()
    for role in ('teacher', 'student'):
        ctx, p, _ = open_page(br, role=role); p.wait_for_timeout(400); ok('admission.html' not in p.url and p.evaluate('(window.__IK ? window.__IK.sent.length : 0)') == 0, f'a {role} is sent away'); ctx.close()
    for lang in ('kaa', 'en', 'uz', 'ru'):
        for w in (360, 1280):
            ctx, p, errs = open_page(br, lang=lang, width=w, scheme='dark' if lang == 'ru' else 'light'); bad = []
            for h in ('', '#a1', '#a7'):
                p.evaluate('h => { location.hash = h; }', h); p.wait_for_timeout(300)
                if p.evaluate('document.documentElement.scrollWidth > innerWidth'): bad.append((h, 'wide'))
                if 'ik_' in p.inner_text('#view'): bad.append((h, 'label'))
                cut = p.evaluate("[...document.querySelectorAll('#view button, #view .or-badge')].filter(e => e.scrollWidth > e.clientWidth + 2).map(e => e.textContent)")
                if cut: bad.append((h, cut))
                if w == 360 or lang == 'ru': p.screenshot(path=f'{OUT}/{lang}-{w}-{h.strip("#") or "list"}.png', full_page=True)
            ok(not bad and not errs, f'{lang} {w} px {bad} {errs}'); ctx.close()
    br.close()
print('\nProblems:', problems or 'none'); sys.exit(bool(problems))
