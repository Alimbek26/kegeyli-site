// School calendar page (calendar.html, design round 3, no SQL).
// Incoming letters (sql/180): ix_calendar() adds the dates and open deadlines of letters this person may see (kind 'ix', link to inbox.html).
// What it shows: the school year as one ribbon (terms and holidays), a month grid (holidays, days off, weekends, school
// events) and a "Coming up" list. Data: the school calendar in data/timetable.json (cal: terms, breaks, off — made by the
// site build from _src/schoolcal.py) and the public events list events_public() (sql/09, the same as the website's events/).
// Address: #YYYY-MM (the month shown). Labels inside (L), styles calendar.css (prefix kc-).
const $ = (id) => document.getElementById(id);
const Lx = (kaa, en, uz, ru) => ({ kaa, en, uz, ru })[LANG] ?? en;
const LI = { kaa: 0, en: 1, uz: 2, ru: 3 }[LANG] ?? 0;
const LOC = ({ kaa: 'uz', en: 'en-GB', uz: 'uz', ru: 'ru' })[LANG] || 'en-GB';
const T = {
  year: Lx('Oqıw jılı', 'School year', 'O‘quv yili', 'Учебный год'),
  term: Lx('{n}-chereklik', 'Term {n}', '{n}-chorak', '{n}-я четверть'),
  terms: Lx('Oqıw cherekligi', 'School term', 'O‘quv choragi', 'Четверть'),
  hol: Lx('Kanikul', 'Holiday', 'Ta’til', 'Каникулы'), off: Lx('Dem alıs kúni', 'Day off', 'Dam olish kuni', 'Выходной'),
  ev: Lx('Mektep ilajı', 'School event', 'Maktab tadbiri', 'Школьное мероприятие'), today: Lx('Búgin', 'Today', 'Bugun', 'Сегодня'),
  soon: Lx('Jaqın arada', 'Coming up', 'Yaqinda', 'Скоро'),
  in_n: Lx('{n} kúnnen keyin', 'in {n} days', '{n} kundan keyin', 'через {n} дн.'), tomorrow: Lx('Erteń', 'Tomorrow', 'Ertaga', 'Завтра'),
  starts: Lx('{x} baslanadı', '{x} starts', '{x} boshlanadi', 'начало: {x}'), ends: Lx('{x} tawsıladı', '{x} ends', '{x} tugaydi', 'конец: {x}'),
  back: Lx('Sabaqlar qayta baslanadı', 'Lessons start again', 'Darslar qayta boshlanadi', 'Уроки снова начинаются'),
  left: Lx('Kanikulǵa {n} kún qaldı', '{n} days to the holiday', 'Ta’tilga {n} kun qoldi', 'До каникул {n} дн.'),
  schooldays: Lx('{n} sabaq kúni', '{n} school days', '{n} o‘quv kuni', 'учебных дней: {n}'),
  nothing: Lx('Bul kúni ayrıqsha hesh nárse joq.', 'Nothing special on this day.', 'Bu kuni alohida hech narsa yo‘q.', 'В этот день ничего особенного.'),
  noevents: Lx('Jaqın kúnlerde ilaj joq.', 'Nothing planned for the next weeks.', 'Yaqin kunlarda tadbir yo‘q.', 'В ближайшие недели ничего не запланировано.'),
  nodata: Lx('Kalendar júklenbedi. Keyinirek qaytadan kóriń.', 'The calendar could not be loaded. Please try again later.', 'Taqvim yuklanmadi. Keyinroq qayta urinib ko‘ring.', 'Календарь не загрузился. Попробуйте позже.'),
  prev: Lx('Aldıńǵı ay', 'Previous month', 'Oldingi oy', 'Прошлый месяц'), next: Lx('Keyingi ay', 'Next month', 'Keyingi oy', 'Следующий месяц'),
  ix: Lx('Kelgen xat', 'Incoming letter', 'Kiruvchi xat', 'Входящее письмо'), ixt: Lx('Xat boyınsha múddet', 'Letter deadline', 'Xat bo‘yicha muddat', 'Срок по письму'),
  more: Lx('Ilajlar saytta', 'All events on the website', 'Tadbirlar saytda', 'Все мероприятия на сайте'),
  wd: [Lx('Dú', 'Mo', 'Du', 'Пн'), Lx('Si', 'Tu', 'Se', 'Вт'), Lx('Sá', 'We', 'Ch', 'Ср'), Lx('Pi', 'Th', 'Pa', 'Чт'), Lx('Ju', 'Fr', 'Ju', 'Пт'), Lx('Sh', 'Sa', 'Sh', 'Сб'), Lx('Ek', 'Su', 'Ya', 'Вс')]
};
const f = (s, o) => String(s).replace(/\{(\w+)\}/g, (_, k) => (o[k] ?? ''));
const iso = (d) => TODAY.iso(d);
const day0 = (s) => new Date(s + 'T00:00:00');
const add = (s, n) => { const d = day0(s); d.setDate(d.getDate() + n); return iso(d); };
const diff = (a, b) => Math.round((day0(b) - day0(a)) / 864e5);
const tr = (j) => (j && typeof j === 'object' ? j[LANG] || j.kaa || j.en || Object.values(j)[0] : j) || '';
// browsers have no Karakalpak: the names of days and months come from config.js (WEEKDAYS, MONTHS)
const dLong = (s) => { const d = day0(s); return LANG === 'kaa' ? `${WEEKDAYS.kaa[d.getDay()]}, ${d.getDate()}-${MONTHS.kaa[d.getMonth()]}` : d.toLocaleDateString(LOC, { weekday: 'long', day: 'numeric', month: 'long' }); };
const dShort = (s) => day0(s).toLocaleDateString(LOC, { day: 'numeric', month: 'short' });
let D = null, EV = [], IX = [], MONTH = null, PICK = null;   // IX: dates and open deadlines of incoming letters this person may see (sql/180)

(async () => {
  const ME = await getMe();
  if (!ME) return location.replace('index.html');
  if (!isMember(ME.profile)) return location.replace('dashboard.html');
  fillUser(ME.profile, ME.user);
  $('nav').innerHTML = navHtml('kc_title', ME.profile);
  const [d, ev] = await Promise.all([
    fetch('data/timetable.json', { cache: 'no-cache' }).then(x => (x.ok ? x.json() : null)).catch(() => null),
    sb.rpc('events_public').then(r => r.data || []).catch(() => []),
    isStaff(ME.profile) && FEATURES.inbox ? sb.rpc('ix_calendar', { p_from: TODAY.iso(new Date(Date.now() - 60 * 864e5)), p_to: TODAY.iso(new Date(Date.now() + 330 * 864e5)) }).then(r => r.data || []).catch(() => []) : []
  ]).then(([d, ev, ix]) => { IX = Array.isArray(ix) ? ix : []; return [d, ev]; });
  if (!d || !d.cal) { $('view').innerHTML = `<section class="card">${emptyState('calendar', T.nodata)}</section>`; return; }
  D = d; EV = (ev || []).filter(e => e.starts_at && e.status !== 'cancelled');
  const h = (location.hash || '').slice(1);
  MONTH = /^\d{4}-\d{2}$/.test(h) ? h : iso(new Date()).slice(0, 7);
  PICK = iso(new Date());
  draw();
})();

// what is on one day: [{ k: 'break'|'off'|'ev'|'term', label, color?, href? }]
function dayItems(day) {
  const cal = D.cal, out = [];
  const br = cal.breaks.find(b => day >= b[1] && day <= b[2]);
  if (br) out.push({ k: 'break', label: br[3][LI] });
  const off = cal.off.find(o => o[0] === day);
  if (off) out.push({ k: 'off', label: off[1][LI] });
  cal.terms.forEach(t => { if (t[1] === day) out.push({ k: 'term', label: f(T.starts, { x: f(T.term, { n: t[0] }) }) }); if (t[2] === day) out.push({ k: 'term', label: f(T.ends, { x: f(T.term, { n: t[0] }) }) }); });
  EV.forEach(e => {
    const a = iso(new Date(e.starts_at)), b = e.ends_at ? iso(new Date(e.ends_at)) : a;
    if (day >= a && day <= b) out.push({ k: 'ev', label: tr(e.title), color: e.color || '', href: `${LANG === 'kaa' ? '' : '/' + LANG}/events/#e/${encodeURIComponent(e.slug)}`,
      time: day === a ? new Date(e.starts_at).toLocaleTimeString(LOC, { hour: '2-digit', minute: '2-digit' }) : '' });
  });
  IX.forEach(x => { if (day >= x.d && day <= (x.to || x.d)) out.push({ k: 'ix', label: x.what, sub: (x.k === 'task' ? T.ixt : T.ix) + ' № ' + x.no, href: 'inbox.html#l' + x.id }); });
  return out;
}

function ribbon() {
  const cal = D.cal, all = [...cal.terms.map(t => t[1]), ...cal.breaks.map(b => b[2])].sort();
  const a = cal.terms[0][1].slice(0, 7) + '-01', z = all[all.length - 1], len = diff(a, z) + 1, today = iso(new Date());
  const pc = (s) => (diff(a, s) / len * 100).toFixed(2);
  const seg = (s, e, cls, lab) => `<span class="kc-seg ${cls}" style="left:${pc(s)}%;width:${(diff(s, e) + 1) / len * 100}%" title="${esc(lab + ' · ' + dShort(s) + ' – ' + dShort(e))}"><b>${esc(lab)}</b></span>`;
  let h = cal.terms.map(t => seg(t[1], t[2], 'term', f(T.term, { n: t[0] }))).join('') + cal.breaks.map(b => seg(b[1], b[2], 'brk ' + b[0], b[3][LI])).join('');
  if (today >= a && today <= z) h += `<i class="kc-now" style="left:${pc(today)}%"><em>${esc(T.today)}</em></i>`;
  const months = []; for (let d = day0(a); iso(d) <= z; d.setMonth(d.getMonth() + 1)) months.push(`<span style="left:${pc(iso(d))}%">${esc(d.toLocaleDateString(LOC, { month: 'short' }))}</span>`);
  // a line under the ribbon: where we are now
  const tNow = cal.terms.find(t => today >= t[1] && today <= t[2]), bNow = cal.breaks.find(b => today >= b[1] && today <= b[2]);
  let line = '';
  if (bNow) line = `${esc(bNow[3][LI])} · ${esc(T.back)}: <b>${esc(dLong(add(bNow[2], 1)))}</b>`;
  else if (tNow) {
    let n = 0; for (let d = today; d <= tNow[2]; d = add(d, 1)) if (TODAY.dayInfo(D, d).school) n++;
    line = `${esc(f(T.term, { n: tNow[0] }))} · ${esc(f(T.ends, { x: '' }).trim())} <b>${esc(dLong(tNow[2]))}</b> · ${esc(f(T.schooldays, { n }))}`;
  }
  return `<section class="card kc-year"><div class="card-h"><h2><span class="ic">${icon('calendar', 18)}</span> ${esc(T.year)} ${esc(a.slice(0, 4))}–${esc(z.slice(0, 4))}</h2></div>
    <div class="kc-rib">${h}</div><div class="kc-mon">${months.join('')}</div>${line ? `<p class="kc-line">${line}</p>` : ''}</section>`;
}

function month() {
  const [y, m] = MONTH.split('-').map(Number), first = new Date(y, m - 1, 1), today = iso(new Date());
  const start = new Date(first); start.setDate(1 - ((first.getDay() + 6) % 7));
  let cells = '';
  for (let i = 0; i < 42; i++) {
    const d = new Date(start); d.setDate(start.getDate() + i); const s = iso(d);
    if (i >= 35 && d.getMonth() !== m - 1) break;
    const it = dayItems(s), info = TODAY.dayInfo(D, s);
    const cls = ['kc-d', d.getMonth() !== m - 1 ? 'out' : '', s === today ? 'today' : '', s === PICK ? 'pick' : '',
      info.why === 'break' || info.why === 'summer' ? 'brk' : '', info.why === 'off' ? 'off' : '', info.why === 'weekend' ? 'wkd' : ''].filter(Boolean).join(' ');
    const evs = it.filter(x => x.k === 'ev' || x.k === 'off' || x.k === 'term' || x.k === 'ix');
    cells += `<button type="button" class="${cls}" data-day="${s}" aria-label="${esc(dLong(s))}"><span class="kc-n">${d.getDate()}</span>
      ${evs.slice(0, 2).map(x => `<span class="kc-tag ${x.k}"${x.color ? ` style="--ec:${esc(x.color)}"` : ''}>${esc(x.label)}</span>`).join('')}
      ${evs.length > 2 ? `<span class="kc-more">+${evs.length - 2}</span>` : ''}
      <span class="kc-dots">${evs.map(x => `<i class="${x.k}"${x.color ? ` style="--ec:${esc(x.color)}"` : ''}></i>`).join('')}</span></button>`;
  }
  const it = dayItems(PICK), info = TODAY.dayInfo(D, PICK);
  const detail = `<div class="kc-detail"><h3>${esc(dLong(PICK))}${PICK === today ? ` · <span>${esc(T.today)}</span>` : ''}</h3>
    ${it.length ? `<ul>${it.map(x => `<li class="${x.k}"${x.color ? ` style="--ec:${esc(x.color)}"` : ''}><i></i>${x.href ? `<a href="${x.href}">${esc(x.label)}</a>` : esc(x.label)}${x.time ? ` <small>${esc(x.time)}</small>` : ''}${x.sub ? ` <small class="muted">${esc(x.sub)}</small>` : ''}</li>`).join('')}</ul>`
      : `<p class="muted">${esc(info.why === 'weekend' ? T.off : T.nothing)}</p>`}</div>`;
  return `<section class="card mt kc-month"><div class="kc-mh">
      <button type="button" class="iconbtn" data-m="-1" aria-label="${esc(T.prev)}" title="${esc(T.prev)}">${icon('chevLeft', 18)}</button>
      <h2>${esc(LANG === 'kaa' ? `${MONTHS.kaa[m - 1]} ${y}` : first.toLocaleDateString(LOC, { month: 'long', year: 'numeric' }))}</h2>
      <button type="button" class="iconbtn" data-m="1" aria-label="${esc(T.next)}" title="${esc(T.next)}">${icon('chevRight', 18)}</button>
      ${MONTH !== today.slice(0, 7) ? `<button type="button" class="btn ghost sm" data-m="0">${esc(T.today)}</button>` : ''}</div>
    <div class="kc-grid">${T.wd.map((w, i) => `<span class="kc-w${i > 4 ? ' wkd' : ''}">${esc(w)}</span>`).join('')}${cells}</div>
    <div class="kc-legend"><span><i class="term"></i>${esc(T.terms)}</span><span><i class="brk"></i>${esc(T.hol)}</span><span><i class="off"></i>${esc(T.off)}</span><span><i class="ev"></i>${esc(T.ev)}</span>${IX.length ? `<span><i class="ix"></i>${esc(T.ix)}</span>` : ''}</div>
    ${detail}</section>`;
}

function soon() {
  const today = iso(new Date()), end = add(today, 60), out = [];
  D.cal.breaks.forEach(b => { if (b[1] > today && b[1] <= end) out.push({ d: b[1], k: 'break', label: f(T.starts, { x: b[3][LI] }) }); if (b[2] >= today && b[2] < end) out.push({ d: add(b[2], 1), k: 'term', label: T.back }); });
  D.cal.off.forEach(o => { if (o[0] >= today && o[0] <= end) out.push({ d: o[0], k: 'off', label: o[1][LI] }); });
  D.cal.terms.forEach(t => { if (t[2] >= today && t[2] <= end) out.push({ d: t[2], k: 'term', label: f(T.ends, { x: f(T.term, { n: t[0] }) }) }); });
  EV.forEach(e => { const a = iso(new Date(e.starts_at)); if (a >= today && a <= end) out.push({ d: a, k: 'ev', label: tr(e.title), color: e.color, href: `${LANG === 'kaa' ? '' : '/' + LANG}/events/#e/${encodeURIComponent(e.slug)}` }); });
  IX.forEach(x => { if (x.d >= today && x.d <= end) out.push({ d: x.d, k: 'ix', label: x.what, href: 'inbox.html#l' + x.id, sub: (x.k === 'task' ? T.ixt : T.ix) + ' № ' + x.no }); });
  out.sort((a, b) => a.d.localeCompare(b.d));
  const nb = D.cal.breaks.find(b => b[1] > today);
  const cnt = nb && !D.cal.breaks.some(b => today >= b[1] && today <= b[2]) ? diff(today, nb[1]) : null;
  return `<section class="card mt kc-soon"><div class="card-h"><h2><span class="ic">${icon('bell', 18)}</span> ${esc(T.soon)}</h2>
      ${cnt != null ? `<span class="badge kc-cnt">${icon('star', 14)} ${esc(f(T.left, { n: cnt }))}</span>` : ''}</div>
    ${out.length ? `<ol class="kc-list">${out.slice(0, 10).map(x => { const n = diff(today, x.d); return `<li class="${x.k}"${x.color ? ` style="--ec:${esc(x.color)}"` : ''}>
      <span class="kc-date"><b>${day0(x.d).getDate()}</b><small>${esc(day0(x.d).toLocaleDateString(LOC, { month: 'short' }))}</small></span>
      <span class="kc-what">${x.href ? `<a href="${x.href}">${esc(x.label)}</a>` : esc(x.label)}<small>${esc(n === 0 ? T.today : n === 1 ? T.tomorrow : f(T.in_n, { n }))}${x.sub ? ' · ' + esc(x.sub) : ''}</small></span></li>`; }).join('')}</ol>`
      : emptyState('calendar', T.noevents)}
    <p class="small"><a href="${LANG === 'kaa' ? '' : '/' + LANG}/events/">${esc(T.more)} →</a></p></section>`;
}

function draw() {
  history.replaceState(null, '', '#' + MONTH);
  $('sub').textContent = dLong(iso(new Date()));
  $('view').innerHTML = ribbon() + `<div class="kc-two">${month()}${soon()}</div>`;
}
document.addEventListener('click', (e) => {
  const m = e.target.closest('[data-m]');
  if (m) {
    if (m.dataset.m === '0') { MONTH = iso(new Date()).slice(0, 7); PICK = iso(new Date()); }
    else { const [y, mo] = MONTH.split('-').map(Number), d = new Date(y, mo - 1 + +m.dataset.m, 1); MONTH = iso(d).slice(0, 7); PICK = iso(d); }
    return draw();
  }
  const d = e.target.closest('[data-day]');
  if (d) { PICK = d.dataset.day; if (PICK.slice(0, 7) !== MONTH) MONTH = PICK.slice(0, 7); draw(); document.querySelector('.kc-detail')?.scrollIntoView({ block: 'nearest', behavior: 'smooth' }); }
});
addEventListener('hashchange', () => { const h = location.hash.slice(1); if (/^\d{4}-\d{2}$/.test(h) && h !== MONTH) { MONTH = h; draw(); } });
