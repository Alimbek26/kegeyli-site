"""Report drafts with Claude (report-draft.js, sql/178, Edge Function essay-coach action "report") in headless Chrome with invented numbers.
Checks: the "Draft with Claude" button is in the report editor only when rd_me says ok; the dialog shows the four kinds, the period
chips, the test list for "Paper test results", language and model chips, and the numbers Claude will get (rd_preview); the request
sends action report + kind + dates + language + model; the draft goes into the editor (title, heading, paragraph, list) and the
text is escaped; a filled report asks before replacing. 4 languages, 360 px and 1280 px, no JS errors, no sideways scroll,
no untranslated keys.
Usage: CHROME=/usr/bin/google-chrome python3 portal/tests/ui/check_report_draft.py [output folder]"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-rdraft'
sys.argv = [sys.argv[0], OUT]
src = open(os.path.join(HERE, 'check_student_tools.py'), encoding='utf-8').read()
__file__ = os.path.join(HERE, 'check_student_tools.py')
exec(src[:src.index('with sync_playwright() as pw:')])
os.makedirs(OUT, exist_ok=True)

FACTS = {'period_from': '2026-12-01', 'period_to': '2026-12-21', 'pupils_studying': 300,
         'counsellor_meetings': {'by_status': {'done': 12, 'missed': 1}, 'distinct_pupils': 10},
         'grade11': {'pupils': 30, 'with_valid_certificate': 25}, 'certificates_new_in_period': {'IELTS': 2, 'national_subject': 9}}
DRAFT = {'title': 'Másláhátshınıń dekabr esabatı', 'blocks': [
    {'t': 'h', 'text': 'Kirisiw <b>bold</b>'}, {'t': 'p', 'text': 'Dekabr ayında 12 ushırasıw ótkerildi.'},
    {'t': 'list', 'text': 'Birinshi ilaj\n__ sánesine shekem tayarlaw'}]}
RPC += """window.__RPCFN.rd_me = () => window.__RDME;
window.__RPCFN.rd_preview = (a) => { (window.__RDP = window.__RDP || []).push(a.p_kind); return window.__RDF; };
window.__RPCFN.task_level = () => null; window.__RPCFN.report_reviewers = () => []; window.__RPCFN.task_names = () => [];"""
ME_OK = {'ok': True, 'day_left': 38, 'model': 'claude-haiku-5-5', 'exams': [{'id': 5, 'title': 'Sınaq testi <i>1</i>', 'held_on': '2026-12-15', 'results': 40}]}

def setup(ctx, me, fn=None):
    ctx.add_init_script(f"window.__RDME = {json.dumps(me, ensure_ascii=False)}; window.__RDF = {json.dumps(FACTS)}; localStorage.removeItem('rdx-f');"
                        "window.__DATA.staff_reports = []; window.__DATA.staff_signatures = []; window.__DATA.staff_task_assignees = [];")
    if fn: ctx.route(re.compile(r'.*/functions/v1/essay-coach'), fn)
def keys(p, label):
    txt = p.evaluate('document.body.innerText')
    raw = sorted(set(re.findall(r'\b(?:rd|rp)_[a-z_]+\b', txt)))
    if raw: problems.append(f'{label}: untranslated keys {raw}')

with sync_playwright() as pw:
    br = pw.chromium.launch(**({'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}))
    for lang in ('kaa', 'en', 'uz', 'ru'):
        for width in (360, 1280):
            L = f'{lang} {width}'
            ctx, p, errs = open_page(br, 'index.html', lang, 'admin', width)
            setup(ctx, ME_OK); p.goto(BASE + 'reports.html#new'); p.wait_for_timeout(900)
            expect(p.locator('#eDraft').count() == 1, f'{L}: draft button')
            p.click('#eDraft'); p.wait_for_timeout(400)
            expect(p.locator('dialog.rdx[open]').count() == 1 and p.locator('.rdx-kind').count() == 4, f'{L}: dialog + kinds')
            expect(p.locator('[data-period]').count() == 4 and p.locator('[data-lang]').count() == 4 and p.locator('[data-model]').count() == 2, f'{L}: chips')
            p.click('.rdx-see summary'); p.wait_for_timeout(200)
            expect(p.locator('.rdx-facts li').count() >= 8, f'{L}: numbers listed ({p.locator(".rdx-facts li").count()})')
            check(p, errs, f'dialog {L}'); keys(p, f'dialog {L}')
            p.screenshot(path=f'{OUT}/dialog-{lang}-{width}.png')
            p.click('[data-kind=qx]'); p.wait_for_timeout(200)
            expect(p.locator('#rdxEx option').count() == 2 and p.locator('[data-go][disabled]').count() == 1, f'{L}: test list, button waits for a test')
            expect('<i>1</i>' in p.inner_text('#rdxEx'), f'{L}: test title escaped')
            keys(p, f'qx {L}')
            ctx.close()

    # writing a draft into an empty report, then into a filled one
    got = []
    def fn(route):
        got.append(json.loads(route.request.post_data))
        route.fulfill(status=200, body=json.dumps({'ok': True, 'id': 3, 'result': DRAFT, 'facts': FACTS}), content_type='application/json', headers={'Access-Control-Allow-Origin': '*'})
    ctx, p, errs = open_page(br, 'index.html', 'en', 'admin', 1280)
    setup(ctx, ME_OK, fn); p.goto(BASE + 'reports.html#new'); p.wait_for_timeout(900)
    p.click('#eDraft'); p.wait_for_timeout(300)
    p.click('[data-kind=career]'); p.click('[data-period=custom]'); p.wait_for_timeout(150)
    p.fill('#rdxFrom', '2026-09-01'); p.dispatch_event('#rdxFrom', 'change'); p.fill('#rdxTo', '2026-12-20'); p.dispatch_event('#rdxTo', 'change')
    p.click('[data-lang=uz]'); p.click('[data-model="claude-haiku-5-5"]'); p.click('[data-go]'); p.wait_for_timeout(700)
    expect(got and got[0] == {'action': 'report', 'kind': 'career', 'from': '2026-09-01', 'to': '2026-12-20', 'exam': None, 'lang': 'uz', 'model': 'claude-haiku-5-5'}, f'request {got[:1]}')
    expect(p.locator('dialog.rdx').count() == 0, 'dialog closed after the draft')
    expect(p.input_value('#eTitle') == DRAFT['title'], 'title filled')
    expect(p.locator('.rp-block').count() == 3 and p.input_value('.rp-h-in') == 'Kirisiw <b>bold</b>', f'blocks in the editor ({p.locator(".rp-block").count()})')
    expect('__ sánesine' in p.locator('.rp-block textarea').nth(1).input_value(), 'list block kept the blank')
    p.screenshot(path=f'{OUT}/editor-filled.png', full_page=True)
    # again: asks; "Cancel" adds below
    p.click('#eDraft'); p.wait_for_timeout(300); p.click('[data-go]'); p.wait_for_timeout(600)
    expect(p.locator('dialog.ask[open]').count() == 1, 'asks before replacing')
    p.click('dialog.ask button[value="0"]'); p.wait_for_timeout(300)
    expect(p.locator('.rp-block').count() == 6, f'added below ({p.locator(".rp-block").count()})')
    p.click('#eDraft'); p.wait_for_timeout(300); p.click('[data-go]'); p.wait_for_timeout(600)
    p.click('dialog.ask button[value="1"]'); p.wait_for_timeout(300)
    expect(p.locator('.rp-block').count() == 3, f'replaced ({p.locator(".rp-block").count()})')
    check(p, errs, 'flow'); ctx.close()

    # a refused request keeps the dialog open with a message
    def lim(route):
        route.fulfill(status=400, body=json.dumps({'ok': False, 'reason': 'day limit'}), content_type='application/json', headers={'Access-Control-Allow-Origin': '*'})
    ctx, p, errs = open_page(br, 'index.html', 'en', 'admin', 1280)
    setup(ctx, ME_OK, lim); p.goto(BASE + 'reports.html#new'); p.wait_for_timeout(900)
    p.click('#eDraft'); p.wait_for_timeout(300); p.click('[data-go]'); p.wait_for_timeout(600)
    expect(p.locator('dialog.rdx[open]').count() == 1 and 'limit' in p.inner_text('.toast'), 'day limit message')
    ctx.close()

    # no rights: no button
    ctx, p, errs = open_page(br, 'index.html', 'en', 'admin', 1280)
    setup(ctx, {'ok': False}); p.goto(BASE + 'reports.html#new'); p.wait_for_timeout(900)
    expect(p.locator('#eDraft').count() == 0, 'no button without rights')
    check(p, errs, 'no rights'); ctx.close(); br.close()

print('\n'.join(problems) if problems else f'PASS  report drafts: dialog, numbers, request, editor, limits (shots in {OUT})')
sys.exit(1 if problems else 0)
