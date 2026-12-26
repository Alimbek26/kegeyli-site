"""The programme students' own page (dastur.html, sql/198) in headless Chrome with fake-supabase.js and an invented student: 4 languages at 360 and 1280 px, every view, light and dark,
the door (sign in, code), "I have done it", text never HTML, and that other roles are sent away. Usage: python3 portal/tests/ui/check_dastur.py [output folder]"""
import json, os, re, sys
from datetime import date, timedelta
HERE = os.path.dirname(os.path.abspath(__file__)); sys.argv = [sys.argv[0], sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-dastur']
exec(open(os.path.join(HERE, 'check_uni_finder.py'), encoding='utf-8').read().split('with sync_playwright() as pw:')[0])
ME1 = dict(me=dict(full_name='Alfa Betova', grade=11, photo=None, goal='IT <b>x</b>, KAIST', ielts_target='7.0', sat_target=1400, ielts_on=D(12), sat_on=None),
  scores=[dict(id=1, kind='ielts', score='6.5', mock=False, on_date=None), dict(id=2, kind='sat', score='1450', mock=False, on_date=None), dict(id=3, kind='gpa', score='4.42', mock=False, on_date=None), dict(id=4, kind='ielts', score='7', mock=True, on_date=None)],
  tasks=[dict(id=1, title='Shortlist <i>5</i>', details='five universities', due_on=D(-2), done_on=None, said_on=None), dict(id=2, title='Essay draft', details=None, due_on=D(6), done_on=None, said_on=D(0)), dict(id=3, title='CV', details=None, due_on=None, done_on=D(-9), said_on=None)],
  meetings=[dict(id=2, held_on=D(1), starts_at='15:00:00', form='group', topic='Essay', status='planned', mark=None), dict(id=1, held_on=D(-6), starts_at=None, form='one', topic='Plan', status='held', mark='came')],
  news=[dict(id=1, title='Friday', body='Come <u>all</u>', pinned=True, created_at=D(-1))],
  progress=[dict(taken_on=D(0), last_on=D(-1), tests=9, accuracy=80, avg_score=90, courses=[dict(n='IELTS', d=41, t=81), dict(n='SAT Math', all=True)]), dict(taken_on=D(-7), last_on=None, tests=9, accuracy=80, avg_score=90, courses=[dict(n='IELTS', d=30, t=81), dict(n='SAT Math', all=True)])],
  apps=[dict(id=1, name='Alfa Tech', country='South Korea', website='javascript:alert(1)', program='IT', category='reach', stage='preparing', deadline=D(9), portal_url='https://apply.alfa.example', checklist=[dict(k='essay', done=True), dict(t='Video <i>1</i>', done=False)], scholarship_pct=None, ielts_min='7', sat_min=1400), dict(id=2, name='Beta Medical', country='Italy', website=None, program=None, category=None, stage='offer', deadline=None, portal_url=None, checklist=[], scholarship_pct=60, ielts_min=None, sat_min=None)],
  rating=[dict(category='olymp', state='rejected', points=None, items=[dict(t='Maths <i>1st</i>', p=False)]), dict(category='art', state='approved', points='1.50', items=[])])
def go(br, lang, w, h='', role='student', me=ME1, extra='', dark=False):
    c, p, errs = page(br, lang, w, role=role, url='dastur.html' + h); p.add_init_script(f"window.__ME1={json.dumps(me, ensure_ascii=False)};window.__RPCFN={{md_me:a=>a.p_student===7?{json.dumps(ME1, ensure_ascii=False)}:window.__ME1,md_join:a=>{{if(a.p_code==='WAITS-WAITS')return{{__error:{{message:'too many tries, wait an hour'}}}};const g=a.p_code==='ABCDE-FGHJK';if(g)window.__ME1={json.dumps(ME1, ensure_ascii=False)};return g}},md_task_said:a=>a.p_on,md_enter:()=>{{if(window.__MAIL)window.__ME1={json.dumps(ME1, ensure_ascii=False)};return !!window.__MAIL}}}};{extra}" + ("localStorage.setItem('kq-theme','dark');" if dark else ''))
    p.goto(BASE + 'dastur.html' + ('?x=1' if '?' not in h else '') + h); p.reload(); p.wait_for_timeout(500); return c, p, errs
rpc = lambda p, n: p.evaluate(f'(window.__RPC||[]).filter(x=>x.name==="{n}").pop()')
with sync_playwright() as pw:
    br = pw.chromium.launch()
    for lang in ('kaa', 'en', 'uz', 'ru'):
        for w in (360, 1280):
            for h in ('home', 'tasks', 'unis', 'wins'):
                c, p, errs = go(br, lang, w, '#' + h, dark=lang == 'uz'); b = p.inner_text('body'); raw = re.findall(r'\b(?:mq|un|dk)_\w+|undefined|NaN|\[object', b); sw = p.evaluate('document.documentElement.scrollWidth-innerWidth')
                ok(not errs and not raw and sw <= 1 and p.locator('main i:has-text("5"), main i:has-text("1st"), main u').count() == 0, f'{lang} {w} #{h} {errs} {raw} {sw}'); p.screenshot(path=f'{OUT}/{lang}-{w}-{h}.png', full_page=True); c.close()
    c, p, errs = go(br, 'en', 1280, '#home'); x = p.inner_text('main')
    ok('Hello, Alfa!' in x and p.locator('.dk-next li').count() == 4 and p.locator('.dk-next li').first.get_attribute('class') == 'k-late' and 'documents left: 1' in x and 'target reached' in x and '+11 lessons' in x and 'Come <u>all</u>' in x, f'home {x}'); ok(p.inner_text('.dk-nav i') == '1', 'one open task to do')
    p.click('.dk-nav a[href="#tasks"]'); p.wait_for_timeout(100); ok('will check' in p.inner_text('main') and 'CV' in p.inner_text('.dk-tasks.done') and 'Came' in p.inner_text('.dk-meets'), 'tasks and meetings'); p.click('[data-said="1:1"]'); p.wait_for_timeout(200)
    ok(rpc(p, 'md_task_said')['a'] == dict(p_task=1, p_on=True) and p.locator('[data-said="1:0"]').count() == 1 and p.locator('.dk-nav i').count() == 0, 'I have done it')
    p.click('.dk-nav a[href="#unis"]'); p.wait_for_timeout(100); x = p.inner_text('main'); ok(all(z in x for z in ('Needs: IELTS 7', 'you have 6.5', '1 / 2', '60%', 'Video <i>1</i>')) and p.locator('main a[href^=javascript]').count() == 0 and p.locator('main a[href="https://apply.alfa.example"]').count() == 1, f'universities {x}')
    p.click('.dk-nav a[href="#wins"]'); p.wait_for_timeout(100); ok('1.5' in p.inner_text('.dk-pts') and p.locator('.dk-cat').count() == 10 and 'document needed' in p.inner_text('main'), 'achievements'); ok(not errs, f'{errs}'); c.close()
    # no code yet
    c, p, errs = go(br, 'kaa', 360, me=None, role='pending'); ok(p.locator('#fC').count() == 1 and '@' in p.inner_text('.dk-note') and p.locator('#dkOther').count() == 1 and not p.locator('.dk-nav').is_visible(), 'asks for the code'); p.screenshot(path=f'{OUT}/code.png', full_page=True); p.fill('#fC', 'XXXXX-XXXXX'); p.click('#dkC .btn'); p.wait_for_timeout(150); ok('durıs emes' in p.inner_text('.dk-err'), 'wrong code'); p.fill('#fC', 'WAITS-WAITS'); p.click('#dkC .btn'); p.wait_for_timeout(150); ok('saat' in p.inner_text('.dk-err'), 'too many'); p.fill('#fC', 'ABCDE-FGHJK'); p.click('#dkC .btn'); p.wait_for_timeout(300); ok('Alfa' in p.inner_text('main') and not errs, f'the page opens {errs}'); c.close()
    c, p, errs = go(br, 'kaa', 360, me=None, role='pending', extra='window.__MAIL=true;'); ok('Alfa' in p.inner_text('main') and p.locator('#fC').count() == 0 and not errs, f'a known Gmail needs no code {errs}'); c.close()
    # not signed in
    for w in (360, 1280):
        c, p, errs = go(br, 'en', w, extra="document.addEventListener('DOMContentLoaded',()=>{});window.__NOSESSION=true;const _d=Object.getOwnPropertyDescriptor(window,'supabase');"); p.evaluate("sb.auth.getSession=async()=>({data:{session:null}});start()"); p.wait_for_timeout(200)
        ok(p.locator('.pr-google').count() == 1 and p.locator('.dk-cover li').count() == 3 and p.evaluate('document.documentElement.scrollWidth-innerWidth') <= 1, 'door'); p.click('[data-m=up]'); p.screenshot(path=f'{OUT}/door-{w}.png', full_page=True); p.click('#dkF .btn'); ok('full name' in p.inner_text('.dk-err').lower(), 'name asked'); ok(not errs, f'{errs}'); c.close()
    # others
    c, p, errs = go(br, 'en', 1280, me=None, role='teacher'); ok('national programme' in p.inner_text('main') and p.locator('#fC').count() == 0, 'a teacher gets no code box'); c.close()
    c, p, errs = go(br, 'en', 1280, '?as=7#tasks', me=None, role='admin'); ok('what the student sees' in p.inner_text('main') and p.locator('[data-said]').first.is_disabled() and rpc(p, 'md_me')['a'] == dict(p_student=7), 'an admin looks, cannot press'); c.close()
    for pg in ('dashboard.html', 'index.html'):
        c, p, errs = page(br, 'en', 1280, role='dastur', url=pg); p.wait_for_timeout(400); ok('dastur.html' in p.url, f'{pg} sends the student here {p.url}'); c.close()
    br.close()
print('\nAll good' if not bad else f'\n{len(bad)} problem(s)'); sys.exit(1 if bad else 0)
