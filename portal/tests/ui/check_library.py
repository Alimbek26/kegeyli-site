"""School library (portal/library.html, sql/42) in headless Chrome with fake-supabase.js and invented books and people.
Checks: catalogue (search, filters, free copies, covers), one book (request / librarian buttons), give out (book + reader
search), loans (late first, take back, extend, lost), requests, add book, import a pasted table, statistics, librarians
(admin), my books (student), 4 languages, 360/1280 px, no JS errors, no untranslated keys.
Usage: python3 portal/tests/ui/check_library.py [output folder]"""
import http.server, json, os, re, socketserver, sys, threading
from datetime import date, timedelta
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-library'
os.makedirs(OUT, exist_ok=True)
FAKE = open(os.path.join(HERE, 'fake-supabase.js'), encoding='utf-8').read()
ME = {'admin': '00000000-0000-0000-0000-0000000000a1', 'student': '00000000-0000-0000-0000-0000000000d1', 'teacher': '00000000-0000-0000-0000-0000000000c1'}
problems = []
D = lambda n: (date.today() + timedelta(days=n)).isoformat()

BOOKS = [
  {'id': 1, 'title': 'Algebra 7-klass', 'author': 'Mısal Avtor', 'isbn': '9789943000001', 'lang': 'uz', 'category': 'Darslik', 'grade': '7', 'shelf': 'A-1', 'copies': 2, 'archived': False, 'import_key': None},
  {'id': 2, 'title': 'Qaraqalpaq ertekleri', 'author': 'Xalıq dóretpesi', 'isbn': None, 'lang': 'kaa', 'category': 'Balalar ádebiyatı', 'grade': None, 'shelf': 'B-2', 'copies': 1, 'archived': False, 'import_key': None,
   'description': 'Mısal ushın jazılǵan qısqasha maǵlıwmat.'},
  {'id': 3, 'title': 'English Grammar in Practice', 'author': 'Example Author', 'isbn': '9780000000001', 'lang': 'en', 'category': 'Foreign languages', 'grade': '9-11', 'shelf': 'C-1', 'copies': 5, 'archived': False, 'import_key': None},
  {'id': 4, 'title': 'Eski fizika', 'author': None, 'isbn': None, 'lang': 'ru', 'category': None, 'grade': None, 'shelf': None, 'copies': 0, 'archived': True, 'import_key': None},
]
LOANS = [
  {'id': 11, 'book_id': 2, 'student_id': 's-1', 'profile_id': None, 'borrower_name': 'Testova Aygúl', 'borrower_class': '5-A', 'issued_on': D(-20), 'due_on': D(-3), 'returned_on': None, 'status': 'out', 'note': None},
  {'id': 12, 'book_id': 1, 'student_id': 's-2', 'profile_id': None, 'borrower_name': 'Sınaqov Bekzat', 'borrower_class': '7-B', 'issued_on': D(-2), 'due_on': D(12), 'returned_on': None, 'status': 'out', 'note': 'muqabası jırtılǵan'},
  {'id': 13, 'book_id': 3, 'student_id': 's-1', 'profile_id': None, 'borrower_name': 'Testova Aygúl', 'borrower_class': '5-A', 'issued_on': D(-40), 'due_on': D(-26), 'returned_on': D(-27), 'status': 'returned', 'note': None},
  {'id': 14, 'book_id': 3, 'student_id': None, 'profile_id': '00000000-0000-0000-0000-0000000000c2', 'borrower_name': 'Oqıtıwshıev Bekbol', 'borrower_class': None, 'issued_on': D(-1), 'due_on': D(13), 'returned_on': None, 'status': 'out', 'note': None},
]
REQS = [{'id': 21, 'book_id': 2, 'profile_id': '00000000-0000-0000-0000-0000000000d2', 'status': 'waiting', 'note': None, 'created_at': D(-1) + 'T09:00:00Z'},
        {'id': 22, 'book_id': 1, 'profile_id': ME['student'], 'status': 'ready', 'note': None, 'created_at': D(-2) + 'T09:00:00Z'}]

RPC = r"""
window.__RPCFN = (function () {
  const role = window.__ROLE;
  const out = (id) => window.__DATA.library_loans.filter(l => l.book_id === id && l.status === 'out').length;
  return {
    lib_is_librarian: () => role !== 'student',
    lib_my_student: () => role === 'student' ? 's-1' : null,
    lib_avail: () => window.__DATA.library_books.filter(b => !b.archived).map(b => ({ book_id: b.id, out_n: out(b.id), waiting_n: 0 })),
    member_cards: (a) => a.ids.map(id => ({ id, full_name: id.endsWith('d2') ? 'Ekinshi Oqıwshı' : id.endsWith('d1') ? 'Testova Aygúl' : 'Kitapxanashı Mısal', class_name: id.endsWith('d2') ? '6-A' : null, role: id.includes('d') ? 'student' : 'teacher' })),
    lib_readers: (a) => [{ kind: 'student', id: 's-9', name: 'MISALOVA DILNAZA', cls: '8-A' }, { kind: 'staff', id: 'u-t9', name: 'Ustazova Zarina', cls: null }],
    lib_issue: () => 99, lib_return: () => null, lib_extend: () => null, lib_reopen: () => null,
    lib_request: () => 31, lib_request_set: () => null,
    lib_import: (a) => ({ id: 7, added: a.p_rows.filter(r => !r.id).length, updated: a.p_rows.filter(r => r.id).length, skipped: 0 }),
    lib_import_undo: () => ({ deleted: 2, kept: 0, restored: 2 })
  };
})();"""

def _png(w=60, h=90):   # a small noisy picture (bigger than 1.5 KB, like a real cover)
    import zlib, struct, random
    random.seed(1)
    raw = b''.join(b'\x00' + bytes(random.randrange(256) for _ in range(w * 3)) for _ in range(h))
    ch = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    return b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + ch(b'IDAT', zlib.compress(raw)) + ch(b'IEND', b'')
PNG = _png()
def files_fn(route):
    if route.request.method == 'OPTIONS':
        return route.fulfill(status=200, body='', headers={'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': '*', 'Access-Control-Allow-Methods': 'POST'})
    b = json.loads(route.request.post_data or '{}')
    out = {'id': 'f1', 'upload_url': 'https://r2.test/put', 'headers': {'Content-Type': 'image/png'}} if b.get('action') == 'sign-upload' else {'id': 'f1', 'status': 'ready', 'public_url': 'https://files.kegeyliqm.uz/library/2026/12/x-cover.jpg'}
    route.fulfill(status=200, body=json.dumps(out), content_type='application/json', headers={'Access-Control-Allow-Origin': '*'})

class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), Quiet); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{port}/portal/'

def open_page(br, page, lang, role, width):
    ctx = br.new_context(viewport={'width': width, 'height': 860}, device_scale_factor=1, is_mobile=width <= 420, has_touch=width <= 420)
    data = json.dumps({'notifications': [], 'library_books': BOOKS, 'library_loans': LOANS, 'library_requests': REQS,
                       'library_staff': [{'profile_id': '00000000-0000-0000-0000-0000000000c1', 'created_at': '2026-12-08T10:00:00Z'}],
                       'library_imports': [{'id': 5, 'source': 'kitaplar.xlsx', 'added': 120, 'updated': 4, 'created_by': '00000000-0000-0000-0000-0000000000c1', 'created_at': '2026-12-07T10:00:00Z', 'undone_at': None}]})
    ctx.add_init_script(f"window.__DATA = {data}; window.__ROLE = '{role}'; localStorage.setItem('portal-lang', '{lang}');" + RPC)
    ctx.route(re.compile(r'https://cdn\.jsdelivr\.net/npm/@supabase/.*'), lambda r: r.fulfill(body=FAKE, content_type='application/javascript'))
    ctx.route(re.compile(r'https://fonts\.(googleapis|gstatic)\.com/.*'), lambda r: r.abort())
    ctx.route(re.compile(r'https://covers\.openlibrary\.org/.*'), lambda r: r.fulfill(body=PNG, content_type='image/png', headers={'Access-Control-Allow-Origin': '*'}))
    ctx.route(re.compile(r'https://openlibrary\.org/api/books.*'), lambda r: r.fulfill(body=json.dumps({'ISBN:9780140449136': {'title': 'Ignored', 'publishers': [{'name': 'Penguin'}], 'publish_date': '2003', 'cover': {'large': 'https://covers.openlibrary.org/b/id/1-L.jpg'}}}), content_type='application/json', headers={'Access-Control-Allow-Origin': '*'}))
    ctx.route(re.compile(r'https://[a-z0-9]+\.supabase\.co/functions/v1/files'), files_fn)
    ctx.route(re.compile(r'https://r2\.test/.*'), lambda r: r.fulfill(status=200, body='', headers={'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Methods': 'PUT', 'Access-Control-Allow-Headers': '*'}))
    p = ctx.new_page(); errs = []
    p.on('pageerror', lambda e: errs.append(str(e)))
    p.on('console', lambda m: m.type == 'error' and 'net::ERR' not in m.text and errs.append(m.text))
    p.goto(BASE + page); p.wait_for_timeout(600)
    return ctx, p, errs

def check(p, errs, label):
    if errs: problems.append(f'{label}: JS error {errs}')
    sw = p.evaluate('document.documentElement.scrollWidth'); vw = p.evaluate('innerWidth')
    if sw > vw + 1: problems.append(f'{label}: page is {sw}px wide on a {vw}px screen (sideways scroll)')
    raw = sorted(set(re.findall(r'\blb_[a-z_]+\b', p.evaluate('document.body.innerText'))))
    if raw: problems.append(f'{label}: untranslated keys {raw}')
def expect(c, m):
    if not c: problems.append(m)
rpcs = lambda p, name: p.evaluate(f'(window.__RPC || []).filter(x => x.name === "{name}").map(x => x.a)')
writes = lambda p: p.evaluate('window.__WRITES || []')

with sync_playwright() as pw:
    br = pw.chromium.launch(**({'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}))
    # every tab, 4 languages, phone and computer
    for lang in ('kaa', 'en', 'uz', 'ru'):
        for width in (360, 1280):
            for role, tabs in (('teacher', ['books', 'loans', 'requests', 'stats', 'mine']), ('student', ['books', 'mine'])):
                ctx, p, errs = open_page(br, 'library.html', lang, role, width)
                expect(len(p.query_selector_all('.lb-book')) == 3, f'{lang} {width} {role}: catalogue should show 3 books (archived hidden), shows {len(p.query_selector_all(".lb-book"))}')
                expect('library.html' in (p.get_attribute('#nav a.active', 'href') or ''), f'{lang} {role}: menu item not active')
                for tab in tabs:
                    p.goto(BASE + 'library.html#' + tab); p.wait_for_timeout(250)
                    check(p, errs, f'{role} {tab} {lang} {width}')
                    if lang in ('kaa', 'en'): p.screenshot(path=f'{OUT}/{role}-{tab}-{lang}-{width}.png', full_page=True)
                ctx.close()

    # catalogue search and filters
    ctx, p, errs = open_page(br, 'library.html', 'en', 'student', 1280)
    p.fill('#fQ', 'ertek'); p.wait_for_timeout(300)
    expect(len(p.query_selector_all('.lb-book')) == 1, 'search "ertek" (without the dotless ı) should find 1 book')
    p.fill('#fQ', ''); p.wait_for_timeout(300)
    p.click('#fFree'); p.wait_for_timeout(200)
    expect(len(p.query_selector_all('.lb-book')) == 2, 'free only: the book with its only copy out should be hidden')
    # one book: student asks for it
    p.click('#fFree'); p.wait_for_timeout(200)
    p.click('[data-b="2"]'); p.wait_for_timeout(200)
    expect(p.query_selector('#bReq') is None and p.query_selector('dialog.lb-dlg .lb-note') is not None, 'a book the student has: "you have it", no request button')
    p.keyboard.press('Escape'); p.wait_for_timeout(200)
    p.click('[data-b="3"]'); p.wait_for_timeout(200)
    expect(p.query_selector('dialog.lb-dlg #bReq') is not None and p.query_selector('#bIssue') is None, 'student sees request button and no librarian buttons')
    p.screenshot(path=f'{OUT}/student-book-en.png')
    p.click('#bReq'); p.wait_for_timeout(300)
    expect(rpcs(p, 'lib_request') == [{'p_book': 3}], f'request not sent: {rpcs(p, "lib_request")}')
    # my books: late warning and the ready request
    p.goto(BASE + 'library.html#mine'); p.wait_for_timeout(300)
    expect(p.query_selector('.lb-warn') is not None, 'student: late book warning missing')
    expect(p.query_selector('[data-cancel="22"]') is not None, 'student: cancel button for own request missing')
    expect('Sınaqov' not in p.inner_text('#view'), 'student sees somebody else\'s loan')
    check(p, errs, 'student flow'); ctx.close()

    # librarian: give out
    ctx, p, errs = open_page(br, 'library.html', 'kaa', 'teacher', 1280)
    p.click('#aIssue'); p.wait_for_timeout(200)
    p.fill('#iBookQ', 'english'); p.wait_for_timeout(200)
    p.click('#iBookRes [data-id="3"]'); p.wait_for_timeout(100)
    p.fill('#iWhoQ', 'mis'); p.wait_for_timeout(500)
    expect('Misalova Dilnaza' in p.inner_text('#iWhoRes'), 'reader names in CAPITALS should be shown as "Misalova Dilnaza"')
    p.click('#iWhoRes [data-i="0"]'); p.wait_for_timeout(100)
    p.click('[data-days="30"]')
    p.screenshot(path=f'{OUT}/issue-kaa.png')
    p.click('#iSave'); p.wait_for_timeout(400)
    got = rpcs(p, 'lib_issue')
    expect(got and got[0].get('p_book') == 3 and got[0].get('p_student') == 's-9' and got[0].get('p_due') == D(30), f'give out sent wrong data: {got}')
    # give out with an empty reader: error shown, nothing sent
    p.click('#aIssue'); p.wait_for_timeout(200)
    p.fill('#iBookQ', 'algebra'); p.wait_for_timeout(200); p.click('#iBookRes [data-id="1"]')
    p.click('#iSave'); p.wait_for_timeout(200)
    expect(p.is_visible('#iErr') and len(rpcs(p, 'lib_issue')) == 1, 'giving out without a reader should show an error')
    p.keyboard.press('Escape'); p.wait_for_timeout(200)
    # loans: late first, take back, extend, lost
    p.goto(BASE + 'library.html#loans'); p.wait_for_timeout(300)
    first = p.query_selector('.lb-loan')
    expect(first and 'late' in (first.get_attribute('class') or ''), 'loans: the late book should be first and marked')
    p.click('[data-ret="11"]'); p.wait_for_timeout(300)
    expect(rpcs(p, 'lib_return') == [{'p_loan': 11}], f'take back not sent: {rpcs(p, "lib_return")}')
    p.click('[data-ext="12"]'); p.wait_for_timeout(200)
    p.click('#xSave'); p.wait_for_timeout(300)
    expect(rpcs(p, 'lib_extend') and rpcs(p, 'lib_extend')[0]['p_loan'] == 12 and rpcs(p, 'lib_extend')[0]['p_due'] == D(26), f'extend wrong: {rpcs(p, "lib_extend")}')
    p.click('[data-lost="12"]'); p.wait_for_timeout(200)
    p.click('dialog.ask button[value="1"]'); p.wait_for_timeout(300)
    expect({'p_loan': 12, 'p_lost': True} in rpcs(p, 'lib_return'), 'lost not sent')
    p.click('[data-st="done"]'); p.wait_for_timeout(200)
    expect(p.query_selector('[data-undo]') is None, 'a return 27 days ago should have no undo button')
    check(p, errs, 'librarian loans')
    # requests: give the waiting one out (reader comes from the request)
    p.goto(BASE + 'library.html#requests'); p.wait_for_timeout(300)
    expect(p.query_selector('[data-give="21"]') is not None, 'requests: waiting request missing')
    p.click('[data-decl="21"]'); p.wait_for_timeout(200)
    p.fill('dialog.lb-dlg input[name=note]', 'Kitap jóndelmekte'); p.click('#dSave'); p.wait_for_timeout(300)
    expect(rpcs(p, 'lib_request_set') == [{'p_id': 21, 'p_status': 'declined', 'p_note': 'Kitap jóndelmekte'}], f'decline wrong: {rpcs(p, "lib_request_set")}')
    # add a book
    p.click('#aAdd'); p.wait_for_timeout(200)
    p.click('#eSave'); p.wait_for_timeout(200)
    expect(p.is_visible('#eErr'), 'saving a book without a title should show an error')
    p.fill('dialog.lb-dlg input[name=title]', 'Fizika 8'); p.fill('dialog.lb-dlg input[name=copies]', '30')
    p.select_option('dialog.lb-dlg select[name=lang]', 'kaa')
    p.click('#eSave'); p.wait_for_timeout(300)
    ins = [w for w in writes(p) if w['name'] == 'library_books' and w['op'] == 'insert']
    expect(ins and ins[0]['v']['title'] == 'Fizika 8' and ins[0]['v']['copies'] == 30 and ins[0]['v']['lang'] == 'kaa', f'add book wrong: {ins}')
    check(p, errs, 'librarian tools'); ctx.close()

    # ===== import wizard =====
    ctx, p, errs = open_page(br, 'library.html', 'en', 'teacher', 1280)
    p.click('#aImp'); p.wait_for_timeout(300)
    expect(p.query_selector('.lbw-hrow') is not None and p.query_selector('[data-undo-imp="5"]') is not None, 'wizard: recent imports with an undo button missing')
    p.screenshot(path=f'{OUT}/wizard-1-en.png')
    p.click('.lbw-paste summary')
    p.fill('#wPaste', 'Kitob nomi\tMuallif\tISBN\tSoni\tTil\n'
        'Algebra 7-klass\tMısal Avtor\t\t40\t\n'                 # existing book (title + author): copies 2 -> 40
        'Ona tili 5\tA. Avtor\t9780140449136\t25\tO‘zbek\n'      # new, with an ISBN
        '\tbos qatar\t\t1\t\n'                                    # problem: no title
        'Qaraqalpaq ertekleri\tBasqa Jazıwshı\t\t3\tqaraqalpaq\n'  # similar to an existing title
        'Ona tili 5\tA. Avtor\t9780140449136\t25\t\n'            # repeated row: problem
        'English Grammar in Practice\tExample Author\t\t5\t\n')  # no change
    p.click('#wPasteGo'); p.wait_for_timeout(300)
    chips = {b.get_attribute('data-f'): b.inner_text().split()[0] for b in p.query_selector_all('[data-f]')}
    expect(chips == {'all': '6', 'new': '1', 'upd': '1', 'dup': '1', 'bad': '2', 'same': '1'}, f'wizard: rows sorted wrong {chips}')
    expect('2 → 40' in p.inner_text('#wr2').replace('\n', ' '), 'wizard: update should show copies 2 → 40')
    expect(p.query_selector('#wr4 [data-on]').is_disabled(), 'wizard: a row with a problem cannot be selected')
    p.screenshot(path=f'{OUT}/wizard-2-en.png')
    # fix the row without a title
    p.fill('#wr4 [data-k="title"]', 'Fizika 9'); p.press('#wr4 [data-k="title"]', 'Tab'); p.wait_for_timeout(200)
    expect('New' in p.inner_text('#wr4'), 'wizard: fixing the title should make the row "New"')
    # similar book: update the existing one instead
    p.select_option('#wr5 [data-act]', 'upd'); p.wait_for_timeout(200)
    # fill from ISBN (Open Library answer is faked)
    p.click('#wIsbn'); p.wait_for_timeout(600)
    expect(p.query_selector('#wr3 .lbw-fillnote') is not None and 'Publisher' in p.inner_text('#wr3 .lbw-fillnote'), 'wizard: ISBN fill should mark the filled cells')
    expect('3 new' in p.inner_text('#wSum') or '2 new' in p.inner_text('#wSum'), f'wizard summary: {p.inner_text("#wSum")}')
    p.click('#wGo'); p.wait_for_timeout(1500)
    sent = rpcs(p, 'lib_import')
    rows = sent[0]['p_rows'] if sent else []
    adds = [r for r in rows if 'id' not in r]; upds = [r for r in rows if 'id' in r]
    expect(sorted(r['title'] for r in adds) == ['Fizika 9', 'Ona tili 5'] and all(r['import_key'].startswith('imp:') for r in adds), f'wizard: new books sent wrong {adds}')
    expect(any(r['title'] == 'Ona tili 5' and r.get('publisher') == 'Penguin' and r['lang'] == 'uz' and r['copies'] == 25 for r in adds), f'wizard: ISBN details not sent {adds}')
    expect({'id': 1, 'copies': 40} in upds and any(r['id'] == 2 and r.get('author') == 'Basqa Jazıwshı' and r.get('copies') == 3 for r in upds), f'wizard: updates sent wrong {upds}')
    expect(sent and sent[0]['p_source'], 'wizard: source name missing')
    expect(p.query_selector('.lbw-tile.new') is not None and p.query_selector('.lbw-tile.cov') is not None, 'wizard: done screen should show added and covers saved')
    covs = [w for w in writes(p) if w['name'] == 'library_books' and w['op'] == 'update' and 'cover_url' in w['v']]
    expect(covs and covs[0]['v']['cover_url'].startswith('https://files.kegeyliqm.uz/'), f'wizard: cover not copied to our storage {covs}')
    p.screenshot(path=f'{OUT}/wizard-3-en.png')
    p.click('#wUndo'); p.wait_for_timeout(200); p.click('dialog.ask button[value="1"]'); p.wait_for_timeout(400)
    expect(rpcs(p, 'lib_import_undo') == [{'p_id': 7}], f'wizard: undo not sent {rpcs(p, "lib_import_undo")}')
    check(p, errs, 'import wizard'); ctx.close()

    # wizard on a phone
    ctx, p, errs = open_page(br, 'library.html', 'kaa', 'teacher', 360)
    p.click('#aImp'); p.wait_for_timeout(200); p.click('.lbw-paste summary')
    p.fill('#wPaste', 'Atı\tAvtorı\tNusqa\nJańa kitap\tAvtor\t3'); p.click('#wPasteGo'); p.wait_for_timeout(300)
    expect(p.query_selector('.lbw-src .badge') is None and len(p.query_selector_all('.lbw-r')) == 1, 'wizard: Karakalpak column names (Atı, Avtorı, Nusqa) not recognised')
    p.screenshot(path=f'{OUT}/wizard-2-kaa-360.png')
    check(p, errs, 'wizard phone'); ctx.close()

    # ===== covers tool =====
    ctx, p, errs = open_page(br, 'library.html', 'en', 'teacher', 1280)
    p.click('#aCov'); p.wait_for_timeout(300)
    p.click('[data-tab="isbn"]'); p.wait_for_timeout(200)
    expect('Copy 2' in p.inner_text('#cvGo'), f'covers: 2 books with an ISBN should be waiting ({p.inner_text("#cvGo")})')
    p.click('#cvGo'); p.wait_for_timeout(1200)
    expect(len([w for w in writes(p) if w['name'] == 'library_books' and w['op'] == 'update' and 'cover_url' in w['v']]) == 2, 'covers: ISBN copy did not save 2 covers')
    p.click('[data-tab="photos"]'); p.wait_for_timeout(200)
    p.set_input_files('#cvFile', [{'name': '9780000000001.jpg', 'mimeType': 'image/png', 'buffer': PNG}, {'name': 'shelf photo.jpg', 'mimeType': 'image/png', 'buffer': PNG},
                                  {'name': 'algebra 7-klass.png', 'mimeType': 'image/png', 'buffer': PNG}])
    p.wait_for_timeout(300)
    expect(len(p.query_selector_all('.lbc-it')) == 3 and len(p.query_selector_all('.lbc-it.nomatch')) == 1, 'covers: 2 photos should match (ISBN, title), 1 not')
    p.fill('[data-pickq]', 'ertek'); p.wait_for_timeout(200); p.click('[data-pickres] [data-pick="2"]'); p.wait_for_timeout(200)
    p.screenshot(path=f'{OUT}/covers-en.png')
    p.click('#cvSave'); p.wait_for_timeout(1200)
    covs = [w['v']['cover_url'] for w in writes(p) if w['name'] == 'library_books' and w['op'] == 'update' and 'cover_url' in w['v']][2:]
    expect(len(covs) == 3 and all(u.startswith('https://files.kegeyliqm.uz/') for u in covs), f'covers: should save 3 covers {covs}')
    check(p, errs, 'covers'); ctx.close()


    # admin: librarians tab
    ctx, p, errs = open_page(br, 'library.html#staff', 'en', 'admin', 1280)
    expect(p.query_selector('[data-rm]') is not None, 'admin: librarian list empty')
    p.fill('#sQ', 'ust'); p.wait_for_timeout(500)
    expect(p.query_selector('#sRes [data-add="u-t9"]') is not None and 'Dilnaza' not in p.inner_text('#sRes'), 'admin: only staff can be added as librarians')
    p.click('#sRes [data-add="u-t9"]'); p.wait_for_timeout(300)
    expect(any(w['name'] == 'library_staff' and w['op'] == 'insert' for w in writes(p)), 'adding a librarian not saved')
    p.screenshot(path=f'{OUT}/admin-staff-en-1280.png', full_page=True)
    check(p, errs, 'admin'); ctx.close()
    br.close()

print('\n'.join(problems) if problems else f'ALL PASSED (library). Screenshots: {OUT}')
sys.exit(1 if problems else 0)
