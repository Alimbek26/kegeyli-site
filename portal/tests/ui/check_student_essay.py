"""Student page tab "Essay" (student-essay.js, sql/174, Edge Function essay-coach) in headless Chrome with invented people and text.
The feature switch is turned on for the test (config.js is served with essay: true). Checks: the tab is shown to a counsellor/admin
(ec_me can) and hidden for others; the form counts words against the limit and keeps a draft; a check goes to the function and opens
the result (score ring, 5 bars with change against the previous draft, strengths, priorities, notes marked in the essay, questions);
model text is escaped; limits from the function become a message; the list of earlier checks; delete asks first.
4 languages, 360 px and 1280 px, no JS errors, no sideways scroll, no untranslated keys. Reuses the set-up of check_student_tools.py.
Usage: CHROME=/usr/bin/google-chrome python3 portal/tests/ui/check_student_essay.py [output folder]"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-essay'
sys.argv = [sys.argv[0], OUT]
src = open(os.path.join(HERE, 'check_student_tools.py'), encoding='utf-8').read()
__file__ = os.path.join(HERE, 'check_student_tools.py')
exec(src[:src.index('with sync_playwright() as pw:')])
os.makedirs(OUT, exist_ok=True)

ESSAY = ('When I was twelve, the water in our village canal turned salty and my grandfather’s melons died. '
         'I like science because it explains the world. I started testing the water with a kit from our school lab, '
         'and every evening I wrote the numbers in a notebook.\n\nThis taught me patience. <b>bold?</b> I want to study environmental engineering.')
FB = {'overall': 'A real story with a strong start. <script>x</script>', 'fit': 'partly', 'fit_note': 'It talks about the past more than the goal.',
      'scores': {'prompt': 3, 'story': 4, 'structure': 3, 'voice': 4, 'language': 3},
      'strengths': ['The canal and the melons make a vivid opening.', 'The notebook shows real effort.'],
      'priorities': [{'title': 'Show what changed in you', 'why': 'Readers want reflection.', 'how': 'Add one moment when the numbers surprised you.'},
                     {'title': 'Cut general lines', 'why': 'They hide your voice.', 'how': 'Replace the line about science with your own detail.'}],
      'notes': [{'quote': 'I like science because it explains the world', 'comment': 'Too general: what in particular?'},
                {'quote': 'This taught me patience', 'comment': 'Show it, do not tell it.'}, {'quote': 'not in the essay', 'comment': 'A note without a place.'}],
      'questions': ['What did your grandfather say?', 'What will you do with the degree?']}
REV = {'id': 12, 'student_id': None, 'application_id': 5, 'uni': 'Test University · Environmental Engineering', 'prompt': 'Describe a problem you want to solve.',
       'essay': ESSAY, 'words': 70, 'word_limit': 650, 'lang': 'en', 'model': 'claude-haiku-5-5', 'status': 'done', 'feedback': FB,
       'err': None, 'created_at': '2026-12-21T05:00:00Z', 'author': 'Másláhátshi Test'}
LIST = [{'id': 12, 'created_at': '2026-12-21T05:00:00Z', 'author': 'Másláhátshi Test', 'uni': REV['uni'], 'prompt': REV['prompt'], 'words': 70, 'word_limit': 650,
         'lang': 'en', 'model': 'claude-haiku-5-5', 'status': 'done', 'scores': FB['scores'], 'mine': True},
        {'id': 8, 'created_at': '2026-12-14T05:00:00Z', 'author': 'Másláhátshi Test', 'uni': REV['uni'], 'prompt': REV['prompt'], 'words': 52, 'word_limit': 650,
         'lang': 'en', 'model': 'claude-haiku-5-5', 'status': 'done', 'scores': {'prompt': 2, 'story': 3, 'structure': 3, 'voice': 2, 'language': 3}, 'mine': True},
        {'id': 3, 'created_at': '2026-12-10T05:00:00Z', 'author': 'Admin', 'uni': None, 'prompt': None, 'words': 40, 'word_limit': None,
         'lang': 'en', 'model': 'claude-haiku-5-5', 'status': 'failed', 'scores': None, 'mine': False}]
RPC += """window.__RPCFN.ec_me = () => (window.__EC_CAN === false ? {can: false} : {can: true, admin: true, model: 'claude-haiku-5-5', day_n: 40, day_left: 37, month_usd: 5, month_spent: 0.42});
window.__RPCFN.ec_list = () => window.__EC_LIST || [];
window.__RPCFN.ec_apps = () => [{id: 5, uni: 'Test University', program: 'Environmental Engineering', deadline: '2027-01-05', stage: 'preparing'}];
window.__RPCFN.ec_get = (a) => (window.__EC_REV ? {...window.__EC_REV, id: a.p_id} : null);
window.__RPCFN.ec_delete = () => { window.__EC_DEL = (window.__EC_DEL || 0) + 1; return true; };
window.__RPCFN.ec_set = (a) => ({can: true, admin: true, model: a.p_model, day_n: a.p_day, day_left: 3, month_usd: a.p_month, month_spent: 0});"""

def setup(ctx, can=True, fn=None):
    def cfg(route):
        r = route.fetch(); route.fulfill(response=r, body=r.text().replace('  essay: false,', '  essay: true,'))
    ctx.route(re.compile(r'.*/portal/config\.js.*'), cfg)
    ctx.add_init_script(f"window.__EC_CAN = {'true' if can else 'false'}; window.__EC_LIST = {json.dumps(LIST, ensure_ascii=False)}; window.__EC_REV = {json.dumps(REV, ensure_ascii=False)}; sessionStorage.removeItem('kq-ec');")
    if fn: ctx.route(re.compile(r'.*/functions/v1/essay-coach'), fn)

def keys(p, label):
    txt = p.evaluate('document.body.innerText + [...document.querySelectorAll("[placeholder],[title]")].map(e => e.placeholder + " " + e.title).join(" ")')
    raw = sorted(set(re.findall(r'\bec_[a-z_]+\b', txt)))
    if raw: problems.append(f'{label}: untranslated keys {raw}')

PAGE = f'student.html?id={U(1)}#essay'
with sync_playwright() as pw:
    br = pw.chromium.launch(**({'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}))
    for lang in ('kaa', 'en', 'uz', 'ru'):
        for width in (360, 1280):
            L = f'{lang} {width}'
            ctx, p, errs = open_page(br, 'student.html', lang, 'admin', width)
            setup(ctx); p.goto(BASE + PAGE); p.wait_for_timeout(900)
            check(p, errs, f'home {L}'); keys(p, f'home {L}')
            expect(p.locator('.sp-tabs [data-tab=essay].on').count() == 1, f'{L}: essay tab not open')
            expect(p.locator('#ecForm').count() == 1 and p.locator('#ecApp option').count() == 2 and p.locator('.ec-item').count() == 3, f'{L}: form / list')
            expect(p.locator('.ec-item .ec-d.up').count() == 1, f'{L}: change against the earlier draft in the list')
            expect(p.locator('.ec-set').count() == 1, f'{L}: admin settings')
            p.fill('#ecLimit', '30'); p.fill('#ecEssay', ESSAY); p.wait_for_timeout(100)
            expect(p.locator('#ecCount .ec-over').count() == 1, f'{L}: over-limit warning')
            p.screenshot(path=f'{OUT}/home-{lang}-{width}.png', full_page=True)
            p.click('.ec-item >> nth=0'); p.wait_for_timeout(300)
            check(p, errs, f'review {L}'); keys(p, f'review {L}')
            expect(p.locator('.ec-ring').count() == 1 and p.inner_text('.ec-ring').startswith('17'), f'{L}: ring total')
            expect(p.locator('.ec-sc').count() == 5 and p.locator('.ec-sc .ec-d').count() == 3, f'{L}: bars + changes ({p.locator(".ec-sc .ec-d").count()})')
            expect(p.locator('.ec-mk').count() == 2 and p.locator('.ec-notes li').count() == 3 and p.locator('.ec-notes li[data-ec-mk]').count() == 2, f'{L}: notes marked in the essay')
            expect('<script>' in p.inner_text('.ec-sum') and '<b>bold?</b>' in p.inner_text('.ec-essay') and p.locator('.ec-essay b').count() == 0, f'{L}: escaped')
            expect(p.locator('.ec-fix li').count() == 2 and p.locator('.ec-good li').count() == 2 and p.locator('.ec-qs li').count() == 2, f'{L}: sections')
            p.screenshot(path=f'{OUT}/review-{lang}-{width}.png', full_page=True)
            ctx.close()

    # a check: the form goes to the function, the result opens; then limits; draft kept; delete
    got = []
    def fn_ok(route):
        got.append(json.loads(route.request.post_data)); route.fulfill(status=200, body=json.dumps({'ok': True, 'id': 12, 'feedback': FB}), content_type='application/json', headers={'Access-Control-Allow-Origin': '*'})
    ctx, p, errs = open_page(br, 'student.html', 'en', 'admin', 1280)
    setup(ctx, fn=fn_ok); p.goto(BASE + PAGE); p.wait_for_timeout(900)
    p.select_option('#ecApp', '5'); p.fill('#ecPrompt', 'Describe a problem.'); p.fill('#ecLimit', '650'); p.fill('#ecEssay', ESSAY)
    p.click('[data-ec-lang=uz]'); p.click('[data-ec-model="claude-sonnet-5-5"]')
    p.reload(); p.wait_for_timeout(900)
    expect(p.input_value('#ecEssay') == ESSAY and p.input_value('#ecLimit') == '650' and p.locator('[data-ec-lang=uz].on').count() == 1, 'draft not kept after reload')
    p.click('[data-ec-model="claude-sonnet-5-5"]'); p.click('[data-ec=go]'); p.wait_for_timeout(700)
    expect(got and got[0]['app'] == 5 and got[0]['lang'] == 'uz' and got[0]['model'] == 'claude-sonnet-5-5' and got[0]['limit'] == 650 and got[0]['essay'] == ESSAY, f'request body {got[:1]}')
    expect(p.locator('.ec-ring').count() == 1, 'result did not open after the check')
    expect(p.evaluate("localStorage.getItem('ec-draft-' + new URLSearchParams(location.search).get('id'))") is None, 'draft not cleared')
    p.click('[data-ec=redraft]'); p.wait_for_timeout(200)
    expect(p.input_value('#ecEssay') == ESSAY and p.input_value('#ecPrompt') == REV['prompt'], 'new draft not prefilled')
    p.click('.ec-item >> nth=0'); p.wait_for_timeout(300); p.click('[data-ec=del]'); p.wait_for_timeout(300)
    btn = p.locator('dialog[open] button, .modal button').filter(has_text=re.compile('Delete'))
    if btn.count(): btn.last.click(); p.wait_for_timeout(300)
    expect(p.evaluate('window.__EC_DEL || 0') == 1, 'delete did not ask / run')
    check(p, errs, 'flow'); ctx.close()

    def fn_lim(route): route.fulfill(status=400, body=json.dumps({'ok': False, 'reason': 'day limit'}), content_type='application/json', headers={'Access-Control-Allow-Origin': '*'})
    ctx, p, errs = open_page(br, 'student.html', 'en', 'admin', 1280)
    setup(ctx, fn=fn_lim); p.goto(BASE + PAGE); p.wait_for_timeout(900)
    p.fill('#ecEssay', ESSAY); p.click('[data-ec=go]'); p.wait_for_timeout(600)
    expect('No checks left today' in p.inner_text('body') and p.input_value('#ecEssay') == ESSAY, 'day limit message / essay kept')
    p.fill('#ecEssay', 'too short'); p.click('[data-ec=go]'); p.wait_for_timeout(300)
    expect('too short' in p.inner_text('body'), 'short essay message')
    errs[:] = [e for e in errs if '400 (Bad Request)' not in e]; check(p, errs, 'limits'); ctx.close()

    # not a counsellor: no tab
    ctx, p, errs = open_page(br, 'student.html', 'en', 'admin', 1280)
    setup(ctx, can=False); p.goto(BASE + PAGE); p.wait_for_timeout(900)
    expect(p.locator('.sp-tabs [data-tab=essay]').count() == 0 and p.locator('#eco').count() == 0, 'tab shown to someone who may not use it')
    check(p, errs, 'no rights'); ctx.close(); br.close()
print('\n'.join('FAIL  ' + x for x in problems) if problems else 'PASS  student page, essay coach: 4 languages, 2 widths, check flow, limits, rights'); sys.exit(bool(problems))
