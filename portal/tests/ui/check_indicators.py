"""Reports → "Indicator tables" (indicators.js), with invented graduates in headless Chrome. Needs openpyxl.
Usage: python3 portal/tests/ui/check_indicators.py [screenshot folder]"""
import http.server, json, os, random, re, socketserver, sys, threading
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-ind'; os.makedirs(OUT, exist_ok=True)
NAT = 'Umumtaʼlim fanini bilish darajasi toʻgʻrisidagi milliy sertifikat'; CEFR = 'Chet tilini bilish darajasini aniqlash boʻyicha milliy sertifikat'; IE = 'IELTS (Academic)'; SAT = 'Digital Scholastic Assessment Test (Digital SAT)'
R = random.Random(7)   # invented people only: this repository is public
SUR = ['Testov', 'Sınaqov', 'Úlgiev', 'Mısalov', 'Joqov', 'Oylapov', 'Namunaev', 'Dáptarov', 'Qálemov', 'Kitapov']; GIV = ['Aybek', 'Dana', 'Erpolat', 'Gúlzar', 'Azat', 'Nurlan', 'Shaxnoza', 'Miyras']
students, certs, n = [], [], 0
for y, k in ((2023, 5), (2024, 7), (2025, 9), (2026, 14)):
    for i in range(k):
        n += 1; fem = i % 2; s = R.choice(SUR); sid = f'g{n}'
        now = R.choice(['oqıwda'] * 5 + ['jumısta', 'tayarlıqta', None])
        students.append({'id': sid, 'full_name': s + ('a' if fem else '') + ' ' + GIV[(n * 3) % 8], 'father_name': 'Sınaqbay ' + ('qızı' if fem else 'ulı'), 'left_on': f'{y}-06-20', 'left_reason': f'11A klass, {y}-jılı pitkergen' + (f'; házir: {now}' if now else ''), 'status': 'graduated'})
        if y > 2023:
            for sj in R.sample(['Matematika', 'Fizika', 'Kimyo', 'Biologiya', 'Tarix', 'Qoraqalpoq tili va adabiyoti', 'Geografiya'], 2): certs.append((sid, NAT, sj, R.choice(['A+', 'A', 'B+', 'B', 'C+', 'C']), '55'))
            if i % 3 == 0: certs.append((sid, CEFR, 'Ingliz tili', R.choice(['B1', 'B2']), '50'))
            if i % 4 == 0: certs.append((sid, IE, 'Ingliz tili', 'B2', R.choice(['5.5', '6', '6.5', '7'])))
            if i % 5 == 0: certs.append((sid, SAT, 'SAT', None, R.choice(['1040', '1210', '1420'])))
DATA = {'students': students + [{'id': 'now', 'full_name': 'Oqıp Atırǵan', 'father_name': None, 'left_on': None, 'left_reason': None, 'status': 'studying'}], 'student_exam_certificates': [dict(zip(('student_id', 'cert_type', 'subject', 'level', 'result'), c), id=i) for i, c in enumerate(certs)] + [{'id': 900, 'student_id': 'now', 'cert_type': NAT, 'subject': 'Matematika', 'level': 'A+', 'result': '75'}],
        'uni_applications': [], 'staff_reports': [], 'staff_signatures': [], 'staff_task_assignees': [], 'notifications': [], 'academic_years': [], 'classes': []}
if __name__ == '__main__':
    import openpyxl
    problems = []
    def need(ok, what):
        print(('PASS ' if ok else 'FAIL ') + what)
        if not ok: problems.append(what)
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
        def log_message(self, *a): pass
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), Quiet); port = srv.server_address[1]; threading.Thread(target=srv.serve_forever, daemon=True).start()
    FAKE = open(os.path.join(HERE, 'fake-supabase.js'), encoding='utf-8').read()
    def page(br, width=1280, lang='en', role='admin', dark=False):
        ctx = br.new_context(viewport={'width': width, 'height': 950}, is_mobile=width <= 420, has_touch=width <= 420, color_scheme='dark' if dark else 'light', service_workers='block', accept_downloads=True)
        ctx.add_init_script(f"window.__DATA = {json.dumps(DATA, ensure_ascii=False)}; window.__ROLE = '{role}'; localStorage.setItem('portal-lang', '{lang}');")
        ctx.route(re.compile(r'https://cdn\.jsdelivr\.net/npm/@supabase/.*'), lambda r: r.fulfill(body=FAKE, content_type='application/javascript')); ctx.route(re.compile(r'https://(fonts|accounts|api)\..*'), lambda r: r.abort())
        p = ctx.new_page(); errs = []; p.on('pageerror', lambda e: errs.append(str(e))); p.goto(f'http://127.0.0.1:{port}/portal/reports.html#tables'); p.wait_for_selector('#tabs a', timeout=9000); p.wait_for_timeout(900); return ctx, p, errs
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path=os.environ.get('CHROME') or None)
        ctx, p, errs = page(br); need(p.locator('#indT button').count() == 23 and not errs, f'seven tables and sixteen lists {errs[:1]}'); need('do now (table 9)' in p.inner_text('.ind-w') and 'geography' in p.inner_text('.ind-w'), 'what is missing is said before sending'); p.screenshot(path=f'{OUT}/a.png', full_page=True)
        p.click('#indT button:has-text("1-ж")'); p.wait_for_timeout(200); p.screenshot(path=f'{OUT}/b.png', full_page=True)
        tot = sum(p.evaluate("IND.state().O.years.map(y => y.total)")); need(tot == 35, 'graduates only, nobody who still studies'); left = p.evaluate('IND.state().O.warn.job.length')
        p.click('[data-a="unk"]'); p.wait_for_timeout(500); need(p.locator('[data-job]').count() == left and left > 0, f'only the {left} graduates without a status'); p.screenshot(path=f'{OUT}/c.png', full_page=True)
        p.locator('[data-job]').first.select_option('Ишга жойлашган'); p.wait_for_timeout(200); p.locator('textarea[data-e*="|org"]').first.fill('Синов МЧЖ'); p.locator('textarea[data-e*="|org"]').first.dispatch_event('change'); need(p.evaluate('IND.state().O.warn.job.length') == left - 1, 'a chosen status counts at once')
        p.click('[data-a="six"]'); p.wait_for_timeout(200); p.locator('textarea[data-e="o|2026|3"]').fill('1 бронза'); p.locator('textarea[data-e="o|2026|3"]').dispatch_event('change')
        with p.expect_download() as d: p.click('[data-a="xls"]')
        f = f'{OUT}/t.xlsx'; d.value.save_as(f); wb = openpyxl.load_workbook(f); one = wb['1-ж']; want = p.evaluate("IND.state().O.years[3]")
        need(wb.sheetnames[:2] == ['Кўрсаткичлар', '1-ж'] and len(wb.sheetnames) == 23, f'Excel opens, sheets in order {wb.sheetnames[:4]}')
        need(one['A4'].value == 'Ўқув йиллар' and one['C4'].value == 'МАТЕМАТИКА' and one['D6'].value == 'A+' and one['AY6'].value == 'C' and 'C4:I4' in [str(x) for x in one.merged_cells.ranges], 'table 1 has the columns of the workbook')
        need(one['B10'].value == 14 and one['C10'].value == want['natN']['ma'] and [one.cell(10, 4 + i).value for i in range(6)] == want['nat']['ma'], 'its numbers are numbers and the same as on the page')
        need(wb['6-ж']['F8'].value == '1 бронза' and any('Синов МЧЖ' == c.value for r in wb['9-ж'].iter_rows() for c in r), 'typed cells are in the file'); L = wb['1.4-ж 2025-2026']; names = [L.cell(r, 2).value for r in range(6, L.max_row) if isinstance(L.cell(r, 1).value, int)]
        need(names and all(re.fullmatch(r'[А-Яа-яЁёЎўҚқҒғҲҳ \-]+', x) for x in names), f'names in Cyrillic {names[:2]}')
        p.reload(); p.wait_for_selector('.ind-paper table'); need(p.evaluate('IND.state().O.warn.job.length') == left - 1, 'typed values stay on this device')
        p.evaluate('window.print = () => {}'); p.click('[data-a="print"]'); p.wait_for_timeout(300); p.pdf(path=f'{OUT}/p.pdf', prefer_css_page_size=True); ctx.close()
        ctx, p, errs = page(br, role='teacher'); need('Indicator' not in p.inner_text('#tabs') and p.locator('.ind').count() == 0 and not errs, 'teachers do not see the tab'); ctx.close()
        for lang in ('kaa', 'uz', 'ru'):
            ctx, p, errs = page(br, 390, lang); tx = p.inner_text('#view'); need(p.evaluate('document.documentElement.scrollWidth <= innerWidth') and not errs and not re.search(r'ind_|\{\w\}|undefined|NaN', tx), f'phone {lang} {errs[:1]}')
            if lang == 'kaa': p.screenshot(path=f'{OUT}/phone.png', full_page=True)
            ctx.close()
        ctx, p, errs = page(br, dark=True); p.screenshot(path=f'{OUT}/dark.png'); ctx.close(); br.close()
    print('\n' + ('ALL GOOD' if not problems else f'{len(problems)} problem(s)')); sys.exit(bool(problems))
