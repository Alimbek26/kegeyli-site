"""Pedagogical council (portal/pedkenes.html, sql/94) in headless Chrome with fake-supabase.js and invented people.
Checks: list, new meeting, autosave (one call for quick typing), attendance and quorum, votes, notice, finish, minutes (page, Word, both
languages), members, reading by a teacher (no names, no private item), database refusals, 4 languages, 360/1280 px, no untranslated keys.
Usage: python3 portal/tests/ui/check_pedkenes.py [output folder]"""
import http.server, json, os, re, socketserver, sys, threading, zipfile
from datetime import date, timedelta
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-pedkenes'
os.makedirs(OUT, exist_ok=True)
FAKE = open(os.path.join(HERE, 'fake-supabase.js'), encoding='utf-8').read()
problems = []
D = lambda n: (date.today() + timedelta(days=n)).isoformat()

# a small stand-in for sql/94 that remembers what it is told
RPC = r"""
(function () {
  const role = window.__ROLE, mng = role === 'admin';
  const people = [{ slug: 'dir', name: 'Direktorova Mısal', role: 'Mektep direktorı', kind: 'leader' }, { slug: 'hr', name: 'Kadrova Mısal', role: 'Kadrlar boyınsha qánige', kind: 'leader' }]
    .concat(Array.from({ length: 14 }, (_, i) => ({ slug: 't' + i, name: 'Muǵallimov Mısal ' + (i + 1), role: 'Matematika', kind: 'teacher' })));
  const member = Object.fromEntries(people.map(p => [p.slug, p.slug !== 'hr']));
  const need = (n, k) => Math.ceil(n * (k === 'extra' ? 1 : 2) / 3);
  const item = (id, title, x) => ({ id, pos: id, title, speaker: 'Direktorova Mısal', heard: null, spoke: null, decision: null, resp: null, due_on: null, vote: true, votes_no: 0, votes_abs: 0, private: false, ...x });
  const mk = (id, no, held_on, status, items, came) => ({ id, year: '2026-2027', no, kind: 'regular', held_on, held_at: '15:00', place: 'Májilis zalı', chair: 'Direktorova Mısal', secretary: 'Kadrova Mısal', guests: null, status,
    notice_at: status === 'draft' ? null : '2026-12-01T09:00:00Z', items, people: people.filter(p => member[p.slug]).map((p, i) => ({ slug: p.slug, name: p.name, role: p.role, present: i < came })) });
  const DB = window.__PK = { calls: 0, m: {
    1: mk(1, 1, window.__D.old, 'closed', [item(1, '1-sherek juwmaqları', { heard: 'jasırın bayanat', decision: 'Qosımsha sabaqlar kestesi dúzilsin.', resp: 'Pán birlespeleri', due_on: '2026-12-20', votes_no: 1, votes_abs: 2 }),
      item(2, 'Jasırın oqıwshı máselesi', { private: true, decision: 'jasırın qarar' })], 12),
    2: mk(2, 2, window.__D.today, 'draft', [item(3, '2-sherek juwmaqları', {})], 0),
    3: mk(3, 3, window.__D.soon, 'announced', [item(4, 'Jańa rejeler', { decision: 'joba qarar' })], 0) } };
  const fail = (m) => ({ __error: { message: m } });
  const open = (id) => { const m = DB.m[id]; return m.status === 'closed' ? null : m; };
  const out = (m) => { const present = m.people.filter(p => p.present).length, total = m.people.length;
    const c = JSON.parse(JSON.stringify({ ...m, present, total, need: need(total, m.kind) }));
    if (!mng) { delete c.people; c.items = c.items.map(i => i.private ? { id: i.id, private: true } : m.status === 'closed' ? { ...i, heard: undefined, spoke: undefined } : { id: i.id, title: i.title, speaker: i.speaker, private: false }); }
    return c; };
  const F = {
    pk_home: () => ({ manage: mng, admin: mng, secretary: { slug: 'hr', name: 'Kadrova Mısal', account: false }, director: 'Direktorova Mısal',
      people: mng ? people.map(p => ({ ...p, member: member[p.slug], account: false })) : null,
      meetings: Object.values(DB.m).filter(m => mng || m.status !== 'draft').map(m => ({ id: m.id, year: m.year, no: m.no, kind: m.kind, held_on: m.held_on, held_at: m.held_at, place: m.place, status: m.status, items: m.items.length })).reverse() }),
    pk_get: (a) => (DB.m[a.p_id] && (mng || DB.m[a.p_id].status !== 'draft') ? out(DB.m[a.p_id]) : fail('pk: not found')),
    pk_save_meeting: (a) => { if (a.p_id === null) { DB.m[9] = { ...mk(9, a.p.no, a.p.held_on, 'draft', [], 0), place: a.p.place, kind: a.p.kind }; return 9; }
      if (a.p.no === 1) return fail('duplicate key value violates unique constraint "pk_meetings_year_id_no_key"'); Object.assign(open(a.p_id), a.p); return a.p_id; },
    pk_save_item: (a) => { if (window.__DOWN) return fail('Failed to fetch'); const m = open(a.p_meeting); if (a.p_id === null) { const id = 50 + m.items.length; m.items.push(item(id, '', { speaker: null })); return id; }
      Object.assign(m.items.find(i => i.id === a.p_id), a.p); return a.p_id; },
    pk_del_item: (a) => { const m = open(a.p_meeting); m.items = m.items.filter(i => i.id !== a.p_id); return null; },
    pk_move_item: (a) => { const l = open(a.p_meeting).items, i = l.findIndex(x => x.id === a.p_id), j = i + (a.p_up ? -1 : 1); [l[i], l[j]] = [l[j], l[i]]; return null; },
    pk_mark: (a) => { open(a.p_meeting).people.forEach(p => { if (a.p_slug === null || p.slug === a.p_slug) p.present = a.p_present; }); return null; },
    pk_announce: (a) => { const m = open(a.p_id); m.status = 'announced'; m.notice_at = new Date().toISOString(); return 7; },
    pk_close: (a) => { const m = open(a.p_id), n = m.people.filter(p => p.present).length; if (n < need(m.people.length, m.kind)) return fail('pk: quorum'); if (m.items.some(i => i.vote && !i.decision)) return fail('pk: decision'); m.status = 'closed'; return null; },
    pk_reopen: (a) => { DB.m[a.p_id].status = 'announced'; return null; }, pk_delete: (a) => { delete DB.m[a.p_id]; return null; },
    pk_set_member: (a) => { member[a.p_slug] = a.p_member; return null; }, pk_set_secretary: () => null
  };
  window.__RPCFN = F;
})();"""

class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
class S(socketserver.ThreadingTCPServer): allow_reuse_address = True; daemon_threads = True
srv = S(('127.0.0.1', 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{srv.server_address[1]}/portal/'

def open_page(br, hash_='', lang='kaa', role='admin', width=1280, scheme='light'):
    ctx = br.new_context(viewport={'width': width, 'height': 900}, color_scheme=scheme, accept_downloads=True, permissions=['clipboard-read', 'clipboard-write'])
    ctx.route('**/supabase-js*', lambda r: r.fulfill(body=FAKE, content_type='text/javascript'))
    ctx.add_init_script(f"window.__ROLE={json.dumps(role)};window.__DATA={{}};window.__D={json.dumps({'old': D(-40), 'today': D(0), 'soon': D(12)})};localStorage.setItem('portal-lang',{json.dumps(lang)});")
    ctx.add_init_script(RPC)
    p = ctx.new_page(); errs = []
    p.on('pageerror', lambda e: errs.append(str(e)))
    p.on('console', lambda m: m.type == 'error' and 'net::ERR' not in m.text and '404' not in m.text and errs.append(m.text))
    p.goto(BASE + 'pedkenes.html' + hash_); p.wait_for_selector('#view h1, #view .empty'); p.wait_for_timeout(250)
    return ctx, p, errs
def check(p, errs, label):
    if errs: problems.append(f'{label}: JS error {errs}')
    sw, vw = p.evaluate('[document.documentElement.scrollWidth, innerWidth]')
    if sw > vw + 1: problems.append(f'{label}: page is {sw}px wide on a {vw}px screen')
    raw = sorted(set(re.findall(r'\bpk_[a-z_]+\b|undefined|\bnull\b|\{[a-z]\}', p.evaluate('document.body.innerText'))))
    if raw: problems.append(f'{label}: untranslated or empty values {raw}')
def expect(c, m):
    if not c: problems.append(m)
calls = lambda p, name: p.evaluate(f'(window.__RPC || []).filter(x => x.name === "{name}").map(x => x.a)')
text = lambda p, s: p.inner_text(s)

with sync_playwright() as pw:
    br = pw.chromium.launch(**({'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}))
    for lang in ('kaa', 'en', 'uz', 'ru'):
        for width in (360, 1280):
            for role, views in (('admin', ['', '#m1', '#m2', '#b1', '#members']), ('teacher', ['', '#m1', '#m3'])):
                for v in views:
                    ctx, p, errs = open_page(br, v, lang, role, width)
                    check(p, errs, f'{role} {v or "list"} {lang} {width}')
                    if lang in ('kaa', 'en'): p.screenshot(path=f'{OUT}/{role}-{v[1:] or "list"}-{lang}-{width}.png', full_page=True)
                    ctx.close()
    ctx, p, errs = open_page(br, '#m2', 'kaa', 'admin', 1280, 'dark'); p.screenshot(path=f'{OUT}/admin-m2-dark.png', full_page=True); ctx.close()

    # a whole meeting, from new to finished
    ctx, p, errs = open_page(br)
    expect('pedkenes.html' in (p.get_attribute('#nav a.active', 'href') or ''), 'menu item not active')
    p.click('#pkNew'); p.wait_for_timeout(150)
    expect(p.input_value('#nNo') == '4', f'next number should be 4, is {p.input_value("#nNo")}')
    p.fill('#nPlace', 'Aktlar zalı'); p.fill('#nDay', D(0)); p.screenshot(path=f'{OUT}/new-dialog.png'); p.click('dialog button[type=submit]'); p.wait_for_selector('#pkAdd')
    expect('№ 4' in text(p, 'h1') and 'Aktlar zalı' in text(p, '#pkWhen'), 'new meeting did not open')
    p.click('#pkAdd'); p.wait_for_selector('.pk-item')
    expect(p.evaluate('document.activeElement.dataset.f') == 'title', 'a new item should put the cursor in its title')
    n0 = len(calls(p, 'pk_save_item'))
    p.keyboard.type('2-sherek juwmaqları', delay=10); p.fill('[data-f=decision]', 'Keste dúzilsin'); p.wait_for_timeout(1000)
    got = calls(p, 'pk_save_item')[n0:]
    expect(len(got) == 1 and got[0]['p'] == {'title': '2-sherek juwmaqları', 'decision': 'Keste dúzilsin'}, f'quick typing should be one save with both fields: {got}')
    expect('Kvorum joq' in text(p, '#pkQ') and 'Kvorum joq' in text(p, '.pk-res'), 'without people there is no quorum')
    p.click('#pkClose'); p.wait_for_timeout(150); p.click('dialog.ask button[value="1"]'); p.wait_for_timeout(300)
    expect('#m9' in p.url and 'Kvorum joq' in text(p, '#toasts'), 'finishing without a quorum should be refused with a plain message')
    for i in range(9): p.click(f'.pk-person >> nth={i}')
    expect('Jáne 1' in text(p, '#pkQ'), f'9 of 15: one more needed, page says {text(p, "#pkQ")}')
    p.click('.pk-person >> nth=9')
    expect('Kvorum bar' in text(p, '#pkQ') and 'Qabıl etildi' in text(p, '.pk-res'), '10 of 15 is a quorum')
    for _ in range(5): p.click('[data-v=votes_no][data-by="1"]')
    expect('Qabıl etilmedi' in text(p, '.pk-res') and text(p, '.pk-yes') == '5', '5 for and 5 against is not more than half')
    for _ in range(9): p.click('[data-v=votes_abs][data-by="1"]')
    expect(text(p, '[data-n=votes_abs]') == '5' and text(p, '.pk-yes') == '0', 'votes cannot pass the number present')
    for _ in range(4): p.click('[data-v=votes_no][data-by="-1"]')
    for _ in range(5): p.click('[data-v=votes_abs][data-by="-1"]')
    p.select_option('#mKind', 'extra'); p.wait_for_timeout(100)
    expect('Keminde 5' in text(p, '#pkQ'), 'extraordinary meeting: 5 of 15'); p.select_option('#mKind', 'regular')
    p.fill('#pkFind', 'misal 12'); expect(len(p.query_selector_all('.pk-person')) == 1, 'search by name without special letters'); p.fill('#pkFind', '')
    # the number is taken: the database refuses
    p.fill('#mNo', '1'); p.dispatch_event('#mNo', 'change'); p.wait_for_timeout(1000)
    expect('nomer bıyıl' in text(p, '#toasts') and 'Saqlanbadı' in text(p, '#pkSave'), 'a number used twice should be explained')
    p.fill('#mNo', '4'); p.dispatch_event('#mNo', 'change'); p.wait_for_timeout(1000)
    expect(text(p, '#pkSave') == 'Saqlandı', 'fixing the number should clear the warning')
    # internet lost while typing: kept and sent with the button
    p.evaluate('window.__DOWN = true'); p.fill('[data-f=resp]', 'Kadrova Mısal'); p.wait_for_timeout(1000)
    expect(p.is_visible('#pkRetry'), 'a lost connection should show "save again"')
    p.evaluate('window.__DOWN = false'); p.click('#pkRetry'); p.wait_for_timeout(400)
    expect(p.evaluate('window.__PK.m[9].items[0].resp') == 'Kadrova Mısal' and text(p, '#pkSave') == 'Saqlandı', 'the kept text was not sent after the connection came back')
    # notice
    p.click('#pkCopy'); p.wait_for_timeout(150)
    clip = p.evaluate('navigator.clipboard.readText()')
    expect('Aktlar zalı' in clip and '1. 2-sherek juwmaqları' in clip and 'Keste' not in clip, f'group text wrong: {clip}')
    p.click('#pkSend'); p.wait_for_timeout(150); p.click('dialog.ask button[value="1"]'); p.wait_for_timeout(400)
    expect(len(calls(p, 'pk_announce')) == 1 and p.query_selector('#pkDel') is None, 'announced meeting: notice sent once, no delete button')
    p.click('#pkClose'); p.wait_for_timeout(150); p.click('dialog.ask button[value="1"]'); p.wait_for_selector('#pkPaper p')
    paper = text(p, '#pkPaper')
    for w in ('Kegeyli rayonı qánigelestirilgen mektebi', '№ 4 bayanlaması', 'Qatnastı: 10', 'keminde 10', 'jaqlap 9, qarsı 1, biytárep 0', 'Keste dúzilsin', 'Direktorova Mısal', 'Kadrova Mısal'):
        expect(w in paper, f'minutes: "{w}" missing')
    expect('JOBA' not in paper, 'finished minutes should not say draft')
    with p.expect_download() as d: p.click('#pkWord')
    f = f'{OUT}/minutes.docx'; d.value.save_as(f); x = zipfile.ZipFile(f).read('word/document.xml').decode()
    expect('Keste dúzilsin' in x and 'Muǵallimov Mısal 14' in x and 'undefined' not in x, 'Word file: text or attendance list missing')
    p.select_option('#pkLang', 'uz'); expect('№ 4 bayonnomasi' in text(p, '#pkPaper') and 'yoqlab 9' in text(p, '#pkPaper'), 'Uzbek minutes'); p.select_option('#pkLang', 'kaa')
    p.pdf(path=f'{OUT}/minutes.pdf', prefer_css_page_size=True)
    p.goto(BASE + 'pedkenes.html#m9'); p.wait_for_timeout(300)
    expect(p.query_selector('#view input') is None and p.is_visible('#pkRe'), 'finished: read only, the admin may open it again')
    check(p, errs, 'whole meeting'); ctx.close()

    # members
    ctx, p, errs = open_page(br, '#members')
    expect('15 aǵza. Kvorum: 10' in text(p, '#pkMemN'), f'members line: {text(p, "#pkMemN")}')
    p.check('[data-s=hr]'); p.wait_for_timeout(200)
    expect(calls(p, 'pk_set_member') == [{'p_slug': 'hr', 'p_member': True}] and '16 aǵza. Kvorum: 11' in text(p, '#pkMemN'), 'ticking a member'); ctx.close()
    # an ordinary teacher
    ctx, p, errs = open_page(br, '', 'kaa', 'teacher')
    expect(p.query_selector('#pkNew') is None and len(p.query_selector_all('.pk-row')) == 2, 'teacher: no "new", no drafts')
    p.goto(BASE + 'pedkenes.html#m1'); p.wait_for_timeout(300); v = text(p, '#view')
    expect('Qosımsha sabaqlar' in v and 'Jabıq másele' in v and 'Jasırın' not in v and 'jasırın' not in v and 'Muǵallimov' not in v, 'teacher sees decisions only')
    p.goto(BASE + 'pedkenes.html#b1'); p.wait_for_timeout(400); expect('#m1' in p.url, 'teacher cannot open the minutes page')
    p.goto(BASE + 'pedkenes.html#m2'); p.wait_for_timeout(300); expect('tabılmadı' in text(p, '#view'), 'teacher: a draft is not found')
    check(p, errs, 'teacher'); ctx.close()
    br.close()
print('\n'.join('PROBLEM  ' + x for x in problems) or 'All pedagogical council checks passed'); sys.exit(bool(problems))
