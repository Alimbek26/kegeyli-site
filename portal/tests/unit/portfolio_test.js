// Student portfolio rules (portal/portfolio-core.js). Usage: node portal/tests/unit/portfolio_test.js
const P = require('../../portfolio-core.js'), fs = require('fs'), path = require('path');
let bad = 0; const ok = (c, m) => { console.log((c ? 'PASS  ' : 'FAIL  ') + m); if (!c) bad++; };
const it = (id, kind, status, o = {}) => ({ id, kind, status, title: 'T' + id, ...o });
const items = [it(1, 'olympiad', 'confirmed', { start_on: '2025-02-01' }), it(2, 'club', 'waiting', { start_on: '2024-09-01', end_on: '2026-05-01' }), it(3, 'project', 'returned'), it(4, 'book', 'self')];
const auto = { exams: [{ id: 9, ok: true }], school: [{ id: 'A-1' }], books: [] };
ok(P.percent(P.steps(null, [], null)) === 0, 'an empty portfolio is 0 %');
const full = [it(1, 'club', 'confirmed'), it(2, 'project', 'confirmed'), it(3, 'volunteer', 'waiting'), it(4, 'book', 'self'), it(5, 'book', 'self'), it(6, 'book', 'self')];
ok(P.percent(P.steps({ headline: 'x', about: 'a'.repeat(120), languages: 'x', skills: 'y' }, full, auto)) === 100, '100 % is possible without an olympiad');
const pick = P.defaultPick(items, auto, { about: 'x', email: 'a@b.c' });
ok(!pick.items.includes(3) && pick.items.length === 3, 'returned entries are not offered for the PDF');
ok(pick.contact === false && pick.about === true, 'the e-mail is printed only when chosen');
const c = P.cleanPick({ items: [1, 3, 77], exams: [9, 10], school: ['A-1', 'B'], about: true }, items, auto);
ok(JSON.stringify([c.items, c.exams, c.school, c.books]) === '[[1],[9],["A-1"],[]]', 'a saved choice loses deleted and returned entries');
const s = P.snapOf(pick, { full_name: 'X', cls: '11-A' }, { about: 'x', email: 'a@b.c' }, items, auto);
ok(s.items[0].id === 2 && s.items[0].ok === false && s.items[1].ok === true, 'newest first; only confirmed entries carry the mark');
ok(s.about.email === null, 'no e-mail in the preview unless chosen');
ok(P.fmtCode('K7QM2XPA94HT') === 'K7QM-2XPA-94HT', 'code is written in groups of four');
ok(P.fileName('Testova Aygúl', 'KAIST & co') === 'Testova-Aygul_KAIST-co_portfolio.pdf', 'clean file name');
const sql = fs.readFileSync(path.join(__dirname, '../../sql/93-portfolio.sql'), 'utf8');
ok(P.KINDS.every(k => sql.includes(`'${k}'`)) && P.LEVELS.every(k => sql.includes(`'${k}'`)), 'kinds and levels match the database');
// every label has 4 languages and every key used by the page exists
const TR = {}, L = (...a) => a; new Function('TR', 'L', fs.readFileSync(path.join(__dirname, '../../portfolio-i18n.js'), 'utf8'))(TR, L);
ok(Object.values(TR).every(v => v.length === 4 && v.every(x => typeof x === 'string' && x.trim())), 'labels are complete in 4 languages');
const src = ['portfolio.js', 'portfolio-pdf.js'].map(f => fs.readFileSync(path.join(__dirname, '../../' + f), 'utf8')).join('\n');
const miss = [...new Set([...src.matchAll(/'(po_[a-z0-9_]+[a-z0-9])'/g)].map(m => m[1]))].filter(k => !TR[k] && k !== 'po_title');
ok(!miss.length, 'labels used by the page exist ' + miss.join(' '));
process.exit(bad ? 1 : 0);
