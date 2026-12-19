"""Pictures and reading texts in the question bank (bank.js, sql/127) in headless Chrome with invented questions. Reuses the set-up of check_bank.py.
A question with a text and a picture in the list, the list of texts, a new text, a new question with a text and a picture, and the booklet with both.
Usage: CHROME=/usr/bin/google-chrome python3 portal/tests/ui/check_bank_pics.py"""
import base64, json, os, re, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.argv = [sys.argv[0], '/tmp/kq-shots-bank-pics']
src = open(os.path.join(HERE, 'check_bank.py'), encoding='utf-8').read()
__file__ = os.path.join(HERE, 'check_bank.py')
exec(src[:src.index('with sync_playwright() as pw:')])
PNG = base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAgAAAAGCAIAAABxZ0isAAAAFElEQVR4nGP8z4AdMOEQH7wSAAC8AQELqy3hAAAAAElFTkSuQmCC')
PIC = 'data:image/png;base64,' + base64.b64encode(PNG).decode()
fd, FILE = tempfile.mkstemp(suffix='.png'); os.write(fd, PNG); os.close(fd)
RPC += """
window.__PX = [{ id: 7, lang: 'uz', title: 'Sample <i>text</i>', body: 'An invented reading text.\\nSecond <b>line</b> of it, long enough.', questions: 1, updated_at: '2026-12-19T09:00:00Z' }];
S.q[6].passage_id = 7; S.q[6].passage = window.__PX[0].title; S.q[6].passage_body = window.__PX[0].body; S.q[6].image = '%s';
window.__RPCFN.qb_passages_list = () => window.__PX;
window.__RPCFN.qb_passage_save = (a) => { window.__PX.push({ id: 8, lang: a.p_lang, title: a.p_title, body: a.p_body, questions: 0 }); return 8; };
""" % PIC
with sync_playwright() as pw:
    br = pw.chromium.launch(**({'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}))
    for lang, width in (('kaa', 360), ('en', 1280), ('uz', 360), ('ru', 1280)):
        L = f'{lang} {width}'
        ctx, p, errs = open_page(br, lang, 'admin', width); check(p, errs, f'list {L}')
        expect(p.locator('.qb-q .qb-px').count() == 1 and p.locator('.qb-q img.qb-img').count() == 1, f'{L}: the text or the picture of a question is not shown')
        expect(p.locator('.qb-px i, .qb-px b').count() == 0, f'{L}: HTML of a text was not escaped')
        p.click('#qbPx'); p.wait_for_timeout(150); check(p, errs, f'texts {L}'); expect(p.locator('.qb-dlg [data-pe]').count() == 1, f'{L}: list of texts')
        p.screenshot(path=f'{OUT}/texts-{lang}-{width}.png')
        p.click('.qb-dlg [data-pn]'); p.wait_for_timeout(150); check(p, errs, f'new text {L}')
        p.click('.qb-dlg [data-ok]'); p.wait_for_timeout(100); expect(p.is_visible('.qb-dlg .ask-err'), f'{L}: an empty text was accepted')
        p.fill('.qb-dlg [name=ttl]', 'Desert'); p.fill('.qb-dlg [name=body]', 'A second invented text for the check.'); p.click('.qb-dlg [data-ok]'); p.wait_for_timeout(300)
        expect(calls(p, 'qb_passage_save')[-1] == {'p_id': None, 'p_subject': 'ma', 'p_lang': 'uz', 'p_title': 'Desert', 'p_body': 'A second invented text for the check.'}, f'{L}: text call {calls(p, "qb_passage_save")}')
        p.click('#qbNew'); p.wait_for_timeout(150); check(p, errs, f'new question {L}')
        expect(p.locator('.qb-dlg [name=px] option').count() == 3 and p.is_hidden('#qbPic'), f'{L}: the form has no text list or shows a picture')
        p.fill('.qb-dlg [name=prompt]', 'What is drawn?')
        for i, v in enumerate(('a', 'b', 'c', 'd')): p.fill(f'.qb-dlg [name=o{i}]', v)
        p.locator('.qb-dlg [name=answer]').nth(1).check(); p.select_option('.qb-dlg [name=px]', '8'); p.set_input_files('.qb-dlg [name=pic]', FILE); p.wait_for_timeout(300)
        expect(p.is_visible('#qbPic') and p.is_visible('.qb-dlg [data-picrm]'), f'{L}: the chosen picture is not shown'); p.screenshot(path=f'{OUT}/form-{lang}-{width}.png')
        p.click('.qb-dlg [data-ok]'); p.wait_for_timeout(300); a = calls(p, 'qb_save')[-1]
        expect(a['p_passage'] == 8 and str(a['p_image']).startswith('data:image/') and len(a['p_image']) < 120000, f'{L}: save call {str(a)[:200]}')
        # editing without touching the picture sends null (= keep it)
        p.click('[data-st=""]'); p.wait_for_timeout(300); p.locator('.qb-q:has(img.qb-img) [data-edit]').first.click(); p.wait_for_timeout(200)
        expect(p.is_visible('#qbPic'), f'{L}: the saved picture is not in the form'); p.click('.qb-dlg [data-ok]'); p.wait_for_timeout(300); a = calls(p, 'qb_save')[-1]
        expect(a['p_image'] is None and a['p_passage'] == 7, f'{L}: an untouched picture must be sent as null: {str(a)[:160]}')
        # the booklet: text heading, text, picture
        d = {'exam': {'id': 5, 'title': 'Sample', 'held_on': '2026-12-25', 'parts': ['mam'], 'lang': 'uz'}, 'one': {'id': 1, 'no': 101, 'b1': None, 'b2': None, 'lang': 'uz', 'version': 1,
             'items': [{'n': 11 + i, 'part': 'mam', 'q': i, 'p': f'{i} + 1 = ?', 'o': ['1', '2', '3', '4'], 'a': 0, **({'x': 7} if i in (2, 3) else {}), **({'xt': 'An invented text.\nIts second <b>line</b>.'} if i == 2 else {}), **({'g': PIC} if i == 5 else {})} for i in range(10)]}}
        p.evaluate("d => { BP.open('booklet', d, t); }", d); p.wait_for_selector('.qb-paper[data-ready]', timeout=15000); fr = p.frame_locator('.qb-paper iframe')
        expect(fr.locator('.pxh').count() == 1 and '13–14' in fr.locator('.pxh').inner_text() and fr.locator('p.px').count() == 2 and fr.locator('img.qi').count() == 1 and fr.locator('.px b').count() == 0, f'{L}: booklet text/picture')
        expect(fr.locator('.q').count() == 10 and p.get_attribute('.qb-paper', 'data-cut') == '0', f'{L}: booklet questions')
        if errs: problems.append(f'{L}: JS error {errs}')
        ctx.close()
    br.close()
srv.shutdown(); os.unlink(FILE)
print('\n'.join(problems) if problems else 'PASS'); sys.exit(1 if problems else 0)
