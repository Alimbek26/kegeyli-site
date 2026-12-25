// node portal/tests/unit/milliy_core_test.js : reading the platform's dashboard text and the attention rules. Invented names.
const assert = require('assert'), C = require('../../milliy-core.js');
const TXT = `12\nAdvised students\nLessons Completion Overview\n#\nUser\nAccuracy\n1\n\nAlfa Betova\n\n#111111\n\n83.7%\n\n91.2%\n\n157\n\n2\nGámma Deltayev\n#222222\n67%\n76.6%\n82\nTask Progress\nAvg Completion\n16.67%\n12\nTask List\nAlfa Betova\n#111111\n0.0%\n100.0%\n2
Course Progress\nStudent name:\n\nAlfa Betova\n\nStudent ID:\n#111111\nLast online:\n27.10.2026 16:58:47\nIELTS\nOVERALL RESULT\n7.0+\nCOMPLETED\nAll\nSAT Math\nLEFT TO-DO\n17\nCOMPLETED\n44\nStudent name:\nGámma Deltayev\nStudent ID:\n#222222\nLast online:\n06.06.2026 12:31:25\nMock Tests (SAT Math)\nLEFT TO-DO\n2\nCOMPLETED\n0\nStudent name:\nNew Kid\nStudent ID:\n#3\nLast online:\n—`;
const r = C.readPlatform(TXT); assert.equal(r.length, 3);
assert.deepEqual(r[0], { name: 'Alfa Betova', last_on: '2026-10-27', tests: 157, accuracy: 83.7, avg_score: 91.2, courses: [{ n: 'IELTS', all: true, r: '7.0+' }, { n: 'SAT Math', d: 44, t: 61 }] });
assert.deepEqual(r[1].courses, [{ n: 'Mock Tests (SAT Math)', d: 0, t: 2 }]); assert.equal(r[1].tests, 82); assert.equal(r[2].last_on, null);
assert.deepEqual(C.readPlatform(TXT.replace(/\n#(\d+)\n+/g, '\t#$1\t').replace(/\n/g, '\r\n'))[0], r[0]);   // cells copied with tabs
assert.deepEqual(C.readPlatform('hello\n5'), []); assert.deepEqual(C.readPlatform(''), []); assert(!JSON.stringify(r).includes('111111'));   // the platform's number is never kept
assert.equal(C.key('  GÁMMA  Deltayev’ '), C.key('gamma deltayev'));
assert.equal(C.attendance(['came', 'late', 'absent', 'excused', null]), 67); assert.equal(C.attendance(['excused']), null);
const sc = [{ id: 1, kind: 'ielts', score: 6 }, { id: 2, kind: 'ielts', score: 6.5, on_date: '2026-09-01' }, { id: 3, kind: 'ielts', score: 8, on_date: '2026-10-01', mock: true }];
assert.equal(C.latest(sc, 'ielts').id, 2); assert.equal(C.latest(sc, 'sat'), null);
const H = { 1: [{ mark: 'absent', day: '2026-12-20' }, { mark: 'absent', day: '2026-12-10' }, { mark: 'came', day: '2026-12-01' }], 2: [{ mark: 'came', day: '2026-12-20' }], 3: [] }, P = { 2: { last_on: '2026-11-01' }, 1: { last_on: '2026-11-26' } };
const al = C.alerts({ students: [{ id: 1, status: 'active', sat_on: '2027-01-10' }, { id: 2, status: 'active' }, { id: 3, status: 'left' }], held: i => H[i], progress: i => P[i], tasks: [{ student_id: 2, due_on: '2026-12-25' }, { student_id: 1, due_on: '2026-12-26' }, { student_id: 1, due_on: '2026-01-01', done_on: '2026-01-01' }], today: '2026-12-26' });
assert.deepEqual(al, [{ k: 'missed2', ids: [1] }, { k: 'overdue', ids: [2] }, { k: 'offline', ids: [2] }, { k: 'exam', ids: [1] }]);
console.log('ALL GOOD');
