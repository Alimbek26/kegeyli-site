// University matching (portal/uni-core.js). Usage: node portal/tests/unit/uni_test.js
// Invented students and universities only (public repository).
const CERT = require('../../cert-core.js'); global.CERT = CERT;
const DTM = require('../../dtm-core.js'); global.DTM = DTM;
const UNI = require('../../uni-core.js');
let fails = 0;
const ok = (c, label) => { console.log((c ? 'PASS ' : 'FAIL ') + label); if (!c) fails++; };
const NAT = 'Umumtaʼlim fanini bilish darajasi toʻgʻrisidagi milliy sertifikat', FAR = '2099-01-01', ADM = '2027-07-01';
// Aziz: maths A+ 70.1, IELTS 6.5, field maths + physics
const S = CERT.build({ s: [['Testov Aziz', '11-A', 'ma', 'fiz', 'kaa', 'a']],
  c: [[0, 'Matematika', 'national', NAT, 'A+', '70.1', FAR], [0, 'Ingliz tili', 'international', 'IELTS (Academic)', 'B2', '6.5', FAR]], t: [] }, '2026-12-08');
const data = { year: 2026, u: [['Sınaq universiteti', 'Toshkent shahri'], ['Mısal instituti', 'Qoraqalpog‘iston Respublikasi']], d: [
  [0, '60540200', 'Amaliy matematika', 0, 0, 10, 40, 170.2, 120.5, 'ma', 'fiz'],   // 0 maths+physics: 93+11 = 104 → contract with the test
  [0, '60610100', 'Kompyuter injiniringi', 0, 0, 5, 50, 150.0, 100.0, 'ma', 'en'],  // 1 maths+English: 93+63+11 = 167 → grant already
  [1, '60540200', 'Amaliy matematika', 0, 2, 3, 20, 120.0, 80.0, 'ma', 'fiz'],     // 2 Karakalpak group, maths+physics: contract already
  [1, '60111200', 'Jismoniy madaniyat', 0, 0, 5, 20, 100, 60, 'kasb', 'kasb'],      // 3 creative exam: left out
  [0, '60410100', 'Iqtisodiyot', 1, 0, 0, 50, 0, 90.0, 'ma', 'en'],                 // 4 evening, contract only
  [1, '60230100', 'Filologiya: qoraqalpoq tili', 0, 2, 4, 20, 140, 90, 'kaa', 'en']  // 5 Karakalpak language as 1st subject
] };
const rows = UNI.rows(data);
ok(rows.length === 6 && rows[2].uni === 'Mısal instituti' && rows[2].region === 'Qoraqalpog‘iston Respublikasi', 'rows: university and region joined');
const M = UNI.match(S[0], rows, { onDate: ADM });
ok(M.length === 5, 'creative-exam directions are left out (points cannot be counted)');
const byI = {}; M.forEach(m => { byI[m.row.i] = m; });
ok(Math.abs(byI[0].pts - 104) < 0.01 && byI[0].mine, 'maths + physics: 104 from certificates, marked as the student\'s own field');
ok(Math.abs(byI[1].pts - 167) < 0.01 && !byI[1].mine, 'maths + English (another field): 93 + 63 + 11 = 167');
ok(byI[1].j.g.st === 'ok' && Math.abs(byI[1].j.g.margin - 17) < 0.05, 'grant already enough at 150 (17 points to spare)');
ok(byI[0].j.g.st === 'test' && Math.abs(byI[0].j.g.need - 66.2) < 0.05 && byI[0].j.c.st === 'test', 'grant 170.2 needs 66.2 more, reachable with the test (85 still open)');
ok(byI[2].j.c.st === 'ok' && byI[2].j.g.st === 'test', 'Karakalpak group: contract 80 already enough, grant 120 with the test');
ok(byI[4].j.g === null && byI[4].j.c.st === 'ok', 'no grant places: grant is not judged');
ok(Math.abs(byI[5].pts - (0 + 63 + 0 + 11 + 0)) < 0.01, 'Karakalpak language as 1st subject = the mother-tongue certificate (none here): 0 + 63 + 11');
const R = UNI.rank(M);
ok(R[0].row.i === 1, 'ranking: grant already enough comes first');
const mine = UNI.match(S[0], rows, { onDate: ADM, field: 'mine' });
ok(mine.length === 2 && mine.every(m => m.mine), 'only the student\'s own field (2 directions)');
ok(UNI.match(S[0], rows, { onDate: ADM, form: 0, lang: 2 }).length === 2, 'filter: day study, Karakalpak language');
const T = UNI.match(S[0], rows, { onDate: ADM, base: 'target', target: 175 });
ok(T.find(m => m.row.i === 0).j.g.st === 'ok' && T.find(m => m.row.i === 1).pts === 175, 'compare with a target of 175: grant 170.2 is enough; a higher certificate total still counts in full');
const N = UNI.match(S[0], rows, { onDate: ADM, base: 130 });
ok(N.find(m => m.row.i === 0).j.c.st === 'ok' && N.find(m => m.row.i === 0).j.g.st === 'no', 'a fixed score (130): contract yes, grant no (no test left to add)');
const C = UNI.counts(M);
ok(C.gOk === 1 && C.cOk === 3, 'counts: grant already at 1 direction, contract at 3');
console.log(fails ? fails + ' FAILED' : 'ALL PASSED'); process.exit(fails ? 1 : 0);
