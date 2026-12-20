// Dashboard card "New grades" (dashboard.html, #ngCard), students only, when FEATURES.journal is on.
// Data: the PIIMA journal copy (sql/86): pj_students → pj_journals of the class → pj_lessons of the last 30 days →
// the student's own pj_marks (RLS: own marks only). Marks have no time of their own, so "new" = a grade this browser
// has not shown before: the shown ones are kept in localStorage `kq-ng-<user id>` (lesson id + grade).
// Pure logic in NGR (tested in Node: portal/tests/unit/grades_new_test.js); page code below it.
var NGR = (function () {
  // marks: [{ lesson_id, grade }] (grade text), lessons: { id: { date, subject, max } }
  // → [{ key, lesson, date, subject, grade, max, ten }] with a number grade only, newest first
  function list(marks, lessons) {
    var out = [];
    (marks || []).forEach(function (m) {
      var l = lessons[m.lesson_id];
      var g = parseFloat(String(m.grade == null ? '' : m.grade).replace(',', '.'));
      if (!l || !isFinite(g)) return;
      var max = +l.max || 10;
      out.push({ key: m.lesson_id + ':' + g, lesson: m.lesson_id, date: l.date, subject: l.subject, grade: g, max: max,
        ten: Math.round(g / max * 100) / 10 });
    });
    return out.sort(function (a, b) { return a.date < b.date ? 1 : a.date > b.date ? -1 : b.lesson - a.lesson; });
  }

  // saved: { seen: [keys], fresh: [keys], day } or null; today: 'YYYY-MM-DD'
  // grades found today stay "new" for the rest of the day (reloading does not empty the card).
  // first visit: nothing counts as new (the card shows the last week's grades instead), later: what was not seen before.
  // → { fresh: [items], first: bool, save: new saved object }
  function diff(saved, items, today) {
    var all = items.map(function (x) { return x.key; });
    if (!saved || !Array.isArray(saved.seen)) {
      return { fresh: [], first: true, save: { seen: all, fresh: [], day: today } };
    }
    var seen = {}; saved.seen.forEach(function (k) { seen[k] = 1; });
    var keep = saved.day === today ? (saved.fresh || []) : [];
    var isNew = {}; keep.forEach(function (k) { isNew[k] = 1; });
    items.forEach(function (x) { if (!seen[x.key]) isNew[x.key] = 1; });
    var fresh = items.filter(function (x) { return isNew[x.key]; });
    return { fresh: fresh, first: false, save: { seen: all, fresh: fresh.map(function (x) { return x.key; }), day: today } };
  }

  // the colour band on a 10-point scale (same feel as the journal page)
  function band(ten) { return ten >= 8.5 ? 'hi' : ten >= 6 ? 'mid' : 'lo'; }
  return { list: list, diff: diff, band: band };
})();
if (typeof module !== 'undefined') module.exports = NGR;

(function () {
  if (typeof document === 'undefined') return;
  const box = document.getElementById('ngCard');
  if (!box || typeof sb === 'undefined' || typeof FEATURES === 'undefined' || !FEATURES.journal) return;
  const L = (kaa, en, uz, ru) => ({ kaa, en, uz, ru })[LANG] ?? en;
  const T = {
    h: L('Jańa bahalar', 'New grades', 'Yangi baholar', 'Новые оценки'),
    since: L('Sońǵı kiriwińizden beri', 'Since your last visit', 'Oxirgi kirishingizdan beri', 'С вашего прошлого входа'),
    week: L('Sońǵı 7 kúndegi bahalarıńız', 'Your grades from the last 7 days', 'Oxirgi 7 kundagi baholaringiz', 'Ваши оценки за последние 7 дней'),
    none: L('Sońǵı kiriwińizden beri jańa baha joq.', 'No new grades since your last visit.', 'Oxirgi kirishingizdan beri yangi baho yo‘q.', 'С прошлого входа новых оценок нет.'),
    journal: L('Jurnal', 'Journal', 'Jurnal', 'Журнал'),
    more: L('jáne {n}', '{n} more', 'yana {n}', 'ещё {n}'),
    src: L('PIIMA jurnalınan, kúnine 2 ret jańalanadı.', 'From the PIIMA journal, updated twice a day.', 'PIIMA jurnalidan, kuniga 2 marta yangilanadi.', 'Из журнала PIIMA, обновляется 2 раза в день.')
  };
  const SHOW = 8;
  const dOf = (day) => new Date(day + 'T00:00:00');
  const row = (x) => `<li><span class="ngr-g ngr-${NGR.band(x.ten)}">${esc(String(x.grade))}${x.max !== 10 ? `<small>/${x.max}</small>` : ''}</span>
    <span class="ngr-s">${esc(x.subject)}</span><small class="muted">${esc(fmtDate(dOf(x.date)))}</small></li>`;

  async function load() {
    const { data: { session } } = await sb.auth.getSession();
    if (!session) return;
    const me = (typeof CURRENT_PROFILE !== 'undefined' && CURRENT_PROFILE) || (await getMe())?.profile;
    if (!me || me.role !== 'student') return;
    const p = await sb.from('pj_students').select('piima_id, class_id, group_no');
    if (p.error || !(p.data || []).length) return;              // not linked to the journal yet: no card
    const pid = p.data[0].piima_id, cid = p.data[0].class_id, grp = p.data[0].group_no;
    const j = await sb.from('pj_journals').select('id, subject, group_no').eq('class_id', cid);
    if (j.error) return;
    const js = (j.data || []).filter(x => !x.group_no || !grp || x.group_no === grp);
    if (!js.length) return;
    const subj = Object.fromEntries(js.map(x => [x.id, x.subject]));
    const today = localDay();
    const l = await sb.from('pj_lessons').select('id, journal_id, date, max_score')
      .in('journal_id', js.map(x => x.id)).gte('date', localDay(-30)).lte('date', today).limit(5000);
    if (l.error || !(l.data || []).length) return;
    const lessons = {};
    l.data.forEach(x => { lessons[x.id] = { date: x.date, subject: subj[x.journal_id] || '', max: x.max_score }; });
    const ids = Object.keys(lessons).map(Number), marks = [];
    for (let i = 0; i < ids.length; i += 150) {                  // pieces of 150 ids (long addresses fail)
      const m = await sb.from('pj_marks').select('lesson_id, grade').eq('piima_student_id', pid).in('lesson_id', ids.slice(i, i + 150)).not('grade', 'is', null);
      if (m.error) return;
      marks.push(...(m.data || []));
    }
    const items = NGR.list(marks, lessons);
    const key = 'kq-ng-' + session.user.id;
    let saved = null; try { saved = JSON.parse(localStorage.getItem(key) || 'null'); } catch {}
    const r = NGR.diff(saved, items, today);
    try { localStorage.setItem(key, JSON.stringify(r.save)); } catch {}
    const week = r.first ? items.filter(x => x.date >= localDay(-7)) : [];
    const shown = r.first ? week : r.fresh;
    if (r.first && !shown.length) return;                        // first visit and nothing this week: no card
    box.innerHTML = `<div class="card-h"><h2><span class="ic">${icon('star', 18)}</span> ${esc(T.h)}</h2>
        ${shown.length && !r.first ? `<span class="badge new">${shown.length}</span>` : ''}
        <a class="btn ghost sm" href="journal.html">${esc(T.journal)} →</a></div>
      <p class="ngr-sub muted small">${esc(r.first ? T.week : T.since)}</p>` +
      (shown.length ? `<ul class="ngr-list">${shown.slice(0, SHOW).map(row).join('')}</ul>` +
        (shown.length > SHOW ? `<p class="muted small"><a href="journal.html">${esc(T.more.replace('{n}', shown.length - SHOW))}</a></p>` : '')
        : `<p class="muted">${esc(T.none)}</p>`) +
      `<p class="muted small ngr-src">${esc(T.src)}</p>`;
    box.classList.toggle('ngr-quiet', !shown.length);
    box.hidden = false;
  }
  load().catch(e => console.warn('new grades card', e));
})();
