"""Students, test results, graduates, admissions abroad and homepage figures, the portal page (siteresults.html, sql/213), with invented people.
Usage: python3 portal/tests/ui/check_siteresults.py [output folder] [part: pupils | tests | grads | more | look]   (no part = all; the parts can run at the same time)
XLSX=/path/xlsx.full.min.js = a copy of SheetJS for the Excel checks (else they are left out when the internet does not answer)."""
import http.server, json, os, sys, threading
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-siteresults'; os.makedirs(OUT, exist_ok=True)
FAKE = open(os.path.join(HERE, 'fake-supabase.js'), encoding='utf-8').read(); problems = []
def ok(c, what):
    print(('PASS  ' if c else 'FAIL  ') + what); c or problems.append(what)
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
SITE = f'http://127.0.0.1:{srv.server_address[1]}/'
SUR = ['Úlgibaev', 'Sınawov', 'Namunaev', 'Mısalov', 'Sanaev', 'Esapov', 'Kúshbaev', 'Zatov', 'Dáwirov', 'Sportov', 'Jańabaev', 'Ketkenov', 'Bilimov', 'Tuwısov', 'Qálemov', 'Kitapov']; GIV = ['Aygúl', 'Berdaq', 'Dilnaza', 'Erkin', 'Farxad', 'Gúlnaz', 'Islam']
PUP = [dict(id=f'00000000-0000-4000-8000-{i:012d}', n=f'{SUR[i % 16]} {GIV[(i // 16 + i) % 7]}', c=c, a=None, photo=None, hidden=False, by=None) for i, c in enumerate(c for c in ('5-A', '5-B', '6-A', '7-A', '11-A') for _ in range(9))]
four = lambda a: [a, a + ' EN', a + ' UZ', a + ' RU']
GR = [dict(id=f'11111111-0000-4000-8000-{i:012d}', n=f'{SUR[i]} {GIV[i % 7]} Sınaqulı', y='2026' if i < 5 else '2025', c='11A' if i % 2 else '11-B', hidden=False) for i in range(10)]
CY = ['Эсапов', 'Кушбаев', 'Затов', 'Дәўиров', 'Спортов']
def test(g, sj, d='2026-12-05', cl=None):
    rows = [dict(i=p['id'], n=p['n'], c=p['c'], t=40 + (k * 7) % 55, ok=20, qn=40, s={s: 30 + (k * 11 + j * 13) % 65 for j, s in enumerate(sj)}) for k, p in enumerate(p for p in PUP if p['c'].startswith(f'{g}-'))]
    return dict(y='2026/2027', t=2, g=g, d=d, rows=rows)
def seed():
    d = {'insts': {'ksu': four('Úlgi mámleketlik universiteti') + ['nukus', 'uni', 'UMU'], 'tech': four('Úlgi texnikumı') + ['kegeyli', 'college', 'UT']},
         'g-2025': dict(y='2024/2025', people=[dict(i=GR[5 + k]['id'], la=GR[5 + k]['n'], cy=CY[k] + ' Синақулы', slug=f's-{k}', inst='ksu' if k < 3 else 'tech', f='eng', sec='11A' if (5 + k) % 2 else '11B') for k in range(4)], secs={'11A': dict(head='Үлги Мәўлен'), '11B': {}}),
         'abroad': dict(unis={'Example University': ['https://example.edu', 203, '=203']}, offers=[dict(student=['Úlgibaev Aygúl'] * 4, cls='11-A', grad='2024/2025', uni='Example University', country='us', city='Example City', grant=7000, date='2025-01-05', term='2025-fall')], progs=[dict(student=['Sınawov Berdaq'] * 4, name=four('Úlgi jazǵı lageri'), country='uz', year='2025', cls='11-A', grad='2026/2027')]),
         'figs': dict(tiles=[dict(k='uni'), dict(k='own', v='98,5%', t=four('sapa kórsetkishi'), s=four('sapa')), dict(k='certs'), dict(k='exams'), dict(k='teach'), dict(k='own', v='Bronza', vt=['Bronza', 'Bronze', 'Bronza', 'Бронза'], t=four('olimpiada medalı'))], note=four('Derek: mektep esabatları.'), asof='2026-12'),
         't-2026-2-5': test(5, ['ma', 'en', 'kaa']), 't-2026-2-6': test(6, ['ma', 'en'])}
    return {k: dict(data=x, live=k != 't-2026-2-6', rev=1, at='2026-12-20T05:00:00Z', by='') for k, x in d.items()}
AUTO = {k: [[v, x]] * 4 for k, v, x in (('uni', '97.2%', 'of graduates admitted'), ('certs', '421', 'certificates'), ('exams', '34', 'took the IELTS'), ('teach', '57', 'teachers'))}
# a small copy of wr_desk of sql/213 (its rules are tested in tests/rls/213-site-results.sql)
RPC = r"""(function(){const C=x=>JSON.parse(JSON.stringify(x)),D=window.__WR={sent:[],docs:window.__SEED,log:[],pupils:window.__PUP};let n=100;const now='2026-12-21T04:30:00Z',by='Admin Úlgi',test=k=>k[0]==='t'&&k[1]==='-';
for(const k in D.docs)D.log.push({id:++n,doc:k,rev:1,at:'2026-12-20T05:00:00Z',by:'',data:C(D.docs[k].data)});
window.__RPCFN={menu_counts:()=>({}),wr_desk:({p_action:a,p_req:q})=>{q=C(q||{});D.sent.push([a,q]);
if(window.__FAIL==='setup')return{__error:{code:'PGRST202',message:'Could not find the function public.wr_desk'}};if(window.__FAIL)return{ok:false,error:window.__FAIL};
if(window.__BAD&&a!=='get'){const e=window.__BAD;window.__BAD=null;return{ok:false,error:e}}
if(a==='version'){const x=D.log.find(l=>l.id===q.id);return{ok:!!x,data:x&&C(x.data)}}
const x=D.docs[q.doc];if(a==='doc')return{ok:true,data:C(x.data),rev:x.rev,live:x.live};
if(['save','show','drop'].includes(a)&&(x?x.rev:0)!==q.rev)return{ok:false,error:'changed'};
if(a==='save'){D.docs[q.doc]={data:q.data,live:q.live??(x?x.live:!/^[gt]-/.test(q.doc)?true:false),rev:(x?x.rev:0)+1,at:now,by};D.log.unshift({id:++n,doc:q.doc,rev:D.docs[q.doc].rev,at:now,by,data:C(q.data)})}
if(a==='show'){x.live=q.live;x.rev++;x.at=now;x.by=by;D.log.unshift({id:++n,doc:q.doc,rev:x.rev,at:now,by,data:C(x.data)})}
if(a==='drop')delete D.docs[q.doc];if(a==='pupil'){Object.assign(D.pupils.find(p=>p.id===q.id),{photo:q.photo,hidden:q.hidden,by});n++}
const docs={};for(const k in D.docs){const d=C(D.docs[k]);if(test(k)){const r=d.data.rows;delete d.data.rows;d.data.count=r.length;d.data.avg=Math.round(r.reduce((s,y)=>s+y.t,0)/r.length*10)/10}docs[k]=d}
return{ok:true,n,year:'2026/2027',docs,log:D.log.map(({data,...y})=>y),pupils:C(D.pupils),grads:window.__GR,people:[{la:'Úlgibaeva Mawlen',cy:'Үлги Мәўлен Сынаўович',here:true},{la:'Sınawov Berdaq',cy:'Сынаўов Бердақ',here:true}]}}}})();"""
def portal(br, h='', lang='en', role='admin', width=1280, height=900, docs=None, fail=None, scheme='light', build=True, dpr=1):
    ctx = br.new_context(viewport={'width': width, 'height': height}, color_scheme=scheme, service_workers='block', device_scale_factor=dpr, timezone_id='America/New_York'); errs = []; calls = []; st = {'on': dict(n=106, auto=AUTO)}
    ctx.add_init_script("Object.defineProperty(window,'KQSNOW',{value:null})"); hd = {'access-control-allow-origin': '*', 'access-control-allow-headers': '*', 'access-control-allow-methods': '*'}
    def fn(r):
        if r.request.method == 'OPTIONS': return r.fulfill(status=200, headers=hd)
        b = r.request.post_data_json; calls.append(b)
        if 'storage-monitor' in r.request.url: return r.fulfill(json={'ok': True}, headers=hd) if build else r.fulfill(status=503, json={'ok': False}, headers=hd)
        i = b.get('id') or len(calls); return r.fulfill(json=dict(ok=True, id=i, upload_url='https://r2.example/put', headers={}, public_url=f'https://pub-test.example/site/{i}.jpg'), headers=hd)
    ctx.route('**/functions/v1/**', fn); ctx.route('https://r2.example/**', lambda r: r.fulfill(status=200, headers=hd)); ctx.route('https://pub-test.example/**', lambda r: r.fulfill(status=404))
    ctx.route('**/supabase-js*', lambda r: r.fulfill(body=FAKE, content_type='text/javascript')); ctx.route('**/portal/data/site-results.json*', lambda r: r.fulfill(json=st['on'])); ctx.route('**/bd-students.json', lambda r: r.fulfill(json={PUP[0]['c'] + '|' + PUP[0]['n']: ['en/classes/5-a/ulgi/', '']}))
    if os.environ.get('XLSX'): ctx.route('**/xlsx.full.min.js', lambda r: r.fulfill(path=os.environ['XLSX'], content_type='text/javascript'))
    ctx.add_init_script(f"window.__ROLE={json.dumps(role)};window.__SEED={json.dumps(docs or seed())};window.__PUP={json.dumps(PUP)};window.__GR={json.dumps(GR)};window.__FAIL={json.dumps(fail)};window.__DATA={{}};localStorage.setItem('portal-lang',{json.dumps(lang)});"); ctx.add_init_script(RPC)
    p = ctx.new_page(); p.set_default_timeout(5000); p.clock.install(time='2026-12-21T04:30:00Z'); p.on('pageerror', lambda e: errs.append(str(e))); p.goto(SITE + 'portal/siteresults.html' + h); p.clock.run_for(1500); p.wait_for_timeout(300); p.st = st; return ctx, p, errs, calls
wide = lambda p: p.evaluate('document.documentElement.scrollWidth > innerWidth')
sent = lambda p, a: p.evaluate('a => window.__WR.sent.filter(x => x[0] === a).map(x => x[1])', a)
doc = lambda p, k: p.evaluate('k => window.__WR.docs[k]', k)
def go_on(p, sel='dialog [type=submit]'): p.click(sel); p.clock.run_for(300); p.wait_for_timeout(250)
def raw(p): return p.evaluate(r"(document.body.innerText.match(/\b(srs|sif|sst|snw)_\w+|\{\w\}|undefined|NaN|\[object/g) || []).join()")

def part_pupils(br):
    ctx, p, errs, calls = portal(br); t = p.inner_text('#view')
    ok('45 students in 5 classes' in t and p.locator('.srs-cls').count() == 5, 'the classes and the number of students'); ok('Online' in p.inner_text('#state') or p.locator('.sif-st-on').count() == 1, 'the page says that the website is up to date')
    p.fill('#pQ', 'ulgibaev'); ok(p.locator('[data-p]').count() >= 2 and all('lgibaev' in x for x in p.locator('[data-p]').all_inner_texts()), 'search without accents'); p.fill('#pQ', ''); p.click('[data-c="5-A"]'); ok(p.locator('[data-p]').count() == 9, 'one class')
    p.click('[data-p] >> nth=0'); ok('kegeyliqm.uz' in p.get_attribute('dialog .srs-links a >> nth=0', 'href'), 'link to the page of the student'); p.screenshot(path=OUT + '/pupil.png')
    p.check('dialog [name=hide]'); go_on(p); s = sent(p, 'pupil'); ok(len(s) == 1 and s[0]['hidden'] is True and s[0]['photo'] is None, 'hidden is sent'); ok({'action': 'build_site'} in calls, 'the website build is started'); ok(p.locator('.srs-card.off').count() == 1 and 'Not on the website: 1' in p.inner_text('#view'), 'the student is marked')
    p.click('.srs-card.off'); png = p.evaluate("() => { const c = document.createElement('canvas'); c.width = 900; c.height = 1200; const g = c.getContext('2d'); g.fillStyle = '#8ab'; g.fillRect(0, 0, 900, 1200); return c.toDataURL('image/png').split(',')[1]; }"); import base64
    with p.expect_file_chooser() as f: p.click('#phN')
    f.value.set_files(dict(name='a.png', mimeType='image/png', buffer=base64.b64decode(png))); p.wait_for_selector('#cv_s'); p.screenshot(path=OUT + '/crop.png'); go_on(p, 'dialog:has(#cv_s) [type=submit]'); p.wait_for_selector('#phX'); go_on(p); s = sent(p, 'pupil')[-1]
    ok(bool(s['photo']) and s['photo']['p'] != s['photo']['s'] and s['photo']['p'].startswith('https://'), 'a photo is cut out twice and sent'); ok(not errs, 'no errors ' + str(errs[:2])); ctx.close()
    ctx, p, errs, calls = portal(br, role='teacher'); ok('siteresults' not in p.url, 'a teacher is sent away'); ctx.close()
    ctx, p, errs, calls = portal(br, fail='setup'); ok('213' in p.inner_text('#view'), 'before the SQL file the page says so'); ctx.close()

def part_tests(br):
    ctx, p, errs, calls = portal(br, '#tests'); ok(p.locator('.srs-t[data-k]').count() == 2 and p.locator('.srs-t.off').count() == 1 and p.locator('.srs-t.no').count() == 26, 'terms and grades, one test only in the portal'); p.screenshot(path=OUT + '/tests.png')
    p.click('[data-k="t-2026-2-6"]'); p.wait_for_selector('#tB tr'); ok(p.locator('#tB tr').count() == 9 and 'Only in the portal' in p.inner_text('#state'), 'one test'); go_on(p, '#tPub'); go_on(p); ok(sent(p, 'show')[-1]['live'] is True and p.locator('#tHide').count() == 1, 'put on the website')
    p.click('.srs-nm >> nth=0'); p.fill('dialog [name=t]', '140'); go_on(p); ok(p.locator('dialog [aria-invalid]').count() == 1, 'more than 100 is refused'); p.fill('dialog [name=t]', '99,5'); go_on(p); ok('99.5%' in p.inner_text('#tB tr >> nth=0') and p.is_enabled('#bSave'), 'a corrected result')
    p.on('dialog', lambda d: d.accept()); p.click('#bSave'); ok('99.5' in p.inner_text('dialog .sif-diff'), 'before and after'); go_on(p); ok(max(r['t'] for r in doc(p, 't-2026-2-6')['data']['rows']) == 99.5 and doc(p, 't-2026-2-6')['live'], 'saved, still on the website'); p.go_back(); p.wait_for_timeout(200); ok(p.locator('.srs-tt').count() == 1, 'the back button')
    ok(not errs, 'no errors ' + str(errs[:2]))
    try: p.evaluate("() => new Promise((ok, no) => { const s = document.createElement('script'); s.src = 'https://cdn.jsdelivr.net/npm/xlsx@0.18.5/dist/xlsx.full.min.js'; s.onload = ok; s.onerror = no; document.head.append(s); })")
    except Exception: print('SKIP  Excel (no SheetJS)'); return ctx.close()
    five = [q for q in PUP if q['c'].startswith('5-')]; rows = [['Úlgi mektep'], [], ['№', 'F.I.SH.', 'Login', 'Sinf', 'Matematika', 'Ingliz tili', 'To‘g‘ri javoblar', 'Savollar soni', 'Umumiy foiz']]
    for k, q in enumerate(five): n = q['n'].upper().replace('Ú', 'U').replace('Í', 'I'); rows.append([k + 1, 'QOSIMSHA BALA' if k == 3 else n, 'x', q['c'].replace('-', ' «') + '»', 50 + k, '61,5', 23, 40, 58 + k])
    xls = lambda r: bytes(p.evaluate("r => { const w = XLSX.utils.book_new(); XLSX.utils.book_append_sheet(w, XLSX.utils.aoa_to_sheet(r), 'A'); return [...new Uint8Array(XLSX.write(w, { type: 'array', bookType: 'xlsx' }))]; }", r))
    before = calls.count({'action': 'build_site'})
    def up(sel, r):
        b = xls(r)
        with p.expect_file_chooser() as f: p.click(sel)
        f.value.set_files(dict(name='natijalar.xlsx', mimeType='application/vnd.ms-excel', buffer=b))
    up('[data-n="3"][data-g="5"]', rows); p.wait_for_selector('dialog .srs-cols'); ok(p.eval_on_selector_all('dialog .srs-cols select', 'l => l.map(s => s.value).join()') == ',name,,cls,ma,en,ok,qn,t', 'the columns are understood'); p.screenshot(path=OUT + '/xls-1.png'); go_on(p)
    ok('17 of 18' in p.inner_text('.srs-ok') and p.locator('.srs-who li').count() == 1 and p.input_value('dialog [name=n]') == '3', '17 found, one to look at'); ok('not in the file: 1' in p.inner_text('#mS'), 'who is missing in the file'); p.screenshot(path=OUT + '/xls-2.png')
    p.select_option('.srs-who select', five[3]['id']); ok('not in the file: 0' in p.inner_text('#mS'), 'the right student is chosen'); go_on(p); x = doc(p, 't-2026-3-5'); ok(bool(x) and x['live'] is False and len(x['data']['rows']) == 18 and x['data']['rows'][3]['i'] == five[3]['id'] and x['data']['rows'][0]['s']['en'] == 61.5, 'the test is kept in the portal')
    ok(calls.count({'action': 'build_site'}) == before and 'Only in the portal' in p.inner_text('#state'), 'the website does not change'); p.screenshot(path=OUT + '/test.png')
    p.click('#tBack'); rows[3][8] = 88; up('#tNew', rows); p.wait_for_selector('dialog .srs-cols'); go_on(p); p.select_option('dialog [name=n]', '2'); p.wait_for_timeout(100); ok(p.is_visible('#mW'), 'a test that exists already: a note'); go_on(p); ok(p.url.endswith('#t-2026-2-5') and p.is_enabled('#bSave') and doc(p, 't-2026-2-5')['rev'] == 1, 'nothing is replaced before Save')
    p.click('#bSave'); go_on(p); ok(doc(p, 't-2026-2-5')['rev'] == 2 and len(doc(p, 't-2026-2-5')['data']['rows']) == 18, 'replaced after Save')
    p.click('#tBack'); up('#tNew', [['a', 'b'], [1, 2]]); p.wait_for_timeout(500); ok(p.locator('dialog').count() == 0 and 'No results were found' in p.inner_text('body'), 'another file is refused in plain words'); ok(not errs, 'no errors in the Excel part ' + str(errs[:2])); ctx.close()

def part_grads(br):
    ctx, p, errs, calls = portal(br, '#grads'); t = p.inner_text('#view'); ok('Class of 2025' in t and 'Class of 2026 is not on the website yet' in t and 'In the portal but not here: 1' in t, 'a class, a class that waits, a missing person'); ok('Úlgibaeva Mawlen' in t, 'the class teacher by the name of today'); p.screenshot(path=OUT + '/grads.png', full_page=True)
    p.click('#gMiss'); ok(p.locator('.srs-card').count() == 5 and p.is_enabled('#bSave'), 'the missing person is added'); p.click('[data-p="4"]'); ok(p.input_value('dialog [name=cy]').startswith('Жаңабаев') or p.input_value('dialog [name=cy]') != '', 'a Cyrillic name is ready: ' + p.input_value('dialog [name=cy]'))
    p.select_option('dialog [name=inst]', 'ksu'); go_on(p); ok(p.locator('dialog [aria-invalid]').count() == 1, 'the field of study is asked'); p.select_option('dialog [name=f]', 'med'); p.click('dialog summary >> nth=0'); p.fill('dialog [name="now.1"]', 'Works'); go_on(p); ok(p.locator('dialog [name="now.0"][aria-invalid]').count() == 1, 'the Karakalpak text is asked'); p.fill('dialog [name="now.0"]', 'Isleydi'); p.screenshot(path=OUT + '/person.png'); go_on(p)
    p.click('[data-p="0"]'); p.select_option('dialog [name=inst]', '+'); p.wait_for_selector('dialog [name="n.0"]'); p.fill('dialog [name="n.0"]', 'Jańa institut'); p.fill('dialog [name="n.1"]', 'New Institute'); p.fill('dialog [name=s]', 'JI'); go_on(p, 'dialog:has([name="n.0"]) [type=submit]'); p.wait_for_timeout(300); ok(p.input_value('dialog [name=inst]') == 'i_new_institute', 'a new institute is chosen at once'); go_on(p)
    p.click('[data-s="11A"]'); p.fill('dialog [name=head]', 'Sınawov Berdaq'); go_on(p); p.click('#bSave'); x = p.inner_text('dialog .sif-diff'); ok('New Institute' in x and 'Sınawov Berdaq' in x and 'Works' not in x, 'before and after'); p.screenshot(path=OUT + '/grads-save.png'); go_on(p)
    d = doc(p, 'g-2025')['data']; ok(len(d['people']) == 5 and d['people'][0]['inst'] == 'i_new_institute' and d['secs']['11A']['head'] == 'Сынаўов Бердақ' and d['people'][4]['now'][0] == 'Isleydi', 'saved')
    p.click('[data-make="2026"]'); go_on(p); d = doc(p, 'g-2026'); ok(d['live'] is False and len(d['data']['people']) == 5 and set(d['data']['secs']) == {'11A', '11B'} and p.url.endswith('#g-2026'), 'a new class is made in the portal only'); ok(p.locator('#gDrop').count() == 1, 'it can be deleted while it is not on the website'); go_on(p, '#gPub'); go_on(p); ok(doc(p, 'g-2026')['live'] is True and p.locator('#gDrop').count() == 0, 'put on the website')
    p.click('#gIn'); ok(p.locator('.srs-ins li').count() == 3, 'the list of universities'); p.screenshot(path=OUT + '/insts.png'); p.click('dialog [data-i=tech]'); p.wait_for_selector('dialog [name="n.0"]'); ok(p.locator('#iDel').count() == 0, 'a place with graduates cannot be removed'); p.fill('dialog [name="n.1"]', 'Sample College'); go_on(p); ok(doc(p, 'insts')['data']['tech'][1] == 'Sample College', 'a corrected name'); ok(not errs, 'no errors ' + str(errs[:2])); ctx.close()

def part_more(br):
    ctx, p, errs, calls = portal(br, '#abroad'); p.screenshot(path=OUT + '/abroad.png', full_page=True); p.click('#oNew'); p.fill('dialog [name=who]', PUP[40]['n']); ok(p.input_value('dialog [name=cls]') == '11-A' and p.input_value('dialog [name=grad]') == '2026/2027', 'class and year of a student come by themselves'); ok(p.input_value('dialog [name="student.3"]') != '', 'the Russian spelling is ready')
    p.fill('dialog [name=uni]', 'Sample College London'); go_on(p); ok(p.locator('dialog [name=country][aria-invalid]').count() == 1, 'the country is asked'); p.select_option('dialog [name=country]', 'uk'); p.fill('dialog [name=qs]', '=45'); p.fill('dialog [name=web]', 'example.uk'); p.fill('dialog [name=year]', '2026'); go_on(p); ok(p.locator('dialog [name=web][aria-invalid]').count() == 1, 'a wrong address is refused'); p.fill('dialog [name=web]', 'https://example.uk/'); p.fill('dialog [name=grant]', '$12 500'); p.screenshot(path=OUT + '/offer.png'); go_on(p)
    p.click('[data-g="0"]'); p.fill('dialog [name=year]', '2026'); go_on(p); p.click('#bSave'); x = p.inner_text('dialog .sif-diff'); ok('Sample College London' in x and '$12 500' in x and '2026' in x, 'before and after'); go_on(p); d = doc(p, 'abroad')['data']; ok(d['unis']['Sample College London'] == ['https://example.uk/', 45, '=45'] and d['offers'][1]['grant'] == 12500 and d['offers'][1]['date'] == '2026' and 'city' not in d['offers'][1] and d['progs'][0]['year'] == '2026', 'saved')
    p.click('[data-o="0"]'); p.click('#oDel'); p.wait_for_timeout(100); ok(p.locator('[data-o]').count() == 1, 'an offer is removed'); p.click('#bUndo'); ok(p.locator('[data-o]').count() == 2, 'undo')
    p.click('[data-tab=figs]'); p.wait_for_timeout(100); t = p.inner_text('.srs-figs'); ok('97.2%' in t and '421' in t and 'Bronze' in t and p.locator('.srs-fig').count() == 6, 'the six figures with their numbers of today: ' + p.inner_text('.srs-fig >> nth=4')[:12]); p.screenshot(path=OUT + '/figs.png', full_page=True)
    p.click('[data-d="4"]'); p.click('[data-t="0"]'); ok(p.locator('dialog [name=k]:disabled').count() == 3, 'a counted figure can stand only once'); p.check('dialog [value=own]'); p.fill('dialog [name=v]', '12'); go_on(p); ok(p.locator('dialog [name="t.0"][aria-invalid]').count() == 1, 'the explanation is asked'); p.fill('dialog [name="t.0"]', 'úlgi san'); go_on(p); ok(p.locator('dialog [name="s.0"][aria-invalid]').count() == 1, 'the first three need a short text'); p.fill('dialog [name="s.0"]', 'úlgi'); p.screenshot(path=OUT + '/tile.png'); go_on(p)
    p.fill('.srs-fn [name="note.0"]', 'Derek: úlgi.'); p.click('#bSave'); p.screenshot(path=OUT + '/figs-save.png'); go_on(p); d = doc(p, 'figs')['data']; ok(d['tiles'][0] == dict(k='own', v='12', t=['úlgi san', '', '', ''], s=['úlgi', '', '', '']) and d['tiles'][5]['k'] == 'teach' and d['note'][0] == 'Derek: úlgi.', 'saved'); ok(p.locator('.sif-st-going').count() == 1, 'on the way to the website')
    p.click('#bHist'); p.click('dialog [data-h] >> nth=0'); p.wait_for_timeout(200); ok(p.is_enabled('#bSave') and '97.2%' in p.inner_text('.srs-figs'), 'an earlier version is brought back'); p.evaluate("window.__BAD = 'changed'"); p.click('#bSave'); go_on(p); ok(p.is_enabled('#bSave'), 'after an error nothing is lost'); ok(not errs, 'no errors ' + str(errs[:2])); ctx.close()

def part_look(br):
    for w, lang, sch in ((390, 'kaa', 'light'), (390, 'ru', 'dark'), (820, 'uz', 'light'), (1280, 'en', 'dark')):
        ctx, p, errs, calls = portal(br, lang=lang, width=w, height=844 if w < 500 else 900, scheme=sch); bad = []
        for tab in ('pupils', 'tests', 't-2026-2-5', 'grads', 'abroad', 'figs'):
            p.evaluate('h => { location.hash = h }', tab); p.wait_for_timeout(250)
            if wide(p): bad.append(tab + ' wide')
            if raw(p): bad.append(tab + ' ' + raw(p))
            p.screenshot(path=f'{OUT}/{w}-{lang}-{tab}.png')
        ok(not bad and not errs, f'{w} px, {lang}, {sch}: nothing sticks out, every label is there {bad} {errs[:2]}'); ctx.close()

with sync_playwright() as pw:
    br = pw.chromium.launch(**({'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {})); only = sys.argv[2] if len(sys.argv) > 2 else ''
    for n, f in (('pupils', part_pupils), ('tests', part_tests), ('grads', part_grads), ('more', part_more), ('look', part_look)):
        if only in ('', n): f(br)
    br.close()
print(f'{len(problems)} problems'); sys.exit(bool(problems))
