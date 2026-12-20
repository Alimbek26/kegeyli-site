// Dashboard welcome band (design round 3, 20 Dec 2026): three small chips under the greeting —
// school term + week (or the holiday), the weather in Kegeyli now, and the next bell (lesson now / break / start / over).
// Data: data/timetable.json (bells + school calendar, made by the site build) and the free Open-Meteo forecast
// (no key, no personal data: only the school's place is sent). Weather is kept 30 min in sessionStorage 'kq-wx'.
// Pure logic in WST (tested in tests/unit/welcome_test.js); styles .wst-* in style.css.
var WST = (function () {
  var mins = function (hm) { var a = String(hm).split(':'); return (+a[0]) * 60 + (+a[1]); };
  var iso = function (d) { return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2); };
  var parse = function (s) { var a = s.split('-'); return new Date(+a[0], +a[1] - 1, +a[2]); };

  // where we are in the school year: { kind: 'term', n, week } | { kind: 'break', name, until } | { kind: 'off', name } | { kind: 'summer' }
  function term(cal, day) {
    cal = cal || {};
    var br = (cal.breaks || []).find(function (b) { return day >= b[1] && day <= b[2]; });
    if (br) return { kind: br[0] === 'summer' ? 'summer' : 'break', name: br[3], until: br[2] };
    var off = (cal.off || []).find(function (o) { return o[0] === day; });
    var tr = (cal.terms || []).find(function (t) { return day >= t[1] && day <= t[2]; });
    if (!tr) return { kind: 'summer' };
    var s = parse(tr[1]), mon = new Date(s); mon.setDate(s.getDate() - ((s.getDay() + 6) % 7));
    var week = Math.floor((parse(day) - mon) / (7 * 864e5)) + 1;
    return off ? { kind: 'off', name: off[1], n: tr[0], week: week } : { kind: 'term', n: tr[0], week: week };
  }

  // the bell right now on a school day: { kind: 'before', at, inMin } | { kind: 'lesson', n, end, left, pct } |
  // { kind: 'break', next, at, inMin } | { kind: 'over' }
  function bell(bells, m) {
    bells = bells || [];
    if (!bells.length) return null;
    if (m < mins(bells[0][0])) return { kind: 'before', at: bells[0][0], inMin: mins(bells[0][0]) - m };
    for (var i = 0; i < bells.length; i++) {
      var a = mins(bells[i][0]), e = mins(bells[i][1]);
      if (m >= a && m < e) return { kind: 'lesson', n: i + 1, end: bells[i][1], left: e - m, pct: Math.round((m - a) / (e - a) * 100) };
      if (i + 1 < bells.length && m >= e && m < mins(bells[i + 1][0])) return { kind: 'break', next: i + 2, at: bells[i + 1][0], inMin: mins(bells[i + 1][0]) - m };
    }
    return { kind: 'over' };
  }

  // Open-Meteo weather code → icon + words
  function wx(code, night) {
    var c = +code;
    if (c === 0) return { ic: night ? 'moon' : 'sun', k: 'clear' };
    if (c <= 2) return { ic: night ? 'moon' : 'cloudSun', k: 'partly' };
    if (c === 3) return { ic: 'cloud', k: 'cloudy' };
    if (c === 45 || c === 48) return { ic: 'fog', k: 'fog' };
    if ((c >= 71 && c <= 77) || c === 85 || c === 86) return { ic: 'snow', k: 'snow' };
    if (c >= 95) return { ic: 'storm', k: 'storm' };
    if ((c >= 51 && c <= 67) || (c >= 80 && c <= 82)) return { ic: 'rain', k: 'rain' };
    return { ic: 'cloud', k: 'cloudy' };
  }
  return { term: term, bell: bell, wx: wx, iso: iso, mins: mins };
})();
if (typeof module !== 'undefined') module.exports = WST;

(function () {
  if (typeof document === 'undefined') return;
  const sub = document.getElementById('sub');
  if (!sub || typeof sb === 'undefined') return;
  const L = (kaa, en, uz, ru) => ({ kaa, en, uz, ru })[LANG] ?? en;
  const LI = { kaa: 0, en: 1, uz: 2, ru: 3 }[LANG] ?? 0;
  const T = {
    term: L('{n}-chereklik · {w}-hápte', 'Term {n} · week {w}', '{n}-chorak · {w}-hafta', '{n}-я четверть · {w}-я неделя'),
    until: L('{d} shekem', 'until {d}', '{d} gacha', 'до {d}'),
    summer: L('Jazǵı kanikul', 'Summer holiday', 'Yozgi ta’til', 'Летние каникулы'),
    before: L('Sabaqlar {t} de baslanadı', 'Lessons start at {t}', 'Darslar {t} da boshlanadi', 'Уроки начинаются в {t}'),
    inmin: L('{n} minuttan keyin', 'in {n} min', '{n} daqiqadan keyin', 'через {n} мин'),
    lesson: L('{n}-sabaq · {t} de tawsıladı', 'Lesson {n} · ends {t}', '{n}-dars · {t} da tugaydi', '{n}-й урок · до {t}'),
    left: L('{n} min qaldı', '{n} min left', '{n} daq qoldi', 'осталось {n} мин'),
    brk: L('Tánepis · {n}-sabaq {t} de', 'Break · lesson {n} at {t}', 'Tanaffus · {n}-dars {t} da', 'Перемена · {n}-й урок в {t}'),
    over: L('Búgingi sabaqlar tamamlandı', 'Lessons are over for today', 'Bugungi darslar tugadi', 'Уроки на сегодня закончились'),
    next: L('Keyingi sabaq kúni: {d}', 'Next school day: {d}', 'Keyingi o‘quv kuni: {d}', 'Следующий учебный день: {d}'),
    place: L('Kegeyli', 'Kegeyli', 'Kegeyli', 'Кегейли'),
    wx: {
      clear: L('Ashıq', 'Clear', 'Ochiq', 'Ясно'), partly: L('Az bultlı', 'Partly cloudy', 'Qisman bulutli', 'Переменная облачность'),
      cloudy: L('Bultlı', 'Cloudy', 'Bulutli', 'Облачно'), fog: L('Duman', 'Fog', 'Tuman', 'Туман'), rain: L('Jawın', 'Rain', 'Yomg‘ir', 'Дождь'),
      snow: L('Qar', 'Snow', 'Qor', 'Снег'), storm: L('Gúldirmama', 'Thunderstorm', 'Momaqaldiroq', 'Гроза')
    },
    wd: [L('Ekshembi', 'Sunday', 'Yakshanba', 'Воскресенье'), L('Dúyshembi', 'Monday', 'Dushanba', 'Понедельник'), L('Siyshembi', 'Tuesday', 'Seshanba', 'Вторник'),
         L('Sárshembi', 'Wednesday', 'Chorshanba', 'Среда'), L('Piyshembi', 'Thursday', 'Payshanba', 'Четверг'), L('Juma', 'Friday', 'Juma', 'Пятница'), L('Shembi', 'Saturday', 'Shanba', 'Суббота')]
  };
  const f = (s, o) => String(s).replace(/\{(\w+)\}/g, (_, k) => (o[k] ?? ''));
  const shortDate = (day) => { const d = new Date(day + 'T00:00:00'); return d.toLocaleDateString(({ kaa: 'uz', en: 'en-GB', uz: 'uz', ru: 'ru' })[LANG] || 'en-GB', { day: 'numeric', month: 'short' }); };
  const chip = (cls, ic, html, href) => `<${href ? `a href="${href}"` : 'span'} class="wst-c ${cls}"><span class="wst-i">${icon(ic, 15)}</span><span>${html}</span></${href ? 'a' : 'span'}>`;

  const box = document.createElement('div');
  box.className = 'wst'; box.id = 'wstStrip'; box.setAttribute('aria-live', 'polite');
  sub.after(box);
  let D = null, W = null;

  function draw() {
    const now = new Date(), day = WST.iso(now), m = now.getHours() * 60 + now.getMinutes();
    let h = '';
    if (D) {
      const tr = WST.term(D.cal, day);
      if (tr.kind === 'term') h += chip('term', 'calendar', esc(f(T.term, { n: tr.n, w: tr.week })), 'calendar.html');
      else if (tr.kind === 'off') h += chip('term', 'calendar', esc(tr.name[LI]) + ` <small>· ${esc(f(T.term, { n: tr.n, w: tr.week }))}</small>`, 'calendar.html');
      else if (tr.kind === 'break') h += chip('term', 'star', esc(tr.name[LI]) + ` <small>${esc(f(T.until, { d: shortDate(tr.until) }))}</small>`, 'calendar.html');
      else h += chip('term', 'sun', esc(T.summer), 'calendar.html');
    }
    if (W) {
      const w = WST.wx(W.code, !W.day);
      h += chip('wx', w.ic, `${Math.round(W.t)}° ${esc(T.wx[w.k])} <small>· ${esc(T.place)}${W.hi != null ? ` · ↑${Math.round(W.hi)}° ↓${Math.round(W.lo)}°` : ''}</small>`);
    }
    if (D && typeof TODAY !== 'undefined') {
      const info = TODAY.dayInfo(D, day);
      const b = info.school ? WST.bell(D.bells, m) : null;
      if (!b || b.kind === 'over') {
        const nd = TODAY.nextSchoolDay(D, day);
        if (b) h += chip('bell', 'bell', esc(T.over) + (nd ? ` <small>· ${esc(T.wd[new Date(nd + 'T00:00:00').getDay()])}</small>` : ''), 'timetable.html');
        else if (nd) h += chip('bell', 'bell', esc(f(T.next, { d: T.wd[new Date(nd + 'T00:00:00').getDay()] + ', ' + shortDate(nd) })), 'timetable.html');
      } else if (b.kind === 'before') h += chip('bell', 'bell', esc(f(T.before, { t: b.at })) + (b.inMin <= 90 ? ` <small>· ${esc(f(T.inmin, { n: b.inMin }))}</small>` : ''), 'timetable.html');
      else if (b.kind === 'lesson') h += chip('bell now', 'bell', esc(f(T.lesson, { n: b.n, t: b.end })) + ` <span class="wst-bar" aria-hidden="true"><i style="width:${b.pct}%"></i></span> <small>${esc(f(T.left, { n: b.left }))}</small>`, 'timetable.html');
      else if (b.kind === 'break') h += chip('bell', 'bell', esc(f(T.brk, { n: b.next, t: b.at })) + ` <small>· ${esc(f(T.inmin, { n: b.inMin }))}</small>`, 'timetable.html');
    }
    box.innerHTML = h;
    box.hidden = !h;
  }

  async function weather() {
    try {
      const c = JSON.parse(sessionStorage.getItem('kq-wx') || 'null');
      if (c && Date.now() - c.at < 30 * 60000) { W = c.w; return draw(); }
    } catch (e) { /* ignore */ }
    try {
      const r = await fetch('https://api.open-meteo.com/v1/forecast?latitude=42.78&longitude=59.61&current=temperature_2m,weather_code,is_day&daily=temperature_2m_max,temperature_2m_min&timezone=Asia%2FTashkent&forecast_days=1');
      if (!r.ok) return;
      const j = await r.json();
      W = { t: j.current.temperature_2m, code: j.current.weather_code, day: j.current.is_day, hi: j.daily?.temperature_2m_max?.[0], lo: j.daily?.temperature_2m_min?.[0] };
      try { sessionStorage.setItem('kq-wx', JSON.stringify({ at: Date.now(), w: W })); } catch (e) { /* ignore */ }
      draw();
    } catch (e) { /* no weather today: the chip stays away */ }
  }

  fetch('data/timetable.json', { cache: 'no-cache' }).then(x => (x.ok ? x.json() : null)).catch(() => null).then(d => { D = d; draw(); });
  weather();
  setInterval(draw, 30000);
  document.addEventListener('visibilitychange', () => { if (!document.hidden) draw(); });
})();
