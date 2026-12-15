"""PIIMA journal page (journal.js, sql/86) in headless Chrome with invented classes, teachers and pupils (the repository is public).
Checks the error card: a database timeout or a lost connection shows a plain message in the page language (never the raw
English database text) and a Retry button; Retry loads the page again (first load) or the same view again (a journal).
Also: classes list, one class, one journal table. 4 languages, 360 px and 1280 px, no JS errors, no sideways scroll, no raw keys.
Usage: python3 portal/tests/ui/check_journal.py [output folder for screenshots]"""
import http.server, json, os, re, socketserver, sys, threading
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-journal'
os.makedirs(OUT, exist_ok=True)

LESSONS = [{'id': 500 + i, 'journal_id': 11, 'date': f'2026-12-{i + 1:02d}', 'lesson_no': 1, 'term': 2, 'type_code': 'D', 'type_name': 'Sabaq',
            'topic': f'Tema {i + 1}', 'homework': None, 'max_score': 10} for i in range(4)]
DATA = {'notifications': [],
        'pj_journals': [{'id': 11, 'class_id': 1, 'class_name': '7-A', 'subject': 'Algebra', 'teacher_name': 'USTAZOVA ZARINA', 'teacher_slug': 'ustazova', 'group_no': 0, 'assessed': True},
                        {'id': 12, 'class_id': 2, 'class_name': '8-B', 'subject': 'Fizika', 'teacher_name': 'OQITIWSHIEV BEKBOL', 'teacher_slug': 'oqitiwshiev', 'group_no': 0, 'assessed': True}],
        'pj_sync': [{'id': 1, 'finished_at': '2026-12-16T15:20:00Z', 'ok': True}],
        'pj_lessons': LESSONS,
        'pj_marks': [{'lesson_id': 500 + i, 'piima_student_id': 9001, 'grade': str(7 + i % 3), 'absent': False, 'excused': False} for i in range(4)],
        'pj_students': [{'piima_id': 9001, 'class_id': 1, 'full_name': 'TESTOVA AYGUL', 'group_no': None}],
        'pj_gaps': []}
TIMEOUT = {'code': '57014', 'message': 'canceling statement due to statement timeout'}
FAKE = open(os.path.join(HERE, 'fake-supabase.js'), encoding='utf-8').read()
problems = []

class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
srv = socketserver.TCPServer(('127.0.0.1', 0), Quiet); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{port}/portal/'

def open_page(br, lang, width, hash_='', fail=None):
    ctx = br.new_context(viewport={'width': width, 'height': 860}, device_scale_factor=1, is_mobile=width <= 420, has_touch=width <= 420)
    ctx.add_init_script(f"window.__DATA = {json.dumps(DATA, ensure_ascii=False)}; window.__ROLE = 'admin'; localStorage.setItem('portal-lang', '{lang}');"
                        f"window.__TERR = {json.dumps(fail or {})};")
    ctx.route(re.compile(r'https://cdn\.jsdelivr\.net/npm/@supabase/.*'), lambda r: r.fulfill(body=FAKE, content_type='application/javascript'))
    ctx.route(re.compile(r'https://fonts\.(googleapis|gstatic)\.com/.*'), lambda r: r.abort())
    ctx.route(re.compile(r'.*/portal/data/.*\.json.*'), lambda r: r.fulfill(body='{}', content_type='application/json'))
    p = ctx.new_page(); errs = []
    p.on('pageerror', lambda e: errs.append(str(e)))
    p.on('console', lambda m: m.type == 'error' and 'net::ERR' not in m.text and '404' not in m.text and errs.append(m.text))
    p.goto(BASE + 'journal.html' + hash_); p.wait_for_timeout(700)
    return ctx, p, errs

def check(p, errs, label):
    if errs: problems.append(f'{label}: JS error {errs}')
    if p.evaluate('document.documentElement.scrollWidth') > p.evaluate('innerWidth') + 1: problems.append(f'{label}: sideways scroll')
    text = p.inner_text('body')
    if re.search(r'\bjr_[a-z_]+\b', text): problems.append(f'{label}: raw label key on the page')

def retry_ok(p, label, want):
    """The error card is plain and has Retry; after the table works again, Retry shows `want`."""
    view = p.inner_text('#view')
    if 'statement timeout' in view or 'canceling' in view: problems.append(f'{label}: raw database text shown')
    if not p.query_selector('#view .jr-err .jr-retry'): problems.append(f'{label}: no Retry button'); return
    p.evaluate('window.__TERR = {}')
    p.click('#view .jr-retry'); p.wait_for_timeout(500)
    if p.query_selector('#view .jr-err'): problems.append(f'{label}: still an error after Retry')
    if not p.query_selector(want): problems.append(f'{label}: Retry did not bring back {want}')

with sync_playwright() as pw:
    br = pw.chromium.launch(**({'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}))
    busy = {'kaa': 'baylanıs áste', 'en': 'connection is slow', 'uz': 'aloqa sekin', 'ru': 'медленная связь'}
    for lang in ('kaa', 'en', 'uz', 'ru'):
        for width in (360, 1280):
            tag = f'{lang}-{width}'
            # 1. first load fails (journal list times out) -> plain message, Retry starts the page again
            ctx, p, errs = open_page(br, lang, width, fail={'pj_journals': TIMEOUT})
            if busy[lang] not in p.inner_text('#view'): problems.append(f'{tag} first load: no plain timeout message')
            p.screenshot(path=f'{OUT}/{tag}-first-error.png')
            retry_ok(p, f'{tag} first load', '#view a[href="#class/1"]')
            if not p.query_selector('#tabs a'): problems.append(f'{tag}: tabs missing after Retry')
            check(p, errs, f'{tag} first load'); ctx.close()
            # 2. one journal: marks time out -> Retry shows the table
            ctx, p, errs = open_page(br, lang, width, '#j/11', fail={'pj_marks': TIMEOUT})
            p.screenshot(path=f'{OUT}/{tag}-journal-error.png')
            retry_ok(p, f'{tag} journal', '#view table.jr-tbl')
            p.screenshot(path=f'{OUT}/{tag}-journal.png')
            check(p, errs, f'{tag} journal'); ctx.close()
    # 3. another kind of error keeps its detail line (for the counsellor) and still offers Retry
    ctx, p, errs = open_page(br, 'kaa', 1280, fail={'pj_journals': {'code': '42501', 'message': 'permission denied for table pj_journals'}})
    if 'permission denied' not in p.inner_text('#view'): problems.append('other error: detail line missing')
    if not p.query_selector('#view .jr-retry'): problems.append('other error: no Retry button')
    check(p, errs, 'other error'); ctx.close()
    br.close()

srv.shutdown()
print('\n'.join(problems) if problems else f'journal page OK (screenshots in {OUT})')
sys.exit(1 if problems else 0)
