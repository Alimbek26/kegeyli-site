"""Olympiad results (portal/olympiads.html, sql/206) in headless Chrome with a pretend database and invented people.
Usage: python3 portal/tests/ui/check_olympiads.py [output folder]
Needs: pip install pillow qrcode; npm i jsqr@1.4.0 pdfjs-dist@4.10.38 in /tmp/pdflib (or KQ_NM=<node_modules>). CLEAN=1: more examples, for showing."""
import http.server, io, json, os, re, sys, threading
import qrcode
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..')); NM = os.environ.get('KQ_NM', '/tmp/pdflib/node_modules/')
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-olympiads'; os.makedirs(OUT, exist_ok=True)
FAKE = open(os.path.join(HERE, 'fake-supabase.js'), encoding='utf-8').read(); problems = []; CLEAN = bool(os.environ.get('CLEAN'))
def ok(c, what):
    print(('PASS  ' if c else 'FAIL  ') + what); c or problems.append(what)

def diploma(w=1400, h=1000):   # an invented diploma, clearly a sample: number and QR code in the lower corners
    im = Image.new('RGB', (w, h), '#fdfaf0'); d = ImageDraw.Draw(im); d.rectangle((30, 30, w-30, h-30), outline='#b98d3c', width=8); d.rectangle((52, 52, w-52, h-52), outline='#1c5a6b', width=3)
    try: F = lambda s, b='': ImageFont.truetype(f'/usr/share/fonts/truetype/dejavu/DejaVuSerif{b}.ttf', s)
    except OSError: F = lambda s, b='': None
    for y, t, s, c in ((130, 'NAMUNA / SAMPLE', 30, '#a3202c'), (220, 'DIPLOM', 92, '#1c5a6b'), (380, 'Testova Aygúl', 58, '#22333b'), (490, 'Sınaq olimpiadası, matematika', 34, '#22333b'), (560, 'II orın', 46, '#a3202c')):
        try: d.text((w / 2, y), t, fill=c, font=F(s, '-Bold' if s > 40 else ''), anchor='mt')
        except OSError: d.text((w / 2, y), t, fill=c, font_size=s, anchor='mt')
    d.text((110, h - 130), 'No 000123456', fill='#22333b', font_size=34); q = qrcode.make('https://example.org/check/000123456', box_size=6, border=1).convert('RGB'); im.paste(q, (w - q.width - 100, h - q.height - 90)); return im
def jpg(im): b = io.BytesIO(); im.save(b, 'JPEG', quality=88); return b.getvalue()
PIC = jpg(diploma()); b_ = io.BytesIO(); diploma().save(b_, 'PDF', resolution=120); PDF = b_.getvalue(); PUT = []; CALLS = []

W = lambda k, e, u, r: dict(kaa=k, en=e, uz=u, ru=r)
A1, T1 = '00000000-0000-0000-0000-0000000000a1', '00000000-0000-0000-0000-0000000000c1'
def res(i, **k):
    return {**dict(id=i, year='2026/2027', held_on=None, stage='region', award='p2', subject='math', name=W('Sınaq olimpiadası', 'Test Olympiad', 'Sinov olimpiadasi', 'Пробная олимпиада'), score=None, extra={}, people=[], teacher_slug=None, teacher_other=None, news=None,
              show_names=True, published=True, waiting=False, created_at='2026-12-20T05:00:00Z', updated_at=f'2026-12-20T05:00:0{i}Z', deleted_at=None, by='Admin Mısal', sent_by=None, files=[], owner=A1), **k}
P = lambda n, ru, g, l='', s=None: dict(student=s, name=n, ru=ru, grade=g, letter=l)
F = lambda i, **k: {**dict(id=i, file_id=f'f{i}', on_site=False, boxes=[], turn=0, public_id=None, name='diplom.jpg', mime='image/jpeg', size=90000), **k}
ROWS = [res(1, held_on='2026-11-21', score='96.6', people=[P('Testova Aygúl', 'Тестова Айгуль', 10, 'B', 's1')], teacher_slug='ustazov-aman', files=[F(1, on_site=True, public_id='pub1', boxes=[[.05, .84, .28, .09], [.8, .72, .14, .19]])]),
        res(2, year='2025/2026', stage='republic', award='prize', subject='phys', name=W('Fizika turniri', 'Physics Tournament', 'Fizika turniri', 'Турнир по физике'), extra=W('Universitet grantı', 'A university grant', 'Universitet granti', 'Грант университета'), people=[P('Mısalov Erjan', 'Мысалов Ержан', 9), P('Sınaqova Malika', 'Сынакова Малика', 9)]),
        res(3, year=None, stage='district', award='final', subject=None, name=dict(kaa='Pán olimpiadası'), show_names=False),
        res(4, stage='district', award='p1', subject='bio', name=W('Biologiya olimpiadası', 'Biology Olympiad', 'Biologiya olimpiadasi', 'Олимпиада по биологии'), people=[P('Úlgieva Dana', 'Ульгиева Дана', 10, 'A', 's4')], waiting=True, published=False, sent_by='Muǵallimova Gúlnara', owner=T1, files=[F(4)]),
        res(5, award='p3', name=dict(kaa='Eski jazıw'), deleted_at='2026-12-21T05:00:00Z')]
DATA = {'students': [dict(id=a, full_name=b, current_class_id=c, status=st, left_reason=l, profile_id=None) for a, b, c, st, l in (('s1', 'Testova Aygúl Marat qızı', 1, 'studying', None), ('s2', 'Mısalov Erjan', 2, 'studying', None),
          ('s3', 'Pitkeriwshiev Timur', None, 'graduated', '11A klass, 2025-jılı pitkergen; házir: oqıwda'), ('s4', 'Úlgieva Dana', 3, 'studying', None))],
        'classes': [dict(id=1, name='10-B', grade=10, letter='B', year_id='y'), dict(id=2, name='9-A', grade=9, letter='A', year_id='y'), dict(id=3, name='10-A', grade=10, letter='A', year_id='y')],
        'teachers': [dict(slug='ustazov-aman', full_name='Ustazov Aman', name_cyr='Устазов Аман'), dict(slug='misalqasinova-gul', full_name='Mısalqasınova Gúl', name_cyr='Мысалқасынова Гул')], 'notifications': []}
RPC = r"""(function(){const D=window.__OL={l:window.__SEED,sent:[],n:100},ADM=window.__ROLE==='admin',ME=ADM?'%s':'%s',err=(m)=>({__error:{message:m}}),cp=(x)=>JSON.parse(JSON.stringify(x)),get=(i)=>D.l.find(r=>r.id===i),tick=()=>new Date(Date.UTC(2026,11,26,6,0,++D.n)).toISOString(),log=(n,a)=>{D.sent.push([n,cp(a)]);return window.__FAIL===n&&(window.__ONCE?(window.__FAIL=null,true):true)?err('Failed to fetch'):null};
window.__RPCFN={menu_counts:()=>({olympiads:D.l.filter(r=>r.waiting&&!r.deleted_at).length}),
ol_home:()=>window.__OFF?{__error:{code:'PGRST202',message:'Could not find the function public.ol_home'}}:cp(D.l.filter(r=>ADM||(r.owner===ME&&!r.deleted_at))),
ol_save:(a)=>{const e=log('ol_save',a);if(e)return e;const p=cp(a.p);let r=p.id&&get(p.id);if(r){if(r.updated_at!==p.seen)return err('ol: changed')}else{r={id:++D.n,files:[],owner:ME,deleted_at:null};D.l.push(r)}const id=r.id;delete p.seen;Object.assign(r,p,{id,score:p.score?String(p.score).replace(',','.'):null,updated_at:tick(),by:'Admin Mısal',waiting:!ADM,published:p.published&&ADM});return id},
ol_delete:(a)=>{const e=log('ol_delete',a);if(e)return e;const r=get(a.p_id);r.deleted_at=a.p_back?null:tick();r.updated_at=tick();return null},
ol_file:(a)=>{const e=log('ol_file',a);if(e)return e;const r=get(a.p_result);let f=r.files.find(x=>x.file_id===a.p_file);if(!f){f={id:++D.n,file_id:a.p_file,public_id:null,name:'diplom.jpg',mime:'image/jpeg',size:9};r.files.push(f)}Object.assign(f,{on_site:a.p_on_site&&ADM,boxes:a.p_boxes,turn:a.p_turn});return f.id},
ol_file_public:(a)=>{const e=log('ol_file_public',a);if(e)return e;const f=D.l.flatMap(r=>r.files).find(x=>x.id===a.p_id),o=f.public_id;f.public_id=a.p_public;return o&&o!==a.p_public?o:null},
ol_file_del:(a)=>{const e=log('ol_file_del',a);if(e)return e;for(const r of D.l){const i=r.files.findIndex(x=>x.id===a.p_id);if(i>=0){const[f]=r.files.splice(i,1);return[f.file_id,f.public_id].filter(Boolean)}}}}})();""" % (A1, T1)

class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start(); BASE = f'http://127.0.0.1:{srv.server_address[1]}/portal/'
def page(br, role='admin', lang='en', width=1280, dark=False, rows=ROWS, extra='', path='olympiads.html', height=900):
    ctx = br.new_context(viewport={'width': width, 'height': 760 if width < 500 else height}, color_scheme='dark' if dark else 'light', service_workers='block', has_touch=width < 500, is_mobile=width < 500, device_scale_factor=2 if width < 500 or CLEAN else 1); errs = []; PUT.clear(); CALLS.clear(); X = {'Access-Control-Allow-Origin': '*'}
    ctx.add_init_script(f"window.__ROLE={json.dumps(role)};window.__SEED={json.dumps(rows, ensure_ascii=False)};window.__DATA={json.dumps(DATA, ensure_ascii=False)};localStorage.setItem('portal-lang',{json.dumps(lang)});{extra}"); ctx.add_init_script(RPC)
    ctx.route(re.compile(r'https://(fonts|api\.open)'), lambda r: r.abort()); ctx.route(re.compile('npm/@supabase/'), lambda r: r.fulfill(body=FAKE, content_type='text/javascript'))
    ctx.route(re.compile('npm/jsqr'), lambda r: r.fulfill(path=NM + 'jsqr/dist/jsQR.js', content_type='text/javascript')); ctx.route(re.compile('npm/pdfjs-dist'), lambda r: r.fulfill(path=NM + 'pdfjs-dist/build/' + r.request.url.split('/')[-1], content_type='text/javascript', headers=X))
    def fn(r):
        b = json.loads(r.request.post_data or '{}'); CALLS.append(b); i = f'up{len(CALLS)}'
        r.fulfill(json={'sign-upload': {'id': i, 'upload_url': 'https://bucket.test/put/' + b.get('visibility', ''), 'headers': {}}, 'confirm': {'id': b.get('id'), 'status': 'ready'}, 'sign-download': {'url': 'https://bucket.test/f'}}.get(b.get('action'), {}), headers=X)
    ctx.route(re.compile('/functions/v1/files'), fn)
    def bucket(r):
        if r.request.method == 'PUT': PUT.append((r.request.url.split('/')[-1], r.request.post_data_buffer))
        r.fulfill(status=200, body=PIC if r.request.method == 'GET' else '', content_type='image/jpeg', headers={**X, 'Access-Control-Allow-Methods': '*', 'Access-Control-Allow-Headers': '*'})
    ctx.route('https://bucket.test/**', bucket)
    p = ctx.new_page(); p.on('pageerror', lambda e: errs.append(str(e))); p.goto(BASE + path); p.wait_for_timeout(700); return ctx, p, errs
wide = lambda p: p.evaluate('document.documentElement.scrollWidth > innerWidth') or p.evaluate("[...document.querySelectorAll('dialog[open] *')].some(e => { const s = getComputedStyle(e); return /auto|scroll/.test(s.overflowX) && e.scrollWidth > e.clientWidth + 1 })")
sent = lambda p, n: [a for k, a in p.evaluate('__OL.sent') if k == n]
shot = lambda p, n: p.screenshot(path=f'{OUT}/{n}.png')
def pick(p, sel): p.locator(sel).evaluate('e => e.click()')

def list_and_add(br):
    c, p, errs = page(br); shot(p, 'list')
    ok(p.locator('#olL li').count() == 4 and [x.strip() for x in p.locator('.ol-yr h2').all_inner_texts()] == ['2026/2027', '2025/2026', 'Year not specified'], 'list: by school year, unknown year last, deleted hidden')
    ok('Testova Aygúl (Grade 10-B)' in p.inner_text('#olL') and '96.6 points' in p.inner_text('#olL') and 'Picture on the website' in p.inner_text('#olL'), 'a line says who, the score and what is on the website')
    ok(p.locator('a[href="olympiads.html"] .mn').first.text_content() == '1', 'the number in the menu')
    p.fill('#olQ', 'erjan phys'); ok(p.locator('#olL li').count() == 1, 'search in names and subjects, any order'); p.fill('#olQ', 'мысалов'); ok(p.locator('#olL li').count() == 1, 'search in Russian letters'); p.fill('#olQ', 'zzz'); ok('Nothing found' in p.inner_text('#olL'), 'nothing found'); p.fill('#olQ', '')
    p.click('#olF [data-f=doc]'); ok(p.locator('#olL li').count() == 2, 'filter: no document'); p.click('#olF [data-f=all]')
    p.click('#olAdd'); p.click('#olOk'); ok(p.inner_text('#olSay') == 'Choose the result.' and not sent(p, 'ol_save'), 'an empty form is not saved')
    pick(p, '[name=award][value=gold]'); p.click('#olOk'); ok('Karakalpak' in p.inner_text('#olSay'), 'the name is needed')
    p.fill('#olN', 'Sınaq olimpiadası'); ok(p.input_value('[data-w="name.en"]') == 'Test Olympiad' and p.input_value('[data-w="name.ru"]') == 'Пробная олимпиада' and p.is_checked('[name=stage][value=region]'), 'a known olympiad fills in the other languages and the stage')
    p.fill('#olD', '2026-10-03'); ok(p.input_value('#olY') == '2026/2027' and p.is_disabled('#olY'), 'the date gives the school year')
    p.fill('#olP', 'aygul test'); ok(p.locator('#olPs li').count() == 2 and '10-B' in p.inner_text('#olPs'), 'student search without signs, any order'); shot(p, 'search'); p.keyboard.press('Enter')
    ok(p.input_value('[data-p="0.name"]') == 'Testova Aygúl' and p.input_value('[data-p="0.ru"]') == 'Тестова Айгул' and p.input_value('[data-p="0.letter"]') == 'B', 'the student: surname first, class, a Russian spelling to check')
    p.fill('#olP', 'timur'); p.keyboard.press('Enter'); ok(p.input_value('[data-p="1.grade"]') == '', 'a graduate has no class this year'); p.fill('#olD', '2024-11-05'); ok(p.input_value('[data-p="1.grade"]') == '11' and p.input_value('[data-p="0.grade"]') == '8', 'the class follows the school year'); p.fill('#olD', '2026-10-03')
    p.click('[data-rm="1"]'); p.fill('#olP', 'Basqa Bala'); p.keyboard.press('Enter'); ok(p.input_value('[data-p="1.name"]') == 'Basqa Bala', 'a name written by hand'); p.click('[data-rm="1"]')
    p.select_option('#olT', 'misalqasinova-gul'); p.fill('#olSc', 'abc'); p.click('#olOk'); ok('number' in p.inner_text('#olSay'), 'the score must be a number'); p.fill('#olSc', '88,5'); p.fill('#olW', 'https://example.org/x'); p.click('#olOk'); ok('news article' in p.inner_text('#olSay'), 'the news address is checked'); p.fill('#olW', 'https://kegeyliqm.uz/en/news/2026-12-03-test-article/')
    pv = p.inner_text('#olPv'); ok(all(x in pv for x in ('Gold medal', 'Testova Aygúl (Grade 10-B), teacher Mısalqasınova Gúl', '3 October 2026. 88.5 points', 'Mathematics', 'Read the news')), 'preview in English')
    p.click('#olLt [data-i="3"]'); pv = p.inner_text('#olPv'); ok('Тестова Айгул (10 «Б» класс), учитель Мысалкасынова Гул' in pv and '3 октября 2026 года. 88,5 балла' in pv, 'preview in Russian'); p.click('#olLt [data-i="0"]'); ok('2026-jıl 3-oktyabr. 88,5 ball' in p.inner_text('#olPv'), 'preview in Karakalpak'); ok(p.is_visible('#olTw'), 'a result like one in the list: a hint')
    # documents: a photo and a PDF, one of them on the website
    p.set_input_files('#olFi', [{'name': 'diplom.jpg', 'mimeType': 'image/jpeg', 'buffer': PIC}, {'name': 'buyriq.pdf', 'mimeType': 'application/pdf', 'buffer': PDF}, {'name': 'x.exe', 'mimeType': 'application/octet-stream', 'buffer': b'1'}]); p.wait_for_timeout(900)
    ok(p.locator('#olDs li').count() == 2 and 'x.exe' in p.inner_text('#olSay'), 'two documents, a wrong file is named'); ok(p.evaluate("[...document.querySelectorAll('#olDs canvas')].every(c => c.width > 50)"), 'both have a small picture (also the PDF)')
    p.click('#olDs li:nth-child(1) [data-do=cover]'); p.wait_for_selector('.ol-cov[open]'); p.wait_for_timeout(900); ok(p.locator('.ol-b1').count() == 1 and 'QR code was found' in p.inner_text('.ol-cov .ol-say'), 'the QR code is found and covered by itself')
    r = p.locator('.ol-bx').bounding_box(); X, Y = lambda v: r['x'] + r['width'] * v, lambda v: r['y'] + r['height'] * v
    p.mouse.move(X(.06), Y(.85)); p.mouse.down(); p.mouse.move(X(.2), Y(.9)); p.mouse.move(X(.3), Y(.93)); p.mouse.up(); ok(p.locator('.ol-b1').count() == 2, 'a second cover is drawn over the number'); p.wait_for_timeout(100); shot(p, 'cover')
    p.click('[data-a=turn]'); p.wait_for_timeout(200); ok(p.evaluate("(c => c.height > c.width)(document.querySelector('.ol-cov canvas'))"), 'turned'); [p.click('[data-a=turn]') or p.wait_for_timeout(150) for _ in range(3)]
    p.click('.ol-b1:nth-child(1) [data-rm]'); p.click('[data-a=ok]'); p.wait_for_timeout(700); ok(p.locator('.ol-cov').count() == 1 and p.locator('.ol-b1').count() == 2, 'a QR code left open is covered again before it goes on')
    p.click('[data-a=ok]'); p.wait_for_selector('.ol-cov', state='detached'); p.wait_for_timeout(300); ok('Shown on the website' in p.inner_text('#olDs li:nth-child(1)') and p.locator('.ol-pv-p canvas').count() == 1, 'chosen for the website, seen in the preview')
    p.evaluate("document.querySelector('.ol-b').scrollTop = 0"); p.wait_for_timeout(100); shot(p, 'form'); p.evaluate("document.querySelector('[data-f=files]').scrollIntoView({block: 'start'})"); p.wait_for_timeout(200); shot(p, 'form-docs')
    p.click('#olOk'); p.wait_for_selector('#olDlg', state='detached', timeout=9000); s = sent(p, 'ol_save')[0]['p']
    ok(s['award'] == 'gold' and s['news'] == '2026-12-03-test-article' and s['held_on'] == '2026-10-03' and s['people'] == [dict(student='s1', name='Testova Aygúl', ru='Тестова Айгул', grade=10, letter='B')], f'saved: {s["people"]}')
    ok([k for k, _ in PUT] == ['private', 'private', 'public'] and all(x.get('purpose') == 'olympiad' for x in CALLS if x['action'] == 'sign-upload'), 'two private originals, one public copy')
    im = Image.open(io.BytesIO(PUT[2][1])).convert('RGB'); near = lambda a, b: all(abs(x - y) < 12 for x, y in zip(a, b)); w, h = im.size
    ok(near(im.getpixel((int(w*.15), int(h*.89))), (201, 211, 215)) and near(im.getpixel((int(w*.86), int(h*.84))), (201, 211, 215)) and not near(im.getpixel((int(w*.5), int(h*.26))), (201, 211, 215)), 'the code and the number are really gone from the public picture'); im.save(f'{OUT}/public-copy.jpg')
    ok(sent(p, 'ol_file_public')[0]['p_public'] and 'Saved' in p.inner_text('#toasts'), 'the copy is joined, the page says when the website shows it'); ok(p.locator('#olL li').count() == 5 and not errs, f'in the list, no errors {errs}'); c.close()

def edit(br):
    c, p, errs = page(br); p.click('[data-id="1"]'); p.wait_for_timeout(500); ok('Last change: Admin Mısal' in p.inner_text('.ol-side') and p.input_value('#olN') == 'Sınaq olimpiadası' and p.locator('.ol-pv-p canvas').count() == 1, 'edit: everything is there')
    p.click('#olX'); ok(p.locator('#olDlg').count() == 0, 'closing without changes asks nothing'); p.click('[data-id="1"]'); p.fill('#olSc', '97'); p.keyboard.press('Escape'); p.wait_for_timeout(150); ok('Unsaved' in p.inner_text('body') and p.locator('#olDlg').count() == 1, 'Esc with changes asks first'); shot(p, 'leave')
    p.keyboard.press('Escape'); p.wait_for_timeout(200)
    p.uncheck('#olSh'); ok('Testova' not in p.inner_text('#olPv') and p.locator('.ol-pv-p').count() == 0, 'names off: no name and no picture in the preview'); p.click('#olOk'); p.wait_for_selector('#olDlg', state='detached')
    ok(sent(p, 'ol_file_public') == [{'p_id': 1, 'p_public': None}] and {'action': 'delete', 'id': 'pub1'} in CALLS, 'names off: the public picture is deleted'); ok('Names hidden' in p.inner_text('#olL'), 'the list says so')
    p.click('[data-id="1"]'); p.check('#olSh'); p.click('#olOk'); p.wait_for_selector('#olDlg', state='detached'); ok(len(PUT) == 1 and PUT[0][0] == 'public', 'names on again: the picture is made again')
    p.click('[data-id="1"]'); p.click('#olDs [data-do=rm]'); p.click('#olOk'); p.wait_for_selector('#olDlg', state='detached'); ok(len(sent(p, 'ol_file_del')) == 1 and [x['id'] for x in CALLS if x['action'] == 'delete'][-2] == 'f1', 'a removed document is deleted with its copy')
    p.click('[data-id="1"]'); p.click('#olDel'); p.wait_for_timeout(150); shot(p, 'delete'); p.keyboard.press('Escape'); p.wait_for_timeout(150); ok(not sent(p, 'ol_delete'), 'delete asks first'); p.click('#olDel'); p.locator('dialog .btn', has_text='Delete').last.click(); p.wait_for_timeout(500)
    ok(p.locator('#olL [data-id="1"]').count() == 0 and p.locator('#olF [data-f=del] b').inner_text() == '2', 'deleted'); p.click('#olF [data-f=del]'); p.wait_for_timeout(100); shot(p, 'deleted'); p.click('[data-id="1"][data-back]'); p.wait_for_timeout(400); ok(p.locator('#olF [data-f=del] b').inner_text() == '1', 'restored')
    p.click('#olF [data-f=all]'); p.click('[data-id="2"]'); p.evaluate("__OL.l.find(r => r.id === 2).updated_at = 'x'"); p.fill('#olSc', '50'); p.click('#olOk'); p.wait_for_timeout(300); ok('Another administrator' in p.inner_text('#olSay'), 'somebody else changed it: nothing is overwritten'); ok(not errs, f'no errors {errs}'); c.close()

def trouble(br):
    c, p, errs = page(br, extra="window.__OFF=1;"); ok('not switched on yet' in p.inner_text('#view'), 'before sql/206: said in words'); p.evaluate('window.__OFF = 0'); p.click('#again'); p.wait_for_timeout(300); ok(p.locator('#olL li').count() == 4, 'try again'); c.close()
    c, p, errs = page(br); p.click('[data-id="2"]'); p.set_input_files('#olFi', [{'name': 'd.jpg', 'mimeType': 'image/jpeg', 'buffer': PIC}]); p.evaluate("window.__FAIL='ol_file'; window.__ONCE=1"); p.click('#olOk'); p.wait_for_timeout(900)
    ok('result is saved, but not all files' in p.inner_text('#olSay') and any(x['action'] == 'delete' for x in CALLS), 'a file fails: said so, no loose file stays'); p.click('#olOk'); p.wait_for_selector('#olDlg', state='detached'); ok(p.evaluate('__OL.l.find(r => r.id === 2).files.length') == 1, 'Save again finishes it'); ok(not errs, f'no errors {errs}'); c.close()
    c, p, errs = page(br, rows=[]); ok('Add the first one' in p.inner_text('#olL') and not errs, 'an empty list'); c.close()

def people(br):
    c, p, errs = page(br, role='teacher'); ok(p.locator('#olL li').count() == 1 and 'Waiting to be checked' in p.inner_text('#olL') and 'Send in your student' in p.inner_text('.ol-top'), 'teacher: only the own results'); shot(p, 'teacher'); ok(p.locator('#nav a[href="olympiads.html"]').count() > 0, 'teacher: in the menu')
    p.click('#olAdd'); ok(p.locator('#olPu').count() == 0 and p.inner_text('#olOk') == 'Send', 'teacher: no website switch, the button says Send'); pick(p, '[name=award][value=p1]'); pick(p, '[name=stage][value=district]'); p.fill('#olN', 'Jańa olimpiada'); p.fill('#olP', 'dana'); p.keyboard.press('Enter'); p.set_input_files('#olFi', [{'name': 'd.jpg', 'mimeType': 'image/jpeg', 'buffer': PIC}]); p.wait_for_timeout(300)
    ok(p.locator('#olDs [data-do=cover]').count() == 0, 'teacher: no website picture'); shot(p, 'teacher-form'); p.click('#olOk'); p.wait_for_selector('#olDlg', state='detached'); ok('An administrator will check' in p.inner_text('#toasts') and [k for k, _ in PUT] == ['private'], 'teacher: sent, one private file')
    p.evaluate("__OL.l.filter(r => r.owner.endsWith('c1')).forEach(r => { r.waiting = false; r.published = true })"); p.evaluate('load().then(draw)'); p.wait_for_timeout(200); ok(p.locator('#olL button.ol-row').count() == 0 and p.locator('#olL .ol-row').count() == 2, 'teacher: an accepted result cannot be opened'); ok(not errs, f'no errors {errs}'); c.close()
    c, p, errs = page(br, path='olympiads.html#wait'); ok(p.locator('#olL li').count() == 1, 'the notice opens the waiting ones'); p.click('[data-id="4"]'); p.wait_for_timeout(300); ok('Sent by Muǵallimova Gúlnara' in p.inner_text('.ol-side') and p.is_checked('#olPu') and p.inner_text('#olOk') == 'Accept', 'administrator: who sent it, Accept'); shot(p, 'accept')
    p.click('#olOk'); p.wait_for_selector('#olDlg', state='detached'); p.wait_for_timeout(2600); r = p.evaluate('__OL.l.find(r => r.id === 4)'); ok(r['published'] and not r['waiting'] and p.locator('#olF [data-f=wait]').count() == 0 and p.locator('a[href="olympiads.html"] .mn').count() == 0, 'accepted: on the website, the number is gone'); ok(not errs, f'no errors {errs}'); c.close()
    c, p, errs = page(br, role='student'); ok('dashboard' in p.url, 'a student is sent to the dashboard'); c.close()
    c, p, errs = page(br, path='approvals.html'); p.wait_for_timeout(800); ok(p.locator('#apElse a[href="olympiads.html"]').count() == 1, 'Approvals page: a line with the number'); c.close()

def looks(br, langs):
    for lg in langs:
        for w, dk in ((360, False), (768, True), (1280, True)):
            c, p, errs = page(br, lang=lg, width=w, dark=dk); a = wide(p); (lg == 'kaa' or w == 360) and shot(p, f'list-{lg}-{w}')
            p.click('[data-id="1"]'); p.wait_for_timeout(400); b = wide(p); (lg == 'kaa' or w == 360) and shot(p, f'form-{lg}-{w}'); p.evaluate("document.querySelector('[data-f=people]').scrollIntoView()"); (lg == 'kaa' and w < 1280) and shot(p, f'form2-{lg}-{w}')
            p.click('#olDs [data-do=cover]'); p.wait_for_timeout(300); d = wide(p); lg == 'kaa' and shot(p, f'cover-{lg}-{w}'); ok(not (a or b or d) and not errs and 'ol_' not in p.inner_text('body'), f'{lg} {w} px {"dark" if dk else "light"} {[a, b, d, errs]}'); c.close()

PARTS = dict(add=list_and_add, edit=edit, trouble=trouble, people=people, looks1=lambda b: looks(b, ('kaa', 'en')), looks2=lambda b: looks(b, ('uz', 'ru')))
with sync_playwright() as pw:
    br = pw.chromium.launch(**({'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}))
    for k in (os.environ.get('PART') or ' '.join(PARTS)).split(): PARTS[k](br)
    br.close()
print(f'\n{len(problems)} problems'); sys.exit(1 if problems else 0)
