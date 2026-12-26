/* ===== Olympiad results: words and rules without a page (olympiads.js, tests/unit/olympiads_test.js) =====
   The words of AWARD, STAGE and SUBJ are the same as in _src/achieve.py (the unit test compares them): the preview must say what the website will say.
   Order of the languages everywhere: kaa, en, uz, ru. */
const OLC = (() => {
  const LANGS = ['kaa', 'en', 'uz', 'ru'];
  const AWARD = {
    gold: ['Altın medal', 'Gold medal', 'Oltin medal', 'Золотая медаль'], silver: ['Gúmis medal', 'Silver medal', 'Kumush medal', 'Серебряная медаль'], bronze: ['Bronza medal', 'Bronze medal', 'Bronza medal', 'Бронзовая медаль'],
    p1: ['1-orın', '1st place', '1-o‘rin', '1-е место'], p2: ['2-orın', '2nd place', '2-o‘rin', '2-е место'], p3: ['3-orın', '3rd place', '3-o‘rin', '3-е место'],
    prize: ['Sıylıq iyesi', 'Prize-winner', 'Sovrindor', 'Призёр'], final: ['Finalist', 'Finalist', 'Finalchi', 'Финалист'], semi: ['Yarım finalist', 'Semifinalist', 'Yarim finalchi', 'Полуфиналист']
  };
  const TOP = ['gold', 'silver', 'bronze', 'p1', 'p2', 'p3'];   // red on the website
  const STAGE = {
    school: ['Mektep basqıshı', 'School stage', 'Maktab bosqichi', 'Школьный этап'], district: ['Rayon basqıshı', 'District stage', 'Tuman bosqichi', 'Районный этап'],
    region: ['Respublika (Qaraqalpaqstan) basqıshı', 'Karakalpakstan stage', 'Qoraqalpog‘iston bosqichi', 'Этап Каракалпакстана'],
    republic: ['Respublikalıq', 'National (Uzbekistan)', 'Respublika', 'Республиканский'], intl: ['Xalıqaralıq', 'International', 'Xalqaro', 'Международный']
  };
  const SUBJ = {
    math: ['Matematika', 'Mathematics', 'Matematika', 'Математика'], phys: ['Fizika', 'Physics', 'Fizika', 'Физика'], chem: ['Ximiya', 'Chemistry', 'Kimyo', 'Химия'], bio: ['Biologiya', 'Biology', 'Biologiya', 'Биология'],
    inf: ['Informatika', 'Computer science', 'Informatika', 'Информатика'], eng: ['Inglis tili', 'English', 'Ingliz tili', 'Английский язык'], hist: ['Tariyx', 'History', 'Tarix', 'История'], geo: ['Geografiya', 'Geography', 'Geografiya', 'География'],
    kaa: ['Qaraqalpaq tili', 'Karakalpak language', 'Qoraqalpoq tili', 'Каракалпакский язык'], uzb: ['Ózbek tili', 'Uzbek language', 'O‘zbek tili', 'Узбекский язык'], rus: ['Rus tili', 'Russian language', 'Rus tili', 'Русский язык'],
    astro: ['Astronomiya', 'Astronomy', 'Astronomiya', 'Астрономия'], stem: ['STEM', 'STEM', 'STEM', 'STEM']
  };
  const W = {
    noyear: ['Jılı kórsetilmegen', 'Year not specified', 'Yili ko‘rsatilmagan', 'Год не указан'],
    teacher: ['muǵallimi', 'teacher', 'ustozi', 'учитель'],
    news: ['Jańalıqtı oqıw', 'Read the news', 'Yangilikni o‘qish', 'Читать новость']
  };
  // the school year of a day ("2026-10-03" → "2026/2027") and its first year
  const yearOf = (d) => { const [y, m] = String(d).split('-').map(Number), s = m >= 9 ? y : y - 1; return `${s}/${s + 1}`; };
  const start = (y) => (y ? +String(y).slice(0, 4) : null);
  const years = (today, from = 2015) => { const out = []; for (let s = start(yearOf(today)); s >= from; s--) out.push(`${s}/${s + 1}`); return out; };
  // a word in language i; when it is not written, the Karakalpak one (the same rule as on the website)
  const word = (o, i) => (o && (o[LANGS[i]] || o.kaa)) || '';
  function points(s, i) {   // "96.6" → 96,6 ball / 96.6 points / 96,6 балла
    if (!s) return '';
    const v = String(s).replace(',', '.'), n = +v, whole = !v.includes('.');
    if (i === 1) return `${v} ${n === 1 ? 'point' : 'points'}`;
    if (i < 3) return v.replace('.', ',') + ' ball';
    const a = n % 10, b = n % 100;
    return v.replace('.', ',') + (!whole || (a >= 2 && a <= 4 && (b < 12 || b > 14)) ? ' балла' : a === 1 && b !== 11 ? ' балл' : ' баллов');
  }
  const cls = (p, i) => (!p.grade ? '' : p.letter ? [`${p.grade}-«${p.letter}» klass`, `Grade ${p.grade}-${p.letter}`, `${p.grade}-«${p.letter}» sinf`, `${p.grade} «${CYR[p.letter] || p.letter}» класс`][i]
    : [`${p.grade}-klass`, `Grade ${p.grade}`, `${p.grade}-sinf`, `${p.grade} класс`][i]);
  const CYR = { A: 'А', B: 'Б', C: 'С', D: 'Д', E: 'Е' };
  const person = (p, i) => { const c = cls(p, i); return ((i === 3 && p.ru) || p.name) + (c ? ` (${c})` : ''); };
  function people(l, i) { const a = l.map(p => person(p, i)), and = ['hám', 'and', 'va', 'и'][i]; return a.length < 2 ? a.join('') : a.slice(0, -1).join(', ') + ` ${and} ` + a[a.length - 1]; }
  // The class a student was in during school year `y`. now: {grade, letter, year} = the class we know and its school year
  function classIn(now, y) { if (!now?.grade || !y) return null; const g = now.grade - (start(now.year) - start(y)); return g >= 1 && g <= 11 ? { grade: g, letter: now.letter || '' } : null; }
  // "11A klass, 2025-jılı pitkergen; …" (students.left_reason) → the last class and its school year
  function lastClass(reason) { const m = /^\s*(\d{1,2})\s*-?\s*«?([A-Za-z]?)»?\s*klass\s*,\s*(\d{4})-jılı pitkergen/.exec(reason || ''); return m ? { grade: +m[1], letter: m[2].toUpperCase(), year: `${m[3] - 1}/${m[3]}` } : null; }
  // First draft of a name in Russian letters; a person checks it on the page (soft signs cannot be guessed)
  const RU = { a: 'а', á: 'а', b: 'б', c: 'к', d: 'д', e: 'е', f: 'ф', g: 'г', ǵ: 'г', h: 'х', x: 'х', ı: 'ы', i: 'и', j: 'ж', k: 'к', q: 'к', l: 'л', m: 'м', n: 'н', ń: 'н', o: 'о', ó: 'о', p: 'п', r: 'р', s: 'с', t: 'т', u: 'у', ú: 'у', v: 'в', w: 'у', y: 'й', z: 'з' };
  const TWO = { sh: 'ш', ch: 'ч', ya: 'я', yu: 'ю', yo: 'ё', ts: 'ц' };
  const toRu = (name) => String(name || '').normalize('NFC').replace(/[‘’'`ʻʼ]/g, '').split(' ').map(w => {
    let out = ''; const s = w.toLowerCase();
    for (let i = 0; i < s.length; i++) { const two = TWO[s.slice(i, i + 2)]; if (two) { out += two; i++; } else out += RU[s[i]] ?? s[i]; }
    return out.replace(/^(.)|-(.)/g, (m) => m.toUpperCase());
  }).join(' ');
  // school list "Surname Name …": surname first and no patronymic, as in all lists of results on the website
  const nameOf = (full) => String(full || '').trim().split(/\s+/).slice(0, 2).join(' ');
  // a teacher in Russian letters: the list has them in Karakalpak Cyrillic
  const ruOf = (cyr) => String(cyr || '').replace(/[қғўҳәөүңҚҒЎҲӘӨҮҢ]/g, (c) => 'кгухаоунКГУХАОУН'['қғўҳәөүңҚҒЎҲӘӨҮҢ'.indexOf(c)]);
  const MONTHS = [['yanvar', 'fevral', 'mart', 'aprel', 'may', 'iyun', 'iyul', 'avgust', 'sentyabr', 'oktyabr', 'noyabr', 'dekabr'], ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'],
    ['yanvar', 'fevral', 'mart', 'aprel', 'may', 'iyun', 'iyul', 'avgust', 'sentabr', 'oktabr', 'noyabr', 'dekabr'], ['января', 'февраля', 'марта', 'апреля', 'мая', 'июня', 'июля', 'августа', 'сентября', 'октября', 'ноября', 'декабря']];
  function day(d, i) { if (!d) return ''; const [y, m, n] = String(d).split('-').map(Number), w = MONTHS[i][m - 1]; return [`${y}-jıl ${n}-${w}`, `${n} ${w} ${y}`, `${y}-yil ${n}-${w}`, `${n} ${w} ${y} года`][i]; }
  // the two lines under the name of an olympiad: who, and the day, the score and the note. The website writes them the same way (_src/olymplive.py)
  const who = (r, tn, i) => [people(r.people.filter(p => (p.name || '').trim()), i), tn && `${W.teacher[i]} ${tn}`].filter(Boolean).join(', ');
  const note = (r, i) => [day(r.held_on, i), /^\d{1,4}([.,]\d{1,2})?$/.test(r.score || '') ? points(r.score, i) : '', word(r.extra, i)].filter(Boolean).join('. ');
  // the address of a News article → its name in the address ("2026-12-03-…"), '' when it is not one
  const newsOf = (v) => /(?:^|\/)(\d{4}-\d{2}-\d{2}-[a-z0-9-]{3,90})\/?(?:[?#].*)?$/.exec(String(v || '').trim())?.[1] || '';
  const key = (s) => String(s || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f‘’'`ʻʼ]/g, '').replace(/ı/g, 'i').replace(/\s+/g, ' ').trim();
  // covered places after a quarter turn to the right
  const turned = (boxes) => boxes.map(([x, y, w, h]) => [1 - y - h, x, h, w]);
  // what is still missing in a result: the filters of the list
  const lacks = (r) => ({ doc: !r.files.length, name: !r.people.length, site: !r.published });
  // the same student in the same olympiad and year (another record)
  const twin = (r, all) => all.find(o => !o.deleted_at && o.id !== r.id && (o.year || '') === (r.year || '') && key(o.name.kaa) === key(r.name.kaa) && o.stage === r.stage
    && (r.people.some(p => o.people.some(q => (p.student && p.student === q.student) || key(p.name) === key(q.name))) || (!r.people.length && !o.people.length && o.award === r.award)));
  function problem(r, today) {   // the first thing that is missing: [error label, field]
    if (!r.award) return ['ol_e_award', 'award'];
    if ((r.name.kaa || '').trim().length < 3) return ['ol_e_name', 'name'];
    if (!r.stage) return ['ol_e_stage', 'stage'];
    if (r.held_on && (r.held_on > today || r.held_on < '2010-01-01')) return ['ol_e_date', 'held_on'];
    if (r.score && !/^\d{1,4}([.,]\d{1,2})?$/.test(String(r.score).trim())) return ['ol_e_score', 'score'];
    if (r.news && !newsOf(r.news)) return ['ol_e_news', 'news'];
    if (r.people.some(p => (p.name || '').trim().length < 3)) return ['ol_e_people', 'people'];
    return null;
  }
  return { LANGS, AWARD, TOP, STAGE, SUBJ, W, yearOf, years, word, points, cls, people, classIn, lastClass, toRu, nameOf, ruOf, day, who, note, newsOf, key, turned, lacks, twin, problem };
})();
if (typeof module !== 'undefined') module.exports = OLC;
