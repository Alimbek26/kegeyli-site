"""Teachers and staff of the website, the portal page (sitestaff.html, sql/211), with invented people.
Usage: python3 portal/tests/ui/check_sitestaff.py [output folder]"""
import base64, http.server, io, json, os, sys, threading
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-sitestaff'; os.makedirs(OUT, exist_ok=True)
FAKE = open(os.path.join(HERE, 'fake-supabase.js'), encoding='utf-8').read(); problems = []
R2 = 'https://pub-9aa19e01d0fe440eb38a5a0065748028.r2.dev/site/'
def ok(c, what):
    print(('PASS  ' if c else 'FAIL  ') + what); c or problems.append(what)
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
SITE = f'http://127.0.0.1:{srv.server_address[1]}/'; E4 = ['', '', '', '']
def T(slug, la, cy, subj, **k):
    d = dict(la=la, cy=cy, subj=subj, cat='', edu=[], spec='', train=None, since=None, join='', bd='', email='', pos=E4, prev=E4, prevwork=E4, ach=[], photo=''); d.update(k); return dict(slug=slug, kind='teacher', data=d)
def ST(slug, la, cy, role, **k):
    d = dict(la=la, cy=cy, role=role, email='', phone='', tg='', info=[], t='', photo=''); d.update(k); return dict(slug=slug, kind='staff', data=d)
PEOPLE = [T('ulgiev-gayrat', 'Úlgiev Ǵayrat', 'Үлгиев Ғайрат', 'math', cat='high', edu=[[2015, 'ksu', 'ba'], [2017, ['Úlgi universiteti', 'Example University', '', ''], 'ma']], spec='math', train=2025, since=2017, join='2023-09-04', bd='1993-05-24', email='gayrat@example.uz',
             ach=[dict(t=['Milliy sertifikat A+', 'National certificate A+', 'Milliy sertifikat A+', 'Национальный сертификат A+'], l=[['https://example.uz/a', ['Kóriw', 'See', '', '']]]), dict(t=['Eń jaqsı muǵallim', '', '', ''], l=[])]),
          T('ulgieva-aygul', 'Úlgieva Aygúl', 'Үлгиева Айгүл', 'eng', cat='first', bd='02-19'), T('testov-bekbol', 'Testov Bekbol', 'Тестов Бекбол', 'phys'), T('testova-dana', 'Testova Dana', 'Тестова Дана', 'math'),
          ST('dana-direktorova', 'Dana Direktorova', 'Дана Директорова', 'director', phone='+998911112233', tg='example_dana', email='dana@example.uz', info=[['Ekonomist', 'Economist', 'Iqtisodchi', 'Экономист']]),
          ST('bekbol-testov', 'Bekbol Testov', 'Бекбол Тестов', 'dep_edu', t='testov-bekbol'), ST('gulnara-ulgieva', 'Gúlnara Úlgieva', 'Гүлнара Үлгиева', 'librarian')]
HEADS = {'5-A': 'ulgiev-gayrat', '10-B': 'testov-bekbol'}
# a small copy of stf_desk of sql/211 (its rules are tested in tests/rls/211-site-staff.sql)
RPC = r"""(function(){const D=window.__SF={sent:[],n:70,heads:window.__SEED.heads,classes:window.__SEED.classes,people:window.__SEED.people.map(p=>({status:'here',left_on:null,rev:1,at:'2026-12-20T05:00:00Z',by:'',acc:null,...p})),log:{}};const now='2026-12-26T06:30:00Z',C=x=>JSON.parse(JSON.stringify(x));
for(const p of D.people)D.log[p.slug]=[{act:'start',at:p.at,by:'',data:C(p.data)}];
window.__RPCFN={menu_counts:()=>({}),stf_desk:({p_action:a,p_req:q})=>{q=C(q||{});D.sent.push([a,q]);if(window.__FAIL==='setup')return{__error:{code:'PGRST202',message:'Could not find the function public.stf_desk'}};if(window.__FAIL)return{ok:false,error:window.__FAIL};
if(a==='log')return{ok:true,log:C(D.log[q.slug])};let p=D.people.find(x=>x.slug===q.slug),slug=q.slug;
if(a!=='get'){if(window.__BAD){const e=window.__BAD;window.__BAD=null;return{ok:false,error:e}}if(p&&q.rev!==p.rev)return{ok:false,error:'changed'};D.n++;
if(a==='save'){if(!p){slug='new-person';p={slug,kind:q.kind,status:'here',left_on:null,rev:0,acc:null};D.people.push(p);D.log[slug]=[]}p.data=q.data;D.log[slug].unshift({act:'edit',at:now,by:'Admin Úlgi',data:C(q.data)})}
if(a==='leave'){p.status='left';p.left_on=q.on;for(const c in q.heads)D.heads[c]=q.heads[c];if(q.close)p.acc='blocked'}if(a==='back'){p.status='here'}
if(a==='heads')for(const c in q.heads)D.heads[c]=q.heads[c];if(a==='order')D.people.sort((x,y)=>q.slugs.indexOf(x.slug)-q.slugs.indexOf(y.slug));if(p){p.rev++;p.at=now;p.by='Admin Úlgi'}}
return{ok:true,slug,account:p&&p.acc==='blocked'?'closed':'',n:D.n,heads:C(D.heads),classes:D.classes,people:C(D.people)}}}})();"""
def portal(br, h='', lang='kaa', role='admin', width=1280, height=860, seed=None, fail=None, scheme='light', build=True, dpr=1, online=True):
    ctx = br.new_context(viewport={'width': width, 'height': height}, color_scheme=scheme, service_workers='block', device_scale_factor=dpr, timezone_id='America/New_York'); errs = []; calls = []
    ctx.add_init_script("Object.defineProperty(window,'KQSNOW',{value:null})"); A = {'access-control-allow-origin': '*', 'access-control-allow-headers': '*', 'access-control-allow-methods': '*'}
    seed = seed or dict(people=[dict(p, acc='teacher' if p['slug'] == 'ulgiev-gayrat' else None) for p in PEOPLE], heads=HEADS, classes=['5-A', '6-A', '10-B', '11-A']); st = {'on': dict(n=70, people=[dict(slug=p['slug'], rev=1) for p in seed['people']]) if online else None}; up = [0]
    def fn(r):
        if r.request.method == 'OPTIONS': return r.fulfill(status=200, headers=A)
        b = r.request.post_data_json; calls.append(b)
        if b.get('action') == 'sign-upload': up[0] += 1; return r.fulfill(json=dict(ok=True, id=up[0], upload_url=f'https://r2.example/{up[0]}', headers={}), headers=A)
        if b.get('action') == 'confirm': return r.fulfill(json=dict(ok=True, public_url=f'{R2}{b["id"]}.jpg'), headers=A)
        return r.fulfill(json={'ok': True}, headers=A) if build else r.fulfill(status=503, json={'ok': False}, headers=A)
    ctx.route('**/functions/v1/**', fn); ctx.route('https://r2.example/**', lambda r: r.fulfill(status=200, headers=A)); ctx.route('**/supabase-js*', lambda r: r.fulfill(body=FAKE, content_type='text/javascript')); ctx.route(R2 + '**', lambda r: r.fulfill(body=FACE, content_type='image/jpeg'))
    ctx.route('**/portal/data/site-staff.json*', lambda r: r.fulfill(json=st['on']) if st['on'] else r.fulfill(status=404))
    ctx.add_init_script(f"window.__ROLE={json.dumps(role)};window.__SEED={json.dumps(seed)};window.__FAIL={json.dumps(fail)};window.__DATA={{}};localStorage.setItem('portal-lang',{json.dumps(lang)});"); ctx.add_init_script(RPC)
    p = ctx.new_page(); p.set_default_timeout(5000); p.clock.install(time='2026-12-26T06:30:00Z'); p.on('pageerror', lambda e: errs.append(str(e))); p.goto(SITE + 'portal/sitestaff.html' + h); p.clock.run_for(1500); p.wait_for_timeout(400); p.st = st; return ctx, p, errs, calls
from PIL import Image, ImageDraw
def picture(w, h):
    im = Image.new('RGB', (w, h), '#9db8c4'); d = ImageDraw.Draw(im); m = w / 2; f = w * .16; d.ellipse((m - f * 2.2, h * .52, m + f * 2.2, h * 1.5), fill='#24536b'); d.ellipse((m - f, h * .18, m + f, h * .18 + f * 2.6), fill='#e0b48f'); b = io.BytesIO(); im.save(b, 'JPEG'); return b.getvalue()
FACE = picture(480, 640)
wide = lambda p: p.evaluate('document.documentElement.scrollWidth > innerWidth')
sent = lambda p, a='save': [q for n, q in p.evaluate('__SF.sent') if n == a]
txt = lambda p, s: ' '.join(p.inner_text(s).split())
inv = lambda p, k: p.get_attribute(f'[id="f_{k}"]', 'aria-invalid') == 'true'
F = lambda k: f'[id="f_{k}"]'
def yes(p): p.wait_for_selector('.sif-dlg'); p.click('.sif-dlg button[type=submit]'); p.wait_for_timeout(350)
def saves(p): p.click('#bSave'); yes(p)

def main(br):
    # ---- lists
    c, p, errs, calls = portal(br)
    ok(p.locator('#nav a[href="sitestaff.html"]').count() > 0, 'in the menu'); ok(p.locator('.sst-card').count() == 4 and '5-A' in txt(p, '.sst-card[href="#p-ulgiev-gayrat"]') and 'usınday' in txt(p, '#state'), 'teachers: ' + txt(p, '.sst-card[href="#p-ulgiev-gayrat"]'))
    p.fill('#q', 'ulgieva aygul'); ok(p.locator('.sst-card').count() == 1, 'search without the special letters'); p.fill('#q', '10-b'); ok('Testov' in txt(p, '#grid'), 'search by class'); p.fill('#q', ''); p.select_option('#sj', 'Matematika'); ok(p.locator('.sst-card').count() == 2, 'by subject'); p.select_option('#sj', ''); p.screenshot(path=f'{OUT}/teachers.png', full_page=True)
    # ---- one teacher
    p.click('.sst-card[href="#p-ulgiev-gayrat"]'); p.wait_for_selector('#form'); ok(p.is_disabled('#bSave') and p.input_value(F('bd.0')) == '24' and p.input_value(F('join.1')) == '9' and p.input_value(F('edu.1.1')) == '+', 'the form shows what is saved')
    ok('Milliy sertifikat A+' in txt(p, '#pv') and 'Úlgi universiteti' in txt(p, '#pv') and '5-A' in txt(p, '#pv'), 'preview: ' + txt(p, '#pv')[:150]); p.screenshot(path=f'{OUT}/teacher.png', full_page=True)
    p.fill(F('edu.0.0'), '2016'); p.fill(F('edu.0.0'), '2015'); ok(p.is_disabled('#bSave'), 'typing the same again is no change')
    p.click('[data-act="lang:1"]'); ok(p.input_value(F('ach.1.t.1')) == '' and p.get_attribute(F('ach.1.t.1'), 'placeholder') == 'Eń jaqsı muǵallim' and 'National' in txt(p, '#pv'), 'another language: the Karakalpak text shows through'); p.fill(F('ach.1.t.1'), 'Best teacher'); p.click('[data-l="3"]'); ok('Үлгиев Ғайрат' in txt(p, '#pv'), 'Russian preview with the Cyrillic name')
    p.click('[data-act="lang:0"]'); p.click('[data-act="dn:ach.0"]'); ok(p.input_value(F('ach.0.t.0')) == 'Eń jaqsı muǵallim', 'achievements change places'); p.click('.snw-kinds label:nth-child(2)'); p.fill(F('bd.2'), '')
    p.click('[data-act="add:ach"]'); n = 'ach.2.t.'; p.click('[data-act="lang:1"]'); p.fill(F(n + '1'), 'Only English'); p.click('#bSave'); p.wait_for_timeout(100); ok(inv(p, n + '0') and not p.locator('.sif-dlg').count(), 'a text without Karakalpak is not sent, the field is shown'); p.fill(F(n + '0'), 'Jańa jetiskenlik')
    p.click('#bSave'); p.wait_for_selector('.sst-diff'); d = txt(p, '.sst-diff'); ok('Birinshi kategoriya' in d and 'Best teacher' in d and '24 may' in d.lower(), 'before saving: ' + d); p.screenshot(path=f'{OUT}/check.png'); yes(p)
    s = sent(p)[-1]; ok(s['rev'] == 1 and s['data']['bd'] == '05-24' and s['data']['join'] == '2023-09-04' and s['data']['cat'] == 'first' and s['data']['ach'][2]['t'][:2] == ['Jańa jetiskenlik', 'Only English'] and s['data']['edu'][0][:2] == ['2015', 'ksu'], 'saved: ' + str(s['data'])[:120])
    ok(calls[-1] == {'action': 'build_site'} and p.locator('.sif-st-going').count() == 1, 'the website build is started: ' + txt(p, '#state')); p.st['on'] = dict(n=71, people=[dict(slug=x['slug'], rev=2 if x['slug'] == 'ulgiev-gayrat' else 1) for x in PEOPLE]); p.clock.run_for(31000); p.wait_for_timeout(300); p.clock.run_for(100); ok(p.locator('.sif-st-on').count() == 1, 'and it says when it is online: ' + txt(p, '#state'))
    p.click('#bHist'); p.wait_for_selector('.snw-hist'); ok(p.locator('.snw-hist li').count() == 2, 'history'); p.click('[data-h="1"]'); p.wait_for_timeout(100); ok(p.input_value(F('bd.2')) == '1993' and p.is_enabled('#bSave'), 'an older version comes back into the form')
    # ---- unsaved work
    p.click('.snw-backl'); p.wait_for_selector('.sif-dlg'); p.click('.sif-dlg [data-x]'); p.wait_for_timeout(100); ok(p.input_value(F('bd.2')) == '1993' and p.url.endswith('#p-ulgiev-gayrat'), 'leaving with unsaved work asks first'); p.click('.snw-backl'); yes(p); ok(p.locator('.sst-card').count() == 4, 'and leaves'); ok(not errs, f'no errors {errs}'); c.close()
    # ---- a new teacher with a photo and an own subject
    c, p, errs, calls = portal(br, '#new-teacher'); p.type(F('la'), 'Shamshetova Ǵúlayım', delay=0); ok(p.input_value(F('cy')) == 'Шамшетова Ғүлайым', 'the Cyrillic name writes itself: ' + p.input_value(F('cy'))); p.fill(F('cy'), 'Шамшетова Гулайым'); p.type(F('la'), 'x'); ok(p.input_value(F('cy')) == 'Шамшетова Гулайым', 'but never over a typed one'); p.fill(F('la'), 'Shamshetova Ǵúlayım')
    p.click('#bSave'); p.wait_for_timeout(100); ok(inv(p, 'subj'), 'the subject is needed'); p.select_option(F('subj'), '+'); p.fill(F('subj.0'), 'Shaxmat'); ok('Shaxmat muǵallimi' in txt(p, '#pv'), 'a subject typed by hand')
    p.set_input_files('#file', files=[dict(name='a.jpg', mimeType='image/jpeg', buffer=picture(1500, 1100))]); p.wait_for_selector('#cv_s'); p.wait_for_timeout(200); a = p.evaluate("document.getElementById('cv_p').toDataURL()"); b = p.locator('#cv_p').bounding_box(); p.mouse.move(b['x'] + 100, b['y'] + 100); p.mouse.down(); p.mouse.move(b['x'] + 160, b['y'] + 100); p.mouse.up(); ok(p.evaluate("document.getElementById('cv_p').toDataURL()") != a and p.is_hidden('#crS'), 'the photo is dragged into place'); p.fill('#rg_s', '70'); p.screenshot(path=f'{OUT}/crop.png'); yes(p); p.wait_for_timeout(300)
    ok(p.locator('#ph img').count() == 1 and [x.get('purpose') for x in calls if x['action'] == 'sign-upload'] == ['site', 'site'], 'two pictures are stored')
    p.click('[data-act="add:edu"]'); p.fill(F('edu.0.0'), '2020'); p.select_option(F('edu.0.1'), 'ksu'); p.evaluate("window.__BAD='edu'"); saves(p); ok(inv(p, 'edu.0.0'), 'an error of the database points at its field'); saves(p); s = sent(p)[-1]
    ok(s['slug'] is None and s['kind'] == 'teacher' and s['data']['subj'][0] == 'Shaxmat' and s['data']['photo']['p'].startswith(R2) and p.url.endswith('#p-new-person'), 'the new teacher is saved'); ok(not errs, f'no errors {errs}'); c.close()
    # ---- staff
    c, p, errs, _ = portal(br, '#staff', lang='en'); ok(p.locator('.sst-staff li').count() == 3 and 'School Director' in txt(p, '.sst-staff li:first-child'), 'staff'); p.screenshot(path=f'{OUT}/staff.png'); p.click('#bOrd'); p.click('[data-mv="2,-1"]'); saves_ = p.is_enabled('#bSave'); p.click('#bSave'); p.wait_for_timeout(300); ok(saves_ and sent(p, 'order')[-1]['slugs'] == ['dana-direktorova', 'gulnara-ulgieva', 'bekbol-testov'], 'the order')
    p.click('a[href="#p-gulnara-ulgieva"]'); p.wait_for_selector('#form'); p.fill(F('phone'), '90 111 22 33'); p.fill(F('tg'), 'https://t.me/example_g'); p.press(F('tg'), 'Tab'); ok(p.input_value(F('phone')) == '+998 90 111 22 33' and p.input_value(F('tg')) == 'example_g', 'phone and Telegram are put in order'); p.click('[data-act="add:info"]'); p.fill(F('info.0.1'), 'x'); p.click('[data-act="rm:info.0"]'); p.screenshot(path=f'{OUT}/person.png', full_page=True); saves(p); ok(sent(p)[-1]['data']['info'] == [], 'saved'); ok(not errs, f'no errors {errs}')
    p.click('#bLeave'); p.wait_for_selector('.sif-dlg'); p.click('.sif-dlg [data-x]'); c.close()
    # ---- class teachers
    c, p, errs, _ = portal(br, '#heads'); ok(p.locator('.sst-heads li').count() == 4 and p.is_disabled('#bSave'), 'class teachers'); p.select_option('[data-c="6-A"] select', 'ulgiev-gayrat'); ok('5-A' in txt(p, '[data-c="6-A"]'), 'says that the teacher has another class'); p.screenshot(path=f'{OUT}/heads.png'); saves(p); ok(sent(p, 'heads')[-1]['heads'] == {'6-A': 'ulgiev-gayrat'}, 'only the changed class is sent')
    # ---- leaving and coming back
    p.click('.sst-tabs a[href="#teachers"]'); p.click('.sst-card[href="#p-ulgiev-gayrat"]'); p.wait_for_selector('#bLeave'); p.click('#bLeave'); p.wait_for_selector('#lvOn'); ok(p.locator('[data-hc]').count() == 2 and p.is_checked('#lvAcc') and p.input_value('#lvOn') == '2026-12-26' and p.locator('[data-hc] option[value=ulgiev-gayrat]').count() == 0, 'leaving asks for the day, the classes and the account')
    p.select_option('[data-hc="5-A"]', 'testova-dana'); p.screenshot(path=f'{OUT}/leave.png'); yes(p); s = sent(p, 'leave')[-1]; ok(s['heads'] == {'5-A': 'testova-dana', '6-A': ''} and s['close'] is True and p.locator('.sst-card').count() == 3, 'the teacher left')
    p.click('.sst-tabs a[href="#left"]'); ok('26 dekabr 2026' in txt(p, '.sst-staff').lower(), 'people who left: ' + txt(p, '.sst-staff')); p.screenshot(path=f'{OUT}/left.png'); p.click('[data-back]'); yes(p); ok(len(sent(p, 'back')) == 1 and p.url.endswith('#p-ulgiev-gayrat'), 'brought back'); ok(not errs, f'no errors {errs}'); c.close()
    # ---- no build key, nothing online yet
    c, p, _, _ = portal(br, '#p-testova-dana', build=False, online=False); ok(p.locator('.sif-st').count() == 0, 'before the first build nothing is said'); p.fill(F('since'), '2020'); saves(p); ok(p.locator('.sif-st-night').count() == 1, 'the build cannot be started: ' + txt(p, '#state')); c.close()
    # ---- who may
    c, p, _, _ = portal(br, role='teacher'); ok('dashboard' in p.url, 'a teacher cannot open it'); c.close()
    for f in ('setup', 'rights'): c, p, errs, _ = portal(br, fail=f); ok(p.locator('.sst-card').count() == 0 and not errs, f + ': ' + txt(p, '#view')); c.close()
    # ---- languages, phone, dark
    for l in ('kaa', 'en', 'uz', 'ru'):
        for h in ('teachers', 'staff', 'heads', 'p-ulgiev-gayrat', 'p-dana-direktorova', 'new-teacher'):
            c, p, errs, _ = portal(br, '#' + h, lang=l, width=390); b = p.inner_text('body'); ok(not wide(p) and not errs and 'sst_' not in b and 'undefined' not in b, f'phone {l} {h} {errs}'); p.screenshot(path=f'{OUT}/phone-{l}-{h}.png', full_page=True)
            if h == 'p-ulgiev-gayrat': p.click('#bSee'); ok(p.is_visible('.snw-pv') and not wide(p), 'phone preview'); p.screenshot(path=f'{OUT}/phone-pv-{l}.png', full_page=True)
            c.close()
    for h in ('teachers', 'p-ulgiev-gayrat', 'heads'): c, p, _, _ = portal(br, '#' + h, scheme='dark'); p.screenshot(path=f'{OUT}/dark-{h}.png', full_page=True); c.close()

if __name__ == '__main__':
    with sync_playwright() as pw:
        br = pw.chromium.launch(**({'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}))
        main(br); br.close()
    print('ALL PASS' if not problems else f'{len(problems)} FAIL'); sys.exit(bool(problems))
