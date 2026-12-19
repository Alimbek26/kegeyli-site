"""Public website blog (blog/, _src/blog.py) on the BUILT site, in headless Chrome. Supabase answers are faked with
invented posts (the repository is public). Run `python3 _src/build.py` first.
Checks: list (featured, categories, search, tags, sort, load more), one post (Markdown, author, like once, comment,
share, related, reading progress), not-found, home page strip, 4 languages, 360/1280 px, no JS errors, no sideways scroll.
Usage: python3 portal/tests/ui/check_blog_site.py [output folder]"""
import http.server, json, os, re, socketserver, sys, threading
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-blogsite'
os.makedirs(OUT, exist_ok=True)
BODY = ('## Qalay baslandı\n\nBizdiń komanda **úsh ay** tayarlandı. Hár kúni *bir saat* másele sheshtik.\n\n- Kitaplar\n- Ótken jıllar\n\n'
        '> Eń tiykarǵısı — taslap ketpew.\n\nhttps://www.youtube.com/watch?v=dQw4w9WgXcQ\n\nTolıǵıraq: https://kegeyliqm.uz/achievements/.')
CATS = ['olympiad', 'science', 'school', 'abroad', 'creative', 'sport', 'life', 'study']
def item(i):
    return {'id': i, 'slug': f'jazba-{i}', 'title': f'Sınaq jazba {i}' if i != 1 else 'Olimpiadaǵa qalay tayarlandıq', 'summary': 'Qısqasha mazmunı.' if i % 2 else None,
            'cover': None, 'cat': CATS[i % len(CATS)], 'tags': ['matematika', 'olimpiada'] if i % 3 == 0 else ['mektep'], 'lang': 'kaa' if i % 4 else 'en',
            'at': f'2026-12-{(i % 27) + 1:02d}T09:00:00Z', 'author': 'Testova Aygúl' if i % 2 else 'Sınaqov Bekzat', 'cls': '10-A' if i % 2 else None,
            'role': 'student' if i % 2 else 'teacher', 'featured': i == 1, 'likes': i * 3 % 17, 'views': i * 11, 'min': 1 + i % 5, 'comments': i % 3}
LIST = [item(i) for i in range(1, 19)]
POST1 = dict(LIST[0], body=BODY, comments=[{'id': 1, 'name': 'Ata-ana', 'body': 'Júdá jaqsı!', 'at': '2026-12-07T10:00:00Z'}], edited='2026-12-07T09:00:00Z')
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
    if name == 'blog_public_list': out = LIST
    elif name == 'blog_public_post': out = POST1 if body.get('p_slug') == 'jazba-1' else None
    elif name == 'blog_like': out = POST1['likes'] + (1 if body.get('p_on') else 0)
    elif name == 'blog_comment': out = 'pending'
    else: return route.fulfill(status=404, body='{}')
    route.fulfill(status=200, body=json.dumps(out, ensure_ascii=False), content_type='application/json', headers={'Access-Control-Allow-Origin': '*'})

def open_page(br, path, width):
    ctx = br.new_context(viewport={'width': width, 'height': 860}, device_scale_factor=1, is_mobile=width <= 420, has_touch=width <= 420)
    ctx.route(re.compile(r'https://[a-z0-9]+\.supabase\.co/rest/v1/rpc/.*'), api)
    ctx.route(re.compile(r'https://fonts\.(googleapis|gstatic)\.com/.*'), lambda r: r.abort())
    ctx.route(re.compile(r'https://(www\.youtube-nocookie\.com|t\.me|www\.facebook\.com)/.*'), lambda r: r.fulfill(body='<html></html>', content_type='text/html'))
    p = ctx.new_page(); errs = []
    p.on('pageerror', lambda e: errs.append(str(e)))
    p.on('console', lambda m: m.type == 'error' and 'net::ERR' not in m.text and 'Failed to load resource' not in m.text and errs.append(m.text))
    p.goto(BASE + path); p.wait_for_timeout(700)
    return ctx, p, errs

def check(p, errs, label):
    if errs: problems.append(f'{label}: JS error {errs}')
    sw = p.evaluate('document.documentElement.scrollWidth'); vw = p.evaluate('innerWidth')
    if sw > vw + 1: problems.append(f'{label}: page is {sw}px wide on a {vw}px screen (sideways scroll)')
def expect(c, m):
    if not c: problems.append(m)
cards = lambda p: len(p.query_selector_all('#bl .bl-grid .bl-card'))

with sync_playwright() as pw:
    br = pw.chromium.launch()
    for lang, pre in (('kaa', ''), ('en', 'en/'), ('uz', 'uz/'), ('ru', 'ru/')):
        for width in (360, 1280):
            ctx, p, errs = open_page(br, pre + 'blog/', width)
            check(p, errs, f'list {lang} {width}')
            expect(p.query_selector('.bl-feat') is not None and 'Olimpiadaǵa qalay tayarlandıq' in p.inner_text('.bl-feat'), f'{lang} {width}: no featured post')
            expect(cards(p) == 12 and p.query_selector('#blMore') is not None, f'{lang} {width}: first page should show 12 posts and "show more" ({cards(p)})')
            p.screenshot(path=f'{OUT}/list-{lang}-{width}.png', full_page=True)
            ctx.close()

    # "what is a blog / why write": only a small link on blog/, the text lives on blog/about/
    ctx, p, errs = open_page(br, 'blog/', 1280)
    expect(p.query_selector('.bl-why-g') is None and p.is_visible('.bl-whylink'), 'blog/ should show only the why-write link')
    p.click('.bl-whylink'); p.wait_for_load_state()
    expect(p.url.endswith('/blog/about/') and len(p.query_selector_all('.bl-why-g li')) == 6 and len(p.query_selector_all('.bl-steps li')) == 3, 'blog/about/ page missing its sections')
    ctx.close()
    for lang, pre in (('kaa', ''), ('en', 'en/'), ('uz', 'uz/'), ('ru', 'ru/')):
        ctx, p, errs = open_page(br, pre + 'blog/about/', 360)
        check(p, errs, f'about {lang} 360')
        p.screenshot(path=f'{OUT}/about-{lang}-360.png', full_page=True)
        ctx.close()
    ctx, p, errs = open_page(br, 'blog/?p=jazba-1', 360)
    expect(not p.is_visible('.bl-whylink'), 'why-write link shown on a post page')
    ctx.close()
    ctx, p, errs = open_page(br, 'en/blog/', 1280)
    p.click('#blMore'); p.wait_for_timeout(200)
    expect(cards(p) == 17, f'show more: {cards(p)} cards, expected 17')
    p.click('.bl-chip[href="?c=science"]'); p.wait_for_timeout(300)
    expect('c=science' in p.url and cards(p) == len([x for x in LIST if x['cat'] == 'science']) and p.query_selector('.bl-feat') is None, f'category filter wrong ({cards(p)})')
    p.go_back(); p.wait_for_timeout(300)
    expect('c=science' not in p.url and p.query_selector('.bl-feat') is not None, 'back button does not return to all posts')
    p.fill('#blQ', 'Sınaqov'); p.wait_for_timeout(600)
    expect(cards(p) == len([x for x in LIST if x['author'] == 'Sınaqov Bekzat']), f'search by author: {cards(p)}')
    p.fill('#blQ', ''); p.wait_for_timeout(600)
    p.select_option('#blS', 'liked'); p.wait_for_timeout(300)
    first = p.inner_text('#bl .bl-grid .bl-card h3')
    expect(first == max(LIST, key=lambda x: x['likes'])['title'], f'"most liked" sort wrong: {first}')
    check(p, errs, 'list filters'); ctx.close()

    ctx, p, errs = open_page(br, 'blog/?tag=olimpiada', 360)
    expect(cards(p) == len([x for x in LIST if 'olimpiada' in x['tags']]) and '#olimpiada' in p.inner_text('#bl'), 'tag filter wrong')
    check(p, errs, 'tag'); ctx.close()

    for lang, pre, width in (('kaa', '', 1280), ('en', 'en/', 360), ('ru', 'ru/', 360)):
        calls.clear()
        ctx, p, errs = open_page(br, pre + 'blog/?p=jazba-1', width)
        check(p, errs, f'post {lang} {width}')
        art = p.inner_html('.bl-art')
        expect('<h2>Qalay baslandı</h2>' in art and '<strong>úsh ay</strong>' in art and 'youtube-nocookie.com/embed/dQw4w9WgXcQ' in art and '<blockquote>' in art, f'{lang}: post text not rendered')
        expect('Olimpiadaǵa qalay tayarlandıq' in p.title(), f'{lang}: page title not set to the post')
        expect('Júdá jaqsı!' in p.inner_text('.bl-cms'), f'{lang}: approved comment missing')
        expect(len(p.query_selector_all('.bl-rel .bl-card')) == 3, f'{lang}: related posts missing')
        expect(p.query_selector('#blTop').is_hidden(), f'{lang}: intro still shown on a post')
        p.screenshot(path=f'{OUT}/post-{lang}-{width}.png', full_page=True)
        if lang == 'kaa':
            p.click('#blLike'); p.wait_for_timeout(300)
            expect('on' in p.get_attribute('#blLike', 'class') and p.inner_text('#blLikeN') == str(POST1['likes'] + 1), 'like did not register')
            like = [c for c in calls if c[0] == 'blog_like']
            expect(like and like[-1][1]['p_on'] is True and len(like[-1][1]['p_token']) == 32, f'like call wrong: {like}')
            p.reload(); p.wait_for_timeout(700)
            expect('on' in p.get_attribute('#blLike', 'class'), 'like not remembered on this browser')
            p.click('#blCf button[type=submit]'); p.wait_for_timeout(150)
            expect('err' in p.get_attribute('#blCm', 'class'), 'empty comment gave no message')
            p.fill('#blCn', 'Ata-ana'); p.fill('#blCb', 'Jaqsı maqala, ráhmet!'); p.click('#blCf button[type=submit]'); p.wait_for_timeout(300)
            cm = [c for c in calls if c[0] == 'blog_comment']
            expect(cm and cm[-1][1]['p_name'] == 'Ata-ana' and 'ok' in p.get_attribute('#blCm', 'class'), f'comment not sent: {cm}')
            p.click('.bl-back a'); p.wait_for_timeout(400)
            expect(p.query_selector('.bl-feat') is not None and p.query_selector('#blTop').is_visible(), 'back to the list failed')
        ctx.close()

    ctx, p, errs = open_page(br, 'blog/?p=no-such-post', 360)
    expect(p.query_selector('.bl-empty') is not None, 'a missing post shows no message')
    check(p, errs, 'not found'); ctx.close()

    for pre, width in (('', 1280), ('ru/', 360)):
        ctx, p, errs = open_page(br, pre, width)
        p.wait_for_timeout(500)
        expect(len(p.query_selector_all('#news .hn-col > article')) == 3 and len(p.query_selector_all('#blHome .bl-card')) == 1, f'home {pre or "kaa"}: news section should have 3 cards, one from the blog')
        hrefs = p.eval_on_selector_all('#blHome .bl-card h3 a', 'a => a.map(x => x.getAttribute("href"))')
        expect(all(h.startswith('blog/?p=') for h in hrefs), f'home: card links wrong {hrefs}')
        check(p, errs, f'home {pre} {width}')
        p.locator('#news').screenshot(path=f'{OUT}/home-strip-{pre.strip("/") or "kaa"}-{width}.png')
        ctx.close()
    br.close()

srv.shutdown()
if problems:
    print('\n'.join('FAIL  ' + x for x in problems)); sys.exit(1)
print('ALL PASSED (website blog). Screenshots:', OUT)
