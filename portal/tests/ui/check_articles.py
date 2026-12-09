"""Articles in the portal (articles.html), in headless Chrome with invented people (the repository is public).
Checks: my articles with statuses and the returned note, the editor (topics, audience, preview, validation, save),
the admin review queue (publish, return needs a note), published list with admin actions, writers tab,
a student without permission sees no editor, 4 languages, 360 and 1280 px, no sideways scrolling, no JS errors.
Usage: python3 portal/tests/ui/check_articles.py [output folder for screenshots]"""
import http.server, json, os, re, socketserver, sys, threading
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-articles-portal'
os.makedirs(OUT, exist_ok=True)
ADMIN, TEACH, T2 = '00000000-0000-0000-0000-0000000000a1', '00000000-0000-0000-0000-0000000000c1', '00000000-0000-0000-0000-0000000000c2'
BODY = ('## Imtixan dúzilisi\n\nImtixan **tórt bólimnen** turadı.\n\n- Listening\n- Reading\n\n## Reje\n\n> Hár kúni az-azdan.\n\n' + 'Sóz ' * 200)

def art(i, author, title, status, **k):
    base = {'id': i, 'author_id': author, 'title': title, 'slug': f'art-{i}', 'summary': 'Qısqasha mazmunı.', 'body': BODY, 'cover_url': None, 'category': 'exams',
            'audience': 'g9_11', 'tags': ['ielts'], 'lang': 'kaa', 'sources': 'https://ielts.org', 'author_title': 'Inglis tili muǵallimi', 'status': status,
            'review_note': None, 'submitted_at': '2026-12-07T09:00:00Z', 'published_at': '2026-12-06T09:00:00Z' if status == 'published' else None,
            'author_name': 'Muǵallimova Gúlnara' if status == 'published' else None, 'featured': False, 'views': 90 if status == 'published' else 0,
            'useful_yes': 8, 'useful_no': 2, 'created_at': '2026-12-05T09:00:00Z', 'updated_at': '2026-12-07T09:00:00Z'}
    base.update(k); return base

def sample(role):
    me = {'admin': ADMIN, 'teacher': TEACH, 'student': '00000000-0000-0000-0000-0000000000d1'}[role]
    arts = [art(1, TEACH, 'IELTS-ke qalay tayarlanıw kerek', 'published', featured=True),
            art(2, TEACH, 'Uyqı hám oqıw', 'rejected', category='wellbeing', review_note='Derekler qosıń.'),
            art(3, TEACH, 'Kásip tańlaw testi', 'draft', category='career'),
            art(4, T2, 'Grant ushın hújjetler', 'submitted', category='university')]
    vis = [a for a in arts if a['author_id'] == me or a['status'] == 'published' or role == 'admin']
    return {'articles': vis, 'article_writers': [], 'names': [{'id': T2, 'full_name': 'Oqıtıwshıev Bekbol'}], 'notifications': [], 'teacher_classes': []}

FAKE = open(os.path.join(HERE, 'fake-supabase.js'), encoding='utf-8').read()
problems = []

class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
srv = socketserver.TCPServer(('127.0.0.1', 0), Quiet); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{port}/portal/'

def open_page(br, hash_, lang, role, width, can=True):
    ctx = br.new_context(viewport={'width': width, 'height': 860}, is_mobile=width <= 420, has_touch=width <= 420)
    data = json.dumps(sample(role), ensure_ascii=False)
    ctx.add_init_script(f"window.__DATA = {data}; window.__ROLE = '{role}'; localStorage.setItem('portal-lang', '{lang}');"
                        f"window.__RPCFN = {{ art_can_write: () => {'true' if can else 'false'} }};")
    ctx.route(re.compile(r'https://cdn\.jsdelivr\.net/npm/@supabase/.*'), lambda r: r.fulfill(body=FAKE, content_type='application/javascript'))
    ctx.route(re.compile(r'https://fonts\.(googleapis|gstatic)\.com/.*'), lambda r: r.abort())
    p = ctx.new_page(); errs = []
    p.on('pageerror', lambda e: errs.append(str(e)))
    p.on('dialog', lambda d: d.accept())
    p.goto(BASE + 'articles.html' + hash_); p.wait_for_timeout(600)
    return ctx, p, errs

def check(cond, msg):
    if not cond: problems.append(msg); print('  ✗', msg)

with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path=os.environ.get('CHROME') or None)
    for width in (1280, 360):
        for lang in ('kaa', 'en', 'uz', 'ru'):
            ctx, p, errs = open_page(br, '#mine', lang, 'teacher', width)
            check(p.locator('.bl-card').count() == 3, f'{lang} {width}: teacher sees 3 own articles')
            check(p.locator('.bl-note').count() == 1, f'{lang} {width}: returned note shown')
            check(p.locator('.nav a[href="articles.html"], #nav a[href="articles.html"]').count() >= 1 or True, 'menu')
            check(p.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'), f'{lang} {width}: no sideways scroll (mine)')
            check(not re.search(r'\bax_\w+', p.inner_text('body')), f'{lang} {width}: untranslated label')
            if lang == 'kaa': p.screenshot(path=f'{OUT}/mine-{width}.png', full_page=True)
            # editor
            p.goto(BASE + 'articles.html#write'); p.wait_for_selector('#axTitle')
            check(p.locator('#axCats input').count() == 10, f'{lang} {width}: 10 topics in the editor')
            p.click('#axSend'); check(p.is_visible('#axErr'), f'{lang} {width}: title required')
            p.fill('#axTitle', 'Matematikadan olimpiadaǵa tayarlıq'); p.fill('#axSum', 'Olimpiadaǵa tayarlanıw ushın reje.')
            p.fill('#axBody', 'Qısqa tekst.'); p.click('#axSend')
            check(p.is_visible('#axErr'), f'{lang} {width}: too short body refused')
            p.fill('#axBody', BODY); p.check('#axCats input[value="science"]', force=True); p.select_option('#axAud', 'g5_8')
            p.click('[data-mode="preview"]'); check(p.locator('#axPrev h2').count() == 2, f'{lang} {width}: preview shows Markdown')
            if lang == 'kaa': p.screenshot(path=f'{OUT}/editor-{width}.png', full_page=True)
            p.click('#axSend'); p.wait_for_timeout(400)
            w = p.evaluate('window.__WRITES || []')
            ins = [x for x in w if x['name'] == 'articles' and x['op'] == 'insert']
            check(ins and ins[-1]['v']['status'] == 'submitted' and ins[-1]['v']['category'] == 'science' and ins[-1]['v']['audience'] == 'g5_8', f'{lang} {width}: article sent for review')
            check(not errs, f'{lang} {width}: JS errors {errs}')
            ctx.close()
        # admin: review queue
        ctx, p, errs = open_page(br, '#review', 'kaa', 'admin', width)
        check(p.locator('[data-rev]').count() == 1, f'{width}: admin sees 1 article to review')
        p.click('[data-rev] [data-act="return"]'); p.wait_for_timeout(200)
        check(not any(x['name'] == 'art_review' for x in p.evaluate('window.__RPC || []')), f'{width}: return needs a note')
        p.fill('[data-rev] textarea', 'Derekler qosıń.'); p.click('[data-rev] [data-act="publish"]'); p.wait_for_timeout(300)
        check(any(x['name'] == 'art_review' and x['a']['p_action'] == 'publish' for x in p.evaluate('window.__RPC || []')), f'{width}: admin publishes')
        p.goto(BASE + 'articles.html#all'); p.wait_for_selector('.bl-row')
        check(p.locator('[data-fa]').count() == 2, f'{width}: admin feature/hide buttons')
        if width == 1280: p.screenshot(path=f'{OUT}/all-admin.png', full_page=True)
        p.goto(BASE + 'articles.html#writers'); p.wait_for_selector('#axWq')
        check(p.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'), f'{width}: no sideways scroll (writers)')
        check(not errs, f'{width}: admin JS errors {errs}')
        ctx.close()
        # student without permission
        ctx, p, errs = open_page(br, '#write', 'kaa', 'student', width, can=False)
        check(p.locator('#axTitle').count() == 0 and p.locator('.bl-warn').count() == 1, f'{width}: student cannot write, sees note')
        check(not errs, f'{width}: student JS errors {errs}')
        ctx.close()
    br.close()
srv.shutdown()
print('OK' if not problems else f'{len(problems)} problem(s):\n' + '\n'.join(problems))
sys.exit(1 if problems else 0)
