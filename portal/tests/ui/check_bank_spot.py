"""Spot-check of the answer keys (bank.html#check, bank-spot.js, sql/126) in headless Chrome with invented questions (the repository is public).
Admin and a subject teacher: list of subjects, a matching answer, a different answer (my slip / wrong key / faulty question needs a note), skip, stop, nothing left.
The saved answer must never be on the page before the teacher has marked an option. 4 languages, 360 px and 1280 px, no JS errors, no raw keys.
Usage: python3 portal/tests/ui/check_bank_spot.py [output folder]"""
import http.server, json, os, re, socketserver, sys, threading
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-bank-spot'
os.makedirs(OUT, exist_ok=True)
RPC = """
const SJ = ['ma', 'fiz', 'kim', 'bio', 'en', 'tar', 'geo', 'ona', 'uzb', 'rus', 'huq'];
window.__Q = [1, 2, 3, 4, 5].map(i => ({ id: 40 + i, level: 'm', pos: i, topic: 'Sample <i>topic</i> ' + i, lang: 'uz', prompt: i + ' + ' + i + ' = ? <b>x</b>', options: [String(2 * i), String(2 * i + 1), '<i>' + (2 * i + 2) + '</i>', 'KEY-IS-HERE'.slice(0, 3) + i] }));
window.__ST = { checked: 3, wrong_key: 1, wrong_q: 0 };
window.__RPCFN = {
  qb_access: () => window.__ROLE === 'admin' ? SJ.map(s => ({ subject: s, lang: '' })) : window.__SUBJ || [],
  qb_overview: () => [], qb_list: () => [],
  qb_spot_stats: () => [{ subject: 'ma', total: 120, ...window.__ST, mine: 2 }, { subject: 'en', total: 0, checked: 0, wrong_key: 0, wrong_q: 0, mine: 0 }],
  qb_spot_next: () => window.__Q.splice(0, 10),
  qb_spot_answer: (a) => { if (a.p_pick === 0) { window.__ST.checked++; return { same: true, verdict: 'ok' }; }
    if (!a.p_verdict) return { same: false, answer: 0, solution: 'because <u>so</u>' };
    window.__ST.checked++; if (a.p_verdict === 'key') window.__ST.wrong_key++; if (a.p_verdict === 'bad') window.__ST.wrong_q++; return { same: false, verdict: a.p_verdict }; }
};"""
FAKE = open(os.path.join(HERE, 'fake-supabase.js'), encoding='utf-8').read()
DATA = {'notifications': [], 'student_accounts': [{'id': '00000000-0000-0000-0000-0000000000c3', 'full_name': 'Ustazova Zarina', 'role': 'teacher'}]}
problems = []
class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
srv = socketserver.TCPServer(('127.0.0.1', 0), Quiet); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{port}/portal/'

def open_page(br, lang, role, width, subj=None):
    ctx = br.new_context(viewport={'width': width, 'height': 860}, device_scale_factor=1, is_mobile=width <= 420, has_touch=width <= 420)
    ctx.add_init_script(f"window.__DATA = {json.dumps(DATA, ensure_ascii=False)}; window.__ROLE = '{role}'; window.__SUBJ = {json.dumps(subj or [])}; localStorage.setItem('portal-lang', '{lang}');" + RPC)
    ctx.route(re.compile(r'https://cdn\.jsdelivr\.net/npm/@supabase/.*'), lambda r: r.fulfill(body=FAKE, content_type='application/javascript'))
    ctx.route(re.compile(r'https://fonts\.(googleapis|gstatic)\.com/.*'), lambda r: r.abort())
    ctx.route(re.compile(r'.*/portal/data/.*\.json.*'), lambda r: r.fulfill(body='{}', content_type='application/json'))
    p = ctx.new_page(); errs = []
    p.on('pageerror', lambda e: errs.append(str(e)))
    p.on('console', lambda m: m.type == 'error' and 'net::ERR' not in m.text and '404' not in m.text and errs.append(m.text))
    p.goto(BASE + 'bank.html#check'); p.wait_for_timeout(700)
    return ctx, p, errs
def check(p, errs, label):
    if errs: problems.append(f'{label}: JS error {errs}')
    sw = p.evaluate('document.documentElement.scrollWidth'); vw = p.evaluate('innerWidth')
    if sw > vw + 1: problems.append(f'{label}: page is {sw}px wide on a {vw}px screen')
    txt = p.evaluate('document.body.innerText + [...document.querySelectorAll("[placeholder],[title],[aria-label]")].map(e => (e.placeholder || "") + " " + e.title + " " + (e.getAttribute("aria-label") || "")).join(" ")')
    raw = sorted(set(re.findall(r'\bqb_[a-z_]+\b', txt)))
    if raw: problems.append(f'{label}: untranslated keys {raw}')
    if 'undefined' in txt or 'NaN' in txt: problems.append(f'{label}: "undefined" or "NaN" on the page')
    if p.locator('#view .qb-q i:not([class]), #view .qb-q u, #view .qb-p b').count(): problems.append(f'{label}: HTML from a question was not escaped')
def expect(c, m):
    if not c: problems.append(m)
calls = lambda p, name: [c['a'] for c in (p.evaluate('window.__RPC') or []) if c['name'] == name]

with sync_playwright() as pw:
    br = pw.chromium.launch(**({'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}))
    for lang in ('kaa', 'en', 'uz', 'ru'):
        for width in (360, 1280):
            L = f'{lang} {width}'
            ctx, p, errs = open_page(br, lang, 'admin', width); check(p, errs, f'list {L}')
            expect(p.locator('#tabs a').count() == 6 and p.locator('#tabs a.on').get_attribute('href') == '#check', f'{L}: tabs for an admin')
            expect(p.locator('.qb-sp-row').count() == 11 and p.locator('[data-sp]').count() == 1, f'{L}: subjects {p.locator(".qb-sp-row").count()}, buttons {p.locator("[data-sp]").count()}')
            expect('33' in p.inner_text('.qb-sp-row >> nth=0'), f'{L}: share of mistakes is not shown')
            p.screenshot(path=f'{OUT}/list-{lang}-{width}.png')
            p.click('[data-sp=ma]'); p.wait_for_timeout(250); check(p, errs, f'question {L}')
            expect(p.locator('[data-pick]').count() == 4 and p.locator('.qb-o li.ok').count() == 0, f'{L}: the question does not show 4 plain options')
            expect('№ 41' in p.inner_text('#view'), f'{L}: question number')
            p.screenshot(path=f'{OUT}/q-{lang}-{width}.png')
            p.click('[data-pick="0"]'); p.wait_for_timeout(250)                                  # same as the bank: saved at once, next question
            expect(calls(p, 'qb_spot_answer')[-1] == {'p_id': 41, 'p_pick': 0, 'p_verdict': None, 'p_note': None}, f'{L}: answer call {calls(p, "qb_spot_answer")}')
            expect('№ 42' in p.inner_text('#view'), f'{L}: no next question after a match')
            p.click('[data-pick="2"]'); p.wait_for_timeout(250); check(p, errs, f'different {L}')   # different: the saved answer is shown, three choices
            expect(p.locator('.qb-o li.ok').count() == 1 and p.locator('.qb-o li.qb-sp-me').count() == 1 and p.locator('[data-v]').count() == 3, f'{L}: the comparison is not shown')
            expect('A' in p.inner_text('.qb-fixn') and 'C' in p.inner_text('.qb-fixn'), f'{L}: letters in the comparison')
            p.screenshot(path=f'{OUT}/diff-{lang}-{width}.png')
            p.click('[data-v=bad]'); p.wait_for_timeout(150)
            expect(p.is_visible('#spErr') and len(calls(p, 'qb_spot_answer')) == 2, f'{L}: a faulty question was accepted without a note')
            p.click('[data-v=key]'); p.wait_for_timeout(250)
            expect(calls(p, 'qb_spot_answer')[-1] == {'p_id': 42, 'p_pick': 2, 'p_verdict': 'key', 'p_note': None}, f'{L}: key call {calls(p, "qb_spot_answer")[-1]}')
            p.click('[data-pick="1"]'); p.wait_for_timeout(200); p.fill('#spNote', 'two right'); p.click('[data-v=bad]'); p.wait_for_timeout(250)
            expect(calls(p, 'qb_spot_answer')[-1] == {'p_id': 43, 'p_pick': 1, 'p_verdict': 'bad', 'p_note': 'two right'}, f'{L}: faulty call {calls(p, "qb_spot_answer")[-1]}')
            p.click('[data-pick="3"]'); p.wait_for_timeout(200); p.click('[data-v=ok]'); p.wait_for_timeout(250)
            expect(calls(p, 'qb_spot_answer')[-1]['p_verdict'] == 'ok', f'{L}: my slip call')
            n = len(calls(p, 'qb_spot_answer')); p.click('#spSkip'); p.wait_for_timeout(250)      # skip saves nothing
            expect(len(calls(p, 'qb_spot_answer')) == n and p.locator('[data-pick]').count() == 0, f'{L}: skip')
            check(p, errs, f'nothing left {L}'); p.click('#spStop'); p.wait_for_timeout(300); check(p, errs, f'back {L}')
            expect(p.locator('.qb-sp-row').count() == 11 and '7 / 30' in p.inner_text('.qb-sp-row >> nth=0'), f'{L}: numbers after the round: {p.inner_text(".qb-sp-row >> nth=0")!r}')
            ctx.close()
        ctx, p, errs = open_page(br, lang, 'teacher', 360, [{'subject': 'ma', 'lang': ''}]); check(p, errs, f'teacher {lang}')
        expect(p.locator('#tabs a').count() == 3 and p.locator('.qb-sp-row').count() == 1, f'{lang}: a teacher sees {p.locator("#tabs a").count()} tabs, {p.locator(".qb-sp-row").count()} subjects')
        p.click('[data-sp=ma]'); p.wait_for_timeout(250); p.click('#tabs a[href="#questions"]'); p.wait_for_timeout(300); check(p, errs, f'teacher leaves {lang}')
        p.click('#tabs a[href="#check"]'); p.wait_for_timeout(300); expect(p.locator('.qb-sp-row').count() == 1, f'{lang}: coming back does not show the list')
        ctx.close()
    br.close()
srv.shutdown()
print('\n'.join(problems) if problems else 'PASS'); sys.exit(1 if problems else 0)
