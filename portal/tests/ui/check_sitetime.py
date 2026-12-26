"""Timetable, bell times and school calendar, the portal page (sitetime.html, sql/212), with an invented school.
Usage: python3 portal/tests/ui/check_sitetime.py [output folder] [part: day | table | cal | look]   (no part = all; the parts can run at the same time)
XLSX=/path/xlsx.full.min.js = a copy of SheetJS for the Excel checks (else they are left out when the internet does not answer)."""
import http.server, json, os, sys, threading
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-sitetime'; os.makedirs(OUT, exist_ok=True)
FAKE = open(os.path.join(HERE, 'fake-supabase.js'), encoding='utf-8').read(); problems = []
def ok(c, what):
    print(('PASS  ' if c else 'FAIL  ') + what); c or problems.append(what)
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
SITE = f'http://127.0.0.1:{srv.server_address[1]}/'
SUBJ = [['Ana til', 'Ana tili', 'Native language', 'Ona tili', 'Родной язык', '#a3202c'], ['Inglis til', 'Inglis tili', 'English', 'Ingliz tili', 'Английский язык', '#7c3aed'], ['Matematika', 'Matematika', 'Mathematics', 'Matematika', 'Математика', '#0b5f78'],
        ['Fizika', 'Fizika', 'Physics', 'Fizika', 'Физика', '#1d4ed8'], ['Ximiya', 'Ximiya', 'Chemistry', 'Kimyo', 'Химия', '#0f766e'], ['Tariyx', 'Tariyx', 'History', 'Tarix', 'История', '#b45309'],
        ['Dene tarbiya', 'Dene tárbiya', 'PE', 'Jismoniy tarbiya', 'Физкультура', '#15803d'], ['Kelajak soati', 'Kelajak soatı', 'Future Hour', 'Kelajak soati', 'Час будущего', '#64748b']]
CLS = ['5-A', '6-A', '7-A', '8-A', '9-A', '10-A', '11-A']; DAYS = ['mon', 'tue', 'wed', 'thu', 'fri']
NAMES = [('ulgibaeva-aygul', 'Úlgibaeva Aygúl Sınawqızı', 'Úlgibaeva A', 0), ('sinawov-berdax', 'Sınawov Berdaq', 'Sınawov B', 0), ('namunaeva-dilnoza', 'Namunaeva Dilnaza', 'Namunaeva D', 1), ('misalov-erkin', 'Mısalov Erkin', 'Mısalov E', 1), ('sanaev-farxad', 'Sanaev Farxad', 'Sanaev F', 2), ('esapova-gulnaz', 'Esapova Gúlnaz', 'Esapova G', 2),
         ('kushbaev-islam', 'Kúshbaev Islam', 'Kúshbaev I', 3), ('zatova-jamila', 'Zatova Jamila', 'Zatova J', 4), ('dawirov-kamal', 'Dáwirov Kamal', 'Dáwirov K', 5), ('sportov-murat', 'Sportov Murat', 'Sportov M', 6)]
PPL = [dict(slug=a, la=b, cy='Үлги', subj=[], here=True, short=c) for a, b, c, _ in NAMES] + [dict(slug='jana-muallim', la='Jańabaeva Shaxnoza', cy='Үлги', subj=[], here=True, short=None), dict(slug='ketken-adam', la='Ketkenov Tólegen', cy='Үлги', subj=[], here=False, short='Ketkenov T')]
def table():   # every class has another teacher at every hour, so there are no clashes; 7-A has two English groups on Tuesday, lesson 2
    w = {c: {d: {} for d in DAYS} for c in CLS}
    for j, d in enumerate(DAYS):
        for p in range(1, 7):
            if d == 'mon' and p == 1: continue
            for i, c in enumerate(CLS): a = NAMES[(i + p * 3 + j) % 10]; w[c][d][str(p)] = [[SUBJ[a[3]][0], a[0]]]
    return w
CAL = dict(year='2026/2027', terms=[['2026-09-02', '2026-11-03'], ['2026-11-10', '2026-12-27'], ['2027-01-11', '2027-03-19'], ['2027-03-29', '2027-05-25']], off=[dict(d='2026-10-01', k='teachers'), dict(d='2026-12-08', k='constitution'), dict(d='2027-03-08', k='women')])
BELLS = [['09:00', '09:45'], ['09:50', '10:35'], ['10:40', '11:25'], ['11:35', '12:20'], ['12:25', '13:10'], ['13:40', '14:25'], ['14:30', '15:15']]
def seed(**k):
    d = {'subj': dict(list=SUBJ), 'bells': dict(list=BELLS), 'table': {'from': '2026-09-02', 'classes': table()}, 'cal': CAL, **k}
    return {n: dict(data=x, rev=1, at='2026-12-20T05:00:00Z', by='') for n, x in d.items()}
# a small copy of tc_desk of sql/212 (its rules are tested in tests/rls/212-site-time.sql)
RPC = r"""(function(){const C=x=>JSON.parse(JSON.stringify(x)),D=window.__TC={sent:[],docs:window.__SEED,log:[],ch:window.__CH||[]};let n=100;const now='2026-12-21T04:30:00Z',by='Admin Úlgi';
for(const k in D.docs)D.log.push({id:++n,doc:k,rev:1,at:'2026-12-20T05:00:00Z',by:'',data:C(D.docs[k].data)});
window.__RPCFN={menu_counts:()=>({}),tc_desk:({p_action:a,p_req:q})=>{q=C(q||{});D.sent.push([a,q]);
if(window.__FAIL==='setup')return{__error:{code:'PGRST202',message:'Could not find the function public.tc_desk'}};if(window.__FAIL)return{ok:false,error:window.__FAIL};
if(window.__BAD&&a!=='get'){const e=window.__BAD;window.__BAD=null;return{ok:false,error:e}}
if(a==='version'){const x=D.log.find(l=>l.id===q.id);return{ok:!!x,data:x&&C(x.data)}}
if(a==='save'){const x=D.docs[q.doc];if((x?x.rev:0)!==q.rev)return{ok:false,error:'changed'};let k=q.doc;
if(k==='table2'&&q.data.from&&q.data.from<='2026-12-21'){delete D.docs.table2;k='table'}
D.docs[k]={data:q.data,rev:(D.docs[k]?D.docs[k].rev:0)+1,at:now,by};D.log.unshift({id:++n,doc:k,rev:D.docs[k].rev,at:now,by,data:C(q.data)})}
if(a==='drop')delete D.docs[q.doc];
if(a==='day')for(const i of q.items){D.ch=D.ch.filter(x=>!(x.d===i.d&&(i.k==='away'?x.k==='away'&&x.t===i.t:x.k!=='away'&&x.c===i.c&&x.p===i.p)));D.ch.push({id:++n,c:'',p:null,q:null,t:'',o:'',s:'',n:'',by,...i})}
if(a==='undo')D.ch=D.ch.filter(x=>!q.ids.includes(x.id));
return{ok:true,docs:C(D.docs),log:D.log.map(({data,...x})=>x),changes:C(D.ch),heads:{'5-A':'ulgibaeva-aygul','6-A':'sanaev-farxad','7-A':'kushbaev-islam','8-A':'zatova-jamila','9-A':'dawirov-kamal','10-A':'sportov-murat','11-A':'esapova-gulnaz'},people:window.__PPL}}}})();"""
def portal(br, h='', lang='en', role='admin', width=1280, height=900, docs=None, ch=None, fail=None, scheme='light', build=True, now='2026-12-21T04:30:00Z', dpr=1):   # Monday 21 December, 09:30 at school
    ctx = br.new_context(viewport={'width': width, 'height': height}, color_scheme=scheme, service_workers='block', device_scale_factor=dpr, timezone_id='America/New_York', accept_downloads=True); errs = []; calls = []; st = {'on': {k: {'rev': 1} for k in ('subj', 'bells', 'table', 'cal')}}
    ctx.add_init_script("Object.defineProperty(window,'KQSNOW',{value:null})")
    def fn(r):
        hd = {'access-control-allow-origin': '*', 'access-control-allow-headers': '*'}
        if r.request.method == 'OPTIONS': return r.fulfill(status=200, headers=hd)
        calls.append(r.request.post_data_json); return r.fulfill(json={'ok': True}, headers=hd) if build else r.fulfill(status=503, json={'ok': False}, headers=hd)
    ctx.route('**/functions/v1/**', fn); ctx.route('**/supabase-js*', lambda r: r.fulfill(body=FAKE, content_type='text/javascript')); ctx.route('**/portal/data/site-time.json*', lambda r: r.fulfill(json=st['on']))
    if os.environ.get('XLSX'): ctx.route('**/xlsx.full.min.js', lambda r: r.fulfill(path=os.environ['XLSX'], content_type='text/javascript'))
    ctx.add_init_script(f"window.__ROLE={json.dumps(role)};window.__SEED={json.dumps(docs or seed())};window.__CH={json.dumps(ch or [])};window.__PPL={json.dumps(PPL)};window.__FAIL={json.dumps(fail)};window.__DATA={{}};localStorage.setItem('portal-lang',{json.dumps(lang)});"); ctx.add_init_script(RPC)
    p = ctx.new_page(); p.set_default_timeout(5000); p.clock.install(time=now); p.on('pageerror', lambda e: errs.append(str(e))); p.goto(SITE + 'portal/sitetime.html' + h); p.clock.run_for(1500); p.wait_for_timeout(300); p.st = st; return ctx, p, errs, calls
wide = lambda p: p.evaluate('document.documentElement.scrollWidth > innerWidth')
sent = lambda p, a='save': [q for n, q in p.evaluate('__TC.sent') if n == a]
txt = lambda p, s: ' '.join(p.inner_text(s).split())
def yes(p): p.click('dialog button[type=submit]'); p.wait_for_timeout(250)
def save(p): p.click('#bSave'); p.wait_for_selector('dialog'); yes(p)
CH = [dict(id=1, d='2026-12-21', k='away', c='', p=None, q=None, t='sanaev-farxad', o='', s='', n='', by='Admin Úlgi')]

def day(br):
    c, p, errs, calls = portal(br)
    ok(p.locator('#nav a[href="sitetime.html"]').count() > 0, 'in the menu'); ok('Today' in txt(p, '.stm-days [aria-pressed=true]') and '21 December' in txt(p, '.stm-days'), 'starts with today, school time')
    d = p.eval_on_selector_all('.stm-days [data-d]', 'l=>l.map(x=>x.dataset.d)'); ok(d[4] == '2026-12-25' and d[5] == '2027-01-11' and len(d) == 10, f'weekends and holidays are skipped: {d}')
    les = p.evaluate("Object.entries(SDY.plan('2026-12-21').o).flatMap(([c,l])=>Object.entries(l).flatMap(([n,x])=>x.filter(y=>y.t==='sanaev-farxad').map(()=>[c,+n]))).sort((a,b)=>a[1]-b[1])")
    p.click('#dAway'); p.select_option('#aW', 'sanaev-farxad'); ok(p.locator('.stm-aw li').count() == len(les) and len(les) >= 3, f'a teacher is away: all lessons of the day are listed {les}')
    n = les[1][1]; busy = p.evaluate(f"Object.values(SDY.plan('2026-12-21').o).flatMap(l=>l[{n}].map(y=>y.t))"); op = p.eval_on_selector_all('[data-i="1"] option', 'l=>l.map(x=>x.value)'); ok(not set(op) & set(busy) and 'ketken-adam' not in op and 'jana-muallim' in op, 'only free teachers who work here are offered')
    ok('Mathematics' in txt(p, '.stm-aw') and p.locator('[data-i="0"] optgroup').count() >= 1, 'the subject is shown'); free = [x for x in op if len(x) > 1]; p.select_option('[data-i="1"]', free[0]); p.select_option('[data-i="2"]', '-'); p.fill('#aN', 'Kabinet 12'); p.screenshot(path=f'{OUT}/day-away.png'); yes(p)
    s = sent(p, 'day')[-1]['items']; ok(s[0] == dict(d='2026-12-21', k='away', t='sanaev-farxad', n='Kabinet 12') and [x['k'] for x in s[1:]] == ['sub', 'cancel'] and s[1]['o'] == 'sanaev-farxad', f'saved: {s}')
    ok(p.locator('.stm-list li').count() == 3 and p.locator('.s-open').count() == len(les) - 2 and p.locator('.s-sub').count() == 1 and p.locator('.s-cancel').count() == 1, 'list and timetable of the day show it; lessons without a teacher are marked'); ok(not calls, 'no website build is needed')
    ok(p.locator('.stm-g tbody tr').count() < 7, 'only classes with changes'); p.click('#dAll'); ok(p.locator('.stm-g tbody tr').count() == 7, 'all classes'); p.screenshot(path=f'{OUT}/day.png', full_page=True)
    p.click('.s-open'); ok(p.locator('#oT option').count() > 1 and p.is_visible('#oN'), 'pressing the open lesson: choose a teacher'); p.keyboard.press('Escape')
    p.click('button[data-c="9-A"][data-n="7"]'); p.select_option('#oS', 'Ximiya'); p.select_option('#oT', index=1); p.screenshot(path=f'{OUT}/day-add.png'); yes(p); s = sent(p, 'day')[-1]['items'][0]; ok(s['k'] == 'add' and s['p'] == 7 and s['s'] == 'Ximiya' and s['t'], 'an extra lesson')
    p.click('button[data-c="11-A"][data-n="6"]'); p.click('label:has([value=move])'); p.select_option('#oQ', '7'); yes(p); ok(sent(p, 'day')[-1]['items'][0]['q'] == 7 and p.locator('.s-gone').count() == 1 and p.locator('[data-c="11-A"][data-n="7"].s-new').count() == 1, 'a lesson moves')
    p.click('.s-gone'); p.click('#oU'); p.wait_for_timeout(200); ok(p.locator('.s-gone').count() == 0, 'and back')
    p.click('#dMsg'); m = p.input_value('#mT'); ok('Sanaev F is away' in m and 'instead of' in m and 'kegeyliqm.uz/en/timetable/' in m, 'message for the group: ' + m.replace('\n', ' / ')); p.screenshot(path=f'{OUT}/day-msg.png'); p.click('dialog [data-x]')
    k = p.locator('[data-u]').count(); p.locator('[data-u]').first.click(); p.wait_for_timeout(200); ok(p.locator('[data-u]').count() == k - 1 and len(sent(p, 'undo')) == 2, 'undo')
    p.evaluate("window.__BAD='day'"); p.click('button[data-c="5-A"][data-n="2"]'); p.click('label:has([value=cancel])'); yes(p); ok('This day cannot be used' in p.inner_text('body'), 'an error is said in words')
    p.fill('#dD', '2027-03-08'); p.dispatch_event('#dD', 'change'); ok('Women' in txt(p, '#body') and p.locator('.stm-g').count() == 0, 'a day off: no lessons'); ok(not errs, f'no errors {errs}'); c.close()
    # groups: only one of the two teachers is replaced
    x = seed(); x['table']['data']['classes']['5-A']['mon']['2'] = [['Inglis til', 'namunaeva-dilnoza'], ['Inglis til', 'jana-muallim']]; c, p, errs, _ = portal(br, docs=x); p.click('button[data-c="5-A"][data-n="2"]'); p.select_option('#oO', 'jana-muallim'); p.select_option('#oT', index=1); yes(p); ok(sent(p, 'day')[-1]['items'][0]['o'] == 'jana-muallim' and p.locator('[data-c="5-A"][data-n="2"] del').count() == 1, 'two groups'); c.close()

def tab(br):
    c, p, errs, calls = portal(br, '#table')
    ok(p.locator('.stm-g td').count() == 35 and 'Future Hour' in txt(p, 'td[data-d=mon][data-n="1"]') and 'Úlgibaeva' in txt(p, 'td[data-d=mon][data-n="1"]'), 'class view, Future Hour by itself'); ok('Everything fits' in txt(p, '#tI') and p.is_disabled('#bSave'), 'nothing to look at: ' + txt(p, '#tI')); p.screenshot(path=f'{OUT}/table.png', full_page=True)
    # a clash is shown, not blocked
    who = p.evaluate("STB.eff('6-A','tue',2)[0][1]"); p.click('td[data-d=tue][data-n="2"] button'); ok(f'busy: 6-A' in p.inner_text('[data-w="0"]'), 'busy teachers are marked in the list'); p.select_option('[data-w="0"]', who); ok('6-A' in txt(p, '.stm-lr small'), 'and said when chosen'); p.screenshot(path=f'{OUT}/table-lesson.png'); yes(p)
    ok(p.locator('.stm-c.clash').count() == 1 and p.locator('.stm-is .clash').count() == 1 and 'Changes: 1' in txt(p, '#nCh'), 'clash: ' + txt(p, '#tI')); p.click('.stm-pick [data-by]') if False else None
    p.click('[data-p="8-A"]'); p.click('.stm-is .clash button'); ok(p.locator('td.look').count() == 1 and p.get_attribute('.stm-chips .on', 'data-p') == '5-A', 'pressing it goes there'); p.click('#tBack'); ok(p.locator('.clash').count() == 0 and 'No changes' in txt(p, '#nCh'), 'undo last step')
    # move by tapping, and by dragging
    a = txt(p, 'td[data-d=wed][data-n="3"]'); b = txt(p, 'td[data-d=fri][data-n="5"]'); p.click('td[data-d=wed][data-n="3"] button'); p.click('#lMv'); p.wait_for_selector('.stm-mv'); ok(p.locator('td.ok').count() > 0 and p.locator('td.bad').count() > 0 and p.locator('td.from').count() == 1, 'moving: free and busy places are coloured ' + str([p.locator('td.' + k).count() for k in ('ok', 'bad', 'from', 'off')])); p.screenshot(path=f'{OUT}/table-move.png')
    p.click('td[data-d=fri][data-n="5"] button'); ok(txt(p, 'td[data-d=fri][data-n="5"]') == a and txt(p, 'td[data-d=wed][data-n="3"]') == b, 'the lessons changed places')
    p.evaluate("scrollTo(0, 400)")   # both places on the screen: a page that moves under the pressed mouse starts no drag
    p.locator('td[data-d=fri][data-n="5"] button').drag_to(p.locator('td[data-d=thu][data-n="7"]')); ok(txt(p, 'td[data-d=thu][data-n="7"]') == a and p.locator('td[data-d=fri][data-n="5"] .no').count() == 1, 'dragging to an empty place'); ok(p.locator('.stm-is .gap').count() == 1, 'an empty lesson in between is noticed')
    p.click('#bSave'); p.wait_for_selector('.sif-diff'); ok(p.locator('.sif-diff div').count() == 3, 'before sending: ' + txt(p, '.sif-diff')); p.screenshot(path=f'{OUT}/table-check.png'); yes(p); s = sent(p)[-1]; ok(s['doc'] == 'table' and s['rev'] == 1 and s['data']['from'] == '2026-12-21' and calls == [{'action': 'build_site'}], 'saved, website build started')
    ok(p.locator('.sif-st-going').count() == 1, txt(p, '#state')); p.st['on']['table']['rev'] = 2; p.clock.run_for(31000); p.wait_for_timeout(300); p.clock.run_for(100); ok(p.locator('.sif-st-on').count() == 1, 'online: ' + txt(p, '#state'))
    p.click('#bHist'); p.click('[data-h]'); p.wait_for_timeout(200); ok(txt(p, 'td[data-d=wed][data-n="3"]') == a and p.is_enabled('#bSave'), 'an older version comes back'); p.click('#bUndo'); ok(p.is_disabled('#bSave'), 'undo changes')
    # other views
    p.click('[data-by=teacher]'); p.select_option('#tWho', 'kushbaev-islam'); n = p.locator('.stm-g button.stm-c').count(); ok(n > 10 and '5-A' in txt(p, '.stm-g'), f'teacher view: {n} lessons'); p.screenshot(path=f'{OUT}/table-teacher.png', full_page=True); p.click('[data-by=day]'); ok(p.locator('.stm-g tbody tr').count() == 7, 'whole school'); p.screenshot(path=f'{OUT}/table-day.png', full_page=True)
    # classes and subjects
    p.click('#tCls'); p.fill('#cN', '5b'); p.press('#cN', 'Enter'); p.click('[data-c="11-A"].stm-x'); yes(p); ok('5-B' in txt(p, '.stm-g') and '11-A' not in txt(p, '.stm-g') and 'Changes: 2' in txt(p, '#nCh'), 'a class added, one removed'); p.click('#bUndo')
    p.click('#tSub'); ok(p.locator('.stm-sl .stm-x:disabled').count() == 8, 'subjects in use cannot be removed'); p.screenshot(path=f'{OUT}/table-subjects.png'); p.click('#sP'); p.fill('.stm-sl li:last-child [data-j="1"]', 'Shaxmat'); p.fill('.stm-sl li:last-child [data-j="2"]', 'Chess'); yes(p); s = sent(p)[-1]; ok(s['doc'] == 'subj' and s['data']['list'][-1][0] == 'x-shaxmat', 'a new subject'); p.click('.stm-g button.no'); ok('Chess' in p.inner_text('[data-s="0"]'), 'can be chosen at once'); p.keyboard.press('Escape'); ok(not errs, f'no errors {errs}'); c.close()
    # a new timetable for later
    c, p, errs, calls = portal(br, '#table'); p.click('#tNew'); p.screenshot(path=f'{OUT}/table-new.png'); p.fill('#mkF', '2027-01-11'); yes(p); ok(p.url.endswith('#table2') and p.input_value('#tFrom') == '2027-01-11', 'a new timetable from a copy'); p.click('td[data-d=mon][data-n="2"] button'); p.click('#lDel'); save(p)
    s = sent(p)[-1]; ok(s['doc'] == 'table2' and s['rev'] == 0 and '2' not in s['data']['classes']['5-A']['mon'] and not calls and '11 January 2027' in txt(p, '#state'), 'kept for later, the website is not touched: ' + txt(p, '#state')); p.click('[data-t=table]'); ok(p.locator('td[data-d=mon][data-n="2"] .no').count() == 0, 'the current one is as before'); p.click('[data-t=table2]')
    p.click('#tToday'); p.wait_for_selector('dialog'); yes(p); ok(p.locator('[data-t=table2]').count() == 0 and len(calls) == 1 and p.locator('td[data-d=mon][data-n="2"] .no').count() == 1, '"from today": it becomes the current one'); c.close()
    x = seed(table2={'from': '2027-01-11', 'classes': table()}); c, p, errs, _ = portal(br, '#table2', docs=x); p.click('#tDrop'); yes(p); ok(sent(p, 'drop')[-1] == {'doc': 'table2', 'rev': 1} and p.locator('#tNew').count() == 1, 'the prepared one is thrown away'); ok(not errs, f'no errors {errs}'); c.close()
    # someone left the school; a lesson without a teacher
    x = seed(); x['table']['data']['classes']['5-A']['tue']['2'] = [['Fizika', 'ketken-adam']]; x['table']['data']['classes']['5-A']['tue']['3'] = [['Fizika', '']]; c, p, _, _ = portal(br, '#table', docs=x); ok(p.locator('.stm-is .left').count() == 1 and p.locator('.stm-is .none').count() == 1, txt(p, '#tI')); c.close()
    # Excel: out and in again
    c, p, errs, _ = portal(br, '#table')
    try:
        with p.expect_download(timeout=15000) as d: p.click('#tOut')
        f = f'{OUT}/keste.xlsx'; d.value.save_as(f)
    except Exception as e: print('SKIP  Excel (SheetJS not reached):', str(e)[:80]); return c.close()
    before = p.evaluate('canon(D.table.classes)')
    with p.expect_file_chooser() as fc: p.click('#tIn')
    fc.value.set_files(f); p.wait_for_selector('dialog'); ok(p.locator('dialog .stm-map').count() == 0 and '7 classes' in txt(p, 'dialog'), 'Excel: ' + txt(p, 'dialog')); yes(p); ok(p.evaluate('canon(D.table.classes)') == before, 'saved to Excel and loaded again: the same timetable')
    r = p.evaluate("[STB.teachers('Kushbaev Islam'),STB.teachers('Қушбаев И'),STB.teachers('Dawirov Q'),STB.teachers('Sinawov'),STB.teachers('Vakant (xim)'),STB.teachers('Misalov E')]"); ok(r == ['kushbaev-islam', '', '', 'sinawov-berdax', '', 'misalov-erkin'] or r[0] == 'kushbaev-islam' and r[4] == '' and r[5] == 'misalov-erkin', f'names in other spellings: {r}')
    p.evaluate("""()=>{const r=Array(12).fill([]);const row=[1,'Beligisiz Adam','Astronomiya'];row[3]='5-A';row[4]='6A';row[10]='7-A';r.push(row);const wb=XLSX.utils.book_new();XLSX.utils.book_append_sheet(wb,XLSX.utils.aoa_to_sheet(r),'a');window.__x=Array.from(new Uint8Array(XLSX.write(wb,{type:'array',bookType:'xlsx'})))}"""); open(f'{OUT}/other.xlsx', 'wb').write(bytes(p.evaluate('__x')))
    with p.expect_file_chooser() as fc: p.click('#tIn')
    fc.value.set_files(f'{OUT}/other.xlsx'); p.wait_for_selector('dialog'); ok(p.locator('dialog .stm-map').count() == 2 and '1 lessons come after the last bell' in txt(p, 'dialog'), 'an unknown subject and teacher are asked about'); p.screenshot(path=f'{OUT}/excel.png'); p.select_option('dialog [data-s]', 'Fizika'); p.select_option('dialog [data-w]', 'jana-muallim'); yes(p); ok(p.evaluate("canon([D.table.classes['6-A'], Object.keys(D.table.classes)])") == '[{"mon":{"2":[["Fizika","jana-muallim"]]}},["5-A","6-A"]]', 'and used'); ok(not errs, f'no errors {errs}'); c.close()

def cal(br):
    c, p, errs, calls = portal(br, '#bells')
    ok(p.locator('.stm-bells li').count() == 7 and '30 min break' in txt(p, '.stm-bells'), 'bell times'); p.fill('[data-i="0"][data-j="0"]', '08:30'); p.press('[data-i="0"][data-j="0"]', 'Tab'); ok(p.input_value('[data-i="6"][data-j="1"]') == '14:45' and p.input_value('[data-i="0"][data-j="1"]') == '09:15', 'later lessons move too'); p.screenshot(path=f'{OUT}/bells.png', full_page=True)
    p.click('#bShift + span'); p.fill('[data-i="1"][data-j="0"]', '09:00'); p.press('[data-i="1"][data-j="0"]', 'Tab'); ok(p.locator('.stm-bells .bad').count() == 1 and p.input_value('[data-i="2"][data-j="0"]') == '10:10', 'overlapping lessons are marked'); p.fill('[data-i="1"][data-j="0"]', '09:20'); p.press('[data-i="1"][data-j="0"]', 'Tab'); p.click('#bAdd'); ok(p.input_value('[data-i="7"][data-j="0"]') == '14:50', 'one more lesson'); p.click('#bDel'); ok(p.is_visible('#bDel'), 'and away'); p.click('#bDel'); ok(p.is_hidden('#bDel'), 'not below the lessons of the timetable'); save(p); ok(sent(p)[-1]['doc'] == 'bells' and len(sent(p)[-1]['data']['list']) == 6 and len(calls) == 1, 'saved'); ok(not errs, f'no errors {errs}'); c.close()
    c, p, errs, calls = portal(br, '#cal', build=False)
    ok('School year 2026/2027' in txt(p, '.stm-rib') and p.locator('.stm-line .h').count() == 3 and p.locator('.stm-line > em').count() == 1, 'the year: ' + txt(p, '.stm-rib')); ok(p.locator('.stm-ms > div').count() == 9 and p.locator('.stm-m .o').count() == 3, 'months'); p.screenshot(path=f'{OUT}/cal.png', full_page=True)
    p.fill('.stm-term [data-i="1"][data-j="1"]', '2026-12-20'); p.dispatch_event('.stm-term [data-i="1"][data-j="1"]', 'change'); ok('21 days' in txt(p, '.stm-hols'), 'the holiday follows the terms'); p.click('[data-d="2027-03-22"]'); ok(p.locator('#cO li').count() == 4, 'a day pressed in the calendar is added'); p.select_option('#cO li:last-child select', ''); p.fill('#cO [data-l="0"]', 'Mektep bayramı'); p.fill('#cO [data-l="1"]', 'School fair'); ok(p.get_attribute('[data-d="2027-03-22"]', 'title') == 'School fair', 'own name')
    p.screenshot(path=f'{OUT}/cal-edit.png', full_page=True); save(p); s = sent(p)[-1]['data']; ok(s['terms'][1] == ['2026-11-10', '2026-12-20'] and s['off'][-1] == {'d': '2027-03-22', 'n': ['Mektep bayramı', 'School fair', '', '']}, 'saved'); ok(p.locator('.sif-st-night').count() == 1, 'build not started: ' + txt(p, '#state'))
    p.fill('.stm-term [data-i="2"][data-j="0"]', '2026-12-01'); p.dispatch_event('.stm-term [data-i="2"][data-j="0"]', 'change'); ok(p.locator('.stm-term.bad').count() == 1 and p.locator('.stm-rib').count() == 0, 'a wrong date is marked'); p.click('#bUndo')
    p.click('#cNew'); ok(p.url.endswith('#cal2') and '2027/2028' in txt(p, '.stm-rib') and p.input_value('.stm-term [data-i="0"][data-j="0"]') == '2027-09-01' and p.locator('#cO li').count() == 3, 'next year is filled in: ' + txt(p, '.stm-rib')); p.screenshot(path=f'{OUT}/cal-next.png', full_page=True); save(p); ok(sent(p)[-1]['doc'] == 'cal2' and sent(p)[-1]['rev'] == 0 and '25 May 2027' in txt(p, '#state'), 'kept for later: ' + txt(p, '#state')); ok(not errs, f'no errors {errs}'); c.close()

def look(br):
    c, p, _, _ = portal(br, role='teacher'); ok('dashboard' in p.url, 'a teacher cannot open it'); c.close()
    for f in ('setup', 'rights'): c, p, errs, _ = portal(br, fail=f); ok(p.locator('.stm-days').count() == 0 and not errs, f + ': ' + txt(p, '#view')); c.close()
    x = seed(cal2={**CAL, 'year': '2027/2028'}, table2={'from': '', 'classes': table()})
    for l in ('kaa', 'en', 'uz', 'ru'):
        for h in ('#day', '#table', '#bells', '#cal'):
            c, p, errs, _ = portal(br, h, lang=l, width=390, height=800, ch=CH); b = p.inner_text('body'); ok(not wide(p) and not errs and 'stm_' not in b and 'undefined' not in b, f'phone {l} {h} {errs}'); p.screenshot(path=f'{OUT}/phone-{l}-{h[1:]}.png', full_page=True); c.close()
    for h in ('#day', '#table', '#cal'): c, p, _, _ = portal(br, h, scheme='dark', ch=CH); p.screenshot(path=f'{OUT}/dark-{h[1:]}.png', full_page=True); c.close()
    c, p, errs, _ = portal(br, '#table2', docs=x, width=390); ok(not wide(p) and 'Only here for now' in txt(p, '#state'), 'phone, a prepared timetable without a day'); p.click('#tG button.stm-c'); p.screenshot(path=f'{OUT}/phone-lesson.png'); ok(not wide(p) and not errs, 'phone window'); c.close()
    c, p, errs, _ = portal(br, '#day', width=390); p.click('#dAway'); p.select_option('#aW', 'sanaev-farxad'); p.screenshot(path=f'{OUT}/phone-away.png'); ok(not wide(p), 'phone away window'); c.close()

if __name__ == '__main__':
    parts = {'day': day, 'table': tab, 'cal': cal, 'look': look}
    with sync_playwright() as pw:
        br = pw.chromium.launch(**({'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}))
        for k in (sys.argv[2:] or parts): parts[k](br)
        br.close()
    print('ALL PASS' if not problems else f'{len(problems)} FAIL'); sys.exit(bool(problems))
