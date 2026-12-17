// Ready drafts of orders (portal/orders-kinds.js): every kind is complete, fits the limits of sql/105 and has its labels. node portal/tests/unit/orders_kinds_test.js
const fs = require('fs'), path = require('path'), R = path.join(__dirname, '../../..'), K = require('../../orders-kinds.js');
const rd = (f) => fs.readFileSync(path.join(R, f), 'utf8'), i18n = rd('portal/orders-i18n.js'), sql = rd('portal/sql/105-orders-kinds.sql'), sq2 = rd('portal/sql/106-orders-more-kinds.sql'), pub = rd('_src/orderverify.py');
let bad = 0; const ok = (c, m) => { if (!c) { bad++; console.log('FAIL ' + m); } };
const c = K.ctx({ classes: [{ name: '7-A', head: 'Mısalov Arslan' }], deputies: [{ name: 'Orınbasarov Nur', job: 'Direktordıń oqıw isleri boyınsha orınbasarı' }], staff: [{ name: 'Esapshıeva Ay', job: 'Buxgalter' }] }, '2026-jıl 17-dekabrden', '2026-12-17');
ok(c.year === '2026/2027' && K.ctx({}, '', '2027-02-01').year === '2026/2027', 'school year');
for (const k of Object.keys(K.LIST)) {
  const d = K.draft(k, c), s = JSON.stringify(d);
  ok(d.title.length >= 5 && d.title.length <= 200 && d.points.length && d.points.every(p => p.length < 2000) && d.intro.length < 2000, k + ' texts');
  ok(d.head.length === d.widths.length && (!d.head.length || d.widths.reduce((a, b) => a + b, 0) === 100) && d.rows.every(r => r.length === d.head.length) && d.ack.every(a => a.length === 2), k + ' table');
  ok(!/undefined|null|NaN/.test(s), k + ' no holes'); ok(K.GROUPS.includes(K.group(k)) && k.startsWith('staff_') === (K.group(k) === 'staff'), k + ' group');
  ok(sql.includes(`'${k}'`) && sq2.includes(`'${k}'`), k + ' in sql/105 and 106'); ok(i18n.includes(`or_k_${k}:`), k + ' label'); ok(pub.includes(`"k_${k.startsWith('staff_') ? 'staff' : ['pupil_home', 'pupil_discipline'].includes(k) ? 'pupil' : k}"`), k + ' public label');
}
ok(K.draft('class_heads', c).rows[0][1] === 'Mısalov Arslan' && /Orınbasarov Nur/.test(JSON.stringify(K.draft('clubs', K.ctx({ deputies: [{ name: 'Orınbasarov Nur', job: 'Direktordıń ruwxıylıq isleri boyınsha orınbasarı' }] }, '', '2026-12-17')))), 'names are filled in');
ok(K.blanks({ title: 'a ____', points: ['«__» ________'], rows: [], ack: [] }) === 3, 'empty places are counted');
console.log(bad ? bad + ' problems' : 'orders kinds: OK'); process.exit(bad ? 1 : 0);
