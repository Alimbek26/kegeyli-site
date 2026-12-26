// Timetable page (timetable.html, design round 3, no SQL): the week of one class or one teacher.
// Data: data/timetable.json (made by the site build, _src/portal_data.py) + tc_changes() (single-day changes, sql/212; spare: /changes.json), the same
// files and rules as the dashboard card "Today's lessons" (TODAY in dash-today.js: classDay, teacherDay, dayInfo).
// Opens on the own class (students) or the own lessons (teachers with a teacher page); anybody can look at any class or
// teacher, like on the public website. Address: #c=<class> or #t=<teacher page slug>, + &w=<weeks from now>.
// Labels inside (L), styles timetable.css (prefix tw-). Wide screens: a week grid; phones: one day at a time.
const $ = (id) => document.getElementById(id);
const Lx = (kaa, en, uz, ru) => ({ kaa, en, uz, ru })[LANG] ?? en;
const LI = { kaa: 0, en: 1, uz: 2, ru: 3 }[LANG] ?? 0;
const T = {
  sub_c: Lx('{c} klass', 'Class {c}', '{c} sinf', '{c} класс'),
  mine: Lx('Meniń sabaqlarım', 'My lessons', 'Mening darslarim', 'Мои уроки'),
  cls: Lx('Klass', 'Class', 'Sinf', 'Класс'), teacher: Lx('Muǵallim', 'Teacher', 'O‘qituvchi', 'Учитель'),
  this_w: Lx('Usı hápte', 'This week', 'Shu hafta', 'Эта неделя'), next_w: Lx('Keyingi hápte', 'Next week', 'Keyingi hafta', 'Следующая неделя'),
  prev: Lx('Aldıńǵı hápte', 'Previous week', 'Oldingi hafta', 'Прошлая неделя'), nxt: Lx('Keyingi hápte', 'Next week', 'Keyingi hafta', 'Следующая неделя'),
  today: Lx('Búgin', 'Today', 'Bugun', 'Сегодня'), now: Lx('Házir', 'Now', 'Hozir', 'Сейчас'),
  sub: Lx('Almastırıw', 'Substitute', 'O‘rinbosar', 'Замена'), cancel: Lx('Sabaq bolmaydı', 'No lesson', 'Dars bo‘lmaydi', 'Урока не будет'),
  add: Lx('Qosımsha', 'Extra', 'Qo‘shimcha', 'Доп.'), away: Lx('muǵallim joq', 'teacher away', 'o‘qituvchi yo‘q', 'учителя нет'),
  given: Lx('{t} ótedi', '{t} covers it', '{t} o‘tadi', 'ведёт {t}'),
  free: Lx('Sabaq joq', 'No lessons', 'Dars yo‘q', 'Уроков нет'), weekend: Lx('Dem alıs', 'Day off', 'Dam olish', 'Выходной'),
  summer: Lx('Kanikul', 'Holiday', 'Ta’til', 'Каникулы'),
  none: Lx('Bul muǵallimniń kestede sabaǵı joq.', 'This teacher has no lessons in the timetable.', 'Bu o‘qituvchining jadvalda darsi yo‘q.', 'У этого учителя нет уроков в расписании.'),
  nodata: Lx('Keste ele júklenbedi. Keyinirek qaytadan kóriń.', 'The timetable could not be loaded. Please try again later.', 'Jadval yuklanmadi. Keyinroq qayta urinib ko‘ring.', 'Расписание не загрузилось. Попробуйте позже.'),
  asof: Lx('Keste: {d}', 'Timetable of {d}', 'Jadval: {d}', 'Расписание от {d}'),
  lessons_n: Lx('{n} sabaq', '{n} lessons', '{n} dars', 'уроков: {n}'),
  site: Lx('Saytta ashıw', 'Open on the website', 'Saytda ochish', 'Открыть на сайте'),
  wd: [Lx('Dúy', 'Mon', 'Dush', 'Пн'), Lx('Siy', 'Tue', 'Sesh', 'Вт'), Lx('Sár', 'Wed', 'Chor', 'Ср'), Lx('Piy', 'Thu', 'Pay', 'Чт'), Lx('Juma', 'Fri', 'Jum', 'Пт')],
  wdl: [Lx('Dúyshembi', 'Monday', 'Dushanba', 'Понедельник'), Lx('Siyshembi', 'Tuesday', 'Seshanba', 'Вторник'), Lx('Sárshembi', 'Wednesday', 'Chorshanba', 'Среда'),
        Lx('Piyshembi', 'Thursday', 'Payshanba', 'Четверг'), Lx('Juma', 'Friday', 'Juma', 'Пятница')]
};
const f = (s, o) => String(s).replace(/\{(\w+)\}/g, (_, k) => (o[k] ?? ''));
let D = null, CH = [], WHO = null, MINE = null, WEEK = 0, DAY = null, ME = null;

(async () => {
  ME = await getMe();
  if (!ME) return location.replace('index.html');
  if (!isMember(ME.profile)) return location.replace('dashboard.html');
  fillUser(ME.profile, ME.user);
  $('nav').innerHTML = navHtml('tw_title', ME.profile);
  const [d, c] = await Promise.all([
    fetch('data/timetable.json', { cache: 'no-cache' }).then(x => (x.ok ? x.json() : null)).catch(() => null),
    sb.rpc('tc_changes').then(x => (Array.isArray(x.data) ? x.data : Promise.reject(x.error))).catch(() => fetch('/changes.json', { cache: 'no-cache' }).then(x => (x.ok ? x.json() : [])).catch(() => []))   // live (sql/212); the file of the last build = spare
  ]);
  if (!d || !d.classes) { $('view').innerHTML = `<section class="card">${emptyState('clock', T.nodata)}</section>`; return; }
  D = d; CH = Array.isArray(c) ? c : [];
  // whose timetable is "mine"
  if (ME.profile.role === 'student' && D.classes[ME.profile.class_name]) MINE = { kind: 'class', cls: ME.profile.class_name };
  else if (isStaff(ME.profile)) {
    const { data: tr } = await sb.from('teachers').select('slug').eq('profile_id', ME.user.id).maybeSingle();
    const tn = tr && Object.keys(D.teachers).find(k => D.teachers[k][0] === tr.slug);
    if (tn) MINE = { kind: 'teacher', t: tn };
  }
  fromHash();
  addEventListener('hashchange', () => { fromHash(); draw(); });
  draw();
  setInterval(() => { if (!document.hidden && WEEK === 0) draw(); }, 60000);
})();

function fromHash() {
  const h = new URLSearchParams((location.hash || '').slice(1));
  WEEK = Math.max(-4, Math.min(8, parseInt(h.get('w'), 10) || 0));
  if (h.get('c') && D.classes[h.get('c')]) WHO = { kind: 'class', cls: h.get('c') };
  else if (h.get('t')) { const tn = Object.keys(D.teachers).find(k => D.teachers[k][0] === h.get('t')); WHO = tn ? { kind: 'teacher', t: tn } : null; }
  else WHO = null;
  if (!WHO) WHO = MINE || { kind: 'class', cls: Object.keys(D.classes)[0] };
}
function setHash() {
  const p = new URLSearchParams();
  if (WHO.kind === 'class') p.set('c', WHO.cls); else p.set('t', D.teachers[WHO.t][0]);
  if (WEEK) p.set('w', WEEK);
  history.replaceState(null, '', '#' + p.toString());
}

// Monday … Friday of the shown week (as YYYY-MM-DD)
function weekDays() {
  const now = new Date(), mon = new Date(now.getFullYear(), now.getMonth(), now.getDate());
  mon.setDate(mon.getDate() - ((mon.getDay() + 6) % 7) + WEEK * 7);
  if (WEEK === 0 && now.getDay() === 6 || WEEK === 0 && now.getDay() === 0) mon.setDate(mon.getDate() + 7);   // weekend: show the coming week
  return [0, 1, 2, 3, 4].map(i => { const d = new Date(mon); d.setDate(mon.getDate() + i); return TODAY.iso(d); });
}
const subjName = (s) => (D.subj[s] ? D.subj[s][LI] : s || '—');
const subjCol = (s) => (D.subj[s] ? D.subj[s][4] : '#0b7a8f');
const tName = (tn) => (D.teachers[tn] ? D.teachers[tn][1][LI] : tn || '');
const lessonsOf = (day) => (WHO.kind === 'class' ? TODAY.classDay(D, WHO.cls, day, CH) : TODAY.teacherDay(D, WHO.t, day, CH));

function cell(x, day, today) {
  if (!x) return '<div class="tw-x"></div>';
  const first = x.items[0] || { s: '' };
  const subj = [...new Set(x.items.map(it => it.s).filter(Boolean))].map(subjName).join(' / ');
  const who = WHO.kind === 'class'
    ? x.items.map(it => `${esc(tName(it.t))}${it.sub ? ` <b class="tw-f a">${esc(T.sub)}</b>` : ''}${it.away ? ` <b class="tw-f x">${esc(T.away)}</b>` : ''}`).join('<br>')
    : x.items.map(it => `<a href="#c=${encodeURIComponent(it.cls)}${WEEK ? '&w=' + WEEK : ''}">${esc(it.cls)}</a>${it.given ? ` <b class="tw-f x">${esc(f(T.given, { t: tName(it.given) }))}</b>` : ''}${it.sub ? ` <b class="tw-f a">${esc(T.sub)}</b>` : ''}`).join(' · ');
  const st = day === today ? (TODAY.pick(D, lessonsOf, new Date()).lessons.find(l => l.p === x.p) || {}).state : '';
  return `<div class="tw-l${x.cancel ? ' cancel' : ''}${st === 'now' ? ' now' : ''}${st === 'done' ? ' done' : ''}" style="--sc:${esc(subjCol(first.s))}">
    <b class="tw-s">${esc(subj)}</b><span class="tw-w">${who}</span>
    ${x.cancel ? `<b class="tw-f x">${esc(T.cancel)}</b>` : ''}${x.add ? `<b class="tw-f a">${esc(T.add)}</b>` : ''}
    ${st === 'now' ? `<b class="tw-f now">${esc(T.now)}</b>` : ''}</div>`;
}

function draw() {
  setHash();
  const days = weekDays(), today = TODAY.iso(new Date());
  const per = days.map(d => ({ day: d, info: TODAY.dayInfo(D, d), L: lessonsOf(d) }));
  const maxP = Math.max(0, ...per.map(x => (x.info.school ? x.L : []).reduce((m, l) => Math.max(m, l.p), 0)));
  if (!DAY || !days.includes(DAY)) DAY = days.includes(today) ? today : days[0];
  const mineNow = MINE && WHO.kind === MINE.kind && (WHO.cls || WHO.t) === (MINE.cls || MINE.t);
  $('sub').textContent = WHO.kind === 'class' ? f(T.sub_c, { c: WHO.cls }) : tName(WHO.t);
  const cls = Object.keys(D.classes).sort((a, b) => a.localeCompare(b, 'en', { numeric: true }));
  const tch = Object.keys(D.teachers).sort((a, b) => tName(a).localeCompare(tName(b)));
  const dShort = (d) => new Date(d + 'T00:00:00').toLocaleDateString(({ kaa: 'uz', en: 'en-GB', uz: 'uz', ru: 'ru' })[LANG] || 'en-GB', { day: 'numeric', month: 'short' });
  const why = (i) => (i.why === 'break' || i.why === 'off' ? i.name[LI] : i.why === 'summer' ? T.summer : T.weekend);

  // the week grid (wide screens)
  let grid = `<div class="tw-grid" style="--n:${days.length}"><div class="tw-h tw-corner"></div>` +
    per.map((x, i) => `<div class="tw-h${x.day === today ? ' today' : ''}"><b>${esc(T.wd[i])}</b><small>${esc(dShort(x.day))}</small></div>`).join('');
  for (let p = 1; p <= Math.max(maxP, 1); p++) {
    const b = D.bells[p - 1] || ['', ''];
    grid += `<div class="tw-p" style="grid-row:${p + 1}"><b>${p}</b><small>${esc(b[0])}<br>${esc(b[1])}</small></div>`;
    per.forEach((x, i) => {
      if (!x.info.school) { if (p === 1) grid += `<div class="tw-off" style="grid-row: 2 / span ${Math.max(maxP, 1)}; grid-column: ${i + 2}"><span>${esc(why(x.info))}</span></div>`; return; }
      grid += `<div class="tw-c${x.day === today ? ' today' : ''}" style="grid-row:${p + 1};grid-column:${i + 2}">${cell(x.L.find(l => l.p === p), x.day, today)}</div>`;
    });
  }
  grid += '</div>';

  // one day at a time (phones)
  const dx = per.find(x => x.day === DAY);
  const dayList = !dx.info.school ? emptyState('sun', why(dx.info))
    : !dx.L.length ? emptyState('sun', T.free)
    : `<ol class="tw-list">${dx.L.map(l => { const b = D.bells[l.p - 1] || ['', '']; return `<li><span class="tw-lp"><b>${l.p}</b><small>${esc(b[0])}–${esc(b[1])}</small></span>${cell(l, dx.day, today)}</li>`; }).join('')}</ol>`;

  const total = per.reduce((n, x) => n + (x.info.school ? x.L.filter(l => !l.cancel).length : 0), 0);
  const empty = WHO.kind === 'teacher' && !total && per.every(x => !x.info.school || !x.L.length);
  $('view').innerHTML = `<section class="card tw-bar">
      <div class="tw-pick">
        <label><span>${esc(T.cls)}</span><select id="twC"><option value="">—</option>${cls.map(c => `<option${WHO.kind === 'class' && WHO.cls === c ? ' selected' : ''}>${esc(c)}</option>`).join('')}</select></label>
        <label><span>${esc(T.teacher)}</span><select id="twT"><option value="">—</option>${tch.map(k => `<option value="${esc(D.teachers[k][0])}"${WHO.kind === 'teacher' && WHO.t === k ? ' selected' : ''}>${esc(tName(k))}</option>`).join('')}</select></label>
        ${MINE && !mineNow ? `<button type="button" class="btn ghost sm" data-mine>${icon('user', 15)} ${esc(MINE.kind === 'class' ? f(T.sub_c, { c: MINE.cls }) : T.mine)}</button>` : ''}
      </div>
      <div class="tw-wk">
        <button type="button" class="iconbtn" data-w="-1" aria-label="${esc(T.prev)}" title="${esc(T.prev)}"${WEEK <= -4 ? ' disabled' : ''}>${icon('chevLeft', 18)}</button>
        <b>${esc(WEEK === 0 ? T.this_w : WEEK === 1 ? T.next_w : dShort(days[0]) + ' – ' + dShort(days[4]))}</b>
        <button type="button" class="iconbtn" data-w="1" aria-label="${esc(T.nxt)}" title="${esc(T.nxt)}"${WEEK >= 8 ? ' disabled' : ''}>${icon('chevRight', 18)}</button>
      </div></section>
    <section class="card mt tw-card">
      ${empty ? emptyState('clock', T.none) : `${grid}
      <div class="tw-days" role="tablist">${per.map((x, i) => `<button type="button" role="tab" class="tw-d${x.day === DAY ? ' on' : ''}${x.day === today ? ' today' : ''}${x.info.school ? '' : ' off'}" data-d="${x.day}" aria-selected="${x.day === DAY}"><b>${esc(T.wd[i])}</b><small>${esc(dShort(x.day))}</small></button>`).join('')}</div>
      <div class="tw-one"><h3>${esc(T.wdl[days.indexOf(DAY)])}${DAY === today ? ` · <span class="tw-tod">${esc(T.today)}</span>` : ''}</h3>${dayList}</div>`}
      <p class="muted small tw-foot">${esc(f(T.lessons_n, { n: total }))}${D.date ? ' · ' + esc(f(T.asof, { d: D.date })) : ''} · <a href="${(LANG === 'kaa' ? '' : '/' + LANG) + '/timetable/'}">${esc(T.site)}</a></p>
    </section>`;
}

document.addEventListener('change', (e) => {
  if (e.target.id === 'twC' && e.target.value) { WHO = { kind: 'class', cls: e.target.value }; draw(); }
  if (e.target.id === 'twT' && e.target.value) { const tn = Object.keys(D.teachers).find(k => D.teachers[k][0] === e.target.value); if (tn) { WHO = { kind: 'teacher', t: tn }; draw(); } }
});
document.addEventListener('click', (e) => {
  const w = e.target.closest('[data-w]'); if (w && !w.disabled) { WEEK += +w.dataset.w; DAY = null; return draw(); }
  const d = e.target.closest('[data-d]'); if (d) { DAY = d.dataset.d; return draw(); }
  if (e.target.closest('[data-mine]')) { WHO = MINE; draw(); }
});
