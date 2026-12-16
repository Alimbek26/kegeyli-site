// Student portfolio: plain rules without a page (tested in tests/unit/portfolio_test.js). Used by portfolio.js and portfolio-pdf.js.
const PFC = (() => {
  // order = order in the page and in the PDF
  const KINDS = ['olympiad', 'project', 'leadership', 'club', 'volunteer', 'other', 'book'];
  const ICON = { olympiad: 'award', project: 'tool', leadership: 'flag', club: 'users', volunteer: 'heart', other: 'star', book: 'book' };
  const LEVELS = ['school', 'district', 'region', 'republic', 'international'];
  // fields of the form for each kind (title first); the rest of the columns are saved empty
  const FIELDS = {
    olympiad: ['title', 'subject', 'level', 'result', 'start_on', 'org', 'description', 'link_url'],
    project: ['title', 'role', 'subject', 'result', 'start_on', 'end_on', 'description', 'link_url'],
    leadership: ['title', 'org', 'start_on', 'end_on', 'hours_week', 'description', 'link_url'],
    club: ['title', 'role', 'start_on', 'end_on', 'hours_week', 'description', 'link_url'],
    volunteer: ['title', 'org', 'role', 'start_on', 'end_on', 'hours_week', 'description', 'link_url'],
    other: ['title', 'org', 'role', 'result', 'start_on', 'end_on', 'hours_week', 'description', 'link_url'],
    book: ['title', 'org', 'start_on', 'description']
  };
  const dateOf = (x) => x.end_on || x.start_on || '';
  const sorted = (items) => items.slice().sort((a, b) => dateOf(b).localeCompare(dateOf(a)) || (a.id > b.id ? 1 : -1));

  // how full the portfolio is: 8 equal steps. No step asks for an olympiad or a prize: every pupil can reach 100 %.
  function steps(about, items, auto) {
    const a = about || {}, own = items.filter(x => x.kind !== 'book');
    const books = items.length - own.length + (auto?.books || []).length;
    return [
      ['headline', !!a.headline], ['about', (a.about || '').trim().length >= 120], ['skills', !!(a.languages && a.skills)],
      ['first', own.length >= 1], ['three', own.length >= 3], ['kinds', new Set(own.map(x => x.kind)).size >= 2],
      ['confirmed', own.filter(x => x.status === 'confirmed').length >= 2], ['books', books >= 3]
    ];
  }
  const percent = (st) => Math.round(100 * st.filter(x => x[1]).length / st.length);

  // a new PDF starts with everything that may be printed (returned entries may not)
  function defaultPick(items, auto, about) {
    return { items: items.filter(x => x.status !== 'returned').map(x => x.id), exams: (auto.exams || []).map(x => x.id),
      school: (auto.school || []).map(x => x.id), books: (auto.books || []).map(x => x.id), about: !!about?.about, contact: false, photo: true };
  }
  // a saved choice: entries deleted or returned since then fall out
  function cleanPick(p, items, auto) {
    const keep = (ids, list) => (ids || []).filter(i => list.some(x => x.id === i));
    return { items: keep(p.items, items.filter(x => x.status !== 'returned')), exams: keep(p.exams, auto.exams || []), school: keep(p.school, auto.school || []),
      books: keep(p.books, auto.books || []), about: !!p.about, contact: !!p.contact, photo: p.photo !== false };
  }
  // the same contents as portfolio_issue() in sql/93 makes: used for the live preview
  function snapOf(pick, st, about, items, auto) {
    const has = (k, id) => pick[k].includes(id);
    return { student: st.full_name, cls: st.cls, photo: !!pick.photo,
      items: sorted(items).filter(x => x.status !== 'returned' && has('items', x.id)).map(x => ({ ...x, ok: x.status === 'confirmed' })),
      exams: (auto.exams || []).filter(x => has('exams', x.id)), school: (auto.school || []).filter(x => has('school', x.id)), books: (auto.books || []).filter(x => has('books', x.id)),
      about: about ? { headline: about.headline, languages: about.languages, skills: about.skills, about: pick.about ? about.about : null, email: pick.contact ? about.email : null } : null };
  }
  // Photos come from the website (portal/data/students.json, made by the site build): ph = square, pp = 3:4 portrait.
  // Names in the portal were corrected from Eduerp, so the name used at the first import (import_key) is tried too.
  function photoOf(map, s) {
    const old = (s.import_key || '').startsWith('roster:') ? s.import_key.split(':').slice(2).join(':') : '';
    const e = map?.[s.full_name] || (old && map?.[old]) || {}, abs = (u) => (!u ? '' : /^https:\/\//.test(u) ? u : '/' + u);
    return { small: abs(e.ph), big: abs(e.pp || e.ph) };
  }
  const countPick = (p) => p.items.length + p.exams.length + p.school.length + p.books.length;
  const fmtCode = (c) => String(c || '').replace(/(.{4})(?=.)/g, '$1-');
  // a clean file name in Latin letters, digits and dashes
  const fileName = (student, name) => [student, name, 'portfolio'].map(s => String(s || '').normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/ı/g, 'i').replace(/[^\w]+/g, '-').replace(/^-+|-+$/g, '')).filter(Boolean).join('_') + '.pdf';
  return { KINDS, ICON, LEVELS, FIELDS, sorted, steps, percent, defaultPick, cleanPick, snapOf, photoOf, countPick, fmtCode, fileName, dateOf };
})();
if (typeof module !== 'undefined') module.exports = PFC;
