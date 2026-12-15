// Lesson observations: choosing a real lesson for a planned visit (used by observe-plan.js; tested in
// tests/unit/observe_pick_test.js). No page code here: only the timetable (data/timetable.json, made by the site
// build) and dates. A "slot" is one lesson of one teacher: { wd: 1..5 (Mon..Fri), no: lesson number, cls, subj }.
const OPK = (() => {
  const DAYS = ['sun', 'mon', 'tue', 'wed', 'thu', 'fri', 'sat'];
  const CLASS_HOUR = /kelajak|klass saat|sinf soat/i;   // the class teacher's hour: a real lesson is better to observe
  const wdOf = (d) => new Date(d + 'T00:00:00').getDay();
  const iso = (x) => x.getFullYear() + '-' + String(x.getMonth() + 1).padStart(2, '0') + '-' + String(x.getDate()).padStart(2, '0');
  const addDays = (d, n) => { const x = new Date(d + 'T00:00:00'); x.setDate(x.getDate() + n); return iso(x); };

  // every teacher's lessons of the week: { slug: [slot, ...] } (slugOf: timetable name -> teacher slug or null)
  function index(tt, slugOf) {
    const by = {};
    Object.entries(tt?.classes || {}).forEach(([cls, week]) => Object.entries(week || {}).forEach(([day, lessons]) => {
      const wd = DAYS.indexOf(day); if (wd < 0) return;
      Object.entries(lessons || {}).forEach(([no, list]) => (list || []).forEach(([subj, who]) => {
        const slug = who && slugOf(who); if (!slug) return;
        (by[slug] = by[slug] || []).push({ wd, no: Number(no), cls, subj });
      }));
    }));
    Object.values(by).forEach(l => l.sort((a, b) => a.wd - b.wd || a.no - b.no || a.cls.localeCompare(b.cls, undefined, { numeric: true })));
    return by;
  }
  // why a date is not a school day: null (it is one) | 'weekend' | 'off' | 'break' | 'out' (outside the school year)
  function dayOff(tt, d) {
    const wd = wdOf(d), cal = tt?.cal;
    const taught = Object.values(tt?.classes || {}).some(w => w && w[DAYS[wd]] && Object.keys(w[DAYS[wd]]).length);
    if (!taught) return 'weekend';
    if (!cal) return null;
    if ((cal.off || []).some(([x]) => x === d)) return 'off';
    if ((cal.breaks || []).some(([, a, b]) => a <= d && d <= b)) return 'break';
    if ((cal.terms || []).length && !cal.terms.some(([, a, b]) => a <= d && d <= b)) return 'out';
    return null;
  }
  // the name of the holiday / day off on that date in language index li (0 kaa, 1 en, 2 uz, 3 ru), or ''
  function offName(tt, d, li) {
    const o = (tt?.cal?.off || []).find(([x]) => x === d); if (o) return o[1]?.[li] || '';
    const b = (tt?.cal?.breaks || []).find(([, a, z]) => a <= d && d <= z); return b ? (b[3]?.[li] || '') : '';
  }
  const lessonsOn = (ix, tt, slug, d) => (dayOff(tt, d) ? [] : (ix[slug] || []).filter(s => s.wd === wdOf(d)));
  // the lesson to visit on that day: not at a time the observer is busy; a subject lesson before the class hour
  // (minNo: on the day itself, lessons that have already begun are no use)
  function pick(ix, tt, slug, d, busy, minNo) {
    const free = lessonsOn(ix, tt, slug, d).filter(s => !busy.has(d + '|' + s.no) && (!minNo || s.no >= minNo));
    return free.find(s => !CLASS_HOUR.test(s.subj)) || free[0] || null;
  }
  // the timetable subject of a planned visit (plan rows keep no subject)
  function subjectOf(ix, tt, slug, d, no, cls) {
    const l = (ix[slug] || []).filter(s => s.wd === wdOf(d) && s.no === Number(no));
    return (l.find(s => s.cls === cls) || l[0])?.subj || '';
  }

  // Put visits on real lessons, for ONE observer.
  //   items: [{ key, slug, date? }]  (date = the day planned now; kept when it still works)
  //   o: { today, per (visits a day for moved/new ones), wds (Set of weekdays 1..5 allowed for moved/new ones),
  //        until (last day, optional), busy (Set 'date|lessonNo' of the observer's other visits),
  //        load ({ date: n } of the observer's other visits), horizon (school days to look ahead, default 80),
  //        nowNo (the first lesson of today that has not begun yet; 99 = the school day is over) }
  // Returns { out: [{ key, slug, date, no, cls, subj, moved, why }], left: [items that found no day] }
  //   why: '' | 'missed' | 'off' | 'noday' (no lesson of this teacher that weekday) | 'clash' | 'none' (not in the timetable)
  function arrange(ix, tt, items, o) {
    const busy = new Set(o.busy || []), load = { ...(o.load || {}) }, out = [], wait = [];
    const per = o.per || 2, wds = o.wds || new Set([1, 2, 3, 4, 5]);
    const put = (it, d, s, why) => { if (s) busy.add(d + '|' + s.no); load[d] = (load[d] || 0) + 1;
      out.push({ key: it.key, slug: it.slug, date: d, no: s ? s.no : null, cls: s ? s.cls : null, subj: s ? s.subj : '', moved: !!it.date && it.date !== d, why: why || '' }); };
    // 1) visits whose day still works stay on that day
    items.forEach(it => {
      const known = !!(ix[it.slug] || []).length;
      if (!it.date) return wait.push({ it, why: known ? '' : 'none' });
      if (it.date < o.today) return wait.push({ it, why: 'missed' });
      if (dayOff(tt, it.date)) return wait.push({ it, why: 'off' });
      if (!known) return put(it, it.date, null, 'none');
      const s = pick(ix, tt, it.slug, it.date, busy, it.date === o.today ? o.nowNo : 0);
      if (s) return put(it, it.date, s, '');
      const l = lessonsOn(ix, tt, it.slug, it.date);
      wait.push({ it, why: !l.length ? 'noday' : it.date === o.today && o.nowNo && !l.some(x => x.no >= o.nowNo) ? 'missed' : 'clash' });
    });
    // 2) the others go to the next school days, at most `per` a day, each on a lesson the teacher really has
    let d = addDays(o.today, 1), seen = 0;
    const horizon = o.horizon || 80;
    while (wait.length && seen < horizon && (!o.until || d <= o.until)) {
      if (!dayOff(tt, d) && wds.has(wdOf(d))) {
        seen++;
        for (let i = 0; i < wait.length && (load[d] || 0) < per;) {
          const w = wait[i];
          if (!(ix[w.it.slug] || []).length) { put(w.it, d, null, w.why || 'none'); wait.splice(i, 1); continue; }
          const s = pick(ix, tt, w.it.slug, d, busy);
          if (s) { put(w.it, d, s, w.why); wait.splice(i, 1); } else i++;
        }
      }
      d = addDays(d, 1);
    }
    out.sort((a, b) => (a.date < b.date ? -1 : a.date > b.date ? 1 : (a.no || 9) - (b.no || 9)));
    return { out, left: wait.map(w => w.it) };
  }

  return { DAYS, wdOf, addDays, index, dayOff, offName, lessonsOn, pick, subjectOf, arrange };
})();
if (typeof module !== 'undefined') module.exports = OPK;
