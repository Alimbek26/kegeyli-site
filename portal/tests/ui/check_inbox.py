"""Incoming letters (portal/inbox.html, sql/179) in headless Chrome with fake-supabase.js, a fake Claude and invented letters.
Checks: register (tiles, filters, search, CSV), add a letter (pages, Claude reads, form filled and marked, the person changes a field, pages uploaded,
ix_save gets the checked data), one letter (summary languages, task done with a note, "close the letter?", status, link, calendar file, delete),
errors from Claude in plain words, a responsible teacher sees only own work, a teacher without a task is sent away,
4 languages at 360 and 1280 px without sideways scroll or untranslated keys, light and dark screenshots.
Usage: CHROME=/usr/bin/google-chrome python3 portal/tests/ui/check_inbox.py [output folder]"""
import http.server, json, os, socketserver, sys, threading
from datetime import date, timedelta
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-inbox'; os.makedirs(OUT, exist_ok=True)
FAKE = open(os.path.join(HERE, 'fake-supabase.js'), encoding='utf-8').read()
D = lambda n: (date.today() + timedelta(days=n)).isoformat()
problems = []
def ok(c, what):
    print(('PASS  ' if c else 'FAIL  ') + what); c or problems.append(what)

# a small picture of a "page" (JPEG made by Chrome itself in the test)
RPC = r"""
(function () {
  const T = window.__T, D = (n) => { const x = new Date(T + 'T12:00:00Z'); x.setUTCDate(x.getUTCDate() + n); return x.toISOString().slice(0, 10); };
  const staff = [{ slug: 't-dir', name: 'Direktorova Feruza', job: 'Direktor', account: true }, { slug: 't-orin', name: 'Orınbasarov Nurnazar', job: 'Direktordıń oqıw isleri boyınsha orınbasarı', account: true },
    { slug: 't-xoj', name: 'Xojalıqov Berik', job: 'Xojalıq bólimi baslıǵı', account: false }];
  const L = (id, o) => ({ id, year: 2026, reg_no: id, received_on: D(-id), sender: 'Ixtisoslashtirilgan ta’lim muassasalari agentligi', sender_no: '03-15-' + (4300 + id), sent_on: D(-id - 1), doc_code: null,
    to_whom: 'Direktorlarga', title: 'Sınaq xatı ' + id, kind: 'instruction', urgent: false, status: 'new', due_on: null, signed_by: 'Direktor o‘rinbosari X. Mısalov', contact: 'O. Mısalov 71-000-00-00',
    summary: { kaa: 'Qısqa mazmunı ' + id, uz: 'Qisqa mazmuni ' + id, en: 'Short summary ' + id }, dates: [], refs: [], note: null, files: [], body: null, reply_needed: false, reply_no: null, reply_on: null, reply_note: null, reply_file: null, created_at: D(-id) + 'T09:00:00Z', updated_at: D(-id) + 'T09:00:00Z', by: 'Alimbek Jumamuratov', tasks: [], links: [], ...o });
  const DB = window.__IX = { sent: [], n: 3, letters: [
    L(1, { status: 'working', urgent: true, due_on: D(-2), kind: 'request', reply_needed: true, tasks: [{ id: 11, pos: 1, text: 'Esabat tayarlaw', who_slug: 't-orin', who_name: 'Orınbasarov Nurnazar', due_on: D(-2), done_at: null, mine: window.__ROLE !== 'admin', told: true }] }),
    L(2, { title: 'Qısqı dem alıs haqqında', dates: [{ d: D(0), to: D(27), what: 'Qısqı dem alıs' }, { d: D(28), what: 'III sherek baslanadı' }],
      tasks: [{ id: 21, pos: 1, text: 'Muǵallimlerge xabar beriw', who_slug: 't-orin', who_name: 'Orınbasarov Nurnazar', due_on: D(3), done_at: null, mine: window.__ROLE !== 'admin', told: true },
              { id: 22, pos: 2, text: 'Isitiw sistemasın tejew rejimine ótkeriw', who_slug: null, who_name: null, who_text: 'Xojalıq bólimi', due_on: D(5), done_at: null, mine: false, told: false }],
      links: [{ id: 3, dir: 'out', kind: 'cancels', reg_no: 3, year: 2026, sender_no: '03-15/1-4321', title: 'Sherek sınaqları' }], files: ['r2:00000000-0000-0000-0000-0000000000f1'],
      body: 'Birinshi bet.\n\nIsitiw sistemaların tejew rejimine ótkeriw kerek.\n\nEkinshi bet.' }),
    L(3, { title: 'Sherek sınaqları', sender_no: '03-15/1-4321', status: 'done', links: [{ id: 2, dir: 'in', kind: 'cancels', reg_no: 2, year: 2026, sender_no: '03-15-4302', title: 'Qısqı dem alıs haqqında' }] })] };
  const fail = (m) => ({ __error: { message: m } });
  const home = () => {
    if (!window.__IXROLE) return fail('ix: no rights');
    const office = window.__IXROLE === 'office';
    const ls = JSON.parse(JSON.stringify(DB.letters)).filter(l => office || l.tasks.some(k => k.mine)).map(l => office ? l : { ...l, note: null, links: [], tasks: l.tasks.filter(k => k.mine) });
    return { role: window.__IXROLE, today: T, admin: window.__ROLE === 'admin', letters: ls, staff: office ? staff : [], ai: office ? { model: 'claude-sonnet-5-5', day_n: 30, month_usd: 3, day_left: 29, month_spent: 0.12 } : null };
  };
  const F = {
    ix_role: () => window.__IXROLE || null, ix_home: home,
    ix_save: (a) => { const p = a.p; if (!p.sender.trim()) return fail('ix: sender'); const id = p.id || ++DB.n; const old = DB.letters.find(l => l.id === id);
      const l = { ...(old || L(id, {})), ...p, id, reg_no: old ? old.reg_no : id, tasks: p.tasks.map((k, i) => ({ id: k.id || 100 + i, pos: i + 1, ...k, who_name: (staff.find(s => s.slug === k.who_slug) || {}).name || null, done_at: null, mine: false, told: !!k.who_slug })), links: old ? old.links : [] };
      DB.letters = DB.letters.filter(x => x.id !== id).concat([l]); return l; },
    ix_task_set: (a) => { let left = 0; DB.letters.forEach(l => l.tasks.forEach(k => { if (k.id === a.p_id) Object.assign(k, { done_at: a.p_done ? T + 'T10:00:00Z' : null, done_by: a.p_done ? 'Alimbek Jumamuratov' : null, done_note: a.p_done ? a.p_note : null }); }));
      const l = DB.letters.find(l => l.tasks.some(k => k.id === a.p_id)); left = l.tasks.filter(k => !k.done_at).length; if (a.p_done && l.status === 'new') l.status = 'working'; return { left }; },
    ix_status: (a) => { DB.letters.find(l => l.id === a.p_id).status = a.p_status; return null; },
    ix_link: (a) => { const l = DB.letters.find(x => x.id === a.p_a), o = DB.letters.find(x => x.id === a.p_b);
      if (a.p_on) l.links.push({ id: o.id, dir: 'out', kind: a.p_kind, reg_no: o.reg_no, year: 2026, sender_no: o.sender_no, title: o.title }); else l.links = l.links.filter(x => x.id !== a.p_b); return null; },
    ix_delete: (a) => { const l = DB.letters.find(x => x.id === a.p_id); DB.letters = DB.letters.filter(x => x.id !== a.p_id); return l.files; },
    ix_settings_set: () => null,
    ix_reply: (a) => { const l = DB.letters.find(x => x.id === a.p_id); const p = a.p; Object.assign(l, { reply_needed: p.needed ?? l.reply_needed, reply_on: p.on || null, reply_no: p.on ? p.no || null : null, reply_note: p.on ? p.note || null : null, reply_file: p.on ? p.file || null : null }); return l; },
    ix_calendar: () => [{ id: 2, d: D(0), to: D(27), what: 'Qısqı dem alıs (xat)', k: 'date', no: '03-15-4302' }, { id: 2, d: D(3), to: null, what: 'Muǵallimlerge xabar beriw', k: 'task', no: '03-15-4302' }],
    events_public: () => [],
    ord_access: () => 'admin',
    ord_home: () => ({ today: T, limit: 24, next: 1, next_staff: 1, classes: [], director: 'Direktorova Feruza Mısalovna', staff: staff.map(x => ({ name: x.name, job: x.job })), deputies: [{ name: 'Orınbasarov Nurnazar', job: 'Direktordıń oqıw isleri boyınsha orınbasarı' }], orders: [] }) };
  window.__RPCFN = Object.fromEntries(Object.entries(F).map(([k, f]) => [k, (a) => { DB.sent.push([k, a]); return f(a); }]));
})();"""
CLAUDE = {'sender': 'Ixtisoslashtirilgan ta’lim muassasalari agentligi', 'sender_no': '03-15-4354', 'sent_on': '2026-12-19', 'doc_code': 'TB14242114', 'to_whom': 'Prezident, ijod, sport … direktorlariga',
  'title': 'Qishki ta’til muddati va ChSB sinovlari', 'kind': 'instruction', 'urgent': True, 'due_on': None, 'signed_by': 'Direktor o‘rinbosari X. Shakirov', 'contact': 'O. Usmonov, 71-207-20-17 (291)',
  'summary': {'kaa': 'Qısqı dem alıs 21-dekabrden 17-yanvarǵa shekem.', 'uz': 'Qishki ta’til 21-dekabrdan 17-yanvargacha.', 'en': 'Winter holiday from 21 December to 17 January.'},
  'dates': [{'d': '2026-12-21', 'to': '2027-01-17', 'what': 'Qısqı dem alıs'}, {'d': '2027-01-18', 'to': None, 'what': 'III sherek baslanadı'}],
  'refs': [{'no': '03-15/1-4321', 'date': '2026-12-16', 'action': 'cancel', 'what': 'Sherek sınaqları'}],
  'tasks': [{'text': 'Muǵallimlerge hám ata-analarǵa xabar beriw', 'who': 'direktor', 'due_on': None}, {'text': 'Taqvim-tematik rejelerdi online.piima.uz ǵa kirgiziw', 'who': 'direktor orınbasarı', 'due_on': None}],
  'unclear': ['2-bettiń tómengi bólimi anıq emes'], 'reply_needed': False,
  'text': 'O‘ZBEKISTON RESPUBLIKASI TA’LIM VA ILM-FAN VAZIRLIGI\n\nQishki ta’til muddati 2026-yil 21-dekabrdan 2027-yil 17-yanvarga qadar.'}
class Hd(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
class S(socketserver.ThreadingTCPServer): allow_reuse_address = True; daemon_threads = True
srv = S(('127.0.0.1', 0), Hd); threading.Thread(target=srv.serve_forever, daemon=True).start()
SITE = f'http://127.0.0.1:{srv.server_address[1]}/'
CORS = {'access-control-allow-origin': '*', 'access-control-allow-headers': '*'}

def open_page(br, hash_='', lang='kaa', role='admin', ixrole='office', width=1280, scheme='light', claude=None):
    ctx = br.new_context(viewport={'width': width, 'height': 900}, color_scheme=scheme, accept_downloads=True)
    ctx.route('**/supabase-js*', lambda r: r.fulfill(body=FAKE, content_type='text/javascript'))
    ctx.route('https://fonts.googleapis.com/**', lambda r: r.fulfill(body='', content_type='text/css'))
    state = {'claude': [], 'files': [], 'put': 0}
    def files(r):
        b = json.loads(r.request.post_data or '{}'); state['files'].append(b)
        if r.request.method == 'OPTIONS': return r.fulfill(status=200, headers=CORS, body='ok')
        a = b.get('action')
        body = {'sign-upload': {'id': f"00000000-0000-0000-0000-00000000aa{len(state['files']):02d}", 'upload_url': SITE + '__put', 'headers': {}},
                'confirm': {'id': b.get('id')}, 'delete': {'deleted': b.get('id')}, 'sign-download': {'url': SITE + 'logo-80.png'}}.get(a, {})
        r.fulfill(status=200, content_type='application/json', body=json.dumps(body), headers=CORS)
    ctx.route('**/functions/v1/files', files)
    def put(r): state['put'] += 1; r.fulfill(status=200, headers=CORS, body='')
    ctx.route('**/__put', put)
    def ai(r):
        if r.request.method == 'OPTIONS': return r.fulfill(status=200, headers=CORS, body='ok')
        state['claude'].append(json.loads(r.request.post_data))
        st, body = claude or (200, {'ok': True, 'result': CLAUDE})
        r.fulfill(status=st, content_type='application/json', body=json.dumps(body), headers=CORS)
    ctx.route('**/functions/v1/essay-coach', ai)
    ctx.add_init_script(f"window.__ROLE={json.dumps(role)};window.__IXROLE={json.dumps(ixrole)};window.__DATA={{}};window.__T={json.dumps(D(0))};localStorage.setItem('portal-lang',{json.dumps(lang)});")
    ctx.add_init_script(RPC)
    p = ctx.new_page(); errs = []
    p.on('pageerror', lambda e: errs.append(str(e)))
    p.on('console', lambda m: m.type == 'error' and 'net::ERR' not in m.text and '404' not in m.text and errs.append(m.text))
    p.goto(SITE + 'portal/inbox.html' + hash_); p.wait_for_timeout(600)
    return ctx, p, errs, state
def jpeg(p):
    return p.evaluate("""() => { const c = document.createElement('canvas'); c.width = 600; c.height = 800; const g = c.getContext('2d'); g.fillStyle = '#fff'; g.fillRect(0, 0, 600, 800);
      g.fillStyle = '#123'; g.font = '28px serif'; for (let i = 0; i < 20; i++) g.fillText('Agentlik xatı, qatar ' + i, 40, 60 + i * 34); return c.toDataURL('image/jpeg', 0.9).split(',')[1]; }""")
def wide(p): return p.evaluate('document.documentElement.scrollWidth > window.innerWidth + 1')
def raw_keys(p): return p.evaluate(r"""() => (document.body.innerText.match(/\bix_[a-z0-9_]+\b/g) || [])""")

with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path=os.environ.get('CHROME') or None)
    # ---- register ----
    ctx, p, errs, st = open_page(br)
    ok(p.locator('.ix-row').count() == 2, 'register: open letters by default (2 of 3)')
    ok(p.locator('.ix-t-late b').inner_text() == '1' and p.locator('.ix-t-open b').inner_text() == '2', 'register: tiles count open and overdue')
    ok(p.locator('.ix-row.is-late').count() == 1 and p.locator('.ix-row .ix-due.late').count() == 1, 'register: overdue letter marked red')
    ok(p.locator('.ix-row').first.get_attribute('href') == '#l1', 'register: the most urgent deadline comes first')
    p.click('.ix-chips [data-f="all"]'); ok(p.locator('.ix-row').count() == 3 and p.locator('.ix-row.is-cancelled').count() == 1, 'register: "All" shows the cancelled letter crossed out')
    p.fill('#ixFind', '4321'); p.wait_for_timeout(100); ok(p.locator('.ix-row').count() == 1, 'register: search by number')
    p.fill('#ixFind', ''); p.click('.ix-t-late'); p.wait_for_timeout(100); ok(p.locator('.ix-row').count() == 1, 'register: tile filters overdue')
    with p.expect_download() as dl: p.click('#ixCsv')
    txt = open(dl.value.path(), encoding='utf-8-sig').read()
    ok(txt.count('\n') == 3 and '03-15/1-4321' in txt and ';' in txt, 'register: CSV has all letters')
    p.screenshot(path=f'{OUT}/list-kaa-1280.png', full_page=True)
    ok(not errs, 'register: no page errors ' + '; '.join(errs[:2])); ctx.close()

    # ---- add a letter with Claude ----
    ctx, p, errs, st = open_page(br, '#new')
    ok(p.locator('#ixRead').is_disabled(), 'new: "Read with Claude" waits for pages')
    b64 = jpeg(p)
    import base64; img = base64.b64decode(b64)
    p.set_input_files('#ixPick', [{'name': 'bet1.jpg', 'mimeType': 'image/jpeg', 'buffer': img}, {'name': 'bet2.jpg', 'mimeType': 'image/jpeg', 'buffer': img}, {'name': 'x.txt', 'mimeType': 'text/plain', 'buffer': b'x'}])
    p.wait_for_timeout(300)
    ok(p.locator('.ix-pg').count() == 2, 'new: two pages added, the text file refused')
    p.click('.ix-pg [data-mv="0:1"]'); ok(p.locator('.ix-pg').count() == 2, 'new: pages can be reordered')
    p.screenshot(path=f'{OUT}/new-pages.png', full_page=True)
    p.click('#ixRead'); p.wait_for_selector('#ixForm', timeout=8000); p.wait_for_timeout(300)
    sent = st['claude'][0]
    ok(sent['action'] == 'inbox' and len(sent['pages']) == 2 and sent['pages'][0]['type'] in ('image/jpeg', 'image/png') and len(sent['pages'][0]['data']) > 1000, 'new: pages sent to Claude as pictures')
    ok(p.input_value('#fNo') == '03-15-4354' and p.input_value('#fSent') == '2026-12-19' and p.is_checked('#fUrg'), 'new: Claude filled number, date, urgent')
    ok(p.locator('.ix-ai').count() > 6, 'new: fields filled by Claude are marked')
    ok('2-bettiń' in p.inner_text('#ixForm'), 'new: what Claude could not read is shown')
    ok(p.locator('[data-t$=":who_slug"]').first.input_value() == 't-dir', 'new: "director" becomes the only director on the staff list')
    ok(p.locator('[data-t$=":who_text"]').nth(1).input_value() == 'direktor orınbasarı', 'new: a deputy stays a group in words (more than one could fit)')
    p.screenshot(path=f'{OUT}/new-read.png', full_page=True)
    p.fill('#fTitle', 'Qısqı dem alıs hám ChSB'); ok(p.locator('label[for="fTitle"].ix-ai').count() == 0, 'new: a changed field loses the Claude mark')
    p.locator('[data-t$=":who_slug"]').nth(1).select_option('t-orin'); p.wait_for_timeout(150)
    p.click('[data-add="tasks"]'); p.locator('[data-t$=":text"]').last.fill('Kitap oqıw boyınsha jumıs'); p.locator('[data-t$=":who_slug"]').last.select_option('t-xoj'); p.wait_for_timeout(150)
    ok('⚠' in p.inner_text('#ixForm'), 'new: a person without an account is flagged')
    p.click('#ixSave'); p.wait_for_function("location.hash.startsWith('#l')", timeout=8000); p.wait_for_timeout(400)
    save = [a for k, a in p.evaluate('window.__IX.sent') if k == 'ix_save'][0]['p']
    ok(save['title'] == 'Qısqı dem alıs hám ChSB' and save['sender_no'] == '03-15-4354' and len(save['files']) == 2 and all(f.startswith('r2:') for f in save['files']), 'save: checked data and both pages')
    ok([k['who_slug'] for k in save['tasks']] == ['t-dir', 't-orin', 't-xoj'] and save['tasks'][1]['who_text'] == '' and len(save['dates']) == 2 and save['refs'][0]['action'] == 'cancel', 'save: tasks, people, dates and the cancelled letter')
    ok(st['put'] == 2 and all(f.get('purpose') == 'orders' for f in st['files'] if f.get('action') == 'sign-upload'), 'save: pages uploaded as private "orders" files')
    ok(save['body'].startswith('O‘ZBEKISTON') and save['reply_needed'] is False and 'reply_on' not in save, 'save: the full text goes with the letter; the answer fields are not sent')
    ok(p.locator('h1').inner_text() == 'Qısqı dem alıs hám ChSB' and p.locator('.ix-task').count() == 3, 'save: the new letter opens')
    ok(not errs, 'new: no page errors ' + '; '.join(errs[:2])); ctx.close()

    # ---- Claude errors ----
    for st_, body, key in [(400, {'ok': False, 'reason': 'day limit'}, 'ix_e_day'), (502, {'ok': False, 'reason': 'ai'}, 'ix_e_ai'), (404, {}, 'ix_e_fn')]:
        ctx, p, errs, st = open_page(br, '#new', claude=(st_, body), lang='en')
        p.set_input_files('#ixPick', [{'name': 'b.jpg', 'mimeType': 'image/jpeg', 'buffer': img}]); p.click('#ixRead'); p.wait_for_selector('.toast.err', timeout=5000)
        want = p.evaluate(f"t('{key}')")
        ok(want in p.inner_text('#toasts') and not p.locator('#ixReadBar').is_hidden() and p.locator('#ixForm').count() == 0, f'Claude error in plain words: {key}')
        ctx.close()

    # ---- one letter ----
    ctx, p, errs, st = open_page(br, '#l2')
    ok('03-15/1-4321' in p.inner_text('.ix-links') and p.locator('.ix-dates li').count() >= 3, 'letter: link and key dates (with task deadlines)')
    p.click('[data-sl="uz"]'); ok(p.inner_text('#ixSum') == 'Qisqa mazmuni 2', 'letter: summary language tabs')
    ok(p.locator('.ix-th img').count() == 1, 'letter: page thumbnail shown')
    with p.expect_download() as dl: p.click('#ixIcs')
    ics = open(dl.value.path(), encoding='utf-8').read()
    ok(ics.count('BEGIN:VEVENT') == 4 and 'DTSTART;VALUE=DATE:' in ics, 'letter: calendar file with all dates')
    p.screenshot(path=f'{OUT}/letter-kaa-1280.png', full_page=True)
    p.click('[data-done="21"]'); p.fill('#dNote', 'Toparǵa jazıldı'); p.click('.ix-dlg [type=submit]'); p.wait_for_timeout(400)
    ok(p.locator('.ix-task.is-done').count() == 1 and 'Toparǵa jazıldı' in p.inner_text('.ix-tasks'), 'letter: task done with a note')
    p.click('[data-done="22"]'); p.click('.ix-dlg [type=submit]'); p.wait_for_selector('dialog.ask'); p.click('dialog.ask button[value="1"]'); p.wait_for_timeout(400)
    ok(p.locator('[data-st="done"][aria-pressed="true"]').count() == 1, 'letter: last task done → "close the letter?" → done')
    p.click('#ixLink'); p.select_option('#lkW', '1'); p.select_option('#lkK', 'refers'); p.click('.ix-dlg [type=submit]'); p.wait_for_timeout(400)
    ok(p.locator('.ix-links li').count() >= 2, 'letter: a link added by hand')
    p.click('#ixDel'); p.click('dialog.ask button[value="1"]'); p.wait_for_function("!location.hash.startsWith('#l')", timeout=5000); p.wait_for_timeout(300)
    ok(any(f.get('action') == 'delete' for f in st['files']) and p.locator('.ix-row[href="#l2"]').count() == 0, 'letter: delete also removes its pages')
    ok(not errs, 'letter: no page errors ' + '; '.join(errs[:2])); ctx.close()

    # ---- part 2: answer, full text, announcement, order, report, calendar ----
    ctx, p, errs, st = open_page(br)
    p.click('.ix-chips [data-f="reply"]'); p.wait_for_timeout(100)
    ok(p.locator('.ix-row').count() == 1 and p.locator('.ix-row .ix-rep').count() == 1, 'answer: "Awaiting reply" lists the letter that asks for an answer')
    p.click('.ix-chips [data-f="all"]'); p.fill('#ixFind', 'isitiw'); p.wait_for_timeout(100)
    ok(p.locator('.ix-row').count() == 1 and p.locator('.ix-hit').count() == 1, 'full text: the register finds a word inside the letter and says so')
    p.click('.ix-row'); p.wait_for_timeout(400)
    ok(p.locator('details.ix-bodyc[open] mark').count() == 1, 'full text: the letter opens with the word marked')
    p.click('#ixAnn'); p.wait_for_selector('#annT')
    txt = p.input_value('#annT'); ok('Húrmetli muǵallimler hám ata-analar!' in txt and 'Qisqa' in txt or 'Qısqa' in txt, 'announcement: greeting + summary')
    p.click('[data-who="t"]'); p.click('[data-lg="uz"]'); txt = p.input_value('#annT')
    ok(txt.startswith('📢 Hurmatli ustozlar!') and 'Bajarish uchun' in txt and 'Muǵallimlerge xabar beriw' in txt, 'announcement: teachers in Uzbek get the open tasks')
    ok('t.me/share/url' in p.get_attribute('#annTg', 'href') and 'Hurmatli' in __import__('urllib.parse').parse.unquote(p.get_attribute('#annTg', 'href')), 'announcement: Telegram share link carries the text')
    p.screenshot(path=f'{OUT}/announce.png'); p.click('.ix-dlg [data-x]')
    p.goto(SITE + 'portal/inbox.html#l1'); p.wait_for_timeout(500)
    ok(p.locator('#ixReply.is-wait #rpForm').is_visible(), 'answer: a letter waiting for an answer shows the form')
    p.fill('#rpNo', '01-15/77'); p.set_input_files('#rpFile', [{'name': 'juwap.jpg', 'mimeType': 'image/jpeg', 'buffer': img}]); p.click('#rpForm [type=submit]'); p.wait_for_timeout(500)
    rp = [a for k, a in p.evaluate('window.__IX.sent') if k == 'ix_reply'][-1]['p']
    ok(rp['no'] == '01-15/77' and rp['on'] == D(0) and rp['file'].startswith('r2:') and p.locator('#ixReply.is-done .ix-replied').count() == 1, 'answer: number, date and copy saved; the card turns green')
    p.screenshot(path=f'{OUT}/answer.png', full_page=True)
    p.click('#rpClear'); p.click('dialog.ask button[value="1"]'); p.wait_for_timeout(400)
    ok([a for k, a in p.evaluate('window.__IX.sent') if k == 'ix_reply'][-1]['p']['on'] is None and any(f.get('action') == 'delete' for f in st['files']), 'answer: removing it also removes the copy')
    p.goto(SITE + 'portal/inbox.html#l2'); p.wait_for_timeout(500)
    p.click('#ixOrd'); p.wait_for_url('**/orders.html#new-general', timeout=5000); p.wait_for_timeout(800)
    ok(p.input_value('#xTitle').startswith('«Qısqı dem alıs haqqında» xatın') and '03-15-4302' in p.input_value('#xIntro') and p.locator('#xPts textarea').count() == 3, 'order: the Orders page opens a draft with the letter, its tasks and the control point')
    ok('Juwapker: Orınbasarov Nurnazar' in p.locator('#xPts textarea').first.input_value() and p.locator('.or-prev a[href="inbox.html#l2"]').count() == 1, 'order: tasks name the responsible person; a link goes back to the letter')
    p.screenshot(path=f'{OUT}/order.png', full_page=True)
    p.goto(SITE + 'portal/inbox.html#report'); p.wait_for_timeout(500)
    ok(p.locator('.ix-ring').count() == 1 and p.locator('.ix-table tbody tr').count() >= 1 and p.locator('.ix-badlist li').count() >= 1, 'report: on-time ring, table by person, late tasks')
    with p.expect_download() as dl: p.click('#repCsv')
    ok('Esabat tayarlaw' in open(dl.value.path(), encoding='utf-8-sig').read(), 'report: CSV of the tasks')
    p.screenshot(path=f'{OUT}/report.png', full_page=True)
    p.emulate_media(media='print'); p.screenshot(path=f'{OUT}/report-print.png', full_page=True); p.emulate_media(media='screen')
    p.goto(SITE + 'portal/inbox.html'); p.wait_for_timeout(500); p.click('.ix-set summary'); p.uncheck('#ixSet [name=r]'); p.click('#ixSet [type=submit]'); p.wait_for_timeout(300)
    ok([a for k, a in p.evaluate('window.__IX.sent') if k == 'ix_settings_set'][-1]['p_remind'] is False, 'reminders: the admin switch is sent')
    p.goto(SITE + 'portal/calendar.html'); p.wait_for_timeout(900)
    ok(p.locator('.kc-tag.ix').count() >= 1 and p.locator('.kc-list li.ix').count() >= 1 and p.locator('.kc-list li.ix a[href^="inbox.html#l"]').count() >= 1, 'calendar: letter dates and deadlines appear, linked to the letter')
    p.screenshot(path=f'{OUT}/calendar.png', full_page=True)
    ok(not errs, 'part 2: no page errors ' + '; '.join(errs[:3])); ctx.close()
    ctx, p, errs, st = open_page(br, '#l1', role='teacher', ixrole='doer')
    ok(p.locator('.ix-actcard').count() == 0 and p.locator('#rpForm').count() == 0 and p.locator('.ix-replyc .ix-rep').count() == 1, 'doer: sees that an answer is needed, no office actions'); ctx.close()

    # ---- edit keeps task ids ----
    ctx, p, errs, st = open_page(br, '#e2')
    p.fill('#fTitle', 'Ózgertilgen'); p.click('#ixSave'); p.wait_for_function("location.hash === '#l2'", timeout=5000)
    save = [a for k, a in p.evaluate('window.__IX.sent') if k == 'ix_save'][0]['p']
    ok([k['id'] for k in save['tasks']] == [21, 22] and save['files'] == ['r2:00000000-0000-0000-0000-0000000000f1'] and not st['put'], 'edit: task ids and saved pages kept, nothing uploaded again')
    ctx.close()

    # ---- the responsible teacher; a teacher without a task ----
    ctx, p, errs, st = open_page(br, '', role='teacher', ixrole='doer')
    ok(p.locator('.ix-row').count() == 2 and p.locator('.ix-cta').count() == 0 and p.locator('.ix-mine').count() == 2, 'doer: own letters only, no "Add"')
    p.click('.ix-row[href="#l2"]'); p.wait_for_timeout(400)
    ok(p.locator('.ix-task').count() == 1 and p.locator('[data-done="21"]').count() == 1 and p.locator('.ix-seg').count() == 0 and p.locator('#ixDel').count() == 0, 'doer: only the own task, can mark it done, no office buttons')
    p.goto(SITE + 'portal/inbox.html#new'); p.wait_for_timeout(500); ok(p.locator('#ixForm, #ixRead').count() == 0, 'doer: cannot add letters')
    p.screenshot(path=f'{OUT}/doer.png', full_page=True); ctx.close()
    ctx, p, errs, st = open_page(br, '', role='teacher', ixrole=None)
    ok(p.locator('.ix-row').count() == 0 and p.locator('.empty').count() == 1, 'teacher without a task: nothing shown'); ctx.close()

    # ---- languages and widths ----
    for lang in ['kaa', 'en', 'uz', 'ru']:
        for w in [360, 1280]:
            for h in ['', '#l2', '#new']:
                ctx, p, errs, st = open_page(br, h, lang=lang, width=w)
                if h == '#new':
                    p.set_input_files('#ixPick', [{'name': 'b.jpg', 'mimeType': 'image/jpeg', 'buffer': img}]); p.click('#ixRead'); p.wait_for_selector('#ixForm', timeout=5000)
                ok(not wide(p), f'{lang} {w} {h or "list"}: no sideways scroll'); keys = raw_keys(p); ok(not keys, f'{lang} {w} {h or "list"}: all texts translated {keys[:3]}')
                if w == 360: p.screenshot(path=f'{OUT}/{lang}-360{h.replace("#", "-")}.png', full_page=True)
                ctx.close()
    for h in ['', '#l2']:
        ctx, p, errs, st = open_page(br, h, scheme='dark'); p.screenshot(path=f'{OUT}/dark{h.replace("#", "-")}.png', full_page=True); ctx.close()
    br.close()
print(f'{len(problems)} FAILED' if problems else 'PASS  inbox page'); sys.exit(1 if problems else 0)
