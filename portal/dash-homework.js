// Dashboard card "Homework" (dashboard.html, #hwCard), students only, when FEATURES.journal is on.
// Data: the PIIMA journal copy (sql/86): pj_students (own rows only, RLS) → the class's journals → their recent lessons.
// PIIMA keeps homework on the lesson where it was GIVEN, so the homework due at a subject's next lesson is the
// homework of that subject's most recent lesson. The card lists the subjects of the next school day (timetable from
// data/timetable.json, the same file as the "Today's lessons" card) in lesson order, and under it the other subjects
// that had homework in the last 7 days. Timetable subjects are matched to PIIMA subject names through MAP (one
// timetable subject can be several PIIMA journals: Matematika = Algebra + Geometriya). Unmatched subjects still show.
// Pure logic is in HWK (tested in Node: portal/tests/unit/homework_test.js); page code below it. Styles: hwk- in dash-today.css.
var HWK = (function () {
  // timetable subject key (data/timetable.json "subj") → PIIMA subject names (normalised by norm())
  var MAP = {
    'Ana til': ['ona tili', 'adabiyot'], 'Ozbek til': ['ozbek tili davlat tili', 'ozbek tili'], 'Russ til': ['rus tili'],
    'Inglis til': ['ingliz tili'], 'Matematika': ['matematika', 'algebra', 'geometriya'], 'Informatika': ['informatika', 'robototexnika'],
    'Fizika': ['fizika'], 'Ximiya': ['kimyo', 'ximiya'], 'Biologiya': ['biologiya', 'tabiiy fanlar'], 'Geografiya': ['geografiya'],
    'Tariyx': ['jahon tarixi', 'ozbekiston tarixi', 'qoraqalpogiston tarixi', 'tarixdan hikoyalar', 'qadimgi dunyo tarixi'],
    'Tarbiya': ['tarbiya'], 'Dene tarbiya': ['jismoniy tarbiya'], 'ART': ['sanat'], 'JSHSHT': ['chqbt'],
    'Kelajak soati': ['tarbiyaviy soat', 'kelajak soati'], 'Texnologiya': ['texnologiya']
  };
  function norm(s) {
    return String(s || '').toLowerCase().replace(/[ʻʼ'‘’`]/g, '').replace(/[^a-z0-9а-яёәғқңөүһı ]+/g, ' ').replace(/\s+/g, ' ').trim();
  }
  function matches(key, subject) {
    var n = norm(subject), list = MAP[key];
    if (list) return list.indexOf(n) >= 0;
    var k = norm(key);
    return !!k && (n === k || (k.length >= 5 && (n.indexOf(k) === 0 || k.indexOf(n) === 0)));
  }
  function addDays(day, n) { var a = day.split('-'), d = new Date(+a[0], +a[1] - 1, +a[2]); d.setDate(d.getDate() + n); return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2); }

  // For each journal: its latest lesson up to today and that lesson's homework.
  function latest(journals, lessons, today) {
    var by = {};
    lessons.forEach(function (l) {
      if (!l.date || l.date > today) return;
      var cur = by[l.journal_id];
      if (!cur || l.date > cur.date || (l.date === cur.date && (l.lesson_no || 0) > (cur.lesson_no || 0))) by[l.journal_id] = l;
    });
    return journals.map(function (j) {
      var l = by[j.id];
      return { id: j.id, subject: j.subject, date: l ? l.date : null, hw: l && l.homework ? String(l.homework).trim() : '' };
    });
  }

  // The card's content. tt = timetable subject keys of the target day in lesson order (may repeat; may be empty).
  // Returns { due: [{ key, items: [{subject, hw, date}] }], other: [{subject, hw, date}] }.
  function build(journals, lessons, today, tt) {
    var all = latest(journals, lessons, today), used = {};
    var seen = {}, due = [];
    (tt || []).forEach(function (key) {
      if (seen[key]) return; seen[key] = 1;
      var items = all.filter(function (x) { return !used[x.id] && matches(key, x.subject); });
      items.forEach(function (x) { used[x.id] = 1; });
      due.push({ key: key, items: items });
    });
    var week = addDays(today, -7);
    var other = all.filter(function (x) { return !used[x.id] && x.hw && x.date && x.date >= week; })
      .sort(function (a, b) { return a.date < b.date ? 1 : a.date > b.date ? -1 : 0; });
    return { due: due, other: other };
  }

  // Which day the homework is for: today while today's lessons have not started yet (before noon), otherwise the
  // next school day. isSchool(day) and nextSchool(day) come from the timetable calendar (TODAY in dash-today.js).
  function target(today, hour, isSchool, nextSchool) {
    if (isSchool(today) && hour < 12) return today;
    return nextSchool(today);
  }
  return { norm: norm, matches: matches, latest: latest, build: build, target: target, MAP: MAP };
})();
if (typeof module !== 'undefined') module.exports = HWK;

(function () {
  if (typeof document === 'undefined') return;
  const box = document.getElementById('hwCard');
  if (!box || typeof sb === 'undefined' || typeof FEATURES === 'undefined' || !FEATURES.journal) return;
  const L = (kaa, en, uz, ru) => ({ kaa, en, uz, ru })[LANG] ?? en;
  const LI = { kaa: 0, en: 1, uz: 2, ru: 3 }[LANG] ?? 0;
  const T = {
    h: L('Úy tapsırması', 'Homework', 'Uy vazifasi', 'Домашнее задание'),
    for_tm: L('Erteńge · {d}', 'For tomorrow · {d}', 'Ertaga · {d}', 'На завтра · {d}'),
    for_today: L('Búginge · {d}', 'For today · {d}', 'Bugunga · {d}', 'На сегодня · {d}'),
    for_day: L('{d} ushın', 'For {d}', '{d} uchun', 'На {d}'),
    given: L('{d} berilgen', 'given {d}', '{d} berilgan', 'задано {d}'),
    none: L('Tapsırma jazılmaǵan', 'No homework noted', 'Vazifa yozilmagan', 'Задание не записано'),
    nojournal: L('PIIMA jurnalında tabılmadı', 'Not found in the PIIMA journal', 'PIIMA jurnalida topilmadi', 'Нет в журнале PIIMA'),
    other: L('Basqa pánlerden (sońǵı 7 kún)', 'Other subjects (last 7 days)', 'Boshqa fanlardan (oxirgi 7 kun)', 'Другие предметы (последние 7 дней)'),
    nolessons: L('Bul kúni sabaq joq.', 'No lessons on this day.', 'Bu kuni dars yo‘q.', 'В этот день уроков нет.'),
    empty: L('Sońǵı 7 kúnde tapsırma jazılmaǵan.', 'No homework noted in the last 7 days.', 'Oxirgi 7 kunda vazifa yozilmagan.', 'За последние 7 дней заданий не записано.'),
    src: L('PIIMA jurnalınan, kúnine 2 ret jańalanadı. Anıq bolmasa — muǵallimnen soráń.', 'From the PIIMA journal, updated twice a day. If unsure, ask your teacher.', 'PIIMA jurnalidan, kuniga 2 marta yangilanadi. Aniq bo‘lmasa — o‘qituvchidan so‘rang.', 'Из журнала PIIMA, обновляется 2 раза в день. Если неясно — уточните у учителя.'),
    journal: L('Jurnal', 'Journal', 'Jurnal', 'Журнал'),
    wd: [L('Ekshembi', 'Sunday', 'Yakshanba', 'Воскресенье'), L('Dúyshembi', 'Monday', 'Dushanba', 'Понедельник'), L('Siyshembi', 'Tuesday', 'Seshanba', 'Вторник'),
         L('Sárshembi', 'Wednesday', 'Chorshanba', 'Среда'), L('Piyshembi', 'Thursday', 'Payshanba', 'Четверг'), L('Juma', 'Friday', 'Juma', 'Пятница'), L('Shembi', 'Saturday', 'Shanba', 'Суббота')]
  };
  const f = (s, o) => String(s).replace(/\{(\w+)\}/g, (_, k) => (o[k] ?? ''));
  const dOf = (day) => new Date(day + 'T00:00:00');
  const dayLabel = (day) => T.wd[dOf(day).getDay()] + ', ' + fmtDate(dOf(day));
  const short = (day) => fmtDate(dOf(day));

  function itemHtml(x, withSubject) {
    return `<div class="hwk-it">${withSubject ? `<b class="hwk-sj">${esc(x.subject)}</b>` : ''}
      ${x.hw ? `<span class="hwk-tx">${esc(x.hw)}</span>` : `<span class="hwk-tx muted">${esc(T.none)}</span>`}
      ${x.date ? `<small class="muted hwk-dt">${esc(f(T.given, { d: short(x.date) }))}</small>` : ''}</div>`;
  }

  async function load() {
    const { data: { session } } = await sb.auth.getSession();
    if (!session) return;
    const me = (typeof CURRENT_PROFILE !== 'undefined' && CURRENT_PROFILE) || (await getMe())?.profile;
    if (!me || me.role !== 'student') return;
    const p = await sb.from('pj_students').select('piima_id, class_id, group_no');
    if (p.error || !(p.data || []).length) return;              // not linked to the journal yet: no card
    const cid = p.data[0].class_id, grp = p.data[0].group_no;
    const j = await sb.from('pj_journals').select('id, subject, group_no').eq('class_id', cid);
    if (j.error) return;
    const js = (j.data || []).filter(x => !x.group_no || !grp || x.group_no === grp);
    if (!js.length) return;
    const today = localDay();
    const l = await sb.from('pj_lessons').select('journal_id, date, lesson_no, homework')
      .in('journal_id', js.map(x => x.id)).gte('date', localDay(-45)).lte('date', today).limit(5000);
    if (l.error) return;

    // timetable for the target day (optional: without it the card shows recent homework only)
    let D = null;
    try { D = await fetch('data/timetable.json', { cache: 'no-cache' }).then(x => (x.ok ? x.json() : null)); } catch {}
    let day = null, tt = [], hasTT = false;
    if (D && D.classes && typeof TODAY !== 'undefined') {
      day = HWK.target(today, new Date().getHours(), d => TODAY.dayInfo(D, d).school, d => TODAY.nextSchoolDay(D, d));
      if (day && me.class_name && D.classes[me.class_name]) {
        hasTT = true;
        TODAY.classDay(D, me.class_name, day, []).forEach(x => { if (!x.cancel) x.items.forEach(it => it.s && tt.push(it.s)); });
      }
    }
    const r = HWK.build(js, l.data || [], today, tt);
    const subjName = (k) => (D && D.subj && D.subj[k] ? D.subj[k][LI] : k);
    const tm = day && day === localDay(1), td = day === today;
    const head = !hasTT ? '' : f(td ? T.for_today : tm ? T.for_tm : T.for_day, { d: dayLabel(day) });
    const dueHtml = !hasTT ? '' : r.due.length ? `<ol class="hwk-list">${r.due.map(g => `<li class="hwk-row">
        <span class="hwk-k">${esc(subjName(g.key))}</span>
        <span class="hwk-b">${g.items.length ? g.items.map(x => itemHtml(x, g.items.length > 1)).join('') : `<span class="muted small">${esc(T.nojournal)}</span>`}</span></li>`).join('')}</ol>`
      : `<p class="muted">${esc(T.nolessons)}</p>`;
    const otherHtml = r.other.length ? (hasTT
      ? `<details class="hwk-more"><summary>${esc(T.other)} · ${r.other.length}</summary>${r.other.map(x => itemHtml(x, true)).join('')}</details>`
      : `<div class="hwk-plain">${r.other.map(x => itemHtml(x, true)).join('')}</div>`)
      : (!hasTT ? `<p class="muted">${esc(T.empty)}</p>` : '');
    box.innerHTML = `<div class="card-h"><h2><span class="ic">${icon('book', 18)}</span> ${esc(T.h)}</h2>
        <a class="btn ghost sm" href="journal.html">${esc(T.journal)} →</a></div>
      ${head ? `<p class="ttd-sub muted small">${esc(head)}</p>` : ''}${dueHtml}${otherHtml}
      <p class="hwk-src muted small">${esc(T.src)}</p>`;
    box.hidden = false;
  }
  load().catch(e => console.warn('homework card', e));
})();
