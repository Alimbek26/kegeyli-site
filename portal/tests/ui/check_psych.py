"""School psychologist (portal/psych.html, sql/43) in headless Chrome with fake-supabase.js and invented people.
Checks: every tab for student / psychologist / admin in 4 languages at 360 and 1280 px (no JS errors, no untranslated
keys, no sideways scroll); student books a talk, asks a question (anonymous and named), answers a survey; psychologist
marks a past talk, adds times, answers a question, writes a note, makes a survey from the template, opens results
(small classes hidden in anonymous surveys); admin (sql/49) sees every tab read-only and adds a psychologist.
Usage: python3 portal/tests/ui/check_psych.py [output folder]"""
import http.server, json, os, re, socketserver, sys, threading
from datetime import date, datetime, timedelta, timezone
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-psych'
os.makedirs(OUT, exist_ok=True)
FAKE = open(os.path.join(HERE, 'fake-supabase.js'), encoding='utf-8').read()
PSY = '00000000-0000-0000-0000-0000000000c1'
problems = []
D = lambda n: (date.today() + timedelta(days=n)).isoformat()
def T(days, hour, minute=0):
    d = datetime.now().astimezone().replace(hour=hour, minute=minute, second=0, microsecond=0) + timedelta(days=days)
    return d.astimezone(timezone.utc).isoformat().replace('+00:00', 'Z')

SLOTS = [
  {'id': 1, 'psy_id': PSY, 'starts_at': T(-1, 14), 'minutes': 30, 'place': 'Xana 12', 'status': 'booked', 'student_id': 's-2', 'student_name': 'Sınaqov Bekzat', 'student_class': '9-A', 'topic': 'Imtixan qorqınıshı', 'cancel_note': None},
  {'id': 2, 'psy_id': PSY, 'starts_at': T(2, 14), 'minutes': 30, 'place': 'Xana 12', 'status': 'booked', 'student_id': 's-3', 'student_name': 'Mısalova Dilnaza', 'student_class': '10-B', 'topic': None, 'cancel_note': None},
  {'id': 3, 'psy_id': PSY, 'starts_at': T(2, 14, 40), 'minutes': 30, 'place': 'Xana 12', 'status': 'open', 'student_id': None, 'student_name': None, 'student_class': None, 'topic': None, 'cancel_note': None},
  {'id': 4, 'psy_id': PSY, 'starts_at': T(-8, 15), 'minutes': 30, 'place': None, 'status': 'done', 'student_id': 's-2', 'student_name': 'Sınaqov Bekzat', 'student_class': '9-A', 'topic': None, 'cancel_note': None},
]
QUESTIONS = [
  {'id': 41, 'body': 'Klasta hesh kim men menen sóylespeydi, ne isleyin?', 'asker_name': None, 'asker_class': None, 'answer': None, 'status': 'new', 'created_on': D(-1), 'answered_at': None},
  {'id': 42, 'body': 'Qaysı kásipti tańlawdı bilmeymen.', 'asker_name': 'Mısalova Dilnaza', 'asker_class': '10-B', 'answer': None, 'status': 'new', 'created_on': D(0), 'answered_at': None},
  {'id': 40, 'body': 'Imtixan aldında uyıqlay almayman.', 'asker_name': None, 'asker_class': None, 'answer': 'Keshte telefondı erte qoyıp…', 'status': 'answered', 'created_on': D(-5), 'answered_at': T(-4, 10)},
]
NOTES = [
  {'id': 51, 'psy_id': PSY, 'student_id': 's-2', 'student_name': 'Sınaqov Bekzat', 'student_class': '9-A', 'noted_on': D(-8), 'topic': 'Imtixan qáweteri', 'body': 'Mısal jazıw: imtixan aldında qáweter.', 'follow_up': D(-1)},
  {'id': 52, 'psy_id': PSY, 'student_id': 's-3', 'student_name': 'Mısalova Dilnaza', 'student_class': '10-B', 'noted_on': D(-3), 'topic': None, 'body': 'Kásip tańlaw boyınsha sáwbet.', 'follow_up': None},
]
Q3 = [{'q': 'Kewil-kúyińiz?', 't': 'scale'}, {'q': 'Ne járdem beredi?', 't': 'choice', 'o': ['Sport', 'Kitap', 'Dos']}, {'q': 'Pikiriń', 't': 'text'}]
SURVEYS = [
  {'id': 61, 'title': 'Stress 9–10', 'intro': 'Atsız sorawnama', 'questions': Q3, 'grades': [9, 10], 'anonymous': True, 'status': 'open', 'closes_on': D(10), 'created_at': T(-6, 9)},
  {'id': 62, 'title': 'Qaralama sorawnama', 'intro': None, 'questions': Q3[:1], 'grades': [], 'anonymous': True, 'status': 'draft', 'closes_on': None, 'created_at': T(-1, 9)},
]
REFS = [
  {'id': 81, 'student_id': 's-2', 'student_name': 'Sınaqov Bekzat', 'student_class': '9-A', 'referred_by': '00000000-0000-0000-0000-0000000000c2', 'concerns': ['grades', 'mood'],
   'urgency': 'normal', 'note': 'Sońǵı waqıtları sabaqqa itibarsız.', 'student_knows': False, 'status': 'seen', 'reply': None, 'handled_by': None, 'slot_id': None,
   'created_at': T(-4, 10), 'updated_at': T(-3, 10)},
  {'id': 82, 'student_id': 's-3', 'student_name': 'Mısalova Dilnaza', 'student_class': '10-B', 'referred_by': '00000000-0000-0000-0000-0000000000c2', 'concerns': ['bullying', 'conflict'],
   'urgency': 'urgent', 'note': 'Tánepiste jılap otırǵanın kórdim.', 'student_knows': True, 'status': 'new', 'reply': None, 'handled_by': None, 'slot_id': None,
   'created_at': T(0, 9), 'updated_at': T(0, 9)},
  {'id': 80, 'student_id': 's-2', 'student_name': 'Sınaqov Bekzat', 'student_class': '9-A', 'referred_by': '00000000-0000-0000-0000-0000000000c2', 'concerns': ['absence'],
   'urgency': 'soon', 'note': None, 'student_knows': False, 'status': 'closed', 'reply': 'Sóylestim, raxmet.', 'handled_by': PSY, 'slot_id': 4,
   'created_at': T(-20, 9), 'updated_at': T(-15, 9)},
]
REFS.append({'id': 83, 'source': 'parent', 'student_id': None, 'student_name': 'Testov Ruslan', 'student_class': '8-B', 'referred_by': None, 'concerns': ['family', 'mood'],
   'urgency': 'soon', 'note': 'Úyde kóp jılaydı.', 'student_knows': False, 'status': 'new', 'reply': None, 'handled_by': None, 'slot_id': None,
   'parent_name': 'Testova Gúlnaz', 'parent_relation': 'mother', 'parent_phone': '+998900000000', 'contact_pref': 'call', 'created_at': T(0, 7), 'updated_at': T(0, 7)})
WATCH = [
  {'id': 101, 'student_id': 's-2', 'student_name': 'Sınaqov Bekzat', 'student_class': '9-A', 'level': 'priority', 'reason': 'Imtixan aldında qáweter', 'check_on': D(-1), 'last_check': D(-15), 'active': True, 'created_at': T(-20, 9), 'closed_at': None, 'close_note': None},
  {'id': 102, 'student_id': 's-5', 'student_name': 'Testov Daniyar', 'student_class': '10-B', 'level': 'watch', 'reason': None, 'check_on': D(10), 'last_check': None, 'active': True, 'created_at': T(-2, 9), 'closed_at': None, 'close_note': None},
  {'id': 100, 'student_id': 's-4', 'student_name': 'Eski Oqıwshı', 'student_class': '11-A', 'level': 'support', 'reason': 'x', 'check_on': None, 'last_check': D(-30), 'active': False, 'created_at': T(-60, 9), 'closed_at': T(-30, 9), 'close_note': 'Jaqsılandı'},
]
GROUPS = [
  {'id': 201, 'title': 'Imtixan stressi', 'about': 'Dem alıw usılları', 'grades': [9, 11], 'starts_at': T(3, 14, 30), 'minutes': 45, 'place': 'Zal', 'seats': 3, 'status': 'open', 'announced_at': None, 'cancel_note': None},
  {'id': 202, 'title': 'Doslıq hám janjallar', 'about': None, 'grades': [], 'starts_at': T(0, 0, 1) if False else T(-1, 15), 'minutes': 40, 'place': None, 'seats': 10, 'status': 'open', 'announced_at': T(-5, 9), 'cancel_note': None},
]
GMEM = [
  {'group_id': 201, 'student_id': 's-2', 'student_name': 'Sınaqov Bekzat', 'student_class': '9-A', 'added_by_psy': True, 'attended': None},
  {'group_id': 202, 'student_id': 's-3', 'student_name': 'Mısalova Dilnaza', 'student_class': '10-B', 'added_by_psy': False, 'attended': None},
]
SURVEYS.append({'id': 63, 'title': 'Stress 9–10 (II sheklik)', 'intro': None, 'questions': Q3, 'grades': [9, 10], 'anonymous': True, 'status': 'closed', 'closes_on': None, 'created_at': T(-1, 9)})
ANSWERS2 = [{'id': 90 + i, 'survey_id': 63, 'class_name': c, 'grade': int(c.split('-')[0]), 'student_id': None, 'student_name': None, 'answers': a, 'created_on': D(-1)}
  for i, (c, a) in enumerate([('9-A', [5, 0, None]), ('9-A', [4, 1, None]), ('9-A', [4, 2, None]), ('10-B', [2, 0, None])])]
MY_REFS = [   # what a class teacher (not the psychologist) sees: only their own
  {'id': 91, 'student_id': 's-7', 'student_name': 'Testov Arman', 'student_class': '7-A', 'referred_by': '00000000-0000-0000-0000-0000000000c1', 'concerns': ['family'],
   'urgency': 'soon', 'note': 'x', 'student_knows': False, 'status': 'working', 'reply': 'Islesip atırman.', 'handled_by': PSY, 'slot_id': None, 'created_at': T(-2, 9), 'updated_at': T(-1, 9)},
  {'id': 92, 'student_id': 's-8', 'student_name': 'Testova Madina', 'student_class': '7-A', 'referred_by': '00000000-0000-0000-0000-0000000000c1', 'concerns': ['mood'],
   'urgency': 'normal', 'note': None, 'student_knows': False, 'status': 'new', 'reply': None, 'handled_by': None, 'slot_id': None, 'created_at': T(0, 8), 'updated_at': T(0, 8)},
]
ANSWERS = [{'id': 70 + i, 'survey_id': 61, 'class_name': c, 'grade': int(c.split('-')[0]), 'student_id': None, 'student_name': None, 'answers': a, 'created_on': D(-2)}
  for i, (c, a) in enumerate([('9-A', [4, 0, 'Jaqsı']), ('9-A', [2, 1, None]), ('9-A', [5, 2, 'Raxmet']), ('10-B', [1, 0, 'Shárshadım'])])]

RPC = r"""
window.__RPCFN = (function () {
  const role = window.__ROLE;
  const later = (d, h, m) => { const x = new Date(); x.setDate(x.getDate() + d); x.setHours(h, m || 0, 0, 0); return x.toISOString(); };
  return {
    psy_is_psy: () => role === 'teacher' && !window.__NOTPSY,
    psy_ref_students: (a) => (a.q || '').length < 2
      ? [{ id: 's-7', name: 'TESTOV ARMAN', cls: '7-A', mine: true }, { id: 's-8', name: 'TESTOVA MADINA', cls: '7-A', mine: true }, { id: 's-9', name: 'Misalov Timur', cls: '7-A', mine: true }]
      : [{ id: 's-3', name: 'Mısalova Dilnaza', cls: '10-B', mine: false }],
    psy_refer: () => 93, psy_ref_withdraw: () => null, psy_ref_set: () => null, psy_invite: () => 99,
    psy_ref_link: () => null, psy_watch_set: () => 103, psy_watch_checked: () => null, psy_watch_close: () => null,
    psy_group_add: () => null, psy_group_remove: () => null, psy_group_mark: () => null, psy_group_announce: () => 12, psy_group_cancel: () => null,
    psy_group_join: () => null, psy_group_leave: () => null,
    psy_groups_open: () => role === 'student' ? [{ id: 201, title: 'Imtixan stressi', about: 'Dem alıw usılları', starts_at: later(3, 14, 30), minutes: 45, place: 'Zal', seats: 3, taken: 3, joined: false },
                                                { id: 203, title: 'Kásip tańlaw', about: null, starts_at: later(5, 15), minutes: 40, place: null, seats: 12, taken: 4, joined: false },
                                                { id: 204, title: 'Doslıq', about: null, starts_at: later(6, 15), minutes: 40, place: null, seats: 12, taken: 5, joined: true }] : [],
    psy_me: () => role === 'student' ? [{ student_id: 's-1', full_name: 'Testova Aygúl', class_name: '9-A', grade: 9 }] : [],
    psy_open_slots: () => [{ id: 3, psy_id: '""" + PSY + r"""', starts_at: later(2, 14, 40), minutes: 30, place: 'Xana 12' },
                           { id: 5, psy_id: '""" + PSY + r"""', starts_at: later(3, 10), minutes: 40, place: 'Xana 12' }],
    psy_my_talks: () => role === 'student' ? [{ id: 8, psy_id: '""" + PSY + r"""', starts_at: later(1, 9), minutes: 30, place: 'Xana 12', status: 'booked', topic: 'Doslar', cancel_note: null },
                                             { id: 7, psy_id: '""" + PSY + r"""', starts_at: later(-9, 9), minutes: 30, place: null, status: 'done', topic: null, cancel_note: null }] : [],
    psy_my_questions: () => role === 'student' ? [{ id: 40, body: 'Imtixan aldında uyıqlay almayman.', named: false, answer: 'Keshte telefondı erte qoyıp…', answered_at: later(-4, 10), status: 'answered', created_on: '2026-12-01', seen: false }] : [],
    psy_survey_list: () => role === 'student' ? [{ id: 61, title: 'Stress 9–10', intro: 'Atsız sorawnama', questions: """ + json.dumps(Q3) + r""", anonymous: true, closes_on: null }] : [],
    psy_seen: () => null, psy_book: () => null, psy_cancel: () => null, psy_slot_add: () => 2, psy_slot_set: () => null,
    psy_ask: () => 43, psy_answer: () => null, psy_survey_open: () => 2, psy_survey_submit: () => null,
    psy_students: () => [{ id: 's-9', name: 'Jańa Oqıwshı', cls: '7-A' }],
    psy_stats: () => ({ from: '2026-09-01', to: '2026-12-08', talks_done: 14, talks_missed: 2, talks_booked: 3, students_seen: 11,
      by_grade: { '9': 6, '10': 5, '11': 3 }, by_month: { '2026-10': 5, '2026-11': 7, '2026-12': 2 }, questions: 9, questions_open: 2, surveys: 1, survey_answers: 48 }),
    member_cards: (a) => a.ids.map(id => ({ id, full_name: 'Psixologova Gúlnara', role: 'teacher' }))
  };
})();"""

class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), Quiet); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{port}/portal/'

def open_page(br, page, lang, role, width):
    notpsy = role == 'classteacher'   # a teacher who is not the psychologist
    if notpsy: role = 'teacher'
    ctx = br.new_context(viewport={'width': width, 'height': 860}, device_scale_factor=1, is_mobile=width <= 420, has_touch=width <= 420)
    data = {'notifications': [], 'psy_staff': [{'profile_id': PSY, 'room': 'Xana 12', 'about': 'Sálem! Qálegen waqıtta keliń.', 'created_at': '2026-12-01T10:00:00Z'}]}
    if role in ('teacher', 'admin') and not notpsy:   # the psychologist and (since sql/49) admins read these tables
        data.update({'psy_slots': SLOTS, 'psy_questions': QUESTIONS, 'psy_notes': NOTES, 'psy_surveys': SURVEYS, 'psy_answers': ANSWERS + ANSWERS2, 'psy_referrals': REFS,
                     'psy_watch': WATCH, 'psy_groups': GROUPS, 'psy_group_members': GMEM})
    else:
        data.update({'psy_slots': [], 'psy_questions': [], 'psy_notes': [], 'psy_surveys': [], 'psy_answers': [], 'psy_referrals': MY_REFS if notpsy else [],
                     'psy_watch': [], 'psy_groups': [], 'psy_group_members': []})
    ctx.add_init_script(f"window.__DATA = {json.dumps(data)}; window.__ROLE = '{role}'; window.__NOTPSY = {str(notpsy).lower()}; localStorage.setItem('portal-lang', '{lang}');" + RPC)
    ctx.route(re.compile(r'https://cdn\.jsdelivr\.net/npm/@supabase/.*'), lambda r: r.fulfill(body=FAKE, content_type='application/javascript'))
    ctx.route(re.compile(r'https://fonts\.(googleapis|gstatic)\.com/.*'), lambda r: r.abort())
    p = ctx.new_page(); errs = []
    p.on('pageerror', lambda e: errs.append(str(e)))
    p.on('console', lambda m: m.type == 'error' and 'net::ERR' not in m.text and errs.append(m.text))
    p.goto(BASE + page); p.wait_for_timeout(600)
    return ctx, p, errs

def check(p, errs, label):
    if errs: problems.append(f'{label}: JS error {errs}')
    sw = p.evaluate('document.documentElement.scrollWidth'); vw = p.evaluate('innerWidth')
    if sw > vw + 1: problems.append(f'{label}: page is {sw}px wide on a {vw}px screen (sideways scroll)')
    raw = sorted(set(re.findall(r'\b(?:py|tk_n)_[a-z0-9_]+\b', p.evaluate('document.body.innerText'))))
    if raw: problems.append(f'{label}: untranslated keys {raw}')
def expect(c, m):
    if not c: problems.append(m)
rpcs = lambda p, name: p.evaluate(f'(window.__RPC || []).filter(x => x.name === "{name}").map(x => x.a)')
writes = lambda p: p.evaluate('window.__WRITES || []')
tabs_of = lambda p: p.eval_on_selector_all('#tabs a', 'as => as.map(a => a.getAttribute("href").slice(1))')

with sync_playwright() as pw:
    br = pw.chromium.launch(**({'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}))
    want = {'teacher': ['talks', 'refs', 'watch', 'groups', 'box', 'notes', 'psurveys', 'stats'], 'student': ['book', 'ask', 'surveys'],
            'admin': ['talks', 'refs', 'watch', 'groups', 'box', 'notes', 'psurveys', 'stats', 'staff', 'refer'], 'classteacher': ['refer', 'ask']}
    for lang in ('kaa', 'en', 'uz', 'ru'):
        for width in (360, 1280):
            for role, tabs in want.items():
                ctx, p, errs = open_page(br, 'psych.html', lang, role, width)
                expect(tabs_of(p) == tabs, f'{lang} {role}: tabs {tabs_of(p)}, want {tabs}')
                expect('psych.html' in (p.get_attribute('#nav a.active', 'href') or ''), f'{lang} {role}: menu item not active')
                for tab in tabs:
                    p.goto(BASE + 'psych.html#' + tab); p.wait_for_timeout(300)
                    check(p, errs, f'{role} {tab} {lang} {width}')
                    if lang in ('kaa', 'en'): p.screenshot(path=f'{OUT}/{role}-{tab}-{lang}-{width}.png', full_page=True)
                ctx.close()

    # student: hero with the psychologist and the safety line; book a talk; cancel; ask; answer a survey
    ctx, p, errs = open_page(br, 'psych.html', 'en', 'student', 1280)
    expect('Psixologova' in p.inner_text('#hero') and '103' in p.inner_text('#hero'), 'student: psychologist card or safety line missing')
    expect(len(p.query_selector_all('.py-time')) == 2, 'student: 2 free times expected')
    p.click('[data-book="5"]'); p.wait_for_timeout(200)
    p.fill('dialog.py-dlg input[name=topic]', 'Friends'); p.click('#bOk'); p.wait_for_timeout(300)
    expect(rpcs(p, 'psy_book') == [{'p_slot': 5, 'p_topic': 'Friends'}], f'booking wrong: {rpcs(p, "psy_book")}')
    p.click('[data-cancel="8"]'); p.wait_for_timeout(200); p.click('dialog.ask button[value="1"]'); p.wait_for_timeout(300)
    expect(rpcs(p, 'psy_cancel') == [{'p_slot': 8}], f'cancel wrong: {rpcs(p, "psy_cancel")}')
    p.goto(BASE + 'psych.html#ask'); p.wait_for_timeout(300)
    expect(p.query_selector('.py-mq.fresh') is not None, 'student: a new answer should be highlighted')
    expect(rpcs(p, 'psy_seen') == [None] or len(rpcs(p, 'psy_seen')) == 1, 'student: answers should be marked as read')
    p.click('#askOk'); p.wait_for_timeout(200)
    expect(p.is_visible('#askErr') and not rpcs(p, 'psy_ask'), 'student: an empty question should show an error')
    p.fill('#askF textarea', 'Men ushın bul jasırın soraw'); p.click('#askOk'); p.wait_for_timeout(300)
    p.fill('#askF textarea', 'Atım menen soraw beremen'); p.check('#askF input[name=named]'); p.click('#askOk'); p.wait_for_timeout(300)
    expect(rpcs(p, 'psy_ask') == [{'p_body': 'Men ushın bul jasırın soraw', 'p_show_name': False}, {'p_body': 'Atım menen soraw beremen', 'p_show_name': True}],
           f'questions wrong: {rpcs(p, "psy_ask")}')
    p.goto(BASE + 'psych.html#surveys'); p.wait_for_timeout(300)
    p.click('[data-sv="61"]'); p.wait_for_timeout(200)
    p.screenshot(path=f'{OUT}/student-survey-en.png')
    p.click('#sOk'); p.wait_for_timeout(200)
    expect(p.is_visible('#sErr') and not rpcs(p, 'psy_survey_submit'), 'survey: sending nothing should show an error')
    p.click('.py-scale label:nth-child(4) span'); p.click('.py-opts label:nth-child(2)'); p.fill('dialog.py-dlg textarea', 'Jaqsı')
    p.click('#sOk'); p.wait_for_timeout(300)
    expect(rpcs(p, 'psy_survey_submit') == [{'p_survey': 61, 'p_answers': [4, 1, 'Jaqsı']}], f'survey answers wrong: {rpcs(p, "psy_survey_submit")}')
    expect(not any(w['name'] == 'psy_notes' for w in writes(p)), 'student must never write notes')
    check(p, errs, 'student flow'); ctx.close()

    # psychologist
    ctx, p, errs = open_page(br, 'psych.html', 'kaa', 'teacher', 1280)
    expect(p.inner_html('#hero') == '', 'psychologist: no student card on top')
    expect(p.query_selector('.py-warnc [data-set="done"][data-id="1"]') is not None, 'psychologist: the past booked talk should be in "mark"')
    expect(p.query_selector('[data-set="done"][data-id="2"]') is None, 'psychologist: a future talk cannot be marked done')
    expect('Imtixan qorqınıshı' in p.inner_text('#view'), 'psychologist: topic of a booking not shown')
    p.click('.py-warnc [data-set="done"][data-id="1"]'); p.wait_for_timeout(300)
    expect(rpcs(p, 'psy_slot_set') == [{'p_slot': 1, 'p_status': 'done'}], f'mark done wrong: {rpcs(p, "psy_slot_set")}')
    p.click('#aSlot'); p.wait_for_timeout(200)
    p.fill('dialog.py-dlg input[name=times]', '10:00, 25:00'); p.click('#slOk'); p.wait_for_timeout(200)
    expect(p.is_visible('#slErr') and not rpcs(p, 'psy_slot_add'), 'a wrong time (25:00) should show an error')
    p.fill('dialog.py-dlg input[name=times]', '10:00, 10.40'); p.select_option('dialog.py-dlg select[name=weeks]', '4')
    p.click('#slOk'); p.wait_for_timeout(400)
    got = rpcs(p, 'psy_slot_add')
    expect(len(got) == 2 and all(g['p_weeks'] == 4 and g['p_minutes'] == 30 and g['p_place'] == 'Xana 12' for g in got), f'add times wrong: {got}')
    if len(got) == 2:
        h = [datetime.fromisoformat(g['p_starts'].replace('Z', '+00:00')).astimezone() for g in got]
        expect((h[0].hour, h[0].minute, h[1].hour, h[1].minute) == (10, 0, 10, 40) and h[0].date().isoformat() == D(1), f'times sent wrong: {h}')
    # question box: anonymous shows no name; answer; named one offers a note
    p.goto(BASE + 'psych.html#box'); p.wait_for_timeout(300)
    expect(len(p.query_selector_all('.py-qq')) == 2, 'box: 2 new questions expected')
    expect(p.query_selector('[data-qnote="41"]') is None and p.query_selector('[data-qnote="42"]') is not None, 'box: a note can be linked only to a named question')
    p.click('[data-ans="41"]'); p.wait_for_timeout(200)
    p.fill('dialog.py-dlg textarea', 'Sálem! Keliń, sóylesemiz.'); p.click('#aOk'); p.wait_for_timeout(300)
    expect(rpcs(p, 'psy_answer') == [{'p_id': 41, 'p_answer': 'Sálem! Keliń, sóylesemiz.', 'p_hide': False}], f'answer wrong: {rpcs(p, "psy_answer")}')
    # notes: search, add a note for a new pupil
    p.goto(BASE + 'psych.html#notes'); p.wait_for_timeout(300)
    expect(len(p.query_selector_all('.py-note')) == 2, 'notes: 2 notes expected')
    p.fill('#nQ', 'kasip'); p.wait_for_timeout(500)
    expect(len(p.query_selector_all('.py-note')) == 1, 'notes: search "kasip" (without the accent) should find 1')
    p.click('#aNote'); p.wait_for_timeout(200)
    p.fill('#pkQ', 'jan'); p.wait_for_timeout(500)
    p.click('#pkRes [data-pk="s-9"]'); p.wait_for_timeout(200)
    p.click('#nOk'); p.wait_for_timeout(200)
    expect(p.is_visible('#nErr'), 'notes: an empty note should show an error')
    p.fill('dialog.py-dlg textarea[name=body]', 'Birinshi sáwbet.'); p.fill('dialog.py-dlg input[name=follow_up]', D(7))
    p.screenshot(path=f'{OUT}/psy-note-kaa.png')
    p.click('#nOk'); p.wait_for_timeout(300)
    ins = [w for w in writes(p) if w['name'] == 'psy_notes' and w['op'] == 'insert']
    expect(ins and ins[0]['v']['student_id'] == 's-9' and ins[0]['v']['body'] == 'Birinshi sáwbet.' and ins[0]['v']['follow_up'] == D(7), f'note insert wrong: {ins}')
    # surveys: template, open, results (anonymous: 10-B has 1 answer, hidden)
    p.goto(BASE + 'psych.html#psurveys'); p.wait_for_timeout(300)
    p.click('#svTpl'); p.wait_for_timeout(200)
    expect(len(p.query_selector_all('.py-qe')) == 6, 'template should have 6 questions')
    p.click('dialog.py-dlg .py-gr label:has(input[value="9"])'); p.click('#svOk'); p.wait_for_timeout(300)
    sv = [w for w in writes(p) if w['name'] == 'psy_surveys' and w['op'] == 'insert']
    expect(sv and len(sv[0]['v']['questions']) == 6 and sv[0]['v']['grades'] == [9] and sv[0]['v']['anonymous'] is True, f'survey insert wrong: {sv}')
    p.click('[data-open="62"]'); p.wait_for_timeout(200); p.click('dialog.ask button[value="1"]'); p.wait_for_timeout(300)
    expect(rpcs(p, 'psy_survey_open') == [{'p_survey': 62}], 'open survey not sent')
    expect(p.query_selector('[data-delsv="61"]') is None and p.query_selector('[data-delsv="62"]') is not None, 'a survey with answers cannot be deleted')
    p.click('[data-res="61"]'); p.wait_for_timeout(300)
    body = p.inner_text('#rBody')
    expect('3.00' in body, f'results: average of 4, 2, 5, 1 should be 3.00: {body[:200]}')
    expect(p.query_selector('#rCls option[disabled]') is not None and p.eval_on_selector('#rCls option[disabled]', 'o => o.textContent') == '10-B', 'results: a class with 1 answer should be hidden in an anonymous survey')
    expect('Shárshadım' in body, 'results: text answers listed')
    p.screenshot(path=f'{OUT}/psy-results-kaa.png', full_page=True)
    p.select_option('#rCls', '9-A'); p.wait_for_timeout(200)
    expect('3.67' in p.inner_text('#rBody'), 'results: 9-A average of 4, 2, 5 should be 3.67')
    with p.expect_download() as dl: p.click('#rXls')
    expect(dl.value.suggested_filename.endswith('.xlsx'), 'results: Excel download')
    check(p, errs, 'psychologist'); ctx.close()

    # admin (sql/49): sees everything, read-only
    ctx, p, errs = open_page(br, 'psych.html#stats', 'en', 'admin', 1280)
    expect('14' in p.inner_text('#view'), 'admin: totals shown')
    expect(p.query_selector('#meF') is None and p.query_selector('#aSlot') is None, 'admin: no psychologist tools')
    p.goto(BASE + 'psych.html#talks'); p.wait_for_timeout(300)
    expect('Sınaqov' in p.inner_text('#view') and p.query_selector('[data-set], [data-del], [data-pcancel], [data-note]') is None, 'admin: sees bookings, no buttons to change them')
    p.goto(BASE + 'psych.html#box'); p.wait_for_timeout(300)
    expect(len(p.query_selector_all('.py-qq')) == 2 and p.query_selector('[data-ans], [data-hide]') is None, 'admin: sees questions, cannot answer')
    p.goto(BASE + 'psych.html#notes'); p.wait_for_timeout(300)
    expect(len(p.query_selector_all('.py-note')) == 2 and p.query_selector('[data-add-for]') is None, 'admin: reads notes, cannot add')
    p.click('[data-open-note="51"]'); p.wait_for_timeout(200)
    expect(p.query_selector('#nOk') is None and p.is_disabled('dialog.py-dlg textarea[name=body]'), 'admin: a note opens read-only')
    p.keyboard.press('Escape'); p.wait_for_timeout(200)
    p.goto(BASE + 'psych.html#psurveys'); p.wait_for_timeout(300)
    expect(p.query_selector('[data-res="61"]') is not None and p.query_selector('#svNew, [data-edit], [data-open]') is None, 'admin: sees results, cannot change surveys')
    p.goto(BASE + 'psych.html#refs'); p.wait_for_timeout(300)
    expect(len(p.query_selector_all('.py-rf-card')) == 3 and p.query_selector('[data-rx]') is None, 'admin: sees referrals, cannot handle them')
    for tab in ('watch', 'groups'):
        p.goto(BASE + 'psych.html#' + tab); p.wait_for_timeout(300)
        expect(p.query_selector('[data-wx], [data-gx], [data-att], [data-grm]') is None, f'admin: {tab} read-only')
    expect(len(p.query_selector_all('.py-g-card')) == 1, 'admin: sees group sessions')
    check(p, errs, 'admin read-only')
    p.goto(BASE + 'psych.html#staff'); p.wait_for_timeout(300)
    p.fill('#sQ', 'ust'); p.wait_for_timeout(500)
    expect(p.query_selector('#sRes [data-add]') is not None, 'admin: teacher search found nobody')
    p.click('#sRes [data-add]'); p.wait_for_timeout(300)
    expect(any(w['name'] == 'psy_staff' and w['op'] == 'insert' for w in writes(p)), 'adding the psychologist not saved')
    p.screenshot(path=f'{OUT}/admin-staff-en-1280.png', full_page=True)
    check(p, errs, 'admin'); ctx.close()

    # class teacher (not the psychologist): refer a pupil
    ctx, p, errs = open_page(br, 'psych.html', 'en', 'classteacher', 1280)
    expect(tabs_of(p) == ['refer', 'ask'], f'class teacher tabs: {tabs_of(p)}')
    p.wait_for_timeout(300)
    expect(len(p.query_selector_all('[data-rf-p]')) == 3 and 'my class: 7-a' in p.inner_text('#rfRes').lower(), 'refer: the teacher\'s own class is listed')
    expect('Testov Arman' in p.inner_text('#rfRes'), 'refer: names in CAPITALS shown as "Testov Arman"')
    p.click('#rfOk'); p.wait_for_timeout(200)
    expect(p.is_visible('#rfErr') and not rpcs(p, 'psy_refer'), 'refer: sending without a pupil shows an error')
    p.click('[data-rf-p="s-9"]'); p.wait_for_timeout(200)
    expect('Misalov Timur' in p.inner_text('.py-rf-pupil'), 'refer: chosen pupil shown')
    p.click('#rfOk'); p.wait_for_timeout(200)
    expect(p.is_visible('#rfErr') and not rpcs(p, 'psy_refer'), 'refer: sending without a concern shows an error')
    p.click('[data-rf-c="mood"]'); p.click('[data-rf-c="bullying"]'); p.click('[data-rf-c="mood"]'); p.click('[data-rf-c="grades"]')
    expect(p.is_hidden('#rfDanger'), 'refer: danger note hidden until "urgent"')
    p.click('.py-rf-u-urgent'); p.wait_for_timeout(100)
    expect(p.is_visible('#rfDanger') and '103' in p.inner_text('#rfDanger'), 'refer: urgent shows the danger note with 103')
    p.fill('#rfF textarea[name=note]', 'Eki ret jılaǵanın kórdim.'); p.click('.py-rf-switch')
    p.screenshot(path=f'{OUT}/teacher-refer-form-en.png', full_page=True)
    p.click('#rfOk'); p.wait_for_timeout(500)
    got = rpcs(p, 'psy_refer')
    expect(got == [{'p_student': 's-9', 'p_concerns': ['bullying', 'grades'], 'p_urgency': 'urgent', 'p_note': 'Eki ret jılaǵanın kórdim.', 'p_knows': True}], f'refer sent wrong: {got}')
    expect(p.query_selector('.py-rf-done') is not None and p.query_selector('.py-rf-urgent-note') is not None, 'refer: "sent" screen with the urgent reminder')
    p.screenshot(path=f'{OUT}/teacher-refer-sent-en.png', full_page=True)
    expect(len(p.query_selector_all('.py-rf-item')) == 2 and 'Islesip atırman.' in p.inner_text('.py-rf-mine'), 'refer: my referrals with the reply')
    expect(p.query_selector('[data-rf-wd="92"]') is not None and p.query_selector('[data-rf-wd="91"]') is None, 'refer: only a new referral can be withdrawn')
    p.click('[data-rf-wd="92"]'); p.wait_for_timeout(200); p.click('dialog.ask button[value="1"]'); p.wait_for_timeout(300)
    expect(rpcs(p, 'psy_ref_withdraw') == [{'p_id': 92}], 'withdraw not sent')
    p.click('#rfAgain'); p.wait_for_timeout(300)
    p.fill('#rfQ', 'misal'); p.wait_for_timeout(500)
    expect('Mısalova Dilnaza' in p.inner_text('#rfRes'), 'refer: search by name')
    check(p, errs, 'class teacher refer'); ctx.close()
    ctx, p, errs = open_page(br, 'psych.html', 'kaa', 'classteacher', 360)
    p.click('[data-rf-p="s-7"]'); p.click('[data-rf-c="family"]'); p.click('.py-rf-u-soon')
    p.screenshot(path=f'{OUT}/teacher-refer-kaa-360.png', full_page=True)
    check(p, errs, 'class teacher refer 360'); ctx.close()
    ctx, p, errs = open_page(br, 'psych.html#refer:s-8', 'en', 'classteacher', 1280)   # the button on a student's profile
    p.wait_for_timeout(400)
    expect(p.query_selector('.py-rf-pupil') is not None and 'Testova Madina' in p.inner_text('.py-rf-pupil') and 'still open' in p.inner_text('.py-rf-wrap'),
           'refer: a link from the profile opens the form with that pupil (and warns about the open referral)')
    check(p, errs, 'refer from profile'); ctx.close()

    # psychologist: the inbox
    ctx, p, errs = open_page(br, 'psych.html#refs', 'en', 'teacher', 1280)
    cards = p.query_selector_all('.py-rf-card')
    expect(len(cards) == 3 and 'Mısalova' in cards[0].inner_text(), 'inbox: open referrals, urgent first')
    expect(p.query_selector('#tabs a[href="#refs"] .py-count.red') is not None, 'inbox: red badge for a new urgent referral')
    bek = next((c for c in cards if 'Sınaqov' in c.inner_text()), None)
    expect(bek is not None and 'Before: 1 referral · 1 note · 1 talk' in bek.inner_text() and '0 ' not in cards[0].inner_text().split('Before:')[-1].split('\n')[0], 'inbox: earlier history of the pupil shown, zeros hidden')
    p.screenshot(path=f'{OUT}/psy-inbox-en.png', full_page=True)
    p.click('[data-rx="take"][data-id="82"]'); p.wait_for_timeout(300)
    expect(rpcs(p, 'psy_ref_set') == [{'p_id': 82, 'p_status': 'working'}], f'take on wrong: {rpcs(p, "psy_ref_set")}')
    p.click('[data-rx="invite"][data-id="82"]'); p.wait_for_timeout(200)
    p.fill('dialog.py-dlg input[name=time]', '15:30'); p.select_option('dialog.py-dlg select[name=min]', '45')
    p.click('#ivOk'); p.wait_for_timeout(300)
    iv = rpcs(p, 'psy_invite')
    if iv:
        st = datetime.fromisoformat(iv[0]['p_starts'].replace('Z', '+00:00')).astimezone()
        expect(iv[0]['p_student'] == 's-3' and iv[0]['p_referral'] == 82 and iv[0]['p_minutes'] == 45 and iv[0]['p_place'] == 'Xana 12'
               and (st.hour, st.minute) == (15, 30) and st.date().isoformat() == D(1), f'invite wrong: {iv}')
    else: problems.append('invite not sent')
    p.click('[data-rx="close"][data-id="81"]'); p.wait_for_timeout(200)
    p.click('.py-rf-quick .chip >> nth=0'); p.click('#clOk'); p.wait_for_timeout(300)
    cl = [x for x in rpcs(p, 'psy_ref_set') if x.get('p_status') == 'closed']
    expect(cl and cl[0]['p_id'] == 81 and cl[0]['p_reply'].startswith('Thank you'), f'close wrong: {cl}')
    p.click('[data-rx="note"][data-id="81"]'); p.wait_for_timeout(200)
    expect('Sınaqov Bekzat' in p.inner_text('dialog.py-dlg .py-pick'), 'inbox: "write note" opens a note for the pupil')
    p.keyboard.press('Escape'); p.wait_for_timeout(200)
    p.click('[data-rf-f="closed"]'); p.wait_for_timeout(200)
    expect(len(p.query_selector_all('.py-rf-card')) == 1 and p.query_selector('[data-rx="reopen"]') is not None, 'inbox: closed filter + reopen')
    check(p, errs, 'psychologist inbox'); ctx.close()

    # parents' request in the inbox: phone, link to the record; no invite before linking
    ctx, p, errs = open_page(br, 'psych.html#refs', 'kaa', 'teacher', 1280)
    pc = p.query_selector('.py-rf-card.is-parent')
    expect(pc is not None and '+998900000000' in pc.inner_text() and pc.query_selector('a[href^="tel:"]') is not None, 'parents: card shows the phone to call')
    expect(pc.query_selector('[data-rx="invite"]') is None and pc.query_selector('[data-rx="link"]') is not None, 'parents: link first, then invite')
    p.click('[data-rx="link"][data-id="83"]'); p.wait_for_timeout(600)
    p.click('#pkRes [data-pk]'); p.wait_for_timeout(300)
    expect(rpcs(p, 'psy_ref_link') == [{'p_id': 83, 'p_student': 's-9'}], f'parents: link sent wrong: {rpcs(p, "psy_ref_link")}')
    p.screenshot(path=f'{OUT}/psy-inbox-parent-kaa.png', full_page=True)
    # watch from a referral card
    p.click('[data-rx="watch"][data-id="82"]'); p.wait_for_timeout(200)
    expect(p.is_checked('dialog.py-dlg input[name=level][value=priority]'), 'watch: an urgent referral suggests "high priority"')
    p.click('dialog.py-dlg [data-d="7"]'); p.click('#wOk'); p.wait_for_timeout(300)
    w = rpcs(p, 'psy_watch_set')
    expect(w and w[0]['p_student'] == 's-3' and w[0]['p_level'] == 'priority' and w[0]['p_check_on'] == D(7), f'watch from referral wrong: {w}')
    check(p, errs, 'parents + watch from referral'); ctx.close()

    # watch list
    ctx, p, errs = open_page(br, 'psych.html#watch', 'en', 'teacher', 1280)
    expect(p.query_selector('#tabs a[href="#watch"] .py-count') is not None, 'watch: badge for a due check')
    cards = p.query_selector_all('.py-w-card')
    expect(len(cards) == 2 and 'Sınaqov' in cards[0].inner_text() and 'is-due' in (cards[0].get_attribute('class') or ''), 'watch: due one first, closed hidden')
    expect('1' in p.inner_text('.py-w-t-due'), 'watch: due tile counts 1')
    p.screenshot(path=f'{OUT}/psy-watch-en.png', full_page=True)
    p.click('[data-wx="checked"][data-id="101"]'); p.wait_for_timeout(200); p.click('dialog.py-dlg [data-d="30"]'); p.click('#ckOk'); p.wait_for_timeout(300)
    expect(rpcs(p, 'psy_watch_checked') == [{'p_id': 101, 'p_next': D(30)}], f'watch: checked wrong: {rpcs(p, "psy_watch_checked")}')
    p.click('[data-wx="close"][data-id="102"]'); p.wait_for_timeout(200); p.click('dialog.py-dlg .py-rf-quick .chip >> nth=0'); p.click('#wcOk'); p.wait_for_timeout(300)
    expect(rpcs(p, 'psy_watch_close') and rpcs(p, 'psy_watch_close')[0]['p_id'] == 102, 'watch: close sent')
    p.click('[data-wf="closed"]'); p.wait_for_timeout(200)
    expect(len(p.query_selector_all('.py-w-card')) == 1 and 'Jaqsılandı' in p.inner_text('#view'), 'watch: closed list')
    p.click('[data-wf="active"]'); p.wait_for_timeout(200)
    p.click('[data-wx="add"]'); p.wait_for_timeout(200); p.fill('#pkQ', 'jan'); p.wait_for_timeout(500); p.click('#pkRes [data-pk]'); p.wait_for_timeout(200)
    p.click('dialog.py-dlg .py-w-u-support'); p.fill('dialog.py-dlg textarea[name=reason]', 'Klasta jalǵız'); p.click('#wOk'); p.wait_for_timeout(300)
    expect({'p_student': 's-9', 'p_level': 'support', 'p_reason': 'Klasta jalǵız', 'p_check_on': D(14)} in rpcs(p, 'psy_watch_set'), f'watch: add wrong: {rpcs(p, "psy_watch_set")}')
    check(p, errs, 'watch list'); ctx.close()

    # group sessions: psychologist
    ctx, p, errs = open_page(br, 'psych.html#groups', 'en', 'teacher', 1280)
    expect(len(p.query_selector_all('.py-g-card')) == 1 and '1/3' in p.inner_text('.py-g-card'), 'groups: coming session with seats 1/3')
    p.click('[data-gx="announce"][data-id="201"]'); p.wait_for_timeout(200); p.click('dialog.ask button[value="1"]'); p.wait_for_timeout(300)
    expect(rpcs(p, 'psy_group_announce') == [{'p_group': 201}], 'groups: announce sent')
    p.click('[data-gx="tpl"]'); p.wait_for_timeout(200)
    expect('exam stress' in p.input_value('dialog.py-dlg input[name=title]').lower(), 'groups: template filled')
    p.fill('dialog.py-dlg input[name=time]', '15:00'); p.fill('dialog.py-dlg input[name=seats]', '12'); p.click('#gOk'); p.wait_for_timeout(300)
    gi = [x for x in writes(p) if x['name'] == 'psy_groups' and x['op'] == 'insert']
    if gi:
        st = datetime.fromisoformat(gi[0]['v']['starts_at'].replace('Z', '+00:00')).astimezone()
        expect(gi[0]['v']['seats'] == 12 and gi[0]['v']['grades'] == [9, 11] and (st.hour, st.minute) == (15, 0) and st.date().isoformat() == D(3), f'groups: new session wrong: {gi}')
    else: problems.append('groups: new session not saved')
    p.click('[data-gf="1"]'); p.wait_for_timeout(200)
    expect(p.query_selector('[data-att="202|s-3|1"]') is not None, 'groups: attendance buttons for a session that started')
    p.click('[data-att="202|s-3|1"]'); p.wait_for_timeout(300)
    expect(rpcs(p, 'psy_group_mark') == [{'p_group': 202, 'p_student': 's-3', 'p_attended': True}], f'groups: attendance wrong: {rpcs(p, "psy_group_mark")}')
    p.screenshot(path=f'{OUT}/psy-groups-en.png', full_page=True)
    check(p, errs, 'groups psychologist'); ctx.close()

    # group sessions: student
    ctx, p, errs = open_page(br, 'psych.html#book', 'en', 'student', 1280)
    expect(p.query_selector('[data-gjoin="201"][disabled]') is not None, 'groups: a full session cannot be joined')
    p.click('[data-gjoin="203"]'); p.wait_for_timeout(300)
    expect(rpcs(p, 'psy_group_join') == [{'p_group': 203}], 'groups: join sent')
    p.click('[data-gleave="204"]'); p.wait_for_timeout(200); p.click('dialog.ask button[value="1"]'); p.wait_for_timeout(300)
    expect(rpcs(p, 'psy_group_leave') == [{'p_group': 204}], 'groups: leave sent')
    p.screenshot(path=f'{OUT}/student-groups-en.png', full_page=True)
    check(p, errs, 'groups student'); ctx.close()
    ctx, p, errs = open_page(br, 'psych.html#book', 'kaa', 'student', 360)
    check(p, errs, 'groups student 360'); p.screenshot(path=f'{OUT}/student-groups-kaa-360.png', full_page=True); ctx.close()

    # compare terms
    ctx, p, errs = open_page(br, 'psych.html#psurveys', 'en', 'teacher', 1280)
    p.click('#svCmp'); p.wait_for_timeout(300)
    body = p.inner_text('#cmpBody')
    expect('3.00' in body and '3.75' in body and '▲' in body, f'compare: 3.00 → 3.75 with an up arrow: {body[:300]}')
    bars = p.inner_text('#cmpChart')
    expect('🔒' in bars and '3.67' in bars and '4.33' in bars, f'compare: 9th grade 3.67 → 4.33, 10th grade hidden (1 answer): {bars[:300]}')
    p.screenshot(path=f'{OUT}/psy-compare-en.png', full_page=True)
    check(p, errs, 'compare'); ctx.close()
    br.close()

print('\n'.join(problems) if problems else f'ALL PASSED (psychologist). Screenshots: {OUT}')
sys.exit(1 if problems else 0)
