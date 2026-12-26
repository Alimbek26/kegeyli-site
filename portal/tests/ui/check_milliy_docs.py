"""Milliy dástúr documents (milliy-docs.js, sql/200) in headless Chrome with fake-supabase.js, a pretend file storage and invented students: a folder is sorted by student and kind,
nothing is sent before the button, a failed file can be sent again, nothing is doubled, opening and deleting. Usage: python3 portal/tests/ui/check_milliy_docs.py [output folder] [a real folder: sizes before and after are printed]"""
import json, os, re, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); REAL = sys.argv[2] if len(sys.argv) > 2 else None; NAMES = sys.argv[3].split('|') if len(sys.argv) > 3 else []; sys.argv = [sys.argv[0], sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-mdocs']
exec(open(os.path.join(HERE, 'check_milliy.py'), encoding='utf-8').read().split("last = lambda")[0].split('import json, os, re, sys\n')[1].replace("sys.argv = [sys.argv[0], sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-milliy']", ''))
DOC = lambda i, k, t, f, **x: dict(dict(id=i, student_id=1, kind=k, title=t, on_date=None, file_path=f'r2:aaaaaaaa-{i}', file_name=f, size_kb=340, created_at=D(0)), **x)
MD = {**MD, 'md_docs': [DOC(1, 'id', 'ID document', 'ID document - Betova Alfa.pdf'), DOC(2, 'exam', 'IELTS <b>7</b>', '2026-03-27 - IELTS 7 - Betova Alfa.pdf', on_date=D(-9)), DOC(3, 'award', 'Quiz, 1st place', 'x.pdf')]}
root = os.path.join(tempfile.mkdtemp(), '04 Students'); from PIL import Image
def put(rel, body=b'%PDF-1.4 test'): q = os.path.join(root, rel); os.makedirs(os.path.dirname(q), exist_ok=True); open(q, 'wb').write(body)
for x in ('Betova Alfa/ID document - Betova Alfa.pdf', 'Betova Alfa/Transcript - Betova Alfa.pdf', 'Betova Alfa/2026-06-23 - SAT 1400 - Betova Alfa.pdf', 'Betova Alfa/Diploma photos/IMG_1.jpg', 'Betova Alfa/.DS_Store', 'Somebody Else/Transcript - Somebody Else.pdf', 'PORTFOLIO.pdf'): put(x)
Image.new('RGB', (900, 1200), '#7799cc').save(os.path.join(root, 'Betova Alfa', 'Photo - Betova Alfa.jpg'))
def files(p, calls, fail):
    def h(r):
        if r.request.method == 'OPTIONS': return r.fulfill(status=200, headers={'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': '*'})
        b = r.request.post_data_json; calls.append(b); H = {'Access-Control-Allow-Origin': '*'}
        if b['action'] == 'sign-upload':
            if any(z in b['name'] for z in fail): return r.fulfill(status=500, json={'error': 'storage is busy'}, headers=H)
            return r.fulfill(json={'id': f'bbbbbbbb-{len(calls)}', 'upload_url': 'https://r2.example/put', 'headers': {'Content-Type': b['mime']}}, headers=H)
        return r.fulfill(json={'url': BASE + 'help.html', 'id': b.get('id')}, headers=H)
    p.context.route('**/functions/v1/files', h); p.context.route('https://r2.example/**', lambda r: r.fulfill(status=200, headers={'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': '*', 'Access-Control-Allow-Methods': '*'}))
    p.context.route(re.compile('pdf-lib'), lambda r: r.fulfill(path='/tmp/pdflib/node_modules/pdf-lib/dist/pdf-lib.esm.min.js', content_type='application/javascript', headers={'Access-Control-Allow-Origin': '*'}))
W = lambda p, n: p.evaluate(f'(window.__WRITES||[]).filter(x=>x.name==="{n}")')
with sync_playwright() as pw:
    br = pw.chromium.launch()
    for lang in ('kaa', 'en', 'uz', 'ru'):
        for w in (360, 1280):
            c, p, errs = page(br, lang, w, url='milliy.html#s1', data=MD); files(p, [], [])
            t = p.inner_text('#dcCard'); ok(not errs and 'IELTS <b>7</b>' in t and not re.findall(r'\bmq_\w+|undefined|fl_', t) and p.evaluate('document.documentElement.scrollWidth-innerWidth') <= 1, f'{lang} {w} card {errs}'); p.locator('#dcCard').screenshot(path=f'{OUT}/card-{lang}-{w}.png')
            p.goto(BASE + 'milliy.html?a#students'); p.wait_for_timeout(500); p.click('#aDoc'); p.set_input_files('.mq-dc [data-f]', root); p.wait_for_timeout(300); d = p.locator('.mq-dc')
            ok(d.evaluate('e=>e.scrollWidth-e.clientWidth') <= 1 and not re.findall(r'\bmq_\w+|undefined', d.inner_text()), f'{lang} {w} window'); p.screenshot(path=f'{OUT}/plan-{lang}-{w}.png'); c.close()
    calls, fail = [], ['SAT']; c, p, errs = page(br, 'en', 1280, url='milliy.html#students', data=MD); files(p, calls, fail)
    p.click('#aDoc'); p.set_input_files('.mq-dc [data-f]', root); p.wait_for_timeout(300); t = p.inner_text('.mq-dc')
    ok('To upload: 4 files' in t and 'already in the portal' in t and 'DS_Store' not in t and 'Files outside' in t and p.locator('.mq-dc-g.no').count() == 2 and not calls, f'the list first, nothing sent {t[-300:]}')
    p.click('[data-go]'); p.wait_for_timeout(1500); L = [x['v'] for x in W(p, 'md_docs')]
    ok(sorted((x['kind'], x['title'], x['student_id']) for x in L) == [('award', 'IMG_1', 1), ('photo', 'Photo', 1), ('transcript', 'Transcript', 1)] and all(x['file_path'].startswith('r2:bbbbbbbb') for x in L), f'saved with kind and title {L}')
    ok(all(b['purpose'] == 'student-docs' and b['visibility'] == 'private' for b in calls if b['action'] == 'sign-upload'), 'private, admins only')
    ph = W(p, 'md_students'); ok(len(ph) == 1 and ph[0]['v']['photo'].startswith('data:image/jpeg;base64,'), 'the photo is on the card too'); t = p.inner_text('.mq-dc'); ok('storage is busy' in t or 'SAT' in t and 'To upload: 1 files' in t, 'the failed one can be sent again')
    fail.clear(); p.click('[data-go]'); p.wait_for_timeout(700); L = [x['v'] for x in W(p, 'md_docs')]; ok(len(L) == 4 and L[-1]['kind'] == 'exam' and L[-1]['on_date'] == '2026-06-23' and L[-1]['title'] == 'SAT 1400' and 'Everything is uploaded' in p.inner_text('.mq-dc') and not errs, f'sent again, nothing doubled {errs}')
    p.select_option('.mq-dc-g.no >> nth=0 >> [data-g]', '2'); p.wait_for_timeout(100); ok('To upload: 1 files' in p.inner_text('.mq-dc'), 'a folder can be given to a student by hand'); c.close()
    # card: open, delete, delete the student
    calls = []; c, p, errs = page(br, 'en', 1280, url='milliy.html#s1', data=MD); files(p, calls, [])
    with c.expect_page() as np: p.click('[data-do="1"]')
    np.value.wait_for_timeout(300); ok(calls[-1] == {'action': 'sign-download', 'id': 'aaaaaaaa-1', 'download': False}, 'opens through a short link')
    p.click('[data-dx="3"]'); p.locator('dialog.ask button').last.click(); p.wait_for_timeout(400); ok(calls[-1] == {'action': 'delete', 'id': 'aaaaaaaa-3'} and 'Quiz' not in p.inner_text('#dcCard'), 'deleted from the storage and the list')
    p.click('[data-da]'); p.set_input_files('.mq-dc [data-f]', [os.path.join(root, 'PORTFOLIO.pdf')]); p.wait_for_timeout(200); p.select_option('.mq-dc [data-k]', 'award'); p.click('[data-go]'); p.wait_for_timeout(500); v = W(p, 'md_docs')[-1]['v']; ok(v['kind'] == 'award' and v['student_id'] == 1 and v['title'] == 'PORTFOLIO', 'one file for one student'); c.close()
    c, p, errs = page(br, 'en', 1280, url='milliy.html#s1', data={k: v for k, v in MD.items() if k != 'md_docs'}); ok(p.locator('#dcCard').count() == 0 and not errs, 'no card while sql/200 is not run'); c.close()
    if REAL:
        calls = []; c, p, errs = page(br, 'en', 1280, url='milliy.html#students', data={**MD, 'md_docs': [], 'md_students': [ST(i + 1, n) for i, n in enumerate(NAMES)]}); files(p, calls, []); p.click('#aDoc'); p.set_input_files('.mq-dc [data-f]', REAL); p.wait_for_timeout(800); print(p.inner_text('.mq-dc-f')); p.screenshot(path=f'{OUT}/real.png'); p.click('[data-go]'); p.wait_for_selector('[data-end]', timeout=300000)
        L = [x['v'] for x in W(p, 'md_docs')]; print(len(L), 'files,', sum(x['size_kb'] for x in L), 'KB'); [print(x['student_id'], x['kind'], x['on_date'], x['title'], x['size_kb']) for x in L]
    br.close()
print('\nAll good' if not bad else f'\n{len(bad)} PROBLEMS: ' + '; '.join(bad)) if 'bad' in globals() else None
