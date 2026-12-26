"""Reviews of the school (sql/204, 213): the website page and home block (_src/reviews.py, needs a build) and portal/reviews.html, with invented people.
Usage: python3 portal/tests/ui/check_reviews.py [output folder]"""
import http.server, json, os, sys, threading
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-reviews'; os.makedirs(OUT, exist_ok=True)
FAKE = open(os.path.join(HERE, 'fake-supabase.js'), encoding='utf-8').read(); problems = []
def ok(c, what):
    print(('PASS  ' if c else 'FAIL  ') + what); c or problems.append(what)
CLEAN = bool(os.environ.get('CLEAN'))   # CLEAN=1: pictures for showing (no attack text, no snow)
IT = [dict(id=7, kind='parent', name='Aygúl (úlgi)', detail=None, stars=5, body='Muǵallimler hár bir bala menen jeke isleydi. Qızım matematikanı jaqsı kóre basladı.', lang='kaa', on='2026-12-24', reply=None),
      dict(id=6, kind='student', name='Bekzat', detail=10, stars=4, body='Laboratoriya sabaqları qızıq. Sport zalı úlkenirek bolsa, jáne de jaqsı bolar edi.', lang='kaa', on='2026-12-22', reply='Raxmet, Bekzat! Usınısıńızdı direktorǵa jetkerdik.'),
      dict(id=5, kind='graduate', name='Dilnaz', detail=2025, stars=5, body='IELTS hám universitetke tapsırıw boyınsha kóp járdem aldım.\n<img src=x onerror=window.HACK=1>', lang='kaa', on='2026-12-20', reply=None),
      dict(id=4, kind='guest', name='Marat', detail=None, stars=3, body='Jol kórsetkishler az eken, kirer jerdi tabıw qıyın boldı.', lang='kaa', on='2026-12-18', reply=None)]
if CLEAN: IT[2]['body'] = IT[2]['body'].split('\n')[0]
PUB = dict(n=4, avg=4.3, dist=[0, 0, 1, 1, 2], items=IT); EMPTY = dict(n=0, avg=None, dist=[0] * 5, items=[])
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
SITE = f'http://127.0.0.1:{srv.server_address[1]}/'

def site(br, path, pub=PUB, add=None, width=1280, scheme='light'):
    ctx = br.new_context(viewport={'width': width, 'height': 900}, color_scheme=scheme, service_workers='block'); sent = []; errs = []
    def route(r):
        u = r.request.url
        if '127.0.0.1' in u: return r.continue_()
        if 'rpc/rv_public' in u: return r.fulfill(json=dict(pub, items=pub['items'][:r.request.post_data_json['p_n']])) if pub else r.abort()
        if 'rpc/rv_add' in u: sent.append(r.request.post_data_json); return r.fulfill(json=add or {'ok': True})
        r.abort()
    ctx.route('**/*', route); CLEAN and ctx.add_init_script("Object.defineProperty(window,'KQSNOW',{value:null})"); p = ctx.new_page(); p.on('pageerror', lambda e: errs.append(str(e))); p.goto(SITE + path); p.wait_for_timeout(500); return ctx, p, sent, errs

RPC = r"""(function(){const now='2026-12-25T06:10:00Z',D=window.__RV={sent:[],l:window.__SEED};
window.__RPCFN={menu_counts:()=>({reviews:D.l.filter(x=>x.status==='new').length}),rv_desk:({p_action:a,p_req:q})=>{D.sent.push([a,q]);if(window.__FAIL)return{__error:{code:'PGRST202',message:'Could not find the function public.rv_desk'}};
if(a!=='list'){const o=D.l.find(x=>x.id===+q.id);if(!o)return{ok:false,error:'found'};if(a==='show')Object.assign(o,{status:'shown',reason:null,decided_at:now,decided_by:'Admin Mısal'});if(a==='home'){if(q.on&&!o.home&&D.l.filter(x=>x.home).length>=3)return{ok:false,error:'three'};o.home=q.on}if(a==='hide')Object.assign(o,{status:'hidden',home:false,reason:q.reason,decided_at:now,decided_by:'Admin Mısal'});if(a==='reply')o.reply=q.text.trim();if(a==='delete')D.l=D.l.filter(x=>x!==o)}
return{ok:true,items:D.l.map(x=>({...x}))}}}})();"""
def portal(br, lang='kaa', role='admin', width=1280, seed=True, fail=False, scheme='light', old=False, allshown=False):
    ctx = br.new_context(viewport={'width': width, 'height': 900}, color_scheme=scheme, service_workers='block'); errs = []
    l = [dict(x, at='2026-12-24T09:30:00Z', status='new' if x['id'] > 5 else 'shown', reason=None, reply=x['reply'] if x['id'] < 6 else '', decided_at=None, decided_by='') for x in IT] if seed else []
    for x in l:
        x['reply'] = x['reply'] or ''
        if not old: x['home'] = False
        if allshown: x['status'] = 'shown'
    ctx.route('**/supabase-js*', lambda r: r.fulfill(body=FAKE, content_type='text/javascript'))
    ctx.add_init_script(f"window.__ROLE={json.dumps(role)};window.__SEED={json.dumps(l)};window.__FAIL={json.dumps(fail)};window.__DATA={{}};localStorage.setItem('portal-lang',{json.dumps(lang)});"); ctx.add_init_script(RPC)
    p = ctx.new_page(); p.on('pageerror', lambda e: errs.append(str(e))); p.goto(SITE + 'portal/reviews.html'); p.wait_for_timeout(600); return ctx, p, errs
wide = lambda p: p.evaluate('document.documentElement.scrollWidth > innerWidth')

with sync_playwright() as pw:
    br = pw.chromium.launch(**({'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}))
    # ---- website: the page
    c, p, sent, errs = site(br, 'reviews/')
    ok(p.locator('.rvw-c').count() == 4 and p.inner_text('#rvwA .rvw-big') == '4,3', 'page: the reviews and the average'); ok(CLEAN or not p.evaluate('window.HACK') and '<img' in p.inner_text('#rvwL'), 'a review is shown as plain text')
    ok('Mektep juwabı' in p.inner_text('#rvwL') and '10-klass oqıwshısı' in p.inner_text('#rvwL') and '2025-jılǵı pitkeriwshi' in p.inner_text('#rvwL'), 'reply, grade and year')
    p.screenshot(path=f'{OUT}/page.png', full_page=True); p.click('#rvwT [data-k=student]'); ok(p.locator('.rvw-c').count() == 1, 'filter by group'); p.click('#rvwT [data-k=""]')
    p.click('#rvwB'); ok('Juldız' in p.inner_text('#rvwM') and not sent, 'stars are needed')
    p.click('.rvw-pick label:nth-child(4)'); ok(p.inner_text('#rvwW') == 'Jaqsı' and p.locator('.rvw-pick .on').count() == 4, 'four stars, said in words')
    p.click('#rvwB'); ok('Kim ekeni' in p.inner_text('#rvwM'), 'who is needed'); p.click('.rvw-kinds label:nth-child(2)'); ok(p.is_visible('#rvwGr') and not p.is_visible('#rvwYr') and p.is_visible('#rvwNh'), 'a student sees the grade and the first-name note')
    p.fill('#rvwNm', 'Bekzat Sınaqov'); p.click('#rvwB'); ok('familiyasız' in p.inner_text('#rvwM') and not sent, 'a surname is refused'); p.fill('#rvwNm', 'Bekzat'); p.click('#rvwB'); ok('Klas' in p.inner_text('#rvwM'), 'grade is needed')
    p.select_option('#rvwGr', '9'); p.fill('#rvwTx', 'az'); p.click('#rvwB'); ok('10 hárip' in p.inner_text('#rvwM') and not sent, 'a very short text'); p.fill('#rvwTx', 'Mektebim maǵan júdá unaydı.')
    p.screenshot(path=f'{OUT}/form.png'); p.reload(); p.wait_for_timeout(400); ok(p.input_value('#rvwTx').startswith('Mektebim') and p.locator('.rvw-pick .on').count() == 4 and p.is_visible('#rvwGr'), 'a half-written review survives a reload')
    p.click('#rvwB'); p.wait_for_timeout(300); f = sent[0]['p_form'] if sent else {}; ok(f.get('stars') == '4' and f.get('kind') == 'student' and f.get('detail') == '9' and f.get('lang') == 'kaa' and len(sent[0]['p_token']) == 32, f'sent: {f}')
    ok(p.is_visible('#rvwOk') and not p.is_visible('#rvwF'), 'thank you'); p.screenshot(path=f'{OUT}/thanks.png'); p.click('#rvwAgain'); ok(p.is_visible('#rvwF') and p.input_value('#rvwTx') == '', 'write another one'); ok(not errs, f'no errors {errs}'); c.close()
    c, p, sent, errs = site(br, 'en/reviews/', EMPTY, {'ok': False, 'error': 'limit'}); ok('Be the first' in p.inner_text('#rvwL') and not p.is_visible('#rvwS') and not p.is_visible('#rvwT'), 'no reviews yet: an invitation, no zero rating')
    p.click('.rvw-pick label:nth-child(5)'); p.click('.rvw-kinds label:nth-child(1)'); p.fill('#rvwNm', 'Example Parent'); p.fill('#rvwTx', 'A good school for my son.'); p.click('#rvwB'); p.wait_for_timeout(300); ok('tomorrow' in p.inner_text('#rvwM') and p.input_value('#rvwTx') != '', 'the limit is explained, the text stays'); c.close()
    c, p, _, errs = site(br, 'reviews/', None); ok('júklenbedi' in p.inner_text('#rvwL') and p.is_visible('#rvwF') and not errs, 'no connection: said in words'); c.close()
    # ---- website: home page
    for name, pub, n in (('home', PUB, 3), ('home-empty', dict(PUB, n=2, items=IT[:2]), 0)):
        c, p, _, errs = site(br, '', pub); p.locator('#reviews-home').scroll_into_view_if_needed(); p.wait_for_timeout(900)
        ok(p.locator('#reviews-home .rvw-c').count() == n and p.is_visible('#reviews-home .rvw-go') and p.is_visible('.rvw-big') == (n > 0) and not errs, f'{name}: {n} reviews {errs}'); p.locator('#reviews-home').screenshot(path=f'{OUT}/{name}.png')
        ok(p.locator('#google-review').count() == 0, 'the Google card is gone'); c.close()
    # chosen in the portal (sql/213): they come first, also before three are published; the rating counts every review
    for name, pub, n, big in (('home-chosen', dict(PUB, home=[IT[3], IT[0]]), 2, True), ('home-one', dict(PUB, n=1, items=IT[:1], home=IT[:1]), 1, False), ('home-none-chosen', dict(PUB, home=[]), 3, True)):
        for w, sch in ((1280, 'light'), (360, 'dark')):
            c, p, _, errs = site(br, '', pub, width=w, scheme=sch); p.locator('#reviews-home').scroll_into_view_if_needed(); p.wait_for_timeout(900)
            who = p.locator('#reviews-home .rvw-n b').all_inner_texts(); ok(len(who) == n and p.is_visible('#reviews-home .rvw-big') == big and p.is_visible('.rvw-pk') == bool(pub['home']) and not wide(p) and not errs, f'{name} {w} px: {who} {errs}')
            if name == 'home-chosen': ok(who[0] == 'Marat' and p.inner_text('#reviews-home .rvw-big') == '4,3' and '4 pikir' in p.inner_text('.rvw-sum'), 'in the order chosen; the rating is of all four')
            p.locator('#reviews-home').screenshot(path=f'{OUT}/{name}-{w}.png'); c.close()
    for lg in ('', 'en/', 'uz/', 'ru/'):
        for w, s in ((360, 'light'), (768, 'dark'), (1280, 'dark')):
            c, p, _, errs = site(br, lg + 'reviews/', width=w, scheme=s); ok(not wide(p) and not errs, f'website {lg or "kaa/"} {w} px {errs}')
            if w == 360 or lg == '': p.screenshot(path=f'{OUT}/page-{lg.strip("/") or "kaa"}-{w}.png', full_page=True)
            c.close()
    c, p, _, _ = site(br, '', width=360); p.locator('#reviews-home').scroll_into_view_if_needed(); p.wait_for_timeout(900); ok(not wide(p), 'home page 360 px'); p.locator('#reviews-home').screenshot(path=f'{OUT}/home-360.png'); c.close()
    # ---- portal
    c, p, errs = portal(br); ok(p.locator('.rvp-c').count() == 2 and p.inner_text('[data-tab=new] b') == '2', 'portal: two are waiting'); ok(p.locator('#nav a[href="reviews.html"]').count() > 0, 'in the menu'); p.wait_for_timeout(500); p.screenshot(path=f'{OUT}/portal.png')
    ok(p.locator('a[href="reviews.html"] .mn').first.text_content() == '2', 'the number in the menu')
    p.click('.rvp-c[data-id="7"] [data-do=show]'); p.wait_for_timeout(200); ok(p.inner_text('[data-tab=shown] b') == '3' and p.locator('.rvp-c').count() == 1, 'published')
    p.click('.rvp-c[data-id="6"] [data-do=hide]'); p.click('dialog [type=submit]'); p.wait_for_timeout(150); ok('Sebebin' in p.inner_text('#toasts') and p.locator('dialog').count() == 1, 'a reason is needed'); p.screenshot(path=f'{OUT}/portal-why.png')
    p.click('dialog [data-x]'); p.click('.rvp-c[data-id="6"] [data-do=reply]'); p.fill('#dR', 'Raxmet!\n<b>x</b>'); p.click('dialog [type=submit]'); p.wait_for_timeout(200); ok('<b>x</b>' in p.inner_text('.rvp-r') and p.evaluate("__RV.sent.at(-1)[0]") == 'reply', 'reply, as plain text')
    p.click('.rvp-c[data-id="6"] [data-do=hide]'); p.click('dialog label:has([value=twice])'); p.click('dialog [type=submit]'); p.wait_for_timeout(200); ok(p.inner_text('[data-tab=hidden] b') == '1' and 'QR' in p.inner_text('#vL'), 'not published; the empty list says what to do')
    p.click('[data-tab=hidden]'); ok('Qaytalanǵan' in p.inner_text('.rvp-by') and p.locator('[data-do=del]').count() == 1, 'reason and who decided'); p.click('[data-do=del]'); p.click('dialog [type=submit]'); p.wait_for_timeout(200); ok(p.inner_text('[data-tab=hidden] b') == '0', 'deleted'); p.click('[data-tab=shown]'); ok(p.locator('[data-do=del]').count() == 0, 'a published review has no delete button')
    pp = c.new_page(); pp.goto(SITE + 'robots.txt'); pp.set_content(p.evaluate('posterHtml()')); pp.wait_for_timeout(300); pp.pdf(path=f'{OUT}/poster.pdf', prefer_css_page_size=True, print_background=True); pp.set_viewport_size({'width': 794, 'height': 1123}); pp.screenshot(path=f'{OUT}/poster.png'); ok(open(f'{OUT}/poster.pdf', 'rb').read().count(b'/Type /Page\n') == 1, 'poster: one A4 page'); ok(not errs, f'no errors {errs}'); c.close()
    c, p, errs = portal(br, allshown=True); H = lambda i: f'.rvp-c[data-id="{i}"] [data-do=home]'   # the home page button (sql/213)
    ok(p.locator('[data-do=home]').count() == 4 and 'eń jańa 3' in p.inner_text('.rvp-few'), 'home page button on every published review')
    for i in (4, 7, 6): p.click(H(i)); p.wait_for_timeout(150)
    ok(p.locator('.rvp-hm').count() == 3 and '3 / 3' in p.inner_text('.rvp-few') and p.evaluate('document.activeElement.dataset.do') == 'home', 'three chosen, the mark and the number are shown'); p.screenshot(path=f'{OUT}/portal-home.png')
    p.click(H(5)); p.wait_for_timeout(150); ok('3 pikir bar' in p.inner_text('#toasts') and p.locator('.rvp-hm').count() == 3, 'a fourth is refused in words')
    p.click(H(7)); p.wait_for_timeout(150); ok(p.locator('.rvp-hm').count() == 2 and 'shıǵarıw' in p.inner_text(H(7)) and not errs, f'taken off again {errs}'); c.close()
    c, p, errs = portal(br); ok(p.locator('[data-do=home]').count() == 0, 'no home page button on a waiting review'); c.close()
    c, p, errs = portal(br, allshown=True, old=True); ok(p.locator('[data-do=home]').count() == 0 and p.locator('.rvp-c').count() == 4 and not errs, 'sql/213 not run yet: no button, everything else works'); c.close()
    c, p, _ = portal(br, seed=False); ok('QR' in p.inner_text('#vL') and p.inner_text('.rvp-t-avg b') == '–', 'portal: nothing yet'); c.close()
    c, p, _ = portal(br, fail=True); ok('sql/204' in p.inner_text('#view'), 'portal: database file not run yet'); c.close()
    for role in ('teacher', 'student'): c, p, _ = portal(br, role=role); p.wait_for_timeout(300); ok('reviews.html' not in p.url, f'a {role} is sent away'); c.close()
    for lang in ('kaa', 'en', 'uz', 'ru'):
        c, p, errs = portal(br, allshown=True, lang=lang, width=360, scheme='dark' if lang == 'ru' else 'light'); ok(not wide(p) and 'rvp_' not in p.inner_text('body') and not errs, f'portal {lang} 360 px {errs}'); p.screenshot(path=f'{OUT}/portal-{lang}-360.png', full_page=True); c.close()
    br.close()
print('\nProblems:', problems or 'none'); sys.exit(bool(problems))
