// Dashboard card "Study timer": my study today (from my synced timer data, sql/48), this week's school numbers and
// the class of the week (study_public_stats, sql/50). Shown to students only.
(function () {
  const L = (kaa, en, uz, ru) => ({ kaa, en, uz, ru })[LANG] ?? en;
  const T = {
    h: L('Oqıw taymeri', 'Study timer', 'O‘qish taymeri', 'Таймер учёбы'),
    today: L('Búgin', 'Today', 'Bugun', 'Сегодня'), goal: L('maqset', 'goal', 'maqsad', 'цель'),
    streak: L('kún seriya', 'day streak', 'kun seriya', 'дн. подряд'),
    week: L('Mektep usı hápte', 'School this week', 'Maktab bu hafta', 'Школа за неделю'),
    hours: L('saat', 'hours', 'soat', 'ч'), pl: L('oqıwshı', 'students', 'o‘quvchi', 'учеников'),
    lead: L('Aldında', 'Leading', 'Oldinda', 'Лидирует'), win: L('Ótken hápte jeńimpazı', 'Last week’s winner', 'O‘tgan hafta g‘olibi', 'Победитель прошлой недели'),
    go: L('Oqıwdı baslaw', 'Start studying', 'O‘qishni boshlash', 'Начать учёбу'),
    none: L('Búgin házirshe pomodoro joq — 25 minuttan baslań!', 'No pomodoros yet today — start with 25 minutes!', 'Bugun hali pomodoro yo‘q — 25 daqiqadan boshlang!', 'Сегодня ещё нет помидоров — начните с 25 минут!'),
    min: L('min', 'min', 'daq', 'мин')
  };
  const box = document.getElementById('studyCard');
  if (!box || typeof sb === 'undefined') return;
  const day = (d) => d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
  const sum = (o) => Object.keys(o || {}).reduce((a, k) => a + (k === 'n' ? 0 : (+o[k] || 0)), 0);
  const fh = (m) => m >= 60 ? Math.floor(m / 60) + ' ' + T.hours + (m % 60 ? ' ' + (m % 60) + ' ' + T.min : '') : m + ' ' + T.min;
  // local data on this phone and the synced copy: take the bigger number for each day
  function local() { try { return JSON.parse(localStorage.getItem('studyTimer') || 'null') || {}; } catch { return {}; } }
  async function load() {
    const { data: { session } } = await sb.auth.getSession();
    if (!session) return;
    // students only: staff do not use the study timer, it only took space on their dashboard
    const { data: me } = await sb.from('profiles').select('role').eq('id', session.user.id).maybeSingle();
    if (!me || me.role !== 'student') return;
    const [mine, pub] = await Promise.all([sb.rpc('study_sync_get'), sb.rpc('study_public_stats')]);
    const lc = local(), log = {}, merge = (src) => { for (const d in (src || {})) { const a = log[d] || (log[d] = {}); for (const k in src[d]) a[k] = Math.max(+a[k] || 0, +src[d][k] || 0); } };
    merge(lc.log); merge(mine.data?.data?.log);
    const goal = +(lc.cfg?.goal || mine.data?.data?.cfg?.goal || 4);
    const t = log[day(new Date())] || {}, n = t.n || 0;
    let sk = 0; const d = new Date(); if (!sum(log[day(d)])) d.setDate(d.getDate() - 1);
    while (sum(log[day(d)]) > 0) { sk++; d.setDate(d.getDate() - 1); }
    const p = pub.data || {}, wk = p.week || {}, cl = (p.classes || [])[0], w = (p.winners || [])[0];
    const dots = Array.from({ length: Math.max(goal, n) }, (_, i) => `<i class="${i < n ? 'on' : ''}">🍅</i>`).join('');
    box.innerHTML = `<div class="card-h"><h2><span class="ic">🍅</span> ${esc(T.h)}</h2><a class="btn sm" href="../study/">${esc(T.go)} →</a></div>
      <div class="dsw"><div class="dsw-me"><small>${esc(T.today)}</small>
        ${n ? `<b>${esc(fh(sum(t)))}</b><div class="dsw-dots">${dots}</div><span class="muted small">${n} / ${goal} ${esc(T.goal)}${sk ? ` · 🔥 ${sk} ${esc(T.streak)}` : ''}</span>` : `<p class="muted">${esc(T.none)}</p>`}</div>
      <div class="dsw-sch"><small>${esc(T.week)}</small><div class="dsw-n"><span><b>${Math.round((wk.minutes || 0) / 6) / 10}</b> ${esc(T.hours)}</span><span><b>${wk.players || 0}</b> ${esc(T.pl)}</span></div>
        ${cl ? `<span class="small">🏃 ${esc(T.lead)}: <b>${esc(cl.c)}</b></span>` : ''}${w ? `<span class="small">🏆 ${esc(T.win)}: <b>${esc(w.c)}</b></span>` : ''}</div></div>`;
    box.hidden = false;
  }
  load().catch(() => {});
})();
