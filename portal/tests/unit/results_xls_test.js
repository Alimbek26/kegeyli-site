// node portal/tests/unit/results_xls_test.js   reading the Excel file of test results (portal/siteresults-xls.js). Invented people only.
const X = require('../../siteresults-xls.js'), A = require('assert');
let n = 0; const ok = (c, l) => { A(c, 'FAIL ' + l); n++; console.log('PASS', l); };
const kinds = (r) => r.cols.filter(c => c.kind).map(c => c.i + ':' + c.kind).join(' '), map = (r) => Object.fromEntries(r.cols.map(c => [c.i, c.kind]));
const P = [{ id: 1, n: 'Úlgieva Aygúl', c: '5-A' }, { id: 2, n: 'Testov Azat', c: '5-A' }, { id: 3, n: 'Testov Azamat', c: '5-B' }, { id: 4, n: 'Xojalepesov Quwanısh', c: '5-B' }];

const a = [['Maktab hisoboti'], [], ['№', 'F.I.Sh.', 'Login', 'Sinf', 'Matematika', 'Ingliz tili', 'To‘g‘ri javoblar', 'Savollar soni', 'Umumiy foiz'], [1, 'Ulgieva Aygul Berik qizi', 'x1', '5-«A»', '51,2', 66, 23, 40, 58.6], [2, 'Testov Azat', 'x2', '5A', 80, 40, 24, 40, 60], [], ['', 'Jami', '', '', 65]];
let r = X.read(a);
ok(r.from === 3 && kinds(r) === '1:name 3:cls 4:ma 5:en 6:ok 7:qn 8:t', 'one row of names of columns, logins left out');
let l = X.rows(a, r.from, map(r));
ok(l.length === 2 && l[0].c === '5-A' && l[0].t === 58.6 && l[0].s.ma === 51.2 && l[0].ok === 23, 'the students, not the line with totals');
const b = [['Familiyasi', 'Ismi', 'Otasining ismi', 'Klass', 'Algebra', '', 'Geometriya', ''], ['', '', '', '', 'To‘g‘ri', '%', 'To‘g‘ri', '%'], ['Тестов', 'Азат', 'Берикович', '9 А', 8, 0.8, 5, 0.5], ['Сынаўов', 'Берик', '', '9-Б', 10, 1, 6, 0.6]];
r = X.read(b); l = X.rows(b, r.from, map(r));
ok(kinds(r) === '0:last 1:first 3:cls 5:alg 7:geo', 'two rows of names, the per cent column of a subject');
ok(l.length === 2 && l[0].c === '9-A' && l[1].c === '9-B' && l[0].s.alg === 80 && l[1].s.alg === 100 && l[0].t === 65, 'parts of one become per cent, the total is worked out');
ok(X.read([['a', 'b'], [1, 2]]) === null, 'a file of something else is refused');
ok(X.match('ULGIEVA AYGUL', '5-A', P).p.id === 1 && X.match('ULGIEVA AYGUL', '5-A', P).sure, 'capital letters, no accents');
ok(X.match('Аяган Бегис', '', P).p === null, 'a stranger is not found');
ok(X.match('Hojalepesov Kuanish', '5-B', P).p.id === 4, 'another spelling');
ok(X.match('Aygúl Úlgieva', '', P).p.id === 1, 'given name first');
ok(X.match('Testov Azat', '5-A', P).p.id === 2 && X.match('Testov Azamat', '5-B', P).p.id === 3, 'two alike names are kept apart');
ok(X.cls('10 «B» sinf') === '10-B' && X.cls('11в') === '11-B' && X.cls('') === '' && X.num('58,6%') === 58.6, 'classes and numbers');
console.log(n, 'checks passed');
