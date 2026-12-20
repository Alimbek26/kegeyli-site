// Dashboard welcome band (portal/dash-welcome.js, WST): term + week, the bell right now, weather words.
const assert = require('assert');
const WST = require('../../dash-welcome.js');
const cal = { terms: [['2', '2026-11-10', '2026-12-20'], ['3', '2027-01-18', '2027-03-19']],
  breaks: [['winter', '2026-12-21', '2027-01-17', ['Q', 'Winter holiday', 'Q', 'З']], ['summer', '2027-05-26', '2027-08-31', ['J', 'Summer', 'Y', 'Л']]],
  off: [['2026-12-08', ['K', 'Constitution Day', 'K', 'К']]] };
let r = WST.term(cal, '2026-11-10'); assert.deepStrictEqual([r.kind, r.n, r.week], ['term', '2', 1]);
r = WST.term(cal, '2026-11-16'); assert.strictEqual(r.week, 2);                 // next Monday = week 2
r = WST.term(cal, '2026-12-20'); assert.strictEqual(r.week, 6);
r = WST.term(cal, '2026-12-08'); assert.deepStrictEqual([r.kind, r.week], ['off', 5]);
r = WST.term(cal, '2026-12-25'); assert.deepStrictEqual([r.kind, r.until], ['break', '2027-01-17']);
r = WST.term(cal, '2027-06-10'); assert.strictEqual(r.kind, 'summer');
r = WST.term(cal, '2027-04-10'); assert.strictEqual(r.kind, 'summer');         // outside every term and break
const bells = [['9:00', '9:45'], ['9:50', '10:35'], ['10:40', '11:25']];
const m = (hm) => WST.mins(hm);
assert.deepStrictEqual(WST.bell(bells, m('8:30')), { kind: 'before', at: '9:00', inMin: 30 });
r = WST.bell(bells, m('9:15')); assert.deepStrictEqual([r.kind, r.n, r.end, r.left, r.pct], ['lesson', 1, '9:45', 30, 33]);
assert.deepStrictEqual(WST.bell(bells, m('9:47')), { kind: 'break', next: 2, at: '9:50', inMin: 3 });
assert.strictEqual(WST.bell(bells, m('11:25')).kind, 'over');
assert.strictEqual(WST.bell([], 600), null);
assert.strictEqual(WST.wx(0, false).ic, 'sun'); assert.strictEqual(WST.wx(0, true).ic, 'moon');
assert.strictEqual(WST.wx(73).k, 'snow'); assert.strictEqual(WST.wx(61).k, 'rain'); assert.strictEqual(WST.wx(96).k, 'storm'); assert.strictEqual(WST.wx(45).k, 'fog');
console.log('welcome band OK');
