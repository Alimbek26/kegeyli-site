"""Student page tab "Paper tests" (student-qx.js, sql/119) in headless Chrome with invented people and questions (the repository is public).
Two tests: the newest open first with its score ring, parts, topics to revise and the list of mistakes; the trend line; no tests = empty card.
4 languages, 360 px and 1280 px, no JS errors, no sideways scroll, no untranslated keys. Reuses the set-up of check_student_tools.py.
Usage: CHROME=/usr/bin/google-chrome python3 portal/tests/ui/check_student_qx.py [output folder]"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/kq-shots-sqx'
sys.argv = [sys.argv[0], OUT]
src = open(os.path.join(HERE, 'check_student_tools.py'), encoding='utf-8').read()
__file__ = os.path.join(HERE, 'check_student_tools.py')
exec(src[:src.index('with sync_playwright() as pw:')])
os.makedirs(OUT, exist_ok=True)

def item(n, part, my, a, topic):
    return {'n': n, 'part': part, 'p': f'{n} + {n} = ?', 'o': [str(2 * n), str(2 * n + 1), '<b>x</b>', 'y'], 'a': a, 'v': False, 'my': my, 'topic': topic, 'tpos': 1}
T1 = {'id': 7, 'title': 'Dekabr sınaǵı', 'held_on': '2026-12-15', 'published': True, 'parts': ['mam', 'b1'], 'certs': {}, 'booklet': 101, 'lang': 'uz', 'b1': 'ma', 'b2': None,
      'points': 33.1, 'rights': {'mam': 8, 'b1': 8}, 'saved_at': '2026-12-16T09:00:00Z', 'total': 33.1, 'rank': 3, 'of': 24, 'avg': 28.4,
      'items': [item(11, 'mam', 'A', 0, 'Kasrlar'), item(12, 'mam', 'B', 0, 'Kasrlar'), item(13, 'mam', None, 1, 'Foizlar')] + [item(31 + i, 'b1', 'A', 0 if i < 8 else 2, 'Tenglamalar') for i in range(10)]}
T2 = {**T1, 'id': 5, 'title': 'Noyabr sınaǵı', 'held_on': '2026-11-20', 'published': False, 'total': 20.5, 'points': 20.5, 'rank': 9, 'certs': {'tar': {'p': 11, 's': True, 'l': 'B'}}}
RPC += "window.__RPCFN.qx_student_results = () => window.__QX || [];"

with sync_playwright() as pw:
    br = pw.chromium.launch(**({'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}))
    for lang in ('kaa', 'en', 'uz', 'ru'):
        for width in (360, 1280):
            L = f'{lang} {width}'
            ctx, p, errs = open_page(br, 'student.html#paper', lang, 'student', width)
            ctx.add_init_script(f"window.__QX = {json.dumps([T1, T2], ensure_ascii=False)};"); p.reload(); p.wait_for_timeout(900)
            check(p, errs, f'paper {L}')
            expect(p.locator('.sp-tabs [data-tab=paper].on').count() == 1, f'{L}: tab not open')
            expect(p.locator('.sqx-t').count() == 2 and p.locator('.sqx-b').count() == 1 and p.locator('.sqx-ring').count() == 1, f'{L}: cards')
            expect(p.locator('.sqx-part').count() == 2 and p.locator('.sqx-chip').count() == 3, f'{L}: parts {p.locator(".sqx-part").count()} / topics {p.locator(".sqx-chip").count()}')
            expect(p.locator('.sqx-tr svg circle').count() == 2, f'{L}: trend')
            p.click('.sqx-wrong summary'); p.wait_for_timeout(100)
            expect(p.locator('.sqx-q').count() == 4 and '<b>x</b>' in p.inner_text('.sqx-wrong') and p.locator('.sqx-o li.ok').count() == 4 and p.locator('.sqx-blank').count() == 1, f'{L}: mistakes')
            p.screenshot(path=f'{OUT}/paper-{lang}-{width}.png', full_page=True)
            p.click('.sqx-t:nth-child(3) .sqx-h'); p.wait_for_timeout(150); check(p, errs, f'second {L}')
            expect(p.locator('.sqx-b').count() == 1 and p.locator('.sqx-bar.crt').count() == 1 and p.locator('.sqx-b .qb-tag').count() == 1, f'{L}: second test (certificate, hidden)')
            ctx.close()
    ctx, p, errs = open_page(br, 'student.html#paper', 'kaa', 'student', 1280); p.wait_for_timeout(500); check(p, errs, 'empty')
    if p.locator('#sqx .card').count() != 1 or p.locator('.sqx-t').count(): problems.append('empty: no empty card')
    ctx.close(); br.close()
print('\n'.join('FAIL  ' + x for x in problems) if problems else 'PASS  student page, paper tests: 4 languages, 2 widths'); sys.exit(bool(problems))
