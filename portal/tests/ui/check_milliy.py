"""Milliy dástúr (milliy.html, sql/192) in headless Chrome with fake-supabase.js and invented students: 4 languages at 360 and 1280 px, every tab,
every form, the platform copy, the menu group, and that a teacher or student is sent away. Usage: python3 portal/tests/ui/check_milliy.py [output folder]"""
import os, re, sys
from datetime import date, timedelta
HERE = os.path.dirname(os.path.abspath(__file__)); sys.argv = [sys.argv[0], sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-milliy']
exec(open(os.path.join(HERE, 'check_uni_finder.py'), encoding='utf-8').read().split('with sync_playwright() as pw:')[0])
B1, B2 = '10000000-0000-4000-8000-000000000001', '10000000-0000-4000-8000-000000000002'
ST = lambda i, n, **k: dict(dict(id=i, full_name=n, grade=11, home_school=None, district=None, joined_year=2025, status='active', ielts_target=7, sat_target=1400, ielts_on=None, sat_on=None, goal=None, note=None, platform_name=None, photo=None), **k)
MD = dict(md_students=[ST(1, 'Alfa Betova', goal='<b>IT</b>, KAIST', sat_on=D(12)), ST(2, 'Gamma Deltayeva-Uzunatlıbaeva', grade=None), ST(3, 'Zeta Etaev', status='left')],
  md_scores=[dict(id=1, student_id=1, kind='ielts', score=7.5, mock=False, on_date=None, note=None), dict(id=2, student_id=1, kind='gpa', score='4.42', mock=False, on_date=D(-9), note=None)],
  md_meetings=[dict(id=1, held_on=D(-3), starts_at='15:00:00', form='group', topic='Essay <i>plan</i>', notes='n', status='held'), dict(id=2, held_on=D(4), starts_at=None, form='online', topic='SAT', notes=None, status='planned')],
  md_attend=[dict(meeting_id=1, student_id=1, mark='came', note='good start'), dict(meeting_id=1, student_id=2, mark='absent', note=None), dict(meeting_id=2, student_id=1, mark=None, note=None)],
  md_tasks=[dict(id=1, student_id=1, meeting_id=None, batch=B1, title='Shortlist', details='five', due_on=D(-2), done_on=None), dict(id=2, student_id=2, meeting_id=None, batch=B1, title='Shortlist', details='five', due_on=D(-2), done_on=D(-3)), dict(id=3, student_id=1, meeting_id=1, batch=B2, title='Draft', details=None, due_on=None, done_on=D(-1))],
  md_progress=[dict(student_id=1, taken_on=D(0), last_on=D(-60), tests=157, accuracy='83.7', avg_score=91.2, courses=[dict(n='IELTS', all=True, r='7.0+'), dict(n='SAT Math', d=44, t=61)]), dict(student_id=1, taken_on=D(-7), last_on=D(-60), tests=150, accuracy=80, avg_score=90, courses=[dict(n='SAT Math', d=40, t=61)])],
  md_apps=[dict(id=1, student_id=1, university_id=1, program='IT <b>x</b>', intake_year=2027, category='reach', stage='preparing', round='regular', deadline=D(9), submitted_on=None, decision_on=None, fee_waiver='requested', scholarship_pct=None, scholarship_note=None, portal_url=None, checklist=[dict(k='essay', done=True), dict(t='Video <i>1</i>', done=False)], notes=None),
           dict(id=2, student_id=1, university_id=2, program=None, intake_year=None, category='match', stage='offer', round='regular', deadline=D(-40), submitted_on=D(-50), decision_on=D(-2), fee_waiver=None, scholarship_pct=60, scholarship_note=None, portal_url=None, checklist=[], notes=None),
           dict(id=3, student_id=3, university_id=1, program=None, intake_year=None, category=None, stage='preparing', round='regular', deadline=D(3), submitted_on=None, decision_on=None, fee_waiver=None, scholarship_pct=None, scholarship_note=None, portal_url=None, checklist=[], notes=None)],
  md_rating=[dict(id=1, student_id=1, category='olymp', state='rejected', points=None, sent_on=D(-40), decided_on=D(-9), reply='Not an <b>olympiad</b>', note=None, items=[dict(t='Maths <i>1st</i>', d=D(-60), p=True), dict(t='Chess', d=None, p=False)]), dict(id=2, student_id=1, category='art', state='approved', points='1.50', sent_on=None, decided_on=None, reply=None, note=None, items=[]),
             dict(id=3, student_id=1, category='course', state='review', points=None, sent_on=D(-45), decided_on=None, reply=None, note=None, items=[dict(t='Camp', d=D(-3), p=True)]), dict(id=4, student_id=3, category='sport', state='approved', points=9, sent_on=None, decided_on=None, reply=None, note=None, items=[])],
  md_report_notes=[dict(period=D(0)[:7], done='Ish <b>1</b>', problems=None, plans=None)],
  md_news=[dict(id=1, title='Friday', body='Come <u>all</u>', pinned=True, created_at=D(-1))])
last = lambda p, n: p.evaluate(f'(window.__WRITES||[]).filter(x=>x.name==="{n}").pop()')
rpc = lambda p, n: p.evaluate(f'(window.__RPC||[]).filter(x=>x.name==="{n}").pop()')
save = lambda p: (p.click('.mq-dlg [type=submit]'), p.wait_for_timeout(300))
with sync_playwright() as pw:
    br = pw.chromium.launch()
    for lang in ('kaa', 'en', 'uz', 'ru'):
        for w in (360, 1280):
            for h in ('home', 'progress', 'rating', 'apps', 'students', 's1', 's2', 'meetings', 'tasks', 'news', 'report'):
                c, p, errs = page(br, lang, w, url='milliy.html#' + h, data=MD)
                raw = re.findall(r'\b(?:mq|un)_\w+|undefined|NaN|\[object', p.inner_text('body')); sw = p.evaluate('document.documentElement.scrollWidth-innerWidth')
                ok(not errs and not raw and sw <= 1 and p.locator('main i, main u').filter(has_text=re.compile('plan|all')).count() == 0, f'{lang} {w} #{h} {errs} {raw} {sw}')
                if lang in ('kaa', 'en'): p.screenshot(path=f'{OUT}/{lang}-{w}-{h}.png', full_page=True)
                if h in ('students', 'apps', 'meetings', 'tasks', 'news', 's1'):
                    for b in range(p.locator('#acts button').count()):
                        p.locator('#acts button').nth(b).click(); p.wait_for_timeout(60); d = p.locator('.mq-dlg')
                        ok(d.count() == 1 and d.evaluate('e=>e.scrollWidth-e.clientWidth') <= 1 and not re.findall(r'\bmq_\w+|undefined', d.inner_text()), f'{lang} {w} #{h} form {b}')
                        if lang == 'kaa' and h in ('meetings', 's1'): p.screenshot(path=f'{OUT}/{lang}-{w}-{h}-form{b}.png')
                        d.locator('[data-x]').first.click(); ok(p.locator('.mq-dlg').count() == 0, 'an untouched form closes at once')
                c.close()
    c, p, errs = page(br, 'en', 1280, url='milliy.html#home', data=MD); txt = p.inner_text('#view')
    ok(all(x in txt for x in ('Overdue tasks', 'Not on the platform', 'Exam within 30 days', '50%', '72%', 'Every student')) and 'Missed the last two' not in txt and 'Zeta' not in txt, 'dashboard: right reasons, only active students')
    g = p.locator('aside.side details[data-g=nav_g_md]'); ok(g.count() == 1 and g.locator('a').count() == 9 and g.locator('.sd-fav').count() == 1 and g.evaluate('e=>e.open'), 'own menu group with nine links')
    g.locator('a[href$="#tasks"]').click(); p.wait_for_timeout(200); ok(p.locator('aside.side a.on').get_attribute('href') == 'milliy.html#tasks' and 'Shortlist' in p.inner_text('#view') and 'Draft' not in p.inner_text('#view'), 'menu link opens the tab; done tasks are apart')
    p.click('[data-tick="1"]'); p.wait_for_timeout(200); ok(last(p, 'md_tasks')['v'] == {'done_on': D(0)}, 'tick = done today')
    p.click('[data-ed]'); ok(p.locator('[name=who]:checked').count() == 2, 'the task shows its students'); p.uncheck('[name=who][value="2"]'); save(p); r = rpc(p, 'md_task_save')['a']; ok(r['p_batch'] == B1 and r['p']['ids'] == [1], 'task saved')
    # meeting
    p.goto(BASE + 'milliy.html?x#meetings'); p.wait_for_timeout(500); p.click('#aMeet'); save(p); ok('star' in p.inner_text('.mq-dlg .err'), 'topic needed')
    p.fill('[name=topic]', 'Plan'); save(p); ok('Mark every' in p.inner_text('.mq-dlg .err'), 'marks needed'); p.click('[data-all]'); p.locator('.mq-marks .absent input[name=mk2]').check(force=True)
    p.locator('.mq-p[data-p="1"] summary').click(); p.fill('[name=nx1]', 'Write a draft'); p.fill('[name=du1]', D(9)); p.locator('.mq-dlg [data-x]').first.click(); p.wait_for_timeout(100)
    ok(p.locator('dialog.ask').count() == 1, 'a changed form asks before closing'); p.locator('dialog.ask button[value="0"]').click(); save(p); r = rpc(p, 'md_meeting_save')['a']
    ok(r['p_id'] is None and r['p']['people'] == [dict(id=1, mark='came', note='', next='Write a draft', due=D(9)), dict(id=2, mark='absent', note='', next='', due='')], f'meeting saved {r}')
    p.click('#aMeet'); p.fill('[name=held_on]', D(5)); p.locator('[name=held_on]').dispatch_event('change'); ok(p.input_value('[name=status]') == 'planned' and not p.locator('.mq-marks').first.is_visible(), 'a future day is a plan'); p.select_option('[name=status]', 'held'); p.fill('[name=topic]', 'xx'); save(p); ok('future' in p.inner_text('.mq-dlg .err'), 'no held meeting in the future')
    # scores, student
    p.goto(BASE + 'milliy.html?y#s1'); p.wait_for_timeout(500); ok('+4 lessons' in p.inner_text('#view') and 'good start' in p.inner_text('#view') and '<b>IT</b>' in p.inner_text('#view'), 'student page: growth, note, text not HTML')
    p.click('#aSc'); p.fill('[name=score]', '6.3'); save(p); ok('Wrong score' in p.inner_text('.mq-dlg .err'), 'IELTS 6.3 refused'); p.fill('[name=score]', '6.5'); p.check('[name=mock]'); save(p); v = last(p, 'md_scores')['v']; ok(v['score'] == 6.5 and v['mock'] is True and v['student_id'] == 1, 'practice score saved')
    p.click('#aEd'); p.fill('[name=sat_target]', '1505'); save(p); ok('Wrong score' in p.inner_text('.mq-dlg .err'), 'SAT 1505 refused'); p.fill('[name=sat_target]', ''); save(p); v = last(p, 'md_students')['v']; ok(v['sat_target'] is None and v['full_name'] == 'Alfa Betova' and v['ielts_target'] == 7, 'student saved')
    # progress: rings, reasons, target line, side by side, large screen
    p.goto(BASE + 'milliy.html?r#progress'); p.wait_for_timeout(600); a = p.locator('.mq-pc', has_text='Alfa'); x = a.inner_text()
    ok(all(z in x for z in ('72', '44 / 61', '+4 lessons', 'Last on the platform', 'Overdue', '7.5', 'target reached', 'lessons a week')) and a.locator('.mq-ring.no').count() == 1, f'card: rings, change, reasons, goal {x}')
    ok(p.locator('.mq-pc').count() == 2 and 'Zeta' not in p.inner_text('#view') and '+4' in p.inner_text('.mq-best'), 'only active students; most improved')
    p.click('[data-pv=table]'); ok(p.locator('.mq-cmp tbody tr').count() == 2 and '72%' in p.inner_text('.mq-cmp'), 'side by side'); p.screenshot(path=f'{OUT}/compare.png')
    p.click('#aBig'); p.wait_for_timeout(900); b = p.inner_text('.mq-bigd'); ok('Alfa' not in b and 'Gamma' not in b and '157' in b and '+4' in b, 'large screen: no names'); p.screenshot(path=f'{OUT}/big.png'); p.click('.mq-bigd [data-x]'); ok(p.locator('.mq-bigd').count() == 0, 'closes')
    p.goto(BASE + 'milliy.html?q#students'); p.wait_for_timeout(500); x = p.locator('.mq-card', has_text='Alfa').inner_text(); y = p.locator('.mq-card', has_text='Gamma').inner_text()
    ok('Shortlist' in x and 'overdue' in x and 'none yet' in y and 'no open task' in y and 'Open profile' in x, f'cards: next task and last meeting {x} {y}'); p.locator('.mq-card', has_text='Alfa').click(); p.wait_for_timeout(200); ok(p.url.endswith('#s1') and p.locator('.mq-hero').count() == 1, 'a card opens the profile')
    # university applications
    p.goto(BASE + 'milliy.html?u#apps'); p.wait_for_timeout(600); x = p.inner_text('#view'); ok('1/2' in x and 'Alfa Tech' in x and '<b>x</b>' in x and '1/2' in p.inner_text('.mq-ap-c') and p.locator('.mq-ap').count() == 1 and 'Gamma Deltayeva' in x, 'list: only active students, who has no list')
    p.click('[data-g=result]'); ok('60% grant' in p.inner_text('#view') and 'Beta Medical' in p.inner_text('#view'), 'results')
    p.click('[data-newapp="2"]'); d = p.locator('.mq-dlg'); ok(p.input_value('[name=student_id]') == '2', 'student chosen'); p.fill('[name=uni]', 'Alfa Tech — South Korea'); p.locator('[name=uni]').dispatch_event('change')
    ok(p.input_value('[name=deadline]') == D(20) and 'apply.alfa' in p.input_value('[name=portal_url]') and d.locator('.un-ck-row').count() == 2 and 'IELTS ≥ 6' in d.inner_text() and 'no score yet' in d.inner_text(), 'takes deadline, link, documents; shows the requirements')
    p.fill('[data-cknew]', 'Photo'); p.click('[data-ckadd]'); d.locator('.un-ck-row').first.locator('input').check(); p.fill('[name=scholarship_pct]', '140'); save(p); ok('0–100' in d.locator('.err').inner_text(), 'grant over 100 refused'); p.fill('[name=scholarship_pct]', '50'); p.select_option('[name=stage]', 'submitted'); save(p)
    v = last(p, 'md_apps')['v']; ok(v['student_id'] == 2 and v['university_id'] == 1 and [c['done'] for c in v['checklist']] == [True, False, False] and v['scholarship_pct'] == 50 and v['submitted_on'] == D(0), f'saved {v}')
    p.click('#aApp'); p.select_option('[name=student_id]', '1'); p.fill('[name=uni]', 'New College'); save(p); ok('not in the portal' in p.inner_text('.mq-dlg .err') and p.locator('.mq-newu').is_visible(), 'unknown university asks for the country'); p.fill('[name=country]', 'Italy'); p.fill('[name=website]', 'new.example'); save(p)
    ok(last(p, 'universities')['v'] == dict(name='New College', country='Italy', website='https://new.example') and last(p, 'md_apps')['v']['student_id'] == 1, 'a new university is added')
    p.goto(BASE + 'milliy.html?w#home'); p.wait_for_timeout(600); ok('University deadline within 14 days' in p.inner_text('#view') and 'Alfa Tech' in p.inner_text('#view'), 'dashboard: deadline'); p.goto(BASE + 'milliy.html?w2#s1'); p.wait_for_timeout(600); p.click('[data-app="1"]'); ok(p.locator('.mq-dlg .un-ck-row').count() == 2 and p.input_value('[name=fee_waiver]') == 'requested', 'opens from the student page')
    # rating
    p.goto(BASE + 'milliy.html?rt#rating'); p.wait_for_timeout(600); x = p.inner_text('#view'); do = p.locator('.mq-rt-do').inner_text()
    ok(all(z in do for z in ('rejected: correct it', 'the date looks wrong', 'there is a score', 'documents missing: 1', 'in review since')) and 'Gamma Deltayeva' in x and 'Zeta' not in x and '1.5' in p.inner_text('.mq-sum') and '9' not in p.inner_text('.mq-sum'), f'rating: what to do, only active students {do}')
    ok(p.locator('.mq-rt tbody tr').count() == 2 and p.locator('.mq-rt tbody .mq-rt-c').count() == 20 and '1.5' in p.locator('.mq-rt tbody tr').first.inner_text(), 'ten categories, most points first')
    p.click('.mq-rt [data-rate="1:ielts"]'); ok(p.input_value('[name=it0]') == 'IELTS 7.5' and not p.locator('[name=points]').is_visible(), 'the saved score is offered'); p.check('[name=ip0]'); p.select_option('[name=state]', 'review'); p.fill('[name=id0]', D(-20)); save(p); v = last(p, 'md_rating')['v']
    ok(v['student_id'] == 1 and v['category'] == 'ielts' and v['items'] == [dict(t='IELTS 7.5', d=D(-20), p=True)] and v['sent_on'] == D(0) and v['points'] is None, f'saved {v}')
    p.click('.mq-rt [data-rate="1:olymp"]'); d = p.locator('.mq-dlg'); ok(p.input_value('[name=it0]') == 'Maths <i>1st</i>' and 'olympiad' in p.input_value('[name=reply]'), 'opens with its achievements'); p.screenshot(path=f'{OUT}/rating-form.png'); d.locator('[data-rm]').nth(1).click(); p.click('[data-add]'); d.locator('[data-p]').last.check(); save(p); ok('Write what' in d.locator('.err').inner_text(), 'an achievement needs a name'); d.locator('[data-t]').last.fill('IT')
    p.select_option('[name=state]', 'approved'); p.fill('[name=points]', '101'); save(p); ok('0–100' in d.locator('.err').inner_text(), 'over 100 refused'); p.fill('[name=points]', '4'); p.fill('[name=decided_on]', D(3)); save(p); ok('future' in d.locator('.err').inner_text(), 'no decision in the future'); p.fill('[name=decided_on]', D(-1)); save(p); v = last(p, 'md_rating')['v']; ok(v['points'] == 4 and [i['t'] for i in v['items']] == ['Maths <i>1st</i>', 'IT'] and v['state'] == 'approved', f'points saved {v}')
    p.goto(BASE + 'milliy.html?rt2#home'); p.wait_for_timeout(600); ok('Something to do in the rating' in p.inner_text('#view'), 'dashboard: rating'); p.goto(BASE + 'milliy.html?rt3#s1'); p.wait_for_timeout(600); ok(p.locator('.mq-rt-r').count() == 3 and '1.5' in p.inner_text('.mq-rt-t') and p.locator('.mq-rt-add button').count() == 7 and '<b>olympiad</b>' in p.inner_text('#view'), 'card on the student page')
    # report and alerts
    p.goto(BASE + 'milliy.html?rp#report'); p.wait_for_timeout(600); x = p.inner_text('.mq-pp'); ok('maslahatchi hisoboti' in x and 'Ish <b>1</b>' in x and 'Alfa Betova' in x and 'Zeta' not in x and 'Muammolar' not in x and p.locator('#ppS').is_disabled(), f'report {x[:300]}')
    p.fill('[name=problems]', 'Kam vaqt'); ok('Muammolar va takliflar' in p.inner_text('.mq-pp') and p.locator('#ppS').is_enabled(), 'typed words are on the paper at once'); p.emulate_media(media='print'); p.pdf(path=f'{OUT}/report.pdf', prefer_css_page_size=True); import subprocess; pt = subprocess.run(['pdftotext', f'{OUT}/report.pdf', '-'], capture_output=True, text=True).stdout; ok('maslahatchi hisoboti' in pt and 'Kam vaqt' in pt and 'Print or PDF' not in pt and 'Milliy dastur\n' not in pt[:40], f'the printed page has only the report {pt[:200]}'); p.emulate_media(media='screen')
    with p.expect_download() as dl: p.click('#aWord')
    dl.value.save_as(f'{OUT}/report.docx'); v = last(p, 'md_report_notes'); ok(dl.value.suggested_filename.endswith('.docx') and v['op'] == 'upsert' and v['v']['problems'] == 'Kam vaqt', f'saved before the file is made {v}')
    p.select_option('#ppP', D(0)[:4]); p.wait_for_timeout(500); ok(D(0)[:4] + '-yil' in p.inner_text('.mq-pp') and 'Ish' not in p.inner_text('.mq-pp'), 'another period has its own words')
    p.add_init_script("window.__AL={on:false,tg:true,today:null}; window.__RPCFN={md_alert_me:()=>window.__AL, md_alert_set:a=>({on:a.p_on,tg:true,today:'Test: 2'})}")
    p.goto(BASE + 'milliy.html?al#home'); p.wait_for_timeout(600); ok('Numbers only' in p.inner_text('.mq-z'), 'alerts are off'); p.click('[data-alon]'); p.wait_for_timeout(300); ok(rpc(p, 'md_alert_set')['a'] == dict(p_on=True) and 'Test: 2' in p.inner_text('.mq-z') and 'Turn off' in p.inner_text('.mq-z'), 'switch'); p.locator('.mq-z').screenshot(path=f'{OUT}/alerts.png')
    # photo
    from PIL import Image; pic = os.path.join(OUT, 'in.png'); im = Image.new('RGB', (600, 900), '#20a040'); im.paste('#d02020', (0, 0, 600, 200)); im.save(pic); open(os.path.join(OUT, 'bad.png'), 'w').write('no')
    p.goto(BASE + 'milliy.html?ph#s1'); p.wait_for_timeout(500); p.click('#aEd'); p.set_input_files('[data-phf]', os.path.join(OUT, 'bad.png')); p.wait_for_timeout(200); ok('not a picture' in p.inner_text('.mq-dlg .err'), 'a broken file is refused')
    p.set_input_files('[data-phf]', pic); p.wait_for_timeout(400); ok(p.locator('.mq-dlg img.mq-av').count() == 1, 'preview'); p.screenshot(path=f'{OUT}/photo-form.png'); save(p); v = last(p, 'md_students')['v']['photo']; ok(v.startswith('data:image/jpeg;base64,') and len(v) < 60000, f'small JPEG {len(v)}')
    c2, p2, e2 = page(br, 'kaa', 360, url='milliy.html#students', data={**MD, 'md_students': [dict(MD['md_students'][0], photo=v), dict(MD['md_students'][1], photo='x" onerror="alert(1)')]}); ok(p2.locator('.mq-card img.mq-av').count() == 1 and p2.evaluate('document.querySelector("img.mq-av").naturalWidth') == 240 and not e2, 'photo on the card, anything else is not drawn'); p2.screenshot(path=f'{OUT}/photo-card.png'); p2.goto(BASE + 'milliy.html?q#s1'); p2.wait_for_timeout(500); p2.click('#aEd'); p2.click('[data-phx]'); save(p2); ok(last(p2, 'md_students')['v']['photo'] is None, 'removed'); c2.close()
    # platform copy
    T = open(os.path.join(HERE, '../unit/milliy_core_test.js'), encoding='utf-8').read().split('const TXT = `')[1].split('`;')[0].replace('\\n', '\n')
    p.goto(BASE + 'milliy.html?z#home'); p.wait_for_timeout(500); p.click('#aPl'); p.fill('#plText', 'nothing here'); ok('No students found' in p.inner_text('#plRes'), 'other text is refused'); p.fill('#plText', T); ok(p.locator('.mq-pl').count() == 3 and p.locator('.mq-pl.new').count() == 2, 'one known name, two unknown'); p.screenshot(path=f'{OUT}/paste.png')
    p.select_option('[data-pl="1"]', '2'); save(p); v = last(p, 'md_progress'); ok(v['op'] == 'upsert' and [x['student_id'] for x in v['v']] == [1, 2] and last(p, 'md_students')['v'] == {'platform_name': 'Gámma Deltayev'}, 'saved, the other spelling remembered')
    p.goto(BASE + 'milliy.html?n#news'); p.wait_for_timeout(500); p.click('#aNews'); p.fill('[name=title]', 'Hi'); save(p); ok(last(p, 'md_news')['v'] == dict(title='Hi', body=None, pinned=False), 'announcement saved'); ok(not errs, f'no errors {errs}'); c.close()
    for role in ('teacher', 'student'):
        c, p, errs = page(br, 'en', 1280, role=role, url='milliy.html', data=MD); ok('dashboard.html' in p.url and p.locator('a[href^="milliy.html"]').count() == 0, f'{role} is sent away'); c.close()
    c, p, errs = page(br, 'en', 1280, url='milliy.html#apps', data={k: v for k, v in MD.items() if k != 'md_apps'}); ok(p.locator('#tabs a[href="#apps"]').count() == 0 and 'Dashboard' in p.inner_text('#tabs .on') and not errs, 'before sql/193: no tab, the rest works'); c.close()
    c, p, errs = page(br, 'en', 1280, url='milliy.html#rating', data={k: v for k, v in MD.items() if k != 'md_rating'}); ok(p.locator('#tabs a[href="#rating"]').count() == 0 and not errs, 'before sql/196: no tab, the rest works'); c.close()
    c, p, errs = page(br, 'en', 1280, url='milliy.html#report', data={k: v for k, v in MD.items() if k != 'md_report_notes'}); ok(p.locator('#tabs a[href="#report"]').count() == 0 and p.locator('.mq-z').count() == 0 and not errs, 'before sql/197: no tab, no switch'); c.close()
    c, p, errs = page(br, 'en', 1280, url='milliy.html'); ok('sql/192' in p.inner_text('#view') and not errs, 'before sql/192: a message'); c.close(); br.close()
print('\nAll good' if not bad else f'\n{len(bad)} problem(s)'); sys.exit(1 if bad else 0)
