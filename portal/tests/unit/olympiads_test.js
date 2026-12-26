// Olympiad rules (portal/olympiads-core.js) and the same words on the website (_src/achieve.py, _src/olymplive.py).
// node portal/tests/unit/olympiads_test.js
const assert = require('assert'), fs = require('fs'), path = require('path'), { execFileSync } = require('child_process');
const O = require('../../olympiads-core.js'), ROOT = path.join(__dirname, '../../..'); let n = 0;
const eq = (a, b, l) => { assert.deepStrictEqual(a, b, l); n++; };
eq([O.yearOf('2026-08-31'), O.yearOf('2026-09-01'), O.yearOf('2027-01-05')], ['2025/2026', '2026/2027', '2026/2027'], 'school year');
eq(O.years('2026-12-26', 2024), ['2026/2027', '2025/2026', '2024/2025'], 'list of years');
eq(['96.6', '1', '22', '11', '45'].map(s => O.points(s, 3)), ['96,6 балла', '1 балл', '22 балла', '11 баллов', '45 баллов'], 'points in Russian');
eq([0, 1, 2].map(i => O.points('96,6', i)), ['96,6 ball', '96.6 points', '96,6 ball'], 'points');
eq(O.classIn({ grade: 11, letter: 'A', year: '2026/2027' }, '2024/2025'), { grade: 9, letter: 'A' }, 'class two years ago');
eq(O.classIn({ grade: 11, letter: 'A', year: '2024/2025' }, '2026/2027'), null, 'no class after school');
eq(O.lastClass('11A klass, 2025-jılı pitkergen; házir: oqıwda'), { grade: 11, letter: 'A', year: '2024/2025' }, 'last class of a graduate');
eq([O.nameOf('Testova Aygúl Marat qızı'), O.toRu('Sınaqova Shaxnoza'), O.toRu('Jumanov Yusup'), O.ruOf('Мысалқасынова Гүл')], ['Testova Aygúl', 'Сынакова Шахноза', 'Жуманов Юсуп', 'Мысалкасынова Гул'], 'names');
eq(O.turned(O.turned(O.turned(O.turned([[.1, .2, .3, .4]])))).flat().map(v => +v.toFixed(6)), [.1, .2, .3, .4], 'four turns');
eq([O.newsOf('https://kegeyliqm.uz/en/news/2026-12-03-a-test-post/'), O.newsOf('2026-12-03-a-test-post'), O.newsOf('https://example.org/')], ['2026-12-03-a-test-post', '2026-12-03-a-test-post', ''], 'news address');
const base = { award: 'gold', stage: 'region', name: { kaa: 'Sınaq' }, people: [], extra: {}, year: '2026/2027', files: [] };
eq([O.problem(base, '2026-12-26'), O.problem({ ...base, held_on: '2027-01-01' }, '2026-12-26')[1], O.problem({ ...base, score: 'x' }, '2026-12-26')[1]], [null, 'held_on', 'score'], 'missing fields');
const a = { ...base, id: 1, people: [{ name: 'Testova Aygúl' }] };
eq([O.twin({ ...a, id: null, people: [{ name: 'Testova Aygul' }] }, [a])?.id, O.twin({ ...a, id: null, people: [{ name: 'Basqa Bala' }] }, [a])], [1, undefined], 'a repeat');
const CERTS = path.join(require('os').tmpdir(), 'kq-no-certs.json'); fs.writeFileSync(CERTS, '[]');
// the preview on the page and the website write the same words
const R = [{ ...a, held_on: '2026-10-03', score: '88.5', subj: 'geo', extra: { kaa: 'Grant & x', ru: 'Грант' }, people: [{ name: 'Testova Aygúl', ru: 'Тестова Айгуль', grade: 10, letter: 'B' }, { name: 'Mısalov Erjan', grade: 9 }, { name: 'Basqa Bala' }], teacher_other: 'Ustazov Aman' },
  { ...a, people: [], score: '21', extra: {}, on: null }];
const py = JSON.parse(execFileSync('python3', ['-c', `
import sys, json, html
sys.path.insert(0, '_src')
import olymplive as L, achieve as A
R = json.load(sys.stdin)
print("@@" + json.dumps(dict(award={k: list(v[0]) for k, v in A.AWARD.items()}, stage={k: list(v) for k, v in A.STAGE.items()}, subj={k: list(v) for k, v in A.SUBJ.items()},
  who=[[html.unescape(L.who(r, i)) for i in range(4)] for r in R], note=[[html.unescape(L.note(r, i)) for i in range(4)] for r in R], raw=L.note(R[0], 0))))`],
{ cwd: ROOT, input: JSON.stringify(R.map(r => ({ ...r, on: r.held_on }))), env: { ...process.env, KQ_OLYMP_FILE: '/dev/null', KQ_CERT_FILE: CERTS }, stdio: ['pipe', 'pipe', 'ignore'] }).toString().split('@@')[1]);
eq(py.award, O.AWARD, 'words of the awards'); eq(py.stage, O.STAGE, 'words of the stages'); for (const k in O.SUBJ) eq(py.subj[k], O.SUBJ[k], 'subject ' + k);
R.forEach((r, k) => { eq(py.who[k], [0, 1, 2, 3].map(i => O.who(r, r.teacher_other, i)), 'who ' + k); eq(py.note[k], [0, 1, 2, 3].map(i => O.note(r, i)), 'note ' + k); });
assert(py.raw.includes('Grant &amp; x'), 'text of the portal is escaped'); console.log(`olympiads: ${n + 1} checks passed`);
