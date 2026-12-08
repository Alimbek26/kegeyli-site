"""Website page verify/letter/ (_src/letterverify.py) in headless Chrome, after a build (python3 _src/build.py).
The database answer (letter_verify, sql/45) is faked. Checks in 4 languages at 360 and 1280 px: no JS errors, no
sideways scroll; ?c=… checks at once; valid / withdrawn / not found / wrong format; names in CAPITALS shown normally;
dropping the original PDF says "exactly the original", another PDF says "different"; nothing but the code is sent.
Usage: python3 portal/tests/ui/check_letter_verify_site.py [stamped.pdf] [other.pdf]"""
import hashlib, http.server, json, os, re, socketserver, sys, threading
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
ORIG = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-letters/stamped.pdf'
OTHER = sys.argv[2] if len(sys.argv) > 2 else '/tmp/sample-letter.pdf'
SHA = hashlib.sha256(open(ORIG, 'rb').read()).hexdigest()
OUT = '/tmp/kq-shots-letter-verify'; os.makedirs(OUT, exist_ok=True)
problems = []
def expect(c, m):
    if not c: problems.append(m)
LETTER = {'no': 'KQM-RL-2026-0007', 'student': 'TESTOVA AYGÚL', 'teacher': 'Muǵallimova Gúlnara', 'job': 'Matematika',
          'issued': '2026-12-08', 'pages': 2, 'sha': SHA}
ANSWERS = {'K7QM2XPA94HT': {'ok': True, 'status': 'valid', 'letter': LETTER},
           'MNPQRSTUVWXY': {'ok': True, 'status': 'revoked', 'letter': {**LETTER, 'revoked': '2026-12-09'}},
           'ZZZZZZZZZZZZ': {'ok': True, 'status': 'notfound'},
           'TTTTTTTTTTTT': {'ok': True, 'status': 'valid', 'letter': {**LETTER, 'kind': 'transcript'}}}

class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), Quiet); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
SENT = []
def api(r):
    b = json.loads(r.request.post_data or '{}'); SENT.append(b)
    r.fulfill(json=ANSWERS.get(b.get('p_code'), {'ok': True, 'status': 'notfound'}))

with sync_playwright() as pw:
    br = pw.chromium.launch(**({'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}))
    for lang, pre in (('kaa', ''), ('en', 'en/'), ('uz', 'uz/'), ('ru', 'ru/')):
        for width in (360, 1280):
            ctx = br.new_context(viewport={'width': width, 'height': 900})
            ctx.route(re.compile(r'.*/rest/v1/rpc/letter_verify'), api)
            ctx.route(re.compile(r'https://fonts\.(googleapis|gstatic)\.com/.*'), lambda r: r.abort())
            p = ctx.new_page(); errs = []
            p.on('pageerror', lambda e: errs.append(str(e)))
            p.goto(f'http://127.0.0.1:{port}/{pre}verify/letter/?c=k7qm-2xpa-94ht'); p.wait_for_timeout(800)
            expect(p.query_selector('.lv-card.lv-ok') is not None, f'{lang} {width}: ?c= should show a valid letter')
            expect('Testova Aygúl' in p.inner_text('#lv-res'), f'{lang}: a name in CAPITALS should be shown as "Testova Aygúl"')
            expect(p.input_value('#lv-c') == 'K7QM-2XPA-94HT', f'{lang}: the code should be shown with dashes')
            sw = p.evaluate('document.documentElement.scrollWidth'); vw = p.evaluate('innerWidth')
            if sw > vw + 1: problems.append(f'{lang} {width}: page is {sw}px wide (sideways scroll)')
            if lang == 'en':
                p.set_input_files('#lv-in', ORIG); p.wait_for_timeout(400)
                expect(p.query_selector('#lv-fres.same') is not None, f'{width}: the original PDF should match')
                p.screenshot(path=f'{OUT}/valid-same-{width}.png', full_page=True)
                p.set_input_files('#lv-in', OTHER); p.wait_for_timeout(400)
                expect(p.query_selector('#lv-fres.diff') is not None, f'{width}: another PDF should be "different"')
                p.fill('#lv-c', 'TTTTTTTTTTTT'); p.click('#lv-f button[type=submit]'); p.wait_for_timeout(500)
                rt = p.inner_text('#lv-res')
                expect('Genuine document' in rt and 'Official transcript' in rt and 'Issued by' in rt, f'{width}: a transcript should be shown as a document: {rt[:160]}')
                for code, cls in (('MNPQRSTUVWXY', 'lv-bad'), ('ZZZZZZZZZZZZ', 'lv-bad'), ('ABC', 'lv-warn')):
                    p.fill('#lv-c', code); p.click('#lv-f button[type=submit]'); p.wait_for_timeout(500)
                    expect(p.query_selector(f'.lv-card.{cls}') is not None, f'{width}: {code} should show {cls}')
                p.screenshot(path=f'{OUT}/invalid-{width}.png', full_page=True)
            if errs: problems.append(f'{lang} {width}: JS error {errs}')
            ctx.close()
    br.close()
expect(all(set(b) == {'p_code'} for b in SENT), f'only the code may be sent: {SENT[:3]}')
expect(not any(b.get('p_code') == 'ABC' for b in SENT), 'a wrong-format code must not be sent')
print('\n'.join(problems) if problems else 'OK: letter verify page checks passed')
sys.exit(1 if problems else 0)
