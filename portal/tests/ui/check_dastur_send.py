"""Documents a programme student sends (dastur-send.js + milliy-docs.js, sql/201) in headless Chrome with fake-supabase.js, a pretend file storage and an invented student: 4 languages, the instructions,
warnings for a small, dark or blurry photo, what is sent, and the counsellor's answer. Usage: python3 portal/tests/ui/check_dastur_send.py [output folder]"""
import json, os, re, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.argv = [sys.argv[0], sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-dsend']; O = sys.argv[1]
exec(open(os.path.join(HERE, 'check_dastur.py'), encoding='utf-8').read().split('with sync_playwright() as pw:\n')[0].split('import json, os, re, sys\n')[1])
from PIL import Image, ImageDraw, ImageFilter
T = tempfile.mkdtemp(); FID = '00000000-0000-4000-8000-0000000000f1'
def paper(w, h, light=250): im = Image.new('RGB', (w, h), (light,) * 3); d = ImageDraw.Draw(im); [d.text((w // 12 + 40 * (i % 3), y), 'Certificate of achievement ' * 6, fill=(int(light * .1),) * 3, font_size=max(12, w // 45)) for i, y in enumerate(range(h // 20, h - h // 20, max(18, w // 28)))]; return im
paper(1500, 2100).save(f'{T}/good.jpg', quality=92); paper(500, 700).save(f'{T}/small.jpg'); paper(1500, 2100).filter(ImageFilter.GaussianBlur(14)).save(f'{T}/blur.jpg'); paper(1500, 2100, 55).save(f'{T}/dark.jpg'); open(f'{T}/a.pdf', 'wb').write(b'%PDF-1.4 x'); open(f'{T}/a.docx', 'wb').write(b'x')
SENT = [dict(id=3, kind='award', title='Quiz <b>1st</b>', on_date=None, state='no', reply='Not <i>clear</i>', file_id=None, created_at=D(-1)), dict(id=2, kind='exam', title='IELTS 6.5', on_date=D(-90), state='waiting', reply=None, file_id=FID, created_at=D(-1)), dict(id=1, kind='transcript', title='Grade 10', on_date=None, state='ok', reply=None, file_id=FID, created_at=D(-5))]
def store(p, calls):
    H = {'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': '*', 'Access-Control-Allow-Methods': '*'}
    def h(r):
        if r.request.method == 'OPTIONS': return r.fulfill(status=200, headers=H)
        b = r.request.post_data_json; calls.append(b); r.fulfill(json={'id': FID, 'upload_url': 'https://r2.example/put', 'headers': {'Content-Type': b.get('mime', '')}, 'url': BASE + 'help.html'}, headers=H)
    p.context.route('**/functions/v1/files', h); p.context.route('https://r2.example/**', lambda r: r.fulfill(status=200, headers=H))
FN = f"Object.assign(window.__RPCFN,{{md_sent_mine:()=>window.__SENT,md_send:a=>{{if(window.__MANY)return{{__error:{{message:'too many waiting'}}}};window.__SENT=[{{id:9,kind:a.p_kind,title:a.p_title,on_date:a.p_date,state:'waiting',file_id:a.p_file,created_at:'{D(0)}'}},...window.__SENT];return 9}},md_sent_drop:()=>'{FID}'}});window.__SENT={json.dumps(SENT)};"
with sync_playwright() as pw:
    br = pw.chromium.launch()
    for lang in ('kaa', 'en', 'uz', 'ru'):
        for w in (360, 1280):
            c, p, errs = go(br, lang, w, '#wins', extra=FN, dark=lang == 'uz'); b = p.inner_text('.dk-sd'); ok(not errs and '<b>1st</b>' in b and '<i>clear</i>' in b and p.evaluate('document.documentElement.scrollWidth-innerWidth') <= 1, f'{lang} {w} list {errs}'); p.screenshot(path=f'{O}/list-{lang}-{w}.png')
            p.click('#sdNew'); p.click('.dk-sd-how summary'); p.set_input_files('.dk-dlg [data-f]', f'{T}/blur.jpg'); p.wait_for_selector('.dk-sd-pv'); d = p.locator('.dk-dlg'); b = d.inner_text()
            ok(not re.findall(r'\b(?:dk|mq)_\w+|undefined', b) and d.evaluate('e=>e.scrollWidth-e.clientWidth') <= 1 and 'iPhone' in b, f'{lang} {w} window'); d.evaluate("e=>{e.style.maxHeight='none'}"); d.screenshot(path=f'{O}/dlg-{lang}-{w}.png'); c.close()
    calls = []; c, p, errs = go(br, 'en', 360, '#wins', extra=FN); store(p, calls); p.click('#sdNew'); say = lambda f: (p.set_input_files('.dk-dlg [data-f]', f'{T}/{f}'), p.wait_for_timeout(500), p.inner_text('[data-pv]'))[2]; er = lambda: p.inner_text('.dk-dlg .dk-err')
    ok('looks good' in say('good.jpg'), 'a clear photo'); x = say('small.jpg'); ok('small' in x and 'dark' not in x, f'small {x}'); x = say('blur.jpg'); ok('blurry' in x and 'dark' not in x, f'blurry {x}'); x = say('dark.jpg'); ok('dark' in x, f'dark {x}'); p.click('.dk-dlg [data-go]'); ok('name' in er(), 'a name is needed')
    say('a.docx'); ok('Only a PDF' in er(), 'Word refused'); p.fill('[name=title]', 'Olympiad'); p.click('.dk-dlg [data-go]'); ok('Choose a file' in er(), 'a refused file is not kept'); ok('PDF' in say('a.pdf'), 'pdf'); p.fill('[name=date]', D(5)); p.click('.dk-dlg [data-go]'); ok('date' in er() and not calls, 'a future date')
    p.fill('[name=date]', D(-5)); p.locator('.dk-sd-k input[value=award]').check(force=True); p.evaluate('window.__MANY=1'); p.click('.dk-dlg [data-go]'); p.wait_for_timeout(400); ok('many documents' in er() and calls[-1] == dict(action='delete', id=FID), 'refused by the database: the file does not stay behind')
    p.evaluate('window.__MANY=0'); p.click('.dk-dlg [data-go]'); p.wait_for_timeout(500); u = [z for z in calls if z['action'] == 'sign-upload'][-1]; ok(u['purpose'] == 'md-sent' and u['visibility'] == 'private' and u['mime'] == 'application/pdf' and rpc(p, 'md_send')['a'] == dict(p_file=FID, p_kind='award', p_title='Olympiad', p_date=D(-5)) and p.locator('.dk-dlg').count() == 0 and 'Olympiad' in p.inner_text('.dk-sd'), 'sent and in the list')
    p.on('dialog', lambda z: z.accept()); p.click('[data-sdx="2"]'); p.wait_for_timeout(200); ok(rpc(p, 'md_sent_drop')['a'] == dict(p_id=2) and calls[-1]['action'] == 'delete' and 'IELTS 6.5' not in p.inner_text('.dk-sd') and p.locator('[data-sdx="1"]').count() == 0, 'taken back; an accepted one cannot be')
    p.click('.dk-nav a[href="#home"]'); p.wait_for_timeout(150); ok('came back' in p.inner_text('.dk-next') and not errs, f'the first page says what to fix {errs}'); c.close()
    c, p, errs = go(br, 'en', 1280, '#wins'); ok(p.locator('.dk-sd').count() == 0 and not errs, 'nothing before sql/201'); c.close()
    # counsellor
    S = [dict(id=1, full_name='Alfa Betova', status='active', grade=11, ielts_target=7, sat_target=1400, photo=None, gmail=None), dict(id=2, full_name='Gamma Deltayeva', status='active', grade=11, photo=None, gmail=None)]
    MM = {k: [] for k in ('md_scores', 'md_meetings', 'md_attend', 'md_tasks', 'md_news', 'md_progress', 'md_apps', 'md_rating', 'md_report_notes', 'md_docs')}; MM.update(md_students=S, md_sent=[dict(id=2, student_id=1, kind='exam', title='IELTS <b>6.5</b>', on_date=D(-90), state='waiting', file_id=FID, file_name='a.pdf', size_kb=9, created_at=D(0))])
    for lang in ('kaa', 'ru'):
        c, p, errs = page(br, lang, 360, url='milliy.html#s1', data=MM); p.click('[data-ds="2"]'); d = p.locator('.mq-dlg'); ok(not errs and not re.findall(r'\b(?:dk|mq)_\w+|undefined', p.inner_text('#dcCard') + d.inner_text()) and d.evaluate('e=>e.scrollWidth-e.clientWidth') <= 1, f'{lang} counsellor {errs}'); p.screenshot(path=f'{O}/check-{lang}.png'); c.close()
    calls = []; c, p, errs = page(br, 'en', 1280, url='milliy.html#home', data=MM); store(p, calls); ok('Sent a document' in p.inner_text('.mq-al-sent') and 'Alfa' in p.inner_text('.mq-al-sent'), 'on the first page'); p.click('.mq-al-sent a'); p.wait_for_timeout(200); p.screenshot(path=f'{O}/counsellor.png'); p.click('[data-ds="2"]')
    with c.expect_page() as np: p.click('[data-see]')
    np.value.wait_for_timeout(200); ok(calls[-1]['id'] == FID, 'opens the file'); p.click('[data-no]'); ok('reason' in p.inner_text('.mq-dlg .err'), 'a reason is needed'); p.evaluate(f"window.__RPCFN=Object.assign(window.__RPCFN||{{}},{{md_sent_decide:a=>a.p_ok?null:'{FID}'}})"); p.click('[data-w="1"]'); p.click('[data-no]'); p.wait_for_timeout(300)
    r = rpc(p, 'md_sent_decide')['a']; ok(r['p_ok'] is False and 'not clear' in r['p_reply'] and calls[-1] == dict(action='delete', id=FID), f'returned, the file is deleted {r}'); p.click('[data-ds="2"]'); p.select_option('.mq-dlg [name=kind]', 'award'); p.click('[data-yes]'); p.wait_for_timeout(300); r = rpc(p, 'md_sent_decide')['a']; ok(r == dict(p_id=2, p_ok=True, p_kind='award', p_title='IELTS <b>6.5</b>', p_date=D(-90), p_reply=None) and calls[-1]['action'] == 'delete' and not errs, f'accepted {errs}'); c.close(); br.close()
print('\nAll good' if not bad else f'\n{len(bad)} problem(s)'); sys.exit(1 if bad else 0)
