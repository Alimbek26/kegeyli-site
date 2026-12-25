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
// lessons over time
const P1 = { taken_on: '2026-12-26', courses: [{ n: 'IELTS', all: true }, { n: 'SAT Math', d: 44, t: 61 }, { n: 'Mock Tests (SAT Math)', d: 1, t: 2 }] }, P0 = { taken_on: '2026-12-19', courses: [{ n: 'IELTS', d: 79, t: 81 }, { n: 'SAT Math', d: 40, t: 61 }, { n: 'Mock Tests (SAT Math)', d: 1, t: 2 }] }, PM = { ...P1, taken_on: '2026-12-24' };
assert.equal(C.gained(P1, P0), 6); assert.equal(C.gained(P0, P1), 0); assert.deepEqual(C.change([P1, PM, P0]), { n: 6, from: '2026-12-19' }); assert.deepEqual(C.change([P1, PM]), { n: 0, from: '2026-12-24' }); assert.equal(C.change([P1]), null);
assert.equal(C.still([P1, PM, P0]), '2026-12-24'); assert.equal(C.still([P1, P0]), null); assert.equal(C.still([P1]), null);
assert.equal(C.share(C.course(P1, 'ielts')), 100); assert.equal(C.share(C.course(P1, 'math')), 72); assert.equal(C.course(P1, 'eng'), null); assert.equal(C.share(null), null);
assert.deepEqual(C.pace(P1, 'sat', '2027-01-16', '2026-12-26'), { left: 17, weeks: 3, per: 6 }); assert.equal(C.pace(P1, 'sat', '2026-12-01', '2026-12-26'), null); assert.equal(C.pace(P1, 'sat', null, '2026-12-26'), null); assert.equal(C.pace(P1, 'ielts', '2026-12-26', '2026-12-26').per, 0); assert.equal(C.pace({ courses: [] }, 'sat', '2027-01-16', '2026-12-26'), null);
assert.deepEqual(C.groupShare([P1, P0, null], 'math'), { n: 2, pct: 69 }); assert.deepEqual(C.groupShare([P1], 'eng'), { n: 0, pct: null });
// rating
const RC = [{ category: 'olymp', state: 'rejected', points: 4, items: [{ t: 'x', p: true }, { t: 'y', p: false }] }, { category: 'art', state: 'approved', points: '1.50', items: [{ t: 'z', d: '2030-01-01' }] }, { category: 'course', state: 'approved', points: null, items: [] }, { category: 'ielts', state: 'review', sent_on: '2026-10-14', items: [{ t: 'IELTS', d: '2026-12-01', p: true }] }, { category: 'sport', state: 'collect', items: [{ t: 'run', p: true }] }];
assert.equal(C.points(RC), 1.5); assert.equal(C.points([RC[0]]), null); assert.equal(C.RCATS.length, 10);
assert.deepEqual(C.rateTodo(RC, [{ kind: 'ielts', score: 7 }, { kind: 'sat', score: 1300 }], '2026-12-26').map(x => x.k + ':' + x.cat), ['fix:olymp', 'date:ielts', 'add:sat', 'send:sport', 'proof:olymp', 'wait:ielts']);
assert.deepEqual(C.rateTodo([], [{ kind: 'sat', score: 1300, mock: true }], '2026-12-26'), []);
// the student's own next steps
const ME1 = { me: { ielts_on: '2027-01-10', sat_on: '2027-05-01' }, tasks: [{ title: 'A' }, { title: 'B', due_on: '2026-12-20' }, { title: 'C', due_on: '2026-12-20', said_on: '2026-12-21' }, { title: 'D', done_on: '2026-12-01' }], meetings: [{ topic: 'M', status: 'planned', held_on: '2026-12-28', starts_at: '15:00:00' }, { topic: 'old', status: 'held', held_on: '2026-12-28' }], apps: [{ name: 'U', stage: 'preparing', deadline: '2027-01-05', checklist: [{ done: true }, {}] }, { name: 'V', stage: 'submitted', deadline: '2027-01-05' }], rating: [{ state: 'collect', items: [{ t: 'P' }, { t: 'Q', p: true }] }, { state: 'approved', items: [{ t: 'R' }] }] };
assert.deepEqual(C.mine(ME1, '2026-12-26').map(x => x.k + ':' + x.t + (x.n ?? '')), ['late:B', 'meet:M', 'app:U1', 'exam:IELTS', 'task:A', 'proof:P']);
console.log('ALL GOOD');
