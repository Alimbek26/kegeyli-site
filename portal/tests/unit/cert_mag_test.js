// Illustrated certificates report: rules of cert-mag-core.js with invented data. Usage: node portal/tests/unit/cert_mag_test.js
const assert = require('assert'), M = require('../../cert-mag-core.js');
const NAT = 'Umumtaʼlim fanini bilish darajasi toʻgʻrisidagi milliy sertifikat', FOR = 'Chet tilini bilish darajasini aniqlash boʻyicha milliy sertifikat', SAT = 'Digital Scholastic Assessment Test (Digital SAT)';
const make = (perClass, certsEach) => {
  const classes = [{ id: 99, year_id: '2025/2026', name: '11-A', grade: 11, letter: 'A' }], students = [], certs = [];
  [8, 9, 10, 11].forEach(g => ['A', 'B'].forEach(l => classes.push({ id: classes.length, year_id: '2026/2027', name: `${g}-${l}`, grade: g, letter: l })));
  const sj = ['Matematika', 'Tarix', 'Fizika', 'Kimyo', 'Biologiya', 'Geografiya', 'Qoraqalpoq tili va adabiyoti', 'Ona tili va adabiyot (O‘zb)', 'Rus tili va adabiyoti (rus)'], lv = ['A+', 'A', 'B+', 'B', 'C+', 'C'], sc = [71, 66, 61, 56, 54.5, 47];
  classes.slice(1).forEach(c => { for (let i = 0; i < perClass; i++) {
    const id = 's' + students.length; students.push({ id, full_name: `Testov ${c.name} ${i}`, gender: i % 2 ? 'male' : 'female', current_class_id: c.id, status: 'studying' });
    for (let k = 0; k < certsEach; k++) { const q = (i + k) % 6; certs.push({ student_id: id, subject: sj[(i + k) % 9], scope: 'national', cert_type: NAT, level: lv[q], result: String(sc[q]), valid_from: `2026-${String(1 + (i + k) % 12).padStart(2, '0')}-10`, valid_to: '2029-01-01' }); }
  } });
  return { classes, students, certs, today: '2026-12-24' };
};
// endings of numbers read aloud in Karakalpak
assert.deepStrictEqual([1, 6, 7, 9, 10, 20, 98, 100].map(M.nI), ['1 i', '6 sı', '7 si', '9 ı', '10 ı', '20 sı', '98 i', '100 i']);
assert.deepStrictEqual([17, 98, 26].map(M.nIn), ['17 sinde', '98 inde', '26 sında']);
// nobody has a certificate -> no pages, no crash
assert.strictEqual(M.build(make(3, 0)).pages.length, 0);
// graduates count only in the total; a student of an old class is not a current student; HTML in a name is escaped
const d = make(2, 1);
d.students.push({ id: 'g', full_name: 'Pitkergen Test', gender: 'male', current_class_id: 99, status: 'graduated', left_on: '2026-06-01' }, { id: 'x', full_name: '<img src=x onerror=alert(1)>', gender: 'male', current_class_id: 8, status: 'studying' });
d.certs.push({ student_id: 'g', subject: 'Tarix', scope: 'national', cert_type: NAT, level: 'A+', result: '80' },
  { student_id: 'x', subject: 'Matematika', scope: 'international', cert_type: SAT, level: 'A+', result: '610', valid_from: '2026-03-14', valid_to: '2029-03-13' },
  { student_id: 'x', subject: 'Ingliz tili', scope: 'national', cert_type: FOR, level: 'B1', result: '45', valid_from: '2026-03-14', valid_to: '2028-03-13' });
let r = M.build(d), h = r.pages.join('');
assert.deepStrictEqual([r.stats.T, r.stats.N, r.stats.all, r.stats.top], [17, 18, 19, 16]);
assert(!h.includes('<img src=x') && h.includes('&lt;img src=x'));
assert(!h.includes('Pitkergen Test'), 'graduates are never named');
assert(h.includes('610 M') && r.checks.part.length === 1, 'a Maths-only SAT is marked, not shown as a total');
assert(!/undefined|NaN|null/.test(h));
// a school with many more certificates still builds
r = M.build(make(26, 5)); h = r.pages.join('');
assert(r.pages.length > 21 && !/undefined|NaN/.test(h));
// public version: the input made from cert_matrix(); no next steps, no ranking of everybody, former students only as a number
const mx = { s: [['Testov Aziz', '11-A', null, null, null], ['Testova Dana', '10-B', null, null, null]], c: [[0, 'Tarix', 'national', NAT, 'C+', '54.2', '2029-01-01', '2026-12-01'], [1, 'Matematika', 'national', NAT, 'A', '66', '2029-01-01', '2026-12-01']], h: [['Fizika', 'national', NAT, 'B', '2025-05-01']] };
const pb = M.build({ ...M.fromMatrix(mx), today: '2026-12-24', pub: true }); h = pb.pages.join('');
assert.deepStrictEqual([pb.stats.T, pb.stats.N, pb.stats.all], [2, 2, 3]);
assert(!/KELESI QÁDEMLER|pánler boyınsha<\/div>|TOLÍQ DIZIM: PÁNLER/.test(h) && h.includes('TOLÍQ DIZIM: KLASSLAR') && !/undefined|NaN/.test(h));
// QR codes (public version only): one for each student who has a page, with exactly the address of that page
const U = 'https://kegeyliqm.uz/classes/11-a/testov-aziz/', qp = { pages: { 'Testov Aziz|11-A': U }, qr: require('../../qr.js') };
const qh = M.build({ ...M.fromMatrix(mx), today: '2026-12-24', pub: true, ...qp }).pages.join('');
assert.deepStrictEqual([(qh.match(/<a href="https:\/\/kegeyliqm\.uz\/classes\//g) || []).length, (qh.match(/class="qr">/g) || []).length], [1, 2 + (qh.match(/<th class="qr">/g) || []).length]);
assert(qh.includes(`<a href="${U}"><svg`) && !h.includes('class="qr"') && !M.build({ ...M.fromMatrix(mx), today: '2026-12-24', ...qp }).pages.join('').includes('class="qr"'));
console.log('cert_mag: all passed');
