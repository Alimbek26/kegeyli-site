"""Contact details and admission dates of the website, the portal page (siteinfo.html, sql/208), with invented details.
Usage: python3 portal/tests/ui/check_siteinfo.py [output folder]"""
import http.server, json, os, sys, threading
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-siteinfo'; os.makedirs(OUT, exist_ok=True)
FAKE = open(os.path.join(HERE, 'fake-supabase.js'), encoding='utf-8').read(); problems = []
def ok(c, what):
    print(('PASS  ' if c else 'FAIL  ') + what); c or problems.append(what)
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
SITE = f'http://127.0.0.1:{srv.server_address[1]}/'
CT = dict(phone='+998911112233', email='school@example.uz', tg='example_school', tg2='example_counsellor', hot='+998712223344', form='11111111-2222-3333-4444-555555555555',
          addr=dict(kaa='Úlgi kóshesi, 1-úy, Kegeyli qalası', en='1 Example Street, Kegeyli town', uz='Namuna ko‘chasi, 1-uy, Kegeyli shahri', ru='г. Кегейли, ул. Примерная, д. 1'),
          lat='42.77', lng='59.61', map='', to='17:00', days='sat', **{'from': '08:30'})
AD = dict(open='2027-05-15', close='2027-06-04', official=True, test='', test_to='', result='', official2=False, apply='https://ariza.piima.uz', mygov='https://my.gov.uz/oz/service/1')
# a small copy of si_desk of sql/208 (its rules are tested in tests/rls/208-site-info.sql)
RPC = r"""(function(){const D=window.__SI={sent:[],i:window.__SEED,log:[]};let n=0;const now='2026-12-26T06:30:00Z',C=x=>JSON.parse(JSON.stringify(x));
for(const s of ['contact','admission'])D.log.push({id:++n,section:s,at:'2026-12-20T05:00:00Z',by:'',data:C(D.i[s].data)});
window.__RPCFN={menu_counts:()=>({}),si_desk:({p_action:a,p_req:q})=>{q=C(q||{});D.sent.push([a,q]);
if(window.__FAIL==='setup')return{__error:{code:'PGRST202',message:'Could not find the function public.si_desk'}};if(window.__FAIL)return{ok:false,error:window.__FAIL};
if(a==='save'){const x=D.i[q.section];if(window.__BAD){const e=window.__BAD;window.__BAD=null;return{ok:false,error:e}}if(q.rev!==x.rev)return{ok:false,error:'changed'};
x.data=q.data;x.rev++;x.at=now;x.by='Admin Úlgi';D.log.unshift({id:++n,section:q.section,at:now,by:x.by,data:C(q.data)})}
return{ok:true,info:C(D.i),log:C(D.log)}}}})();"""
def portal(br, h='', lang='kaa', role='admin', width=1280, height=860, ct=None, ad=None, fail=None, scheme='light', build=True, dpr=1, now='2026-12-26T06:30:00Z', online=(1, 1)):
    ctx = br.new_context(viewport={'width': width, 'height': height}, color_scheme=scheme, service_workers='block', device_scale_factor=dpr, timezone_id='America/New_York'); errs = []; calls = []; st = {'on': online}
    ctx.add_init_script("Object.defineProperty(window,'KQSNOW',{value:null})")
    def fn(r):
        if r.request.method == 'OPTIONS': return r.fulfill(status=200, headers={'access-control-allow-origin': '*', 'access-control-allow-headers': '*'})
        b = r.request.post_data_json; calls.append(b); h = {'access-control-allow-origin': '*'}
        return r.fulfill(json={'ok': True}, headers=h) if build else r.fulfill(status=503, json={'ok': False, 'code': 'no_token'}, headers=h)
    ctx.route('**/functions/v1/**', fn); ctx.route('**/supabase-js*', lambda r: r.fulfill(body=FAKE, content_type='text/javascript')); ctx.route('https://maps.google.com/**', lambda r: r.fulfill(body='<body style="margin:0;background:#dfe8e3">', content_type='text/html'))
    ctx.route('**/portal/data/site-info.json*', lambda r: r.fulfill(json={'contact': {'rev': st['on'][0]}, 'admission': {'rev': st['on'][1]}}) if st['on'] else r.fulfill(status=404))
    seed = {'contact': dict(data={**CT, **(ct or {})}, rev=1, at='2026-12-20T05:00:00Z', by=''), 'admission': dict(data={**AD, **(ad or {})}, rev=1, at='2026-12-20T05:00:00Z', by='')}
    ctx.add_init_script(f"window.__ROLE={json.dumps(role)};window.__SEED={json.dumps(seed)};window.__FAIL={json.dumps(fail)};window.__DATA={{}};localStorage.setItem('portal-lang',{json.dumps(lang)});"); ctx.add_init_script(RPC)
    p = ctx.new_page(); p.set_default_timeout(5000); p.clock.install(time=now); p.on('pageerror', lambda e: errs.append(str(e))); p.goto(SITE + 'portal/siteinfo.html' + h); p.clock.run_for(1500); p.wait_for_timeout(400); p.st = st; return ctx, p, errs, calls
wide = lambda p: p.evaluate('document.documentElement.scrollWidth > innerWidth')
sent = lambda p: [q for n, q in p.evaluate('__SI.sent') if n == 'save']
txt = lambda p, s: ' '.join(p.inner_text(s).split())
def yes(p): p.click('#bSave'); p.wait_for_selector('.sif-dlg'); p.click('.sif-dlg button[type=submit]'); p.wait_for_timeout(300)

def main(br):
    # ---- contact details
    c, p, errs, calls = portal(br)
    ok(p.locator('#nav a[href="siteinfo.html"]').count() > 0, 'in the menu'); ok(p.input_value('#f_phone') == '+998 91 111 22 33' and p.is_disabled('#bSave') and 'usınday' in txt(p, '#state'), 'the saved details are shown, nothing to save: ' + txt(p, '#state'))
    p.fill('#f_phone', '90 123-45-67'); p.press('#f_phone', 'Tab'); ok(p.input_value('#f_phone') == '+998 90 123 45 67', 'a phone typed any way is put in order')
    ok('+998 90 123 45 67' in txt(p, '.sif-foot .new') and p.locator('.sif-q .new').count() == 1, 'the preview shows it, marked')
    p.fill('#f_tg', 'https://t.me/new_school'); p.press('#f_tg', 'Tab'); ok(p.input_value('#f_tg') == 'new_school', 'a pasted Telegram link becomes the name')
    p.fill('[data-a=ru]', 'г. Кегейли, ул. Новая, д. 2'); ok(p.get_attribute('[data-pl=ru]', 'aria-pressed') == 'true' and 'Новая' in txt(p, '.sif-foot'), 'the preview goes to the language being typed')
    p.click('.snw-kinds label:nth-child(2)'); p.fill('#f_to', '18:00'); ok('пн–пт' in txt(p, '.sif-foot') and '08:30–18:00' in txt(p, '.sif-foot'), 'office hours: ' + txt(p, '.sif-foot'))
    ok('5' in txt(p, '#nCh') and p.is_visible('#bUndo'), 'the changes are counted: ' + txt(p, '#nCh')); p.screenshot(path=f'{OUT}/contact.png', full_page=True)
    p.click('[data-tab=admission]'); p.click('[data-tab=contact]'); ok(p.input_value('#f_to') == '18:00', 'changing the tab keeps what was typed')
    p.click('#bSave'); p.wait_for_selector('.sif-diff'); d = txt(p, '.sif-diff'); ok('+998 91 111 22 33' in d and '+998 90 123 45 67' in d and p.locator('.sif-diff div').count() == 5 and p.is_visible('.sif-paper'), 'before saving: what was and what will be'); p.screenshot(path=f'{OUT}/check.png')
    p.click('.sif-dlg [data-x]'); ok(not sent(p), 'cancel saves nothing')
    p.evaluate("window.__BAD='addr_ru'"); yes(p); ok(p.get_attribute('#f_addr_ru', 'aria-invalid') == 'true' and p.input_value('#f_to') == '18:00', 'an error points at its field, nothing is lost'); p.fill('[data-a=ru]', 'г. Кегейли, ул. Новая, д. 22')
    yes(p); s = sent(p)[-1]; ok(s['section'] == 'contact' and s['rev'] == 1 and s['data']['lat'] == '42.77' and 'point' not in s['data'] and s['data']['days'] == 'fri', 'saved with the number of the version'); ok(calls == [{'action': 'build_site'}], 'the website build is started')
    ok(p.locator('.sif-st-going').count() == 1 and p.is_disabled('#bSave'), 'state: ' + txt(p, '#state')); p.st['on'] = (2, 1); p.clock.run_for(31000); p.wait_for_timeout(300); p.clock.run_for(100); ok(p.locator('.sif-st-on').count() == 1, 'and it says when the change is online: ' + txt(p, '#state'))
    p.click('#bHist'); p.wait_for_selector('.snw-hist'); ok(p.locator('.snw-hist li').count() == 2, 'history'); p.screenshot(path=f'{OUT}/history.png'); p.click('[data-h="1"]'); p.wait_for_timeout(100); ok(p.input_value('#f_phone') == '+998 91 111 22 33' and p.is_enabled('#bSave'), 'an older version comes back into the form'); p.click('#bUndo'); ok(p.input_value('#f_phone') == '+998 90 123 45 67', 'undo'); ok(not errs, f'no errors {errs}'); c.close()
    # ---- the point
    c, p, errs, _ = portal(br); p.fill('#f_point', 'abc'); p.clock.run_for(600); ok(p.locator('.sif-map iframe').count() == 0, 'a wrong point shows no map'); p.fill('#f_point', '(42.7648889, 59.6231389)'); p.clock.run_for(600); ok('42.764889,59.623139' in p.get_attribute('.sif-map iframe', 'src'), 'the map follows the point'); c.close()
    # ---- admission
    c, p, errs, calls = portal(br, '#admission', lang='en')
    ok('late June' in txt(p, '.sif-steps') and '15 May – 4 June 2027' in txt(p, '.sif-adm') and '140' in txt(p, '.sif-u'), 'before opening: ' + txt(p, '.sif-adm')); ok(txt(p, '#long').startswith('21') or '21' in txt(p, '#long'), 'length: ' + txt(p, '#long'))
    ok(p.locator('.sif-line li').count() == 5 and p.locator('.sif-line .no').count() == 2 and p.is_disabled('#f_official2'), 'the line of dates: ' + txt(p, '.sif-line'))
    p.fill('#f_test', '2027-06-28'); p.fill('#f_test_to', '2027-06-30'); p.fill('#f_result', '2027-07-15'); ok('28–30 June 2027 *' in txt(p, '.sif-adm') and p.locator('.sif-line .no').count() == 0, 'test and results appear, marked as expected'); p.click('label:has(#f_official2)'); ok('*' not in txt(p, '.sif-adm'), 'official dates have no star')
    p.click('[data-ph=o]'); ok('open' in txt(p, '.sif-adm h3').lower(), 'preview while open'); p.click('[data-ph=c]'); ok(p.locator('.sif-strip').count() == 0 and 'closed' in txt(p, '.sif-adm'), 'preview after closing: ' + txt(p, '.sif-adm')); p.click('[data-ph=b]'); p.screenshot(path=f'{OUT}/admission.png', full_page=True)
    p.fill('#f_close', '2027-05-01'); ok(p.locator('.sif-line').count() == 0 and p.locator('.sif-adm').count() == 0, 'closing before opening: no preview'); p.fill('#f_close', '2027-06-05')
    yes(p); s = sent(p)[-1]; ok(s['section'] == 'admission' and s['data']['test_to'] == '2027-06-30' and s['data']['official2'] is True, 'saved'); ok(not errs, f'no errors {errs}'); c.close()
    # ---- a year later: next year with one press; no build key
    c, p, errs, _ = portal(br, '#admission', now='2027-08-20T06:30:00Z', build=False, online=None)
    ok(p.locator('.sif-over').count() == 1, 'after the season the page offers the next year'); p.screenshot(path=f'{OUT}/next-year.png'); p.click('#bNext'); ok(p.input_value('#f_open') == '2028-05-15' and not p.is_checked('#f_official'), 'dates of the next year, not official yet')
    yes(p); ok(p.locator('.sif-st-night').count() == 1, 'the build cannot be started: ' + txt(p, '#state')); c.close()
    # ---- school time, not the time of the computer: 20:30 UTC on 14 May is already 15 May in Kegeyli
    c, p, _, _ = portal(br, '#admission', now='2027-05-14T20:30:00Z'); ok(p.locator('.sif-now-now').count() == 1, 'opening day by Tashkent time'); c.close()
    # ---- who may
    c, p, _, _ = portal(br, role='teacher'); ok('dashboard' in p.url, 'a teacher cannot open it'); c.close()
    for f in ('setup', 'rights'): c, p, errs, _ = portal(br, fail=f); ok(p.locator('#form').count() == 0 and not errs, f + ': ' + txt(p, '#view')); c.close()
    # ---- languages, phone, dark
    for l in ('kaa', 'en', 'uz', 'ru'):
        for h in ('#contact', '#admission'):
            c, p, errs, _ = portal(br, h, lang=l, width=390); ok(not wide(p) and not errs and 'sif_' not in p.inner_text('body') and 'undefined' not in p.inner_text('body'), f'phone {l} {h}'); p.screenshot(path=f'{OUT}/phone-{l}-{h[1:]}.png', full_page=True)
            p.click('#bSee'); ok(p.is_visible('.snw-pv') and not wide(p), 'phone preview'); p.screenshot(path=f'{OUT}/phone-pv-{l}-{h[1:]}.png', full_page=True); c.close()
    for h in ('#contact', '#admission'): c, p, _, _ = portal(br, h, scheme='dark'); p.screenshot(path=f'{OUT}/dark-{h[1:]}.png', full_page=True); c.close()

if __name__ == '__main__':
    with sync_playwright() as pw:
        br = pw.chromium.launch(**({'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}))
        main(br); br.close()
    print('ALL PASS' if not problems else f'{len(problems)} FAIL'); sys.exit(bool(problems))
