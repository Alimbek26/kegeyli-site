// node portal/tests/unit/homework_test.js — homework card logic (dash-homework.js HWK). Invented data only.
const HWK = require('../../dash-homework.js');
let bad = 0;
const ok = (c, m) => { if (!c) { bad++; console.log('FAIL', m); } };
const J = [{ id: 1, subject: 'Algebra' }, { id: 2, subject: 'Geometriya' }, { id: 3, subject: 'Biologiya' },
           { id: 4, subject: 'Fizika' }, { id: 5, subject: 'Jahon tarixi' }, { id: 6, subject: "O'zbek tili (davlat tili)" }];
const L = [
  { journal_id: 1, date: '2026-12-08', lesson_no: 2, homework: 'ex 5' }, { journal_id: 1, date: '2026-12-09', lesson_no: 1, homework: 'ex 7–9' },
  { journal_id: 2, date: '2026-12-04', lesson_no: 1, homework: null },
  { journal_id: 3, date: '2026-12-09', lesson_no: 4, homework: ' p. 32 ' }, { journal_id: 3, date: '2026-12-12', lesson_no: 1, homework: 'future' },
  { journal_id: 4, date: '2026-12-09', lesson_no: 2, homework: 'Q 1-3' }, { journal_id: 5, date: '2026-12-01', lesson_no: 1, homework: 'old' },
  { journal_id: 6, date: '2026-12-09', lesson_no: 3, homework: 'Takrorlash' }];
const r = HWK.build(J, L, '2026-12-09', ['Biologiya', 'Matematika', 'Biologiya', 'Ozbek til', 'Texnologiya']);
ok(r.due.map(g => g.key).join() === 'Biologiya,Matematika,Ozbek til,Texnologiya', 'due order, no repeats: ' + r.due.map(g => g.key));
ok(r.due[0].items.length === 1 && r.due[0].items[0].hw === 'p. 32', 'biology: latest up to today, trimmed, not the future lesson');
ok(r.due[1].items.map(x => x.subject).join() === 'Algebra,Geometriya', 'maths = algebra + geometry');
ok(r.due[1].items[0].hw === 'ex 7–9' && r.due[1].items[1].hw === '', 'algebra latest homework; geometry none');
ok(r.due[2].items.length === 1 && r.due[2].items[0].hw === 'Takrorlash', 'Uzbek (davlat tili) matched');
ok(r.due[3].items.length === 0, 'subject without a journal: empty');
ok(r.other.map(x => x.subject).join() === 'Fizika', 'other: physics only (history older than 7 days)');
ok(HWK.matches('Tariyx', 'Qoraqalpog‘iston tarixi'), 'history subjects with a curly apostrophe');
ok(HWK.matches('Ximiya', 'Kimyo') && !HWK.matches('Fizika', 'Kimyo'), 'chemistry names');
ok(HWK.matches('Yangi fan', 'Yangi fan') && !HWK.matches('Yan', 'Yangi fan') && HWK.matches('Yangi', 'Yangi fan'), 'unknown keys: exact or 5+ letters prefix');
const isS = d => !['2026-12-12', '2026-12-13'].includes(d);
const next = d => ({ '2026-12-09': '2026-12-10', '2026-12-11': '2026-12-14' })[d];
ok(HWK.target('2026-12-09', 9, isS, next) === '2026-12-09', 'morning: today');
ok(HWK.target('2026-12-09', 15, isS, next) === '2026-12-10', 'afternoon: next school day');
ok(HWK.target('2026-12-11', 18, isS, next) === '2026-12-14', 'Friday evening: Monday');
console.log(bad ? `${bad} failed` : 'homework card logic OK');
process.exit(bad ? 1 : 0);
