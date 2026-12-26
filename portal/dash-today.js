// Dashboard card "Today's lessons" (dashboard.html, #todayCard).
// Students: their class's lessons. Teachers and admins with a teacher page: their own lessons (class + subject).
// Data: data/timetable.json (made by the site build, _src/portal_data.py build_timetable: lessons, subject names,
// teacher pages, bell times, school calendar) and tc_changes() (single-day changes, sql/212; spare: /changes.json), read fresh.
// Outside lesson time it shows the next school day; weekends, holidays and days off come from the calendar.
// Pure logic is in TODAY (also loaded by Node in portal/tests/unit/today_test.js); page code below it.
var TODAY = (function () {
  var K = ['mon', 'tue', 'wed', 'thu', 'fri'];
  var mins = function (hm) { var a = String(hm).split(':'); return (+a[0]) * 60 + (+a[1]); };
  var iso = function (d) { return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2); };
  var parse = function (s) { var a = s.split('-'); return new Date(+a[0], +a[1] - 1, +a[2]); };

  // what kind of day: { school: bool, why: 'weekend' | 'break' | 'off' | 'summer', name: [4 langs] }
  function dayInfo(D, day) {
    var d = parse(day), wd = d.getDay(), cal = D.cal || {};
    var br = (cal.breaks || []).find(function (b) { return day >= b[1] && day <= b[2]; });
    if (br) return { school: false, why: 'break', name: br[3], until: br[2] };
    var off = (cal.off || []).find(function (o) { return o[0] === day; });
    if (off) return { school: false, why: 'off', name: off[1] };
    if (wd === 0 || wd === 6) return { school: false, why: 'weekend' };
    var terms = cal.terms || [];
    if (terms.length && !terms.some(function (t) { return day >= t[1] && day <= t[2]; })) return { school: false, why: 'summer' };
    return { school: true };
  }
  function addDays(day, n) { var d = parse(day); d.setDate(d.getDate() + n); return iso(d); }
  function nextSchoolDay(D, day) {   // the first school day AFTER day, up to 120 days ahead
    for (var i = 1; i <= 120; i++) { var x = addDays(day, i); if (dayInfo(D, x).school) return x; }
    return null;
  }

  // lessons of one class on one day, with that day's changes: [{ p, items: [{ s, t, sub }], cancel, add, moved }]
  function classDay(D, cls, day, changes) {
    var c = (D.classes || {})[cls], k = K[parse(day).getDay() - 1];
    var base = (c && k && c[k]) || {}, out = {};
    Object.keys(base).forEach(function (p) {
      out[p] = { p: +p, items: base[p].map(function (x) { return { s: x[0], t: x[1] }; }) };
    });
    var ch = (changes || []).filter(function (x) { return x.d === day; });
    ch.forEach(function (x) {
      if (x.c !== cls) return;
      var L = out[String(x.p)];
      if (x.k === 'sub' && L) {
        L.items.forEach(function (it) {
          if (!x.o || it.t === x.o || L.items.length === 1) { it.was = it.t; it.t = x.t; it.sub = true; if (x.s) it.s = x.s; }
        });
        if (x.n) L.note = x.n;
      } else if (x.k === 'cancel' && L) { L.cancel = true; if (x.n) L.note = x.n; }
      else if (x.k === 'add') { out[String(x.p)] = { p: +x.p, items: [{ s: x.s, t: x.t || '' }], add: true, note: x.n || '' }; }
      else if (x.k === 'move' && L) {
        var to = String(x.q); out[to] = { p: +x.q, items: L.items, moved: +x.p, note: x.n || '' };
        if (to !== String(x.p)) delete out[String(x.p)];
      }
    });
    // a teacher away all day with no substitute: the lesson is marked
    ch.filter(function (x) { return x.k === 'away'; }).forEach(function (x) {
      Object.keys(out).forEach(function (p) { out[p].items.forEach(function (it) { if (it.t === x.t && !it.sub) it.away = true; }); });
    });
    return Object.keys(out).map(function (p) { return out[p]; }).sort(function (a, b) { return a.p - b.p; });
  }

  // one teacher's lessons on one day (by the timetable name, e.g. "Mamutova Z"), changes included
  function teacherDay(D, tname, day, changes) {
    var rows = {};
    Object.keys(D.classes || {}).forEach(function (cls) {
      classDay(D, cls, day, changes).forEach(function (L) {
        L.items.forEach(function (it) {
          if (it.t !== tname || L.cancel) return;
          var r = rows[L.p] || (rows[L.p] = { p: L.p, items: [] });
          r.items.push({ s: it.s, cls: cls, sub: it.sub, add: L.add, moved: L.moved });
        });
      });
    });
    // lessons this teacher gave away to a substitute today (shown as "substitute")
    (changes || []).filter(function (x) { return x.d === day && x.k === 'sub' && x.o === tname; }).forEach(function (x) {
      var r = rows[x.p] || (rows[x.p] = { p: x.p, items: [] });
      r.items.push({ s: x.s || '', cls: x.c, given: x.t });
    });
    return Object.keys(rows).map(function (p) { return rows[p]; }).sort(function (a, b) { return a.p - b.p; });
  }

  // which day to show and where we are in it. now = Date. Returns { day, info, when: 'today'|'next', state }
  // state per lesson: 'done' | 'now' | 'next' | 'later'
  function pick(D, lessonsOf, now) {
    var today = iso(now), m = now.getHours() * 60 + now.getMinutes();
    var info = dayInfo(D, today), bells = D.bells || [];
    var endOf = function (L) { var last = L.filter(function (x) { return !x.cancel; }).pop(); return last && bells[last.p - 1] ? mins(bells[last.p - 1][1]) : 0; };
    if (info.school) {
      var L0 = lessonsOf(today);
      if (L0.length && m < endOf(L0)) return { day: today, when: 'today', info: info, lessons: mark(L0, bells, m) };
    }
    var nd = nextSchoolDay(D, today);
    if (!nd) return { day: null, when: 'none', info: info, lessons: [] };
    return { day: nd, when: 'next', info: info, today: today, lessons: lessonsOf(nd).map(function (x) { x.state = 'later'; return x; }) };
  }
  function mark(L, bells, m) {
    var seenNext = false;
    L.forEach(function (x) {
      var b = bells[x.p - 1]; if (!b) { x.state = 'later'; return; }
      var a = mins(b[0]), e = mins(b[1]);
      if (m >= e) x.state = 'done';
      else if (m >= a) { x.state = 'now'; x.left = e - m; x.pct = Math.round((m - a) / (e - a) * 100); }
      else if (!seenNext && !x.cancel) { x.state = 'next'; x.inMin = a - m; seenNext = true; }
      else x.state = 'later';
    });
    if (L.some(function (x) { return x.state === 'now'; })) L.forEach(function (x) { if (x.state === 'next') { x.state = 'later'; delete x.inMin; } });
    return L;
  }
  return { dayInfo: dayInfo, nextSchoolDay: nextSchoolDay, classDay: classDay, teacherDay: teacherDay, pick: pick, iso: iso, mins: mins };
})();
if (typeof module !== 'undefined') module.exports = TODAY;

(function () {
  if (typeof document === 'undefined') return;
  const box = document.getElementById('todayCard');
  if (!box || typeof sb === 'undefined') return;
  const L = (kaa, en, uz, ru) => ({ kaa, en, uz, ru })[LANG] ?? en;
  const LI = { kaa: 0, en: 1, uz: 2, ru: 3 }[LANG] ?? 0;
  const T = {
    h_today: L('Búgingi sabaqlar', 'Today’s lessons', 'Bugungi darslar', 'Уроки сегодня'),
    h_mine: L('Búgingi sabaqlarım', 'My lessons today', 'Bugungi darslarim', 'Мои уроки сегодня'),
    h_next: L('Keyingi sabaq kúni', 'Next school day', 'Keyingi o‘quv kuni', 'Следующий учебный день'),
    tomorrow: L('Erteń', 'Tomorrow', 'Ertaga', 'Завтра'),
    week: L('Hápte kestesi', 'Week timetable', 'Haftalik jadval', 'Расписание на неделю'),
    now: L('Házir', 'Now', 'Hozir', 'Сейчас'),
    left: L('{n} min qaldı', '{n} min left', '{n} daq qoldi', 'осталось {n} мин'),
    inmin: L('{n} minuttan keyin', 'in {n} min', '{n} daqiqadan keyin', 'через {n} мин'),
    sub: L('Almastırıw', 'Substitute', 'O‘rinbosar', 'Замена'),
    was: L('ornına', 'instead of', 'o‘rniga', 'вместо'),
    cancel: L('Sabaq bolmaydı', 'No lesson', 'Dars bo‘lmaydi', 'Урока не будет'),
    add: L('Qosımsha sabaq', 'Extra lesson', 'Qo‘shimcha dars', 'Дополнительный урок'),
    moved: L('{n}-sabaqtan kóshirildi', 'moved from lesson {n}', '{n}-darsdan ko‘chirildi', 'перенесён с {n}-го урока'),
    away: L('muǵallim joq', 'teacher away', 'o‘qituvchi yo‘q', 'учителя нет'),
    given: L('{t} ótedi', '{t} covers it', '{t} o‘tadi', 'ведёт {t}'),
    weekend: L('Dem alıs kúni', 'Day off', 'Dam olish kuni', 'Выходной'),
    holiday_until: L('{n} · {d} shekem', '{n} · until {d}', '{n} · {d} gacha', '{n} · до {d}'),
    summer: L('Oqıw jılı tamamlandı', 'The school year is over', 'O‘quv yili tugadi', 'Учебный год закончен'),
    nolessons: L('Bul kúni sabaq joq.', 'No lessons on this day.', 'Bu kuni dars yo‘q.', 'В этот день уроков нет.'),
    done_all: L('Búgingi sabaqlar tamamlandı', 'Today’s lessons are over', 'Bugungi darslar tugadi', 'Уроки на сегодня закончились'),
    changed: L('Kestede ózgeris bar', 'Timetable changes', 'Jadvalda o‘zgarish bor', 'Есть изменения в расписании'),
    lesson: L('{n}-sabaq', 'Lesson {n}', '{n}-dars', '{n}-й урок'),
    noclass: L('Klassıńız belgisiz: profilińizde klasstı kórsetiń.', 'Your class is not known: set it in your profile.', 'Sinfingiz noma’lum: profilingizda sinfni ko‘rsating.', 'Класс не указан: укажите его в профиле.'),
    wd: [L('Ekshembi', 'Sunday', 'Yakshanba', 'Воскресенье'), L('Dúyshembi', 'Monday', 'Dushanba', 'Понедельник'), L('Siyshembi', 'Tuesday', 'Seshanba', 'Вторник'),
         L('Sárshembi', 'Wednesday', 'Chorshanba', 'Среда'), L('Piyshembi', 'Thursday', 'Payshanba', 'Четверг'), L('Juma', 'Friday', 'Juma', 'Пятница'), L('Shembi', 'Saturday', 'Shanba', 'Суббота')]
  };
  const f = (s, o) => String(s).replace(/\{(\w+)\}/g, (_, k) => (o[k] ?? ''));
  const siteTT = (LANG === 'kaa' ? '' : '/' + LANG) + '/timetable/';
  const dayLabel = (day) => { const d = new Date(day + 'T00:00:00'); return T.wd[d.getDay()] + ', ' + fmtDate(d); };

  let D = null, CH = [], who = null, timer = null;

  function lessonsOf(day) {
    return who.kind === 'class' ? TODAY.classDay(D, who.cls, day, CH) : TODAY.teacherDay(D, who.t, day, CH);
  }
  const subjName = (s) => (D.subj[s] ? D.subj[s][LI] : s);
  const subjCol = (s) => (D.subj[s] ? D.subj[s][4] : '#0b7a8f');
  const tLink = (tn) => {
    const x = D.teachers[tn];
    return x ? `<a href="teacher.html?s=${encodeURIComponent(x[0])}">${esc(x[1][LI])}</a>` : esc(tn || '');
  };

  function row(x) {
    const b = D.bells[x.p - 1] || ['', ''];
    const first = x.items[0] || { s: '' };
    const flags = [];
    if (x.cancel) flags.push(`<span class="ttd-flag x">${esc(T.cancel)}</span>`);
    if (x.add) flags.push(`<span class="ttd-flag a">${esc(T.add)}</span>`);
    if (x.moved) flags.push(`<span class="ttd-flag a">${esc(f(T.moved, { n: x.moved }))}</span>`);
    let who2;
    if (who.kind === 'class') {
      who2 = x.items.map(it => `${it.sub ? `<span class="ttd-flag a">${esc(T.sub)}</span> ` : ''}${tLink(it.t)}${it.sub && it.was ? ` <small class="muted">(${esc(T.was)} ${esc(D.teachers[it.was] ? D.teachers[it.was][1][LI] : it.was)})</small>` : ''}${it.away ? ` <span class="ttd-flag x">${esc(T.away)}</span>` : ''}`).join(' · ');
    } else {
      who2 = x.items.map(it => `<b>${esc(it.cls)}</b>${it.given ? ` <span class="ttd-flag x">${esc(f(T.given, { t: D.teachers[it.given] ? D.teachers[it.given][1][LI] : it.given }))}</span>` : ''}${it.sub ? ` <span class="ttd-flag a">${esc(T.sub)}</span>` : ''}`).join(' · ');
    }
    const subjects = [...new Set(x.items.map(it => it.s).filter(Boolean))];
    const status = x.state === 'now' ? `<span class="ttd-now">${esc(T.now)} · ${esc(f(T.left, { n: x.left }))}</span>`
      : x.state === 'next' ? `<span class="ttd-soon">${esc(f(T.inmin, { n: x.inMin }))}</span>` : '';
    return `<li class="ttd-row ${x.state || ''}${x.cancel ? ' cancel' : ''}" style="--sc:${esc(subjCol(first.s))}">
      <span class="ttd-p"><b>${x.p}</b><small>${esc(b[0])}–${esc(b[1])}</small></span>
      <span class="ttd-b"><span class="ttd-s">${esc(subjects.map(subjName).join(' / ') || '—')}</span>
        <span class="ttd-t small">${who2}</span>${flags.length || status ? `<span class="ttd-fl">${status}${flags.join('')}</span>` : ''}
        ${x.note ? `<small class="muted">${esc(x.note)}</small>` : ''}
        ${x.state === 'now' ? `<span class="ttd-bar"><i style="width:${x.pct}%"></i></span>` : ''}</span></li>`;
  }

  function draw() {
    const r = TODAY.pick(D, lessonsOf, new Date());
    let head = who.kind === 'class' ? T.h_today : T.h_mine, sub = '', note = '';
    if (r.when === 'today') sub = dayLabel(r.day) + (who.kind === 'class' ? ' · ' + who.cls : '');
    else if (r.when === 'next') {
      head = T.h_next;
      const t1 = new Date(r.today + 'T00:00:00'); t1.setDate(t1.getDate() + 1);
      const tm = TODAY.iso(t1) === r.day;
      sub = (tm ? T.tomorrow + ' · ' : '') + dayLabel(r.day) + (who.kind === 'class' ? ' · ' + who.cls : '');
      const i = r.info;
      if (i.why === 'break') note = f(T.holiday_until, { n: i.name[LI], d: fmtDate(new Date(i.until + 'T00:00:00')) });
      else if (i.why === 'off') note = i.name[LI];
      else if (i.why === 'summer') note = T.summer;
      else if (i.why === 'weekend') note = T.weekend;
      else note = T.done_all;
    }
    const changed = r.lessons.some(x => x.cancel || x.add || x.moved || x.items.some(it => it.sub || it.away || it.given));
    box.innerHTML = `<div class="card-h"><h2><span class="ic">${icon('calendar', 18)}</span> ${esc(head)}</h2>
        <a class="btn ghost sm" href="${esc(siteTT)}">${esc(T.week)} →</a></div>
      <p class="ttd-sub muted small">${esc(sub)}${changed ? ` · <b class="ttd-chg">${esc(T.changed)}</b>` : ''}</p>
      ${note ? `<p class="ttd-note">${esc(note)}</p>` : ''}
      ${r.lessons.length ? `<ol class="ttd-list">${r.lessons.map(row).join('')}</ol>` : `<p class="muted">${esc(T.nolessons)}</p>`}`;
    box.hidden = false;
  }

  async function load() {
    const { data: { session } } = await sb.auth.getSession();
    if (!session) return;
    const me = (typeof CURRENT_PROFILE !== 'undefined' && CURRENT_PROFILE) || (await getMe())?.profile;
    if (!me || !isMember(me)) return;
    const [d, c] = await Promise.all([
      fetch('data/timetable.json', { cache: 'no-cache' }).then(x => (x.ok ? x.json() : null)).catch(() => null),
      sb.rpc('tc_changes').then(x => (Array.isArray(x.data) ? x.data : Promise.reject(x.error))).catch(() => fetch('/changes.json', { cache: 'no-cache' }).then(x => (x.ok ? x.json() : [])).catch(() => []))   // live (sql/212); the file of the last build = spare
    ]);
    if (!d || !d.classes) return;
    D = d; CH = Array.isArray(c) ? c : [];
    if (me.role === 'student') {
      if (!me.class_name || !D.classes[me.class_name]) { box.innerHTML = `<div class="card-h"><h2><span class="ic">${icon('calendar', 18)}</span> ${esc(T.h_today)}</h2></div><p class="muted">${esc(T.noclass)}</p>`; box.hidden = false; return; }
      who = { kind: 'class', cls: me.class_name };
    } else {
      // staff: own lessons, through the teacher page joined to this account
      const { data: tr } = await sb.from('teachers').select('slug').eq('profile_id', session.user.id).maybeSingle();
      const tn = tr && Object.keys(D.teachers).find(k => D.teachers[k][0] === tr.slug);
      if (!tn) return;   // no lessons in the timetable (e.g. director, office staff): no card
      who = { kind: 'teacher', t: tn };
    }
    draw();
    clearInterval(timer);
    timer = setInterval(() => { if (!document.hidden) draw(); }, 30000);   // keeps "now" and the minutes fresh
    document.addEventListener('visibilitychange', () => { if (!document.hidden) draw(); });
  }
  load().catch(e => console.warn('today card', e));
})();
