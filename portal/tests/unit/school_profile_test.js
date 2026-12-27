// School profile (schoolprofile-core.js): numbers, checks and layout, invented pupils only. node portal/tests/unit/school_profile_test.js
const S = require('../../schoolprofile-core.js'), assert = require('assert'); let n = 0;
const ok = (c, w) => { assert(c, w); n++; console.log('PASS ' + w); };
const NAT = 'Umumtaʼlim fanini bilish', LANG = 'Chet tilini bilish', IE = 'IELTS (Academic)', SAT = 'Digital Scholastic Assessment Test (Digital SAT)';
const c = (student_id, cert_type, subject, level, result) => ({ student_id, cert_type, subject, level, result });
const day = (...s) => Object.fromEntries(s.map((x, i) => [i + 1, Array.isArray(x) ? x.map(q => [q, 'T']) : [[x, 'T']]]));
const tt = { classes: { '10-A': { mon: day('Matematika', ['Inglis til', 'Inglis til']), tue: day('Fizika') }, '10-B': { mon: day('Fizika', 'Matematika'), tue: day('Inglis til') }, '10-C': { mon: day(...Array(5).fill('Ximiya')), tue: day('Biologiya', 'Biologiya', 'Biologiya', 'Yoga') }, '8-A': { mon: day('ART') } } };
const base = { year: '2026–2027', from_: '2026-09-02', to: '2027-05-25', terms: 4, contact: { address: 'A, 230500', email: 'a@b.c', phone: '1' }, director: 'D', adviser: 'C', grads: [{ y: 2025, n: 10, uni: 8, col: 1, to: [['U', 8], ['K', 1]] }, { y: 2026, n: 12, uni: 11, col: 0, to: [['U', 11]] }], offers: [['U', 'USA', '', 'Admitted']], offers_n: 1, offers_people: 1, offers_years: [2025], chsb: { y: '2025–2026', rows: [['Physics', 5, 1, 4, 0, 0]] }, olymp: [['O', 'Finalist', '']] };
const marks = (student, subject, g, max = 10) => [1, 2, 3].map(() => ({ student, subject, grade: String(g), max }));
const raw = { base, tt, classes: [{ id: 1, name: '10-A', grade: 10 }, { id: 2, name: '11-A', grade: 11 }], teachers: 4, enrolled: { 2026: 9 }, asof: '2026-12-27',
  students: [...Array(20)].map((_, i) => ({ id: 's' + i, status: 'studying', current_class_id: i < 12 ? 1 : 2 })).concat([{ id: 'g', status: 'graduated', current_class_id: null }]),
  certs: [c('a', IE, 'Ingliz tili', 'B2', '5.5'), c('a', IE, 'Ingliz tili', 'C1', '7'), c('b', IE, 'Ingliz tili', 'B2', '6,5'), c('a', SAT, 'SAT', null, '970'), c('a', SAT, 'SAT', null, '1320'), c('b', SAT, 'Matematika', null, '700'), c('b', SAT, 'SAT', null, null),
    c('a', NAT, 'Matematika', 'C', '47'), c('a', NAT, 'Matematika', 'А+', '71'), c('b', NAT, 'Ona tili va adabiyot (O‘zb)', 'B', '56'), c('b', NAT, 'Qoraqalpoq tili va adabiyoti', 'B+', '61'), c('b', NAT, 'Fizika', null, null), c('a', LANG, 'Ingliz tili', 'B1', '40'), c('a', LANG, 'Ingliz tili', 'B2', '52'), c('b', LANG, 'Turk tili', 'B2', '52')],
  journal: [...marks('x', 'Algebra', 9), ...marks('x', 'Geometriya', 8), ...marks('y', 'Algebra', 35, 50), ...marks('y', "O'zbek tili (davlat tili)", 4), { student: 'z', subject: 'Algebra', grade: '10', max: 10 }, { student: 'x', subject: 'Algebra', grade: 'NB', max: 10 }] };
const M = S.numbers(raw), F = S.defaults(base);
ok(M.students === 20 && M.classes === 2 && M.grades[11] === 8, 'only pupils who study now are counted');
ok(M.courses.length === 2 && M.courses[0].cls.join() === 'A,B' && M.courses[0].h.en === 1, 'classes with the same week share a column; a lesson in two groups is one lesson');
ok(M.courses[1].sci && M.courses[1].h['?Yoga'] === 1, 'a chemistry and biology class is recognised; an unknown subject is not lost');
ok(M.ielts.n === 2 && M.ielts.hi === 7 && M.ielts.med === 6.75, 'IELTS: the best result of each person');
ok(M.sat.n === 1 && M.sat.lo === 1320, 'SAT: the best total, never the maths part alone');
ok(M.nat.find(r => r[0] === 'Mathematics').slice(1).join() === '1,0,0,0,0,0' && M.nat.some(r => /^Uzbek/.test(r[0])) && M.nat.some(r => /^Karakalpak/.test(r[0])), 'national certificates: best level per subject, two mother tongues apart, Cyrillic letters read');
ok(M.cefr.n === 1 && M.cefr.B2 === 1, 'CEFR: English only'); ok(M.skipped === 3, 'records without a usable score are counted, not guessed');
ok(JSON.stringify(M.journal) === JSON.stringify([['Mathematics', 1, 1, 0, 0], ['Uzbek language', 0, 0, 0, 1]]), 'journal: 10-point averages in the bands of the transcript, at least three marks');
const by = (f) => Object.fromEntries(S.checks(M, f).map(x => [x.k, x]));
ok(by(F).ceeb.s === 'warn' && by({ ...F, ceeb: '123456' }).ceeb.s === 'ok' && by({ ...F, ceeb: '12' }).ceebbad, 'the code: missing, right, wrong');
ok(by(F).graddiff.n === 11 && by(F).graddiff.c === 9, 'website and portal differ: said');
ok(by({ ...F, year: '2027–2028' }).gradmiss.y === 2027, 'next year asks for the new graduates');
ok(by({ ...F, year: '2027–2028', grads: { 2027: { n: 30, uni: 20, col: 1 } } }).grads.y === 2027, 'typed graduates count'); ok(by({ ...F, grads: { 2026: { uni: 13 } } }).gradsum, 'more continued than graduated: said');
const measure = (s, f, z) => String(s).length * z * 0.5;
for (const size of ['A4', 'Letter']) { const r = S.layout(M, { ...F, size }, { measure }); ok(r.pages.length === 2 && r.over === 0 && r.pages.every(p => p.ops.every(o => o[1] === 'photo' || o[1] === 'logo' || (o[1] >= -1 && o[2] >= -1 && o[2] <= p.h && o[1] <= p.w && o.every(v => typeof v !== 'number' || isFinite(v))))), size + ': two pages, everything on the paper'); }
const qr = S.layout(M, F, { measure, code: 'K7QM2XPA94HT', qr: (u) => { assert(u.endsWith('/en/verify/profile/?c=K7QM2XPA94HT')); return [[true, false], [true, true]]; } });
ok(qr.over === 0 && JSON.stringify(qr.pages[0]).includes('K7QM-2XPA-94HT') && !JSON.stringify(S.layout(M, F, { measure })).includes('Scan to check'), 'QR code only for a saved version');
ok(S.layout(M, { ...F, about: 'word '.repeat(900) }, { measure }).over > 0, 'too much text: said');
const words = (m, f) => S.layout(m, f, { measure }).pages.flatMap(p => p.ops.filter(o => o[0] === 't').map(o => o[3])).join(' ');
ok(!/undefined|NaN|null/.test(words(M, F)), 'no broken words'); ok(!/Olympiads/.test(words(M, { ...F, off: { olymp: true } })), 'a part can be switched off');
ok(!/undefined|NaN|null/.test(words(S.numbers({ base: {} }), S.defaults({}))), 'an empty portal gives an honest empty paper'); ok(S.layout(M, F, { measure }).pages[0].ops.filter(o => o[0] === 'a' && o[5] === 'https://kegeyliqm.uz/school-profile/' && o[2] + o[4] < 808).length === 1, 'one link to the video page, above the foot'); console.log(n + ' checks, ALL GOOD');
