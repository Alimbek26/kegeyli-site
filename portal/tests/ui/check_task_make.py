"""\"Make it a task\" (task-make.js) on the Data check and the Indicator tables, and "Done" for own tasks. Invented people, headless Chrome.
Usage: python3 portal/tests/ui/check_task_make.py [screenshot folder]"""
import http.server, importlib.util, json, os, re, socketserver, sys, threading
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-tkm'
def mod(n):
    a = sys.argv; sys.argv = a[:1]; s = importlib.util.spec_from_file_location(n, os.path.join(HERE, n + '.py')); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); sys.argv = a; return m
A, B = mod('check_data_check'), mod('check_indicators'); os.makedirs(OUT, exist_ok=True)
AD = '00000000-0000-0000-0000-0000000000a1'; TE = '00000000-0000-0000-0000-0000000000c2'
PEOPLE = [{'id': AD, 'full_name': 'Sınaq Admin', 'job_title': 'Mektep másláhátshisi', 'subject': None, 'kind': 'leader', 'avatar_path': None}, {'id': TE, 'full_name': 'Oqıtıwshıev Bekbol', 'job_title': None, 'subject': 'Fizika', 'kind': 'teacher', 'avatar_path': None}]
EMPTY = {k: [] for k in ('staff_tasks', 'staff_task_assignees', 'staff_task_events', 'staff_reports', 'telegram_links', 'notifications', 'academic_years')}
# the database functions of sql/20 + 21, as far as these pages use them; the tasks stay in localStorage so that they go from page to page
RPC = """(() => { const D = window.__DATA, me = '%s', K = 'tkm-test'; let s = {}; try { s = JSON.parse(localStorage.getItem(K) || '{}'); } catch {}
  Object.assign(D, { staff_tasks: s.t || [], staff_task_assignees: s.a || [], staff_task_events: s.e || [], names: %s });
  const now = () => new Date().toISOString(), save = () => { try { localStorage.setItem(K, JSON.stringify({ t: D.staff_tasks, a: D.staff_task_assignees, e: D.staff_task_events })); } catch {} };
  const log = (t, a, kind) => { D.staff_task_events.push({ id: D.staff_task_events.length + 1, task_id: t, assignment_id: a, actor: me, kind, note: null, at: now() }); save(); }, A = (id) => D.staff_task_assignees.find(x => x.id === id);
  window.__RPCFN = Object.assign(window.__RPCFN || {}, { can_assign_tasks: () => window.__ROLE === 'admin', task_level: () => 'director', task_people: () => D.names,
    task_create: (p) => { const id = D.staff_tasks.length + 1; D.staff_tasks.push({ id, title: p.p_title, description: p.p_description, category: p.p_category, priority: p.p_priority, due_at: p.p_due, requires_file: p.p_requires_file, files: [], year_id: '2026/2027', status: 'open', created_by: me, created_at: now(), parent_assignment_id: null });
      D.staff_task_assignees.push({ id, task_id: id, assignee: p.p_assignees[0], status: 'assigned', report_files: [], report_text: null }); log(id, null, 'created'); return id; },
    task_submit: (p) => { Object.assign(A(p.p_assignment), { status: 'submitted', report_text: p.p_text, submitted_at: now() }); log(A(p.p_assignment).task_id, p.p_assignment, 'submitted'); },
    task_review: (p) => { const a = A(p.p_assignment); Object.assign(a, { status: 'approved', reviewed_by: me, reviewed_at: now(), report_no: 'KQM-H-2026-0001', check_code: 'ABC234' }); D.staff_tasks.find(x => x.id === a.task_id).status = 'closed'; log(a.task_id, a.id, 'approved'); return a.report_no; } }); })();""" % (AD, json.dumps(PEOPLE, ensure_ascii=False))
if __name__ == '__main__':
    problems = []
    def need(ok, what):
        print(('PASS ' if ok else 'FAIL ') + what)
        if not ok: problems.append(what)
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
        def log_message(self, *a): pass
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), Quiet); H = f'http://127.0.0.1:{srv.server_address[1]}/portal/'; threading.Thread(target=srv.serve_forever, daemon=True).start()
    FAKE = open(os.path.join(HERE, 'fake-supabase.js'), encoding='utf-8').read()
    def ctx_(br, width=1280, lang='en', role='admin', dark=False):
        c = br.new_context(viewport={'width': width, 'height': 900}, is_mobile=width <= 420, has_touch=width <= 420, color_scheme='dark' if dark else 'light', service_workers='block', permissions=['clipboard-read', 'clipboard-write'])
        data = {k: json.dumps({**EMPTY, **m.DATA}, ensure_ascii=False) for k, m in (('a', A), ('b', B))}
        c.add_init_script(f"window.__DATA = /reports/.test(location.pathname) ? {data['b']} : {data['a']}; window.__ROLE = '{role}'; localStorage.setItem('portal-lang', '{lang}'); {RPC}")
        c.route(re.compile(r'https://cdn\.jsdelivr\.net/npm/@supabase/.*'), lambda r: r.fulfill(body=FAKE, content_type='application/javascript')); c.route(re.compile(r'https://(fonts|accounts|api|giktg)[^/]*/.*'), lambda r: r.abort())
        p = c.new_page(); E = []; p.on('pageerror', lambda e: E.append(str(e))); return c, p, E
    def go(p, url, sel): p.goto(H + 'robots-none.txt'); p.goto(H + url); p.wait_for_selector(sel, timeout=9000); p.wait_for_timeout(900)
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path=os.environ.get('CHROME') or None)
        c, p, E = ctx_(br); go(p, 'certs.html?c=10-A#check', '.ccx-ul')
        b = p.locator('[data-id="band"] [data-tkm]').first; ref = b.get_attribute('data-tkm'); need(re.fullmatch(r'band\.\d+', ref) is not None, f'button beside a finding, no name in its address ({ref})'); p.screenshot(path=f'{OUT}/a.png')
        b.click(); p.wait_for_selector('.tkm-dlg'); v = p.eval_on_selector('.tkm-dlg form', 'f => [f.ti.value, f.tx.value, f.w.value, f.du.value]')
        need('Mısalov' in v[0] and '58.2' in v[1] or '→' in v[1], f'filled in by itself: {v[0]}'); need(v[2] == 'me' and v[3] == p.evaluate('localDay(7)'), 'to me, one week'); p.screenshot(path=f'{OUT}/b.png')
        p.click('[data-copy]'); m = p.evaluate('navigator.clipboard.readText()'); need(m.startswith('Hello!') and 'Mısalov' in m and 'http' not in m, 'message to copy, without a portal link')
        p.click('.tkm-seg label:nth-child(2)'); p.wait_for_timeout(100); need(p.locator('.tkm-o option').count() == 2 and '(1)' in p.inner_text('.tkm-o p'), 'only the other staff with an account'); p.screenshot(path=f'{OUT}/b2.png'); p.click('[data-go]'); need(p.locator('.tkm-dlg').count() == 1 and p.inner_text('.tkm-say') == 'Choose a person', 'no person chosen: not saved')
        p.click('.tkm-seg label:nth-child(1)'); p.click('[data-n="3"]'); p.click('[data-go]'); p.wait_for_timeout(300)
        t = p.evaluate('__DATA.staff_tasks[0]'); need(t['description'].endswith(f'/portal/certs.html#check/{ref}') and t['due_at'].endswith('12:00:00.000Z') and not t['requires_file'], 'saved with a link back, 17:00 Tashkent, no file needed')
        need(p.locator(f'[data-tkr="{ref}"]').count() == 1 and p.locator(f'[data-tkm="{ref}"]').count() == 0, '"Task given" instead of the button'); p.screenshot(path=f'{OUT}/c.png')
        go(p, f'certs.html?c=10-A#check/{ref}', '.ccx-ul'); need(p.locator('.tkm-hit').count() == 1, 'the link opens the finding'); need(not E, f'no errors {E[:1]}')
        go(p, 'tasks.html#t1', '#ownDone'); p.screenshot(path=f'{OUT}/d.png'); need(p.locator('#acceptBtn, #submitBtn').count() == 0, 'own task: one button'); p.click('#ownDone'); need(p.evaluate('__DATA.staff_tasks[0].status') == 'open', 'a result is asked for')
        p.fill('#ownText', 'Dúzetildi'); p.click('#ownDone'); p.wait_for_timeout(500); need(p.evaluate('[__DATA.staff_tasks[0].status, __DATA.staff_task_assignees[0].status, __DATA.staff_task_assignees[0].report_text].join()') == 'closed,approved,Dúzetildi', 'done with one press'); p.screenshot(path=f'{OUT}/e.png')
        go(p, 'certs.html?c=10-A#check', '.ccx-ul'); need(p.locator(f'[data-tkm="{ref}"]').count() == 1, 'task finished, finding still there: the button is back')
        go(p, 'reports.html#tables', '.ind-paper table'); need(p.locator('.ind-w [data-tkm]').count() == 2, 'a button at the warnings that need work'); p.screenshot(path=f'{OUT}/f.png'); p.click('[data-a="unk"]'); p.wait_for_timeout(500); g = p.locator('.ind-g [data-tkm]').first; gr = g.get_attribute('data-tkm'); g.click(); v = p.eval_on_selector('.tkm-dlg form', 'f => [f.ti.value, f.tx.value]'); need(v[0].startswith('Find out what') and 'none' in v[1], f'one graduate: {v}'); p.click('[data-go]'); p.wait_for_timeout(300); p.screenshot(path=f'{OUT}/g.png', full_page=True)
        go(p, 'reports.html#tables/' + gr, '.ind-paper table'); need(p.locator('.tkm-hit').count() == 1, 'the link opens table 9 at that graduate')
        p.evaluate('window.print = () => {}'); p.click('[data-a="print"]'); need(p.locator('#printArea .tkm-ic, #printArea .tkm-has').count() == 0, 'no buttons on paper'); need(not E, f'no errors {E[:1]}'); c.close()
        c, p, E = ctx_(br, role='teacher'); go(p, 'certs.html?c=10-A#check', '#viewC'); need(p.locator('[data-tkm]').count() == 0 and not E, 'no button for somebody who cannot give tasks'); c.close()
        for lang in ('kaa', 'uz', 'ru'):
            c, p, E = ctx_(br, 390, lang); go(p, 'certs.html?c=10-A#check', '.ccx-ul'); p.locator('[data-tkm]').first.click(); p.wait_for_selector('.tkm-dlg'); p.click('.tkm-seg label:nth-child(2)'); p.wait_for_timeout(150)
            need(p.evaluate('document.documentElement.scrollWidth <= innerWidth && document.querySelector(".tkm-dlg").scrollWidth <= document.querySelector(".tkm-dlg").clientWidth') and not re.search(r'tkm_|undefined', p.inner_text('body')) and not E, f'phone {lang} {E[:1]}')
            if lang == 'kaa': p.screenshot(path=f'{OUT}/ph.png'); p.click('.tkm-x'); p.screenshot(path=f'{OUT}/ph2.png')
            c.close()
        c, p, E = ctx_(br, dark=True); go(p, 'certs.html?c=10-A#check', '.ccx-ul'); p.locator('[data-tkm]').first.click(); p.wait_for_selector('.tkm-dlg'); p.screenshot(path=f'{OUT}/dk.png'); c.close(); br.close()
    print('\n' + ('ALL GOOD' if not problems else f'{len(problems)} problem(s)')); sys.exit(bool(problems))
