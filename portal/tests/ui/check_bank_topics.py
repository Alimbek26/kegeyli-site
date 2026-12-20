"""List of topics (bank.html#topics, bank-topics.js, sql/158) in headless Chrome with invented topic names (the repository is public).
Admin and a subject teacher: the tree, counts, open/close all, search (a hit inside a closed section opens it), a subject without topics,
names escaped. 4 languages, 360 px and 1280 px, no JS errors, no raw keys.
Usage: python3 portal/tests/ui/check_bank_topics.py [output folder]"""
import http.server, json, os, re, socketserver, sys, threading
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-bank-topics'
os.makedirs(OUT, exist_ok=True)
RPC = """
const SJ = ['ma', 'fiz', 'kim', 'bio', 'en', 'tar', 'geo', 'ona', 'uzb', 'rus', 'huq'];
let N = 0; const row = (p, d, name, leaf, pos) => ({ id: ++N, parent_id: p, depth: d, pos, name, lang: '', leaf, path: '' });
window.__TREE = (() => { const r = [], a = row(null, 1, 'Alpha <b>section</b>', false, 1); r.push(a);
  const a1 = row(a.id, 2, 'Alpha one', false, 1); r.push(a1); r.push(row(a1.id, 3, 'Apple sums', true, 1), row(a1.id, 3, 'Zebra division', true, 2));
  r.push(row(a.id, 2, 'Alpha leaf', true, 2));
  for (let k = 2; k <= 5; k++) { const s = row(null, 1, 'Section ' + k, false, k); r.push(s); r.push(row(s.id, 2, 'Topic ' + k + 'a', true, 1), row(s.id, 2, 'Topic ' + k + 'b', true, 2)); }
  return r; })();
window.__RPCFN = {
  qb_access: () => window.__ROLE === 'admin' ? SJ.map(s => ({ subject: s, lang: '' })) : window.__SUBJ || [],
  qb_overview: () => [], qb_list: () => [],
  qb_mz_counts: () => [{ subject: 'ma', sections: 5, topics: 11 }],
  qb_mz_list: (a) => a.p_subject === 'ma' ? window.__TREE : [],
  qb_mz_places: (a) => a.p_subject === 'ma' ? [{ topic_id: 7, level: 'm', pos: 1, place: 'Place <i>one</i>', lang: '' }, { topic_id: 8, level: 'b', pos: 12, place: 'Place two', lang: '' }] : [],
  qb_mz_links: (a) => a.p_subject === 'ma' ? window.__LINKS : [],
  qb_tag_stats: () => [{ subject: 'ma', total: 100, auto: 10, ai: 30, ok: 0, waiting: 60, failed: 2, on_: window.__TAGON, model: 'qwen3.5:9b' }, { subject: 'fiz', total: 50, auto: 0, ai: 0, ok: 0, waiting: 0, failed: 0, on_: window.__TAGON, model: 'qwen3.5:9b' }],
  qb_mz_qcounts: (a) => a.p_subject === 'ma' ? [{ mz_id: 3, n: 17, ok: 9 }] : [],
  qb_tag_start: () => { window.__TAGON = true; return { auto: 10, queued: 60, model: 'qwen3.5:9b' }; },
  qb_tag_pause: (a) => { window.__TAGON = a.p_on; return a.p_on; },
  qb_tag_add: (a) => ({ auto: 3, queued: a.p_n || 900, left: 5, model: 'qwen3.5:9b' }),
  qb_mz_link_confirm: (a) => { window.__LINKS.forEach(l => { if (l.topic_id === a.p_topic) l.status = 'ok'; }); return 2; },
  qb_mz_link_set: (a) => { if (a.p_on) window.__LINKS.push({ topic_id: a.p_topic, level: 'b', pos: 12, place: 'Place two', mz_id: a.p_mz, status: 'ok' }); else window.__LINKS = window.__LINKS.filter(l => !(l.topic_id === a.p_topic && l.mz_id === a.p_mz)); return true; }
};
window.__TAGON = false;
window.__LINKS = [{ topic_id: 7, level: 'm', pos: 1, place: 'Place one', mz_id: 3, status: 'ai' }, { topic_id: 7, level: 'm', pos: 1, place: 'Place one', mz_id: 4, status: 'ai' }];"""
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
    p.goto(BASE + 'bank.html#topics'); p.wait_for_timeout(700)
    return ctx, p, errs
def check(p, errs, label):
    if errs: problems.append(f'{label}: JS error {errs}')
    sw = p.evaluate('document.documentElement.scrollWidth'); vw = p.evaluate('innerWidth')
    if sw > vw + 1: problems.append(f'{label}: page is {sw}px wide on a {vw}px screen')
    txt = p.evaluate('document.body.innerText + [...document.querySelectorAll("[placeholder],[title],[aria-label]")].map(e => (e.placeholder || "") + " " + e.title + " " + (e.getAttribute("aria-label") || "")).join(" ")')
    raw = sorted(set(re.findall(r'\bqb_[a-z_]+\b', txt)))
    if raw: problems.append(f'{label}: untranslated keys {raw}')
    if 'undefined' in txt or 'NaN' in txt: problems.append(f'{label}: "undefined" or "NaN" on the page')
    if p.locator('#mzTree b b').count(): problems.append(f'{label}: HTML from a topic name was not escaped')
def expect(c, m):
    if not c: problems.append(m)
calls = lambda p, name: [c['a'] for c in (p.evaluate('window.__RPC') or []) if c['name'] == name]

vis = lambda p, sel: p.locator(sel).evaluate_all('els => els.filter(e => e.checkVisibility()).length')
with sync_playwright() as pw:
    br = pw.chromium.launch(**({'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}))
    for lang in ('kaa', 'en', 'uz', 'ru'):
        for width in (360, 1280):
            L = f'{lang} {width}'
            ctx, p, errs = open_page(br, lang, 'admin', width); p.evaluate("sessionStorage.setItem('kq-qb-f', JSON.stringify({subject: 'ma'}))"); p.reload(); p.wait_for_timeout(700)
            check(p, errs, f'tree {L}')
            expect(p.locator('#tabs a').count() == 7 and p.locator('#tabs a.on').get_attribute('href') == '#topics', f'{L}: tabs for an admin')
            expect(p.locator('.qb-mz-leaf').count() == 11 and p.locator('.qb-mz-node').count() == 6, f'{L}: tree has {p.locator(".qb-mz-leaf").count()} topics')
            expect('11' in p.inner_text('.qb-mz-sum') and '5' in p.inner_text('.qb-mz-sum'), f'{L}: summary {p.inner_text(".qb-mz-sum")!r}')
            expect('<b>section</b>' in p.inner_text('#mzTree'), f'{L}: escaped name not shown as text')
            expect(p.locator('.qb-tg').count() == 1 and '40 / 150' in p.inner_text('.qb-tg') and '40 / 100' in p.inner_text('.qb-tg'), f'{L}: tagging card {p.inner_text(".qb-tg") if p.locator(".qb-tg").count() else None!r}')
            expect(p.locator('.qb-mz-qn').count() == 1 and p.text_content('.qb-mz-qn') == '17', f'{L}: question count on a topic')
            p.click('#tgGo'); p.wait_for_timeout(300)
            expect(calls(p, 'qb_tag_pause')[-1:] == [{'p_on': True}] and p.locator('#tgStop').count() == 1 and p.locator('.qb-tg-st.on').count() == 1, f'{L}: start tagging')
            p.click('#tgStop'); p.wait_for_timeout(300)
            expect(calls(p, 'qb_tag_pause')[-1:] == [{'p_on': False}] and p.locator('#tgGo').count() == 1, f'{L}: stop tagging')
            p.select_option('#tgAs', 'fiz'); p.select_option('#tgAn', '1000'); p.click('#tgAdd'); p.wait_for_timeout(300)
            expect(calls(p, 'qb_tag_add')[-1:] == [{'p_subject': 'fiz', 'p_n': 1000}], f'{L}: add a portion {calls(p, "qb_tag_add")}')
            p.select_option('#tgAn', ''); p.click('#tgAdd'); p.wait_for_timeout(300)
            expect(calls(p, 'qb_tag_add')[-1:] == [{'p_subject': None, 'p_n': None}] and not calls(p, 'qb_tag_start'), f'{L}: add all, never start-all')
            expect(vis(p, '.qb-mz-leaf') == 0, f'{L}: sections should start closed when there are more than 3')
            p.click('[data-all="1"]'); p.wait_for_timeout(100); expect(vis(p, '.qb-mz-leaf') == 11, f'{L}: open all')
            p.screenshot(path=f'{OUT}/open-{lang}-{width}.png', full_page=True)
            p.click('[data-all="0"]'); p.wait_for_timeout(100)
            p.fill('#mzQ', 'zebra'); p.wait_for_timeout(150)
            expect(vis(p, '.qb-mz-leaf') == 1 and 'Zebra' in p.inner_text('#mzTree'), f'{L}: search finds a topic in a closed section ({vis(p, ".qb-mz-leaf")})')
            expect(p.is_hidden('#mzNone'), f'{L}: "nothing found" shown with a hit')
            p.fill('#mzQ', 'section 3'); p.wait_for_timeout(150); expect(vis(p, '.qb-mz-leaf') == 2, f'{L}: a section hit shows its topics ({vis(p, ".qb-mz-leaf")})')
            p.fill('#mzQ', 'qqqq'); p.wait_for_timeout(150); expect(p.is_visible('#mzNone') and vis(p, '.qb-mz-node') == 0, f'{L}: nothing found')
            p.screenshot(path=f'{OUT}/none-{lang}-{width}.png')
            p.fill('#mzQ', ''); p.wait_for_timeout(150); expect(p.locator('.qb-mz-node:not([hidden])').count() == 6, f'{L}: clearing the search')
            check(p, errs, f'search {L}')
            p.click('[data-all="1"]'); p.wait_for_timeout(100)
            expect(p.locator('.qb-mz-tag.ai').count() == 2, f'{L}: place tags in the tree ({p.locator(".qb-mz-tag").count()})')
            p.click('[data-mode=places]'); p.wait_for_timeout(300); check(p, errs, f'places {L}')
            expect(p.locator('.qb-mz-p').count() == 2 and p.locator('.qb-mz-c.ai').count() == 2 and p.locator('[data-ok]').count() == 1, f'{L}: places view {p.locator(".qb-mz-p").count()} / {p.locator(".qb-mz-c").count()}')
            expect('<i>one</i>' in p.inner_text('.qb-mz-pl'), f'{L}: place name not escaped')
            p.screenshot(path=f'{OUT}/places-{lang}-{width}.png', full_page=True)
            p.click('[data-ok="7"]'); p.wait_for_timeout(300)
            expect(calls(p, 'qb_mz_link_confirm')[-1:] == [{'p_topic': 7}] and p.locator('.qb-mz-c.ai').count() == 0 and p.locator('.qb-mz-c').count() == 2, f'{L}: confirm')
            p.click('[data-rm="7:4"]'); p.wait_for_timeout(300)
            expect(calls(p, 'qb_mz_link_set')[-1:] == [{'p_topic': 7, 'p_mz': 4, 'p_on': False}] and p.locator('.qb-mz-c').count() == 1, f'{L}: remove')
            p.click('[data-add="8"]'); p.wait_for_timeout(200); p.fill('#mzAq', 'zebra'); p.wait_for_timeout(150)
            expect(p.locator('[data-pick]').count() == 1, f'{L}: add dialog search ({p.locator("[data-pick]").count()})')
            p.screenshot(path=f'{OUT}/add-{lang}-{width}.png')
            p.click('[data-pick]'); p.wait_for_timeout(300); check(p, errs, f'added {L}')
            expect(calls(p, 'qb_mz_link_set')[-1:] == [{'p_topic': 8, 'p_mz': 4, 'p_on': True}] and p.locator('.qb-mz-c').count() == 2 and not p.locator('dialog[open]').count(), f'{L}: add')
            p.click('[data-mode=tree]'); p.wait_for_timeout(300)
            p.select_option('#mzS', 'fiz'); p.wait_for_timeout(300); check(p, errs, f'empty {L}')
            expect(p.locator('.qb-mz-leaf').count() == 0 and p.locator('.empty, [class*=empty]').count() >= 1, f'{L}: subject without topics')
            expect(calls(p, 'qb_mz_list')[-1] == {'p_subject': 'fiz'}, f'{L}: list call {calls(p, "qb_mz_list")[-1:]}')
            ctx.close()
        ctx, p, errs = open_page(br, lang, 'teacher', 360, [{'subject': 'ma', 'lang': ''}]); check(p, errs, f'teacher {lang}')
        expect(p.locator('#tabs a').count() == 4 and p.locator('.qb-mz-leaf').count() == 11 and p.locator('#mzS').count() == 0, f'{lang}: a teacher sees {p.locator("#tabs a").count()} tabs')
        expect(p.locator('.qb-tg').count() == 1 and p.locator('#tgGo, #tgStop, #tgAdd').count() == 0, f'{lang}: a teacher sees the tagging switch')
        p.click('#tabs a[href="#questions"]'); p.wait_for_timeout(300); p.click('#tabs a[href="#topics"]'); p.wait_for_timeout(300); check(p, errs, f'teacher back {lang}')
        expect(p.locator('.qb-mz-leaf').count() == 11, f'{lang}: coming back does not show the tree')
        ctx.close()
    br.close()
srv.shutdown()
print('\n'.join(problems) if problems else 'PASS'); sys.exit(1 if problems else 0)
