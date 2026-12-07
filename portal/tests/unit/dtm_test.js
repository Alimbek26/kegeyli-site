// DTM points from certificates (portal/dtm-core.js). Usage: node portal/tests/unit/dtm_test.js
// Invented students only (public repository).
const CERT = require('../../cert-core.js'); global.CERT = CERT;
const DTM = require('../../dtm-core.js');
let fails = 0;
const ok = (c, label) => { console.log((c ? 'PASS ' : 'FAIL ') + label); if (!c) fails++; };
const NAT = 'Umumtaʼlim fanini bilish darajasi toʻgʻrisidagi milliy sertifikat', LANG = 'Chet tilini bilish darajasi toʻgʻrisidagi milliy sertifikat';
const FAR = '2099-01-01', ADM = '2027-07-01';
// raw format of CERT.build: s = [name, class, block1, block2, native, id], c = [i, subject, scope, type, level, result, valid_to]
const raw = { s: [
    ['Testov Aziz', '11-A', 'ma', 'en', 'kaa', 'a'],     // maths A+ 70.1, IELTS 6.5, Qaraqalpaq 58, history none
    ['Úlgieva Dana', '11-A', 'bio', 'kim', 'kaa', 'b'],  // all five, full
    ['Mısalov Erjan', '11-A', 'en', 'ma', 'kaa', 'c'],   // English B1, maths B (no score), IELTS expiring before admission
    ['Sınaqova Malika', '11-A', 'huq', 'en', 'kaa', 'd'],// law: no certificate exam
    ['Orınbaev Islam', '10-A', null, null, null, 'e']     // no field yet
  ], c: [
    [0, 'Matematika', 'national', NAT, 'A+', '70.1', FAR], [0, 'Ingliz tili', 'international', 'IELTS (Academic)', 'B2', '6.5', FAR],
    [0, 'Qoraqalpoq tili', 'national', NAT, 'B+', '58', FAR],
    [1, 'Biologiya', 'national', NAT, 'A', '66', FAR], [1, 'Kimyo', 'national', NAT, 'A+', '72', FAR], [1, 'Qoraqalpoq tili', 'national', NAT, 'A', '65', FAR],
    [1, 'Matematika', 'national', NAT, 'A', '67.5', FAR], [1, 'Tarix', 'national', NAT, 'A', '69', FAR],
    [2, 'Ingliz tili', 'national', LANG, 'B1', '45', FAR], [2, 'Matematika', 'national', NAT, 'B', '', FAR],
    [2, 'Ingliz tili', 'international', 'IELTS (Academic)', '', '7.0', '2027-03-01'],
    [3, 'Ingliz tili', 'international', 'IELTS (Academic)', '', '5.0', FAR], [3, 'Matematika', 'international', 'SAT', '', '1450', FAR]
  ], t: [] };
const S = CERT.build(raw, '2026-12-08');
const R = S.map(s => DTM.calc(s, ADM));
const near = (a, b) => Math.abs(a - b) < 0.011;

ok(near(R[0].places[0].pts, 93), 'A+ maths as 1st subject gives the full 93');
ok(near(R[0].places[1].pts, 63), 'IELTS 6.5 as 2nd subject gives the full 63');
ok(near(R[0].places[2].pts, 9.82), 'Qaraqalpaq 58 as compulsory gives 58 ÷ 65 × 11 = 9.82');
ok(near(R[0].places[3].pts, 11), 'the same maths certificate also fills compulsory maths (11)');
ok(R[0].places[4].pts === 0 && !R[0].places[4].cert, 'no history certificate: 0, left for the test');
ok(near(R[0].sure, 176.82) && near(R[0].open, 12.18), 'total 176.82 guaranteed, 12.18 still open');
ok(R[0].tips[0].id === 'tar' && R[0].tips[0].kind === 'none' && near(R[0].tips[0].gain, 11), 'best next step: a history certificate (+11)');
ok(R[0].tips[1].kind === 'raise' && near(R[0].tips[1].gain, 1.18), 'then: raise Qaraqalpaq to 65 (+1.18)');
ok(near(R[1].sure, 189) && R[1].tips.length === 0, 'five A-level certificates: the full 189');
ok(near(R[2].places[0].pts, 69.75), 'B1 English as 1st subject gives 75% of 93 = 69.75');
ok(R[2].places[0].lost && near(R[2].places[0].lost.pts, 93), 'an IELTS that expires before admission is not counted, and is flagged');
ok(R[2].tips.some(x => x.id === 'b1' && x.kind === 'renew'), '…the tip says: renew it');
ok(near(R[2].places[1].pts, 53.31) && R[2].est, 'level B without a score: counted from 55 (63 × 55 ÷ 65 = 53.31), marked as an estimate');
ok(R[3].places[0].nocert && R[3].places[0].pts === 0, 'law has no certificate exam: always on the test');
ok(near(R[3].places[1].pts, 47.25), 'IELTS 5.0 (B1) as 2nd subject: 75% of 63 = 47.25');
ok(near(R[3].places[3].pts, 0), 'SAT does not count as maths for DTM');
ok(R[4] === null, 'no field chosen: no calculation');
ok(DTM.share({ scope: 'national', type: NAT, level: 'C', result: '44' }).f === 0, 'below 46: no points');
ok(DTM.share({ scope: 'national', type: NAT, level: 'B+', result: '64,9' }).f > 0.99, 'a comma decimal (64,9) is read');
const alt = DTM.alternatives(S[1], [['bio', 'kim'], ['kim', 'bio'], ['ma', 'fiz']], ADM);
ok(alt.length === 2 && alt[0].a === 'kim' && near(alt[0].sure, 189) && near(alt[1].sure, 126), 'other fields: same certificates give 189 for chemistry+biology, 126 for maths+physics');
ok(DTM.admissionDate('2026-12-08') === '2027-07-01' && DTM.admissionDate('2027-03-01') === '2027-07-01' && DTM.admissionDate('2027-08-10') === '2028-07-01', 'admission date: next 1 July');
console.log(fails ? fails + ' FAILED' : 'ALL PASSED'); process.exit(fails ? 1 : 0);
