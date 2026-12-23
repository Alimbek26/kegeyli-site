"""Student page tab "Match" (student-match.js, sql/175, Edge Function essay-coach action "match") in headless Chrome with invented data.
Checks: the tab is shown with the essay tab to counsellors/admins only; "What Claude sees" lists certificates, averages and the
applications with their requirements; a run goes to the function with action match and the result shows the mix, one card per
application (fit, why, missing, next step), the current tracker value and Save buttons; Save / Save all call um_apply; text escaped;
no applications = message and no button. 4 languages, 360 px and 1280 px, no JS errors, no sideways scroll, no untranslated keys.
Usage: CHROME=/usr/bin/google-chrome python3 portal/tests/ui/check_student_match.py [output folder]"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-match'
sys.argv = [sys.argv[0], OUT]
src = open(os.path.join(HERE, 'check_student_tools.py'), encoding='utf-8').read()
__file__ = os.path.join(HERE, 'check_student_tools.py')
exec(src[:src.index('with sync_playwright() as pw:')])
os.makedirs(OUT, exist_ok=True)

FACTS = {'grade': 11, 'certificates': [{'type': 'IELTS (Academic)', 'result': '6.5', 'valid_to': '2028-01-01'},
                                        {'type': 'National subject certificate', 'subject': 'Matematika', 'level': 'A', 'result': '68'}],
         'averages': [{'subject': 'Matematika', 'avg10': 8.9, 'marks': 40}, {'subject': 'Fizika', 'avg10': 6.1, 'marks': 30}],
         'applications': [{'id': 21, 'university': 'Test University <i>A</i>', 'country': 'Kazakhstan', 'program': 'CS', 'deadline': '2027-01-05', 'now_category': None,
                           'requirements': {'ielts_min': 6, 'sat_min': 1240, 'tests': 'IELTS 6.0 and SAT 1240'}},
                          {'id': 22, 'university': 'Second University', 'country': 'Turkey', 'deadline': None, 'now_category': 'reach', 'requirements': {}},
                          {'id': 23, 'university': 'Third University', 'country': 'Hungary', 'now_category': 'match', 'requirements': {'tests': 'Interview'}}]}
RES = {'summary': 'Two reaches, no safety. <script>x</script>', 'profile': 'Strong maths, no SAT yet.',
       'apps': [{'id': 21, 'fit': 'reach', 'why': 'SAT 1240 needed, none yet.', 'missing': ['SAT 1240'], 'next': 'Book the March SAT.'},
                {'id': 22, 'fit': 'unknown', 'why': 'No requirements recorded.', 'missing': ['Requirements'], 'next': 'Open the official page.'},
                {'id': 23, 'fit': 'match', 'why': 'Interview only.', 'missing': [], 'next': 'Prepare for the interview.'}],
       'gaps': ['Add one safety university.']}
HOME = {'facts': FACTS, 'last': {'id': 3, 'created_at': '2026-12-21T05:00:00Z', 'author': 'Másláhátshi Test', 'model': 'claude-haiku-5-5', 'lang': 'en', 'status': 'done', 'result': RES, 'facts': FACTS},
        'day_left': 39, 'runs': 1}
RPC += """window.__RPCFN.ec_me = () => ({can: true, admin: true, model: 'claude-haiku-5-5', day_n: 40, day_left: 37, month_usd: 5, month_spent: 0.42});
window.__RPCFN.ec_list = () => []; window.__RPCFN.ec_apps = () => [];
window.__RPCFN.um_home = () => window.__UM;
window.__RPCFN.us_home = (a) => { window.__USH = a; return ({grade: 11, day_left: 3, today: '2026-12-24', have: window.__USD || [], unis: [{id: 1, name: 'Test <b>One</b>', country: 'Hungary', subjects: ['it'], scholarship: 'full'}, {id: 2, name: 'Two', country: 'Turkey', subjects: ['med']}],
  last: {id: 8, result: {summary: 'Two picks.', picks: [{id: 1, fit: 'match', why: 'w', check: '', basis: 'general'}, {id: 2, fit: 'reach', why: 'w', check: 'c', basis: 'recorded'}], missing: []}, prefs: {subjects: ['it'], countries: [], scholarship: 'any'}}}); };
window.__RPCFN.us_add = (a) => { window.__USA = a; window.__USD = a.p_ids; return a.p_ids.length; };
window.__RPCFN.um_apply = (a) => { (window.__UMA = window.__UMA || []).push([a.p_app, a.p_category]); return true; };"""

def setup(ctx, home, fn=None):
    def cfg(route):
        r = route.fetch(); route.fulfill(response=r, body=r.text().replace('  essay: false,', '  essay: true,'))
    ctx.route(re.compile(r'.*/portal/config\.js.*'), cfg)
    ctx.add_init_script(f"window.__UM = {json.dumps(home, ensure_ascii=False)}; sessionStorage.removeItem('kq-ec');")
    if fn: ctx.route(re.compile(r'.*/functions/v1/essay-coach'), fn)
def keys(p, label):
    txt = p.evaluate('document.body.innerText')
    raw = sorted(set(re.findall(r'\b(?:um|ec)_[a-z_]+\b', txt)))
    if raw: problems.append(f'{label}: untranslated keys {raw}')

PAGE = f'student.html?id={U(1)}#match'
with sync_playwright() as pw:
    br = pw.chromium.launch(**({'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}))
    for lang in ('kaa', 'en', 'uz', 'ru'):
        for width in (360, 1280):
            L = f'{lang} {width}'
            ctx, p, errs = open_page(br, 'student.html', lang, 'admin', width)
            setup(ctx, HOME); p.goto(BASE + PAGE); p.wait_for_timeout(900)
            check(p, errs, f'match {L}'); keys(p, f'match {L}')
            expect(p.locator('.sp-tabs [data-tab=match].on').count() == 1 and p.locator('.sp-tabs [data-tab=essay]').count() == 1, f'{L}: tabs')
            expect(p.locator('.um-app').count() == 3 and p.locator('.um-m').count() == 4, f'{L}: cards / mix')
            expect(p.locator('.um-app .um-h .um-fit.g3').count() == 1 and p.locator('.um-app .um-h .um-fit.off').count() == 1, f'{L}: fit chips')
            expect(p.locator('[data-um-save]').count() == 1 and p.locator('[data-um=all]').count() == 1, f'{L}: save buttons ({p.locator("[data-um-save]").count()})')
            expect('<script>' in p.inner_text('.um-sum') and '<i>A</i>' in p.inner_text('.um-list'), f'{L}: escaped')
            p.click('.um-facts summary'); p.wait_for_timeout(100)
            expect(p.locator('.um-tags li').count() == 2 and p.locator('.um-avg li').count() == 2 and p.locator('.um-reqs li').count() == 3, f'{L}: facts')
            p.screenshot(path=f'{OUT}/match-{lang}-{width}.png', full_page=True)
            ctx.close()

    got = []
    def fn(route):
        got.append(json.loads(route.request.post_data)); route.fulfill(status=200, body=json.dumps({'ok': True, 'id': 4, 'result': RES}), content_type='application/json', headers={'Access-Control-Allow-Origin': '*'})
    ctx, p, errs = open_page(br, 'student.html', 'en', 'admin', 1280)
    setup(ctx, HOME, fn); p.goto(BASE + PAGE); p.wait_for_timeout(900)
    p.click('[data-um-lang=uz]'); p.click('[data-um-model="claude-sonnet-5-5"]'); p.click('[data-um=go]'); p.wait_for_timeout(700)
    expect(got and got[0] == {'action': 'match', 'student': U(1), 'lang': 'uz', 'model': 'claude-sonnet-5-5'}, f'request {got[:1]}')
    p.click('[data-um-save]'); p.wait_for_timeout(400)
    p.click('[data-um=all]'); p.wait_for_timeout(400)
    expect(p.evaluate('window.__UMA') == [[21, 'reach'], [21, 'reach']], f'um_apply calls {p.evaluate("window.__UMA")}')
    check(p, errs, 'flow'); ctx.close()

    ctx, p, errs = open_page(br, 'student.html', 'en', 'admin', 1280)
    setup(ctx, {'facts': {**FACTS, 'applications': []}, 'last': None, 'day_left': 40, 'runs': 0}); p.goto(BASE + PAGE); p.wait_for_timeout(900)
    expect(p.locator('[data-um=go]').count() == 0 and 'no open applications' in p.inner_text('#umx'), 'no applications state')
    # suggested universities (uni-suggest.js, sql/187; the whole flow is in check_uni_suggest.py)
    p.click('[data-us-a=toggle]'); p.wait_for_timeout(400)
    expect(p.evaluate('window.__USH') == {'p_student': U(1), 'p_gm': None} and p.locator('.us-card').count() == 2 and '<b>One</b>' in p.inner_text('.us-grid'), 'saved suggestion of a school student')
    p.click('[data-us-a=all]'); p.screenshot(path=f'{OUT}/suggest-school.png', full_page=True); p.click('[data-us-a=add]'); p.wait_for_timeout(600)
    expect(p.evaluate('window.__USA') == {'p_run': 8, 'p_ids': [1, 2]} and p.locator('.us-card.have').count() == 2, 'added to the tracker')
    keys(p, 'suggest'); check(p, errs, 'empty'); ctx.close(); br.close()
print('\n'.join('FAIL  ' + x for x in problems) if problems else 'PASS  student page, university match: 4 languages, 2 widths, run, save, empty'); sys.exit(bool(problems))
