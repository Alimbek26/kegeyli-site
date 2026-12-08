"""School blog in the portal (blog.html), in headless Chrome with invented people (the repository is public).
Checks: my posts with statuses and the returned note, the editor (toolbar, preview, word count, autosave and
restore, validation, save), the review queue (approve, return needs a note), comments, all posts with search,
admin-only actions, 4 languages, 360 and 1280 px, no sideways scrolling, no untranslated labels.
Usage: python3 portal/tests/ui/check_blog.py [output folder for screenshots]"""
import http.server, json, os, re, socketserver, sys, threading
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-blog'
os.makedirs(OUT, exist_ok=True)
ADMIN, TEACH, STUD = '00000000-0000-0000-0000-0000000000a1', '00000000-0000-0000-0000-0000000000c1', '00000000-0000-0000-0000-0000000000d1'
BODY = ('## Tayarlıq\n\nOlimpiadaǵa **úsh ay** tayarlandım. Hár kúni *bir saat* másele sheshtim.\n\n- Kitaplar\n- Ótken jıllardıń máseleleri\n\n'
        '> Eń tiykarǵısı — taslap ketpew.\n\n' + 'Sóz ' * 60)

def post(i, author, title, status, **k):
    base = {'id': i, 'author_id': author, 'title': title, 'slug': f'post-{i}', 'summary': None, 'body': BODY, 'cover_url': None, 'category': 'olympiad',
            'tags': ['matematika'], 'lang': 'kaa', 'status': status, 'review_note': None, 'reviewed_by': None, 'reviewed_at': None, 'submitted_at': '2026-12-07T09:00:00Z',
            'published_at': '2026-12-06T09:00:00Z' if status == 'published' else None, 'author_name': 'Testova Aygúl' if status == 'published' else None,
            'author_class': '10-A' if status == 'published' else None, 'author_role': 'student', 'featured': False, 'likes': 12 if status == 'published' else 0,
            'views': 140 if status == 'published' else 0, 'created_at': '2026-12-05T09:00:00Z', 'updated_at': '2026-12-07T09:00:00Z'}
    base.update(k); return base

def sample(role):
    me = {'admin': ADMIN, 'teacher': TEACH, 'student': STUD}[role]
    posts = [post(1, STUD, 'Olimpiadaǵa qalay tayarlandım', 'published', featured=True),
             post(2, STUD, 'Kitap haqqında oylarım', 'rejected', review_note='Atamanı qısqartıń hám súwret qosıń.'),
             post(3, STUD, 'Laboratoriyada bir kún', 'draft'),
             post(4, '00000000-0000-0000-0000-0000000000d2', 'Sport kúni', 'submitted')]
    vis = [p for p in posts if p['author_id'] == me or p['status'] == 'published' or role in ('admin', 'teacher')]
    return {'academic_years': [], 'classes': [], 'students': [],
            'teacher_classes': [{'profile_id': TEACH, 'class_id': 1, 'role': 'head'}],
            'blog_posts': vis, 'names': [{'id': '00000000-0000-0000-0000-0000000000d2', 'full_name': 'Sınaqov Bekzat'}],
            'blog_comments': [{'id': 1, 'post_id': 1, 'name': 'Ata-ana', 'body': 'Júdá jaqsı jazılǵan!', 'status': 'pending', 'created_at': '2026-12-07T10:00:00Z'},
                              {'id': 2, 'post_id': 1, 'name': 'Dos', 'body': 'Ráhmet!', 'status': 'approved', 'created_at': '2026-12-06T10:00:00Z'}],
            'notifications': []}

FAKE = open(os.path.join(HERE, 'fake-supabase.js'), encoding='utf-8').read()
problems = []

class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
srv = socketserver.TCPServer(('127.0.0.1', 0), Quiet); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{port}/portal/'

def open_page(br, page, lang, role, width):
    ctx = br.new_context(viewport={'width': width, 'height': 860}, device_scale_factor=1, is_mobile=width <= 420, has_touch=width <= 420)
    data = json.dumps(sample(role), ensure_ascii=False)
    ctx.add_init_script(f"window.__DATA = {data}; window.__ROLE = '{role}'; localStorage.setItem('portal-lang', '{lang}');")
    ctx.route(re.compile(r'https://cdn\.jsdelivr\.net/npm/@supabase/.*'), lambda r: r.fulfill(body=FAKE, content_type='application/javascript'))
    ctx.route(re.compile(r'https://fonts\.(googleapis|gstatic)\.com/.*'), lambda r: r.abort())
    p = ctx.new_page(); errs = []
    p.on('pageerror', lambda e: errs.append(str(e)))
    p.on('console', lambda m: m.type == 'error' and 'net::ERR' not in m.text and errs.append(m.text))
    p.on('dialog', lambda d: d.accept())
    p.goto(BASE + page); p.wait_for_timeout(500)
    return ctx, p, errs

def check(p, errs, label):
    if errs: problems.append(f'{label}: JS error {errs}')
    sw = p.evaluate('document.documentElement.scrollWidth'); vw = p.evaluate('innerWidth')
    if sw > vw + 1: problems.append(f'{label}: page is {sw}px wide on a {vw}px screen (sideways scroll)')
    txt = p.evaluate('document.body.innerText + [...document.querySelectorAll("[placeholder],[title]")].map(e => e.placeholder + " " + e.title).join(" ")')
    raw = sorted(set(re.findall(r'\b(?:bl|sx|tk)_[a-z_]+\b', txt)))
    if raw: problems.append(f'{label}: untranslated keys {raw}')
def expect(c, m):
    if not c: problems.append(m)
writes = lambda p, name: p.evaluate(f'(window.__WRITES || []).filter(x => x.name === "{name}")')
rpcs = lambda p, name: p.evaluate(f'(window.__RPC || []).filter(x => x.name === "{name}").map(x => x.a)')

with sync_playwright() as pw:
    br = pw.chromium.launch()
    # my posts, every language, phone and desktop
    for lang in ('kaa', 'en', 'uz', 'ru'):
        for width in (360, 1280):
            ctx, p, errs = open_page(br, 'blog.html', lang, 'student', width)
            check(p, errs, f'mine {lang} {width}')
            expect(len(p.query_selector_all('.bl-card')) == 3, f'{lang} {width}: my posts not 3 cards')
            expect(p.query_selector('.bl-st-published') and p.query_selector('.bl-st-rejected') and p.query_selector('.bl-st-draft'), f'{lang}: statuses missing')
            expect('Atamanı qısqartıń' in p.inner_text('#view'), f'{lang}: returned note not shown')
            expect(p.query_selector('#tabs a[href="#review"]') is None, f'{lang}: a student sees the review tab')
            p.screenshot(path=f'{OUT}/mine-{lang}-{width}.png', full_page=True)
            ctx.close()

    # editor: write, toolbar, preview, autosave + restore, validation, send
    for width in (1280, 360):
        ctx, p, errs = open_page(br, 'blog.html#write', 'kaa', 'student', width)
        check(p, errs, f'editor {width}')
        p.fill('#blTitle', 'Bizdiń robot klubı')
        p.click('#blBody'); p.keyboard.type('Bul jıl biz robot qurdıq. ')
        p.click('[data-tool=b]'); p.keyboard.type('Úlken jeńis')
        expect('**Úlken jeńis**' in p.input_value('#blBody'), f'{width}: bold button did not wrap the text')
        p.click('#blSend'); p.wait_for_timeout(150)
        expect(p.is_visible('#blErr'), f'{width}: sending a too-short post gave no message')
        p.fill('#blBody', BODY)
        expect('min' in p.inner_text('#blCount') or 'sóz' in p.inner_text('#blCount'), 'word count missing')
        p.click('.bl-cats input[value=science] + span'); p.fill('#blTags', 'robot, STEM')
        p.wait_for_timeout(900)
        expect(p.evaluate("!!localStorage.getItem('bl-draft-new')"), f'{width}: not autosaved on this device')
        p.click('[data-mode=preview]'); p.wait_for_timeout(150)
        prev = p.inner_html('#blPrev')
        expect('<h2>Tayarlıq</h2>' in prev and '<strong>úsh ay</strong>' in prev and '<blockquote>' in prev, f'{width}: preview does not render the text')
        p.screenshot(path=f'{OUT}/editor-preview-{width}.png', full_page=True)
        p.click('[data-mode=write]')
        p.screenshot(path=f'{OUT}/editor-{width}.png', full_page=True)
        if width == 1280:
            # leave and come back: the unsaved version can be brought back
            p.evaluate("DIRTY = false"); p.goto(BASE + 'blog.html#mine'); p.wait_for_timeout(400)
            p.goto(BASE + 'blog.html#write'); p.wait_for_timeout(500)
            expect(p.is_visible('#blRestore'), 'unsaved version not offered back')
            p.click('#blRestoreY'); p.wait_for_timeout(150)
            expect(p.input_value('#blTitle') == 'Bizdiń robot klubı', 'restored title wrong')
        p.click('#blSend'); p.wait_for_timeout(400)
        w = writes(p, 'blog_posts')
        expect(w and w[-1]['op'] == 'insert' and w[-1]['v']['status'] == 'submitted' and w[-1]['v']['category'] == 'science' and w[-1]['v']['tags'] == ['robot', 'STEM'],
               f'{width}: send saved wrong data: {w[-1] if w else None}')
        expect(not rpcs(p, 'blog_review'), 'a student publish call was made')
        check(p, errs, f'editor after send {width}'); ctx.close()

    # title written as "## ..." in the text with the title box empty: taken as the title, not "no title"
    ctx, p, errs = open_page(br, 'blog.html#write', 'kaa', 'student', 360)
    p.click('#blDraft'); p.wait_for_timeout(200)
    expect(p.is_visible('#blErr') and 'bad' in (p.get_attribute('#blTitle', 'class') or ''), 'empty title: no message or red title box')
    p.fill('#blBody', '## Bizdiń sayaxat\n\nBiz Nókiske bardıq.'); p.click('#blDraft'); p.wait_for_timeout(400)
    w = writes(p, 'blog_posts')
    expect(w and w[-1]['v']['title'] == 'Bizdiń sayaxat' and w[-1]['v']['body'].startswith('Biz Nókiske'), f'"## title" in the text not used as the title: {w[-1] if w else None}')
    check(p, errs, 'title from text'); ctx.close()

    # returned post: note shown in the editor
    ctx, p, errs = open_page(br, 'blog.html#edit/2', 'en', 'student', 1280)
    expect('Atamanı qısqartıń' in p.inner_text('#view') and p.input_value('#blTitle') == 'Kitap haqqında oylarım', 'returned post not opened in the editor with its note')
    check(p, errs, 'edit returned'); ctx.close()
    ctx, p, errs = open_page(br, 'blog.html#edit/1', 'en', 'student', 1280)
    expect(p.query_selector('.bl-warn') is not None, 'editing a published post gives no warning that it goes back to review')
    ctx.close()

    # admin: switch "posts appear at once / after a teacher checks" (sql/39); teachers do not see it
    ctx, p, errs = open_page(br, 'blog.html#review', 'kaa', 'admin', 360)
    expect(len(p.query_selector_all('input[name=blMode]')) == 2, 'admin: no "when do posts appear" switch')
    p.click('input[name=blMode][value=true] + span'); p.wait_for_timeout(300)
    w = writes(p, 'blog_settings')
    expect(w and w[-1]['op'] == 'update' and w[-1]['v']['instant'] is True, f'switch did not save: {w}')
    p.screenshot(path=f'{OUT}/review-admin-switch-360.png', full_page=True)
    check(p, errs, 'admin switch'); ctx.close()
    ctx, p, errs = open_page(br, 'blog.html#review', 'kaa', 'teacher', 1280)
    expect(p.query_selector('input[name=blMode]') is None, 'a teacher sees the admin switch'); ctx.close()

    # class teacher: review queue (return needs a note), comments
    for lang, width in (('kaa', 1280), ('ru', 360)):
        ctx, p, errs = open_page(br, 'blog.html#review', lang, 'teacher', width)
        check(p, errs, f'review {lang} {width}')
        expect('Sport kúni' in p.inner_text('#view') and 'Sınaqov Bekzat' in p.inner_text('#view'), f'{lang}: queue does not show the post and its author')
        p.screenshot(path=f'{OUT}/review-{lang}-{width}.png', full_page=True)
        p.click('[data-rev] [data-act=return]'); p.wait_for_timeout(150)
        expect(not rpcs(p, 'blog_review'), f'{lang}: returned without a note')
        p.fill('[data-rev] textarea', 'Súwret qosıń.'); p.click('[data-rev] [data-act=return]'); p.wait_for_timeout(300)
        r = rpcs(p, 'blog_review')
        expect(r and r[-1] == {'p_id': 4, 'p_action': 'return', 'p_note': 'Súwret qosıń.'}, f'{lang}: return call wrong: {r}')
        p.goto(BASE + 'blog.html#comments'); p.wait_for_timeout(500)
        expect('Júdá jaqsı jazılǵan!' in p.inner_text('#view'), f'{lang}: pending comment not listed')
        p.click('[data-ca=approve]'); p.wait_for_timeout(300)
        expect(rpcs(p, 'blog_comment_review') == [{'p_id': 1, 'p_action': 'approve'}], f'{lang}: comment approve call wrong')
        p.screenshot(path=f'{OUT}/comments-{lang}-{width}.png', full_page=True)
        check(p, errs, f'comments {lang} {width}'); ctx.close()

    # all posts: search; admin can feature / hide, a teacher cannot
    ctx, p, errs = open_page(br, 'blog.html#all', 'en', 'admin', 1280)
    check(p, errs, 'all admin')
    expect(p.query_selector('[data-fa=unfeature]') is not None and p.query_selector('[data-fa=hide]') is not None, 'admin has no feature/hide buttons')
    p.fill('#blQ', 'nothing-like-this'); p.wait_for_timeout(150)
    expect(len(p.query_selector_all('.bl-row')) == 0, 'search does not filter')
    p.fill('#blQ', 'olimpiada'); p.wait_for_timeout(150)
    expect(len(p.query_selector_all('.bl-row')) == 1, 'search by title failed')
    p.screenshot(path=f'{OUT}/all-admin-1280.png', full_page=True); ctx.close()
    ctx, p, errs = open_page(br, 'blog.html#all', 'kaa', 'teacher', 360)
    expect(p.query_selector('[data-fa]') is None, 'a teacher sees admin buttons')
    check(p, errs, 'all teacher'); p.screenshot(path=f'{OUT}/all-teacher-360.png', full_page=True); ctx.close()

    # read one post
    ctx, p, errs = open_page(br, 'blog.html#p1', 'kaa', 'student', 360)
    expect('<h2>Tayarlıq</h2>' in p.inner_html('.bl-art'), 'post not rendered')
    check(p, errs, 'read post'); p.screenshot(path=f'{OUT}/read-360.png', full_page=True); ctx.close()
    br.close()

srv.shutdown()
if problems:
    print('\n'.join('FAIL  ' + x for x in problems)); sys.exit(1)
print('ALL PASSED (blog in the portal). Screenshots:', OUT)
