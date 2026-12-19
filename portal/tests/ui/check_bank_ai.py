"""AI check tab (bank.html#ai, bank-ai.js, sql/128) in headless Chrome with invented questions (the repository is public).
Admin: machines (online / offline), queue with progress and time left, results by subject, the four filters, subject filter,
cards with the key and the AI's pick, "key changed since", reasoning, "show more". A teacher has no AI tab and #ai shows the bank.
4 languages, 360 px and 1280 px, no JS errors, no raw keys, question HTML escaped.
Usage: python3 portal/tests/ui/check_bank_ai.py [output folder]"""
import http.server, json, os, re, socketserver, sys, threading
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-bank-ai'
os.makedirs(OUT, exist_ok=True)
RPC = """
const SJ = ['ma', 'fiz', 'kim', 'bio', 'en', 'tar', 'geo', 'ona', 'uzb', 'rus', 'huq'];
const row = (i, kind) => ({ id: 70 + i, model: 'sample-model:9b', worker: 'laptop-a', model_answer: kind === 'none' ? null : kind === 'agree' ? 1 : 2, bank_answer: 1,
  answer_now: i === 1 ? 3 : 1, agrees: kind === 'none' ? null : kind === 'agree', seconds: 50 + i, tokens: 1000 + i, checked_at: '2026-12-19T12:00:00Z',
  status: 'ok', lang: 'uz', prompt: i + ' + ' + i + ' = ? <b>x</b>', options: ['1', '2', '<i>3</i>', '4'], image: null, subject: 'ma', pos: i, topic: 'Sample <u>topic</u>',
  reply: 'thinking <script>x</script>... ANSWER: C' });
window.__RPCFN = {
  qb_access: () => window.__ROLE === 'admin' ? SJ.map(s => ({ subject: s, lang: '' })) : [{ subject: 'ma', lang: '' }],
  qb_overview: () => [], qb_list: () => [],
  qb_ai_overview: () => ({ now: '2026-12-19T12:10:00Z', bank: 500, last_hour: 60,
    workers: [{ name: 'laptop-a', active: true, online: true, last_seen: '2026-12-19T12:09:50Z', taken: 3, done_24h: 120, tok_s: 57.2 },
              { name: 'school-pc', active: true, online: false, last_seen: null, taken: 0, done_24h: 0, tok_s: null }],
    queue: [{ model: 'sample-model:9b', waiting: 240, taken: 3, done: 120, failed: 1 }],
    subjects: [{ subject: 'ma', agree: 110, differ: 4, none: 6, secs: 61 }, { subject: 'fiz', agree: 0, differ: 0, none: 0, secs: null }] }),
  qb_ai_list: (a) => { const k = a.p_kind === 'all' ? 'differ' : a.p_kind;
    if (a.p_offset >= 40) return []; return Array.from({ length: a.p_offset ? 10 : 30 }, (_, i) => row(i + 1 + a.p_offset, k)); }
};"""
FAKE = open(os.path.join(HERE, 'fake-supabase.js'), encoding='utf-8').read()
DATA = {'notifications': []}
problems = []
class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
srv = socketserver.TCPServer(('127.0.0.1', 0), Quiet); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{port}/portal/'

def open_page(br, lang, role, width):
    ctx = br.new_context(viewport={'width': width, 'height': 860}, device_scale_factor=1, is_mobile=width <= 420, has_touch=width <= 420)
    ctx.add_init_script(f"window.__DATA = {json.dumps(DATA)}; window.__ROLE = '{role}'; localStorage.setItem('portal-lang', '{lang}');" + RPC)
    ctx.route(re.compile(r'https://cdn\.jsdelivr\.net/npm/@supabase/.*'), lambda r: r.fulfill(body=FAKE, content_type='application/javascript'))
    ctx.route(re.compile(r'https://fonts\.(googleapis|gstatic)\.com/.*'), lambda r: r.abort())
    ctx.route(re.compile(r'.*/portal/data/.*\.json.*'), lambda r: r.fulfill(body='{}', content_type='application/json'))
    p = ctx.new_page(); errs = []
    p.on('pageerror', lambda e: errs.append(str(e)))
    p.on('console', lambda m: m.type == 'error' and 'net::ERR' not in m.text and '404' not in m.text and errs.append(m.text))
    p.goto(BASE + 'bank.html#ai'); p.wait_for_timeout(700)
    return ctx, p, errs
def check(p, errs, label):
    if errs: problems.append(f'{label}: JS error {errs}')
    sw = p.evaluate('document.documentElement.scrollWidth'); vw = p.evaluate('innerWidth')
    if sw > vw + 1: problems.append(f'{label}: page is {sw}px wide on a {vw}px screen')
    txt = p.evaluate('document.body.innerText + [...document.querySelectorAll("[placeholder],[title],[aria-label]")].map(e => (e.placeholder || "") + " " + e.title + " " + (e.getAttribute("aria-label") || "")).join(" ")')
    raw = sorted(set(re.findall(r'\bqb_[a-z_]+\b', txt)))
    if raw: problems.append(f'{label}: untranslated keys {raw}')
    if 'undefined' in txt or 'NaN' in txt: problems.append(f'{label}: "undefined" or "NaN" on the page')
    if p.locator('#view .qb-q i:not([class]), #view .qb-q u, #view .qb-p b, #view script').count(): problems.append(f'{label}: HTML from a question was not escaped')
def expect(c, m):
    if not c: problems.append(m)
calls = lambda p, name: [c['a'] for c in (p.evaluate('window.__RPC') or []) if c['name'] == name]

with sync_playwright() as pw:
    br = pw.chromium.launch(**({'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}))
    for lang in ('kaa', 'en', 'uz', 'ru'):
        for width in (360, 1280):
            L = f'{lang} {width}'
            ctx, p, errs = open_page(br, lang, 'admin', width); check(p, errs, f'overview {L}')
            expect(p.locator('#tabs a').count() == 6 and p.locator('#tabs a.on').get_attribute('href') == '#ai', f'{L}: tabs for an admin')
            expect(p.locator('.qb-ai-m').count() == 2 and p.locator('.qb-ai-dot.on').count() == 1, f'{L}: machines / online dots')
            expect('57.2' in p.inner_text('#view') and '33%' in p.inner_text('#view'), f'{L}: speed or progress missing')
            expect(p.locator('.qb-ai-grid p.muted.small').count() == 1 and '4' in p.inner_text('.qb-ai-grid p.muted.small'), f'{L}: time left (243 left at 60 an hour = 4 h)')
            expect(p.locator('.qb-ai-t tbody tr').count() == 2 and p.locator('.qb-ai-t td.bad').count() == 1, f'{L}: subject table')
            expect(p.locator('.qb-ai-c').count() == 30 and p.locator('.qb-ai-c >> nth=0').locator('li.ok').count() == 1 and p.locator('.qb-ai-c >> nth=0').locator('li.qb-sp-me').count() == 1, f'{L}: cards with key and pick')
            expect(p.locator('.qb-ai-c >> nth=0').locator('.qb-fixn').count() == 1 and p.locator('.qb-ai-c >> nth=1').locator('.qb-fixn').count() == 0, f'{L}: "key changed" only on the first card')
            expect(calls(p, 'qb_ai_list')[-1] == {'p_kind': 'differ', 'p_subject': None, 'p_limit': 30, 'p_offset': 0}, f'{L}: first list call {calls(p, "qb_ai_list")}')
            p.screenshot(path=f'{OUT}/ai-{lang}-{width}.png', full_page=width > 400)
            p.eval_on_selector('.qb-ai-r summary', 'e => e.click()'); p.wait_for_timeout(100)
            expect('ANSWER: C' in p.inner_text('.qb-ai-r >> nth=0'), f'{L}: reasoning not shown')
            p.eval_on_selector('#aiMore', 'e => e.click()'); p.wait_for_timeout(300); check(p, errs, f'more {L}')
            expect(p.locator('.qb-ai-c').count() == 40 and calls(p, 'qb_ai_list')[-1]['p_offset'] == 30 and not p.locator('#aiMore').count(), f'{L}: show more')
            p.eval_on_selector('[data-k=none]', 'e => e.click()'); p.wait_for_timeout(300); check(p, errs, f'no answer {L}')
            expect(calls(p, 'qb_ai_list')[-1]['p_kind'] == 'none' and p.locator('.qb-ai-c li.qb-sp-me').count() == 0 and p.locator('[data-k=none].on').count() == 1, f'{L}: no-answer filter')
            p.select_option('#aiSj', 'ma'); p.wait_for_timeout(300); check(p, errs, f'subject {L}')
            expect(calls(p, 'qb_ai_list')[-1]['p_subject'] == 'ma', f'{L}: subject filter')
            ctx.close()
        ctx, p, errs = open_page(br, lang, 'teacher', 360); check(p, errs, f'teacher {lang}')
        expect(p.locator('#tabs a').count() == 2 and not calls(p, 'qb_ai_overview'), f'{lang}: a teacher reached the AI tab')
        ctx.close()
    br.close()
srv.shutdown()
print('\n'.join(problems) if problems else 'PASS'); sys.exit(1 if problems else 0)
