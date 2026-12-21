"""'Difficulty by Claude' card on bank.html#claude (bank-ai-claude.js, sql/172 + 173) in headless Chrome with invented numbers.
Admin: tiles, progress, level mix, subjects, recent batches, the start dialog (subjects, how many, model, limit, live estimate,
limit checks) → qb_rcl_start; stop; cancel running (asks first); refresh; the card keeps its element over a redraw of the tab;
a failed last send and a reached limit are shown. A subject teacher never sees the card. 4 languages, 360 px and 1280 px,
no JS errors, no raw keys, error text from the database escaped. Uses the fake data of check_bank_ai.py.
Usage: python3 portal/tests/ui/check_bank_claude.py [output folder]"""
import http.server, json, os, re, socketserver, sys, threading
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-bank-claude'
os.makedirs(OUT, exist_ok=True)
BASE_RPC = re.search(r'RPC = """(.*?)"""', open(os.path.join(HERE, 'check_bank_ai.py'), encoding='utf-8').read(), re.S).group(1)
RPC = BASE_RPC + """
const PANEL = (st) => ({ left_n: st === 'run' ? 18000 : 0, subjects: null, model: 'claude-haiku-5-5', cap: 10, chunk: 5000,
  stop_why: st === 'cap' ? 'cap' : null, started_at: '2026-12-20T18:00:00Z', last_at: '2026-12-20T18:05:00Z',
  last: st === 'run' ? { code: 500, body: JSON.stringify({ ok: false, error: 'boom <b>x</b>' }), err: null } : null,
  spent: st === 'cap' ? 10.02 : 0.83, avg_in: 504, avg_out: 199,
  prices: { 'claude-haiku-5-5': { in: 0.05, out: 0.25 }, 'claude-sonnet-5-5': { in: 1, out: 5 } },
  subj: [{ subject: 'ma', rated: 4200, open: st === 'run' ? 5000 : 0, left_n: 3300, e: 1300, m: 2100, h: 800, better: 0 },
         { subject: 'bio', rated: 900, open: 0, left_n: 4700, e: 280, m: 460, h: 160, better: 3 },
         { subject: 'huq', rated: 0, open: 0, left_n: 1564, e: 0, m: 0, h: 0, better: 0 }],
  batches: [{ id: 'b3', model: 'claude-haiku-5-5', n: 5000, status: st === 'run' ? 'open' : 'ended', saved: st === 'run' ? null : 4980, failed: st === 'run' ? null : 20, cost: st === 'run' ? 0 : 0.37, note: null, created_at: '2026-12-20T18:05:00Z', ended_at: null },
            { id: 'b2', model: 'claude-haiku-5-5', n: 100, status: 'ended', saved: 0, failed: 100, cost: 0, note: 'errored: <i>temperature</i> is deprecated', created_at: '2026-12-20T17:40:00Z', ended_at: '2026-12-20T17:42:00Z' }] });
Object.assign(window.__RPCFN, {
  qb_rcl_panel: () => { if (window.__ROLE !== 'admin') throw new Error('only an admin'); return PANEL(window.__RCL || 'idle'); },
  qb_rcl_start: (a) => { window.__RCL = 'run'; return { queued: a.p_n || 9564, left: 9564 }; },
  qb_rcl_stop: (a) => ({ open: 1, cancelled: !!a.p_cancel }),
  qb_rcl_refresh: () => true,
});
"""
FAKE = open(os.path.join(HERE, 'fake-supabase.js'), encoding='utf-8').read()
problems = []
class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
srv = socketserver.TCPServer(('127.0.0.1', 0), Quiet); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{port}/portal/'

def open_page(br, lang, role, width, state='idle'):
    ctx = br.new_context(viewport={'width': width, 'height': 900}, device_scale_factor=1, is_mobile=width <= 420, has_touch=width <= 420)
    ctx.add_init_script(f"window.__DATA = {{notifications: []}}; window.__ROLE = '{role}'; window.__RCL = '{state}'; localStorage.setItem('portal-lang', '{lang}'); localStorage.setItem('kq-ai-chat', '0');" + RPC)
    ctx.route(re.compile(r'https://cdn\.jsdelivr\.net/npm/@supabase/.*'), lambda r: r.fulfill(body=FAKE, content_type='application/javascript'))
    ctx.route(re.compile(r'https://fonts\.(googleapis|gstatic)\.com/.*'), lambda r: r.abort())
    ctx.route(re.compile(r'.*/portal/data/.*\.json.*'), lambda r: r.fulfill(body='{}', content_type='application/json'))
    ctx.route(re.compile(r'https://raw\.githubusercontent\.com/.*'), lambda r: r.fulfill(body='', content_type='text/plain'))
    p = ctx.new_page(); errs = []
    p.on('pageerror', lambda e: errs.append(str(e)))
    p.on('console', lambda m: m.type == 'error' and 'net::ERR' not in m.text and '404' not in m.text and errs.append(m.text))
    p.goto(BASE + 'bank.html#claude'); p.wait_for_timeout(900)
    return ctx, p, errs
def check(p, errs, label):
    if errs: problems.append(f'{label}: JS error {errs}')
    sw = p.evaluate('document.documentElement.scrollWidth'); vw = p.evaluate('innerWidth')
    if sw > vw + 1: problems.append(f'{label}: page is {sw}px wide on a {vw}px screen')
    txt = p.evaluate('document.body.innerText + [...document.querySelectorAll("[title],[aria-label]")].map(e => e.title + " " + (e.getAttribute("aria-label") || "")).join(" ")')
    raw = sorted(set(re.findall(r'\bqb_[a-z_]+\b', txt)) - {'qb_bridge'})
    if raw: problems.append(f'{label}: untranslated keys {raw}')
    if 'undefined' in txt or 'NaN' in txt or '[object' in txt: problems.append(f'{label}: "undefined", "NaN" or an object on the page')
    if p.locator('#aclCard b b, #aclCard i i i, .qb-acl-note i').count(): problems.append(f'{label}: HTML from the data was not escaped')
def expect(c, m):
    if not c: problems.append(m)
calls = lambda p, name: [c['a'] for c in (p.evaluate('window.__RPC') or []) if c['name'] == name]
js_click = lambda p, sel: p.eval_on_selector(sel, 'e => e.click()')

with sync_playwright() as pw:
    br = pw.chromium.launch(**({'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}))
    for lang in ('kaa', 'en', 'uz', 'ru'):
        for width in (360, 1280):
            L = f'{lang} {width}'
            ctx, p, errs = open_page(br, lang, 'admin', width)
            expect(p.locator('#aclCard').count() == 1, f'{L}: no Claude card for an admin')
            check(p, errs, f'idle {L}')
            card = p.locator('#aclCard')
            card.screenshot(path=f'{OUT}/card-idle-{lang}-{width}.png')
            txt = card.inner_text()
            expect('5,100' in txt.replace('\u00a0', ',').replace(' ', ',') or '5100' in txt.replace('\u00a0', '').replace(' ', '').replace(',', ''), f'{L}: rated count not shown: {txt[:200]!r}')
            expect(p.locator('#aclCard .qb-acl-mixbar .tk').count() == 2 and p.locator('#aclCard .qb-acl-mixbar i').count() == 3, f'{L}: level mix bar')
            expect(p.locator('#aclCard [data-acl=stop]').count() == 0 and p.locator('#aclCard [data-acl=cancel]').count() == 0, f'{L}: stop/cancel shown while idle')
            expect('temperature' in card.text_content() and p.locator('.qb-acl-note i').count() == 0, f'{L}: failed batch note missing or not escaped')
            # the start dialog
            js_click(p, '#aclCard [data-acl=go]'); p.wait_for_timeout(300); check(p, errs, f'dialog {L}')
            dl = p.locator('dialog.qb-dlg')
            expect(dl.locator('input[name=sj]').count() == 3 and dl.locator('input[name=model]').count() == 2, f'{L}: dialog subjects/models')
            s1 = p.inner_text('#aclSum')
            expect('9' in s1 and '$' in s1, f'{L}: no estimate {s1!r}')
            dl.screenshot(path=f'{OUT}/dialog-{lang}-{width}.png')
            js_click(p, 'dialog.qb-dlg input[name=sj][value=huq]'); js_click(p, 'dialog.qb-dlg input[name=sj][value=bio]'); p.wait_for_timeout(150)
            expect(not p.is_checked('dialog.qb-dlg input[name=all]'), f'{L}: "all" should untick')
            js_click(p, 'dialog.qb-dlg input[name=model][value=claude-sonnet-5-5]'); p.wait_for_timeout(100)
            s2 = p.inner_text('#aclSum')
            expect(s2 != s1, f'{L}: estimate did not follow the choices')
            p.fill('dialog.qb-dlg input[name=cap]', '0'); js_click(p, 'dialog.qb-dlg [data-ok]'); p.wait_for_timeout(250)
            expect(not calls(p, 'qb_rcl_start') and p.locator('dialog.qb-dlg .ask-err:not([hidden])').count() == 1, f'{L}: a 0 limit was accepted')
            p.fill('dialog.qb-dlg input[name=cap]', '15'); js_click(p, 'dialog.qb-dlg input[name=model][value=claude-haiku-5-5]'); js_click(p, 'dialog.qb-dlg input[name=n][value="2000"]')
            js_click(p, 'dialog.qb-dlg [data-ok]'); p.wait_for_timeout(500)
            expect(calls(p, 'qb_rcl_start')[-1:] == [{'p_subjects': ['ma'], 'p_n': 2000, 'p_model': 'claude-haiku-5-5', 'p_cap': 15}], f'{L}: start sent {calls(p, "qb_rcl_start")[-1:]}')
            # running: the card redraws itself, shows the failed send, stop and cancel
            p.evaluate('ACL.load()'); p.wait_for_timeout(400); check(p, errs, f'run {L}')
            card.screenshot(path=f'{OUT}/card-run-{lang}-{width}.png')
            expect(p.locator('#aclCard .qb-acl-pill.run').count() == 1, f'{L}: running pill')
            expect('boom' in card.inner_text() and p.locator('#aclCard .qb-acl-warn b').count() == 0, f'{L}: failed send not shown / not escaped')
            el = p.evaluate_handle("document.getElementById('aclCard')")
            p.evaluate('viewAiClaude()'); p.wait_for_timeout(500)
            expect(p.evaluate('e => e === document.getElementById("aclCard") && e.isConnected', el), f'{L}: card element not kept over a redraw')
            js_click(p, '#aclCard [data-acl=stop]'); p.wait_for_timeout(250)
            expect(calls(p, 'qb_rcl_stop')[-1:] == [{'p_cancel': False}], f'{L}: stop')
            n0 = len(calls(p, 'qb_rcl_stop'))
            js_click(p, '#aclCard [data-acl=cancel]'); p.wait_for_timeout(250)
            expect(len(calls(p, 'qb_rcl_stop')) == n0, f'{L}: cancel without asking')
            js_click(p, 'dialog.ask button[value="1"]'); p.wait_for_timeout(300)
            expect(calls(p, 'qb_rcl_stop')[-1:] == [{'p_cancel': True}], f'{L}: cancel running')
            js_click(p, '#aclCard [data-acl=refresh]'); p.wait_for_timeout(250)
            expect(calls(p, 'qb_rcl_refresh'), f'{L}: refresh')
            ctx.close()
            # the money limit reached
            ctx, p, errs = open_page(br, lang, 'admin', width, 'cap')
            expect(p.locator('#aclCard .qb-acl-pill.cap').count() == 1 and p.locator('#aclCard .qb-acl-cap.hot').count() == 1, f'{L}: limit state')
            check(p, errs, f'cap {L}')
            if width == 1280 and lang == 'en': p.locator('#aclCard').screenshot(path=f'{OUT}/card-cap-en.png')
            ctx.close()
    # a subject teacher never sees the card
    ctx, p, errs = open_page(br, 'en', 'teacher', 1280)
    expect(p.locator('#aclCard').count() == 0 and not calls(p, 'qb_rcl_panel'), 'teacher: Claude card shown or read')
    if errs: problems.append(f'teacher: JS error {errs}')
    ctx.close(); br.close()
srv.shutdown()
print('\n'.join(problems) if problems else 'PASS  Claude difficulty card: tiles, mix, subjects, batches, dialog + estimate + limit checks, start, stop, cancel, refresh, kept over redraw, limit state, teacher view, 4 languages, 2 widths')
sys.exit(1 if problems else 0)
