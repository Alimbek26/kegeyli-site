// node portal/tests/unit/grades_new_test.js — "New grades" dashboard card logic (portal/dash-grades.js NGR)
const assert = require('assert');
const NGR = require('../../dash-grades.js');
const lessons = { 1: { date: '2026-12-14', subject: 'Matematika', max: 10 }, 2: { date: '2026-12-16', subject: 'Fizika', max: 10 },
  3: { date: '2026-12-17', subject: 'Ximiya', max: 50 }, 4: { date: '2026-12-17', subject: 'Tariyx', max: 10 } };
const marks = [{ lesson_id: 1, grade: '8' }, { lesson_id: 2, grade: '5' }, { lesson_id: 3, grade: '45' }, { lesson_id: 4, grade: 'NB' }, { lesson_id: 99, grade: '9' }];
const items = NGR.list(marks, lessons);
assert.deepStrictEqual(items.map(x => x.lesson), [3, 2, 1], 'number grades only, known lessons only, newest first');
assert.strictEqual(items[0].ten, 9, '45 of 50 = 9 on the 10 scale');
assert.strictEqual(NGR.band(9), 'hi'); assert.strictEqual(NGR.band(6), 'mid'); assert.strictEqual(NGR.band(5), 'lo');

// first visit: nothing is "new", everything is remembered
let r = NGR.diff(null, items, '2026-12-17');
assert.ok(r.first); assert.strictEqual(r.fresh.length, 0); assert.strictEqual(r.save.seen.length, 3);
// next day, one new grade arrives
const more = NGR.list(marks.concat([{ lesson_id: 5, grade: '10' }]), Object.assign({ 5: { date: '2026-12-18', subject: 'Biologiya', max: 10 } }, lessons));
r = NGR.diff(r.save, more, '2026-12-18');
assert.ok(!r.first); assert.deepStrictEqual(r.fresh.map(x => x.lesson), [5]);
// reload the same day: still shown
r = NGR.diff(r.save, more, '2026-12-18');
assert.deepStrictEqual(r.fresh.map(x => x.lesson), [5], 'stays new for the rest of the day');
// the day after: gone
r = NGR.diff(r.save, more, '2026-12-19');
assert.strictEqual(r.fresh.length, 0);
// a changed grade counts as new
const changed = NGR.list([{ lesson_id: 2, grade: '7' }], lessons);
r = NGR.diff({ seen: ['2:5'], fresh: [], day: '2026-12-19' }, changed, '2026-12-19');
assert.deepStrictEqual(r.fresh.map(x => x.grade), [7]);
// decimal comma
assert.strictEqual(NGR.list([{ lesson_id: 1, grade: '7,5' }], lessons)[0].grade, 7.5);
console.log('grades_new_test: all good');
