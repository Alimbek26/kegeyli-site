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
ok(near(R[0].places[2].pts, 11), 'Qaraqalpaq B+ 58 as compulsory gives the full 11 (any valid certificate counts in full)');
ok(near(R[0].places[3].pts, 11), 'the same maths certificate also fills compulsory maths (11)');
ok(R[0].places[4].pts === 0 && !R[0].places[4].cert, 'no history certificate: 0, left for the test');
ok(near(R[0].sure, 178) && near(R[0].open, 11), 'total 178 guaranteed, 11 still open');
ok(R[0].tips[0].id === 'tar' && R[0].tips[0].kind === 'none' && near(R[0].tips[0].gain, 11), 'best next step: a history certificate (+11)');
ok(R[0].tips.length === 1, 'no "raise" tip for a compulsory certificate: it is already full');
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
// target: Testov Aziz has 176.82; history (11) is the only place left for the test
const T0 = DTM.toTarget(R[0], 180);
ok(!T0.reached && near(T0.need, 2) && T0.n === 2 && T0.answers[0].id === 'tar' && T0.pct === 19, 'target 180: 2 more = 2 correct history answers (19% of the history part)');
ok(DTM.toTarget(R[0], 170).reached, 'target 170: already reached');
ok(DTM.toTarget(R[2], 189).impossible, 'target 189: impossible on the test alone (a B1 English as 1st subject keeps its 75%)');
ok(near(R[0].test, 11) && near(R[3].test, 93 + 11 + 11 + 11), 'points left for the test: only places with no certificate points');
// fewest answers go to the 1st subject first: law 3.1 a question
const T3 = DTM.toTarget(R[3], R[3].sure + 10);
ok(T3.answers[0].id === 'b1' && T3.n === 4, '10 more points: 4 correct answers in the 1st subject (3.1 each)');
// what if
const W = DTM.whatIf(S[0], ADM, null, { col: 'tar', level: 'C', result: 47 });
ok(near(W.sure, 189), 'what if: even a history C (47) as compulsory adds the full 11 → 189');
const W2 = DTM.whatIf(S[0], ADM, { block1: 'ma', block2: 'fiz', native: 'kaa' }, { col: 'fiz', level: 'A', result: 66 });
ok(near(W2.sure, 93 + 63 + 11 + 11), 'what if: another field (maths + physics) and a physics A certificate');
ok(S[0].certs.tar === undefined, 'what if never changes the real student');
const G = DTM.gains(R.filter(Boolean).map(r => ({ r })));
ok(G[0].col === 'en' && near(G[0].pts, 39) && G[1].col === 'tar' && G[1].n === 3, 'school view: English adds the most (renew 23.25 + B1→B2 15.75 = 39), then history (3 students × 11)');
ok(near(DTM.whatIf(S[3], ADM, null, DTM.parseWhat('en', '6.5')).places[1].pts, 63), 'what if: typing 6.5 for English means IELTS 6.5 (B2: full 63)');
ok(DTM.parseWhat('tar', 'b+').level === 'B+' && DTM.parseWhat('en', 'b1').lang && DTM.parseWhat('ma', 'abc') === null && DTM.parseWhat('ma', '64,5').result === 64.5, 'what if: reads 62, B+, B1, 64,5 and ignores nonsense');
const G2 = DTM.gains([{ r: DTM.calc(CERT.build({ s: [['Sınaq', '11-A', 'tar', 'en', 'kaa', 'z']], c: [[0, 'Tarix', 'national', NAT, 'C', '49.5', FAR]], t: [] }, '2026-12-08')[0], ADM) }]);
ok(G2.find(g => g.col === 'tar').n === 1 && near(G2.find(g => g.col === 'tar').pts, 22.17), 'school view: history C as 1st subject still has 22.17 to gain; as compulsory it is already full');
// forecast from mock tests: Testov Aziz, history mocks 78% -> full 11; Qaraqalpaq mocks 50% -> lower than the 58 certificate: ignored
const F = DTM.forecast(R[0], { tar: 50, kaa: 30, ma: 40 });
ok(near(F.extra, 11) && near(F.total, 189) && F.lines.length === 1 && F.lines[0].col === 'tar', 'forecast: compulsory history mocks 50% (C level) would add the full 11; weaker mocks never lower a certificate');
const F2 = DTM.forecast(R[3], { en: 60 });
ok(near(F2.lines[0].to, 58.15) && near(F2.extra, 58.15 - 47.25), 'forecast: English mocks 60% read like a score of 60 (60 ÷ 65 × 63 = 58.15), above the B1 75%');
ok(DTM.forecast(R[1], { tar: 90 }).extra === 0, 'forecast: a full place stays as it is');
const C1 = DTM.calc(CERT.build({ s: [['Sınaq', '11-A', 'bio', 'kim', 'kaa', 'z']], c: [[0, 'Matematika', 'national', NAT, 'C', '46', FAR], [0, 'Tarix', 'national', NAT, 'C+', '', FAR], [0, 'Qoraqalpoq tili', 'national', NAT, 'C', '44', FAR]], t: [] }, '2026-12-08')[0], ADM);
ok(near(C1.places[3].pts, 11) && near(C1.places[4].pts, 11) && C1.places[2].pts === 0, 'compulsory: C 46 and C+ (no score) give the full 11; a score below 46 is no certificate (0)');
console.log(fails ? fails + ' FAILED' : 'ALL PASSED'); process.exit(fails ? 1 : 0);
