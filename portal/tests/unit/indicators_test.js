// Rules of the key-indicator tables (indicators-core.js, indicators-sheets.js). Run: node portal/tests/unit/indicators_test.js   (invented people only)
global.CERT = require('../../cert-core.js'); global.INC = require('../../indicators-core.js'); const INS = require('../../indicators-sheets.js'), INX = require('../../indicators-xlsx.js'), assert = require('assert');
const ok = (c, w) => { assert.ok(c, w); console.log('PASS', w); };
const NAT = 'Umumtaʼlim fanini bilish darajasi toʻgʻrisidagi milliy sertifikat', CEFR = 'Chet tilini bilish darajasini aniqlash boʻyicha milliy sertifikat', IE = 'IELTS (Academic)', SAT = 'Digital Scholastic Assessment Test (Digital SAT)';
const st = (id, y, n, r = 'oqıwda') => ({ id, full_name: n, father_name: null, left_on: y + '-06-20', left_reason: '11A klass, ' + y + '-jılı pitkergen; házir: ' + r }), c = (student_id, cert_type, subject, level, result) => ({ student_id, cert_type, subject, level, result });
const students = [st('a', 2026, 'Testova Aygúl'), st('b', 2026, 'Sınaqov Erpolat', 'jumısta'), st('d', 2026, 'Úlgieva Dana', 'tayarlıqta'), { ...st('e', 2025, 'Mısalov Erjan'), left_reason: '11B klass, 2025-jılı pitkergen' }, { ...st('f', 2025, 'Joqov Ázim'), left_reason: null }];
const certs = [c('a', NAT, 'Matematika', 'C+', '52'), c('a', NAT, 'Matematika', 'A', '66'), c('a', NAT, 'Qoraqalpoq tili va adabiyoti', 'B', '56'), c('a', NAT, 'Ona tili va adabiyot (O‘zb)', 'B+', '61'), c('a', NAT, 'Geografiya', 'C', '47'), c('a', IE, 'Ingliz tili', 'B2', '5'), c('a', IE, 'Ingliz tili', 'B2', '6'),
  c('b', IE, 'Ingliz tili', 'B1', '4.5'), c('b', SAT, 'SAT', null, '1040'), c('b', SAT, 'SAT', null, '1210'), c('b', CEFR, 'Turk tili', 'B1', '45'), c('b', CEFR, 'Ingliz tili', 'B2', '52'), c('d', SAT, 'Matematika', null, '640'), c('d', NAT, 'Tarix', null, ''), c('e', SAT, 'SAT', null, '1400')];
const o = INC.build({ last: 2026, students, certs, enrolled: ['e'] }), Y = o.years[3];
ok(o.years.length === 4 && Y.label === '2025/2026' && Y.total === 3 && o.years[2].total === 2, 'four school years, graduates by the year they left');
ok(Y.natN.ma === 1 && Y.nat.ma[1] === 1, 'a subject counts once, with the best level');
ok(Y.natN.ona === 1 && Y.nat.ona[2] === 1, 'Karakalpak and Uzbek language are one column, the better one counts');
ok(o.warn.other.length === 1 && o.warn.nolevel.length === 1 && o.warn.score.length === 1, 'geography, a missing level and a Math-only SAT are reported, not counted');
ok(Y.ielts[0] === 1 && Y.ielts[1] === 1 && Y.ieltsAvg === 5.75, 'IELTS 4.5 goes into the column 5.5; the average comes from the columns');
ok(Y.sat.join() === '0,0,1,0,0' && Y.satAvg === 1210 && o.years[2].sat[3] === 1, 'SAT ranges: 1210 in 1200 +, 1400 in 1400 +');
ok(Y.cefr.join() === '0,1,0' && /Ingliz/.test(Y.lists.cefr[0].lang), 'foreign language: the highest level and its language');
ok(Y.jobs.map(j => j.st).join('|') === ['Ишга жойлашган', 'ОТМда ўқийди', 'Банд эмас'].join('|'), 'status from the portal, names in alphabetical order');
ok(o.years[2].jobs.find(j => j.id === 'e').st === 'ОТМда ўқийди' && o.warn.job.length === 1, 'an enrolled application = university; nothing known = asked, not guessed');
ok(INC.build({ last: 2026, students, certs, job: { f: { st: 'Ҳарбий хизматда' } } }).warn.job.length === 1, 'what is typed on the page counts');
for (const [a, b] of [['Dáwletbaeva Alfiya Paluanbay qızı', 'Даулетбаева Алфия Палуанбай қызы'], ['Esenova Elmira', 'Есенова Элмира'], ['Quwanıshbaeva Naǵıyma', 'Қуанышбаева Нағыйма'], ["O'ktamov G'ayrat Sherzod o'g'li", 'Ўктамов Ғайрат Шерзод ўғли'], ['Уразбаева Хансулыу', 'Уразбаева Хансулыу']]) ok(INC.cyr(a) === b, a + ' → ' + b);
const T = { kpi: 1, 1: 1, 2: 1, 3: 1, f: 1, 6: 1, 9: 1 }, sh = INS.make(o, { t: T, lists: true, dir: 'Т.Синов' });
ok(sh.length === 7 + 16 && new Set(sh.map(s => s.name)).size === sh.length && sh.every(s => s.name.length <= 31), 'seven tables and four lists for each of four of them; sheet names fit Excel');
ok(sh.every(s => s.widths.length === s.cols && INX.place(s).cells.every(z => z.c < s.cols)), 'every cell lies inside its table');
for (const s of sh) { const p = INX.place(s), w = {}; p.cells.forEach(z => { if (['td', 'name', 'sum', 'bad', 'th', 'group'].includes(z.q.k)) w[z.r] = (w[z.r] || 0) + 1; }); assert.ok(Object.values(w).every(n => n === s.cols), 'full rows in ' + s.name); } console.log('PASS every row of a table is complete');
const k = INC.kpis(o); ok(k.length === 20 && k[0][2][3] === 2 && k[1][2][3] === 1 && k[2][2][3] === '50%' && k[19][2][2] === null, 'indicators; no employment share while a status is missing');
console.log('all good');
