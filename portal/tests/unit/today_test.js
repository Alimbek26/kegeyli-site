// Dashboard card "Today's lessons" logic (portal/dash-today.js, TODAY). Usage: node portal/tests/unit/today_test.js
// Invented teachers and a tiny invented timetable (public repository).
const TODAY = require('../../dash-today.js');
let fails = 0;
const ok = (c, label) => { console.log((c ? 'PASS ' : 'FAIL ') + label); if (!c) fails++; };
const D = {
  bells: [['9:00', '9:45'], ['9:50', '10:35'], ['10:40', '11:25']],
  subj: { Matematika: ['Matematika', 'Mathematics', 'Matematika', 'Математика', '#000'] },
  teachers: { 'Testova A': ['testova-aygul', ['A', 'A', 'A', 'A']] },
  classes: {
    '9-A': { wed: { 1: [['Matematika', 'Testova A']], 2: [['Fizika', 'Sinaqov B']], 3: [['Inglis til', 'Misalova C'], ['Inglis til', 'Úlgiev D']] },
             thu: { 1: [['Biologiya', 'Sinaqov B']] } },
    '9-B': { wed: { 2: [['Matematika', 'Testova A']] } }
  },
  cal: { terms: [['2', '2026-11-10', '2026-12-27'], ['3', '2027-01-11', '2027-03-19']],
         breaks: [['winter', '2026-12-28', '2027-01-10', ['Qısqı kanikul', 'Winter holiday', 'Qishki ta’til', 'Зимние каникулы']]],
         off: [['2026-12-08', ['Konstituciya kúni', 'Constitution Day', 'Konstitutsiya kuni', 'День Конституции']]] }
};
const at = (day, hm) => { const [y, m, d] = day.split('-').map(Number), [h, mi] = hm.split(':').map(Number); return new Date(y, m - 1, d, h, mi); };
const cls = (day, ch) => TODAY.classDay(D, '9-A', day, ch || []);

// calendar
ok(TODAY.dayInfo(D, '2026-12-09').school, 'a Wednesday in term is a school day');
ok(TODAY.dayInfo(D, '2026-12-08').why === 'off', 'a public holiday is a day off');
ok(TODAY.dayInfo(D, '2026-12-12').why === 'weekend', 'Saturday is a weekend');
ok(TODAY.dayInfo(D, '2026-12-30').why === 'break', 'winter holiday is a break');
ok(TODAY.nextSchoolDay(D, '2026-12-25') === '2027-01-11', 'after the last Friday of term, the next school day is after the holiday');
ok(TODAY.nextSchoolDay(D, '2026-12-11') === '2026-12-14', 'after Friday comes Monday');

// lessons and their state
let r = TODAY.pick(D, (d) => cls(d), at('2026-12-09', '08:30'));
ok(r.when === 'today' && r.lessons[0].state === 'next' && r.lessons[0].inMin === 30, 'before school: lesson 1 is next, in 30 min');
r = TODAY.pick(D, (d) => cls(d), at('2026-12-09', '10:00'));
ok(r.lessons[0].state === 'done' && r.lessons[1].state === 'now' && r.lessons[1].left === 35, 'during lesson 2: 1 done, 2 now with 35 min left');
ok(r.lessons[2].state === 'later', 'during a lesson nothing is marked "next"');
r = TODAY.pick(D, (d) => cls(d), at('2026-12-09', '9:47'));
ok(r.lessons[1].state === 'next' && r.lessons[1].inMin === 3, 'in the break: the next lesson starts in 3 min');
r = TODAY.pick(D, (d) => cls(d), at('2026-12-09', '12:00'));
ok(r.when === 'next' && r.day === '2026-12-10' && r.lessons.length === 1, 'after the last lesson: tomorrow is shown');
r = TODAY.pick(D, (d) => cls(d), at('2026-12-26', '10:00'));
ok(r.when === 'next' && r.day === '2027-01-11' && r.info.why === 'weekend', 'Saturday before the holiday: first day after it');
ok(cls('2026-12-09')[2].items.length === 2, 'a split lesson keeps both groups');

// changes for one day
const CH = [
  { d: '2026-12-09', k: 'sub', c: '9-A', p: 1, t: 'Sinaqov B', o: 'Testova A' },
  { d: '2026-12-09', k: 'cancel', c: '9-A', p: 2, n: 'trip' },
  { d: '2026-12-09', k: 'sub', c: '9-A', p: 3, t: 'Sinaqov B', o: 'Úlgiev D' },
  { d: '2026-12-09', k: 'add', c: '9-A', p: 4, s: 'Matematika', t: 'Testova A' },
  { d: '2026-12-10', k: 'move', c: '9-A', p: 1, q: 3 },
  { d: '2026-12-09', k: 'away', t: 'Misalova C' }
];
let L = cls('2026-12-09', CH);
ok(L[0].items[0].t === 'Sinaqov B' && L[0].items[0].sub && L[0].items[0].was === 'Testova A', 'substitute replaces the teacher');
ok(L[1].cancel && L[1].note === 'trip', 'cancelled lesson is marked with its note');
ok(L[2].items[0].t === 'Misalova C' && L[2].items[0].away && L[2].items[1].t === 'Sinaqov B', 'split lesson: only the named group gets the substitute; away teacher marked');
ok(L[3] && L[3].add && L[3].p === 4, 'extra lesson appears');
const L2 = cls('2026-12-10', CH);
ok(L2.length === 1 && L2[0].p === 3 && L2[0].moved === 1, 'moved lesson goes to its new place');
ok(cls('2026-12-16', CH)[0].items[0].t === 'Testova A', 'a change applies only on its own date');

// a teacher's day
const td = TODAY.teacherDay(D, 'Testova A', '2026-12-09', []);
ok(td.length === 2 && td[0].items[0].cls === '9-A' && td[1].items[0].cls === '9-B', 'teacher: own lessons across classes');
const td2 = TODAY.teacherDay(D, 'Testova A', '2026-12-09', CH);
ok(td2[0].items[0].given === 'Sinaqov B' && td2.some(x => x.p === 4 && x.items[0].add), 'teacher: given-away lesson and extra lesson shown');
const tdS = TODAY.teacherDay(D, 'Sinaqov B', '2026-12-09', CH);
ok(tdS.some(x => x.p === 1 && x.items[0].sub) && !tdS.some(x => x.p === 2), 'substitute teacher sees the lesson; cancelled lesson hidden');
r = TODAY.pick(D, (d) => cls(d, CH), at('2026-12-09', '9:46'));
ok(!r.lessons.some(x => x.state === 'next' && x.cancel), 'a cancelled lesson is never "next"');

console.log(fails ? fails + ' FAILED' : 'all passed');
process.exit(fails ? 1 : 0);
