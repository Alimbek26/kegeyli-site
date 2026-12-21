"""Question bank page (bank.js, sql/110) in headless Chrome with invented questions and people (the repository is public).
Admin: subjects, plan, checking, "needs fixing" with a note, a new question, correcting, teachers, plan. Teacher: own subject only, or none. Student: sent away.
4 languages, 360 px and 1280 px, no JS errors, no sideways scroll, no raw keys.
Usage: python3 portal/tests/ui/check_bank.py [output folder] [own-questions.json] [own-test.json] (own files never in git)"""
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
            'check_why': 'Is <b>B</b> right? Article 17' if i in (2, 7) else None,
            'checker': 'Ustazova Zarina' if i <= 6 else None, 'checked_at': '2026-12-18T09:00:00Z' if i <= 6 else None, 'updated_at': '2026-12-18T09:00:00Z'})
DEMO = json.load(open(sys.argv[3], encoding='utf-8'))['small'] if len(sys.argv) > 3 else None
RPC = "window.__DEMO = %s;" % json.dumps(DEMO, ensure_ascii=False) + "window.__S = %s;" % json.dumps(SET, ensure_ascii=False) + """
window.__PPL = [];
const S = window.__S, Q = (a) => S.q.filter(q => (!a.p_lang || q.lang === a.p_lang) && (!a.p_status || (a.p_status === 'nokey' ? q.answer == null && q.status !== 'out' : q.status === a.p_status)) && (!a.p_topic || q.topic_id === a.p_topic) && (!a.p_search || q.prompt.includes(a.p_search)));
const SJ = ['ma', 'fiz', 'kim', 'bio', 'en', 'tar', 'geo', 'ona', 'uzb', 'rus', 'huq'];
window.__RPCFN = {
  qb_xpl_exam: () => ({ total: 10, ok: 9, flag: 1, waiting: 0, none: 0, flags: [9], items: new Proxy({}, { get: (t, k) => (+k === 9 ? { s: 'flag', ai: 2 } : { s: 'ok', t: 'Short solution with $x^2 = 4$ <b>bold</b> for ' + k }) }) }),
  qb_access: () => window.__ROLE === 'admin' ? SJ.map(s => ({ subject: s, lang: '' })) : window.__SUBJ || [],
  qb_overview: (a) => a.p_subject !== 'ma' || a.p_level !== 'm' ? [] : S.plan.map(p => { const q = S.q.filter(x => x.topic_id === p.topic_id), n = (s) => q.filter(x => x.status === s).length; return { ...p, lang: q.length ? 'uz' : null, draft: n('draft'), fix: n('fix'), ok: n('ok'), gone: n('out') }; }),
  qb_list: (a) => a.p_subject !== 'ma' ? [] : Q(a).map((q, i, all) => { const p = S.plan.find(x => x.topic_id === q.topic_id); return { ...q, pos: p.pos, topic: p.name, total: all.length }; }).slice(a.p_from, a.p_from + 50),
  qb_set: (a) => { S.q.forEach(q => { if (a.p_ids.includes(q.id)) { q.status = a.p_status; q.note = a.p_status === 'fix' ? a.p_note : null; q.checker = 'Ustazova Zarina'; q.checked_at = '2026-12-18T09:00:00Z'; } }); return a.p_ids.length; },
  qb_save: (a) => { const v = { topic_id: a.p_topic, lang: a.p_lang, prompt: a.p_prompt, options: a.p_options, answer: a.p_answer, solution: a.p_solution, status: 'draft', note: null, checker: null };
    if (a.p_id) Object.assign(S.q.find(q => q.id === a.p_id), v); else S.q.push({ id: 900, source: 'teacher', author: 'Admin', ...v }); return a.p_id || 900; },
  qb_nokey_count: () => S.q.filter(q => q.answer == null && q.status !== 'out').length,
  qb_check_count: () => S.q.filter(q => q.check_why && q.status !== 'out').length,
  qb_check_list: (a) => a.p_subject !== 'ma' ? [] : S.q.filter(q => q.check_why && q.status !== 'out').map((q, i, all) => { const p = S.plan.find(x => x.topic_id === q.topic_id); return { ...q, pos: p.pos, topic: p.name, total: all.length }; }),
  qb_twins: (a) => a.p_ids.slice(0, 1).map(id => ({ id, twin: 7777, lang: 'kaa', status: 'ok' })),
  qb_one: (a) => [{ id: a.p_id, subject: 'ma', lang: 'kaa', place: 'Sanlar', pos: 1, level: 'm', prompt: 'Egiz soraw', options: ['1', '2', '3', '4'], answer: 0, status: 'ok', note: null, topic: null, image: null }],
  qb_check_done: (a) => { const q = S.q.find(x => x.id === a.p_id); q.check_why = null; return true; },
  qb_ai_suggest: (a) => a.p_ids.map(id => ({ id, can: true, waiting: 1, models: [{ model: 'sample-a:1', a: 1, reply: 'Sample <b>reasoning</b>. ANSWER: B' }, { model: 'sample-b:1', a: 1, reply: 'ANSWER: B' }] })),
  qb_ai_solve_info: () => ({ models: ['sample-a:1', 'sample-b:1'], tokens: 12000, used: ['sample-a:1'], nokey: 1, cannot: 0, waiting: 1, answered: 1 }),
  qb_ai_solve_set: (a) => ({ models: a.p_models, tokens: a.p_tokens, queued: 3 }),
  qb_key_from_ai: (a) => { const q = S.q.find(x => x.id === a.p_id); q.answer = a.p_answer; q.status = 'draft'; return 1; },
  qb_topic_save: (a) => { S.plan.push({ topic_id: 50, plan_lang: '', pos: a.p_pos, name: a.p_name }); return 50; }, qb_topic_delete: () => null,
  qx_results_list: () => window.__X ? [{ code: 123456, answers: 'A'.repeat(90), fixed: [], rights: { mam: 3 }, points: 3.3, saved_at: '2026-12-18T10:00:00Z' }] : [],
  qx_list: () => window.__X ? [{ id: 5, title: 'Sample test', held_on: '2026-12-25', parts: ['mam'], lang: 'uz', versions: 4, students: 3, booklets: 2, classes: '11-A', results: 2, avg_pct: 61.5, published_at: window.__PUB || null, archived: !!window.__ARCH, one: false },
    { id: 4, title: 'Old <i>test</i>', held_on: '2026-11-10', parts: ['mam', 'b1'], lang: 'uz', versions: 2, students: 20, booklets: 4, classes: '9-A', results: 0, avg_pct: null, published_at: null, archived: true, one: false }] : [],
  qx_set: (a) => { if (a.p_published !== null && a.p_published !== undefined) window.__PUB = a.p_published ? '2026-12-18T10:00:00Z' : null; if (a.p_archived !== null && a.p_archived !== undefined) window.__ARCH = a.p_archived; return { told: 2 }; },
  qx_check: (a) => ({ students: 3, groups: a.p_parts.includes('b1') ? [{ b1: 'ma', b2: 'fiz', lang: 'uz', n: 3 }] : [{ b1: null, b2: null, lang: 'uz', n: 3 }], out: a.p_parts.includes('b1') ? [{ name: 'Testova Aygúl', class: '11-A', why: 'plan' }, { name: 'Sınaqov Bekbol', class: '11-A', why: 'bank' }] : [],
    need: a.p_parts.map(p => ({ part: p, subject: 'ma', level: p[0] === 'b' ? 'b' : 'm', lang: 'uz', places: p[0] === 'b' ? 30 : 10, ready: p[0] === 'b' ? 4 : 10, planned: p[0] === 'b' ? 30 : 10 })), ok: !a.p_parts.includes('b1'), least: 2 }),
  qx_staff: () => [{ id: 't:ustazova-zarina', full_name: 'Ustazova Zarina', job: 'Matematika' }, { id: 'p:00000000-0000-0000-0000-0000000000a9', full_name: 'Adminov <b>Erlan</b>', job: 'admin' }],
  qx_make: () => { window.__X = 1; return 5; }, qx_delete: () => { window.__X = 0; return null; },
  qx_get: () => window.__DEMO || ({ exam: { id: 5, title: 'Sample <i>test</i>', held_on: '2026-12-25', parts: ['mam'], lang: 'uz' }, booklets: [101, 102].map(no => ({ id: no, no, b1: null, b2: null, lang: 'uz', version: no - 100, students: 2, items: Array.from({ length: 10 }, (_, i) => ({ n: 11 + i, part: 'mam', q: i, p: `${i} < ${i + 1} = ?`, o: ['1', '2', '225 000', '4'], a: i % 4 })) })),
    sheets: ['Testova Aygúl', 'Sınaqov Bekbol', 'Úlgiyeva Zarina'].map((name, i) => ({ code: 123456 + i, seat: i + 1, class: '11-A', name, booklet: 101 + i % 2, lang: 'uz', b1: null, b2: null, ...(i === 2 ? { parts: ['mam', 'b1'] } : {}) })) }),
  qx_find: (a) => ({ booklet: a.p_booklet, lang: 'uz', item: { n: a.p_n, part: 'mam', q: 3, p: '3 < 4 = ?', o: ['1', '2', '<i>3</i>', '4'], a: 1, ...(window.__FX || {}) },
    bank: { id: 3, subject: 'ma', level: 'm', lang: 'uz', topic: '1. Sample topic 1', status: 'ok', changed: false }, booklets: 2, results: 1, fixes: window.__FXH || [] }),
  qx_fix: (a) => { window.__FX = a.p_action === 'void' ? { v: true, a0: 1 } : a.p_action === 'key' ? { a: a.p_letter, a0: 1 } : {};
    window.__FXH = [{ action: a.p_action, answer: a.p_action === 'key' ? '4' : null, note: a.p_note, results: 1, changed: 1, by: 'Admin', at: '2026-12-18T10:00:00Z' }]; return { booklets: 2, results: 1, changed: 1 }; },
  qb_people_list: () => window.__PPL, qb_people_set: (a) => { window.__PPL = a.p_on ? [{ profile_id: a.p_profile, full_name: 'Ustazova Zarina', subject: a.p_subject, lang: a.p_lang }] : []; return null; }
};"""

FAKE = open(os.path.join(HERE, 'fake-supabase.js'), encoding='utf-8').read()
DATA = {'notifications': [], 'tp_reviewers': [{'profile_id': '00000000-0000-0000-0000-0000000000c2', 'subject': 'english', 'created_at': '2026-12-14T08:00:00Z'}],
        'student_accounts': [{'id': '00000000-0000-0000-0000-0000000000c2', 'full_name': 'Oqıtıwshıev Bekbol', 'role': 'teacher'},
                             {'id': '00000000-0000-0000-0000-0000000000c3', 'full_name': 'Ustazova Zarina', 'role': 'teacher'}]}
problems = []
DATA['students'] = [{'id': '00000000-0000-0000-0000-0000000005%02d' % i, 'full_name': n, 'current_class_id': 2, 'status': 'studying'} for i, n in enumerate(('Testova Aygúl', 'Sınaqov Bekbol', 'Úlgiyeva Zarina', 'Sertov Alisher'))]
sid = [x['id'] for x in DATA['students']]
DATA['cert_plans'] = [{'student_id': i, 'block1': 'ma', 'block2': 'en', 'native': 'uz'} for i in sid]
crt = lambda i, sub, lv, res, scope='national', typ='', to='2030-01-01': {'student_id': sid[i], 'subject': sub, 'scope': scope, 'cert_type': typ, 'level': lv, 'result': res, 'valid_to': to}
DATA['student_exam_certificates'] = [crt(0, 'Matematika', 'B', '55'), crt(1, 'Ingliz tili', 'B1', '50'), crt(1, 'Matematika', 'A', '66'), crt(2, 'Matematika', 'C', '46', to='2020-01-01'), crt(3, 'Ingliz tili', None, '6.5', 'international', 'IELTS (Academic)', None), crt(3, 'Matematika', 'A+', '790', 'international', 'Digital SAT')]
DATA['classes'] = [{'id': i + 1, 'name': n, 'grade': int(n[:-2]), 'letter': n[-1], 'year_id': '2026/2027'} for i, n in enumerate(('8-A', '9-A', '10-A', '11-A', '11-B'))]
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
            expect(re.search(r'№ \d+', p.inner_text('.qb-q')) is not None, f'{L}: question numbers are not shown')
            # twin in the other language (sql/168): one button on the first card, it opens the twin
            expect(p.locator('.qb-tw').count() == 1 and '7777' in p.inner_text('.qb-tw'), f'{L}: twin button')
            p.click('.qb-tw'); p.wait_for_timeout(300); expect(p.is_visible('.qb-ach-qd') and '7777' in p.inner_text('.qb-ach-qd') and calls(p, 'qb_one')[-1] == {'p_id': 7777}, f'{L}: twin window')
            p.keyboard.press('Escape'); p.wait_for_timeout(150)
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
            # needs checking (sql/157): own chip, the reason is escaped, "Checked" clears it
            p.click('[data-st=check]'); p.wait_for_timeout(300); check(p, errs, f'check {L}'); p.screenshot(path=f'{OUT}/check-{lang}-{width}.png')
            c = p.locator('.qb-q'); expect(c.count() == 2 and c.locator('.qb-ckw').count() == 2 and '<b>B</b>' in c.first.locator('.qb-ckw').inner_text() and calls(p, 'qb_check_list'), f'{L}: needs-checking list')
            c.first.locator('[data-ckd]').click(); p.wait_for_timeout(300)
            expect(calls(p, 'qb_check_done')[-1]['p_id'] == 2 and p.locator('.qb-q').count() == 1 and '1' in p.inner_text('[data-st=check] b'), f'{L}: checked {calls(p, "qb_check_done")[-1:]}')
            p.evaluate("window.__S.q.find(q => q.id === 2).check_why = 'Is <b>B</b> right? Article 17'")
            # no answer key yet (sql/139): saved with p_answer null, shown with a badge, cannot be approved
            p.click('#qbNew'); p.wait_for_timeout(150); p.fill('.qb-dlg [name=prompt]', 'Keyless question')
            for i, v in enumerate(('k1', 'k2', 'k3', 'k4')): p.fill(f'.qb-dlg [name=o{i}]', v)
            p.click('.qb-dlg [data-ok]'); p.wait_for_timeout(100); expect(p.is_visible('.qb-dlg .ask-err'), f'{L}: saved with neither a key nor "no key"')
            p.check('.qb-dlg [name=nokey]'); p.click('.qb-dlg [data-ok]'); p.wait_for_timeout(300)
            s = calls(p, 'qb_save'); expect(len(s) == 2 and s[-1]['p_answer'] is None, f'{L}: no-key save call {s[-1:]}')
            p.click('[data-st=nokey]'); p.wait_for_timeout(300); check(p, errs, f'nokey {L}'); p.screenshot(path=f'{OUT}/nokey-{lang}-{width}.png')
            c = p.locator('.qb-q'); expect(c.count() == 1 and c.locator('.qb-nk').count() == 1 and c.locator('[data-set=ok]').count() == 0, f'{L}: no-key card')
            # AI proposals (sql/143): two models agree on B, one click makes B the key
            p.wait_for_timeout(300); expect(c.locator('.qb-sg.ok').count() == 1 and '<b>reasoning</b>' in (c.locator('.qb-sg pre').first.text_content() or ''), f'{L}: AI proposal box')
            expect(p.locator('#qbSolve.qb-sv').count() == 1 and p.locator('#qbSolve form').count() == 1, f'{L}: solve settings for the admin')
            p.screenshot(path=f'{OUT}/solve-{lang}-{width}.png'); check(p, errs, f'solve {L}')
            p.locator('#qbSolve summary').click(); p.fill('#qbSolve [name=m2]', ''); p.click('#qbSolve form .btn:not(.ghost)'); p.wait_for_timeout(300)
            expect(calls(p, 'qb_ai_solve_set')[-1]['p_models'] == ['sample-a:1'], f'{L}: solve settings call {calls(p, "qb_ai_solve_set")[-1:]}')
            c.locator('[data-usekey]').click(); p.wait_for_timeout(400)
            expect(calls(p, 'qb_key_from_ai')[-1] == {'p_id': 900, 'p_answer': 1}, f'{L}: use-key call {calls(p, "qb_key_from_ai")[-1:]}')
            p.click('[data-st=""]'); p.wait_for_timeout(300)
            p.fill('#qbQ', '<b>7'); p.wait_for_timeout(700); expect(p.locator('.qb-q').count() == 1 and '<b>7</b> < 8 ?' in p.inner_text('.qb-q'), f'{L}: search or escaping')
            p.select_option('#qbS', 'en'); p.wait_for_timeout(300); check(p, errs, f'empty subject {L}'); expect(p.locator('[data-tnew]').count() == 1 and not p.locator('#qbNew').count(), f'{L}: empty plan')
            p.goto(BASE + 'bank.html#tests'); p.reload(); p.wait_for_timeout(600); check(p, errs, f'tests {L}'); p.click('#xNew'); p.wait_for_timeout(350); check(p, errs, f'new test {L}')
            expect(p.is_disabled('.qb-xdlg [data-ok]'), f'{L}: a test without a class')
            # one chosen student instead of whole classes (sql/115)
            p.click('.qb-xdlg [data-who=students]'); p.wait_for_timeout(400); p.fill('#xStQ', '9-a'); p.wait_for_timeout(150); check(p, errs, f'students {L}')
            expect(p.locator('#xStR [data-add]').count() == 4, f'{L}: a class name lists the class ({p.locator("#xStR [data-add]").count()})')
            p.fill('#xStQ', 'bekbol sinaq'); p.wait_for_timeout(150)
            expect(p.locator('#xStR [data-add]').count() == 1, f'{L}: search without the letter marks, words in any order'); p.click('#xStR [data-add]'); p.wait_for_timeout(400)
            c = calls(p, 'qx_check'); expect(c and c[-1]['p_students'] == [sid[1]] and c[-1]['p_classes'] == [2] and p.locator('#xStC [data-rm]').count() == 1, f'{L}: check with one student {c[-1] if c else None}')
            # staff and typed-in guests next to students (sql/181)
            p.fill('#xStQ', 'zarina'); p.wait_for_timeout(150)
            expect(p.locator('#xStR [data-sf]').count() == 1 and p.locator('#xStR [data-add]').count() == 1 and p.locator('#xStR [data-guest]').count() == 1, f'{L}: a name finds students and staff, and offers a guest')
            p.click('#xStR [data-sf]'); p.wait_for_timeout(400)
            p.fill('#xStQ', 'erlan'); p.wait_for_timeout(150); expect('<b>' in p.inner_text('#xStR [data-sf]'), f'{L}: staff names are escaped')
            p.fill('#xStQ', '  Mehman  <Testov> '); p.wait_for_timeout(150); expect(p.locator('#xStR [data-sf]').count() == 0, f'{L}: unknown name, no staff')
            p.click('#xStR [data-guest]'); p.wait_for_timeout(400)
            c = calls(p, 'qx_check')[-1]; expect(c['p_students'] == [sid[1]] and c.get('p_others') == [{'k': 'staff', 'id': 't:ustazova-zarina'}, {'k': 'guest', 'name': 'Mehman Testov'}] and p.locator('#xStC [data-rmo]').count() == 2 and p.is_visible('#xStH'), f'{L}: staff and guest are sent {c}')
            p.click('#xStC [data-rm]'); p.wait_for_timeout(400); c = calls(p, 'qx_check')[-1]
            expect(c['p_students'] == [] and c['p_classes'] == [] and len(c.get('p_others') or []) == 2, f'{L}: only staff and guests {c}')
            p.screenshot(path=f'{OUT}/xstaff-{lang}-{width}.png'); p.click('.qb-xdlg [data-who=classes]'); p.wait_for_timeout(300)
            expect(p.is_disabled('.qb-xdlg [data-ok]') and p.is_hidden('#xSt'), f'{L}: back to classes')
            p.locator('.qb-xdlg [data-c]').first.click(); p.wait_for_timeout(250); check(p, errs, f'look {L}')
            expect(calls(p, 'qx_check')[-1]['p_students'] is None and 'p_others' not in calls(p, 'qx_check')[-1], f'{L}: classes mode sends no students and no staff')
            expect(p.is_enabled('.qb-xdlg [data-ok]') and p.locator('#xLook .qb-note').count() == 1, f'{L}: check result'); p.screenshot(path=f'{OUT}/xnew-{lang}-{width}.png')
            p.click('.qb-xdlg [data-p=b1]'); p.wait_for_timeout(250); p.click('.qb-xdlg [data-p=b2]'); p.wait_for_timeout(250)
            # a Block subject chosen by name for everybody (sql/118), then back to each student's own subject
            expect(p.locator('#xBlk select').count() == 2, f'{L}: Block subject boxes'); p.select_option('#xBlk [data-bs=b1]', 'kim'); p.wait_for_timeout(250)
            expect(calls(p, 'qx_check')[-1]['p_b1'] == 'kim' and calls(p, 'qx_check')[-1]['p_b2'] is None, f'{L}: chosen Block subject {calls(p, "qx_check")[-1]}')
            p.screenshot(path=f'{OUT}/xblk-{lang}-{width}.png'); p.select_option('#xBlk [data-bs=b1]', ''); p.wait_for_timeout(250)
            C = lambda: calls(p, 'qx_check')[-1]['p_certs']
            expect(C() == {sid[0]: {'b1': {'p': 78.69, 's': True, 'l': 'B · 55'}, 'mam': {'p': 11, 's': True, 'l': 'B · 55'}}, sid[1]: {'b1': {'p': 93, 's': True, 'l': 'A · 66'}, 'b2': {'p': 47.25, 's': True, 'l': 'B1 · 50'}, 'mam': {'p': 11, 's': True, 'l': 'A · 66'}}, sid[3]: {'b2': {'p': 63, 's': True, 'l': 'IELTS · 6.5'}}}, f'{L}: certificate points {C()}')
            p.select_option('.qb-xdlg [name=cm]', 'full'); p.wait_for_timeout(250); expect(C()[sid[0]]['b1']['s'] is False and C()[sid[0]]['mam']['s'] and C()[sid[1]]['b2']['s'] is False and C()[sid[1]]['b1']['s'], f'{L}: switch "part points sit the test" {C()}')
            p.select_option('.qb-xdlg [name=cm]', 'none'); p.wait_for_timeout(250); expect(C() is None, f'{L}: switch "everybody"'); p.select_option('.qb-xdlg [name=cm]', 'all'); p.wait_for_timeout(250)
            p.click('.qb-xdlg [data-p=b2]'); p.wait_for_timeout(250); check(p, errs, f'missing {L}'); expect(p.is_disabled('.qb-xdlg [data-ok]') and p.locator('#xLook .qb-fixn').count() == 1 and 'Testova' in p.evaluate("[...document.querySelectorAll('#xLook .qb-out')].pop().textContent"), f'{L}: missing questions not shown'); p.screenshot(path=f'{OUT}/xmiss-{lang}-{width}.png')
            p.click('.qb-xdlg [data-p=b1]'); p.wait_for_timeout(250); p.click('.qb-xdlg [data-ok]'); p.wait_for_timeout(500); check(p, errs, f'test {L}')
            expect(calls(p, 'qx_make')[-1]['p_parts'] == ['mam'] and calls(p, 'qx_make')[-1]['p_versions'] == 4 and p.locator('[data-open]').count() == (7 if not DEMO else len(DEMO['booklets']) + 5), f'{L}: test page'); p.screenshot(path=f'{OUT}/xtest-{lang}-{width}.png', full_page=True)
            for k, n in (('b0', 2), ('all', 6), ('sheets', 3), ('seats', 1), ('keys', 2), ('solutions', 2)) if not DEMO else ():
                p.click(f'[data-open={k}]'); p.wait_for_selector('.qb-paper[data-ready]', timeout=9000); fr = p.frames[-1]
                expect(p.get_attribute('.qb-paper', 'data-ready') == str(n) and p.is_enabled('.qb-paper [data-p]'), f'{L}: {k} has {p.get_attribute(".qb-paper", "data-ready")} pages')
                if k == 'b0': expect(fr.evaluate("document.querySelectorAll('.q').length") == 10 and '9 < 10 = ?' in fr.evaluate("document.body.innerText") and fr.evaluate("document.querySelectorAll('.end').length === 1 && !!document.querySelector('.own') && [...document.querySelectorAll('.pg')].every((p, i, a) => p.querySelector('.ft').textContent.includes('№ 5 · 25.12.2026') && p.querySelector('.pn').textContent.includes(`${i + 1}`) && p.querySelector('.pn').textContent.includes(`/ ${a.length}`))"), f'{L}: booklet questions')
                if k == 'seats': expect(fr.evaluate("[...document.querySelectorAll('tbody tr')].map(r => r.cells[5].innerText + '/' + r.cells[6].innerText).join()") == '10/20,10/20,40/80', f'{L}: time in the seating list {fr.inner_text("body")[:200]}')
                if k == 'keys': expect('№ 9' in fr.evaluate("document.body.innerText"), f'{L}: bank numbers on the key')
                if k == 'solutions':   # sql/176: every question with this booklet's letter; flagged (№ 9) without explanation; text escaped
                    expect(fr.evaluate("document.querySelectorAll('.sv').length") == 20 and fr.evaluate("document.querySelectorAll('.sv p').length") == 18
                           and '<b>bold</b>' in fr.evaluate("document.body.innerText") and fr.evaluate("document.querySelectorAll('.slb b b').length") == 0, f'{L}: solutions paper')
                    if lang == 'kaa': fr.locator('.pg').first.screenshot(path=f'{OUT}/xsol-{width}.png')
                if k == 'sheets': expect(fr.evaluate("document.querySelectorAll('.pg:first-child circle').length") == 360 + 6, f'{L}: bubbles on the sheet')
                if k == 'sheets' and lang == 'en': p.screenshot(path=f'{OUT}/xpaper-{width}.png')
                check(p, errs, f'paper {k} {L}'); p.click('.qb-paper [data-c]'); p.wait_for_timeout(100)
            # results to the students (sql/119), then the list of tests: month, search, archive
            p.click('#xPub'); p.wait_for_timeout(150); p.click('dialog.ask button[value="1"]'); p.wait_for_timeout(400); check(p, errs, f'publish {L}')
            expect(calls(p, 'qx_set')[-1] == {'p_exam': 5, 'p_published': True}, f'{L}: publish call {calls(p, "qx_set")}')
            p.goto(BASE + 'bank.html#tests'); p.wait_for_timeout(500); check(p, errs, f'list {L}')
            expect(p.locator('.qb-xc').count() == 1 and p.locator('.qb-xm h3').count() == 1 and p.locator('.qb-tag.ok').count() == 1 and '62%' in p.inner_text('#xlL'), f'{L}: list of tests')
            p.screenshot(path=f'{OUT}/xlist-{lang}-{width}.png'); p.click('[data-arch=true]'); p.wait_for_timeout(150)
            expect(p.locator('.qb-xc').count() == 1 and '<i>test</i>' in p.inner_text('#xlL'), f'{L}: archive'); p.click('[data-arch=false]'); p.fill('#xlQ', 'zzz'); p.wait_for_timeout(300)
            expect(p.locator('.qb-xc').count() == 0, f'{L}: search'); p.goto(BASE + 'bank.html#tests/5'); p.wait_for_timeout(600)
            # a mistake in a question of the test (sql/114): find → change the key → cancel → open in the bank
            p.fill('#fxF [name=bk]', '101'); p.fill('#fxF [name=n]', '12'); p.click('#fxF button'); p.wait_for_timeout(300); check(p, errs, f'fix {L}')
            expect(p.locator('.qb-fxo li').count() == 4 and '<i>3</i>' in p.inner_text('.qb-fxo') and p.locator('.qb-fxo li.ok').count() == 1 and not p.locator('[data-fx=undo]').count(), f'{L}: found question')
            p.click('[data-fx=key]'); p.wait_for_timeout(150); check(p, errs, f'fix key {L}'); p.locator('.qb-dlg [name=k]').nth(3).check(); p.fill('.qb-dlg [name=nt]', 'Teacher checked'); p.click('.qb-dlg button[value=ok]'); p.wait_for_timeout(400)
            f = calls(p, 'qx_fix'); expect(len(f) == 1 and f[0]['p_action'] == 'key' and f[0]['p_letter'] == 3 and f[0]['p_booklet'] == 101 and f[0]['p_n'] == 12 and f[0]['p_note'] == 'Teacher checked', f'{L}: key call {f}')
            expect(p.locator('[data-fx=undo]').count() == 1 and p.locator('.qb-fxo li').nth(3).get_attribute('class').startswith('ok') and p.locator('.qb-fx details').count() == 1, f'{L}: after the key change')
            p.screenshot(path=f'{OUT}/xfix-{lang}-{width}.png', full_page=True)
            p.click('[data-fx=void]'); p.wait_for_timeout(150); p.click('dialog.ask button[value="1"]'); p.wait_for_timeout(400)
            expect(calls(p, 'qx_fix')[-1]['p_action'] == 'void' and not p.locator('.qb-fxo li.ok').count() and not p.locator('[data-fx=void]').count(), f'{L}: cancel')
            p.click('[data-fx=bank]'); p.wait_for_timeout(500); expect(p.evaluate('location.hash') == '#questions' and calls(p, 'qb_list')[-1]['p_search'] == '№3', f'{L}: open in the bank {calls(p, "qb_list")[-1]}')
            p.goto(BASE + 'bank.html#people'); p.reload(); p.wait_for_timeout(500); check(p, errs, f'people {L}')
            p.select_option('#ppF [name=who]', index=1); p.click('#ppF button'); p.wait_for_timeout(300); expect(p.locator('[data-rm]').count() == 1, f'{L}: teacher not added'); p.screenshot(path=f'{OUT}/people-{lang}-{width}.png')
            ctx.close()
    ctx, p, errs = open_page(br, 'uz', 'teacher', 1280, '#people', [{'subject': 'ma', 'lang': ''}]); check(p, errs, 'teacher')
    expect(p.locator('#tabs a').count() == 4 and not p.locator('#qbS, [data-tedit], [data-tnew], #ppF').count() and p.locator('.qb-q').count() > 0, 'teacher: sees admin controls or no questions')
    expect(p.locator('a[href="bank.html"]').count() >= 1, 'teacher with a subject: no menu item'); p.screenshot(path=f'{OUT}/teacher.png'); ctx.close()
    ctx, p, errs = open_page(br, 'uz', 'teacher', 1280); expect(not p.locator('.qb-q').count() and p.locator('a[href="bank.html"]:not(.active)').count() == 0 and not calls(p, 'qb_list'), 'teacher without a subject sees something'); ctx.close()
    ctx, p, errs = open_page(br, 'uz', 'student', 1280); expect('bank.html' not in p.url and not calls(p, 'qb_list'), f'student stays on the page {p.url}'); ctx.close()
    br.close()
print('\n'.join('FAIL  ' + x for x in problems) if problems else 'PASS  question bank page: 4 languages, 2 widths, admin, teacher, student'); sys.exit(bool(problems))
