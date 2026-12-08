"""Profile page (profile.html) part 2 in headless Chrome with fake-supabase.js: 4 languages, phone + desktop.
Student: completeness bar, "More about me", My record, notifications switches, Telegram backup email box.
Teacher: sign-in methods + password. Someone else's profile: about, teacher info, blog posts.
Invented people only. Usage: python3 portal/tests/ui/check_profile.py [screenshot folder]"""
import http.server, json, os, re, socketserver, sys, threading
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-profile'
os.makedirs(OUT, exist_ok=True)
FAKE = open(os.path.join(HERE, 'fake-supabase.js'), encoding='utf-8').read()
ST = '00000000-0000-0000-0000-00000000s001'.replace('s', 'e')
DATA = {
  'classes': [{'id': 1, 'name': '10-A', 'year_id': '2026/2027', 'grade': 10, 'letter': 'A'}],
  'students': [{'id': ST, 'student_code': 'KQM-2023-0042', 'full_name': 'Testova Aygúl', 'admission_year': 2023, 'current_class_id': 1,
                'status': 'studying', 'profile_id': '00000000-0000-0000-0000-0000000000d1'}],
  'student_profile_extra': [{'student_id': ST, 'goal_countries': ['Korea', 'USA'], 'goal_major': 'Computer science', 'clubs': 'Robotics club',
                             'goal_career': 'Software engineer'}],
  'student_exam_certificates': [{'id': 1, 'student_id': ST, 'subject': 'English', 'cert_type': 'IELTS', 'result': '7.0', 'valid_from': '2026-05-01', 'valid_to': '2028-05-01'}],
  'uni_applications': [{'id': 1, 'student_id': ST, 'university_id': 7, 'stage': 'preparing', 'program': 'CS', 'deadline': '2027-01-15'},
                       {'id': 2, 'student_id': ST, 'university_id': 8, 'stage': 'offer', 'program': None, 'deadline': None}],
  'universities': [{'id': 7, 'name': 'Mısal University', 'country': 'Korea'}, {'id': 8, 'name': 'Sınaq Institute', 'country': 'Uzbekistan'}],
  'uni_letters': [{'id': 1, 'student_id': ST, 'status': 'requested'}, {'id': 2, 'student_id': ST, 'status': 'sent'}],
  'telegram_links': [], 'certificates': [], 'forum_threads': [], 'forum_posts': [],
  'blog_posts': [{'id': 5, 'author_id': '00000000-0000-0000-0000-0000000000c2', 'title': 'Mısal jazba', 'published_at': '2026-11-20', 'status': 'published'}],
}
OTHER = {'id': '00000000-0000-0000-0000-0000000000c2', 'full_name': 'Oqıtıwshıev Bekbol', 'role': 'teacher', 'created_at': '2026-09-01',
         'bio': 'Matematika muǵallimi.', 'interests': 'Olimpiada máseleleri', 'languages': 'Qaraqalpaq, rus', 'goal': None,
         'link_url': 'https://example.org/bekbol', 'teacher': {'slug': 'misal', 'subject': 'Matematika', 'head_classes': ['10-A']}, 'topics': 2, 'posts': 9}
problems = []
class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
srv = socketserver.TCPServer(('127.0.0.1', 0), Quiet); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{port}/portal/'

def open_page(br, url, lang, role, width, me=None, user=None):
    ctx = br.new_context(viewport={'width': width, 'height': 800}, is_mobile=width <= 420, has_touch=width <= 420)
    ctx.add_init_script(f"window.__DATA = {json.dumps(DATA)}; window.__ROLE = '{role}'; window.__ME_EXTRA = {json.dumps(me or {})};"
                        f"window.__USER_EXTRA = {json.dumps(user or {})}; window.__RPCFN = {{ member_profile: () => ({json.dumps(OTHER)}),"
                        f" set_my_tg_muted: (a) => a.p_groups }}; localStorage.setItem('portal-lang', '{lang}');")
    ctx.route(re.compile(r'https://cdn\.jsdelivr\.net/npm/@supabase/.*'), lambda r: r.fulfill(body=FAKE, content_type='application/javascript'))
    ctx.route(re.compile(r'https://fonts\.(googleapis|gstatic)\.com/.*'), lambda r: r.abort())
    p = ctx.new_page(); p.errs = []
    p.on('pageerror', lambda e: p.errs.append(str(e)))
    p.on('console', lambda m: m.type == 'error' and 'net::ERR' not in m.text and p.errs.append(m.text))
    p.goto(BASE + url); p.wait_for_timeout(500)
    return ctx, p

def check(p, label):
    if p.errs: problems.append(f'{label}: JS errors {p.errs}')
    sw = p.evaluate('document.documentElement.scrollWidth'); vw = p.evaluate('innerWidth')
    if sw > vw + 1: problems.append(f'{label}: {sw}px wide on {vw}px (sideways scroll)')
    txt = p.evaluate('document.body.innerText + [...document.querySelectorAll("[placeholder]")].map(e => e.placeholder).join(" ")')
    raw = sorted(set(re.findall(r'\b(?:pf|pr|un_st)_[a-z_]+\b', txt)))
    if raw: problems.append(f'{label}: untranslated {raw}')
    p.screenshot(path=f'{OUT}/{label}.png', full_page=True)

STUDENT_ME = {'interests': 'Robots', 'languages': None, 'goal': None, 'link_url': None, 'tg_muted': ['community'], 'bio': 'Salem!'}
TG_USER = {'email': None, 'identities': [{'provider': 'custom:telegram'}], 'app_metadata': {'provider': 'custom:telegram'}, 'last_sign_in_at': '2026-12-09T05:00:00Z'}
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path=os.environ.get('CHROME') or None)
    for lang in ('kaa', 'en', 'uz', 'ru'):
        for width in (360, 1280):
            ctx, p = open_page(br, 'profile.html', lang, 'student', width, STUDENT_ME, TG_USER)
            if not re.search(r'\d+ ?%', p.inner_text('#pfDoneT')): problems.append(f'{lang}: completeness missing')
            check(p, f'student-profile-{lang}-{width}')
            p.goto(BASE + 'profile.html#record'); p.wait_for_timeout(500)
            t = p.inner_text('#vRecord')
            if 'KQM-2023-0042' not in t or 'Mısal University' not in t or 'Robotics club' not in t: problems.append(f'{lang}: record missing parts')
            check(p, f'student-record-{lang}-{width}')
            p.goto(BASE + 'profile.html#notify'); p.wait_for_timeout(300)
            boxes = p.eval_on_selector_all('#pfMute [data-g]', 'b => b.map(x => [x.dataset.g, x.checked])')
            if ['tasks', True] in boxes or ['community', False] not in boxes: problems.append(f'{lang}: student switches wrong {boxes}')
            check(p, f'student-notify-{lang}-{width}')
            p.goto(BASE + 'profile.html#security'); p.wait_for_timeout(300)
            if not p.is_visible('#pfBackup') or p.is_visible('#pfPwBox'): problems.append(f'{lang}: telegram account should see backup email, not password')
            check(p, f'student-safety-{lang}-{width}')
            ctx.close()
    # switch off "library": sends the muted list
    ctx, p = open_page(br, 'profile.html#notify', 'en', 'student', 360, STUDENT_ME, TG_USER)
    p.click('#pfMute label:has([data-g=library])'); p.wait_for_timeout(200)
    calls = [c for c in p.evaluate('window.__RPC') if c['name'] == 'set_my_tg_muted']
    if not calls or sorted(calls[-1]['a']['p_groups']) != ['community', 'library']: problems.append(f'mute call wrong {calls}')
    # backup email
    p.goto(BASE + 'profile.html#security'); p.wait_for_timeout(300)
    p.fill('#bkEmail', 'aygul.test@gmail.com'); p.click('#bkAdd'); p.wait_for_timeout(200)
    up = [c for c in p.evaluate('window.__RPC') if c['name'] == 'auth.updateUser']
    if not up or up[0]['a'].get('email') != 'aygul.test@gmail.com' or not p.is_visible('#bkSent'): problems.append(f'backup email not sent {up}')
    # save about
    p.goto(BASE + 'profile.html'); p.wait_for_timeout(300)
    p.fill('#fLink', 'github.com/aygul'); p.click('#saveProfile'); p.wait_for_timeout(300)
    ab = [c for c in p.evaluate('window.__RPC') if c['name'] == 'update_my_about']
    if not ab or ab[0]['a']['p_link'] != 'github.com/aygul': problems.append(f'about not saved {ab}')
    ctx.close()
    # teacher with email: no backup box, password box, no "record" tab
    for lang in ('kaa', 'ru'):
        ctx, p = open_page(br, 'profile.html#security', lang, 'teacher', 360, {'interests': None, 'tg_muted': []},
                           {'identities': [{'provider': 'email'}, {'provider': 'google'}]})
        if p.is_visible('#pfBackup') or not p.is_visible('#pfPwBox') or p.query_selector('#ptabs [data-t=record]'): problems.append(f'teacher {lang}: safety tab wrong')
        check(p, f'teacher-safety-{lang}')
        ctx.close()
        # someone else's profile
        ctx, p = open_page(br, 'profile.html?id=00000000-0000-0000-0000-0000000000c2', lang, 'student', 360)
        t = p.inner_text('main')
        if 'Olimpiada' not in t or 'Matematika' not in t or 'Mısal jazba' not in t: problems.append(f'public {lang}: parts missing')
        check(p, f'public-{lang}')
        ctx.close()
    br.close()
print('\n'.join(problems) if problems else f'PASS  profile page part 2 in 4 languages (screenshots: {OUT})')
sys.exit(1 if problems else 0)
