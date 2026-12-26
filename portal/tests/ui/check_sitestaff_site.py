"""Teachers and staff from the portal on the built website (_src/stafflive.py). New people are invented.
  python3 portal/tests/ui/check_sitestaff_site.py make > /tmp/staff.json   the people of today, but the director, the counsellor, the
      leaders of clubs and two class teachers left, new people came, one name was corrected (real names: keep the file out of git)
  KQ_STAFF_FILE=/tmp/staff.json python3 _src/build.py                         (in a copy of the repository: the photos of people who left are taken away)
  python3 portal/tests/ui/check_sitestaff_site.py /tmp/staff.json [folder of the built site]"""
import json, os, re, subprocess, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')); E = [''] * 4
def make():
    d = json.loads(subprocess.run([sys.executable, os.path.join(ROOT, '_src', 'stafflive.py')], capture_output=True, text=True, check=True).stdout); P = d['people']
    clubs = re.findall(r'leader=\("[^"]+", "([a-z-]+)"', open(os.path.join(ROOT, '_src', 'clubs.py'), encoding='utf-8').read())
    go = [p['slug'] for p in P if p['data'].get('role') in ('director', 'adviser')] + clubs + [s for s in dict.fromkeys(d['heads'].values()) if s not in clubs][:2]
    for s in go:
        p = next(x for x in P if x['slug'] == s); P.remove(p); d['left'].append(dict(slug=s, kind=p['kind'], key=p['key'], rev=2, la=p['data']['la'], cy=p['data']['cy']))
    d['heads'] = {c: s for c, s in d['heads'].items() if s not in go}
    def new(slug, kind, key, **k):
        b = dict(la='', cy='', email='', photo=''); b.update(dict(cat='', edu=[], spec='', train=None, since=None, join='', bd='', pos=E, prev=E, prevwork=E, ach=[]) if kind == 'teacher' else dict(phone='', tg='', info=[], t='')); b.update(k); P.append(dict(slug=slug, kind=kind, key=key, rev=1, data=b))
    new('ulgi-ulgieva', 'staff', 'Úlgi Úlgieva', la='Úlgi Úlgieva', cy='Үлги Үлгиева', role='director', phone='+998911112233', tg='example_u', email='u@example.uz', info=[['Tájiriybeli basshı', '', '', '']])
    new('testova-nur', 'staff', 'Testova Nur', la='Testova Nur', cy='Тестова Нур', role=['Medbike', 'Nurse', '', ''])
    new('ulgiev-gayrat', 'teacher', 'Үлгиев Ғайрат', la='Úlgiev Ǵayrat', cy='Үлгиев Ғайрат', subj=['Shaxmat', 'Chess', '', ''], cat='first', edu=[[2020, ['Úlgi universiteti', '', '', ''], 'ba']], spec=['Shaxmat teoriyası', '', '', ''], since=2020, join='2026-09', bd='12-26', ach=[dict(t=['Jeńis', '', '', ''], l=[['https://example.uz', ['Kóriw', '', '', '']]])], photo='none')
    p = next(x for x in P if x['kind'] == 'teacher' and x['slug'] not in d['heads'].values()); p['data'].update(la='Úlgieva Aygúl', cy='Үлгиева Айгүл'); p['rev'] = 2; d['heads']['10-C'] = 'ulgiev-gayrat'; d['n'] = 99
    json.dump(d, sys.stdout, ensure_ascii=False, indent=1)
if sys.argv[1:2] == ['make']: make(); sys.exit()
D = json.load(open(sys.argv[1], encoding='utf-8')); B = sys.argv[2] if len(sys.argv) > 2 else ROOT; bad = []
def ok(c, w):
    print(('PASS  ' if c else 'FAIL  ') + w); c or bad.append(w)
rd = lambda p: open(os.path.join(B, p), encoding='utf-8').read(); has = lambda p: os.path.exists(os.path.join(B, p))
left = [(('leadership/' if p['kind'] == 'staff' else 'teachers/') + p['slug'] + '/', p) for p in D['left']]
for l, pre in (('kaa', ''), ('en', 'en/'), ('uz', 'uz/'), ('ru', 'ru/')):
    t = rd(pre + 'teachers/index.html'); s = rd(pre + 'leadership/index.html'); f = rd(pre + 'index.html')
    ok('href="ulgiev-gayrat/"' in t and not any(p['slug'] + '/' in t for a, p in left if p['kind'] == 'teacher'), f'{l}: the list of teachers')
    ok('ulgi-ulgieva/' in s and 'testova-nur/' in s and not any(p['slug'] + '/' in s for a, p in left if p['kind'] == 'staff'), f'{l}: leadership and staff')
    ok(('Үлги Үлгиева' if l == 'ru' else 'Úlgi Úlgieva') in f[f.index('sfwho'):], f'{l}: the new director in the footer')
    ok(('Chess' if l == 'en' else 'Shaxmat') in rd(pre + 'teachers/ulgiev-gayrat/index.html'), f'{l}: page of the new teacher')
ok(all('http-equiv="refresh"' in rd(a + 'index.html') for a, p in left), 'the old addresses lead to the lists')
ok(not any(has(f'photos/{"leaders" if p["kind"] == "staff" else "teachers"}/{p["slug"]}{x}.jpg') for a, p in left for x in ('', '-p', '-s')), 'photos of people who left are not published')
ok('ulgiev-gayrat' in rd('classes/10-c/index.html'), 'class teacher'); ok(json.loads(rd('portal/data/site-staff.json'))['n'] == D['n'], 'the version for the portal page')
# nobody links to a page or a photo that is gone (older news may: the old address leads to the list)
gone = {}; rx = re.compile('|'.join(re.escape(a) for a, p in left) + '|' + '|'.join(f'photos/(?:leaders|teachers)/{re.escape(p["slug"])}[-.]' for a, p in left))
for base, dirs, files in os.walk(B):
    dirs[:] = [x for x in dirs if x not in ('.git', '_src', 'portal', 'node_modules', 'graphify-out')]
    for n in files:
        if n.endswith(('.html', '.json', '.xml')) and not re.search(r'(^|/)(news|whatsnew)(/|$)', os.path.relpath(base, B)) and not any(base.endswith(a.rstrip('/')) for a, p in left):
            for m in rx.findall(open(os.path.join(base, n), encoding='utf-8', errors='replace').read()): gone.setdefault(m, set()).add(os.path.relpath(os.path.join(base, n), B))
for k, v in sorted(gone.items()): print('   ', k, len(v), sorted(v)[:4])
ok(not gone, 'no links to people who left')
print('ALL PASS' if not bad else f'{len(bad)} FAIL'); sys.exit(bool(bad))
