// Ready drafts of orders (portal/orders-kinds.js): every kind is complete, fits the limits of sql/105 and has its labels. node portal/tests/unit/orders_kinds_test.js
const fs = require('fs'), path = require('path'), R = path.join(__dirname, '../../..'), K = require('../../orders-kinds.js');
const rd = (f) => fs.readFileSync(path.join(R, f), 'utf8'), i18n = rd('portal/orders-i18n.js'), sql = rd('portal/sql/105-orders-kinds.sql'), sq2 = rd('portal/sql/106-orders-more-kinds.sql'), sq3 = rd('portal/sql/109-orders-prof-day.sql'), pub = rd('_src/orderverify.py');
let bad = 0; const ok = (c, m) => { if (!c) { bad++; console.log('FAIL ' + m); } };
const c = K.ctx({ classes: [{ name: '7-A', head: 'Mısalov Arslan' }], deputies: [{ name: 'Orınbasarov Nur', job: 'Direktordıń oqıw isleri boyınsha orınbasarı' }], staff: [{ name: 'Esapshıeva Ay', job: 'Buxgalter' }] }, '2026-jıl 17-dekabrden', '2026-12-17');
ok(c.year === '2026/2027' && K.ctx({}, '', '2027-02-01').year === '2026/2027', 'school year');
for (const k of Object.keys(K.LIST)) {
  const d = K.draft(k, c), s = JSON.stringify(d);
  ok(d.title.length >= 5 && d.title.length <= 200 && d.points.length && d.points.every(p => p.length < 2000) && d.intro.length < 2000, k + ' texts');
  ok(d.head.length === d.widths.length && (!d.head.length || d.widths.reduce((a, b) => a + b, 0) === 100) && d.rows.every(r => r.length === d.head.length) && d.ack.every(a => a.length === 2), k + ' table');
  ok(!/undefined|null|NaN/.test(s), k + ' no holes'); ok(K.GROUPS.includes(K.group(k)) && k.startsWith('staff_') === (K.group(k) === 'staff'), k + ' group');
  ok(sql.includes(`'${k}'`) && sq2.includes(`'${k}'`) && sq3.includes(`'${k}'`), k + ' in sql/105, 106 and 109'); ok(i18n.includes(`or_k_${k}:`), k + ' label'); ok(pub.includes(`"k_${k.startsWith('staff_') ? 'staff' : ['pupil_home', 'pupil_discipline'].includes(k) ? 'pupil' : k}"`), k + ' public label');
}
ok(K.draft('class_heads', c).rows[0][1] === 'Mısalov Arslan' && /Orınbasarov Nur/.test(JSON.stringify(K.draft('clubs', K.ctx({ deputies: [{ name: 'Orınbasarov Nur', job: 'Direktordıń ruwxıylıq isleri boyınsha orınbasarı' }] }, '', '2026-12-17')))), 'names are filled in');
ok(K.blanks({ title: 'a ____', points: ['«__» ________'], rows: [], ack: [] }) === 3, 'empty places are counted');
// copying an earlier order
const F = (y) => `${y}-jıl\u00a02-sentyabrden`, src = { title: '2026/2027-oqıw jılına klass basshıların tayınlaw haqqında', intro: 'Keńestiń 2026-jıl «28» avgust kúngi №3 bayanlaması hám 2015-jıl 2-iyundaǵı 13-sanlı Reje tiykarında',
  points: ['Tómendegiler ' + F(2026).replace('\u00a0', ' ') + ' baslap tayınlansın.', 'Joba 10-sentyabrge shekem, esabat 25.12.2026 kúni usınılsın. 3-bánt, 5-klass, 2026-2027.', '17-may 2027-jıl'], basis: '01.02.2019 sanlı buyrıq', head: ['Klass', 'Klass basshısı (F.A.Á.)'], widths: [22, 78], rows: [['7-A', 'Mısalov Arslan'], ['7-B', 'Ketken Muǵallim']], ack: [['Bas esapshı', 'Esapshıeva Ay'], ['Orınbasar', '']] };
const keep = JSON.stringify(src), n = K.copy({ from: F(2026), to: F(2027), date: '2026-09-02', today: '2027-09-02', data: src });
ok(n.title.startsWith('2027/2028-oqıw') && n.points[1].endsWith('2027-2028.'), 'the school year moves on: ' + n.title);
ok(n.points[0] === 'Tómendegiler ' + F(2027) + ' baslap tayınlansın.', 'in force from today: ' + n.points[0]);
ok(n.intro === 'Keńestiń 20__-jıl «__» ________ kúngi №____ bayanlaması hám 2015-jıl 2-iyundaǵı 13-sanlı Reje tiykarında' && n.basis === src.basis, 'other dates become empty places, dates of laws stay: ' + n.intro);
ok(n.points[1].startsWith('Joba «__» ________ ge shekem, esabat ____ kúni usınılsın. 3-bánt, 5-klass') && n.points[2] === '«__» ________ 20__-jıl', 'short dates too: ' + n.points[1] + ' | ' + n.points[2]);
ok(JSON.stringify(n.rows) === JSON.stringify(src.rows) && JSON.stringify(src) === keep, 'the people stay, the old order is not touched');
ok(K.staffGone('class_heads', n, [{ name: 'Arslan Mısalov Ulı' }, { name: 'Esapshıeva Ay' }]).join() === 'Ketken Muǵallim', 'somebody who left is named');
const same = K.copy({ from: F(2026), to: F(2026), date: '2026-09-02', today: '2026-12-17', data: src }); ok(same.title === src.title, 'the same school year stays');
const lv = K.copy({ from: '', to: F(2027), date: '2026-09-02', today: '2027-01-10', data: { ...src, head: ['F.A.Á.', 'Sáneden', 'Kún'], widths: null, rows: [['A B', '05.10.2026', '12'], ['C D', '', '']] } }); ok(lv.rows[0].join() === 'A B,____,____' && lv.rows[1][1] === '', 'dates in a table are emptied');
for (const k of Object.keys(K.LIST)) { const d = K.draft(k, c), q = K.copy({ from: '2026-jıl 17-dekabrden', to: '2026-jıl 17-dekabrden', date: '2026-12-17', today: '2026-12-17', data: d }); ok(['title', 'intro', 'basis'].every(f => q[f] === (d[f] || '')) && q.points.join('|') === d.points.join('|') && K.blanks(q) === K.blanks(d), k + ' copied the same day is the same'); }
const lw = K.copy({ from: '', to: F(2027), date: '2026-09-02', today: '2027-01-10', data: { ...src, intro: 'Agentliktiń 2026-jıl 14-oktyabrdegi 160-AF sanlı buyrıǵın hám 2026-jıl 2-sentyabr kúngi jıynalısta', head: [], rows: [] } });
ok(lw.intro === 'Agentliktiń 2026-jıl 14-oktyabrdegi 160-AF sanlı buyrıǵın hám 20__-jıl «__» ________ kúngi jıynalısta', 'the date of a numbered law stays, a meeting date does not: ' + lw.intro);
console.log(bad ? bad + ' problems' : 'orders kinds: OK'); process.exit(bad ? 1 : 0);
