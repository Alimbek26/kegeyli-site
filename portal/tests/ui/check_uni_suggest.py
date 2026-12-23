"""The card "Suggest universities" (uni-suggest.js, sql/187) on match.html (guest) and on the student page (tab Match), with invented data and a
pretended Edge Function: choices + live counter, run, result (escaped, order, already on the list), tick + add, "others", nothing fits, day limit,
failed run. 4 languages, 360 px and 1280 px, no JS errors, no raw keys, no sideways scroll.
Usage: CHROME=/usr/bin/google-chrome python3 portal/tests/ui/check_uni_suggest.py [output folder]"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-suggest'
sys.argv = [sys.argv[0], OUT]
src = open(os.path.join(HERE, 'check_match_guests.py'), encoding='utf-8').read()
exec(src[:src.index('with sync_playwright() as pw:')])
def U(i, name, c, subj, sch=None, **k): return {'id': i, 'name': name, 'country': c, 'city': 'Testville', 'subjects': subj, **({'scholarship': sch} if sch else {}), **k}
UNIS = [U(1, 'Sınaq University <b>One</b>', 'South Korea', ['it', 'eng'], 'full', ielts_min=6.5, sat_min=1300, deadline='2027-01-15', website='https://example.com/a'),
        U(2, 'Second Institute of Science and Technology', 'United States', ['it', 'sci'], 'partial', cost_year=52000, cost_currency='USD', website='https://example.com/b'),
        U(3, 'Úshinshi universitet', 'O‘zbekiston', ['it', 'edu'], 'full', website='https://example.com/c'), U(4, 'Medical Test School', 'Hungary', ['med'], 'full'),
        U(5, 'Past Deadline College', 'Hungary', ['it'], 'full', deadline='2026-11-01'), U(6, 'Listed University', 'Hungary', ['it'], 'full'), U(7, 'Law Test University', 'United Arab Emirates', ['law'])]
WHY = 'Strong maths marks and IELTS 6.5 meet the recorded minimum; the scholarship is competitive.'
RES = {'summary': 'A balanced start: one safety, one match, two reaches. <script>x</script>', 'missing': ['An SAT result', 'The planned field'],
       'picks': [{'id': 3, 'fit': 'safety', 'why': WHY, 'check': 'Check the quota on the official site.', 'basis': 'recorded'}, {'id': 1, 'fit': 'match', 'why': WHY, 'check': '', 'basis': 'recorded'},
                 {'id': 2, 'fit': 'reach', 'why': WHY, 'check': 'Book the SAT for March.', 'basis': 'general'}, {'id': 6, 'fit': 'reach', 'why': WHY, 'check': '', 'basis': 'general'}]}
RPC += "const SU = " + json.dumps({'unis': UNIS, 'res': RES}, ensure_ascii=False).replace('</', '<\\/') + r""";
const US = window.__US = { have: [6], left: 5, last: null, fail: null, n: 0 };
window.__RPCFN.us_home = () => ({ grade: 11, day_left: US.left, today: '2026-12-24', have: US.have, unis: SU.unis, last: US.last });
window.__RPCFN.us_add = (a) => { US.have = US.have.concat(a.p_ids); return a.p_ids.length; };
const _f2 = window.fetch;
window.fetch = async (url, o) => { if (!String(url).includes('/functions/v1/uni-suggest')) return _f2(url, o);
  const b = JSON.parse(o.body); window.__RPC = (window.__RPC || []).concat([{ name: 'fn.suggest', a: b }]); await new Promise(r => setTimeout(r, 250));
  if (US.fail) return new Response(JSON.stringify({ ok: false, reason: US.fail }), { status: 400 });
  US.left--; US.last = { id: 40 + (++US.n), created_at: '2026-12-24T05:00:00Z', model: b.model, result: SU.res, prefs: b.prefs };
  return new Response(JSON.stringify({ ok: true, id: US.last.id, result: SU.res }), { status: 200 }); };
"""
G = {'out': False, 'state': 'ok', 'left': 5, 'students': [{'id': 11, 'label': 'Sınaqova Aygúl', 'grade': 11, 'certs': [{'type': 'IELTS', 'result': '6.5'}], 'avgs': [{'subject': 'Maths', 'avg10': 9.2}], 'note': None, 'apps': [], 'last': None}]}
def raw(p, L):
    k = sorted(set(re.findall(r'\b(?:usg|un|um|ec|gm)_[a-z_]+\b', p.evaluate('document.body.innerText + [...document.querySelectorAll("[title],[aria-label]")].map(e => e.title + " " + e.getAttribute("aria-label")).join(" ")'))))
    if k: problems.append(f'{L}: untranslated keys {k}')
def flow(p, errs, L, who, shot):
    n = lambda: p.inner_text('.us-count')
    expect(p.locator('.us').count() == 1 and p.locator('.us-b').count() == 0, f'{L}: closed at first'); p.screenshot(path=f'{OUT}/closed-{shot}.png', full_page=True)
    p.click('[data-us-a=toggle]'); p.wait_for_timeout(300); check(p, errs, f'form {L}'); raw(p, L)
    expect(re.match(r'5\b', n()), f'{L}: counter without choices {n()!r}')
    p.click('[data-us-f=it]'); expect(re.match(r'3\b', n()), f'{L}: it → {n()!r}')
    expect(p.locator('[data-us-c="Hungary"]').is_disabled(), f'{L}: a country without a fitting university is off')
    p.click('[data-us-g=full]'); expect(re.match(r'2\b', n()), f'{L}: full scholarship → {n()!r}')
    for k in ('eng', 'sci', 'med'): p.click(f'[data-us-f={k}]')
    expect(p.locator('[data-us-f].on').count() == 3 and p.locator('[data-us-f=it].on').count() == 0, f'{L}: at most 3 fields')
    p.click('[data-us-f="*"]'); p.click('[data-us-f=law]'); expect(p.locator('.us-count.none').count() == 1 and p.locator('[data-us-a=go]').is_disabled(), f'{L}: nothing fits')
    p.click('[data-us-f="*"]'); p.click('[data-us-f=it]'); p.click('[data-us-g=some]'); p.click('[data-us-c="South Korea"]'); p.click('[data-us-c="United States"]'); p.select_option('[data-us-s=lang]', 'en')
    p.screenshot(path=f'{OUT}/form-{shot}.png', full_page=True)
    p.click('[data-us-a=go]'); p.wait_for_timeout(100); expect(p.locator('.us-wait').count() == 1, f'{L}: waiting'); p.wait_for_timeout(900); check(p, errs, f'result {L}'); raw(p, L)
    c = calls(p, 'fn.suggest'); want = {**who, 'prefs': {'subjects': ['it'], 'countries': ['South Korea', 'United States'], 'scholarship': 'some', 'more': False}, 'lang': 'en', 'model': 'claude-haiku-5-5'}
    expect(c == [want], f'{L}: request {c}')
    expect(p.locator('.us-card').count() == 4 and p.locator('.us-card.have').count() == 1 and p.locator('[data-us-t]').count() == 3 and p.locator('.us-mix span').count() == 3, f'{L}: cards')
    expect('<script>' in p.inner_text('.us-sum') and '<b>One</b>' in p.inner_text('.us-grid'), f'{L}: escaped'); expect(p.locator('[data-us-a=add]').is_disabled(), f'{L}: nothing ticked')
    p.click('.us-card.f-safety label'); p.check('[data-us-t="1"]'); expect(p.locator('.us-card.on').count() == 2 and '2' in p.inner_text('[data-us-a=add]'), f'{L}: ticks')
    p.evaluate('scrollTo(0, 0)'); p.wait_for_timeout(500); p.screenshot(path=f'{OUT}/result-{shot}.png', full_page=True)
    p.click('[data-us-a=add]'); p.wait_for_timeout(700); check(p, errs, f'added {L}')
    expect(calls(p, 'us_add') == [{'p_run': 41, 'p_ids': [3, 1]}] and p.locator('.us-card.have').count() == 3 and p.locator('.us-res').is_visible(), f'{L}: added {calls(p, "us_add")}')
    p.click('[data-us-a=more]'); p.wait_for_timeout(900); expect(calls(p, 'fn.suggest')[-1]['prefs']['more'] is True, f'{L}: others')
    p.evaluate("__US.fail = 'no universities'"); p.click('[data-us-a=more]'); p.wait_for_timeout(900); expect(p.locator('.us-card').count() == 4 and p.locator('.us-wait').count() == 0, f'{L}: the old suggestion stays after a failed run')
    p.evaluate("__US.fail = null; __US.left = 0"); p.click('[data-us-a=form]'); p.wait_for_timeout(100); expect(p.locator('[data-us-a=back]').count() == 1, f'{L}: back to the result')
    check(p, errs, f'end {L}')
with sync_playwright() as pw:
    br = pw.chromium.launch(**({'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}))
    for lang in ('kaa', 'en', 'uz', 'ru'):
        for width in (360, 1280):
            ctx, p, errs = open_page(br, lang, width, 'match.html#s11', 'guest', G)
            flow(p, errs, f'guest {lang} {width}', {'guest': True, 'student': 11}, f'guest-{lang}-{width}'); ctx.close()
    # a saved suggestion is shown at once
    ctx, p, errs = open_page(br, 'en', 1280, 'match.html#s11', 'guest', G)
    p.evaluate("__US.last = { id: 9, result: " + json.dumps(RES).replace('</', '<\\/') + ", prefs: { subjects: ['it'], countries: [], scholarship: 'full' } }"); p.click('[data-us-a=toggle]'); p.wait_for_timeout(300)
    expect(p.locator('.us-card').count() == 4 and p.locator('.us-wish span').count() == 3, 'saved suggestion'); ctx.close()
    # the dark theme, for the eye
    ctx, p, errs = open_page(br, 'en', 1280, 'match.html#s11', 'guest', G)
    p.evaluate("document.documentElement.dataset.theme = 'dark'; __US.last = { id: 9, result: " + json.dumps(RES).replace('</', '<\\/') + ", prefs: null }"); p.click('[data-us-a=toggle]'); p.wait_for_timeout(300); p.check('[data-us-t="1"]')
    p.screenshot(path=f'{OUT}/dark.png', full_page=True); ctx.close(); br.close()
print('\n'.join('FAIL  ' + x for x in problems) if problems else 'PASS  suggested universities: 4 languages, 2 widths, choices, run, add, others, errors'); sys.exit(bool(problems))
