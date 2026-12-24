"""Certificates sent in by students (profile.html#certificates) and the page Approvals (approvals.html), sql/190, in headless Chrome with invented people.
Student on a phone: PDF read into the form, photo, errors, sending (record id never sent), taking back, sending a returned one again, account without a record.
Administrator: list, file beside the details, differences from the PDF, duplicate and name warnings, correct and approve, return with a reason, answered list.
Then 4 languages at 360 and 1280 px, light and dark: no JS errors, no untranslated keys, no sideways scroll.
Needs: npm i --prefix /tmp/pdflib pdf-lib@1.17.1 pdfjs-dist@4.10.38. Usage: python3 portal/tests/ui/check_approvals.py [output folder]"""
import http.server, io, json, os, re, socketserver, sys, threading
from datetime import date, datetime, timedelta, timezone
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-approvals'; os.makedirs(OUT, exist_ok=True)
NM = '/tmp/pdflib/node_modules/'; FAKE = open(os.path.join(HERE, 'fake-supabase.js'), encoding='utf-8').read()
D1 = '00000000-0000-0000-0000-0000000000d1'; NAT = 'Umumtaʼlim fanini bilish darajasi toʻgʻrisidagi milliy sertifikat'
ago = lambda n: (datetime.now(timezone.utc) - timedelta(days=n)).isoformat(); day = lambda n: (date.today() - timedelta(days=n)).isoformat(); dm = lambda s: '.'.join(reversed(s.split('-')))
problems = []
def need(ok, what):
    print(('PASS  ' if ok else 'FAIL  ') + what)
    if not ok: problems.append(what)

def sheet(fam, giv, subj, level, score, no, d0, d1):   # an invented certificate, clearly a sample
    rows = [('Familiyasi', fam), ('Ismi', giv), ('Umumta’lim fani', subj), ('To‘plagan bali', score), ('Sertifikat darajasi', level), ('Sertifikat raqami', no), ('Berilgan sanasi', dm(d0)), ('Amal qilish muddati', dm(d1))]
    return f'''<meta charset="utf-8"><style>@page{{size:A4;margin:0}}body{{margin:0;font:17px Arial;color:#16323d}}.p{{height:1050px;margin:34px;border:3px solid #7fa9b5;padding:60px 54px;box-sizing:border-box}}h1{{font-size:38px;letter-spacing:4px;margin:0 0 6px}}
      i{{color:#a33;font-weight:bold}}.r{{padding:15px 0;border-bottom:1px solid #cdd}}</style><div class=p><i>NAMUNA / SAMPLE</i><h1>SERTIFIKAT</h1><p>Bilim darajasi</p>''' + ''.join(f'<div class=r>{k}: {v}</div>' for k, v in rows) + '</div>'
def photo(w=1500, h=2000):
    im = Image.new('RGB', (w, h), '#b9b2a6'); d = ImageDraw.Draw(im); d.polygon([(w*.09, h*.07), (w*.93, h*.05), (w*.95, h*.94), (w*.07, h*.95)], fill='#fbfaf5')
    for i, s in enumerate(['NAMUNA / SAMPLE', 'IELTS', 'Test Report Form', '', 'Family Name  TESTOVA', 'First Name  AYGUL', 'Date  ' + dm(day(60)), 'Overall Band Score  6.5']): d.text((w*.16, h*(.13 + i*.075)), s, fill='#22333b', font_size=int(w/22))
    b = io.BytesIO(); im.save(b, 'JPEG', quality=80); return b.getvalue()

S = [('s1', 'Testova Aygúl', 2, D1), ('s2', 'Mısalov Erjan', 2, 'u2'), ('s3', 'Sınaqova Malika', 1, 'u3'), ('s4', 'Úlgieva Dana', 1, 'u4')]
def up(i, sid, **k):
    s = next(x for x in S if x[0] == sid)
    r = dict(id=i, student_id=sid, profile_id=s[3], file_id=f'f{i}', kind='nat', subject='Tarix', level='A', result='66.9', cert_number='UZ26 100200', valid_from=day(40), valid_to=day(40 - 1095), sent=None, status='waiting', review_note=None, reviewed_by=None, reviewed_at=None, cert_id=None, created_at=ago(1),
             student=s[1], **{'class': '11-A' if s[2] == 2 else '10-A'}, student_status='studying', file_name='sertifikat.pdf', file_mime='application/pdf', file_size=90000, email=f'{sid}@example.org', joined=ago(70), linked=True, reviewer=None); r.update(k); return r
RET = up(90, 's1', kind='ielts', subject='Ingliz tili', level='B2', result='6.5', cert_number=None, status='returned', review_note='The photo is not clear, please take it again.', reviewed_at=ago(2), created_at=ago(4), file_mime='image/jpeg', reviewer='Alim')
OKD = up(91, 's1', subject='Matematika', level='A+', result='71.2', status='approved', reviewed_at=ago(5), created_at=ago(6), cert_id=11, reviewer='Alim')
QUEUE = [up(1, 's2', result='76.9', level='A+', created_at=ago(2)), up(2, 's1', kind='ielts', subject='Ingliz tili', level='B2', result='6.5', cert_number=None, valid_from=day(60), valid_to=day(60 - 729), file_mime='image/jpeg', file_name='photo.jpg'),
         up(3, 's3', subject='Fizika', level='B', result='57.3', cert_number='UZ26 100300', joined=ago(3)), up(4, 's4', subject='Biologiya', level='B+', result='61.4', cert_number='UZ26 100400', created_at=ago(0))]
FILES = {'f1': ('MISALOV', 'ERJAN', 'Tarix', 'A', '66.9', 'UZ26 100200', day(40), day(40 - 1095)), 'f3': ('SINAQOVA', 'MALIKA', 'Fizika', 'B', '57.3', 'UZ26 100300', day(40), day(40 - 1095)),
         'f4': ('ULGIEVA', 'DANA', 'Biologiya', 'B+', '61.4', 'UZ26 100400', day(40), day(40 - 1095)), 'mine': ('TESTOVA', 'AYGUL', 'Kimyo', 'B+', '62.15', 'UZ26 100500', day(30), day(30 - 1095)), 'other': ('BASQAEV', 'TIMUR', 'Kimyo', 'B+', '62.15', 'UZ26 100500', day(30), day(30 - 1095))}
cert = lambda i, sid, subj, lv, res, **k: {**dict(id=i, student_id=sid, subject=subj, scope='national', cert_type=NAT, level=lv, result=res, cert_number=None, valid_from=day(300), valid_to=day(-795), note=None, file_id='x', file_key=None, eduerp_id=None), **k}
CERTS = [cert(11, 's1', 'Matematika', 'A+', '71.2'), cert(12, 's3', 'Fizika', 'B', '57.3', cert_number='UZ26 100300', valid_from=day(40)), cert(13, 's4', 'Biologiya', 'B+', None, valid_from=None, valid_to=None, file_id=None)]
DATA = {'students': [dict(id=a, full_name=b, current_class_id=c, status='studying', profile_id=p) for a, b, c, p in S], 'classes': [{'id': 1, 'name': '10-A', 'grade': 10, 'year_id': 'y'}, {'id': 2, 'name': '11-A', 'grade': 11, 'year_id': 'y'}],
        'student_exam_certificates': CERTS, 'cert_uploads': [RET, OKD], 'notifications': [], 'certificates': [], 'uni_applications': [], 'recommendation_letters': []}
RPC = """window.__Q = %s; window.__RPCFN = {
  cu_send: (a) => { if (window.__SENDERR) return { __error: { message: window.__SENDERR } }; const p = a.p; window.__DATA.cert_uploads.unshift({ id: 200, profile_id: '%s', file_id: a.p_file, kind: p.kind, subject: p.subject, level: p.level, result: p.result, valid_from: p.from, status: 'waiting', created_at: new Date().toISOString() }); return 200; },
  cu_withdraw: (a) => { const l = window.__DATA.cert_uploads, i = l.findIndex(x => x.id === a.p_id); return l.splice(i, 1)[0].file_id; },
  cu_queue: () => JSON.parse(JSON.stringify(window.__Q)),
  cu_review: (a) => { if (window.__REVERR) { const m = window.__REVERR; window.__REVERR = null; return { __error: { message: m } }; } const x = window.__Q.find(x => x.id === a.p_id); x.status = a.p_ok ? 'approved' : 'returned'; x.review_note = a.p_note; x.reviewed_at = new Date().toISOString(); x.reviewer = 'Alim'; return a.p_ok ? 500 : null; },
  menu_counts: () => ({ uploads: window.__Q.filter(x => x.status === 'waiting').length, accounts: 2, portfolio: 3, tests: 184 }) };""" % (json.dumps(QUEUE + [{**OKD}, {**RET}], ensure_ascii=False), D1)

class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
class Srv(socketserver.ThreadingTCPServer): daemon_threads = True
srv = Srv(('127.0.0.1', 0), Quiet); BASE = f'http://127.0.0.1:{srv.server_address[1]}/portal/'; threading.Thread(target=srv.serve_forever, daemon=True).start()
PDF = {}; PIC = photo(); FN = []
def open_page(br, path, role, width=1280, lang='en', extra='', dark=False, cors=True):
    ctx = br.new_context(viewport={'width': width, 'height': 800 if width < 500 else 900}, is_mobile=width < 500, has_touch=width < 500, color_scheme='dark' if dark else 'light', device_scale_factor=2 if width < 500 else 1)
    ctx.add_init_script(f"window.__DATA={json.dumps(DATA, ensure_ascii=False)};window.__ROLE='{role}';localStorage.setItem('portal-lang','{lang}');{RPC}{extra}")
    H = {'Access-Control-Allow-Origin': '*'}; js = lambda r, p: r.fulfill(path=p, content_type='application/javascript', headers=H)
    ctx.route(re.compile(r'.*npm/@supabase/.*'), lambda r: r.fulfill(body=FAKE, content_type='application/javascript'))
    ctx.route(re.compile(r'.*npm/pdf-lib@.*'), lambda r: js(r, NM + 'pdf-lib/dist/pdf-lib.esm.min.js'))
    ctx.route(re.compile(r'.*npm/pdfjs-dist.*'), lambda r: js(r, NM + 'pdfjs-dist/build/' + r.request.url.split('/')[-1]))
    ctx.route(re.compile(r'https://fonts\.(googleapis|gstatic)\.com/.*'), lambda r: r.abort())
    def fn(r):
        b = json.loads(r.request.post_data or '{}'); FN.append(b); a = b.get('action')
        out = {'sign-upload': {'id': 'new-file', 'upload_url': 'https://bucket.test/put', 'headers': {}}, 'confirm': {'id': 'new-file', 'status': 'ready'}, 'sign-download': {'url': 'https://bucket.test/' + str(b.get('id'))}, 'cert-download': {'url': 'https://bucket.test/f1'}, 'delete': {}}.get(a, {})
        r.fulfill(json=out, headers=H)
    ctx.route(re.compile(r'.*/functions/v1/files'), fn)
    def bucket(r):
        k = r.request.url.split('/')[-1]; h = H
        if r.request.method != 'GET': return r.fulfill(status=200, body='', headers={**H, 'Access-Control-Allow-Methods': '*', 'Access-Control-Allow-Headers': '*'})
        if not cors and r.request.resource_type == 'fetch': return r.abort()
        r.fulfill(body=PDF[k], content_type='application/pdf', headers=h) if k in PDF else r.fulfill(body=PIC, content_type='image/jpeg', headers=h)
    ctx.route('https://bucket.test/**', bucket)
    p = ctx.new_page(); errs = []; p.on('pageerror', lambda e: errs.append(str(e))); p.goto(BASE + path); return ctx, p, errs
calls = lambda p, n: p.evaluate("n => (window.__RPC || []).filter(x => x.name === n).map(x => x.a)", n)
def fits(p, what):
    need(p.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'), what + ': no sideways scroll')
    raw = p.evaluate(r"[...document.querySelectorAll('main *, dialog *')].filter(e => !e.children.length && /^(cu|ap|ci)_\w+$/.test(e.textContent.trim())).map(e => e.textContent)"); need(not raw, f'{what}: every label is translated {raw or ""}')

def student(br):
    ctx, p, errs = open_page(br, 'profile.html#certificates', 'student', 390)
    p.wait_for_selector('.cu-hero'); p.wait_for_selector('.oc-row'); need(p.locator('.cu-it').count() == 2, 'student: the returned and the freshly approved one are listed'); need('not clear' in p.inner_text('.cu-it.s-returned'), 'student: the reason is shown')
    fits(p, 'student list'); p.locator('#vCerts').scroll_into_view_if_needed(); p.screenshot(path=f'{OUT}/student-1-list.png', full_page=True)
    p.click('[data-cu=add]'); p.wait_for_selector('.cu-pick'); p.screenshot(path=f'{OUT}/student-2-file.png')
    f = p.locator('.cu-big:not(.cam) input')
    f.set_input_files({'name': 'virus.html', 'mimeType': 'text/html', 'buffer': b'<b>x</b>'}); p.wait_for_selector('.cu-err'); need('Only PDF' in p.inner_text('.cu-err'), 'student: another kind of file is refused')
    f.set_input_files({'name': 'broken.pdf', 'mimeType': 'application/pdf', 'buffer': b'not a pdf'}); p.wait_for_function("document.querySelector('.cu-err')?.textContent.includes('does not open')"); need(True, 'student: a broken PDF is refused')
    f.set_input_files({'name': 'Sertifikat.pdf', 'mimeType': 'application/pdf', 'buffer': PDF['mine']}); p.wait_for_selector('.cu-fields')
    need(p.input_value('[name=subject]') == 'Kimyo' and p.input_value('[name=result]') == '62.15' and p.input_value('[name=from]') == day(30) and p.is_checked('[name=cuLevel][value="B+"]'), 'student: the PDF fills the form'); need(p.locator('.cu-prev canvas').count() == 1 and p.locator('.cu-form .cu-err').count() == 0, 'student: the page is shown, the own name gives no warning')
    fits(p, 'student window'); p.screenshot(path=f'{OUT}/student-3-details.png')
    p.fill('[name=result]', '120'); p.click('[data-send]'); need('Check the score' in p.inner_text('#cuErr') and not calls(p, 'cu_send'), 'student: an impossible score is not sent')
    p.fill('[name=result]', '72'); need('A+' in p.inner_text('.cu-scale'), 'student: a score that does not fit the level gets a hint'); p.fill('[name=result]', '62.15')
    p.evaluate("window.__SENDERR = 'cu: too many'"); FN.clear(); p.click('[data-send]'); p.wait_for_function("document.querySelector('#cuErr').textContent.includes('10 certificates')"); p.wait_for_timeout(100); need(any(x['action'] == 'delete' and x['id'] == 'new-file' for x in FN), 'student: after an error the file does not stay behind')
    p.evaluate("window.__SENDERR = null"); FN.clear(); p.click('[data-send]'); p.wait_for_selector('.cu-tick'); p.wait_for_timeout(400); p.screenshot(path=f'{OUT}/student-4-sent.png')
    a = calls(p, 'cu_send')[-1]; need(a['p'] == {'kind': 'nat', 'subject': 'Kimyo', 'level': 'B+', 'result': '62.15', 'number': 'UZ26 100500', 'from': day(30), 'to': day(30 - 1095)} and set(a) == {'p_file', 'p'}, 'student: only the file and its details are sent, no student id')
    need(FN[0]['action'] == 'sign-upload' and FN[0]['purpose'] == 'cert-upload' and FN[0]['visibility'] == 'private', 'student: the file goes to the private folder')
    p.click('[data-x]'); p.wait_for_selector('.cu-it.s-waiting'); p.click('.s-waiting [data-cu=back]'); p.click('dialog.ask button[value="1"]'); p.wait_for_function("!document.querySelector('.cu-it.s-waiting')"); need(calls(p, 'cu_withdraw')[-1] == {'p_id': 200}, 'student: a waiting one can be taken back')
    # a returned one is sent again as a photo and replaces the old one
    p.click('.s-returned [data-cu=again]'); p.locator('.cu-big.cam input').set_input_files({'name': 'IMG_1.jpg', 'mimeType': 'image/jpeg', 'buffer': PIC}); p.wait_for_selector('.cu-prev img')
    need(p.input_value('[name=result]') == '6.5' and p.is_checked('[name=cuKind][value=ielts]'), 'student: sending again keeps the details'); p.wait_for_timeout(200); p.screenshot(path=f'{OUT}/student-5-photo.png')
    p.click('[data-turn]'); p.wait_for_function("(() => { const i = document.querySelector('.cu-prev img'); return i.complete && i.naturalWidth > i.naturalHeight; })()"); need(True, 'student: a photo can be turned')
    p.click('[data-send]'); p.wait_for_selector('.cu-tick'); need(calls(p, 'cu_withdraw')[-1] == {'p_id': 90} and calls(p, 'cu_send')[-1]['p']['level'] == 'B2', 'student: the new photo replaces the returned one')
    p.click('[data-more]'); p.wait_for_selector('.cu-pick'); p.locator('.cu-big:not(.cam) input').set_input_files({'name': 'x.pdf', 'mimeType': 'application/pdf', 'buffer': PDF['other']}); p.wait_for_selector('.cu-form .cu-err'); need('BASQAEV' in p.inner_text('.cu-form .cu-err'), 'student: a certificate of another person gets a warning')
    need(not errs, f'student: no JS errors {errs}'); ctx.close()
    ctx, p, errs = open_page(br, 'profile.html#certificates', 'student', 390, extra="window.__DATA.students.forEach(s => { s.profile_id = null; }); window.__DATA.cert_uploads = [];"); p.wait_for_selector('.cu-hero'); need(p.locator('[data-cu=add]').count() == 0 and 'class teacher' in p.inner_text('.cu-hero'), 'student: an account without a school record is told what to do'); ctx.close()
    ctx, p, errs = open_page(br, 'profile.html#certificates', 'student', 390, extra="delete window.__DATA.cert_uploads;"); p.wait_for_selector('.oc-row'); p.wait_for_timeout(200); need(p.locator('.cu-hero').count() == 0 and not errs, 'student: before sql/190 the page is as it was'); ctx.close()

def approver(br):
    ctx, p, errs = open_page(br, 'approvals.html', 'admin', 1440)
    p.wait_for_selector('.ap-pages canvas'); p.wait_for_selector('[data-use]')
    need(p.locator('.ap-row').count() == 4 and 'Student portfolio' in p.inner_text('#apElse') or 'ortfolio' in p.inner_text('#apElse'), 'admin: four wait, and the work of other pages is linked')
    ch = p.inner_text('#apCh'); need('Score 66.9' in ch and 'Level A' in ch and 'MISALOV ERJAN' in ch, 'admin: a raised score is shown against the PDF'); fits(p, 'admin list'); p.screenshot(path=f'{OUT}/admin-1-differs.png')
    p.click('[data-use]'); need(p.input_value('#apForm [name=result]') == '66.9' and p.locator('[data-use]').count() == 0 and 'agree with the PDF' in p.inner_text('#apCh'), 'admin: one press takes the values of the PDF')
    p.wait_for_function("!document.querySelector('#apOk').disabled"); p.click('#apOk'); p.wait_for_function("document.querySelectorAll('.ap-row').length === 3")
    a = calls(p, 'cu_review')[-1]; need(a['p_ok'] is True and a['p']['result'] == '66.9' and a['p']['level'] == 'A' and a['p_sure'] is False and a['p_attach'] is None, 'admin: the corrected details are approved')
    p.wait_for_selector('.ap-pages img'); need('Aygúl' in p.inner_text('.ap-h') and 'This is a photo' in p.inner_text('#apCh'), 'admin: the next one opens, a photo asks for a look by eye'); p.screenshot(path=f'{OUT}/admin-2-photo.png')
    p.click('#apNo'); p.click('#apNo'); need('Write the reason' in p.inner_text('#apErr'), 'admin: no return without a reason'); p.click('[data-why="2"]'); p.wait_for_timeout(500); p.screenshot(path=f'{OUT}/admin-3-return.png'); p.click('#apNo'); p.wait_for_function("document.querySelectorAll('.ap-row').length === 2"); need(calls(p, 'cu_review')[-1] == {'p_id': 2, 'p_ok': False, 'p': None, 'p_note': 'Part of the page is missing.', 'p_attach': None, 'p_sure': False}, 'admin: returned with the reason')
    p.wait_for_selector('.ap-sure'); ch = p.inner_text('#apCh'); need('Already in the portal' in ch and 'account is new' in ch and p.is_disabled('#apOk'), 'admin: a certificate that is in the portal already waits for "I checked"')
    p.wait_for_function("document.querySelector('#apCh .ok')"); need(p.is_disabled('#apOk'), 'admin: also after the file is read'); p.screenshot(path=f'{OUT}/admin-4-duplicate.png'); p.check('#apSure'); need(p.is_enabled('#apOk'), 'admin: a warning, not a block')
    p.click('#apOk'); p.wait_for_function("document.querySelectorAll('.ap-row').length === 1"); need(calls(p, 'cu_review')[-1]['p_sure'] is True, 'admin: the answer to the warning goes with the approval')
    p.wait_for_function("document.querySelector('#apCh')?.textContent.includes('without a file')"); p.wait_for_function("!document.querySelector('#apOk').disabled"); p.evaluate("window.__REVERR = 'cu: duplicate'"); p.click('#apOk'); p.wait_for_function("document.querySelector('#apErr').textContent.includes('may already')"); need(True, 'admin: an answer of the database is explained')
    p.click('#apOk'); p.wait_for_selector('#apEmpty:not([hidden])'); need(calls(p, 'cu_review')[-1]['p_attach'] == 13, 'admin: an old record without a file gets this file'); p.screenshot(path=f'{OUT}/admin-5-done.png')
    p.click('[data-v=past]'); p.wait_for_selector('.ap-dl'); need(p.locator('.ap-row').count() == 6 and p.locator('#apOk').count() == 0, 'admin: answered ones can be looked at, not changed'); need(not errs, f'admin: no JS errors {errs}'); ctx.close()
    ctx, p, errs = open_page(br, 'approvals.html', 'admin', 390); p.wait_for_selector('.ap-row'); p.screenshot(path=f'{OUT}/admin-phone-1.png'); need(p.locator('#apOk').count() == 0, 'phone: the list comes first'); p.click('.ap-row >> nth=0'); p.wait_for_selector('[data-use]'); fits(p, 'phone detail')
    box, tab = p.locator('.ap-foot').bounding_box(), p.locator('.tabbar').bounding_box(); need(box['y'] + box['height'] <= tab['y'] + 2, 'phone: the buttons are above the tab bar'); p.screenshot(path=f'{OUT}/admin-phone-2.png'); p.screenshot(path=f'{OUT}/admin-phone-2-full.png', full_page=True); p.click('#apBack'); need(p.is_visible('#apList'), 'phone: back to the list'); ctx.close()
    ctx, p, errs = open_page(br, 'approvals.html', 'admin', 1280, cors=False); p.wait_for_selector('.ap-frame'); p.wait_for_function("document.querySelector('#apCh').textContent.includes('could not read')"); need(not errs, 'admin: when the bucket does not let the page read the file, it is shown in a frame'); ctx.close()
    for role in ('teacher', 'student'):
        ctx, p, errs = open_page(br, 'approvals.html', role); p.wait_for_url('**/dashboard.html'); need(True, f'{role}: sent away from the approvals page'); ctx.close()
    ctx, p, errs = open_page(br, 'approvals.html', 'admin', extra="window.__RPCFN.cu_queue = () => ({ __error: { code: 'PGRST202', message: 'Could not find the function public.cu_queue' } });"); p.wait_for_selector('#apOff .empty'); need('sql/190' in p.inner_text('#apOff'), 'admin: before sql/190 the page says so'); ctx.close()

def looks(br):
    for lang in ('kaa', 'en', 'uz', 'ru'):
        for width in (360, 1280):
            dark = lang in ('en', 'ru') and width == 360 or lang == 'uz' and width == 1280; tag = f'{lang} {width}{" dark" if dark else ""}'
            ctx, p, errs = open_page(br, 'approvals.html', 'admin', width, lang, dark=dark); p.wait_for_selector('.ap-row'); fits(p, 'approvals ' + tag)
            if width == 360: p.click('.ap-row >> nth=0')
            p.wait_for_selector('[data-use]'); fits(p, 'approval ' + tag); p.screenshot(path=f'{OUT}/look-admin-{lang}-{width}.png'); need(not errs, f'{tag}: no JS errors {errs}'); ctx.close()
            ctx, p, errs = open_page(br, 'profile.html#certificates', 'student', width, lang, dark=dark); p.wait_for_selector('.cu-hero'); fits(p, 'certificates ' + tag); p.click('[data-cu=add]'); fits(p, 'window 1 ' + tag)
            p.locator('.cu-big:not(.cam) input').set_input_files({'name': 'a.pdf', 'mimeType': 'application/pdf', 'buffer': PDF['mine']}); p.wait_for_selector('.cu-fields'); fits(p, 'window 2 ' + tag); p.screenshot(path=f'{OUT}/look-student-{lang}-{width}.png'); need(not errs, f'{tag}: student: no JS errors {errs}'); ctx.close()

with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path=os.environ.get('CHROME') or None)
    mk = br.new_page()
    for k, v in FILES.items(): mk.set_content(sheet(*v)); PDF[k] = mk.pdf(prefer_css_page_size=True, print_background=True)
    mk.close(); only = os.environ.get('ONLY')
    for f in (student, approver, looks):
        if not only or f.__name__ in only.split(','): f(br)
    br.close()
print(f'{len(problems)} FAILED' if problems else 'ALL PASSED'); sys.exit(1 if problems else 0)
