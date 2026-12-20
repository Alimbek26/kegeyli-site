"""National certificate part of the question bank (bank.js editC/card, sql/171) in headless Chrome with invented questions (the repository is public).
Exam switch DTM | National certificate, the four kinds on cards (A–D, matching A–F, written a/b, essay), points, the editor for every kind,
"no key" for a written task, approving only with a key. Also: without sql/171 the switch is not shown.
4 languages, 360 px and 1280 px, no JS errors, no sideways scroll, no raw keys.
Usage: python3 portal/tests/ui/check_bank_cert.py [output folder]"""
import http.server, json, os, re, socketserver, sys, threading
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-bank-cert'
os.makedirs(OUT, exist_ok=True)
PLAN = {'b': [{'topic_id': 1, 'plan_lang': '', 'pos': 1, 'name': 'Sample DTM place'}],
        'c': [{'topic_id': 11, 'plan_lang': '', 'pos': 1, 'name': 'Sample place 1'}, {'topic_id': 12, 'plan_lang': '', 'pos': 33, 'name': 'Sample place 33'},
              {'topic_id': 13, 'plan_lang': '', 'pos': 36, 'name': 'Sample place 36'}, {'topic_id': 14, 'plan_lang': '', 'pos': 45, 'name': 'Sample place 45'}]}
base = lambda i, t, **k: {'id': i, 'topic_id': t, 'lang': 'uz', 'solution': None, 'status': 'draft', 'note': None, 'source': 'teacher', 'author': 'Ustazova Zarina',
                          'checker': None, 'checked_at': None, 'updated_at': '2026-12-20T09:00:00Z', 'image': None, 'passage_id': None, 'points': None, 'key_text': None, **k}
Q = [base(1, 1, prompt='DTM sample 1 + 1', options=['2', '3', '4', '5'], answer=0, kind='abcd'),
     base(21, 11, prompt='Sample A-D task', options=['1', '2', '3', '4'], answer=1, kind='abcd', points=1.3),
     base(22, 12, prompt='Sample matching <b>task</b>', options=['a1', 'a2', 'a3', 'a4', 'a5', 'a6'], answer=4, kind='match', points=2.2),
     base(23, 13, prompt='Sample written task $x^2$', options=[], answer=None, kind='write', key_text={'a': '12', 'b': '3,5'}, points=3.1),
     base(24, 13, prompt='Sample written task without a key', options=[], answer=None, kind='write'),
     base(25, 14, prompt='Sample essay task', options=[], answer=None, kind='essay', points=10)]
RPC = "window.__S = %s;" % json.dumps({'plan': PLAN, 'q': Q}, ensure_ascii=False) + """
const S = window.__S, lv = (t) => S.plan.b.some(p => p.topic_id === t) ? 'b' : 'c';
const hk = (q) => q.kind === 'essay' || (q.kind === 'write' ? !!q.key_text : q.answer != null);
const Q = (a) => S.q.filter(q => lv(q.topic_id) === a.p_level && (!a.p_status || (a.p_status === 'nokey' ? !hk(q) && q.status !== 'out' : q.status === a.p_status)) && (!a.p_topic || q.topic_id === a.p_topic));
window.__RPCFN = {
  qb_access: () => [{ subject: 'fiz', lang: '' }],
  qb_kinds: () => window.__NO171 ? { __error: { message: 'Could not find the function public.qb_kinds' } } : [],
  qb_overview: (a) => (S.plan[a.p_level] || []).map(p => { const q = S.q.filter(x => x.topic_id === p.topic_id), n = (s) => q.filter(x => x.status === s).length; return { ...p, lang: q.length ? 'uz' : null, draft: n('draft'), fix: n('fix'), ok: n('ok'), gone: n('out') }; }),
  qb_list: (a) => Q(a).map((q, i, all) => { const p = S.plan[lv(q.topic_id)].find(x => x.topic_id === q.topic_id); return { ...q, pos: p.pos, topic: p.name, total: all.length }; }),
  qb_nokey_count: (a) => Q({ ...a, p_status: 'nokey' }).length, qb_check_count: () => 0, qb_twins: () => [], qb_ai_suggest: () => [], qb_passages_list: () => [],
  qb_set: (a) => { S.q.forEach(q => { if (a.p_ids.includes(q.id)) q.status = a.p_status; }); return a.p_ids.length; },
  qb_save_kind: (a) => { const v = { topic_id: a.p_topic, lang: a.p_lang, prompt: a.p_prompt, kind: a.p_kind, options: a.p_options, answer: a.p_answer, key_text: a.p_key, points: a.p_points, status: 'draft' };
    if (a.p_id) Object.assign(S.q.find(q => q.id === a.p_id), v); else S.q.push(Object.assign({}, S.q[1], { id: 900 + S.q.length }, v)); return a.p_id || 900; },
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

def open_page(br, lang, width, extra=''):
    ctx = br.new_context(viewport={'width': width, 'height': 860}, device_scale_factor=1, is_mobile=width <= 420, has_touch=width <= 420)
    ctx.add_init_script(f"window.__DATA = {json.dumps(DATA)}; window.__ROLE = 'admin'; localStorage.setItem('portal-lang', '{lang}');" + extra + RPC)
    ctx.route(re.compile(r'https://cdn\.jsdelivr\.net/npm/@supabase/.*'), lambda r: r.fulfill(body=FAKE, content_type='application/javascript'))
    ctx.route(re.compile(r'https://fonts\.(googleapis|gstatic)\.com/.*'), lambda r: r.abort())
    ctx.route(re.compile(r'.*/portal/data/.*\.json.*'), lambda r: r.fulfill(body='{}', content_type='application/json'))
    p = ctx.new_page(); errs = []
    p.on('pageerror', lambda e: errs.append(str(e)))
    p.on('console', lambda m: m.type == 'error' and 'net::ERR' not in m.text and '404' not in m.text and errs.append(m.text))
    p.goto(BASE + 'bank.html'); p.wait_for_timeout(700)
    return ctx, p, errs
def check(p, errs, label):
    if errs: problems.append(f'{label}: JS error {errs}')
    sw = p.evaluate('document.documentElement.scrollWidth'); vw = p.evaluate('innerWidth')
    if sw > vw + 1: problems.append(f'{label}: page is {sw}px wide on a {vw}px screen')
    txt = p.evaluate('document.body.innerText + [...document.querySelectorAll("[placeholder],[title],[aria-label]")].map(e => (e.placeholder || "") + " " + e.title + " " + (e.getAttribute("aria-label") || "")).join(" ")')
    raw = sorted(set(re.findall(r'\bqb_[a-z_]+\b', txt)))
    if raw: problems.append(f'{label}: untranslated keys {raw}')
    if 'undefined' in txt or 'NaN' in txt or 'null' in txt: problems.append(f'{label}: "undefined", "NaN" or "null" on the page')
def expect(c, m):
    if not c: problems.append(m)
calls = lambda p, name: [c['a'] for c in (p.evaluate('window.__RPC') or []) if c['name'] == name]

with sync_playwright() as pw:
    br = pw.chromium.launch(**({'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}))
    # without sql/171: DTM only, no switch
    ctx, p, errs = open_page(br, 'en', 1280, 'window.__NO171 = 1;'); check(p, errs, 'no 171')
    expect(p.locator('[data-ex]').count() == 0, 'no 171: the exam switch is shown'); ctx.close()
    for lang in ('kaa', 'en', 'uz', 'ru'):
        for width in (360, 1280):
            L = f'{lang} {width}'
            ctx, p, errs = open_page(br, lang, width); check(p, errs, f'dtm {L}')
            expect(p.locator('[data-ex]').count() == 2 and p.locator('.qb-q').count() == 1, f'{L}: DTM view')
            p.click('[data-ex=c]'); p.wait_for_timeout(400); check(p, errs, f'cert {L}')
            p.screenshot(path=f'{OUT}/cert-{lang}-{width}.png', full_page=width < 400)
            c = p.locator('.qb-q')
            expect(c.count() == 5, f'{L}: {c.count()} certificate cards')
            expect(calls(p, 'qb_list')[-1]['p_level'] == 'c' and p.locator('[data-lv]').count() == 0, f'{L}: level c asked, m/b chips hidden')
            expect(p.locator('.qb-o.six li').count() == 6 and 'F' in p.inner_text('.qb-o.six'), f'{L}: matching shows A-F')
            expect('<b>task</b>' not in p.inner_html('#qbList') or 'Sample matching &lt;b&gt;' in p.inner_html('#qbList'), f'{L}: prompt not escaped')
            wk = p.locator('.qb-wk'); expect(wk.count() == 3 and '3,5' in wk.first.inner_text(), f'{L}: written key / essay lines')
            expect(p.locator('.qb-pts').count() == 4 and '3,1' in p.inner_text('#qbList'), f'{L}: points badges')
            expect(c.nth(3).locator('.qb-nk').count() == 1 and c.nth(3).locator('[data-set=ok]').count() == 0, f'{L}: written task without key cannot be approved')
            expect(c.nth(4).locator('[data-set=ok]').count() == 1 and c.nth(2).locator('[data-set=ok]').count() == 1, f'{L}: essay and written task with key can be approved')
            expect(p.locator('.qb-sg').count() == 0, f'{L}: AI proposal boxes on certificate kinds')
            # editor: kind follows the place, the answer part follows the kind
            p.click('#qbNew'); p.wait_for_timeout(200); check(p, errs, f'new {L}')
            expect(p.input_value('.qb-dlg [name=kind]') == 'abcd' and p.locator('.qb-dlg [name^=o]').count() == 4, f'{L}: place 1 = A-D')
            p.select_option('.qb-dlg [name=topic]', '12'); p.wait_for_timeout(100)
            expect(p.input_value('.qb-dlg [name=kind]') == 'match' and p.locator('.qb-dlg [name^=o]').count() == 6, f'{L}: place 33 = matching')
            p.fill('.qb-dlg [name=prompt]', 'New <i>matching</i> task')
            for i in range(6): p.fill(f'.qb-dlg [name=o{i}]', f'm{i}')
            p.locator('.qb-dlg [name=answer]').nth(5).check(); p.fill('.qb-dlg [name=pts]', '2,2')
            p.screenshot(path=f'{OUT}/new-match-{lang}-{width}.png')
            p.click('.qb-dlg [data-ok]'); p.wait_for_timeout(300)
            s = calls(p, 'qb_save_kind'); expect(len(s) == 1 and s[0]['p_kind'] == 'match' and s[0]['p_answer'] == 5 and len(s[0]['p_options']) == 6 and s[0]['p_points'] == 2.2 and s[0]['p_key'] is None, f'{L}: matching save {s}')
            # written: part a needed unless "no key"; b may stay empty
            p.click('#qbNew'); p.wait_for_timeout(200); p.select_option('.qb-dlg [name=topic]', '13'); p.wait_for_timeout(100)
            expect(p.input_value('.qb-dlg [name=kind]') == 'write' and p.locator('.qb-dlg [name=ka]').count() == 1, f'{L}: place 36 = written')
            p.fill('.qb-dlg [name=prompt]', 'New written task'); p.click('.qb-dlg [data-ok]'); p.wait_for_timeout(150)
            expect(p.is_visible('.qb-dlg .ask-err'), f'{L}: written task saved with neither key nor "no key"')
            p.fill('.qb-dlg [name=ka]', ' 42 '); p.screenshot(path=f'{OUT}/new-write-{lang}-{width}.png'); p.click('.qb-dlg [data-ok]'); p.wait_for_timeout(300)
            s = calls(p, 'qb_save_kind'); expect(len(s) == 2 and s[-1]['p_kind'] == 'write' and s[-1]['p_key'] == {'a': '42'} and s[-1]['p_options'] == [] and s[-1]['p_answer'] is None and s[-1]['p_points'] is None, f'{L}: written save {s[-1:]}')
            # switching kinds keeps what was typed; essay needs no key
            p.click('#qbNew'); p.wait_for_timeout(200); p.fill('.qb-dlg [name=prompt]', 'Kind switch task'); p.fill('.qb-dlg [name=o0]', 'kept')
            p.select_option('.qb-dlg [name=kind]', 'essay'); p.wait_for_timeout(80); expect(p.locator('.qb-dlg [name^=o]').count() == 0, f'{L}: essay has no options')
            p.select_option('.qb-dlg [name=kind]', 'abcd'); p.wait_for_timeout(80); expect(p.input_value('.qb-dlg [name=o0]') == 'kept', f'{L}: typed option lost on kind switch')
            p.select_option('.qb-dlg [name=kind]', 'essay'); p.click('.qb-dlg [data-ok]'); p.wait_for_timeout(300)
            s = calls(p, 'qb_save_kind'); expect(len(s) == 3 and s[-1]['p_kind'] == 'essay' and s[-1]['p_answer'] is None and s[-1]['p_key'] is None, f'{L}: essay save {s[-1:]}')
            # editing an existing written task keeps its key
            p.click('[data-st=""]'); p.wait_for_timeout(300)
            p.locator('[data-edit="23"]').click(); p.wait_for_timeout(200); check(p, errs, f'edit {L}')
            expect(p.input_value('.qb-dlg [name=ka]') == '12' and p.input_value('.qb-dlg [name=kb]') == '3,5' and p.input_value('.qb-dlg [name=pts]') == '3,1', f'{L}: edit shows the key and points')
            p.keyboard.press('Escape'); p.wait_for_timeout(100)
            # back to DTM: the old editor (qb_save), not qb_save_kind
            p.click('[data-ex=dtm]'); p.wait_for_timeout(300); expect(calls(p, 'qb_list')[-1]['p_level'] in ('m', 'b'), f'{L}: back to DTM')
            ctx.close()
    br.close()
print('\n'.join(problems) if problems else 'bank national certificate: all checks passed')
sys.exit(1 if problems else 0)
