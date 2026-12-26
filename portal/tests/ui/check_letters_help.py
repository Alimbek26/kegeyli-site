"""Recommendation letter helper (sql/209) in headless Chrome, invented people. Part 1: the preview page (teacher and counsellor go through all
steps, in 4 languages, 360 and 1280 px). Part 2: letters.html with fake-supabase.js (the card, answers saved, a draft, approval, the letterhead).
Usage: python3 portal/tests/ui/check_letters_help.py [output folder]"""
import http.server, json, os, re, socketserver, subprocess, sys, threading
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-lh'; os.makedirs(OUT, exist_ok=True)
subprocess.run([sys.executable, os.path.join(HERE, '..', 'tools', 'letter_helper_preview.py'), f'{OUT}/preview.html'], check=True)
FAKE = open(os.path.join(HERE, 'fake-supabase.js'), encoding='utf-8').read()
bad = []
def ok(c, m):
    if not c: bad.append(m); print('FAIL', m)
A1, C1 = '00000000-0000-0000-0000-0000000000a1', '00000000-0000-0000-0000-0000000000c1'
class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), Quiet); threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{srv.server_address[1]}/portal/'
wide = 'document.documentElement.scrollWidth - innerWidth'
LONG = 'I teach Aygul. She is careful. ' * 15
with sync_playwright() as p:
    br = p.chromium.launch(executable_path='/usr/bin/google-chrome') if os.path.exists('/usr/bin/google-chrome') else p.chromium.launch()
    for lang in ('kaa', 'en', 'uz', 'ru'):
        for w in (360, 1280):
            c = br.new_context(viewport={'width': w, 'height': 800}, color_scheme='dark' if lang == 'ru' else 'light'); pg = c.new_page(); tag = f'{lang}-{w}'
            pg.on('pageerror', lambda e: ok(False, f'{tag}: {e}'))
            c.route(re.compile('https://.*'), lambda r: r.abort())
            c.add_init_script("""window.claude = { use: async (n) => n === 'sample' ? async (q) => { window.__q = q; return { text: window.__a } } : null };""")
            pg.goto('file://' + f'{OUT}/preview.html'); pg.click(f'#pvLang [data-k="{lang}"]'); pg.wait_for_selector('#lh_story')
            def look(name):
                ok(pg.evaluate(wide) <= 0, f'{tag} {name}: sideways scroll'); ok(not re.search(r'\b(lh|lt)_[a-z]', pg.inner_text('body')), f'{tag} {name}: untranslated label')
                pg.screenshot(path=f'{OUT}/{tag}-{name}.png', full_page=True)
            look('1-questions')
            pg.evaluate("window.__a = JSON.stringify({letter: '', back: '', asks: [{q: 'story', text: 'Qashan boldı?'}]})"); pg.click('[data-a="make"]'); pg.wait_for_selector('.lh-hit'); look('2-asks')
            ok('ayg' not in pg.evaluate('window.__q').lower(), f'{tag}: the name went to Claude')
            pg.click('#pvEx [data-k="done"]'); pg.wait_for_selector('[data-a="ok"]'); look('3-teacher')
            pg.click('#pvRole [data-k="counsel"]'); pg.wait_for_selector('.lh-lead'); ok(pg.locator('[data-a="cok"]').count() == 0, f'{tag}: counsellor may approve too early')
            pg.click('#pvRole [data-k="teacher"]'); pg.click('[data-a="ok"]'); pg.wait_for_selector('.lh-signs'); look('4-waits')
            pg.click('#pvRole [data-k="counsel"]'); pg.wait_for_selector('[data-a="cok"]'); look('5-counsellor')
            if lang == 'en':   # return with a reason; correct the English: approvals start again
                pg.locator('.lh-more summary').nth(2).click(); pg.fill('#lhWhy', 'Add the year'); pg.click('[data-a="return"]'); pg.wait_for_selector('.lh-lead')
                pg.click('#pvRole [data-k="teacher"]'); pg.wait_for_selector('.lh-note'); look('6-returned')
                pg.locator('.lh-more summary').nth(1).click(); pg.fill('#lhEn', LONG + ' In 2031.'); pg.click('[data-a="edit"]'); pg.wait_for_selector('[data-a="back"]')
                ok(pg.is_disabled('[data-a="ok"]'), f'{tag}: approval without a new translation')
                pg.evaluate("window.__a = JSON.stringify({back: 'Jańa awdarma'})"); pg.click('[data-a="back"]'); pg.wait_for_selector('[data-a="ok"]:not([disabled])'); pg.click('[data-a="ok"]'); pg.wait_for_selector('.lh-signs')
                pg.click('#pvRole [data-k="counsel"]'); pg.wait_for_selector('[data-a="cok"]'); ok('2031' in pg.inner_text('.lt-tip'), f'{tag}: a number the teacher did not give is not flagged')
            pg.click('[data-a="cok"]'); pg.wait_for_selector('[data-a="write"]'); look('7-ready')
            pg.click('#pvEx [data-k="empty"]'); pg.wait_for_selector('#lh_story'); pg.click('[data-a="make"]'); ok(pg.is_visible('.err'), f'{tag}: empty answers are accepted')
            c.close()
    # ---- letters.html
    L = {'id': 1, 'student_id': 's-1', 'teacher_id': C1, 'kind': 'teacher', 'status': 'accepted', 'universities': 'KAIST', 'due_date': None, 'message': None, 'teacher_note': None, 'letter_file': None, 'application_ids': [], 'relationship': None,
         'brag': {}, 'waived': True, 'letter_no': None, 'verify_code': None, 'issued_at': None, 'revoked_at': None, 'sent_on': None, 'reminded_on': None, 'verify_count': 0, 'created_at': '2026-12-01T10:00:00Z'}
    DATA = {'notifications': [], 'teacher_classes': [], 'letter_signatures': [], 'uni_letter_drafts': [], 'universities': [], 'uni_applications': [], 'uni_letters': [L],
            'classes': [{'id': 1, 'name': '11-A', 'grade': 11, 'year_id': '2026-2027'}], 'students': [{'id': 's-1', 'full_name': 'TESTOVA AYGÚL', 'current_class_id': 1, 'status': 'studying', 'profile_id': None}]}
    for mode in ('teacher', 'admin', 'nosql'):
        role = 'teacher' if mode == 'nosql' else mode
        c = br.new_context(viewport={'width': 1200, 'height': 900}); pg = c.new_page()
        pg.on('pageerror', lambda e: ok(False, f'letters.html {mode}: {e}'))
        c.route(re.compile(r'https://.*'), lambda r: r.fulfill(body=FAKE, content_type='application/javascript') if 'supabase-js' in r.request.url else r.fulfill(json={'ok': True, 'wrote': True}, headers={'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': 'authorization, apikey, content-type'}) if 'letter-helper' in r.request.url else r.abort())
        c.add_init_script(f"window.__DATA = {json.dumps(DATA)}; window.__ROLE = '{role}'; localStorage.setItem('portal-lang', 'en'); window.__S = {{ role: '{'author' if role == 'teacher' else 'checker'}', checker: {str(role == 'admin').lower()}, open: true, lang: 'kaa', answers: {{}}, body: null, asks: [], rev: 0 }};"
          + "const S = window.S = window.__S; window.__RPCFN = { letter_context: () => ({ class: '11-A', apps: [], others: 0 }), letter_teacher_load: () => []" + ('' if mode == 'nosql' else
          ", lh_get: () => ({ ...S }), lh_save: (a) => { S.answers = a.p_answers; return { ...S }; }, lh_teacher_ok: () => { S.teacher_ok = true; return { ...S }; }") + " };")
        pg.goto(BASE + 'letters.html'); pg.wait_for_selector('[data-open="1"]'); pg.locator('[data-open="1"]').first.click(); pg.wait_for_selector('#oSide .lt-write'); pg.wait_for_timeout(300)
        if mode != 'teacher':
            ok(pg.locator('.lh-card').count() == 0, f'letters.html {mode}: the card should not show')
            continue
        pg.screenshot(path=f'{OUT}/portal-card.png'); pg.click('.lh-card button'); pg.wait_for_selector('.lh-dlg #lh_story')
        for k in ('known', 'best', 'story'): pg.fill(f'#lh_{k}', 'Fizika 3 jıl')
        pg.click('[data-pron="she"]')
        # the pretend server writes the letter when the page calls it
        pg.evaluate("""() => { const f = window.fetch; window.fetch = (u, o) => { if (String(u).includes('letter-helper')) Object.assign(S, { body: 'Hello. ' + 'I teach Aygul well. '.repeat(20), back: 'Awdarma', fresh: true, rev: 1 }); return f(u, o); }; }""")
        pg.click('.lh-dlg [data-a="make"]')
        pg.wait_for_selector('.lh-dlg [data-a="ok"]'); ok(pg.evaluate("S.answers.pron === 'she' && S.answers.story === 'Fizika 3 jıl'"), 'answers are not saved before Claude starts'); pg.screenshot(path=f'{OUT}/portal-read.png')
        pg.click('.lh-dlg [data-a="ok"]'); pg.wait_for_selector('.lh-signs'); pg.evaluate('S.counsel_ok = true'); pg.click('.lh-dlg [data-a="shut"]'); pg.click('.lh-card button'); pg.click('.lh-dlg [data-a="write"]')
        pg.wait_for_selector('.lt-writer #wBody'); ok(pg.input_value('#wBody').startswith('Hello. I teach Aygul'), 'the approved letter does not arrive on the letterhead'); pg.screenshot(path=f'{OUT}/portal-writer.png')
        c.close()
    br.close()
print(f'{len(bad)} FAILED' if bad else 'PASS  letter helper: preview (4 languages, phone and desktop) and letters.html'); sys.exit(1 if bad else 0)
