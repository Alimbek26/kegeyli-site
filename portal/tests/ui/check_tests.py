"""Test practice page (tests.js, sql/79) in headless Chrome with invented questions and people (the repository is public).
Student: topics of the own grade, a round (click and keyboard), the explanation after each answer, reporting a question,
the result with mistakes, "my results". Reviewer (admin account): drafts, approve one / all shown, correct a question,
write a new one, reports, reviewers tab. 4 languages, 360 px and 1280 px, no JS errors, no sideways scroll, no raw keys.
Usage: python3 portal/tests/ui/check_tests.py [output folder for screenshots]"""
import http.server, json, os, re, socketserver, sys, threading
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-tests'
os.makedirs(OUT, exist_ok=True)

def questions():
    qs, n = [], 0
    for topic, k in (('Past simple', 6), ('Comparatives', 5), ('Some and any', 3)):
        for i in range(k):
            n += 1
            qs.append({'id': n, 'grade': 7, 'term': 2, 'topic': topic, 'prompt': f'She ___ to school yesterday. ({topic} {i + 1})',
                       'options': ['go', 'went', 'goes', 'going'], 'answer': 1, 'explanation': 'Yesterday shows a finished past action, so we use the past simple: went.',
                       'status': 'live' if n <= 11 else 'draft', 'source': 'ai' if n % 2 else 'teacher', 'checked_at': None, 'updated_at': '2026-12-14T10:00:00Z',
                       'times': 4 if n <= 3 else 0, 'right_n': 3 if n <= 3 else 0, 'open_reports': 1 if n == 2 else 0})
    return qs

RPC = """
window.__Q = %s; window.__SES = []; window.__ANS = [];
const live = () => window.__Q.filter(q => q.status === 'live');
window.__RPCFN = {
  tp_can_review: () => window.__ROLE === 'admin',
  tp_me: () => window.__ROLE === 'student' ? [{ student_id: 's1', class_name: '7-A', grade: 7 }] : [],
  tp_overview: () => live().length ? [{ grade: 7, term: 2, topics: new Set(live().map(q => q.topic)).size, questions: live().length }] : [],
  tp_topics: () => [...new Set(live().map(q => q.topic))].sort().map(t => { const ids = live().filter(q => q.topic === t).map(q => q.id), a = window.__ANS.filter(x => ids.includes(x.q));
    const s = window.__SES.filter(x => x.topic === t && x.done);
    return { topic: t, questions: ids.length, rounds: s.length, best: s.length ? Math.max(...s.map(x => Math.round(x.correct * 100 / x.total))) : null,
      answered: new Set(a.map(x => x.q)).size, right_n: new Set(a.filter(x => x.ok).map(x => x.q)).size }; }),
  tp_start: (a) => { const qs = live().filter(q => !a.p_topic || q.topic === a.p_topic).slice(0, a.p_n);
    if (!qs.length) return { __error: { message: 'no questions here yet' } };
    const s = { id: window.__SES.length + 1, grade: a.p_grade, term: a.p_term, topic: a.p_topic, ids: qs.map(q => q.id), total: qs.length, correct: 0, answered: 0, done: false };
    window.__SES.push(s);
    return { session: s.id, questions: qs.map(q => ({ id: q.id, topic: q.topic, prompt: q.prompt, options: q.options })) }; },
  tp_answer: (a) => { const s = window.__SES.find(x => x.id === a.p_session), q = window.__Q.find(x => x.id === a.p_question), ok = a.p_pick === q.answer;
    window.__ANS.push({ s: s.id, q: q.id, pick: a.p_pick, ok }); s.answered++; s.correct += ok ? 1 : 0; s.done = s.answered >= s.total;
    return { correct: ok, answer: q.answer, explanation: q.explanation, answered: s.answered, score: s.correct, total: s.total, done: s.done }; },
  tp_my_sessions: () => window.__SES.filter(s => s.answered).map(s => ({ id: s.id, subject: 'english', grade: s.grade, term: s.term, topic: s.topic, total: s.total, answered: s.answered,
    correct: s.correct, started_at: '2026-12-14T09:00:00Z', finished_at: s.done ? '2026-12-14T09:05:00Z' : null })).reverse()
    .concat([{ id: 90, subject: 'english', grade: 7, term: 2, topic: 'Some and any', total: 5, answered: 5, correct: 2, started_at: '2026-12-10T09:00:00Z', finished_at: '2026-12-10T09:04:00Z' }]),
  tp_my_topics: () => [{ subject: 'english', grade: 7, term: 2, topic: 'Some and any', answered: 5, right_n: 2 }, { subject: 'english', grade: 7, term: 2, topic: 'Past simple', answered: 6, right_n: 5 }],
  tp_session: (a) => { const s = window.__SES.find(x => x.id === a.p_session);
    const items = s ? window.__ANS.filter(x => x.s === s.id).map(x => { const q = window.__Q.find(y => y.id === x.q); return { id: q.id, topic: q.topic, prompt: q.prompt, options: q.options, pick: x.pick, correct: x.ok, answer: q.answer, explanation: q.explanation }; })
      : window.__Q.slice(0, 5).map((q, i) => ({ id: q.id, topic: q.topic, prompt: q.prompt, options: q.options, pick: i < 2 ? 1 : 0, correct: i < 2, answer: 1, explanation: q.explanation }));
    return { id: a.p_session, grade: 7, term: 2, topic: s ? s.topic : 'Some and any', total: items.length, correct: items.filter(x => x.correct).length, answered: items.length, started_at: '2026-12-10T09:00:00Z', finished_at: '2026-12-10T09:04:00Z', items }; },
  tp_report: () => null,
  tp_review_counts: () => [{ drafts: window.__Q.filter(q => q.status === 'draft').length, live: live().length, retired: window.__Q.filter(q => q.status === 'retired').length, reports: 1 }],
  tp_review_list: (a) => window.__Q.filter(q => (!a.p_status || q.status === a.p_status) && (!a.p_grade || q.grade === a.p_grade)),
  tp_review_set: (a) => { const st = { approve: 'live', retire: 'retired', draft: 'draft' }[a.p_action]; let n = 0; window.__Q.forEach(q => { if (a.p_ids.includes(q.id) && q.status !== st) { q.status = st; n++; } }); return n; },
  tp_review_save: (a) => { if (a.p_id) Object.assign(window.__Q.find(q => q.id === a.p_id), { prompt: a.p_prompt, options: a.p_options, answer: a.p_answer, explanation: a.p_explanation });
    else window.__Q.push({ id: 99, grade: a.p_grade, term: a.p_term, topic: a.p_topic, prompt: a.p_prompt, options: a.p_options, answer: a.p_answer, explanation: a.p_explanation, status: 'draft', source: 'teacher', times: 0, right_n: 0, open_reports: 0 });
    return a.p_id || 99; },
  tp_reports_list: () => [{ id: 1, question_id: 2, note: 'Eki durıs juwap bar', created_at: '2026-12-13T10:00:00Z', reporter: 'Testova Aygúl' }],
  tp_reports_close: () => 1
};""" % json.dumps(questions(), ensure_ascii=False)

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

def open_page(br, lang, role, width, hash_='', empty=False):
    ctx = br.new_context(viewport={'width': width, 'height': 860}, device_scale_factor=1, is_mobile=width <= 420, has_touch=width <= 420)
    ctx.add_init_script(f"window.__DATA = {json.dumps(DATA, ensure_ascii=False)}; window.__ROLE = '{role}'; localStorage.setItem('portal-lang', '{lang}');" + RPC
                        + ("window.__Q.forEach(q => { q.status = 'draft'; });" if empty else ''))
    ctx.route(re.compile(r'https://cdn\.jsdelivr\.net/npm/@supabase/.*'), lambda r: r.fulfill(body=FAKE, content_type='application/javascript'))
    ctx.route(re.compile(r'https://fonts\.(googleapis|gstatic)\.com/.*'), lambda r: r.abort())
    ctx.route(re.compile(r'.*/portal/data/.*\.json.*'), lambda r: r.fulfill(body='{}', content_type='application/json'))
    p = ctx.new_page(); errs = []
    p.on('pageerror', lambda e: errs.append(str(e)))
    p.on('console', lambda m: m.type == 'error' and 'net::ERR' not in m.text and '404' not in m.text and errs.append(m.text))
    p.goto(BASE + 'tests.html' + hash_); p.wait_for_timeout(600)
    return ctx, p, errs

def check(p, errs, label):
    if errs: problems.append(f'{label}: JS error {errs}')
    sw = p.evaluate('document.documentElement.scrollWidth'); vw = p.evaluate('innerWidth')
    if sw > vw + 1: problems.append(f'{label}: page is {sw}px wide on a {vw}px screen (sideways scroll)')
    txt = p.evaluate('document.body.innerText + [...document.querySelectorAll("[placeholder],[title],[aria-label]")].map(e => (e.placeholder || "") + " " + e.title + " " + (e.getAttribute("aria-label") || "")).join(" ")')
    raw = sorted(set(re.findall(r'\btp_[a-z_]+\b', txt)))
    if raw: problems.append(f'{label}: untranslated keys {raw}')
    if 'undefined' in txt or 'NaN' in txt: problems.append(f'{label}: "undefined" or "NaN" on the page')
def expect(cond, msg):
    if not cond: problems.append(msg)
calls = lambda p, name: [c['a'] for c in (p.evaluate('window.__RPC') or []) if c['name'] == name]

with sync_playwright() as pw:
    br = pw.chromium.launch()
    for lang in ('kaa', 'en', 'uz', 'ru'):
        for width in (360, 1280):
            L = f'{lang} {width}'
            # ---- student: topics ----
            ctx, p, errs = open_page(br, lang, 'student', width)
            check(p, errs, f'practice {L}')
            expect(p.locator('#nav a.active[href="tests.html"]').count() == 1, f'{L}: menu item not marked')
            expect(p.locator('.tp-topic').count() == 2, f'{L}: topic cards {p.locator(".tp-topic").count()} (the draft topic must not show)')
            expect(p.locator('#tabs a').count() == 2, f'{L}: a student sees only 2 tabs')
            expect(p.locator('[data-grade].on').count() == 1 and '7' in p.inner_text('[data-grade].on'), f'{L}: own grade not chosen')
            p.screenshot(path=f'{OUT}/practice-{lang}-{width}.png', full_page=True)
            # ---- a topic round: 5 questions, 1 wrong by click, the rest by keyboard ----
            p.click('.tp-topic:nth-of-type(1) [data-start]'); p.wait_for_timeout(300)
            check(p, errs, f'round {L}')
            expect(p.is_hidden('#tabs') and p.locator('.tp-opt').count() == 4, f'{L}: round view not shown')
            page_src = p.content()
            expect('Yesterday shows' not in page_src, f'{L}: the explanation is on the page before answering')
            wrong = p.locator('.tp-opt', has_text=re.compile(r'^\s*[A-D]\s*go\s*$')).first
            wrong.click(); p.wait_for_timeout(250)
            expect(p.locator('.tp-fb.no').count() == 1 and p.locator('.tp-opt.ok').count() == 1 and p.locator('.tp-opt.no').count() == 1, f'{L}: wrong answer feedback missing')
            expect('Yesterday shows' in p.inner_text('.tp-fb'), f'{L}: explanation missing after the answer')
            check(p, errs, f'round answered {L}')
            if lang == 'en' or width == 360: p.screenshot(path=f'{OUT}/round-wrong-{lang}-{width}.png', full_page=True)
            p.click('#tpRep'); p.wait_for_timeout(150)
            p.fill('dialog.tp-dlg [name=note]', 'typo'); p.click('#rpOk'); p.wait_for_timeout(250)
            expect(calls(p, 'tp_report') == [{'p_question': 7, 'p_note': 'typo'}], f'{L}: report call {calls(p, "tp_report")}')
            expect(p.is_disabled('#tpRep'), f'{L}: report button still active after reporting')
            p.click('#tpNext'); p.wait_for_timeout(150)
            for i in range(4):
                order = p.eval_on_selector_all('.tp-opt span', 'e => e.map(x => x.textContent)')
                p.keyboard.press(str(order.index('went') + 1)); p.wait_for_timeout(250)
                expect(p.locator('.tp-fb.ok').count() == 1, f'{L}: keyboard answer {i + 2} not marked right')
                if i == 0 and (lang == 'en' or width == 360): p.screenshot(path=f'{OUT}/round-right-{lang}-{width}.png', full_page=True)
                p.keyboard.press('Enter'); p.wait_for_timeout(200)
            check(p, errs, f'result {L}')
            expect(p.locator('.tp-res').count() == 1 and '80%' in p.inner_text('.tp-res'), f'{L}: result not 80 %: {p.inner_text("#view")[:80]}')
            expect(p.locator('.tp-list .tp-item.no').count() >= 1, f'{L}: the mistake is not listed')
            expect(len(calls(p, 'tp_answer')) == 5, f'{L}: answer calls {len(calls(p, "tp_answer"))}')
            p.screenshot(path=f'{OUT}/result-{lang}-{width}.png', full_page=True)
            # ---- my results ----
            p.click('.tp-res-acts a'); p.wait_for_timeout(300)
            expect(p.locator('.tp-topic.tried').count() == 1, f'{L}: the practised topic is not marked')
            p.click('#tabs a[href="#results"]'); p.wait_for_timeout(300)
            check(p, errs, f'results {L}')
            expect(p.locator('.tp-hist').count() == 2 and p.locator('[data-weak]').count() == 1, f'{L}: history or weak topics missing')
            p.screenshot(path=f'{OUT}/results-{lang}-{width}.png', full_page=True)
            p.click('.tp-hist >> nth=1'); p.wait_for_timeout(300)
            check(p, errs, f'past round {L}')
            expect(p.locator('.tp-res').count() == 1 and p.locator('div.tp-list .tp-item.no').count() == 3, f'{L}: past round not shown')
            # students cannot reach the review tab by address
            p.goto(BASE + 'tests.html#review'); p.wait_for_timeout(300)
            expect(p.locator('.tp-rq').count() == 0 and not calls(p, 'tp_review_list'), f'{L}: a student reached the review tab')
            ctx.close()

            # ---- student, nothing approved yet ----
            ctx, p, errs = open_page(br, lang, 'student', width, empty=True)
            check(p, errs, f'empty {L}')
            expect(p.locator('.empty').count() == 1 and p.locator('.tp-topic').count() == 0, f'{L}: empty state missing')
            ctx.close()

            # ---- reviewer (admin) ----
            ctx, p, errs = open_page(br, lang, 'admin', width, '#review')
            check(p, errs, f'review {L}')
            expect(p.locator('#tabs a').count() == 4, f'{L}: admin tabs')
            expect(p.locator('.tp-rq.draft').count() == 3, f'{L}: drafts shown {p.locator(".tp-rq").count()}')
            expect(p.locator('.tp-rq-o li.ok').count() == 3, f'{L}: right answers not marked for the reviewer')
            p.screenshot(path=f'{OUT}/review-{lang}-{width}.png', full_page=True)
            p.click('.tp-rq [data-edit] >> nth=0'); p.wait_for_timeout(150)
            expect(p.input_value('dialog.tp-dlg [name=opt1]') == 'went' and p.is_checked('#eA1'), f'{L}: edit dialog not filled')
            check(p, errs, f'edit dialog {L}')
            if width == 360 or lang == 'en': p.screenshot(path=f'{OUT}/edit-{lang}-{width}.png')
            p.fill('dialog.tp-dlg [name=opt0]', ''); p.click('#eOk'); p.wait_for_timeout(100)
            expect(p.is_visible('#eErr') and not calls(p, 'tp_review_save'), f'{L}: an empty option was accepted')
            p.fill('dialog.tp-dlg [name=opt0]', 'gone'); p.click('#eOk'); p.wait_for_timeout(300)
            sv = calls(p, 'tp_review_save')
            expect(sv and sv[-1]['p_id'] == 12 and sv[-1]['p_options'] == ['gone', 'went', 'goes', 'going'] and sv[-1]['p_answer'] == 1, f'{L}: save call {sv}')
            p.click('[data-all]'); p.wait_for_timeout(150); p.click('dialog.ask button:not(.ghost)'); p.wait_for_timeout(300)
            st = calls(p, 'tp_review_set')
            expect(st and st[-1] == {'p_ids': [12, 13, 14], 'p_action': 'approve'}, f'{L}: approve-all call {st}')
            expect(p.locator('.tp-rq').count() == 0, f'{L}: approved drafts still listed')
            p.click('[data-st=reports]'); p.wait_for_timeout(300)
            check(p, errs, f'reports {L}')
            expect(p.locator('.tp-rq').count() == 1 and 'Eki durıs juwap bar' in p.inner_text('.tp-rep-n'), f'{L}: report not shown')
            p.click('[data-close-rep]'); p.wait_for_timeout(200)
            expect(calls(p, 'tp_reports_close') == [{'p_question': 2}], f'{L}: close report call')
            p.click('#rvNew'); p.wait_for_timeout(150)
            p.fill('#eTopic', 'Past simple'); p.fill('#ePrompt', 'We ___ a film last night.')
            for i, v in enumerate(['watch', 'watched', 'watches', 'watching']): p.fill(f'dialog.tp-dlg [name=opt{i}]', v)
            p.click('#eOk'); p.wait_for_timeout(100)
            expect(p.is_visible('#eErr'), f'{L}: a question without a marked answer was accepted')
            p.check('#eA1'); p.click('#eOk'); p.wait_for_timeout(300)
            sv = calls(p, 'tp_review_save')
            expect(sv[-1]['p_id'] is None and sv[-1]['p_answer'] == 1 and sv[-1]['p_term'] == 2, f'{L}: new question call {sv[-1]}')
            expect(p.locator('.tp-rq.draft').count() == 1, f'{L}: the new question is not shown as a draft')
            p.click('#tabs a[href="#people"]'); p.wait_for_timeout(300)
            check(p, errs, f'people {L}')
            expect('Oqıtıwshıev Bekbol' in p.inner_text('#view') and p.locator('#ppPick option').count() == 2, f'{L}: reviewers tab')
            p.select_option('#ppPick', index=1); p.click('#ppAdd'); p.wait_for_timeout(200)
            w = [x for x in (p.evaluate('window.__WRITES') or []) if x['name'] == 'tp_reviewers']
            expect(w and w[-1]['op'] == 'insert' and w[-1]['v']['subject'] == 'english', f'{L}: add reviewer write {w}')
            if lang == 'en': p.screenshot(path=f'{OUT}/people-{lang}-{width}.png', full_page=True)
            ctx.close()
    br.close()
srv.shutdown()
print('\n'.join(problems) if problems else 'PASS  test practice page: student round, results, review and reviewers in 4 languages, 2 widths')
sys.exit(1 if problems else 0)
