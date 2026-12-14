// Letter desk mistake check (portal/letters-check.js, LMC.check). Usage: node portal/tests/unit/letters_check_test.js
// Invented students, teachers and letters (public repository).
const LMC = require('../../letters-check.js');
let fails = 0;
const ok = (c, label) => { console.log((c ? 'PASS ' : 'FAIL ') + label); if (!c) fails++; };
const ids = (r) => r.map(x => x.id + ':' + x.level).join(' ');
const pad = (n) => Array.from({ length: n }, (_, i) => 'word' + i).join(' ');   // filler so the length check stays quiet

const BASE = {
  student: 'Sinaqova Malika Testovna', signer: 'Testova Aygul Misalovna', lang: 'en', school: 'Kegeyli District Specialized School',
  others: [{ name: 'Úlgiev Aziz Sinaqovich', cls: '11-A', src: 'letter' }, { name: 'Misalov Umid Testovich', cls: '10-B', src: 'school' },
    { name: 'Sinaqova Dilnoza Testovna', cls: '9-A', src: 'school' }, { name: 'Testova Sevara Úlgievna', cls: '9-B', src: 'school' }],
  teachers: ['Testova Aygul Misalovna', 'Misalov Bahadir'],
  unis: ['University of Toronto', 'Korea Advanced Institute of Science and Technology (KAIST)'],
  otherUnis: [{ name: 'Harvard University', who: 'Úlgiev Aziz' }, { name: 'MIT', who: 'Úlgiev Aziz' }, { name: 'University of Toronto', who: 'Úlgiev Aziz' }]
};
const run = (body, more = {}) => LMC.check({ ...BASE, ...more, fields: [{ key: 'to', text: more.to || 'To the Admissions Committee' }, { key: 're', text: 'Letter of recommendation for Sinaqova Malika Testovna' }, { key: 'body', text: body }] });
const good = `It is my pleasure to recommend Malika, a student in grade 11. She is one of the strongest students I have taught. Malika will do well at the University of Toronto and at KAIST. ${pad(160)}`;

ok(run(good).length === 0, 'a clean letter gives no warnings');

// 1. another student's name
let r = run(good.replace('She is', 'Aziz is'));
ok(r[0]?.id === 'name' && r[0].level === 'red' && r[0].w === 'Aziz' && r[0].who === 'Úlgiev Aziz Sinaqovich', 'a name from another letter of the writer is red');
ok(good.replace('She is', 'Aziz is').substr(r[0].i, r[0].len) === 'Aziz', 'the place of the name is right');
r = run(good + ' Aziz’s work and Aziz again.');
ok(r.filter(x => x.id === 'name').length === 1, 'one line per person, however often the name comes');
r = run(good + ' I also taught Ulgiev last year.');
ok(r[0]?.id === 'name' && r[0].w === 'Ulgiev', 'surname without the accent is found (Ulgiev = Úlgiev)');
r = run(good + ' Like her friend Umid, she works hard.');
ok(ids(r) === 'name:amber', 'a pupil from the school list (no letter) is amber');
r = run(good + '. Umid qilamanki, she will do well.');
ok(r.length === 0, 'a school-list name at the start of a sentence is not flagged (Umid = hope)');
r = run(good + ' Her sister Dilnoza Sinaqova also studies here.');
ok(ids(r) === 'name:amber' && r[0].w === 'Dilnoza', 'a shared surname is not flagged, the other given name is');
r = run(good + ' Sincerely, Aygul Testova. My colleague Misalov agrees.');
ok(r.length === 0, 'the writer’s own name and a teacher’s surname are not flagged');
r = run(good + ' her aziz teacher');
ok(r.length === 0, 'a lower-case word is not a name');
r = run(good, { to: 'Dear Aziz' });
ok(r[0]?.field === 'to', 'the other fields (To, Re) are checked too');

// 2. universities
r = run(good.replace('the University of Toronto', 'Harvard University'));
ok(r[0]?.id === 'uni' && r[0].level === 'red' && r[0].w === 'Harvard University' && r[0].who === 'Úlgiev Aziz', 'a university from another letter is red');
r = run(good + ' She dreams of MIT.');
ok(ids(r) === 'uni:red' && r[0].w === 'MIT', 'a short name (MIT) from another letter is found');
r = run(good + ' She is submitting her work.');
ok(r.length === 0, '"MIT" inside a word is not found');
r = run(good + ' I studied at Karakalpak State University myself.');
ok(ids(r) === 'uni:amber' && r[0].w === 'Karakalpak State University', 'an unknown university is amber, without "at"');
r = run(good + ' The University will gain a fine student. Any university would. Toronto University is her dream.');
ok(r.length === 0, '"the University" and another word order of her own university are fine');
r = run(good + ' She will thrive at the Korea Advanced Institute of Science and Technology.');
ok(r.length === 0, 'the long name of her own university is fine');
r = run(good + ' I studied at Karakalpak State University myself.', { unis: [], otherUnis: [] });
ok(r.length === 0, 'no list for this student: unknown universities are not guessed');
r = run(good.replace('the University of Toronto', 'Harvard University'), { unis: [] });
ok(ids(r) === 'uni:red', 'no list for this student: a university from another letter is still red');
ok(LMC.sameUni('Massachusetts Institute of Technology (MIT)', 'MIT') && !LMC.sameUni('Harvard University', 'Yale University'), 'sameUni: short names match, different names do not');
ok(LMC.findUnis('At Imperial College London she').map(u => u.w).join('|') === 'Imperial College London she'.replace(' she', ''), 'findUnis keeps the city after "College"');

// 3–6. placeholders, own name, he/she, length
r = run(good + ' I have known her for __ years. [Character — 2–3 qualities.] XXX');
ok(ids(r) === 'ph:amber' && r[0].n === 3 && r[0].w === '__', 'blanks and [notes] left from the outline are counted');
r = run(good.replace(/Malika/g, 'this student'));
ok(ids(r) === 'noname:amber' && r[0].w === 'Malika', 'the student’s own name missing from the text');
r = run(good + ' He is kind and his work is careful.');
ok(ids(r) === 'pron:amber' && r[0].he === 2 && r[0].she === 1 && r[0].w === 'She', 'he and she mixed: shows the rarer one');
ok(run(good + ' He is kind.', { lang: 'uz' }).length === 0, 'he/she is only checked for English letters');
r = run('Malika is a fine student. ' + pad(60));
ok(ids(r) === 'short:amber' && r[0].n === 65, 'a short letter (under 150 words)');
r = run('Malika is a fine student. ' + pad(700));
ok(ids(r) === 'long:amber', 'a long letter (over 650 words)');

// uploaded PDFs (o.pdf): the text also holds the letterhead and signature lines
const pdf = (body) => LMC.check({ ...BASE, pdf: true, fields: [{ key: 'body', text: body }] });
ok(pdf('Malika is a fine student. Signature: ______________ Date: ........ <stamp>').length === 0, 'PDF: signature lines, dotted lines and no length warning');
r = pdf('Malika is a fine student. I have known her for __ years. [one example]');
ok(ids(r) === 'ph:amber' && r[0].n === 2, 'PDF: short blanks and [notes] are still found');
r = pdf('KEGEYLI DISTRICT SPECIALIZED SCHOOL\n\nI recommend Aziz for Harvard University. Aygul Testova');
ok(ids(r) === 'name:red uni:red noname:amber', 'PDF: another student, their university, own name missing');
ok(LMC.pageOf([0, 100, 250], 0) === 1 && LMC.pageOf([0, 100, 250], 100) === 2 && LMC.pageOf([0, 100, 250], 999) === 3, 'pageOf: the page of a place in the text');

// order
r = run(good.replace('She is', 'Aziz is') + ' [note] Like Umid.');
ok(r[0].level === 'red' && r.slice(1).every(x => x.level === 'amber') && r.length === 3, 'red lines come first');

console.log(fails ? `\n${fails} FAILED` : '\nall passed');
process.exit(fails ? 1 : 0);
