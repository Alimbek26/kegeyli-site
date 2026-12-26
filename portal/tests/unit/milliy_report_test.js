// The Uzbek report of Milliy dástúr (portal/milliy-report-core.js), invented people only. node portal/tests/unit/milliy_report_test.js
const assert = require('assert'), R = require('../../milliy-report-core.js');
assert.deepEqual([R.range('2028-02').to, R.range('2026-12').name, R.range('2026/2027').from, R.range('2026/2027').to, R.range('2026').to], ['2028-02-29', '2026-yil dekabr oyi', '2026-09-01', '2027-08-31', '2026-12-31']);
assert.deepEqual(R.periods('2026-11-03', '2027-01-10'), { month: ['2027-01', '2026-12', '2026-11'], school: ['2026/2027'], year: ['2027', '2026'] }); assert.deepEqual(R.periods('2026-08-30', '2026-09-01').school, ['2026/2027', '2025/2026']);
const S = (id, n, status = 'active') => ({ id, full_name: n, status, grade: 11 });
const d = { students: [S(2, 'Gamma Deltaev'), S(1, 'Alfa Betova'), S(3, 'Zeta Etaev', 'left'), S(4, 'Old One', 'left')], me: 'Test Counsellor',
  scores: [{ id: 1, student_id: 1, kind: 'ielts', score: '6.5', on_date: '2026-11-20' }, { id: 2, student_id: 1, kind: 'ielts', score: '8.0', on_date: '2027-01-05' }, { id: 3, student_id: 2, kind: 'ielts', score: 9, mock: true }],
  meets: [{ id: 1, held_on: '2026-12-03', form: 'group', status: 'held', topic: 'Essay' }, { id: 2, held_on: '2026-12-10', form: 'one', status: 'cancelled', topic: 'No' }, { id: 3, held_on: '2027-01-02', form: 'one', status: 'held', topic: 'Later' }],
  att: [{ meeting_id: 1, student_id: 1, mark: 'came' }, { meeting_id: 1, student_id: 2, mark: 'absent' }, { meeting_id: 1, student_id: 3, mark: 'excused' }, { meeting_id: 2, student_id: 1, mark: 'came' }],
  tasks: [{ batch: 'a', student_id: 1, title: 'T1', due_on: '2026-12-10', done_on: '2026-12-09', created_at: '2026-12-01T05:00:00Z' }, { batch: 'a', student_id: 2, title: 'T1', due_on: '2026-12-10', done_on: '2027-01-03', created_at: '2026-12-01T05:00:00Z' }, { batch: 'b', student_id: 1, title: 'T2', created_at: '2026-12-31T20:00:00Z' }, { batch: 'c', student_id: 1, title: 'T0', done_on: '2026-11-30', created_at: '2026-11-01T05:00:00Z' }],
  prog: [{ student_id: 1, taken_on: '2026-12-20', courses: [{ n: 'IELTS', d: 1, t: 2 }] }, { student_id: 1, taken_on: '2027-01-08', courses: [{ n: 'IELTS', all: true }] }],
  apps: [{ student_id: 1, university_id: 7, stage: 'submitted', submitted_on: '2026-12-15', deadline: '2027-01-01' }, { student_id: 4, university_id: 7, stage: 'offer' }], unis: { 7: { name: 'Alfa Tech' } }, rating: [{ student_id: 1, category: 'art', state: 'approved', points: '1.50' }] };
const N = R.numbers(d, '2026-12', '2027-01-10');
assert.deepEqual(N.people.map(s => s.id), [1, 2, 3]); assert.equal(N.held.length, 1); assert.equal(N.share, 50);   // excused does not count, a student who left still counts in a month he came
assert.deepEqual([N.tk.length, N.doneN, N.lateN], [2, 1, 1]);   // 31 Dec 20:00 UTC is already 1 January in Tashkent; done in January = late in December
assert.equal(N.st[0].ielts, 6.5); assert.equal(N.st[1].ielts, null); assert.equal(N.sent, 1); assert.equal(N.apps.length, 1);
const flat = (p, t, x = {}) => JSON.stringify(R.build({ ...d, ...x }, p, t)), A = flat('2026-12', '2027-01-10');
assert(A.includes('50% / — / —') && A.includes('Alfa Tech') && A.includes('Topshirildi') && A.includes('10.01.2027 kuniga') && !A.includes('Later') && !A.includes('holatiga') && !A.includes('Muammolar') && !/undefined|null|NaN/.test(A), A);
assert(flat('2026/2027', '2027-01-10').includes('(10.01.2027 holatiga)')); const Q = flat('2026-12', '2026-12-26', { notes: { problems: 'P1', plans: 'P2' } }); assert(Q.includes('Muammolar va takliflar') && Q.includes('Keyingi oy rejasi') && !Q.includes('Bajarilgan ishlar'));
const E = flat('2027-02', '2027-02-01', { students: [], att: [], tasks: [], meets: [], apps: null, rating: null, prog: [] }); assert(E.includes('uchrashuv qayd etilmagan') && E.includes('o‘quvchi yo‘q') && !E.includes('reytingi') && !/undefined|null|NaN/.test(E));
R.build(d, '2026-12', '2026-12-26').filter(b => b.t).forEach(b => { assert.equal(b.t.w.reduce((x, y) => x + y, 0) === 100 && b.t.w.length === b.t.head.length && b.t.a.length === b.t.head.length && b.t.rows.every(r => r.length === b.t.head.length), true); });
console.log('ALL GOOD');
