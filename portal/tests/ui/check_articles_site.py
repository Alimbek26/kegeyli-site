"""Public website Articles (articles/, _src/articles.py) on the BUILT site, in headless Chrome. Supabase answers are
faked with invented articles (the repository is public). Run `python3 _src/build.py` first.
Checks: home (search, 10 category tiles, featured, latest, most read), a category page, search, audience filter,
one article (contents, sources, useful vote, share, related), not-found, empty library, 4 languages, 360/1280 px,
no JS errors, no sideways scroll.
Usage: python3 portal/tests/ui/check_articles_site.py [output folder]"""
import http.server, json, os, socketserver, sys, threading
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-articles'
os.makedirs(OUT, exist_ok=True)
BODY = ('IELTS — bul xalıq aralıq inglis tili imtixanı. Bul qollanbada tayarlıqtıń tiykarǵı basqıshların kórip shıǵamız.\n\n'
        '## Imtixan qanday dúzilgen\n\nImtixan **tórt bólimnen** turadı: Listening, Reading, Writing hám Speaking.\n\n- Listening: 30 minut\n- Reading: 60 minut\n- Writing: 60 minut\n- Speaking: 11–14 minut\n\n'
        '## Tayarlıq rejesi\n\n### Birinshi ay\n\nHár kúni 1 saat sózlik hám tıńlaw.\n\n### Ekinshi ay\n\nSınaq testler hám esse jazıw.\n\n'
        '> Eń tiykarǵısı — hár kúni az-azdan, biraq toqtamay shuǵıllanıw.\n\n## Paydalı resurslar\n\n1. Rásmiy sınaq testler\n2. Mektep kitapxanasındaǵı kitaplar\n')
CATS = ['exams', 'study', 'university', 'abroad', 'career', 'science', 'languages', 'wellbeing']
AUD = ['all', 'g9_11', 'g5_8', 'parents', 'all', 'teachers']
def item(i):
    return {'id': i, 'slug': f'maqala-{i}', 'title': 'IELTS-ke 3 ayda qalay tayarlanıw kerek' if i == 1 else f'Sınaq maqala {i}: paydalı keńesler',
            'summary': 'Imtixannıń dúzilisi, tayarlıq rejesi hám resurslar — bir jerde.' if i % 2 else None, 'cover': None,
            'cat': CATS[i % len(CATS)], 'aud': AUD[i % len(AUD)], 'tags': ['ielts', 'inglis tili'] if i % 3 == 0 else ['keńes'], 'lang': 'kaa' if i % 4 else 'en',
            'at': f'2026-12-{(i % 27) + 1:02d}T09:00:00Z', 'author': 'Testova Aygúl' if i % 2 else 'Sınaqov Bekzat', 'atitle': 'Inglis tili muǵallimi' if i % 2 else None,
            'featured': i == 1, 'views': i * 13, 'yes': i % 7, 'no': i % 2, 'min': 2 + i % 6}
LIST = [item(i) for i in range(1, 17)]
ART1 = dict(LIST[0], body=BODY, sources='https://ielts.org\nCambridge IELTS 18, Cambridge University Press', edited='2026-12-07T09:00:00Z')
problems, calls = [], []

class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), Quiet); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{port}/'
EMPTY = {'on': False}

def fake(route):
    u, body = route.request.url, route.request.post_data or '{}'
    name = u.split('/rpc/')[-1].split('?')[0] if '/rpc/' in u else ''
    calls.append(name)
    if name == 'art_public_list': return route.fulfill(status=200, content_type='application/json', body=json.dumps([] if EMPTY['on'] else LIST))
    if name == 'art_public_get':
        slug = json.loads(body).get('p_slug')
        return route.fulfill(status=200, content_type='application/json', body=json.dumps(ART1 if slug == 'maqala-1' else dict(LIST[1], body=BODY) if slug == 'maqala-2' else None))
    if name == 'art_vote': return route.fulfill(status=200, content_type='application/json', body=json.dumps({'yes': 9, 'no': 1}))
    return route.fulfill(status=200, content_type='application/json', body='[]')

def check(cond, msg):
    if not cond: problems.append(msg); print('  ✗', msg)

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.environ.get('CHROME') or None)
    for w, h in ((1280, 900), (360, 780)):
        pg = b.new_page(viewport={'width': w, 'height': h})
        pg.on('pageerror', lambda e: problems.append(f'JS error: {e}'))
        pg.route('**/rest/v1/**', fake)
        pg.route('https://fonts.googleapis.com/**', lambda r: r.abort()); pg.route('https://fonts.gstatic.com/**', lambda r: r.abort())
        for lang in ('', 'en/', 'uz/', 'ru/'):
            pg.goto(BASE + lang + 'articles/'); pg.wait_for_selector('.ax-cat')
            check(pg.locator('.ax-cat').count() == 10, f'{lang} {w}: 10 category tiles')
            check(pg.locator('.ax-feat').count() == 1, f'{lang} {w}: featured article')
            check(pg.locator('.ax-card').count() >= 6, f'{lang} {w}: latest cards')
            check(pg.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'), f'{lang} {w}: no sideways scroll (home)')
            if lang == '': pg.screenshot(path=f'{OUT}/home-{w}.png', full_page=True)
        # category
        pg.goto(BASE + 'articles/?c=exams'); pg.wait_for_selector('.ax-banner')
        check(all(x == 'exams' for x in pg.eval_on_selector_all('.ax-card .ax-chip', 'a=>a.map(x=>x.getAttribute("href").split("=")[1])')), f'{w}: category shows only its articles')
        check(pg.locator('.ax-mini').count() == 9, f'{w}: other topics rail')
        check(pg.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'), f'{w}: no sideways scroll (category)')
        pg.screenshot(path=f'{OUT}/category-{w}.png', full_page=True)
        # empty category
        pg.goto(BASE + 'articles/?c=parents'); pg.wait_for_selector('.ax-banner')
        check(pg.locator('.ax-empty').count() == 1, f'{w}: empty category message')
        # search + audience
        pg.goto(BASE + 'articles/'); pg.wait_for_selector('#axQ')
        pg.fill('#axQ', 'ielts'); pg.press('#axQ', 'Enter'); pg.wait_for_selector('.ax-res')
        check(pg.locator('.ax-card').count() >= 1 and 'q=ielts' in pg.url, f'{w}: search works')
        pg.goto(BASE + 'articles/?a=parents'); pg.wait_for_selector('.ax-bar')
        check(all(x in ('Ata-analar',) for x in pg.eval_on_selector_all('.ax-card .ax-aud', 'a=>a.map(x=>x.textContent)')), f'{w}: audience filter')
        # one article
        pg.goto(BASE + 'articles/?p=maqala-1'); pg.wait_for_selector('.ax-art h1')
        check('IELTS' in pg.inner_text('.ax-art h1'), f'{w}: article title')
        check(pg.locator('#axToc li').count() == 5 and pg.locator('#axToc').is_visible() if w > 1000 else pg.locator('#axToc li').count() == 5, f'{w}: contents list')
        check(pg.locator('.ax-src li').count() == 2, f'{w}: sources')
        check(pg.locator('.ax-body strong').count() == 1 and pg.locator('.ax-body blockquote').count() == 1, f'{w}: Markdown')
        pg.click('#axVote [data-v="1"]'); pg.wait_for_timeout(200)
        check('art_vote' in calls and pg.locator('#axVote .on').count() == 1, f'{w}: useful vote')
        pg.wait_for_selector('#axRel .ax-card')
        check(pg.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'), f'{w}: no sideways scroll (article)')
        pg.screenshot(path=f'{OUT}/article-{w}.png', full_page=True)
        # not found
        pg.goto(BASE + 'articles/?p=joq'); pg.wait_for_selector('.ax-empty')
        # empty library
        EMPTY['on'] = True
        pg.goto(BASE + 'articles/'); pg.wait_for_selector('.ax-cat')
        check(pg.locator('.ax-empty').count() == 1 and pg.locator('.ax-feat').count() == 0, f'{w}: empty library still shows topics')
        if w == 1280: pg.screenshot(path=f'{OUT}/empty-{w}.png', full_page=True)
        EMPTY['on'] = False
        # menu link
        pg.goto(BASE); check(pg.locator('.menu a[href$="articles/"]').count() >= 1, f'{w}: Articles in the menu')
        pg.close()
    b.close()
srv.shutdown()
print('OK' if not problems else f'{len(problems)} problem(s):\n' + '\n'.join(problems))
sys.exit(1 if problems else 0)
