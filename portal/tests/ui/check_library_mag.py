"""«Jıldırım» in the library (portal/library.html#jildirim, sql/183) in headless Chrome with fake-supabase.js and invented people.
Checks: shelf, one issue (wall of copies, actions per state), hand out (loan, classroom, gift), print run (new issue, old copies, the
100 rule), history, stickers (24 a sheet), QR address, student view without names, the page without sql/183, 4 languages, 360/1280 px.
Usage: python3 portal/tests/ui/check_library_mag.py [output folder]"""
import http.server, json, os, re, socketserver, sys, threading
from datetime import date, timedelta
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-library-mag'; os.makedirs(OUT, exist_ok=True)
FAKE = open(os.path.join(HERE, 'fake-supabase.js'), encoding='utf-8').read()
D = lambda n: (date.today() + timedelta(days=n)).isoformat()
problems = []
def expect(c, m):
    if not c: problems.append(m)

ISS = [{'no': 5, 'pub': '2026-12-01', 'pages': 52, 'cover': None, 'read': None, 'color': '#0b2a6b', 'shown': False}] + [
  {'no': n, 'pub': p, 'pages': g, 'cover': f'/photos/jildirim/jildirim-{n}.webp', 'read': f'/jildirim/#n{n}', 'color': c, 'shown': True}
  for n, p, g, c in ((4, '2026-04-01', 50, '#2f9e3a'), (3, '2025-03-01', 64, '#e8890c'), (2, '2024-06-01', 50, '#2563c9'), (1, '2024-02-01', 42, '#0f4a3c'))]
COP, i = [], 0
def cp(no, n, st, **k):
    global i; i += 1; COP.append({'id': i, 'no': no, 'copy': n, 'b': 10 + no, 'st': st, 'since': D(-3), **k})
for n in range(1, 26):
    if n < 3: cp(5, n, 'archive')
    elif n == 5: cp(5, n, 'loan', who='Testova Aygúl', cls='9-A', due=D(-2))
    elif n == 6: cp(5, n, 'loan', who='SINAQOV BEKZAT', cls='10-B', due=D(2))
    elif n in (7, 8, 9): cp(5, n, 'class', who=['9-A', '10-A', '11-A'][n - 7], cls=['9-A', '10-A', '11-A'][n - 7])
    elif n in (10, 11, 12): cp(5, n, 'gift', who=['Avtorov Mısal', 'Qonaqova Sulıw', 'Demewshi Kárxana'][n - 10])
    elif n == 13: cp(5, n, 'lost', who='Joytıwshıev Mısal', cls='8-A')
    else: cp(5, n, 'shelf')
cp(4, 1, 'archive'); cp(4, 2, 'shelf'); cp(3, 1, 'archive'); cp(2, 1, 'archive')
BAT = [{'id': 15, 'no': 5, 'kind': 'print', 'on': D(-3), 'n': 25, 'cost': 100, 'cur': 'USD', 'note': 'Mısal demewshi'}] + [{'id': 10 + n, 'no': n, 'kind': 'found', 'on': D(-3), 'n': k, 'cost': None, 'cur': 'USD', 'note': None} for n, k in ((4, 2), (3, 1), (2, 1))]
LIBHOME = {'lib': True, 'issues': ISS, 'copies': COP, 'batches': BAT, 'classes': ['8-A', '9-A', '10-A', '10-B', '11-A']}
STUHOME = {'lib': False, 'issues': [{**{k: v for k, v in x.items() if k != 'shown'}, 'shelf': 1 if x['no'] == 4 else 0} for x in ISS if x['shown']], 'mine': [{'no': 4, 'copy': 3, 'due': D(1), 'since': D(-2)}]}
RPC = r"""
window.__RPCFN = (function () { const role = window.__ROLE; return {
  lib_is_librarian: () => role !== 'student', lib_my_student: () => role === 'student' ? 's-1' : null, lib_avail: () => [], member_cards: () => [],
  lib_mag_home: () => window.__NOSQL ? { __error: { message: 'Could not find the function public.lib_mag_home', code: 'PGRST202' } } : role === 'student' ? window.__STU : window.__LIB,
  lib_mag_history: () => [{ what: 'loan', who: 'Testova Aygúl', cls: '9-A', due: '2026-12-21', at: '2026-12-18T06:00:00Z', by: 'Kitapxanashı Mısal' }, { what: 'added', at: '2026-12-17T06:00:00Z', by: 'Kitapxanashı Mısal' }],
  lib_mag_give: (a) => window.__GIVEERR ? { __error: { message: 'the last copy stays at school' } } : a.p_items.length, lib_mag_set: (a) => a.p_ids.length, lib_mag_extend: () => 1, lib_mag_issue_save: (a) => a.p.no,
  lib_mag_print: (a) => ({ batch: 99, from: 1, to: a.p_n }), lib_mag_print_undo: () => null,
  lib_readers: () => [{ kind: 'student', id: 's-9', name: 'MISALOVA DILNAZA', cls: '8-A' }, { kind: 'staff', id: 'u-t9', name: 'Ustazova Zarina', cls: null }] }; })();"""

class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), Quiet); threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{srv.server_address[1]}/portal/library.html'

def page(br, h, lang='en', role='teacher', width=1280, theme='light', extra=''):
    ctx = br.new_context(viewport={'width': width, 'height': 900}, is_mobile=width <= 420, has_touch=width <= 420)
    data = json.dumps({'notifications': [], 'library_books': [], 'library_loans': [], 'library_requests': [], 'library_staff': []})
    ctx.add_init_script(f"window.__DATA = {data}; window.__ROLE = '{role}'; window.__LIB = {json.dumps(LIBHOME)}; window.__STU = {json.dumps(STUHOME)}; localStorage.setItem('portal-lang', '{lang}'); localStorage.setItem('kq-theme', '{theme}'); window.print = () => {{ window.__PRINTED = 1; }}; {extra}" + RPC)
    ctx.route(re.compile(r'https://cdn\.jsdelivr\.net/npm/@supabase/.*'), lambda r: r.fulfill(body=FAKE, content_type='application/javascript'))
    ctx.route(re.compile(r'https://fonts\.(googleapis|gstatic)\.com/.*'), lambda r: r.abort())
    p = ctx.new_page(); errs = []
    p.on('pageerror', lambda e: errs.append(str(e))); p.on('console', lambda m: m.type == 'error' and 'net::ERR' not in m.text and errs.append(m.text))
    p.goto(BASE + '#' + h); p.wait_for_timeout(600)
    return ctx, p, errs
def check(p, errs, label):
    if errs: problems.append(f'{label}: JS error {errs}')
    sw, vw = p.evaluate('[document.documentElement.scrollWidth, innerWidth]')
    if sw > vw + 1: problems.append(f'{label}: page is {sw}px wide on a {vw}px screen')
    raw = sorted(set(re.findall(r'\bl[bm]_[a-z_0-9]+\b', p.evaluate('document.body.innerText'))))
    if raw: problems.append(f'{label}: untranslated keys {raw}')
rpcs = lambda p, n: p.evaluate(f'(window.__RPC || []).filter(x => x.name === "{n}").map(x => x.a)')

with sync_playwright() as pw:
    br = pw.chromium.launch(**({'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}))
    for lang in ('kaa', 'en', 'uz', 'ru'):
        for width in (360, 1280):
            for h in ('jildirim', 'jildirim-5'):
                ctx, p, errs = page(br, h, lang, width=width); check(p, errs, f'{h} {lang} {width}')
                if h == 'jildirim-5': p.click('[data-id="14"]'); p.wait_for_timeout(100); check(p, errs, f'bar {lang} {width}')
                p.screenshot(path=f'{OUT}/{h}-{lang}-{width}.png', full_page=True)
                for b, nm in (('#mGive', 'give'), ('#mPrint', 'print'), ('#mStick', 'stick')):
                    if h == 'jildirim':
                        p.click(b); p.wait_for_timeout(250); check(p, errs, f'{nm} {lang} {width}')
                        o = p.evaluate("(() => { const d = document.querySelector('dialog[open]'); return d.scrollWidth - d.clientWidth; })()")
                        if o > 1: problems.append(f'{nm} {lang} {width}: dialog scrolls sideways by {o}px')
                        p.screenshot(path=f'{OUT}/{nm}-{lang}-{width}.png'); p.keyboard.press('Escape'); p.wait_for_timeout(120)
                ctx.close()
            ctx, p, errs = page(br, 'jildirim', lang, 'student', width); check(p, errs, f'student {lang} {width}')
            p.screenshot(path=f'{OUT}/student-{lang}-{width}.png', full_page=True); ctx.close()

    # shelf and one issue
    ctx, p, errs = page(br, 'jildirim')
    expect(len(p.query_selector_all('.lm-card')) == 5, 'shelf: 5 issues expected')
    expect('Sinaqov Bekzat' in p.inner_text('#view') or 'Sınaqov Bekzat' in p.inner_text('#view'), 'who has a copy: names in CAPITALS should be written normally')
    first = p.query_selector('.lm-out'); expect('late' in first.get_attribute('class') and 'J5-05' in first.inner_text(), 'who has a copy: the late one should be first')
    p.click('.lm-out [data-back="5"]'); p.wait_for_timeout(300)
    expect(rpcs(p, 'lib_mag_set') == [{'p_ids': [5], 'p_to': 'shelf'}], f'take back wrong: {rpcs(p, "lib_mag_set")}')
    p.click('.lm-card-l[href="#jildirim-5"]'); p.wait_for_timeout(300)
    expect(len(p.query_selector_all('.lm-copy')) == 25, 'wall: 25 copies expected')
    expect('$4 each' in p.inner_text('.lm-runs'), 'print run: cost per copy should be $4')
    expect(p.query_selector('[data-undo]') is None, 'print run: a used run must have no remove button')
    p.click('[data-id="1"]'); p.wait_for_timeout(100)
    expect(p.query_selector('#mBar [data-do="give"]') is None and p.query_selector('#mBar [data-do="unlock"]') is not None, 'archive copy: locked, only "unlock"')
    p.click('[data-id="14"]'); p.wait_for_timeout(100)
    expect(p.query_selector('#mBar [data-do="give"]') is None and 'different states' in p.inner_text('#mBar'), 'mixed selection: no hand-out')
    p.click('#mBar [data-do="clear"]'); p.wait_for_timeout(100); expect(not p.is_visible('#mBar'), 'clear: the bar should go away')
    # give two chosen copies away: a teacher from the list and a typed name
    p.click('[data-id="14"]'); p.click('[data-id="15"]'); p.click('#mBar [data-do="give"]'); p.wait_for_timeout(200)
    p.click('.lm-kinds label:nth-child(3)'); p.wait_for_timeout(100)
    expect(not p.is_visible('#gDue'), 'gift: no return date')
    p.fill('#gQ', 'ust'); p.wait_for_timeout(400); p.click('#gRes [data-i="1"]'); p.fill('#gQ', 'Demewshi Mısal'); p.wait_for_timeout(400); p.click('#gRes [data-other]')
    p.screenshot(path=f'{OUT}/give-two-en.png')
    p.click('#gSave'); p.wait_for_timeout(300)
    expect(rpcs(p, 'lib_mag_give') == [{'p_kind': 'gift', 'p_items': [{'copy': 14, 'profile': 'u-t9'}, {'copy': 15, 'name': 'Demewshi Mısal', 'cls': None}], 'p_due': None, 'p_note': None}], f'gift wrong: {rpcs(p, "lib_mag_give")}')
    # loan: nobody chosen → error; a pupil → copy + date
    p.click('#mGive'); p.wait_for_timeout(200); p.click('#gSave'); p.wait_for_timeout(150)
    expect(p.is_visible('#gErr') and len(rpcs(p, 'lib_mag_give')) == 1, 'hand out without a person should show an error')
    p.fill('#gQ', 'mis'); p.wait_for_timeout(400); p.click('#gRes [data-i="0"]'); p.click('[data-days="7"]'); p.click('#gSave'); p.wait_for_timeout(300)
    g = rpcs(p, 'lib_mag_give')[-1]; expect(g['p_kind'] == 'loan' and g['p_items'] == [{'copy': 3, 'student': 's-9'}] and g['p_due'] == D(7), f'loan wrong: {g}')
    # classrooms
    p.click('#mGive'); p.wait_for_timeout(200); p.click('.lm-kinds label:nth-child(2)'); p.click('[data-cls="9-A"]'); p.click('[data-cls="11-A"]'); p.click('#gSave'); p.wait_for_timeout(300)
    g = rpcs(p, 'lib_mag_give')[-1]; expect(g['p_kind'] == 'class' and [x['cls'] for x in g['p_items']] == ['9-A', '11-A'] and g['p_due'] is None, f'classroom wrong: {g}')
    # history of one copy
    p.click('[data-id="5"]'); p.click('#mBar [data-do="history"]'); p.wait_for_timeout(300)
    expect(len(p.query_selector_all('.lm-hist li')) == 2, 'history: 2 lines expected'); p.screenshot(path=f'{OUT}/history-en.png'); check(p, errs, 'history')
    p.keyboard.press('Escape'); p.wait_for_timeout(100); ctx.close()

    # print run: new issue 6, the 100 rule, then old copies of issue 1
    ctx, p, errs = page(br, 'jildirim')
    p.click('#mPrint'); p.wait_for_timeout(200)
    expect(p.input_value('dialog [name=no]') == '6', 'new issue: next number should be 6')
    p.fill('dialog [name=pub]', '2027-03'); p.fill('dialog [name=n]', '30'); p.fill('dialog [name=cost]', '90'); p.wait_for_timeout(100)
    expect('J6-01 – J6-30' in p.inner_text('#pPrev') and '$3 each' in p.inner_text('#pPrev'), f'print preview wrong: {p.inner_text("#pPrev")}')
    p.fill('dialog [name=n]', '100'); expect(p.is_visible('#pWarn'), '100 copies: the law note should show'); p.fill('dialog [name=n]', '30'); expect(not p.is_visible('#pWarn'), '30 copies: no law note')
    p.click('#pSave'); p.wait_for_timeout(300)
    s, r = rpcs(p, 'lib_mag_issue_save'), rpcs(p, 'lib_mag_print')
    expect(s and s[0]['p']['no'] == 6 and s[0]['p']['pub'] == '2027-03-01' and s[0]['p']['shown'] is False, f'new issue wrong (must start hidden): {s}')
    expect(r and r[0]['p_no'] == 6 and r[0]['p_n'] == 30 and r[0]['p_archive'] == 2 and r[0]['p_cost'] == 90 and r[0]['p_kind'] == 'print', f'print run wrong: {r}')
    p.goto(BASE + '#jildirim'); p.wait_for_timeout(200); p.click('[data-add="1"]'); p.wait_for_timeout(200); p.click('#pSave'); p.wait_for_timeout(300)
    r = rpcs(p, 'lib_mag_print')[-1]; expect(r['p_no'] == 1 and r['p_kind'] == 'found' and r['p_n'] == 1 and r['p_archive'] == 1 and r['p_cost'] is None, f'old copies wrong: {r}')
    check(p, errs, 'print run'); ctx.close()

    # the database says no: a clear sentence, the form stays open
    ctx, p, errs = page(br, 'jildirim', extra='window.__GIVEERR = 1;')
    p.click('#mGive'); p.wait_for_timeout(200); p.fill('#gQ', 'Mısal Adam'); p.click('#gSave'); p.wait_for_timeout(300)
    expect('must stay at school' in p.inner_text('#toasts') and p.query_selector('dialog[open]') is not None, 'last copy: message or open form missing'); ctx.close()

    # stickers: 23 copies of issue 5 at school… from place 5 → 2 sheets; QR address opens the copy
    ctx, p, errs = page(br, 'jildirim-5')
    p.click('#mStick'); p.wait_for_timeout(200); p.fill('dialog [name=s]', '5'); p.click('dialog .dlg-actions .btn:not(.ghost)'); p.wait_for_timeout(300)
    n = len([c for c in COP if c['no'] == 5 and c['st'] not in ('gift', 'lost')])
    expect(p.evaluate('window.__PRINTED') == 1 and len(p.query_selector_all('#lmPrint .lm-stk')) == n and len(p.query_selector_all('#lmPrint section')) == 2, 'stickers: wrong number')
    p.pdf(path=f'{OUT}/stickers.pdf', format='A4', margin={'top': '0', 'bottom': '0', 'left': '0', 'right': '0'}, print_background=True); ctx.close()
    ctx, p, errs = page(br, 'j5-5'); expect(p.query_selector('dialog[open] .lm-code') is not None and 'J5-05' in p.inner_text('dialog[open]'), 'QR address should open copy J5-05'); ctx.close()

    # student: no names, no buttons, own copy; the QR address shows nothing private
    ctx, p, errs = page(br, 'j5-5', role='student'); tx = p.inner_text('main')
    expect(len(p.query_selector_all('.lm-card')) == 4 and 'J4-03' in tx and 'Testova' not in tx and p.query_selector('#mGive') is None and p.query_selector('dialog[open]') is None, 'student view wrong'); ctx.close()
    # the librarian's guide: one A4 page, every picture there, nothing cut off
    ctx, p, errs = page(br, 'jildirim'); expect(p.get_attribute('#mGuide', 'href') == 'mag-guide.html', 'guide button missing'); p.click('#mGuide'); p.wait_for_timeout(500)
    expect(p.evaluate("[...document.images].every(i => i.naturalWidth > 0)"), 'guide: a picture is missing'); p.pdf(path=f'{OUT}/guide.pdf', prefer_css_page_size=True, print_background=True)
    expect(len(re.findall(rb'/Type\s*/Page\b', open(f'{OUT}/guide.pdf', 'rb').read())) == 1, 'guide: must print on one page'); p.emulate_media(media='print')
    expect(p.evaluate("(() => { const g = document.querySelector('.gd-page'); return g.scrollHeight - g.clientHeight; })()") <= 0, 'guide: text is cut off on paper'); check(p, errs, 'guide'); ctx.close()
    ctx, p, errs = page(br, 'jildirim', width=360); p.goto(BASE.replace('library.html', 'mag-guide.html')); p.wait_for_timeout(300); check(p, errs, 'guide phone'); p.screenshot(path=f'{OUT}/guide-360.png', full_page=True); ctx.close()
    # sql/183 not run yet: the library works, no tab
    ctx, p, errs = page(br, 'books', extra='window.__NOSQL = 1;')
    expect(p.query_selector('#tabs a[href="#jildirim"]') is None and p.query_selector('#fQ') is not None, 'without sql/183 the tab must be hidden and the catalogue must work'); ctx.close()
    ctx, p, errs = page(br, 'jildirim-5', theme='dark'); p.screenshot(path=f'{OUT}/dark-issue.png', full_page=True); p.goto(BASE + '#jildirim'); p.wait_for_timeout(300); p.screenshot(path=f'{OUT}/dark-shelf.png', full_page=True); ctx.close()
    br.close()
print('\n'.join(problems) if problems else f'ALL PASSED (magazine). Screenshots: {OUT}')
sys.exit(1 if problems else 0)
