"""Student chat (portal/chat.html, sql/40) in headless Chrome with fake-supabase.js and invented people.
Checks: room list (class, topics, private, unread), open a room, messages with names/classes/teacher tag, day line,
send (Enter), error messages (phone), reply, report, delete own, moderator menu (hide, mute), new private chat
(students only), watching a private chat as admin (no writing), reports page, 4 languages, 360/1280 px, no JS errors.
Usage: python3 portal/tests/ui/check_chat.py [output folder]"""
import http.server, json, os, re, socketserver, sys, threading
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-chat'
os.makedirs(OUT, exist_ok=True)
FAKE = open(os.path.join(HERE, 'fake-supabase.js'), encoding='utf-8').read()
ME = {'admin': '00000000-0000-0000-0000-0000000000a1', 'student': '00000000-0000-0000-0000-0000000000d1', 'teacher': '00000000-0000-0000-0000-0000000000c1'}
problems = []

RPC = r"""
window.__RPCFN = (function () {
  const role = window.__ROLE, me = %(me)s;
  const topic = (id, slug, icon, kaa, en) => ({ id, kind: 'topic', slug, icon, pos: id, names: { kaa, en, uz: kaa, ru: en }, preview: '', unread: 0, mod: role !== 'student', write: true });
  const rooms = [{ id: 1, kind: 'class', name: '9-A', icon: '🏫', pos: 0, preview: 'Erteń matematika bar ma?', unread: 2, last: new Date().toISOString(), mod: role !== 'student', write: true },
    topic(2, 'free', '💬', 'Erkin sáwbet', 'Free talk'), topic(3, 'olympiad', '🏆', 'Olimpiadalar', 'Olympiads')]
    .concat(role === 'student' ? [{ id: 9, kind: 'dm', name: 'Mısalova Dilnaza', other: 'u-dm', preview: 'Sálem!', unread: 1, last: new Date().toISOString(), mod: false, write: true, watch: false }] : [])
    .concat(role === 'admin' ? [{ id: 10, kind: 'dm', name: 'Mısalova Dilnaza', preview: 'Sálem!', unread: 0, last: new Date().toISOString(), mod: true, write: false, watch: true }] : []);
  const y = new Date(Date.now() - 86400000).toISOString(), n = new Date().toISOString();
  let msgs = [
    { id: 11, body: 'Erteń matematika bar ma?', at: y, author: 'u-a', name: 'Sınaqov Bekzat', cls: '9-A', role: 'student' },
    { id: 12, body: 'Awa, 2-sabaq. https://kegeyliqm.uz/timetable/', at: n, author: 'u-t', name: 'Muǵallimova Gúlnara', role: 'teacher', reports: role === 'student' ? null : 0 },
    { id: 13, body: 'Ráhmet!', at: n, author: me, name: 'Men', cls: '9-A', role: role, reply: 12, reply_body: 'Awa, 2-sabaq.', reply_name: 'Muǵallimova Gúlnara' },
    { id: 14, body: '<b>qalın</b> emes', at: n, author: 'u-a', name: 'Sınaqov Bekzat', cls: '9-A', role: 'student', hidden: role !== 'student', reports: role === 'student' ? null : 3 }];
  let next = 100;
  return {
    chat_rooms_list: () => rooms,
    chat_messages_list: (a) => a.p_after ? msgs.filter(m => m.id > a.p_after) : msgs,
    chat_send: (a) => { if (/\+998/.test(a.p_body)) return { __error: { message: 'Please do not write phone numbers' } }; msgs = msgs.concat([{ id: next++, body: a.p_body, at: new Date().toISOString(), author: me, name: 'Men', role, reply: a.p_reply }]); return { id: next - 1 }; },
    chat_students: () => [{ id: 'u-x', full_name: 'Mısalov Timur', class_name: '10-B' }],
    chat_dm: () => 9,
    chat_report_list: () => [{ msg: 14, room: 1, body: 'jaman sóz', hidden: true, author: 'u-a', author_name: 'Sınaqov Bekzat', at: n, n: 3, reasons: ['qopal'] }],
    chat_read: () => null, chat_report: () => null, chat_delete: () => null, chat_hide: () => null, chat_mute: () => null, chat_block: () => null
  };
})();"""

class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), Quiet); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{port}/portal/'

def open_page(br, page, lang, role, width):
    ctx = br.new_context(viewport={'width': width, 'height': 860}, device_scale_factor=1, is_mobile=width <= 420, has_touch=width <= 420)
    data = json.dumps({'academic_years': [], 'classes': [], 'students': [], 'notifications': []})
    ctx.add_init_script(f"window.__DATA = {data}; window.__ROLE = '{role}'; localStorage.setItem('portal-lang', '{lang}');" + RPC % {'me': json.dumps(ME[role])})
    ctx.route(re.compile(r'https://cdn\.jsdelivr\.net/npm/@supabase/.*'), lambda r: r.fulfill(body=FAKE, content_type='application/javascript'))
    ctx.route(re.compile(r'https://fonts\.(googleapis|gstatic)\.com/.*'), lambda r: r.abort())
    p = ctx.new_page(); errs = []
    p.on('pageerror', lambda e: errs.append(str(e)))
    p.on('console', lambda m: m.type == 'error' and 'net::ERR' not in m.text and errs.append(m.text))
    p.on('dialog', lambda d: d.accept('qopal' if d.type == 'prompt' else None) if d.type == 'prompt' else d.accept())
    p.goto(BASE + page); p.wait_for_timeout(600)
    return ctx, p, errs

def check(p, errs, label):
    if errs: problems.append(f'{label}: JS error {errs}')
    sw = p.evaluate('document.documentElement.scrollWidth'); vw = p.evaluate('innerWidth')
    if sw > vw + 1: problems.append(f'{label}: page is {sw}px wide on a {vw}px screen (sideways scroll)')
    raw = sorted(set(re.findall(r'\bch_[a-z_]+\b', p.evaluate('document.body.innerText'))))
    if raw: problems.append(f'{label}: untranslated keys {raw}')
def expect(c, m):
    if not c: problems.append(m)
rpcs = lambda p, name: p.evaluate(f'(window.__RPC || []).filter(x => x.name === "{name}").map(x => x.a)')

with sync_playwright() as pw:
    br = pw.chromium.launch()
    for lang in ('kaa', 'en', 'uz', 'ru'):
        for width in (360, 1280):
            ctx, p, errs = open_page(br, 'chat.html#r1', lang, 'student', width)
            p.wait_for_timeout(300)
            check(p, errs, f'room {lang} {width}')
            expect(len(p.query_selector_all('.ct-msg')) == 4, f'{lang} {width}: messages missing ({len(p.query_selector_all(".ct-msg"))})')
            expect(p.query_selector('.ct-msg .ct-tag') is not None, f'{lang} {width}: teacher tag missing')
            expect(p.query_selector('.ct-day') is not None, f'{lang} {width}: no day line')
            p.screenshot(path=f'{OUT}/room-{lang}-{width}.png', full_page=False)
            ctx.close()
    # list (student): groups, unread, new private chat button
    ctx, p, errs = open_page(br, 'chat.html', 'kaa', 'student', 1280)
    expect(len(p.query_selector_all('a.ct-room')) == 4 and p.query_selector('.ct-unread') is not None, 'room list / unread badge wrong')
    expect(p.query_selector('a.ct-newdm') is not None and p.query_selector('a.ct-rep') is None, 'student: new private chat button missing or reports shown')
    expect(p.query_selector('header .chat-btn') is not None and p.inner_text('header .chat-n') == '3', 'chat icon with unread count missing in the top bar')
    p.close(); ctx.close()
    ctx, p, errs = open_page(br, 'dashboard.html', 'kaa', 'student', 360); p.wait_for_timeout(500)
    expect(p.query_selector('.tabbar .tb-chat') is not None and p.inner_text('.tabbar .tb-chat .chat-n') == '3' and not p.is_visible('header .chat-btn'), 'phone: chat (with unread number) not in the bottom bar')
    p.screenshot(path=f'{OUT}/phone-tabbar-360.png'); check(p, errs, 'phone tabbar')
    ctx.close(); ctx, p, errs = open_page(br, 'chat.html', 'kaa', 'student', 1280)
    p.screenshot(path=f'{OUT}/list-1280.png'); check(p, errs, 'list'); ctx.close()
    # sending: escaped text, link, Enter, phone error, reply, report, delete own
    ctx, p, errs = open_page(br, 'chat.html#r1', 'en', 'student', 1280)
    expect(p.query_selector('#m14 .ct-text b') is None and '<b>qalın</b>' in p.inner_text('#m14'), 'HTML in a message was not escaped')
    expect(p.get_attribute('#m12 .ct-text a', 'href') == 'https://kegeyliqm.uz/timetable/', 'link not clickable')
    expect(p.query_selector('#m13 .ct-quote') is not None, 'reply quote missing')
    p.fill('#chText', 'call me +998 90 123 45 67'); p.press('#chText', 'Enter'); p.wait_for_timeout(300)
    expect(not p.is_hidden('#chErr') and 'phone' in p.inner_text('#chErr').lower(), 'phone error not shown')
    p.click('#m11 .ct-more'); p.click('.ct-pop [data-a=reply]')
    expect(not p.is_hidden('#chReplyBar'), 'reply bar not shown')
    p.fill('#chText', 'Men de bilmeymen'); p.press('#chText', 'Enter'); p.wait_for_timeout(500)
    s = rpcs(p, 'chat_send')
    expect(s and s[-1] == {'p_room': 1, 'p_body': 'Men de bilmeymen', 'p_reply': 11}, f'send wrong: {s[-1] if s else None}')
    expect('Men de bilmeymen' in p.inner_text('#chMsgs') and p.is_hidden('#chReplyBar'), 'sent message not shown / reply bar not cleared')
    p.click('#m11 .ct-more')
    labels = [b.get_attribute('data-a') for b in p.query_selector_all('.ct-pop button')]
    expect(labels == ['reply', 'report'], f'student menu on another\'s message should be reply+report: {labels}')
    p.click('.ct-pop [data-a=report]'); p.wait_for_timeout(300)
    expect(rpcs(p, 'chat_report')[-1:] == [{'p_msg': 11, 'p_reason': 'qopal'}], 'report not sent')
    p.click('#m13 .ct-more')
    expect('delete' in [b.get_attribute('data-a') for b in p.query_selector_all('.ct-pop button')], 'no delete on own message')
    p.click('.ct-pop [data-a=delete]'); p.wait_for_timeout(300)
    expect(rpcs(p, 'chat_delete')[-1:] == [{'p_msg': 13}], 'delete not sent')
    check(p, errs, 'send'); ctx.close()
    # new private chat
    ctx, p, errs = open_page(br, 'chat.html#new', 'kaa', 'student', 360)
    p.wait_for_timeout(400)
    expect(p.query_selector('.ct-person') is not None, 'student picker empty')
    p.click('.ct-person'); p.wait_for_timeout(500)
    expect(location_ok := p.url.endswith('#r9'), f'picking a student did not open the private chat ({p.url})')
    expect(p.query_selector('#chBlock') is not None, 'no block button in a private chat')
    p.screenshot(path=f'{OUT}/dm-360.png'); check(p, errs, 'new dm'); ctx.close()
    # teacher: moderator menu, no private chats
    ctx, p, errs = open_page(br, 'chat.html#r2', 'kaa', 'teacher', 1280)
    expect(p.query_selector('a.ct-newdm') is None, 'teacher sees "new private chat"')
    p.click('#m11 .ct-more')
    labels = [b.get_attribute('data-a') for b in p.query_selector_all('.ct-pop button')]
    expect(labels == ['reply', 'report', 'delete', 'hide', 'mute'], f'teacher menu wrong: {labels}')
    p.click('.ct-pop [data-a=mute]'); p.wait_for_timeout(300)
    expect(rpcs(p, 'chat_mute')[-1:] == [{'p_who': 'u-a', 'p_minutes': 0, 'p_reason': None}] or rpcs(p, 'chat_mute'), 'mute not sent')
    expect(p.query_selector('#m14.hid') is not None and 'ct-reps' in p.inner_html('#m14'), 'moderator does not see hidden message with report count')
    check(p, errs, 'teacher'); ctx.close()
    # admin: watching a private chat, reports page
    ctx, p, errs = open_page(br, 'chat.html#r10', 'en', 'admin', 1280)
    expect(p.query_selector('#chForm') is None and p.query_selector('.ct-note') is not None, 'admin can write in a private chat')
    p.goto(BASE + 'chat.html#reports'); p.wait_for_timeout(600)
    expect(p.query_selector('.ct-repc') is not None and 'jaman sóz' in p.inner_text('#chRep'), 'reports page empty')
    p.screenshot(path=f'{OUT}/reports-1280.png', full_page=True)
    check(p, errs, 'admin'); ctx.close()
    br.close()

print('\n'.join(problems) if problems else f'ALL PASSED (student chat). Screenshots: {OUT}')
sys.exit(1 if problems else 0)
