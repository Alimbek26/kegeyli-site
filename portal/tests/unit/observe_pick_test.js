// Observation plan: choosing a real lesson (portal/observe-pick.js, OPK). Usage: node portal/tests/unit/observe_pick_test.js
// Invented teachers and a tiny invented timetable (public repository). The last part also runs the real timetable
// (portal/data/timetable.json) to make sure every visit lands on a lesson that exists.
const OPK = require('../../observe-pick.js');
const fs = require('fs'), path = require('path');
let fails = 0;
const ok = (c, label) => { console.log((c ? 'PASS ' : 'FAIL ') + label); if (!c) fails++; };
const TT = {
  teachers: { 'Testova A': ['testova-aygul'], 'Sinaqov B': ['sinaqov-berdaq'], 'Misalova C': ['misalova-clara'] },
  classes: {
    '9-A': { mon: { 1: [['Kelajak soati', 'Testova A']], 2: [['Matematika', 'Testova A']], 3: [['Fizika', 'Sinaqov B']] },
             wed: { 2: [['Matematika', 'Testova A']], 4: [['Fizika', 'Sinaqov B']] }, fri: { 1: [['Inglis til', 'Misalova C']] } },
    '9-B': { mon: { 2: [['Fizika', 'Sinaqov B']] }, tue: { 5: [['Matematika', 'Testova A']] }, thu: { 1: [['Fizika', 'Sinaqov B']] } }
  },
  cal: { terms: [['2', '2026-11-10', '2026-12-27'], ['3', '2027-01-11', '2027-03-19']],
         breaks: [['winter', '2026-12-28', '2027-01-10', ['Qısqı kanikul', 'Winter holiday', 'Qishki ta’til', 'Зимние каникулы']]],
         off: [['2026-12-08', ['Konstituciya kúni', 'Constitution Day', 'Konstitutsiya kuni', 'День Конституции']]] }
};
const ix = OPK.index(TT, n => TT.teachers[n]?.[0] || null);

// 2026-12-14 is a Monday
ok(ix['testova-aygul'].length === 4 && ix['sinaqov-berdaq'].length === 4, 'index: every lesson of a teacher is found');
ok(OPK.dayOff(TT, '2026-12-14') === null && OPK.dayOff(TT, '2026-12-12') === 'weekend' && OPK.dayOff(TT, '2026-12-08') === 'off'
  && OPK.dayOff(TT, '2026-12-29') === 'break' && OPK.dayOff(TT, '2026-12-19') === 'weekend', 'dayOff: school day, weekend, day off, holiday');
ok(OPK.offName(TT, '2026-12-30', 1) === 'Winter holiday' && OPK.offName(TT, '2026-12-08', 0) === 'Konstituciya kúni', 'offName: the holiday is named');
ok(OPK.pick(ix, TT, 'testova-aygul', '2026-12-14', new Set()).no === 2, 'pick: a subject lesson is chosen before the class hour');
ok(OPK.pick(ix, TT, 'testova-aygul', '2026-12-14', new Set(['2026-12-14|2'])).no === 1, 'pick: the class hour when the observer is busy at the other lesson');
ok(OPK.pick(ix, TT, 'testova-aygul', '2026-12-17', new Set()) === null, 'pick: nothing on a day the teacher has no lesson');
ok(OPK.subjectOf(ix, TT, 'sinaqov-berdaq', '2026-12-14', 2, '9-B') === 'Fizika', 'subjectOf: subject of a planned lesson');

// arrange: keep a good day, move a missed one, a holiday one, one on a day without that teacher's lesson
const r = OPK.arrange(ix, TT, [
  { key: 'a', slug: 'testova-aygul', date: '2026-12-16' },      // Wed: has a lesson -> stays
  { key: 'b', slug: 'sinaqov-berdaq', date: '2026-12-10' },     // missed
  { key: 'c', slug: 'misalova-clara', date: '2026-12-29' },     // winter holiday
  { key: 'd', slug: 'sinaqov-berdaq', date: '2026-12-18' },     // Fri: no lesson of this teacher
  { key: 'e', slug: 'nobody-here', date: '2026-12-17' }         // not in the timetable: day kept, no lesson
], { today: '2026-12-15', per: 1 });
const by = Object.fromEntries(r.out.map(x => [x.key, x]));
ok(by.a.date === '2026-12-16' && by.a.no === 2 && by.a.cls === '9-A' && !by.a.moved, 'arrange: a visit on a day with a lesson stays and gets the lesson');
ok(by.b.moved && by.b.why === 'missed' && by.b.date > '2026-12-15' && by.b.no, 'arrange: a missed visit gets a new day and lesson');
ok(by.c.moved && by.c.why === 'off' && by.c.date === '2026-12-18' && by.c.no === 1, 'arrange: a holiday visit moves to a school day with that lesson');
ok(by.d.moved && by.d.why === 'noday' && OPK.wdOf(by.d.date) !== 5, 'arrange: a visit on a day without the lesson moves');
ok(by.e.date === '2026-12-17' && by.e.no === null && by.e.why === 'none', 'arrange: a teacher outside the timetable keeps the day, no lesson');
ok(r.left.length === 0, 'arrange: nobody is left over');
const perDay = {}; r.out.filter(x => x.moved).forEach(x => { perDay[x.date] = (perDay[x.date] || 0) + 1; });
ok(Object.values(perDay).every(n => n <= 1), 'arrange: moved visits respect the per-day limit');
ok(r.out.every(x => !OPK.dayOff(TT, x.date)), 'arrange: nothing on a weekend or holiday');
const times = r.out.filter(x => x.no).map(x => x.date + '|' + x.no);
ok(new Set(times).size === times.length, 'arrange: the observer is never in two lessons at once');

// two teachers, same lesson, same day: the second one gets another lesson or day
const c2 = OPK.arrange(ix, TT, [{ key: 1, slug: 'testova-aygul', date: '2026-12-21' }, { key: 2, slug: 'sinaqov-berdaq', date: '2026-12-21' }], { today: '2026-12-15', per: 2 });
ok(c2.out.length === 2 && c2.out[0].date + c2.out[0].no !== c2.out[1].date + c2.out[1].no, 'arrange: two visits on one day are at different lessons');
// busy: the observer's other visits are respected; until: the month ends
const c3 = OPK.arrange(ix, TT, [{ key: 1, slug: 'misalova-clara' }], { today: '2026-12-15', per: 2, busy: new Set(['2026-12-18|1']), until: '2026-12-31' });
ok(c3.out.length === 1 && c3.out[0].date === '2026-12-25', 'arrange: a new visit skips a lesson the observer is busy at');
const c4 = OPK.arrange(ix, TT, [{ key: 1, slug: 'misalova-clara' }], { today: '2026-12-25', per: 2, until: '2026-12-31' });
ok(c4.out.length === 0 && c4.left.length === 1, 'arrange: no school day left in the month -> left over');
const c5 = OPK.arrange(ix, TT, [{ key: 1, slug: 'misalova-clara' }], { today: '2026-12-25', per: 2 });
ok(c5.out[0].date === '2027-01-15', 'arrange: the winter holiday is jumped over');
const c6 = OPK.arrange(ix, TT, [{ key: 1, slug: 'testova-aygul' }], { today: '2026-12-15', wds: new Set([2]) });
ok(c6.out[0].date === '2026-12-22' && c6.out[0].no === 5 && c6.out[0].cls === '9-B', 'arrange: only the chosen weekdays are used');

// a missed visit of a teacher who is not in the timetable still gets a new school day (no lesson)
const c7 = OPK.arrange(ix, TT, [{ key: 1, slug: 'nobody-here', date: '2026-12-10' }], { today: '2026-12-15' });
ok(c7.left.length === 0 && c7.out[0].date === '2026-12-16' && c7.out[0].no === null && c7.out[0].moved, 'arrange: missed visit of a teacher outside the timetable moves to the next school day');
// today: lessons that have begun are not offered; when none is left the visit moves
const c8 = OPK.arrange(ix, TT, [{ key: 1, slug: 'sinaqov-berdaq', date: '2026-12-16' }], { today: '2026-12-16', nowNo: 3 });
ok(c8.out[0].date === '2026-12-16' && c8.out[0].no === 4, 'arrange: today, a lesson that has not begun is chosen');
const c9 = OPK.arrange(ix, TT, [{ key: 1, slug: 'testova-aygul', date: '2026-12-16' }], { today: '2026-12-16', nowNo: 3 });
ok(c9.out[0].moved && c9.out[0].date > '2026-12-16' && c9.out[0].why === 'missed', 'arrange: today, when the lessons are over the visit moves');

// the real timetable: all its teachers, two a day, from a Tuesday in term
const real = JSON.parse(fs.readFileSync(path.join(__dirname, '..', '..', 'data', 'timetable.json'), 'utf8'));
const rix = OPK.index(real, n => real.teachers[n]?.[0] || null);
const slugs = Object.keys(rix);
const term = real.cal.terms.find(([, a, b]) => b >= '2026-12-15') || real.cal.terms[real.cal.terms.length - 1];
const start = term[1] > '2026-12-15' ? term[1] : '2026-12-15';
const rr = OPK.arrange(rix, real, slugs.map(s => ({ key: s, slug: s })), { today: start, per: 2 });
ok(slugs.length > 20 && rr.left.length === 0 && rr.out.length === slugs.length, `real timetable: all ${slugs.length} teachers get a visit`);
ok(rr.out.every(x => x.no && rix[x.slug].some(s => s.wd === OPK.wdOf(x.date) && s.no === x.no && s.cls === x.cls)), 'real timetable: every visit is a lesson that exists');
ok(rr.out.every(x => !OPK.dayOff(real, x.date)), 'real timetable: no visit on a holiday or weekend');
const rt = rr.out.map(x => x.date + '|' + x.no);
ok(new Set(rt).size === rt.length, 'real timetable: no two visits at the same time');

console.log(fails ? `\n${fails} FAILED` : '\nAll passed');
process.exit(fails ? 1 : 0);
