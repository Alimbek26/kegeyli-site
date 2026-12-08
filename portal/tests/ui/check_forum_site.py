"""Public website forum (forum/, _src/forum.py) on the BUILT site, in headless Chrome. Supabase answers are faked with
invented topics and names (the repository is public). Run `python3 _src/build.py` first.
Checks: categories, list, sort, search, "show more", one topic (best answer first, guest / teacher labels), like,
report, reply (shown at once and "checked first"), new topic, read-only mode, error message, 4 languages, 360/1280 px,
no JS errors, no sideways scroll.
Usage: python3 portal/tests/ui/check_forum_site.py [output folder]"""
import http.server, json, os, re, socketserver, sys, threading
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-forumsite'
os.makedirs(OUT, exist_ok=True)
CATS = [{'slug': 'news', 'icon': 'megaphone', 'name': {'kaa': 'Jańalıqlar', 'en': 'News', 'uz': 'Yangiliklar', 'ru': 'Новости'}, 'staff_only': True, 'threads': 1},
        {'slug': 'study', 'icon': 'book', 'name': {'kaa': 'Sabaqlar', 'en': 'Lessons', 'uz': 'Darslar', 'ru': 'Уроки'}, 'staff_only': False, 'threads': 40},
        {'slug': 'uni', 'icon': 'grad', 'name': {'kaa': 'Universitetler', 'en': 'Universities', 'uz': 'Universitetlar', 'ru': 'Вузы'}, 'staff_only': False, 'threads': 3}]
STU = {'name': 'Sınaqov Bekzat', 'cls': '10-A', 'role': 'student'}
TEA = {'name': 'Testova Gúlnara', 'cls': None, 'role': 'teacher'}
GST = {'name': 'Mısalov Daniyar', 'cls': '9-B', 'role': 'guest'}
def th(i):
    return {'id': i, 'title': 'Integraldı qalay túsiniw kerek?' if i == 1 else f'Sınaq tema {i}', 'cat': 'study' if i % 3 else 'uni', 'pinned': i == 2, 'locked': i == 3,
            'solved': i == 1, 'replies': i % 4, 'likes': i % 5, 'last': f'2026-12-{(i % 27) + 1:02d}T09:00:00Z', 'excerpt': 'Qısqasha soraw.', 'who': (STU, GST, TEA)[i % 3]}
LIST = [th(i) for i in range(1, 32)]
THREAD = {'id': 1, 'title': 'Integraldı qalay túsiniw kerek?', 'cat': 'study', 'at': '2026-12-05T09:00:00Z', 'pinned': False, 'locked': False, 'best': 12, 'who': STU,
          'posts': [{'id': 10, 'body': 'Sabaqta túsinbedim.\n\nKim járdem beredi? https://kegeyliqm.uz/study/', 'at': '2026-12-05T09:00:00Z', 'edited': False, 'first': True, 'likes': 1, 'who': STU},
                    {'id': 11, 'body': 'Men de bilmeymen <b>qalın</b>', 'at': '2026-12-05T10:00:00Z', 'edited': False, 'first': False, 'likes': 0, 'who': GST},
                    {'id': 12, 'body': 'Aldın tuwındını qaytalań.', 'at': '2026-12-05T11:00:00Z', 'edited': True, 'first': False, 'likes': 4, 'who': TEA}]}
MODE = {'v': 'instant'}
problems, calls = [], []

class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), Quiet); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{port}/'

def api(route):
    name = route.request.url.split('/rpc/')[-1].split('?')[0]
    body = json.loads(route.request.post_data or '{}')
    calls.append((name, body))
    st = 200
    if name == 'forum_public_home': out = {'cats': CATS, 'stats': {'threads': 44, 'posts': 120, 'solved': 9}, 'mode': MODE['v']}
    elif name == 'forum_public_threads':
        rows = [t for t in LIST if (not body.get('p_cat') or t['cat'] == body['p_cat']) and (not body.get('p_q') or body['p_q'].lower() in t['title'].lower())]
        out = rows[body.get('p_offset', 0): body.get('p_offset', 0) + body.get('p_limit', 31)]
    elif name == 'forum_public_thread': out = THREAD if body.get('p_id') == 1 else None
    elif name == 'forum_guest_like': out = 5 if body.get('p_on') else 4
    elif name == 'forum_guest_report': out = None
    elif name in ('forum_guest_reply', 'forum_guest_thread'):
        if '+998' in body.get('p_body', ''): st, out = 400, {'message': 'Please do not write phone numbers'}
        else: out = {'id': 99 if name == 'forum_guest_reply' else 1, 'shown': MODE['v'] == 'instant'}
    else: return route.fulfill(status=404, body='{}')
    route.fulfill(status=st, body=json.dumps(out, ensure_ascii=False), content_type='application/json', headers={'Access-Control-Allow-Origin': '*'})

def open_page(br, path, width):
    ctx = br.new_context(viewport={'width': width, 'height': 860}, device_scale_factor=1, is_mobile=width <= 420, has_touch=width <= 420)
    ctx.route(re.compile(r'https://[a-z0-9]+\.supabase\.co/rest/v1/rpc/.*'), api)
    ctx.route(re.compile(r'https://fonts\.(googleapis|gstatic)\.com/.*'), lambda r: r.abort())
    p = ctx.new_page(); errs = []
    p.on('pageerror', lambda e: errs.append(str(e)))
    p.on('console', lambda m: m.type == 'error' and 'net::ERR' not in m.text and 'Failed to load resource' not in m.text and errs.append(m.text))
    p.on('dialog', lambda d: d.accept('spam'))
    p.goto(BASE + path); p.wait_for_timeout(700)
    return ctx, p, errs

def check(p, errs, label):
    if errs: problems.append(f'{label}: JS error {errs}')
    sw = p.evaluate('document.documentElement.scrollWidth'); vw = p.evaluate('innerWidth')
    if sw > vw + 1: problems.append(f'{label}: page is {sw}px wide on a {vw}px screen (sideways scroll)')
def expect(c, m):
    if not c: problems.append(m)
rows = lambda p: len(p.query_selector_all('#foList .fo-row'))

with sync_playwright() as pw:
    br = pw.chromium.launch()
    for lang, pre in (('kaa', ''), ('en', 'en/'), ('uz', 'uz/'), ('ru', 'ru/')):
        for width in (360, 1280):
            ctx, p, errs = open_page(br, pre + 'forum/', width)
            check(p, errs, f'list {lang} {width}')
            expect(len(p.query_selector_all('.fo-catc')) == 3, f'{lang} {width}: categories missing')
            expect(rows(p) == 30 and p.query_selector('#foMore') is not None, f'{lang} {width}: should show 30 topics and "show more" ({rows(p)})')
            expect(p.query_selector('.fo-tag.g') is not None and p.query_selector('.fo-tag.t') is not None, f'{lang} {width}: guest / teacher labels missing')
            p.screenshot(path=f'{OUT}/list-{lang}-{width}.png', full_page=True)
            ctx.close()
            ctx, p, errs = open_page(br, pre + 'forum/?t=1', width)
            check(p, errs, f'topic {lang} {width}')
            posts = p.query_selector_all('.fo-post')
            expect(len(posts) == 3 and 'best' in (posts[1].get_attribute('class') or ''), f'{lang} {width}: best answer should come right after the question')
            p.screenshot(path=f'{OUT}/topic-{lang}-{width}.png', full_page=True)
            ctx.close()

    # list: more, sort, search, category
    ctx, p, errs = open_page(br, 'forum/', 1280)
    p.click('#foMore button'); p.wait_for_timeout(400)
    expect(rows(p) == 31 and p.query_selector('#foMore') is None, f'"show more" should load the last topic ({rows(p)})')
    p.click('[data-s=new]'); p.wait_for_timeout(400)
    expect('s=new' in p.url and calls[-1][1].get('p_sort') == 'new', 'sort "new" not sent')
    p.fill('#foQ', 'integral'); p.wait_for_timeout(700)
    expect(rows(p) == 1 and 'q=integral' in p.url, f'search should find 1 topic ({rows(p)})')
    p.fill('#foQ', 'zzzz'); p.wait_for_timeout(700)
    expect(p.query_selector('#foList .bl-empty') is not None, 'empty search should say nothing found')
    p.goto(BASE + 'forum/?c=uni'); p.wait_for_timeout(600)
    expect(all(c[1].get('p_cat') == 'uni' for c in calls[-1:]) and p.query_selector('.fo-catc.on') is not None, 'category filter not applied')
    check(p, errs, 'list actions'); ctx.close()

    # topic: escaping, links, like, report, reply shown at once, phone error
    ctx, p, errs = open_page(br, 'forum/?t=1', 1280)
    expect(p.query_selector('.fo-txt b') is None and '<b>qalın</b>' in p.inner_text('#p11'), 'HTML in a post was not escaped')
    expect(p.get_attribute('#p10 .fo-txt a', 'href') == 'https://kegeyliqm.uz/study/', 'link in a post not clickable')
    p.click('[data-like="12"]'); p.wait_for_timeout(300)
    expect(p.inner_text('[data-like="12"] b') == '5' and 'on' in p.get_attribute('[data-like="12"]', 'class'), 'like did not count')
    expect(calls[-1][0] == 'forum_guest_like' and len(calls[-1][1].get('p_token', '')) == 32, 'like sent without a device token')
    p.click('[data-rep="11"]'); p.wait_for_timeout(300)
    expect(calls[-1][0] == 'forum_guest_report' and calls[-1][1].get('p_reason') == 'spam', 'report not sent')
    p.click('#foF button[type=submit]'); p.wait_for_timeout(200)
    expect('err' in p.get_attribute('#foM', 'class'), 'empty answer should show an error')
    p.fill('#foN', 'Mısalov Daniyar'); p.fill('#foC', '9-B'); p.fill('#foB', 'Meniń nomerim +998 90 000 00 00')
    p.click('#foF button[type=submit]'); p.wait_for_timeout(400)
    expect('telefon' in p.inner_text('#foM').lower(), 'phone-number error not explained: ' + p.inner_text('#foM'))
    p.fill('#foB', 'Ráhmet, túsindim!'); p.click('#foF button[type=submit]'); p.wait_for_timeout(800)
    expect(any(c[0] == 'forum_guest_reply' and c[1].get('p_name') == 'Mısalov Daniyar' and c[1].get('p_class') == '9-B' for c in calls), 'reply not sent with name + class')
    p.reload(); p.wait_for_timeout(600)
    expect(p.input_value('#foN') == 'Mısalov Daniyar', 'name not remembered for the next answer')
    expect('on' in p.get_attribute('[data-like="12"]', 'class'), 'like not remembered')
    check(p, errs, 'topic actions'); ctx.close()

    # topic not found
    ctx, p, errs = open_page(br, 'forum/?t=777', 360)
    expect(p.query_selector('#fo .bl-empty') is not None, 'missing topic should say not found'); check(p, errs, 'not found'); ctx.close()

    # new topic, "checked first" mode: staff-only category not offered, waiting message
    MODE['v'] = 'approve'
    ctx, p, errs = open_page(br, 'forum/?new=1&c=uni', 360)
    opts = [o.get_attribute('value') for o in p.query_selector_all('#foK option')]
    expect(opts == ['study', 'uni'] and p.input_value('#foK') == 'uni', f'new topic categories wrong: {opts}')
    expect(p.query_selector('.fo-form .fo-note') is not None, '"checked first" note missing')
    p.fill('#foT', 'Sınaq soraw'); p.fill('#foB', 'Tekst'); p.fill('#foN', 'Mısalov Daniyar'); p.click('#foNF button[type=submit]'); p.wait_for_timeout(500)
    expect('ok' in (p.get_attribute('#foM', 'class') or ''), 'waiting message not shown after sending')
    p.screenshot(path=f'{OUT}/new-360.png', full_page=True)
    check(p, errs, 'new topic'); ctx.close()

    # read-only mode: no writing anywhere
    MODE['v'] = 'off'
    ctx, p, errs = open_page(br, 'forum/?t=1', 1280)
    expect(p.query_selector('#foF') is None and p.query_selector('.fo-note') is not None, 'read-only mode still shows the answer form')
    p.goto(BASE + 'forum/'); p.wait_for_timeout(600)
    expect(p.query_selector('a[href^="?new"]') is None, 'read-only mode still offers "new topic"')
    check(p, errs, 'read only'); ctx.close()

    # nav: the menu links to the website forum, not the portal
    ctx, p, errs = open_page(br, 'en/', 1280)
    expect(p.query_selector('nav a[href$="forum/"]') is not None and p.query_selector('nav a[href*="portal/forum.html"]') is None, 'menu still links to the portal forum')
    ctx.close()
    br.close()

print('\n'.join(problems) if problems else f'forum website: all checks passed ({len(calls)} faked calls), pictures in {OUT}')
sys.exit(1 if problems else 0)
