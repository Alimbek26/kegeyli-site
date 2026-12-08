"""Renders tasks.html and report.html with invented sample data in headless Chrome:
manager and staff views, 4 languages, phone (360 px) and desktop width.
Fails on JavaScript errors, sideways scrolling on phones, or untranslated tk_ labels.
Usage: python3 portal/tests/ui/check_tasks.py [output folder for screenshots]"""
import http.server, json, os, re, socketserver, sys, threading
from datetime import datetime, timedelta, timezone
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-tasks'
os.makedirs(OUT, exist_ok=True)
now = datetime.now(timezone.utc)
iso = lambda d: d.isoformat()
U = lambda n: f'00000000-0000-0000-0000-0000000000{n}'
DIR, T1, T2, T3 = U('b1'), U('c1'), U('c2'), U('c3')
people = [
    {'id': DIR, 'full_name': 'Direktorova Gúlbahar', 'job_title': 'Mektep direktorı', 'subject': None, 'kind': 'leader', 'avatar_path': None},
    {'id': T1, 'full_name': 'Muǵallimova Gúlnara', 'job_title': None, 'subject': 'Matematika', 'kind': 'teacher', 'avatar_path': None},
    {'id': T2, 'full_name': 'Oqıtıwshıev Bekbol', 'job_title': None, 'subject': 'Fizika', 'kind': 'teacher', 'avatar_path': None},
    {'id': T3, 'full_name': 'Ustazova Zarina', 'job_title': 'Direktordıń orınbasarı', 'subject': None, 'kind': 'leader', 'avatar_path': None},
]
f = lambda i, n: {'path': f'r2:{i:08d}-0000-0000-0000-000000000000', 'name': n, 'size': 182000, 'type': 'application/pdf', 'sha256': 'ab' * 32}
tasks = [
    {'id': 1, 'title': 'Noyabr ayı boyınsha metodbirlespe esabatı', 'description': 'Esabatta:\n- ótkerilgen ashıq sabaqlar\n- olimpiadaǵa tayarlıq', 'category': 'report', 'priority': 'high',
     'due_at': iso(now + timedelta(days=2)), 'requires_file': True, 'files': [f(9, 'Úlgi.docx')], 'year_id': '2026/2027', 'status': 'open', 'created_by': DIR, 'created_at': iso(now - timedelta(days=3))},
    {'id': 2, 'title': 'Ata-analar jıynalısı protokolı', 'description': None, 'category': 'document', 'priority': 'urgent',
     'due_at': iso(now - timedelta(days=1)), 'requires_file': True, 'files': [], 'year_id': '2026/2027', 'status': 'open', 'created_by': DIR, 'created_at': iso(now - timedelta(days=6))},
    {'id': 3, 'title': 'Choraklik reja', 'description': 'Reja', 'category': 'plan', 'priority': 'normal',
     'due_at': iso(now - timedelta(days=10)), 'requires_file': True, 'files': [], 'year_id': '2026/2027', 'status': 'closed', 'created_by': DIR, 'created_at': iso(now - timedelta(days=20))},
    {'id': 4, 'title': 'Metodbirlespe esabatı: matematika', 'description': None, 'category': 'report', 'priority': 'high', 'parent_assignment_id': 3,
     'due_at': iso(now + timedelta(days=1)), 'requires_file': True, 'files': [], 'year_id': '2026/2027', 'status': 'open', 'created_by': T3, 'created_at': iso(now - timedelta(days=2))},
]
A = lambda i, t, who, st, **k: {'id': i, 'task_id': t, 'assignee': who, 'status': st, 'accepted_at': None, 'decline_reason': None, 'report_text': None,
                               'report_files': [], 'submitted_at': None, 'review_note': None, 'reviewed_by': None, 'reviewed_at': None, 'report_no': None, 'check_code': None, **k}
asg = [
    A(1, 1, T1, 'accepted'), A(2, 1, T2, 'submitted', report_text='Tayın, fayl qosıldı.', report_files=[f(1, 'Esabat-noyabr.pdf')], submitted_at=iso(now - timedelta(hours=5))),
    A(3, 1, T3, 'assigned'), A(4, 2, T1, 'returned', review_note='Qol hám mór qoyılmaǵan'), A(5, 2, T2, 'declined', decline_reason='Kasallıq varaǵında'),
    A(6, 3, T1, 'approved', report_files=[f(2, 'Reja.pdf')], submitted_at=iso(now - timedelta(days=11)), reviewed_by=DIR, reviewed_at=iso(now - timedelta(days=9)),
      report_no='KQM-H-2026-0001', check_code='K7PX2M'),
    A(7, 4, T1, 'approved', report_files=[f(3, 'Matematika.pdf')], submitted_at=iso(now - timedelta(hours=20)), reviewed_by=T3, reviewed_at=iso(now - timedelta(hours=10)),
      report_no='KQM-H-2026-0002', check_code='ABCD23'),
]
events = [{'id': 1, 'task_id': 1, 'assignment_id': None, 'actor': DIR, 'kind': 'created', 'note': None, 'at': iso(now - timedelta(days=3))},
          {'id': 2, 'task_id': 1, 'assignment_id': 1, 'actor': T1, 'kind': 'accepted', 'note': None, 'at': iso(now - timedelta(days=2))},
          {'id': 3, 'task_id': 1, 'assignment_id': 2, 'actor': T2, 'kind': 'submitted', 'note': None, 'at': iso(now - timedelta(hours=5))}]
notifs = [{'id': 1, 'user_id': DIR, 'kind': 'report_submitted', 'title': tasks[0]['title'], 'body': None, 'link': 'tasks.html#t1', 'read_at': None, 'created_at': iso(now - timedelta(hours=5))}]
SIG = 'data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=='
R = lambda i, **k: {'id': i, 'assignment_id': None, 'title': 'Ashıq sabaq esabatı', 'report_date': '2026-12-05', 'author_id': T1, 'reviewer_id': DIR,
    'status': 'draft', 'author_sig': None, 'author_signed_at': None, 'reviewer_sig': None, 'reviewer_stamp': None, 'reviewed_at': None, 'review_note': None,
    'report_no': None, 'check_code': None, 'content_sha256': None, 'year_id': '2026/2027', 'created_at': iso(now), 'updated_at': iso(now),
    'body': [{'t': 'h', 'text': 'Maqset'}, {'t': 'p', 'text': 'Sabaq 7-A klasında ótkerildi. Oqıwshılar toparlarda isledi.'},
             {'t': 'list', 'text': 'Toparlarda islew\nPrezentaciya\nTest'}, {'t': 'photo', 'path': 'r2:00000005-0000-0000-0000-000000000000', 'caption': 'Sabaqtan kórinis'}], **k}
reports = [R(1), R(2, status='submitted', author_sig=SIG, author_signed_at=iso(now - timedelta(hours=3))),
           R(3, status='approved', author_sig=SIG, author_signed_at=iso(now - timedelta(days=2)), reviewer_sig=SIG, reviewed_at=iso(now - timedelta(days=1)),
             report_no='KQM-H-2026-0003', check_code='QW7RT2', content_sha256='cd' * 32, title='Olimpiadaǵa tayarlıq esabatı')]
verify = {'result': 'valid', 'report_no': 'KQM-H-2026-0001', 'title': 'Choraklik reja', 'category': 'plan', 'staff_name': 'Muǵallimova Gúlnara', 'staff_position': None,
          'reviewer_name': 'Direktorova Gúlbahar', 'reviewer_position': 'Mektep direktorı', 'given_on': tasks[2]['created_at'], 'due_at': tasks[2]['due_at'],
          'submitted_at': asg[5]['submitted_at'], 'accepted_at': asg[5]['reviewed_at'], 'files': [{'name': 'Reja.pdf', 'size': 182000, 'sha256': 'ab' * 32}]}

FAKE = """(function(){
const D = window.__D, ME = window.__ME;
function builder(name){ let rows=(D.tables[name]||[]).slice(), single=false;
  const b={select(){return P},order(){return P},limit(){return P},maybeSingle(){single=true;return P},
    eq(c,v){rows=rows.filter(r=>String(r[c])===String(v));return P},
    then(ok,bad){return Promise.resolve({data:single?rows[0]||null:rows,error:null}).then(ok,bad)}};
  const P=new Proxy(b,{get:(o,k)=>(k in o?o[k]:()=>P)}); return P; }
function rpc(name,a){ let data=null;
  if(name==='can_assign_tasks') data=ME.mgr; else if(name==='task_level') data=ME.mgr?(ME.level||'director'):null; else if(name==='task_people') data=D.people;
  else if(name==='task_names') data=D.people.filter(p=>a.ids.includes(p.id)); else if(name==='verify_staff_report') data=D.verify; else if(name==='verify_withdrawn') data=D.withdrawn; else if(name==='report_reviewers') data=D.people.filter(p=>p.kind==='leader'&&p.id!==ME.id).map(p=>({id:p.id,full_name:p.full_name,job_title:p.job_title}));
  window.__RPC=(window.__RPC||[]).concat([name]); return Promise.resolve({data,error:null}); }
window.supabase={createClient:()=>({auth:{getSession:async()=>({data:{session:{access_token:'x',user:{id:ME.id,email:'x@x'}}}}),signOut:async()=>({})},
  from:builder,rpc,storage:{from:()=>({createSignedUrls:async()=>({data:[]})})}})};
window.fetch=async()=>new Response('{}');
})();"""

class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
srv = socketserver.TCPServer(('127.0.0.1', 0), H); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()

def data_for(me_id, role='teacher'):
    mgr = me_id in (DIR, T3)
    mine_rows = [dict(a, staff_tasks=next(({'id': t['id'], 'title': t['title'], 'description': t['description']} for t in tasks if t['id'] == a['task_id']), None)) for a in asg]
    mine_rows = mine_rows if mgr else [a for a in mine_rows if a['assignee'] == me_id]
    mine_tasks = tasks if mgr else [t for t in tasks if any(a['task_id'] == t['id'] for a in mine_rows)]
    me = next(p for p in people if p['id'] == me_id)
    return {'people': people, 'verify': verify, 'tables': {
        'profiles': [{'id': me_id, 'full_name': me['full_name'], 'role': role, 'avatar_path': None}],
        'deleted_documents': [{'report_no': 'KQM-H-2026-0009', 'title': 'Sınaq', 'reason': 'Sınaq ushın jaratılǵan', 'deleted_by': DIR, 'deleted_at': iso(now)}] if role == 'admin' else [],
        'staff_tasks': mine_tasks, 'staff_task_assignees': mine_rows, 'staff_task_events': events,
        'notifications': notifs if me_id == DIR else [], 'telegram_links': [], 'announcements': [], 'events': [],
        'staff_reports': reports if mgr else [r for r in reports if r['author_id'] == me_id],
        'staff_signatures': [{'profile_id': me_id, 'sig_data': SIG, 'stamp_data': None}] if me_id == DIR else []}}

problems = []
cases = [('mgr', DIR, True, ['given', 'review', 'archive', 'stats', 't1', 'new']), ('deputy', T3, 'deputy', ['mine', 't1', 'new/from/3', 't4']), ('staff', T1, False, ['mine', 't1', 't2', 't3', 't4'])]
with sync_playwright() as p:
    br = p.chromium.launch()
    for lang in ['kaa', 'en', 'uz', 'ru']:
        for width in [360, 1280]:
            for who, me_id, mgr, views in cases:
                pg = br.new_page(viewport={'width': width, 'height': 900})
                errs = []
                pg.on('pageerror', lambda e: errs.append(str(e)))
                pg.on('console', lambda m: m.type == 'error' and 'Failed to load resource' not in m.text and errs.append(m.text))
                pg.route(re.compile(r'.*/supabase-js@2[^/]*$'), lambda r: r.fulfill(body=FAKE, content_type='application/javascript'))
                pg.add_init_script(f"window.__D={json.dumps(data_for(me_id))};window.__ME={json.dumps({'id': me_id, 'mgr': bool(mgr), 'level': mgr if isinstance(mgr, str) else None})};localStorage.setItem('portal-lang','{lang}');")
                for v in views:
                    pg.goto(f'http://127.0.0.1:{port}/portal/tasks.html#{v}')
                    pg.wait_for_timeout(450)
                    body = pg.inner_text('main')
                    if 'tk_' in body: problems.append(f'{lang} {width} {who} #{v}: untranslated label')
                    if width == 360 and pg.evaluate('document.documentElement.scrollWidth') > 362:
                        problems.append(f'{lang} {width} {who} #{v}: page scrolls sideways')
                    if lang in ('kaa', 'en'): pg.screenshot(path=f'{OUT}/{lang}-{width}-{who}-{v}.png', full_page=True)
                rviews = {'mgr': ['review', 'all', 'sig', 'r2', 'r3'], 'deputy': ['all'], 'staff': ['mine', 'new', 'new/task/1', 'edit/1', 'r3', 'sig']}[who]
                for v in rviews:
                    pg.goto(f'http://127.0.0.1:{port}/portal/reports.html#{v}')
                    pg.wait_for_timeout(450)
                    body = pg.inner_text('main')
                    if 'rp_' in body or 'tk_' in body: problems.append(f'{lang} {width} {who} reports #{v}: untranslated label')
                    if width == 360 and pg.evaluate('document.documentElement.scrollWidth') > 362:
                        problems.append(f'{lang} {width} {who} reports #{v}: page scrolls sideways')
                    if lang in ('kaa', 'en'): pg.screenshot(path=f'{OUT}/{lang}-{width}-{who}-reports-{v.replace("/", "_")}.png', full_page=True)
                for e in errs: problems.append(f'{lang} {width} {who}: JS error {e}')
                pg.close()
        pg = br.new_page(viewport={'width': 390, 'height': 900})
        pg.route(re.compile(r'.*/supabase-js@2[^/]*$'), lambda r: r.fulfill(body=FAKE, content_type='application/javascript'))
        pg.add_init_script(f"window.__D={json.dumps(data_for(DIR))};window.__ME={json.dumps({'id': DIR, 'mgr': True})};localStorage.setItem('portal-lang','{lang}');")
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(f'http://127.0.0.1:{port}/portal/report.html?n=KQM-H-2026-0001&c=K7PX2M'); pg.wait_for_timeout(400)
        if 'KQM-H-2026-0001' not in pg.inner_text('main'): problems.append(f'{lang} report.html: result not shown')
        if pg.evaluate('document.documentElement.scrollWidth') > 392: problems.append(f'{lang} report.html scrolls sideways')
        for e in errs: problems.append(f'{lang} report.html JS error {e}')
        pg.screenshot(path=f'{OUT}/{lang}-report.png', full_page=True); pg.close()
    # monthly report: Excel download (opened again to check it) and the printable PDF; dashboard card
    import zipfile
    for who, me_id, mgr in [('mgr', DIR, True), ('staff', T1, False)]:
        pg = br.new_page(viewport={'width': 1100, 'height': 1300}, accept_downloads=True)
        pg.route(re.compile(r'.*/supabase-js@2[^/]*$'), lambda r: r.fulfill(body=FAKE, content_type='application/javascript'))
        pg.add_init_script(f"window.__D={json.dumps(data_for(me_id))};window.__ME={json.dumps({'id': me_id, 'mgr': mgr})};localStorage.setItem('portal-lang','kaa');window.print=()=>{{}};")
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(f'http://127.0.0.1:{port}/portal/dashboard.html'); pg.wait_for_timeout(700)
        if pg.locator('#tasksCard:not([hidden]) .db-exp').count() < 1: problems.append(f'dashboard {who}: tasks card missing')
        pg.screenshot(path=f'{OUT}/kaa-dashboard-{who}.png', full_page=True)
        for e in errs: problems.append(f'dashboard {who}: JS error {e}')
        if not mgr: pg.close(); continue
        pg.goto(f'http://127.0.0.1:{port}/portal/tasks.html#stats'); pg.wait_for_timeout(500)
        with pg.expect_download() as dl: pg.click('#repXlsx')
        path = f'{OUT}/report.xlsx'; dl.value.save_as(path)
        try:
            import openpyxl
            wb = openpyxl.load_workbook(path)
            if len(wb.sheetnames) != 2 or wb.worksheets[0].max_row < 3: problems.append('xlsx: wrong sheets or empty summary')
        except ImportError:
            if 'xl/workbook.xml' not in zipfile.ZipFile(path).namelist(): problems.append('xlsx: broken file')
        pg.select_option('#perSel', 'year'); pg.wait_for_timeout(200)
        pg.click('#repPdf'); pg.wait_for_timeout(200); pg.emulate_media(media='print')
        if pg.locator('.slip.rep .rep-t').count() < 1: problems.append('monthly report: print view missing')
        pg.pdf(path=f'{OUT}/monthly-report.pdf', format='A4')
        for e in errs: problems.append(f'stats: JS error {e}')
        pg.close()
    pg = br.new_page(viewport={'width': 1000, 'height': 1300})
    pg.route(re.compile(r'.*/supabase-js@2[^/]*$'), lambda r: r.fulfill(body=FAKE, content_type='application/javascript'))
    pg.add_init_script(f"window.__D={json.dumps(data_for(DIR))};window.__ME={json.dumps({'id': DIR, 'mgr': True})};localStorage.setItem('portal-lang','kaa');window.print=()=>{{}};")
    pg.goto(f'http://127.0.0.1:{port}/portal/reports.html#r3'); pg.wait_for_timeout(500)
    if pg.locator('#docBox .doc-foot .slip-qr svg').count() != 1: problems.append('report document: no QR code')
    if pg.locator('#docBox .doc-sig img').count() < 2: problems.append('report document: signatures missing')
    pg.click('#dPdf'); pg.wait_for_timeout(300); pg.emulate_media(media='print')
    pg.pdf(path=f'{OUT}/written-report.pdf', format='A4')
    pg.goto(f'http://127.0.0.1:{port}/portal/reports.html#r2'); pg.wait_for_timeout(400); pg.emulate_media(media='screen')
    if pg.locator('.doc.draft .doc-mark').count() != 1 or pg.locator('#dOk').count() != 1: problems.append('report waiting: no draft mark or no accept button')
    pg.close()
    # drafts: typed text survives a reload (new task, report editor); quick deadline buttons
    pg = br.new_page(viewport={'width': 1100, 'height': 1200})
    pg.route(re.compile(r'.*/supabase-js@2[^/]*$'), lambda r: r.fulfill(body=FAKE, content_type='application/javascript'))
    pg.add_init_script(f"window.__D={json.dumps(data_for(DIR))};window.__ME={json.dumps({'id': DIR, 'mgr': True})};localStorage.setItem('portal-lang','en');")
    pg.goto(f'http://127.0.0.1:{port}/portal/tasks.html#new'); pg.wait_for_timeout(500)
    pg.fill('#fTitle', 'Dekabr esabatı'); pg.fill('#fDesc', 'Uzın tekst…'); pg.wait_for_timeout(700)
    before = pg.input_value('#fDue'); pg.click('[data-due="3"]')
    if pg.input_value('#fDue') == before: problems.append('quick deadline: button did not change the date')
    pg.reload(); pg.wait_for_timeout(600)
    if pg.input_value('#fTitle') != 'Dekabr esabatı' or pg.locator('.draft-note').count() != 1: problems.append('draft: new task text not restored after reload')
    pg.screenshot(path=f'{OUT}/draft-task.png')
    pg.click('.draft-note button'); pg.wait_for_timeout(100)
    if pg.input_value('#fTitle') != '': problems.append('draft: discard did not clear the text')
    pg.reload(); pg.wait_for_timeout(500)
    if pg.locator('.draft-note').count(): problems.append('draft: came back after discard')
    pg.goto(f'http://127.0.0.1:{port}/portal/reports.html#new'); pg.wait_for_timeout(500)
    pg.fill('#eTitle', 'Ashıq sabaq esabatı'); pg.click('[data-add="p"]'); pg.wait_for_timeout(200)
    pg.fill('#blocks textarea', 'Sabaqqa 24 oqıwshı qatnastı.'); pg.wait_for_timeout(800)
    pg.reload(); pg.wait_for_timeout(700)
    if 'Sabaqqa 24' not in (pg.input_value('#blocks textarea') if pg.locator('#blocks textarea').count() else ''): problems.append('draft: report text not restored after reload')
    pg.close()

    # administrators: delete an accepted document with their password; record list; public check says "withdrawn"
    pg = br.new_page(viewport={'width': 1200, 'height': 1000})
    pg.route(re.compile(r'.*/supabase-js@2[^/]*$'), lambda r: r.fulfill(body=FAKE, content_type='application/javascript'))
    pg.add_init_script(f"window.__D={json.dumps(data_for(DIR, 'admin'))};window.__ME={json.dumps({'id': DIR, 'mgr': True})};localStorage.setItem('portal-lang','kaa');")
    pg.goto(f'http://127.0.0.1:{port}/portal/tasks.html#archive'); pg.wait_for_timeout(600)
    if pg.locator('[data-deldoc]').count() < 1: problems.append('admin archive: no delete button')
    else:
        pg.click('[data-deldoc]'); pg.wait_for_timeout(200)
        pg.click('dialog.ask-form button[type=submit]'); pg.wait_for_timeout(150)
        if pg.locator('dialog.ask-form .ask-err:not([hidden])').count() != 1: problems.append('delete document: empty form was not stopped')
        pg.fill('#ddReason', 'Qátelik penen jaratılǵan'); pg.fill('#ddPass', 'secret')
        pg.screenshot(path=f'{OUT}/delete-document.png')
        pg.click('dialog.ask-form button[type=submit]'); pg.wait_for_timeout(400)
        if 'document_delete' not in pg.evaluate('window.__RPC || []'): problems.append('delete document: not called')
    pg.wait_for_timeout(300)
    if pg.locator('.tk-deleted').count() != 1: problems.append('admin archive: no list of deleted documents')
    pg.close()
    pg = br.new_page(viewport={'width': 1200, 'height': 1000})
    pg.route(re.compile(r'.*/supabase-js@2[^/]*$'), lambda r: r.fulfill(body=FAKE, content_type='application/javascript'))
    pg.add_init_script(f"window.__D={json.dumps(dict(data_for(DIR), verify={'result': 'valid'}))};window.__ME={json.dumps({'id': DIR, 'mgr': True})};localStorage.setItem('portal-lang','kaa');")
    pg.goto(f'http://127.0.0.1:{port}/portal/tasks.html#archive'); pg.wait_for_timeout(500)
    if pg.locator('[data-deldoc]').count(): problems.append('a non-admin director sees the delete-document button')
    pg.close()
    pg = br.new_page(viewport={'width': 900, 'height': 900})
    pg.route(re.compile(r'.*/supabase-js@2[^/]*$'), lambda r: r.fulfill(body=FAKE, content_type='application/javascript'))
    pg.add_init_script(f"window.__D={json.dumps(dict(data_for(DIR), verify={'result': 'not_found'}, withdrawn={'result': 'withdrawn', 'report_no': 'KQM-H-2026-0009', 'withdrawn_at': iso(now)}))};window.__ME={json.dumps({'id': DIR, 'mgr': False})};localStorage.setItem('portal-lang','en');")
    pg.goto(f'http://127.0.0.1:{port}/portal/report.html?n=KQM-H-2026-0009&c=ABCDEF'); pg.wait_for_timeout(700)
    if 'Withdrawn' not in pg.inner_text('body'): problems.append('public check: a deleted document is not shown as withdrawn')
    pg.screenshot(path=f'{OUT}/check-withdrawn.png')
    pg.close()

    # the author can delete an unsent draft (in-portal confirm box), never a sent one
    pg = br.new_page(viewport={'width': 1000, 'height': 1300})
    pg.route(re.compile(r'.*/supabase-js@2[^/]*$'), lambda r: r.fulfill(body=FAKE, content_type='application/javascript'))
    pg.add_init_script(f"window.__D={json.dumps(data_for(T1))};window.__ME={json.dumps({'id': T1, 'mgr': False})};localStorage.setItem('portal-lang','en');")
    pg.goto(f'http://127.0.0.1:{port}/portal/reports.html#r1'); pg.wait_for_timeout(500)
    if pg.locator('#dDel').count() != 1: problems.append('draft: no delete button for the author')
    else:
        pg.click('#dDel'); pg.wait_for_timeout(200)
        pg.screenshot(path=f'{OUT}/draft-delete.png')
        pg.click('dialog.ask button[value="1"]'); pg.wait_for_timeout(300)
        if 'report_delete_draft' not in pg.evaluate('window.__RPC || []'): problems.append('draft: delete was not called')
    pg.goto(f'http://127.0.0.1:{port}/portal/reports.html#edit/1'); pg.wait_for_timeout(500)
    if pg.locator('#eDel').count() != 1: problems.append('draft editor: no delete button')
    pg.goto(f'http://127.0.0.1:{port}/portal/reports.html#r2'); pg.wait_for_timeout(500)
    if pg.locator('#dDel').count(): problems.append('a sent report shows a delete button')
    pg.close()
    # the printable acceptance slip with its QR code
    pg = br.new_page(viewport={'width': 1000, 'height': 1300})
    pg.route(re.compile(r'.*/supabase-js@2[^/]*$'), lambda r: r.fulfill(body=FAKE, content_type='application/javascript'))
    pg.add_init_script(f"window.__D={json.dumps(data_for(DIR))};window.__ME={json.dumps({'id': DIR, 'mgr': True})};localStorage.setItem('portal-lang','kaa');window.print=()=>{{}};")
    pg.goto(f'http://127.0.0.1:{port}/portal/tasks.html#archive'); pg.wait_for_timeout(400)
    pg.click('[data-slip]'); pg.wait_for_timeout(200); pg.emulate_media(media='print')
    if pg.locator('.slip-qr svg').count() != 1: problems.append('slip: no QR code')
    pg.pdf(path=f'{OUT}/slip.pdf', format='A4'); pg.screenshot(path=f'{OUT}/slip.png', full_page=True)
    br.close()
srv.shutdown()
print('\n'.join('FAIL  ' + x for x in problems) if problems else 'PASS  tasks.html and report.html: 4 languages, phone and desktop, manager and staff, slip with QR')
sys.exit(1 if problems else 0)
