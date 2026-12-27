"""school-profile/ of the website: the page shows the same version as the PDF, fits every screen. Makes the page itself; needs pdftotext and qpdf.
Usage: CHROME=/usr/bin/google-chrome python3 portal/tests/ui/check_school_profile_page.py [folder]"""
import http.server, os, re, socketserver, subprocess, sys, threading
from playwright.sync_api import sync_playwright
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')); OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-spp'; os.makedirs(OUT, exist_ok=True); problems = []
sys.path.insert(0, ROOT + '/_src'); os.chdir(ROOT + '/_src')
import school_profile as SP
SP.build(ROOT)
def need(ok, what):
    print(('PASS ' if ok else 'FAIL ') + what)
    if not ok: problems.append(what)
class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), Quiet); port = srv.server_address[1]; threading.Thread(target=srv.serve_forever, daemon=True).start()
pdf = subprocess.run(['pdftotext', '-layout', f'{ROOT}/{SP.PDF}', '-'], capture_output=True, text=True).stdout
flat = lambda x: re.sub(r'\s+', ' ', x.replace('\xa0', ' ').replace('–', '-'))
nums = lambda x: {q.strip('.,:;-') for q in re.findall(r'[\w$+%:.,-]*\d[\w$+%:.,-]*', re.sub(r'(\d) : (\d)', r'\1:\2', flat(x)))}
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path=os.environ.get('CHROME') or None)
    for name, w in (('wide', 1280), ('tablet', 800), ('phone', 390), ('small', 340)):
        p = br.new_page(viewport=dict(width=w, height=900)); bad = []; p.on('response', lambda r: r.status >= 400 and bad.append(r.url)); p.goto(f'http://127.0.0.1:{port}/school-profile/'); p.wait_for_timeout(500)
        need(p.evaluate('document.documentElement.scrollWidth <= innerWidth') and not bad and p.evaluate('[...document.fonts].every(f => f.status === "loaded")'), f'{name}: fits, all files found {bad[:2]}'); p.screenshot(path=f'{OUT}/{name}.png', full_page=True)
        if name == 'wide':
            tx = p.inner_text('body'); a, b = nums(pdf), nums(p.inner_text('body')); need(not a - b, f'every number of the PDF is on the page {a - b}'); need(not b - a, f'the page has no other number {b - a}')
            rows = p.evaluate('[...document.querySelectorAll("table:not(.of) tbody tr")].map(r => [...r.children].map(c => c.textContent).join(" "))'); lost = [r for r in rows if flat(r) not in flat(pdf) and not r.startswith('Karakalpak language and literature')]; need(not lost, f'{len(rows)} table rows are the same as in the PDF {lost[:3]}')
            need(SP.CODE in p.get_attribute('.act a:nth-of-type(2)', 'href') and '-'.join(SP.CODE[i:i + 4] for i in (0, 4, 8)) in pdf, 'the code is the one printed on the PDF'); need(not re.search(r'undefined|None|nan|\*\*|\{', tx), 'no broken words')
    need(b'https://kegeyliqm.uz/school-profile/' in subprocess.run(['qpdf', '--qdf', '--object-streams=disable', f'{ROOT}/{SP.PDF}', '-'], capture_output=True).stdout and SP.VIDEO_B[0].replace('Watch: ', 'Video: ') in pdf, 'the PDF links to the video')
    br.close()
print('\n' + ('ALL GOOD' if not problems else f'{len(problems)} problem(s)')); sys.exit(bool(problems))
