"""Students, test results, graduates, admissions abroad and homepage figures from the portal on the website (_src/resultlive.py, sql/213).
The sample is made from the values in the code (next school year, one student and one graduate not shown, one class of graduates and one figure more), so no name is typed here:
  python3 portal/tests/ui/check_siteresults_site.py sample /tmp/res.json
  KQ_RESULT_FILE=/tmp/res.json python3 _src/build.py      (best in a copy of the repository: a build rewrites portal/data)
  python3 portal/tests/ui/check_siteresults_site.py <folder of the build> /tmp/res.json"""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.abspath(os.path.join(HERE, '..', '..', '..', '_src'))
if len(sys.argv) > 2 and sys.argv[1] == 'sample':
    d = json.loads(subprocess.run([sys.executable, os.path.join(SRC, 'resultlive.py')], capture_output=True, text=True, check=True).stdout)
    a, b = d['year'].split('/'); d['year'] = f'{int(a) + 1}/{int(b) + 1}'; gone = d['pupils'].pop(3)
    t = json.loads(json.dumps(d['tests'][0])); t.update(y=d['year'], t=2, d=f'{int(a) + 1}-12-05'); d['tests'].insert(0, t)
    for x in d['tests']: x['rows'] = [r for r in x['rows'] if r['n'] != gone[0]]
    g = d['grads'][0]['people'][0]; d['grads'][0]['people'][0] = {'cy': '', **{k: g[k] for k in ('inst', 'f', 'sec') if k in g}}
    d['insts']['i_sample'] = ['Úlgi universiteti', 'Sample University', '', '', 'tashkent', 'uni', 'UU']
    d['grads'].append(dict(y=f'{a}/{b}', people=[dict(la='Úlgibaeva Aygúl', cy='Үлгибаева Айгүл', slug='ulgibaeva-aygul', inst='i_sample', f='med', sec='11A', now=['Oqıp atır', 'Studies medicine', '', '']), dict(la='Sınawov Berdaq', cy='Сынаўов Бердақ', slug='sinawov-berdaq', sec='11A')], secs={'11A': {}}))
    d['figs']['tiles'][1] = dict(k='own', v='77,7%', t=['úlgi kórsetkish', 'sample figure', '', ''], s=['úlgi', 'sample', '', '']); d['figs']['asof'] = f'{int(a) + 1}-12'
    json.dump([gone[0], g['la']], open(sys.argv[2] + '.gone', 'w', encoding='utf-8')); json.dump(d, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False); sys.exit()
ROOT = os.path.abspath(sys.argv[1]); d = json.load(open(sys.argv[2], encoding='utf-8')); problems = []; GONE = json.load(open(sys.argv[2] + '.gone', encoding='utf-8'))
def ok(c, what):
    print(('PASS  ' if c else 'FAIL  ') + what); c or problems.append(what)
rd = lambda *p: open(os.path.join(ROOT, *p), encoding='utf-8').read()
for l, uni, fig, v in (('', 'Úlgi universiteti', 'úlgi kórsetkish', '77,7%'), ('en/', 'Sample University', 'sample figure', '77.7%'), ('uz/', 'Úlgi universiteti', 'úlgi kórsetkish', '77,7%'), ('ru/', 'Úlgi universiteti', 'úlgi kórsetkish', '77,7%')):
    n = l or 'kaa/'; s = rd(l + 'index.html'); ok(fig in s and v in s and 'úlgi' in s or 'sample' in s, n + ': the new figure on the home page')
    s = rd(l + 'graduates/index.html'); ok(uni in s, n + ': the new university'); s = rd(l + 'alumni/index.html'); ok('ulgibaeva-aygul' in s, n + ': the new class among the alumni')
    ok(os.path.exists(os.path.join(ROOT, l, 'alumni/ulgibaeva-aygul/index.html')), n + ': a page of the new graduate'); s = rd(l + 'results/index.html'); ok('term-2/' in s and os.path.exists(os.path.join(ROOT, l, 'results/term-2/index.html')), n + ': the results of the new year')
    y = d['tests'][-1]['y'].replace('/', '-'); ok(os.path.isdir(os.path.join(ROOT, l, 'results', y)), n + ': the results of the year before keep a page')
found = {}
for dp, ds, fs in os.walk(ROOT):
    ds[:] = [x for x in ds if x not in ('_src', '.git', 'photos', 'sql', 'tests', 'node_modules', 'files')]
    for f in fs:
        if f.endswith(('.html', '.json', '.xml', '.txt')):
            s = open(os.path.join(dp, f), encoding='utf-8', errors='ignore').read()
            for i, g in enumerate(GONE):
                if g in s: found.setdefault(i, []).append(os.path.relpath(os.path.join(dp, f), ROOT))
ok(not found.get(0), 'a student who is not shown is on no page ' + str(found.get(0, [])[:5])); ok(not found.get(1), 'a graduate who is not shown is on no page ' + str(found.get(1, [])[:5]))
c = json.loads(rd('portal/data/site-results.json')); ok(c['year'] == d['year'] and set(c['auto']) == {'uni', 'certs', 'exams', 'teach'} and all(len(x) == 4 for x in c['auto'].values()), 'the spare copy with the counted figures')
print('ALL PASS' if not problems else f'{len(problems)} FAIL'); sys.exit(bool(problems))
