"""News and announcements of the website, the portal page (sitenews.html, sql/207), with invented people.
Usage: python3 portal/tests/ui/check_sitenews.py [output folder]    CLEAN=1: pictures for showing"""
import base64, http.server, io, json, os, sys, threading
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-sitenews'; os.makedirs(OUT, exist_ok=True)
FAKE = open(os.path.join(HERE, 'fake-supabase.js'), encoding='utf-8').read(); problems = []; CLEAN = bool(os.environ.get('CLEAN'))
def ok(c, what):
    print(('PASS  ' if c else 'FAIL  ') + what); c or problems.append(what)
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
SITE = f'http://127.0.0.1:{srv.server_address[1]}/'; R2 = 'https://pub-9aa19e01d0fe440eb38a5a0065748028.r2.dev/'
def shot(name):   # photos of the repository stand in for uploaded ones
    return open(os.path.join(ROOT, 'photos', name), 'rb').read()
_ev = sorted(f for f in os.listdir(os.path.join(ROOT, 'photos/gallery/events')) if f.endswith('.jpg') and not f.endswith('-t.jpg'))
def pic(k): return dict(u=f'{R2}site/{k}.jpg', t=f'{R2}site/{k}-t.jpg', y=50)
def T(kaa, en='', uz='', ru=''): return dict(kaa=kaa, en=en, uz=uz, ru=ru)
LONG = T('Mektebimizde Jańa jıl keshesi bolıp ótti. Oqıwshılar qosıq, oyın hám kishi saxnalıq kórinisler tayarladı.\n\nKesheniń sońında hámmege sıylıqlar berildi.', 'Our school held a New Year’s party. Students prepared songs, dances and short scenes.\n\nAt the end everybody received a present.', 'Maktabimizda Yangi yil kechasi bo‘lib o‘tdi. O‘quvchilar qo‘shiq, raqs va kichik sahna ko‘rinishlari tayyorladi.\n\nKecha oxirida hammaga sovg‘alar berildi.')
def item(i, kind, status, data, author='Úlgi Jazıwshı', **k): return dict(dict(id=i, kind=kind, status=status, data=data, slug=None, rev=2, note='', author=author, mine=False, updated_at='2026-12-26T05:10:00Z', published_at=None, log=[dict(id=1, at='2026-12-26T05:10:00Z', by=author, action='save', data=data)]), **k)
def news(title, text=LONG, date='2026-12-26', tag='event', photos=('a', 'b'), **k): return dict(dict(title=title, text=text, date=date, tag=tag, photos=[pic(p) for p in photos], link='', video=''), **k)
def notice(title, look, s, e, text=T('Qısqa túsindirme.'), bar=True): return dict(title=title, text=text, look=look, starts=s, ends=e, bar=bar, link='')
SEED = [item(9, 'notice', 'draft', notice(T('Ata-analar jıynalısı', 'Parents’ meeting'), 'event', '2027-01-15 08:00', '2027-01-16 18:00')),
        item(8, 'notice', 'shown', notice(T('28-dekabr kúni sabaqlar 9:00 de baslanadı', 'On 28 December lessons start at 9:00', '28-dekabr kuni darslar 9:00 da boshlanadi', '28 декабря уроки начнутся в 9:00'), 'urgent', '2026-12-26 08:00', '2026-12-28 12:00'), author='Admin Úlgi', published_at='2026-12-26T03:00:00Z'),
        item(7, 'news', 'waiting', news(T('Jas shaxmatshılar turniri juwmaqlandı', '', 'Yosh shaxmatchilar turniri yakunlandi'), T('Mektep shaxmat klubında úsh kúnlik turnir ótti. Oǵan 24 oqıwshı qatnastı.', '', 'Maktab shaxmat klubida uch kunlik turnir o‘tdi. Unda 24 o‘quvchi qatnashdi.'), '2026-12-25', 'result', ('c',))),
        item(6, 'news', 'returned', news(T('Kitapxanaǵa jańa kitaplar keldi'), T('Kitapxanaǵa jańa kitaplar keldi.'), '2026-12-24', 'announce', ()), note='Neshe kitap kelgenin jazıń.'),
        item(5, 'news', 'shown', news(T('Mektebimizde Jańa jıl keshesi bolıp ótti', 'New Year’s party at our school', 'Maktabimizda Yangi yil kechasi bo‘lib o‘tdi')), author='Admin Úlgi', slug='2026-12-26-new-years-party-at-our-school-5', published_at='2026-12-26T06:00:00Z'),
        item(4, 'news', 'shown', news(T('Robototexnika dógeregi jumısın basladı', 'The robotics club has started', 'Robototexnika to‘garagi ish boshladi', 'Начал работу кружок робототехники'), T('Dógerek hár sárshembi kúni.', 'Every Wednesday.', 'Har chorshanba.', 'Каждую среду.'), '2026-12-22', 'project', ('d',)), slug='2026-12-22-the-robotics-club-4', published_at='2026-12-22T06:00:00Z')]
if not CLEAN: SEED[3]['data']['text']['kaa'] += '<img src=x onerror=window.HACK=1>'; SEED[4]['author'] = '<b>Admin</b>'
# a small copy of sn_desk of sql/207 (its rules are tested in tests/rls/207-site-news.sql)
RPC = r"""(function(){const D=window.__SN={sent:[],l:window.__SEED,n:20,w:['w1']},ADM=window.__ROLE==='admin',PE=[{id:'a1',name:'Admin Úlgi',admin:true},{id:'w1',name:'Úlgi Jazıwshı',admin:false},{id:'w2',name:'Úlgi Muǵallim',admin:false}];
const now='2026-12-26T06:30:00Z',lg=(d)=>['kaa','en','uz','ru'].filter(k=>d.title[k]&&d.text[k]);
const line=x=>({id:x.id,kind:x.kind,status:x.status,title:x.data.title,langs:lg(x.data),date:x.data.date,tag:x.data.tag,photo:(x.data.photos||[])[0]||null,look:x.data.look,starts:x.data.starts,ends:x.data.ends,slug:x.slug,rev:x.rev,note:x.note,author:x.author,mine:x.mine,updated_at:x.updated_at,published_at:x.published_at});
window.__RPCFN={menu_counts:()=>({sitenews:ADM?D.l.filter(x=>x.status==='waiting').length:0,snw:1}),sn_desk:({p_action:a,p_req:q})=>{q=JSON.parse(JSON.stringify(q||{}));D.sent.push([a,q]);
if(window.__FAIL==='setup')return{__error:{code:'PGRST202',message:'Could not find the function public.sn_desk'}};if(window.__FAIL)return{ok:false,error:window.__FAIL};
let x=q.id&&D.l.find(o=>o.id===+q.id);if(q.id&&!x)return{ok:false,error:'found'};if(x&&!['get'].includes(a)&&q.rev!==x.rev)return{ok:false,error:'changed'};
if(a==='get')return{ok:true,item:JSON.parse(JSON.stringify({...x,author_name:x.author})),log:x.log};
if(/^(people|writer_)/.test(a)){if(a==='writer_add')D.w.push(q.profile);if(a==='writer_del')D.w=D.w.filter(i=>i!==q.profile);return{ok:true,people:PE.map(p=>({...p,writer:D.w.includes(p.id)}))}}
if(a==='save'){if(!x){x={id:++D.n,kind:q.kind,status:'draft',rev:1,note:'',author:'Men',mine:true,slug:null,published_at:null,log:[]};D.l.unshift(x)}x.data=q.data;x.rev++;x.updated_at=now;if(q.then==='send')x.status='waiting';if(q.then==='publish'){x.status='shown';x.published_at=now;if(x.kind==='news')x.slug=x.slug||q.data.date+'-new-post-'+x.id}x.log=[{id:x.log.length+1,at:now,by:'Men',action:q.then==='publish'?'publish':q.then==='send'?'send':'save',data:q.data}].concat(x.log)}
if(a==='return'){x.status='returned';x.note=q.note;x.rev++}if(a==='hide'){x.status='hidden';x.rev++}if(a==='back'){x.status='draft';x.rev++}if(a==='delete')D.l=D.l.filter(o=>o!==x);
return{ok:true,admin:ADM,id:x&&x.id,items:D.l.map(line)}}}})();"""
def portal(br, h='', lang='kaa', role='admin', width=1280, seed=SEED, fail=None, scheme='light', build=True, dpr=1):
    ctx = br.new_context(viewport={'width': width, 'height': 860}, color_scheme=scheme, service_workers='block', device_scale_factor=dpr, timezone_id='America/New_York'); errs = []; calls = []
    if CLEAN: ctx.add_init_script("Object.defineProperty(window,'KQSNOW',{value:null})")
    names = {'a': 'autumn-costumes.jpg', 'b': 'campus-entrance-hall.jpg', 'c': 'hakim-cup-ceremony.jpg', 'd': 'campus-front.jpg'}
    def r2(r):
        k = r.request.url.split('/')[-1].split('.')[0].replace('-t', ''); r.fulfill(body=shot('gallery/events/' + names.get(k, _ev[4])), content_type='image/jpeg')
    def fn(r):
        if r.request.method == 'OPTIONS': return r.fulfill(status=200, headers={'access-control-allow-origin': '*', 'access-control-allow-headers': '*'})
        b = r.request.post_data_json; calls.append(b); H = {'access-control-allow-origin': '*'}
        if b['action'] == 'build_site': return r.fulfill(json={'ok': True}, headers=H) if build else r.fulfill(status=503, json={'ok': False, 'code': 'no_token'}, headers=H)
        if b['action'] == 'sign-upload': return r.fulfill(json=dict(id=len(calls), upload_url=SITE + 'put', headers={}, public_url='x'), headers=H)
        if b['action'] == 'confirm': return r.fulfill(json=dict(id=b['id'], public_url=f'{R2}site/new{b["id"]}.jpg'), headers=H)
        r.abort()
    ctx.route('**/functions/v1/**', fn); ctx.route('**/put', lambda r: r.fulfill(status=200, body='')); ctx.route(R2 + '**', r2); ctx.route('https://translate.google.com/**', lambda r: r.fulfill(body='ok'))
    ctx.route('**/supabase-js*', lambda r: r.fulfill(body=FAKE, content_type='text/javascript'))
    ctx.add_init_script(f"window.__ROLE={json.dumps(role)};window.__SEED={json.dumps(seed)};window.__FAIL={json.dumps(fail)};window.__DATA={{}};localStorage.setItem('portal-lang',{json.dumps(lang)});"); ctx.add_init_script(RPC)
    p = ctx.new_page(); p.set_default_timeout(5000); p.clock.set_fixed_time('2026-12-26T06:30:00Z'); p.on('pageerror', lambda e: errs.append(str(e))); p.goto(SITE + 'portal/sitenews.html' + h); p.wait_for_timeout(600); return ctx, p, errs, calls
wide = lambda p: p.evaluate('document.documentElement.scrollWidth > innerWidth')
sent = lambda p, a: [q for n, q in p.evaluate('__SN.sent') if n == a]

with sync_playwright() as pw:
    br = pw.chromium.launch(**({'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}))
    # ---- the list
    c, p, errs, _ = portal(br)
    ok(p.locator('.snw-row').count() == 4 and p.locator('.snw-wait a').count() == 1 and 'shaxmatshılar' in p.inner_text('.snw-wait'), 'administrator: four news, one waits')
    ok(p.locator('#nav a[href="sitenews.html"]').count() > 0, 'in the menu'); ok(CLEAN or not p.evaluate('window.HACK'), 'texts are plain text'); p.screenshot(path=f'{OUT}/list.png')
    p.fill('#q', 'robot'); ok(p.locator('.snw-row').count() == 1, 'search'); p.fill('#q', ''); p.click('[data-f=work]'); ok(p.locator('.snw-row').count() == 2, 'filter'); p.click('[data-tab=notice]'); ok(p.locator('.snw-row').count() == 2 and '28 dekabr 2026, 12:00 ge shekem' in p.inner_text('.snw-list'), 'announcements: ' + p.inner_text('.snw-row >> nth=1').replace('\n', ' | ')); p.screenshot(path=f'{OUT}/list-notices.png')
    # ---- people
    p.click('#bPeople'); p.wait_for_selector('#dAdd'); ok(p.locator('.snw-ppl li').count() == 1, 'one writer'); p.select_option('#dAdd', 'w2'); p.wait_for_timeout(100); ok(p.locator('.snw-ppl li').count() == 2, 'a writer is added'); p.screenshot(path=f'{OUT}/people.png'); p.click('[data-off=w2]'); p.wait_for_timeout(100); ok(p.locator('.snw-ppl li').count() == 1, 'and removed'); p.click('[data-x]'); ok(not errs, f'no errors {errs}'); c.close()
    # ---- write news
    c, p, errs, calls = portal(br, '#new-news')
    p.click('#bGo'); p.wait_for_timeout(100); ok(not sent(p, 'save') and p.evaluate("document.activeElement.id") == 'wT', 'a title is needed')
    p.fill('#wT', 'Fizika háptesi baslandı'); p.fill('#wB', 'Mektebimizde fizika háptesi baslandı.\n- tájiriybeler\n- viktorina <i>x</i>'); ok('Fizika háptesi' in p.inner_text('#pv h3'), 'the preview follows')
    p.click('.snw-langs [data-l=en]'); ok(p.input_value('#wT') == '' and 'bos' in p.inner_text('#words') and p.locator('.snw-pv-n').count() == 1, 'English is empty: a hint and the Karakalpak preview'); p.fill('#wT', 'Physics week has begun'); p.fill('#wB', 'Physics week has begun at our school.')
    ok('Read more' in p.inner_text('#pv') and p.locator('.snw-langs .ok').count() == 2, 'preview in English, two languages ready'); p.click('.snw-langs [data-l=ru]')
    with p.expect_popup() as pop: p.click('#bTr')
    ok('tl=ru' in pop.value.url and 'sl=auto' in pop.value.url, 'Google Translate opens'); pop.value.close()
    bad = os.path.join(OUT, 'bad.jpg'); open(bad, 'wb').write(b'no picture')
    f1 = os.path.join(ROOT, 'photos/gallery/events', _ev[0]); p.set_input_files('#picIn', [f1, os.path.join(ROOT, 'photos/gallery/events', _ev[1]), bad]); p.wait_for_function("document.querySelectorAll('.snw-ph li').length===2 && document.getElementById('phS').hidden", timeout=15000)
    up = [b for b in calls if b['action'] == 'sign-upload']; ok(len(up) == 4 and all(b['purpose'] == 'site' and b['visibility'] == 'public' and b['mime'] == 'image/jpeg' for b in up) and up[1]['size'] < up[0]['size'], 'two photos, two sizes each; a broken one is skipped')
    first = p.get_attribute('.snw-ph img', 'src'); p.click('.snw-ph li:nth-child(2) [data-p=first]'); ok(p.get_attribute('.snw-ph li:nth-child(2) img', 'src') == first, 'another main photo'); p.locator('#fY').fill('20'); ok('20%' in p.get_attribute('.snw-w-ph img', 'style'), 'which part of the photo')
    p.click('.snw-kinds label:nth-child(3)'); p.fill('#fVid', 'nonsense'); p.click('#bGo'); p.wait_for_timeout(100); ok(p.evaluate("document.activeElement.id") == 'fVid', 'a wrong video link'); p.fill('#fVid', 'https://www.youtube.com/watch?v=abcdefghijk'); p.fill('#fLink', 'https://kegeyliqm.uz/en/admission/'); p.click('[data-pv=page]'); ok(p.locator('.snw-w-page p').count() >= 3 and p.locator('.snw-w-gal img').count() == 2 and p.locator('.snw-w-vid').count() == 1, 'preview of the page')
    p.wait_for_timeout(500); p.evaluate("E.dirty=false"); p.reload(); p.wait_for_timeout(600); ok(p.input_value('#wT').startswith('Fizika') and p.locator('.snw-ph li').count() == 2, 'unsaved text comes back after the page was closed')
    p.click('#bGo'); p.wait_for_selector('.snw-chk'); ok('russha' in p.inner_text('.snw-chk') and 'Súwretler: 2' in p.inner_text('.snw-chk'), 'what is still missing: ' + p.inner_text('.snw-chk').replace('\n', ' ')); p.screenshot(path=f'{OUT}/check.png'); p.click('.snw-dlg [type=submit]'); p.wait_for_selector('.snw-yes')
    s = sent(p, 'save'); ok(len(s) == 1 and s[0]['then'] == 'publish' and s[0]['kind'] == 'news' and s[0]['data']['link'] == 'admission/' and s[0]['data']['video'] == 'abcdefghijk' and s[0]['data']['tag'] == 'project' and s[0]['data']['date'] == '2026-12-26', f'published: {s[0]["data"]["tag"] if s else s}')
    ok(any(b['action'] == 'build_site' for b in calls) and '5 minutta' in p.inner_text('.snw-dlg'), 'the website build is started'); p.screenshot(path=f'{OUT}/published.png'); p.click('.snw-dlg [type=submit]'); ok(p.locator('.snw-row').count() == 5 and p.evaluate("Object.keys(localStorage).filter(k=>k.startsWith('snw-')).length") == 0, 'back in the list'); ok(not errs, f'no errors {errs}'); c.close()
    c, p, errs, calls = portal(br, '#i5', build=False); ok(p.locator('#bHide').count() == 1 and p.locator('#bDel').count() == 0 and 'New' not in p.inner_text('h1'), 'a published one: change or take off, no deleting'); p.fill('#wT', 'Jańa jıl keshesi: dúzetilgen'); p.click('#bGo'); p.wait_for_selector('.snw-chk'); p.click('.snw-dlg [type=submit]'); p.wait_for_selector('.snw-yes'); ok('00:05' in p.inner_text('.snw-dlg'), 'without the key the nightly build is named'); c.close()
    c, p, errs, calls = portal(br, '#i5'); p.fill('#wT', 'Basqa'); p.click('.snw-backl'); p.wait_for_selector('dialog.ask'); p.click('dialog.ask [value="0"]'); ok(p.locator('#wT').count() == 1, 'leaving is asked'); p.click('.snw-backl'); p.click('dialog.ask [value="1"]'); p.wait_for_timeout(100); ok(p.locator('.snw-row').count() == 4 and not sent(p, 'save'), 'left without saving')
    p.goto(SITE + 'portal/sitenews.html#i5'); p.wait_for_timeout(300); p.click('#bHist'); ok(p.locator('.snw-hist li').count() == 1, 'history'); p.click('[data-x]'); p.click('#bHide'); p.click('dialog.ask [value="1"]'); p.wait_for_timeout(200); ok('Sayttan alınǵan' in p.inner_text('.snw-list'), 'taken off the website'); ok(not errs, f'no errors {errs}'); c.close()
    # ---- a waiting one
    c, p, errs, _ = portal(br, '#i7'); p.wait_for_timeout(300); p.screenshot(path=f'{OUT}/waiting.png'); p.click('#bRet'); p.click('.snw-dlg [type=submit]'); ok(not sent(p, 'return'), 'a reason is needed'); p.fill('#dN', 'Jeńimpazlardıń atın qosıń'); p.click('.snw-dlg [type=submit]'); p.wait_for_timeout(200); ok(sent(p, 'return')[0]['note'].startswith('Jeńim') and p.locator('.snw-wait').count() == 0, 'returned with a reason'); c.close()
    # ---- an announcement
    c, p, errs, calls = portal(br, '#new-notice'); ok(p.input_value('#fFrom') == '2026-12-26T11:30', 'school time, not the time of the device: ' + p.input_value('#fFrom'))
    p.click('.snw-kinds label:nth-child(4)'); p.fill('#wT', 'Erteń sabaqlar 9:00 de baslanadı'); p.fill('#wB', 'Suwıq hawa rayı sebepli.'); p.click('[data-q=tomorrow]'); ok(p.input_value('#fTo') == '2026-12-27T23:59' and p.input_value('#fFrom') == '2026-12-27T00:00', 'all day tomorrow'); ok(p.locator('.snw-w-bar').count() == 1, 'the line at the top'); p.screenshot(path=f'{OUT}/notice.png')
    p.fill('#fTo', '2026-12-20T10:00'); p.click('#bGo'); p.wait_for_timeout(100); ok(p.evaluate("document.activeElement.id") == 'fTo', 'the end before the beginning'); p.click('[data-q=today]'); p.click('#bGo'); p.wait_for_selector('.snw-chk'); p.click('.snw-dlg [type=submit]'); p.wait_for_selector('.snw-yes'); s = sent(p, 'save')[0]
    ok(s['data']['look'] == 'urgent' and s['data']['ends'] == '2026-12-26 23:59' and s['data']['bar'] is True and 'házir' in p.inner_text('.snw-dlg'), 'on the website at once'); ok(not errs, f'no errors {errs}'); c.close()
    # ---- a writer
    c, p, errs, _ = portal(br, role='teacher'); ok(p.locator('.snw-wait').count() == 0 and p.locator('#bPeople').count() == 0, 'a writer: no approvals, no list of writers')
    p.goto(SITE + 'portal/sitenews.html#i6'); p.wait_for_timeout(300); ok('Neshe kitap' in p.inner_text('.snw-say'), 'the reason is shown'); p.fill('#wB', 'Kitapxanaǵa 120 jańa kitap keldi.'); p.click('#bGo'); p.wait_for_selector('.snw-chk'); p.click('.snw-dlg [type=submit]'); p.wait_for_timeout(200); ok(sent(p, 'save')[0]['then'] == 'send', 'sent for approval')
    p.goto(SITE + 'portal/sitenews.html#i6'); p.wait_for_timeout(300); ok(p.locator('#bGo').count() == 0 and p.is_disabled('#wT') and p.locator('#bBack').count() == 1, 'waiting: locked, can be taken back'); p.click('#bBack'); p.wait_for_timeout(300); ok(p.is_enabled('#wT'), 'taken back'); p.click('#bSave'); p.wait_for_timeout(300); ok(sent(p, 'save')[-1]['then'] == 'draft', 'a draft is saved')
    p.reload(); p.wait_for_timeout(500); ok(p.locator('a[href="sitenews.html"]').count() > 0, 'the menu of a writer has the page'); ok(not errs, f'no errors {errs}'); c.close()
    for f, w in (('rights', 'administratorlar'), ('setup', 'sql/207')):
        c, p, errs, _ = portal(br, fail=f, role='teacher'); ok(w in p.inner_text('#view'), f'message: {f}'); c.close()
    # ---- languages, phone, dark
    for l in ('en', 'uz', 'ru'):
        c, p, errs, _ = portal(br, '#new-news', lang=l, width=390); ok(not wide(p) and 'snw_' not in p.inner_text('body') and not errs, f'{l}: phone, all labels'); c.close()
    c, p, errs, _ = portal(br, width=390, dpr=2); ok(not wide(p), 'phone: list'); p.screenshot(path=f'{OUT}/phone-list.png'); p.goto(SITE + 'portal/sitenews.html#i5'); p.wait_for_timeout(400); ok(not wide(p), 'phone: editor'); p.screenshot(path=f'{OUT}/phone-edit.png'); p.click('#bSee'); ok(p.is_visible('#pv') and not p.is_visible('#form'), 'phone: preview'); p.screenshot(path=f'{OUT}/phone-preview.png'); c.close()
    small = "[...document.querySelectorAll('main button,main a,main input,.snw-foot button')].filter(e=>e.offsetParent&&e.getBoundingClientRect().height<30&&!e.closest('label')&&!e.closest('p')).map(e=>e.outerHTML.slice(0,80))"
    c, p, errs, _ = portal(br, '#i5', scheme='dark'); p.screenshot(path=f'{OUT}/dark.png'); ok(p.evaluate(small) == [], f'buttons are large enough {p.evaluate(small)}'); c.close()
    c, p, errs, _ = portal(br, '#i5'); p.click('[data-pv=page]'); p.wait_for_timeout(300); p.screenshot(path=f'{OUT}/edit.png', full_page=True); c.close()
    br.close()
srv.shutdown(); print('\nALL PASS' if not problems else f'\n{len(problems)} PROBLEMS: ' + '; '.join(problems)); sys.exit(bool(problems))
