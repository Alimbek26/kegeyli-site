"""Question bank page (bank.js, sql/110) in headless Chrome with invented questions and people (the repository is public).
Admin: subjects, plan, checking, "needs fixing" with a note, a new question, correcting, teachers, plan. Teacher: own subject only, or none. Student: sent away.
4 languages, 360 px and 1280 px, no JS errors, no sideways scroll, no raw keys.
Usage: python3 portal/tests/ui/check_bank.py [output folder] [own-questions.json, never in git]"""
import http.server, json, os, re, socketserver, sys, threading
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-bank'
os.makedirs(OUT, exist_ok=True)
if len(sys.argv) > 2: SET = json.load(open(sys.argv[2], encoding='utf-8'))
else:
    SET = {'plan': [{'topic_id': i, 'plan_lang': '', 'pos': i, 'name': f'Sample topic {i}'} for i in (1, 2, 3)], 'q': []}
    for i in range(1, 13):
        SET['q'].append({'id': i, 'topic_id': (i - 1) // 5 + 1, 'lang': 'uz', 'prompt': f'{i} + {i} = ?', 'options': [str(2 * i), str(2 * i + 1), str(2 * i + 2), str(2 * i + 3)], 'answer': 0,
            'solution': f'{i} + {i} = {2 * i}', 'status': 'ok' if i <= 5 else 'fix' if i == 6 else 'draft', 'note': 'Typo' if i == 6 else None, 'source': 'ai' if i % 2 else 'teacher', 'author': None if i % 2 else 'Ustazova Zarina',
            'checker': 'Ustazova Zarina' if i <= 6 else None, 'checked_at': '2026-12-18T09:00:00Z' if i <= 6 else None, 'updated_at': '2026-12-18T09:00:00Z'})
RPC = "window.__S = %s;" % json.dumps(SET, ensure_ascii=False) + """
window.__PPL = [];
const S = window.__S, Q = (a) => S.q.filter(q => (!a.p_lang || q.lang === a.p_lang) && (!a.p_status || q.status === a.p_status) && (!a.p_topic || q.topic_id === a.p_topic) && (!a.p_search || q.prompt.includes(a.p_search)));
const SJ = ['ma', 'fiz', 'kim', 'bio', 'en', 'tar', 'geo', 'ona', 'uzb', 'rus', 'huq'];
window.__RPCFN = {
  qb_access: () => window.__ROLE === 'admin' ? SJ.map(s => ({ subject: s, lang: '' })) : window.__SUBJ || [],
  qb_overview: (a) => a.p_subject !== 'ma' || a.p_level !== 'm' ? [] : S.plan.map(p => { const q = S.q.filter(x => x.topic_id === p.topic_id), n = (s) => q.filter(x => x.status === s).length; return { ...p, lang: q.length ? 'uz' : null, draft: n('draft'), fix: n('fix'), ok: n('ok'), gone: n('out') }; }),
  qb_list: (a) => a.p_subject !== 'ma' ? [] : Q(a).map((q, i, all) => { const p = S.plan.find(x => x.topic_id === q.topic_id); return { ...q, pos: p.pos, topic: p.name, total: all.length }; }).slice(a.p_from, a.p_from + 50),
  qb_set: (a) => { S.q.forEach(q => { if (a.p_ids.includes(q.id)) { q.status = a.p_status; q.note = a.p_status === 'fix' ? a.p_note : null; q.checker = 'Ustazova Zarina'; q.checked_at = '2026-12-18T09:00:00Z'; } }); return a.p_ids.length; },
  qb_save: (a) => { const v = { topic_id: a.p_topic, lang: a.p_lang, prompt: a.p_prompt, options: a.p_options, answer: a.p_answer, solution: a.p_solution, status: 'draft', note: null, checker: null };
    if (a.p_id) Object.assign(S.q.find(q => q.id === a.p_id), v); else S.q.push({ id: 900, source: 'teacher', author: 'Admin', ...v }); return a.p_id || 900; },
  qb_topic_save: (a) => { S.plan.push({ topic_id: 50, plan_lang: '', pos: a.p_pos, name: a.p_name }); return 50; }, qb_topic_delete: () => null,
  qb_people_list: () => window.__PPL, qb_people_set: (a) => { window.__PPL = a.p_on ? [{ profile_id: a.p_profile, full_name: 'Ustazova Zarina', subject: a.p_subject, lang: a.p_lang }] : []; return null; }
};"""

FAKE = open(os.path.join(HERE, 'fake-supabase.js'), encoding='utf-8').read()
DATA = {'notifications': [], 'tp_reviewers': [{'profile_id': '00000000-0000-0000-0000-0000000000c2', 'subject': 'english', 'created_at': '2026-12-14T08:00:00Z'}],
        'student_accounts': [{'id': '00000000-0000-0000-0000-0000000000c2', 'full_name': 'Oqıtıwshıev Bekbol', 'role': 'teacher'},
                             {'id': '00000000-0000-0000-0000-0000000000c3', 'full_name': 'Ustazova Zarina', 'role': 'teacher'}]}
problems = []
class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
srv = socketserver.TCPServer(('127.0.0.1', 0), Quiet); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{port}/portal/'

def open_page(br, lang, role, width, hash_='', subj=None):
    ctx = br.new_context(viewport={'width': width, 'height': 860}, device_scale_factor=1, is_mobile=width <= 420, has_touch=width <= 420)
    ctx.add_init_script(f"window.__DATA = {json.dumps(DATA, ensure_ascii=False)}; window.__ROLE = '{role}'; window.__SUBJ = {json.dumps(subj or [])}; localStorage.setItem('portal-lang', '{lang}');" + RPC)
    ctx.route(re.compile(r'https://cdn\.jsdelivr\.net/npm/@supabase/.*'), lambda r: r.fulfill(body=FAKE, content_type='application/javascript'))
    ctx.route(re.compile(r'https://fonts\.(googleapis|gstatic)\.com/.*'), lambda r: r.abort())
    ctx.route(re.compile(r'.*/portal/data/.*\.json.*'), lambda r: r.fulfill(body='{}', content_type='application/json'))
    p = ctx.new_page(); errs = []
    p.on('pageerror', lambda e: errs.append(str(e)))
    p.on('console', lambda m: m.type == 'error' and 'net::ERR' not in m.text and '404' not in m.text and errs.append(m.text))
    p.goto(BASE + 'bank.html' + hash_); p.wait_for_timeout(700)
    return ctx, p, errs
def check(p, errs, label):
    if errs: problems.append(f'{label}: JS error {errs}')
    sw = p.evaluate('document.documentElement.scrollWidth'); vw = p.evaluate('innerWidth')
    if sw > vw + 1: problems.append(f'{label}: page is {sw}px wide on a {vw}px screen')
    txt = p.evaluate('document.body.innerText + [...document.querySelectorAll("[placeholder],[title],[aria-label]")].map(e => (e.placeholder || "") + " " + e.title + " " + (e.getAttribute("aria-label") || "")).join(" ")')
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
            L = f'{lang} {width}'
            ctx, p, errs = open_page(br, lang, 'admin', width); check(p, errs, f'bank {L}')
            n = len([q for q in SET['q'] if q['status'] == 'draft'])
            expect(p.locator('.qb-q').count() == min(n, 50), f'{L}: {p.locator(".qb-q").count()} cards, {n} drafts')
            p.screenshot(path=f'{OUT}/bank-{lang}-{width}.png', full_page=width < 400 and len(sys.argv) < 3)
            first = p.locator('.qb-q').first; qid = int(first.locator('[data-edit]').get_attribute('data-edit'))
            first.locator('[data-fix]').click(); p.wait_for_timeout(150); check(p, errs, f'fix {L}'); p.screenshot(path=f'{OUT}/fix-{lang}-{width}.png')
            p.fill('.qb-dlg [name=note]', 'B = D'); p.click('.qb-dlg [data-ok]'); p.wait_for_timeout(300)
            expect(calls(p, 'qb_set')[-1] == {'p_ids': [qid], 'p_status': 'fix', 'p_note': 'B = D'}, f'{L}: fix call {calls(p, "qb_set")}')
            p.locator('.qb-q').first.locator('[data-set=ok]').click(); p.wait_for_timeout(300)
            expect(calls(p, 'qb_set')[-1]['p_status'] == 'ok' and p.locator('.qb-q').count() == min(n - 2, 50), f'{L}: approving did not work')
            p.click('[data-st=fix]'); p.wait_for_timeout(250); expect('B = D' in p.inner_text('#qbList'), f'{L}: the note is not shown')
            p.click('#qbNew'); p.wait_for_timeout(150); check(p, errs, f'new {L}')
            p.click('.qb-dlg [data-ok]'); p.wait_for_timeout(100); expect(p.is_visible('.qb-dlg .ask-err'), f'{L}: an empty question was accepted')
            p.fill('.qb-dlg [name=prompt]', '<b>7</b> < 8 ?')
            for i, v in enumerate(('yes', 'no', '<i>x</i>', 'z')): p.fill(f'.qb-dlg [name=o{i}]', v)
            p.locator('.qb-dlg [name=answer]').nth(2).check(); p.screenshot(path=f'{OUT}/new-{lang}-{width}.png'); p.click('.qb-dlg [data-ok]'); p.wait_for_timeout(300)
            s = calls(p, 'qb_save'); expect(len(s) == 1 and s[0]['p_answer'] == 2 and s[0]['p_options'][2] == '<i>x</i>' and s[0]['p_lang'] == 'uz', f'{L}: save call {s}')
            p.fill('#qbQ', '<b>7'); p.wait_for_timeout(700); expect(p.locator('.qb-q').count() == 1 and '<b>7</b> < 8 ?' in p.inner_text('.qb-q'), f'{L}: search or escaping')
            p.select_option('#qbS', 'en'); p.wait_for_timeout(300); check(p, errs, f'empty subject {L}'); expect(p.locator('[data-tnew]').count() == 1 and not p.locator('#qbNew').count(), f'{L}: empty plan')
            p.goto(BASE + 'bank.html#people'); p.wait_for_timeout(500); check(p, errs, f'people {L}')
            p.select_option('#ppF [name=who]', index=1); p.click('#ppF button'); p.wait_for_timeout(300); expect(p.locator('[data-rm]').count() == 1, f'{L}: teacher not added'); p.screenshot(path=f'{OUT}/people-{lang}-{width}.png')
            ctx.close()
    ctx, p, errs = open_page(br, 'uz', 'teacher', 1280, '#people', [{'subject': 'ma', 'lang': ''}]); check(p, errs, 'teacher')
    expect(p.is_hidden('#tabs') and not p.locator('#qbS, [data-tedit], [data-tnew], #ppF').count() and p.locator('.qb-q').count() > 0, 'teacher: sees admin controls or no questions')
    expect(p.locator('a[href="bank.html"]').count() >= 1, 'teacher with a subject: no menu item'); p.screenshot(path=f'{OUT}/teacher.png'); ctx.close()
    ctx, p, errs = open_page(br, 'uz', 'teacher', 1280); expect(not p.locator('.qb-q').count() and p.locator('a[href="bank.html"]:not(.active)').count() == 0 and not calls(p, 'qb_list'), 'teacher without a subject sees something'); ctx.close()
    ctx, p, errs = open_page(br, 'uz', 'student', 1280); expect('bank.html' not in p.url and not calls(p, 'qb_list'), f'student stays on the page {p.url}'); ctx.close()
    br.close()
print('\n'.join('FAIL  ' + x for x in problems) if problems else 'PASS  question bank page: 4 languages, 2 widths, admin, teacher, student'); sys.exit(bool(problems))
