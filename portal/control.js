// Control panel (control.html), administrators only. Part 1 (sql/150): one light for each thing that must work behind the website and the portal.
// Part 2 (sql/153): tabs with the tools — Storage (storage.js, drawn inside #cpStorage), automatic jobs, backups, errors, notice log,
// recent changes, team (tools per admin) and security (two-factor login). Labels control-i18n.js (cp_), styles control.css (cpn-).
// What each admin may open comes from the database: cp_home().me.tools (cp_can in sql/153). Without sql/153 the page shows the part-1 panel
// and a note in the new tabs. The lights are decided in the database (cp_state); one exception: the journal light goes off in a school
// holiday (calendar in data/timetable.json). "Check now" calls the Edge Function storage-monitor, then the page reads cp_home again.
// Backups go through storage-monitor too (actions backups / backup_url / backup_now), which checks the "backups" tool itself.
// sql/156: 30-day history strip under every light (cp_history: counts of 10-minute checks per day) and the red-since / calm line in the head.
// sql/155: "Remind them" (cp_mfa_remind) on the Security tab; cp_team_list()[].reminded = last reminder.
// sql/154: the second step can also be a Telegram code: cp_me().tg / tg_step, cp_team_list()[].tg; the Security tab links to mfa.html?tg=1.
const $ = (id) => document.getElementById(id);
const FN = SUPABASE_URL + '/functions/v1/storage-monitor';
const ORDER = ['site', 'backup', 'storage', 'oracle', 'jobs', 'telegram', 'journal'];
const LIGHTS = ['ok', 'warn', 'bad', 'none'];
// tab id, icon, tool needed (null = every admin)
const TABS = [['overview', 'pulse', null], ['storage', 'database', 'storage'], ['jobs', 'clock', 'jobs'], ['backups', 'archive', 'backups'],
  ['errors', 'bug', 'errors'], ['notices', 'bell', 'notices'], ['changes', 'history', 'changes'], ['team', 'users', 'team'], ['security', 'lock', null]];
const TILE_IC = { site: 'globe', backup: 'archive', storage: 'database', oracle: 'server', jobs: 'clock', telegram: 'send', journal: 'book' };
const TILE_TAB = { storage: 'storage', backup: 'backups', jobs: 'jobs', telegram: 'notices' };
const TILE_LINK = { journal: 'journal.html' };
const TOOLS = ['storage', 'jobs', 'backups', 'errors', 'notices', 'changes', 'alerts', 'team'];
let HI = null;   // cp_history (sql/156); null = not run yet: no strips
let H = null, ME = null, TAB = 'overview', BREAKS = [], OPEN = new Set(), BUSY = false;
const C = {};   // what each tab loaded: jobs, backups, errors, notices, team, security
const ST = { errDays: 7, ntDays: 7, ntStatus: null, ntQ: '' };

/* ---------- icons: one line style, drawn here so the page has its own set ---------- */
const CI = {
  pulse: '<path d="M3 12h4l2.5-6 4 12 2.5-6H21"/>',
  globe: '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/>',
  archive: '<rect x="3" y="4" width="18" height="5" rx="1.5"/><path d="M5 9v9a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V9M10 13h4"/>',
  database: '<ellipse cx="12" cy="5.5" rx="8" ry="2.8"/><path d="M4 5.5v13c0 1.5 3.6 2.8 8 2.8s8-1.3 8-2.8v-13M4 12c0 1.5 3.6 2.8 8 2.8s8-1.3 8-2.8"/>',
  server: '<rect x="3" y="3.5" width="18" height="7" rx="2"/><rect x="3" y="13.5" width="18" height="7" rx="2"/><path d="M7 7h.01M7 17h.01M11 7h6M11 17h6"/>',
  clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.2 2"/>',
  send: '<path d="m21.5 3-9.2 18-2.8-8.5L1 9.7z"/><path d="M21.5 3 9.5 12.5"/>',
  book: '<path d="M4 4.5A2.5 2.5 0 0 1 6.5 2H20v17H6.5A2.5 2.5 0 0 0 4 21.5z"/><path d="M4 21.5A2.5 2.5 0 0 1 6.5 19H20v3H6.5M8 7h8M8 11h6"/>',
  bug: '<rect x="7" y="7" width="10" height="13" rx="5"/><path d="M12 11v9M9 4l1.5 3M15 4l-1.5 3M3 12h4M17 12h4M4 6l3.2 2.4M20 6l-3.2 2.4M4 19l3.2-2.4M20 19l-3.2-2.4"/>',
  bell: '<path d="M6 16V11a6 6 0 0 1 12 0v5l1.5 2h-15z"/><path d="M10 20.5a2 2 0 0 0 4 0"/>',
  history: '<path d="M3 12a9 9 0 1 0 3-6.7L3 8"/><path d="M3 3v5h5M12 7.5V12l3 2"/>',
  users: '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20a6.5 6.5 0 0 1 13 0M16 4.6a3.5 3.5 0 0 1 0 6.8M18.5 14a6.5 6.5 0 0 1 3 6"/>',
  lock: '<rect x="4" y="10.5" width="16" height="10.5" rx="2.5"/><path d="M8 10.5V7a4 4 0 0 1 8 0v3.5M12 15v2.5"/>',
  shield: '<path d="M12 2.5 4 5.5v6c0 5 3.4 8.6 8 10 4.6-1.4 8-5 8-10v-6z"/><path d="m8.5 12 2.5 2.5 4.5-5"/>',
  play: '<path d="M7 4.5v15l12.5-7.5z"/>',
  pause: '<rect x="6" y="4.5" width="4" height="15" rx="1"/><rect x="14" y="4.5" width="4" height="15" rx="1"/>',
  download: '<path d="M12 3.5v12M7 11l5 5 5-5M4.5 20.5h15"/>',
  refresh: '<path d="M20 11a8 8 0 0 0-14.3-4.6L3.5 9M4 13a8 8 0 0 0 14.3 4.6l2.2-2.6"/><path d="M3.5 4v5h5M20.5 20v-5h-5"/>',
  check: '<path d="M20 6 9 17l-5-5"/>',
  x: '<path d="M18 6 6 18M6 6l12 12"/>',
  alert: '<path d="M10.3 3.9 2 18a2 2 0 0 0 1.7 3h16.6a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/><path d="M12 9v4.5M12 17.5h.01"/>',
  ext: '<path d="M14 4h6v6M20 4l-9 9M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/>',
  arrow: '<path d="M5 12h14M13 6l6 6-6 6"/>',
  key: '<circle cx="8" cy="15" r="4"/><path d="m10.8 12.2 9.2-9.2M17 6l3 3M14.5 8.5l2 2"/>',
  search: '<circle cx="11" cy="11" r="6.5"/><path d="m20 20-4.2-4.2"/>',
  phone: '<rect x="6.5" y="2.5" width="11" height="19" rx="2.5"/><path d="M11 18.5h2"/>',
  chev: '<path d="m6 9 6 6 6-6"/>',
  spark: '<path d="M12 3v4M12 17v4M3 12h4M17 12h4M5.6 5.6l2.8 2.8M15.6 15.6l2.8 2.8M18.4 5.6l-2.8 2.8M8.4 15.6l-2.8 2.8"/>',
  page: '<path d="M14 3H6.5A1.5 1.5 0 0 0 5 4.5v15A1.5 1.5 0 0 0 6.5 21h11a1.5 1.5 0 0 0 1.5-1.5V8z"/><path d="M14 3v5h5M9 13h6M9 17h4"/>',
};
const ci = (n, s = 20) => `<svg class="cpn-i" width="${s}" height="${s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${CI[n] || ''}</svg>`;

/* ---------- small helpers ---------- */
function ago(at) {
  const s = (Date.now() - new Date(at)) / 1000;
  if (s < 90) return t('cp_u_now');
  if (s < 5400) return t('cp_u_min', { n: Math.round(s / 60) });
  if (s < 86400 * 2) return t('cp_u_h', { n: Math.round(s / 3600) });
  return t('cp_u_d', { n: Math.round(s / 86400) });
}
const when = (at) => at ? `${fmtDateTime(at)} (${ago(at)})` : '—';
const size = (b) => b >= 1073741824 ? (b / 1073741824).toFixed(2) + ' GB' : b >= 1048576 ? (b / 1048576).toFixed(1) + ' MB' : Math.max(1, Math.round((b || 0) / 1024)) + ' KB';
const label = (prefix, name) => { const k = prefix + String(name).replace(/-/g, '_'); return TR[k] ? t(k) : String(name); };   // a new job or list shows its own name
const light = (x) => LIGHTS.includes(x) ? x : 'none';
const can = (tool) => !tool || (ME ? (ME.tools || []).includes(tool) : ['storage', 'changes'].includes(tool));
const needs153 = (tool) => !ME && !['storage', 'changes', null].includes(tool);
const isSql = (e) => /does not exist|PGRST202|schema cache/.test(String(e?.message || e));
const errHtml = (e) => `<div class="card">${emptyState('alert', /cp: no rights/.test(String(e?.message || e)) ? t('cp_e_tool') : isSql(e) ? t('cp_e_sql153') : niceError(e))}</div>`;
const roleName = (r) => TR['cp_role_' + r] ? t('cp_role_' + r) : (r || '');
async function token() { const { data: s } = await sb.auth.getSession(); return s.session?.access_token || ''; }
async function fnCall(body) {
  const r = await fetch(FN, { method: 'POST', headers: { Authorization: 'Bearer ' + await token(), apikey: SUPABASE_KEY, 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
  let j = {}; try { j = await r.json(); } catch { /* empty answer */ }
  return { status: r.status, ok: r.ok, j };
}
async function rpc(name, args) { const { data, error } = await sb.rpc(name, args); if (error) throw error; return data; }

/* ---------- start ---------- */
(async () => {
  const me = await getMe();
  if (!me) return location.replace('index.html');
  if (me.profile.role !== 'admin' || !requireFeature('control')) return location.replace('dashboard.html');
  fillUser(me.profile, me.user);
  $('nav').innerHTML = navHtml('cp_title', me.profile);
  document.addEventListener('kq-menu-n', () => { const b = $('cpWait'); if (b) b.innerHTML = waiting(); });
  try { const r = await fetch('data/timetable.json'); if (r.ok) BREAKS = (await r.json()).cal?.breaks || []; } catch { /* no calendar: the journal light stays as the database says */ }
  TAB = fromHash();
  await load();
  window.addEventListener('hashchange', () => { const n = fromHash(); if (n !== TAB) { TAB = n; drawTabs(); pane(); } });
  setInterval(() => { if (!document.hidden && TAB === 'overview') load(true); }, 60000);
  document.addEventListener('visibilitychange', () => { if (!document.hidden && TAB === 'overview') load(true); });
})();
function fromHash() {
  const h = location.hash.replace('#', '');
  if (/^cp-/.test(h)) return 'overview';   // a tile, e.g. from a Telegram alert
  return TABS.some(x => x[0] === h) ? h : 'overview';
}

async function load(quiet) {
  if (quiet && BUSY) return;
  try {
    const [data, hi] = await Promise.all([rpc('cp_home'), rpc('cp_history', { p_days: HDAYS }).catch(() => null)]);
    H = data; ME = data?.me || null; if (hi || !quiet) HI = hi;
    if (!$('cpTabs')) frame(); else drawHead();
    if (!TABS.find(x => x[0] === TAB && can(x[2]) || x[0] === TAB && needs153(x[2]))) TAB = 'overview';
    drawTabs();
    if (TAB === 'overview' || !quiet) pane();
  } catch (e) {
    if (quiet && H) return;   // a short break in the internet: keep what is on the screen (its time is shown)
    const m = String(e?.message || e);
    const txt = /cp: no rights/.test(m) ? t('cp_e_rights') : /cp_home|does not exist|PGRST202/.test(m) ? t('cp_e_sql') : niceError(e);
    $('view').innerHTML = `<div class="card">${emptyState('alert', txt)}</div>`;
  }
}

async function checkNow() {
  if (BUSY) return;
  BUSY = true; button();
  try {
    const r = await fnCall({ action: 'collect' });
    if (!r.ok) throw new Error(`${t('cp_e_fn')} (${r.status})`);
    await load(); toast(t('cp_refreshed'));
  } catch (e) { toast(e instanceof TypeError ? t('cp_e_fn') : e.message || t('cp_e_fn'), 'err'); }
  BUSY = false; button();
}
function button() {
  const b = $('cpCheck'); if (!b) return;
  b.disabled = BUSY; b.classList.toggle('cpn-spin', BUSY); b.querySelector('span').textContent = t(BUSY ? 'cp_refreshing' : 'cp_refresh');
}

/* ---------- the lights ---------- */
function holiday(x) { return x.due && BREAKS.some(b => b[1] <= x.due && x.due <= b[2]); }
function tiles() {
  return ORDER.map(id => {
    const x = { ...(H.tiles?.[id] || { light: 'none', code: 'nodata' }) };
    if (id === 'journal' && ['warn', 'bad'].includes(x.light) && holiday(x)) { x.light = 'ok'; x.code = 'holiday'; }
    return { id, ...x, light: light(x.light) };
  });
}
function sentence(x) {
  if (x.code === 'nodata') return t('cp_nodata');
  if (x.code === 'stale') return t('cp_stale', { t: ago(x.at) });
  const v = { site: { n: x.n }, backup: { t: when(x.last) }, storage: { p: Math.round(x.pct ?? 0) },
    oracle: { t: when(x.at), s: (x.off || []).join(', '), p: Math.round(x.pct ?? 0) }, jobs: { n: x.n, b: x.bad },
    telegram: { n: x.n, m: x.min }, journal: { t: when(x.last) } }[x.id];
  const s = t(`cp_${x.id}_${x.code}`, v);
  return s.startsWith('cp_') ? t('cp_nodata') : s;   // a code this page does not know yet
}
const row = (l, a, b) => `<li><i class="cpn-dot cpn-${light(l)}" aria-hidden="true"></i><span>${a}</span><small>${b}</small></li>`;
function more(x) {
  if (x.id === 'site') {
    const items = (x.items || []).map(s => row('warn', esc(s), '')).join('');
    const url = /^https:\/\/github\.com\//.test(x.url || '') ? `<p><a href="${esc(x.url)}" target="_blank" rel="noopener">${esc(t('cp_site_list'))}</a></p>` : '';
    return (items ? `<ul class="cpn-list">${items}</ul>` : '') + url + (x.build_at ? `<p class="muted small">${esc(t('cp_site_built', { t: when(x.build_at) }))}</p>` : '');
  }
  if (x.id === 'backup') return x.last ? `<p class="muted small">${esc(t('cp_backup_more', { s: size(x.bytes), n: x.n }))}</p>` : '';
  if (x.id === 'storage') return (x.items || []).length ? `<ul class="cpn-list">${x.items.map(i => row(i.pct >= 90 ? 'bad' : i.pct >= 70 ? 'warn' : 'ok', esc(label('cp_s_', i.k)), `${i.pct < 1 && i.pct > 0 ? '&lt;1' : Math.round(i.pct)}%`)).join('')}</ul>` : '';
  if (x.id === 'oracle') return x.code === 'silent' ? `<p class="muted small">${esc(t('cp_oracle_silent_h'))}</p>` : '';
  if (x.id === 'jobs') {
    const rank = { bad: 0, warn: 1, none: 2, ok: 3 };
    return (x.items || []).length ? `<ul class="cpn-list">${[...x.items].sort((a, b) => rank[light(a.light)] - rank[light(b.light)]).map(j =>
      row(j.light, esc(label('cp_n_', j.name)), esc([j.code !== 'ok' && TR['cp_j_' + j.code] ? t('cp_j_' + j.code) : '', j.last ? ago(j.last) : ''].filter(Boolean).join(' · ')))).join('')}</ul>` : '';
  }
  if (x.id === 'telegram') return `<p class="muted small">${esc(t('cp_telegram_people', { n: x.people ?? 0 }))}</p>`;
  return '';
}
/* ---------- history (sql/156): one bar per day, from the 10-minute checks of cp_alert_run ---------- */
const HDAYS = 30;
function hDays() {
  const out = [], base = new Date(HI.today + 'T00:00:00Z');
  for (let i = HDAYS - 1; i >= 0; i--) { const x = new Date(base); x.setUTCDate(base.getUTCDate() - i); out.push(x.toISOString().slice(0, 10)); }   // calendar dates, not "today"
  return out;
}
const inBreak = (d) => BREAKS.some(b => b[1] <= d && d <= b[2]);
function hRow(id, d) {
  const r = (HI?.days?.[id] || []).find(x => x.d === d);
  if (!r) return null;
  if (id === 'journal' && inBreak(d)) return { ...r, ok: r.ok + r.warn + r.bad, warn: 0, bad: 0 };   // no lessons in a holiday, as on the tile
  return r;
}
const hLight = (r) => !r ? 'none' : r.bad ? 'bad' : r.warn ? 'warn' : r.ok ? 'ok' : 'none';
function dur(min) { return min < 60 ? t('cp_h_m', { m: min }) : min % 60 ? t('cp_h_hm', { h: Math.floor(min / 60), m: min % 60 }) : t('cp_h_h', { h: min / 60 }); }
function shortDay(d) { const x = new Date(d + 'T00:00:00'); return `${x.getDate()} ${MONTHS[LANG][x.getMonth()]}`; }
function hTip(d, r) {
  const day = shortDay(d);
  if (!r || !(r.ok + r.warn + r.bad)) return t('cp_h_day_none', { d: day });
  if (!r.bad && !r.warn) return t('cp_h_day_ok', { d: day });
  return day + ': ' + [r.bad ? t('cp_h_red', { t: dur(r.bad * 10) }) : '', r.warn ? t('cp_h_amber', { t: dur(r.warn * 10) }) : ''].filter(Boolean).join(' · ');
}
function hist(id) {
  if (!HI) return '';
  const days = hDays(), rows = days.map(d => hRow(id, d));
  let seen = 0, bad = 0, all = 0;
  rows.forEach(r => { if (r && r.ok + r.warn + r.bad) { seen++; bad += r.bad; all += r.ok + r.warn + r.bad; } });
  const pct = all ? (bad ? Math.min(99.9, Math.floor(1000 * (all - bad) / all) / 10) : 100) : null;
  const note = pct == null ? t('cp_h_start') : t('cp_h_note', { n: seen, p: String(pct).replace('.', LANG === 'en' ? '.' : ',') });
  return `<div class="cpn-hist"><div class="cpn-hb" role="img" aria-label="${esc(t('cp_h_aria', { n: HDAYS }) + ': ' + note)}">${days.map((d, i) =>
    `<i class="cpn-hb-${hLight(rows[i])}" title="${esc(hTip(d, rows[i]))}" data-tip="${esc(hTip(d, rows[i]))}"></i>`).join('')}</div>
    <small class="cpn-hnote muted" data-def="${esc(note)}">${esc(note)}</small></div>`;
}
function hLine(all) {
  if (!HI) return '';
  const red = all.filter(x => x.light === 'bad' && HI.state?.[x.id]?.since).sort((a, b) => HI.state[a.id].since.localeCompare(HI.state[b.id].since));
  if (red.length) {
    const s = HI.state[red[0].id].since, min = Math.max(1, Math.round((Date.now() - new Date(s)) / 60000));
    const same = new Date(s).toDateString() === new Date().toDateString();
    const at = same ? fmtDateTime(s).split(', ').pop() : fmtDateTime(s);
    return `<p class="cpn-hline cpn-bad">${ci('alert', 15)} ${esc(t('cp_h_red_since', { t: at, d: dur(min), n: red.map(x => t('cp_t_' + x.id)).join(', ') }))}</p>`;
  }
  let calm = 0;
  for (const d of hDays().reverse()) {
    const rows = ORDER.map(id => hRow(id, d)).filter(r => r && r.ok + r.warn + r.bad);
    if (!rows.length) break;
    if (rows.some(r => r.bad)) break;
    calm++;
  }
  return calm ? `<p class="cpn-hline cpn-ok">${ci('shield', 15)} ${esc(t(calm === 1 ? 'cp_h_calm_1' : 'cp_h_calm', { n: calm }))}</p>` : '';
}
function wireHist(root) {
  root.querySelectorAll('.cpn-hist').forEach(h => {
    const note = h.querySelector('.cpn-hnote'), bars = h.querySelectorAll('.cpn-hb i');
    const show = (i) => { bars.forEach(b => b.classList.toggle('on', b === i)); note.textContent = i ? i.dataset.tip : note.dataset.def; };
    bars.forEach(i => { i.onpointerenter = () => show(i); i.onclick = () => show(i.classList.contains('on') ? null : i); });
    h.querySelector('.cpn-hb').onpointerleave = (e) => { if (e.pointerType === 'mouse') show(null); };
  });
}

function tile(x) {
  const m = more(x), wide = ['warn', 'bad'].includes(x.light) && ['site', 'oracle'].includes(x.id);   // what is wrong is readable at once
  const tab = TILE_TAB[x.id], go = tab && can(TABS.find(z => z[0] === tab)[2]) ? `#${tab}` : TILE_LINK[x.id];
  return `<article class="cpn-tile cpn-${x.light}" id="cp-${x.id}" data-t="${x.id}">
    <header><span class="cpn-ic cpn-ic-${x.id}">${ci(TILE_IC[x.id], 21)}</span><h2>${esc(t('cp_t_' + x.id))}</h2><span class="cpn-light"><i class="cpn-dot cpn-${x.light}" aria-hidden="true"></i>${esc(t('cp_l_' + x.light))}</span></header>
    <p class="cpn-say">${esc(sentence(x))}</p>
    ${hist(x.id)}
    ${!m ? '' : wide ? m : `<details data-d="${x.id}"${OPEN.has(x.id) ? ' open' : ''}><summary>${esc(t('cp_details'))}${ci('chev', 15)}</summary>${m}</details>`}
    ${go ? `<a class="cpn-go" href="${go}">${esc(t('cp_open'))}<span class="cpn-sr"> ${esc(t('cp_t_' + x.id))}</span> ${ci('arrow', 15)}</a>` : ''}</article>`;
}

/* ---------- waiting work (the same numbers as in the menu) and recent changes ---------- */
function waiting() {
  const rows = Object.entries(MENU_AT).map(([href, key]) => {
    const a = document.querySelector(`#nav a[href="${href}"]`), n = +(MENU_N[key] || 0);
    return n && a ? { href, n, name: a.querySelector('span')?.textContent.trim() || href } : null;
  }).filter(Boolean).sort((a, b) => b.n - a.n);
  return rows.length ? rows.map(r => `<a class="cpn-wait" href="${r.href}">${esc(r.name)} <b>${r.n}</b></a>`).join('') : `<p class="muted">${esc(t('cp_w_none'))}</p>`;
}
function changes() {
  const c = H.changes || [];
  if (!c.length) return `<p class="muted">${esc(t('cp_ch_none'))}</p>`;
  return `<ul class="cpn-ch">${c.map(r => `<li><time datetime="${esc(r.at)}">${esc(fmtDateTime(r.at))}</time><div><b>${esc(!r.who || r.who === 'SQL Editor' ? t('cp_ch_system') : r.who)}</b>
    <span>${esc(label('cp_b_', r.tbl))} · ${esc(TR['cp_a_' + r.act] ? t('cp_a_' + r.act, { n: r.n }) : r.act)}</span>${(r.fields || []).length ? `<small class="muted">${esc(r.fields.join(', '))}</small>` : ''}</div></li>`).join('')}</ul>`;
}

/* ---------- the frame: head + tabs + pane ---------- */
function frame() {
  $('view').innerHTML = `<div id="cpHead"></div>
    <nav class="cpn-tabs" id="cpTabs" role="tablist" aria-label="${esc(t('cp_tabs'))}"></nav>
    <section id="cpPane" class="cpn-pane" role="tabpanel"></section>
    <section id="cpStorage" class="cpn-pane cpn-storage" role="tabpanel" hidden></section>`;
  drawHead();
}
function summary() {
  const all = tiles(), look = all.filter(x => ['bad', 'warn'].includes(x.light)), dark = all.filter(x => x.light === 'none');
  const lv = look.some(x => x.light === 'bad') ? 'bad' : look.length ? 'warn' : dark.length === all.length ? 'none' : 'ok';
  return { all, look, dark, lv };
}
function drawHead() {
  const { all, look, dark, lv } = summary(), focus = document.activeElement?.id === 'cpCheck';
  $('cpHead').innerHTML = `<div class="cpn-head"><div class="cpn-title"><span class="cpn-logo">${ci('shield', 26)}</span><div><h1>${esc(t('cp_title'))}</h1><p class="muted">${esc(t('cp_sub'))}</p></div></div>
      <button type="button" class="btn" id="cpCheck">${ci('refresh', 17)} <span></span></button></div>
    <section class="cpn-sum cpn-${lv}"><span class="cpn-orb cpn-${lv}" aria-hidden="true"><i></i></span><div>
      <h2>${esc(look.length ? t('cp_attention', { n: look.length }) : lv === 'none' ? t('cp_nodata') : t('cp_all_ok'))}</h2>
      ${look.length ? `<p class="cpn-chips">${look.map(x => `<a class="cpn-chip cpn-${x.light}" href="#cp-${x.id}">${ci(TILE_IC[x.id], 14)}${esc(t('cp_t_' + x.id))}</a>`).join('')}</p>` : ''}
      ${hLine(all)}
      <p class="muted small">${dark.length && lv !== 'none' ? esc(t('cp_unknown', { n: dark.map(x => t('cp_t_' + x.id)).join(', ') })) + ' · ' : ''}${esc(t('cp_checked', { t: ago(H.now) }))}</p></div>
      <div class="cpn-count" aria-hidden="true">${['ok', 'warn', 'bad'].map(l => `<span class="cpn-${l}"><b>${tiles().filter(x => x.light === l).length}</b></span>`).join('')}</div></section>`;
  $('cpCheck').onclick = checkNow; button(); if (focus) $('cpCheck').focus();
  $('cpHead').querySelectorAll('.cpn-chip').forEach(a => { a.onclick = (e) => { if (TAB !== 'overview') { e.preventDefault(); go('overview', a.getAttribute('href')); } }; });
}
function badge(id) {
  const T = H?.tiles || {};
  if (id === 'overview') { const n = summary().look.length; return n ? `<b class="cpn-badge cpn-${summary().lv}">${n}</b>` : ''; }
  if (id === 'jobs' && T.jobs?.bad) return `<b class="cpn-badge cpn-${light(T.jobs.light)}">${T.jobs.bad}</b>`;
  if (id === 'storage' && ['warn', 'bad'].includes(T.storage?.light)) return `<b class="cpn-badge cpn-${T.storage.light}">!</b>`;
  if (id === 'backups' && ['warn', 'bad'].includes(T.backup?.light)) return `<b class="cpn-badge cpn-${T.backup.light}">!</b>`;
  if (id === 'notices' && ['warn', 'bad'].includes(T.telegram?.light)) return `<b class="cpn-badge cpn-${T.telegram.light}">${T.telegram.n || '!'}</b>`;
  if (id === 'security' && ME && !ME.mfa_required) return '<b class="cpn-badge cpn-dotb" title=""></b>';
  return '';
}
function drawTabs() {
  $('cpTabs').innerHTML = TABS.filter(([, , tool]) => can(tool) || needs153(tool)).map(([id, ic]) =>
    `<button type="button" role="tab" class="cpn-tab" data-tab="${id}" aria-selected="${id === TAB}" tabindex="${id === TAB ? 0 : -1}">${ci(ic, 18)}<span>${esc(t('cp_tab_' + id))}</span>${badge(id)}</button>`).join('');
  $('cpTabs').querySelectorAll('[data-tab]').forEach(b => { b.onclick = () => go(b.dataset.tab); });
  $('cpTabs').onkeydown = (e) => {
    if (!['ArrowLeft', 'ArrowRight'].includes(e.key)) return;
    const bs = [...$('cpTabs').querySelectorAll('[data-tab]')], i = bs.findIndex(b => b.dataset.tab === TAB), n = bs[(i + (e.key === 'ArrowRight' ? 1 : -1) + bs.length) % bs.length];
    go(n.dataset.tab); n.focus();
  };
  const cur = $('cpTabs').querySelector('[aria-selected="true"]'); if (cur && cur.scrollIntoView && $('cpTabs').scrollWidth > $('cpTabs').clientWidth) cur.scrollIntoView({ block: 'nearest', inline: 'nearest' });
}
function go(tab, anchor) {
  TAB = tab;
  history.replaceState(null, '', anchor || (tab === 'overview' ? location.pathname + location.search : '#' + tab));
  drawTabs(); pane();
  if (anchor) { const el = document.querySelector(anchor); if (el) el.scrollIntoView({ behavior: 'smooth', block: 'center' }); }
}
function pane() {
  const P = $('cpPane'), S = $('cpStorage');
  const tool = TABS.find(x => x[0] === TAB)?.[2];
  S.hidden = TAB !== 'storage'; P.hidden = TAB === 'storage';
  if (TAB === 'storage') { if (window.SM) SM.mount(); return; }
  if (window.SM) SM.stop();
  if (needs153(tool) || (TAB === 'security' && !ME)) { P.innerHTML = `<div class="card">${emptyState('alert', t('cp_e_sql153'))}</div>`; if (TAB === 'security') security(P); return; }
  ({ overview, jobs, backups, errors, notices, changes: changesTab, team, security })[TAB](P);
}

/* ---------- Overview ---------- */
function overview(P) {
  $('view').querySelectorAll('details[data-d]').forEach(d => d.open ? OPEN.add(d.dataset.d) : OPEN.delete(d.dataset.d));   // what is open now stays open
  P.innerHTML = `<div class="cpn-grid">${tiles().map(tile).join('')}</div>
    <div class="cpn-two">
      <section class="card cpn-card"><h2>${ci('clock', 19)} ${esc(t('cp_w_h'))}</h2><div id="cpWait" class="cpn-waits">${waiting()}</div></section>
      ${ME ? alertsCard() : ''}
    </div>`;
  P.querySelectorAll('.cpn-go[href^="#"]').forEach(a => { a.onclick = (e) => { e.preventDefault(); go(a.getAttribute('href').slice(1)); }; });
  wireHist(P);
  P.querySelectorAll('[data-al]').forEach(i => { i.onchange = async () => {
    try { ME.alerts = await rpc('cp_alerts_set', { p_tile: i.dataset.al, p_on: i.checked }); toast(t('cp_al_saved')); }
    catch (e) { i.checked = !i.checked; toast(niceError(e), 'err'); }
  }; });
  const h = location.hash; if (/^#cp-/.test(h)) { const el = document.querySelector(h); if (el) { el.classList.add('cpn-flash'); setTimeout(() => el.classList.remove('cpn-flash'), 2400); } }
}
function alertsCard() {
  const on = ME.alerts || {}, edit = can('team');
  return `<section class="card cpn-card cpn-alerts"><h2>${ci('send', 19)} ${esc(t('cp_al_h'))}</h2><p class="muted small">${esc(t('cp_al_p'))}</p>
    <ul class="cpn-sw-list">${ORDER.map(id => `<li><span class="cpn-ic cpn-ic-${id} cpn-ic-s">${ci(TILE_IC[id], 15)}</span><span>${esc(t('cp_t_' + id))}${id === 'journal' ? `<small class="muted">${esc(t('cp_al_journal'))}</small>` : ''}</span>
      <label class="cpn-sw"><input type="checkbox" data-al="${id}"${on[id] ? ' checked' : ''}${edit ? '' : ' disabled'} aria-label="${esc(t('cp_t_' + id))}"><i></i></label></li>`).join('')}</ul>
    ${edit ? '' : `<p class="muted small">${esc(t('cp_al_readonly'))}</p>`}</section>`;
}

/* ---------- Jobs ---------- */
async function jobs(P, quiet) {
  if (!quiet || !C.jobs) P.innerHTML = skelPane();
  try { C.jobs = await rpc('cp_jobs'); } catch (e) { if (TAB === 'jobs') P.innerHTML = errHtml(e); return; }
  if (TAB !== 'jobs') return;   // all tabs share one box: a late answer must not cover the tab opened meanwhile
  const tl = Object.fromEntries((H.tiles?.jobs?.items || []).map(j => [j.name, j]));
  const list = C.jobs.jobs || [];
  const runs = C.jobs.runs || [];
  P.innerHTML = `${paneHead('clock', 'cp_tab_jobs', 'cp_jb_p')}
    ${list.length ? `<div class="cpn-jobs">${list.map(j => {
      const L = tl[j.name] || {}, lt = !j.active ? 'bad' : light(L.light || 'none');
      const dots = (j.last || []).slice().reverse().map(r => `<i class="cpn-run cpn-run-${r.status === 'succeeded' ? 'ok' : r.status === 'failed' ? 'bad' : 'none'}" title="${esc(fmtDateTime(r.at) + ' · ' + r.status + (r.msg && r.status === 'failed' ? ' · ' + r.msg : ''))}"></i>`).join('');
      const fail = (j.last || []).find(r => r.status === 'failed');
      return `<article class="cpn-job cpn-${lt}" data-job="${esc(j.name)}">
        <header><i class="cpn-dot cpn-${lt}" aria-hidden="true"></i><div><h3>${esc(label('cp_n_', j.name))}</h3><code>${esc(j.name)}</code></div>
          <span class="cpn-pill ${j.active ? 'cpn-ok' : 'cpn-bad'}">${esc(t(j.active ? 'cp_jb_active' : 'cp_jb_paused'))}</span></header>
        <p class="muted small">${esc(t('cp_jb_sched', { s: j.schedule }))} · ${esc(j.last?.[0] ? ago(j.last[0].at) : t('cp_jb_never'))}${L.code && L.code !== 'ok' && TR['cp_j_' + L.code] ? ' · ' + esc(t('cp_j_' + L.code)) : ''}</p>
        <div class="cpn-runs" aria-label="${esc(t('cp_jb_last'))}">${dots}<small class="muted">${esc(t('cp_jb_runs7', { n: j.runs7 }))}${j.fails7 ? ' · ' + esc(t('cp_jb_fails', { n: j.fails7 })) : ''}</small></div>
        ${fail && fail.msg ? `<p class="cpn-err-msg">${esc(fail.msg)}</p>` : ''}
        <div class="cpn-acts"><button type="button" class="btn ghost cpn-sm" data-run>${ci('play', 15)} ${esc(t('cp_jb_run'))}</button>
          ${j.name === 'cp-alerts' && j.active ? '' : `<button type="button" class="btn ghost cpn-sm" data-pause="${j.active ? 0 : 1}">${ci(j.active ? 'pause' : 'play', 15)} ${esc(t(j.active ? 'cp_jb_pause' : 'cp_jb_resume'))}</button>`}</div></article>`;
    }).join('')}</div>` : `<div class="card">${emptyState('clock', t('cp_jb_none'))}</div>`}
    ${runs.length ? `<section class="card cpn-card"><h2>${ci('history', 19)} ${esc(t('cp_jb_hist'))}</h2><ul class="cpn-log">${runs.map(r => `<li><time>${esc(fmtDateTime(r.at))}</time>
      <span><b>${esc(r.by_name || '—')}</b> ${esc(r.error === 'paused' ? t('cp_jr_paused') : r.error === 'started again' ? t('cp_jr_started') : t('cp_jr_ran'))} · ${esc(label('cp_n_', r.jobname))}</span>
      ${r.error && !['paused', 'started again'].includes(r.error) ? `<small class="cpn-bad-t">${esc(r.error)}</small>` : r.ms != null ? `<small class="muted">${r.ms} ms</small>` : ''}</li>`).join('')}</ul></section>` : ''}`;
  P.querySelectorAll('[data-job]').forEach(el => {
    const name = el.dataset.job, nice = label('cp_n_', name);
    el.querySelector('[data-run]').onclick = async (e) => {
      const b = e.currentTarget;   // gone once the event is over (after the question)
      if (!await ask(t('cp_jb_q_run', { x: nice }), { danger: false, ok: t('cp_jb_run') })) return;
      b.disabled = true;
      try {
        const r = await rpc('cp_job_run', { p_name: name });
        r.ok ? toast(t('cp_jb_ok', { ms: r.ms })) : toast(t('cp_jb_fail', { e: r.error }), 'err');
      } catch (er) { toast(/wait a minute/.test(er.message) ? t('cp_jb_wait') : niceError(er), 'err'); }
      jobs(P, true);
    };
    const pb = el.querySelector('[data-pause]');
    if (pb) pb.onclick = async () => {
      const on = pb.dataset.pause === '1';
      if (!on && !await ask(t('cp_jb_q_pause', { x: nice }), { danger: true, ok: t('cp_jb_pause') })) return;
      pb.disabled = true;
      try { await rpc('cp_job_pause', { p_name: name, p_active: on }); toast(t('cp_al_saved')); await load(true); }
      catch (er) { toast(/alert job/.test(er.message) ? t('cp_jb_alertjob') : niceError(er), 'err'); }
      jobs(P, true);
    };
  });
}

/* ---------- Backups ---------- */
async function backups(P) {
  P.innerHTML = skelPane();
  let r, log = [];
  try {
    [r, log] = await Promise.all([fnCall({ action: 'backups' }), rpc('cp_backup_log_list').catch(() => [])]);
    if (r.status === 403) throw new Error('cp: no rights');
    if (!r.ok) throw new Error(t('cp_bk_e_fn') + ` (${r.status})`);
  } catch (e) { if (TAB === 'backups') P.innerHTML = e instanceof TypeError ? `<div class="card">${emptyState('alert', t('cp_bk_e_fn'))}</div>` : errHtml(e); return; }
  if (TAB !== 'backups') return;
  const d = r.j, files = d.files || [], runs = d.runs || [];
  P.innerHTML = `${paneHead('archive', 'cp_tab_backups', 'cp_bk_p', `<button type="button" class="btn" id="cpBkNow"${d.can_start ? '' : ' disabled'}>${ci('play', 16)} <span>${esc(t('cp_bk_now'))}</span></button>`)}
    ${d.can_start ? '' : `<p class="cpn-note">${ci('key', 16)} <span>${esc(t('cp_bk_notoken'))}</span></p>`}
    <section class="card cpn-card"><h2>${ci('database', 19)} ${esc(t('cp_bk_files'))}</h2>
      ${files.length ? `<ul class="cpn-files">${files.map((f, i) => `<li><span class="cpn-fic">${ci('archive', 18)}</span><div><b>${esc(fmtDateTime(f.at))}</b>${i === 0 ? ` <span class="cpn-pill cpn-ok">${esc(t('cp_bk_newest'))}</span>` : ''}
        <small class="muted">${esc(f.key.split('/').pop())} · ${esc(size(f.bytes))} · ${esc(ago(f.at))}</small></div>
        <button type="button" class="btn ghost cpn-sm" data-dl="${esc(f.key)}">${ci('download', 15)} ${esc(t('cp_bk_dl'))}</button></li>`).join('')}</ul>` : `<p class="muted">${esc(t('cp_bk_none'))}</p>`}
    </section>
    <div class="cpn-two">
      <section class="card cpn-card"><h2>${ci('history', 19)} ${esc(t('cp_bk_runs'))}</h2>${runs.length ? `<ul class="cpn-log">${runs.map(w => {
        const k = w.status !== 'completed' ? 'progress' : w.result === 'success' ? 'success' : w.result === 'failure' ? 'failure' : 'cancelled';
        return `<li><time>${esc(fmtDateTime(w.at))}</time><span><i class="cpn-dot cpn-${k === 'success' ? 'ok' : k === 'failure' ? 'bad' : 'none'}"></i> ${esc(t('cp_run_' + k))}</span>${/^https:\/\/github\.com\//.test(w.url || '') ? `<a href="${esc(w.url)}" target="_blank" rel="noopener">${ci('ext', 14)}</a>` : ''}</li>`;
      }).join('')}</ul>` : `<p class="muted">—</p>`}</section>
      <section class="card cpn-card"><h2>${ci('users', 19)} ${esc(t('cp_bk_log'))}</h2>${(log || []).length ? `<ul class="cpn-log">${log.map(l => `<li><time>${esc(fmtDateTime(l.at))}</time><span><b>${esc(l.by_name || '—')}</b> ${esc(t('cp_bk_a_' + l.action))}${l.file ? ` · <code>${esc(l.file.split('/').pop())}</code>` : ''}</span></li>`).join('')}</ul>` : `<p class="muted">—</p>`}</section>
    </div>
    <details class="card cpn-card cpn-restore"><summary>${ci('alert', 17)} ${esc(t('cp_bk_restore'))}${ci('chev', 15)}</summary><p>${esc(t('cp_bk_restore_t'))}</p></details>`;
  P.querySelectorAll('[data-dl]').forEach(b => { b.onclick = async () => {
    if (!await ask(t('cp_bk_q_dl'), { danger: false, ok: t('cp_bk_dl') })) return;
    b.disabled = true;
    try {
      const x = await fnCall({ action: 'backup_url', key: b.dataset.dl });
      if (!x.ok || !/^https:\/\//.test(x.j.url || '')) throw new Error(x.j.error || t('cp_bk_e_fn'));
      location.href = x.j.url;
    } catch (e) { toast(e.message || t('cp_bk_e_fn'), 'err'); }
    b.disabled = false;
  }; });
  const now = $('cpBkNow');
  if (now) now.onclick = async () => {
    if (!await ask(t('cp_bk_q_now'), { danger: false, ok: t('cp_bk_now') })) return;
    now.disabled = true;
    try { const x = await fnCall({ action: 'backup_now' }); if (!x.ok) throw new Error(x.j.code === 'no_token' ? t('cp_bk_notoken') : t('cp_bk_e_fn') + ` (${x.status})`); toast(t('cp_bk_started')); }
    catch (e) { toast(e.message, 'err'); now.disabled = false; }
  };
}

/* ---------- Errors ---------- */
const ERR_IC = { page: 'page', job: 'clock', collect: 'database', journal: 'book', telegram: 'send', run: 'play' };
async function errors(P, quiet) {
  if (!quiet) P.innerHTML = skelPane();
  try { C.errors = await rpc('cp_errors', { p_days: ST.errDays }); } catch (e) { if (TAB === 'errors') P.innerHTML = errHtml(e); return; }
  if (TAB !== 'errors') return;
  const items = C.errors.items || [], pages = items.filter(x => x.src === 'page').length;
  P.innerHTML = `${paneHead('bug', 'cp_tab_errors', 'cp_er_p', pages ? `<button type="button" class="btn ghost" id="cpErClear">${ci('check', 16)} ${esc(t('cp_er_clear'))}</button>` : '')}
    ${chips('days', [1, 7, 30].map(n => [n, n === 1 ? t('cp_day1') : t('cp_days', { n })]), ST.errDays)}
    ${items.length ? `<ul class="cpn-errs">${items.map(x => `<li class="cpn-er cpn-er-${esc(x.src)}"><span class="cpn-fic">${ci(ERR_IC[x.src] || 'alert', 18)}</span>
      <div><div class="cpn-er-t"><span class="cpn-pill">${esc(TR['cp_er_s_' + x.src] ? t('cp_er_s_' + x.src) : x.src)}</span><b>${esc(x.src === 'job' || x.src === 'run' ? label('cp_n_', x.where) : x.where || '')}</b>
        ${+x.n > 1 ? `<span class="cpn-pill cpn-warn">${esc(t('cp_er_times', { n: x.n }))}</span>` : ''}<time class="muted">${esc(ago(x.at))}</time></div>
        <p class="cpn-err-msg">${esc(x.what || '—')}</p>
        <small class="muted">${esc([x.more, x.role ? roleName(x.role) : '', x.first && x.first !== x.at ? t('cp_er_first', { t: fmtDateTime(x.first) }) : ''].filter(Boolean).join(' · '))}</small></div>
      ${x.src === 'page' ? `<button type="button" class="btn ghost cpn-sm" data-fix="${esc(x.key)}">${ci('check', 15)} ${esc(t('cp_er_fixed'))}</button>` : ''}</li>`).join('')}</ul>`
      : `<div class="card cpn-empty-ok">${ci('shield', 34)}<p>${esc(t('cp_er_none'))}</p></div>`}`;
  P.querySelectorAll('[data-chip="days"]').forEach(b => { b.onclick = () => { ST.errDays = +b.dataset.v; errors(P); }; });
  P.querySelectorAll('[data-fix]').forEach(b => { b.onclick = async () => { b.disabled = true; try { await rpc('cp_err_clear', { p_key: b.dataset.fix }); errors(P, true); } catch (e) { toast(niceError(e), 'err'); b.disabled = false; } }; });
  const cl = $('cpErClear'); if (cl) cl.onclick = async () => { if (!await ask(t('cp_er_q_clear'), { danger: false })) return; try { await rpc('cp_err_clear', { p_key: null }); errors(P, true); } catch (e) { toast(niceError(e), 'err'); } };
}

/* ---------- Notices ---------- */
const NT = ['sent', 'waiting', 'retry', 'notg', 'muted', 'blocked', 'refused', 'expired'];
const NT_L = { sent: 'ok', waiting: 'warn', retry: 'warn', notg: 'none', muted: 'none', blocked: 'bad', refused: 'bad', expired: 'bad' };
async function notices(P, quiet) {
  if (!quiet) P.innerHTML = skelPane();
  try { C.notices = await rpc('cp_notices', { p_days: ST.ntDays, p_status: ST.ntStatus, p_q: ST.ntQ || null }); } catch (e) { if (TAB === 'notices') P.innerHTML = errHtml(e); return; }
  if (TAB !== 'notices') return;
  const d = C.notices, sums = d.sums || {}, total = Object.values(sums).reduce((a, b) => a + +b, 0), rows = d.rows || [];
  const keepFocus = document.activeElement?.id === 'cpNtQ', typed = keepFocus ? $('cpNtQ').value : ST.ntQ;   // letters typed during the search stay
  P.innerHTML = `${paneHead('bell', 'cp_tab_notices', 'cp_nt_p')}
    <div class="cpn-bar">${chips('ntdays', [1, 7, 30].map(n => [n, n === 1 ? t('cp_day1') : t('cp_days', { n })]), ST.ntDays)}
      <label class="cpn-search">${ci('search', 16)}<input id="cpNtQ" type="search" value="${esc(typed)}" placeholder="${esc(t('cp_nt_search'))}" aria-label="${esc(t('cp_nt_search'))}"></label></div>
    <div class="cpn-stats">${[['', t('cp_nt_all'), total, 'none']].concat(NT.filter(s => sums[s]).map(s => [s, t('cp_nt_s_' + s), sums[s], NT_L[s]])).map(([s, n, c, l]) =>
      `<button type="button" class="cpn-stat cpn-${l}" data-st="${s}" aria-pressed="${(ST.ntStatus || '') === s}"><b>${c}</b><span>${esc(n)}</span></button>`).join('')}</div>
    <p class="muted small">${esc(t('cp_nt_people', { n: d.people ?? 0 }))}${rows.length >= 200 ? ' · ' + esc(t('cp_nt_last200')) : ''}</p>
    ${rows.length ? `<ul class="cpn-nts">${rows.map(r => `<li><span class="cpn-dot cpn-${NT_L[r.st] || 'none'}" aria-hidden="true"></span>
      <div><b>${esc(r.title)}</b><small class="muted">${esc(r.who || '—')} · ${esc(roleName(r.role))} · <code>${esc(r.kind)}</code> · ${esc(fmtDateTime(r.at))}</small>
        ${r.note ? `<p class="cpn-err-msg">${esc(r.note)}</p>` : r.st === 'notg' ? `<small class="muted">${esc(t('cp_nt_h_notg'))}</small>` : ''}</div>
      <span class="cpn-nt-st"><span class="cpn-pill cpn-${NT_L[r.st] || 'none'}">${esc(t('cp_nt_s_' + r.st))}</span>${r.seen ? `<small class="muted">${ci('check', 13)} ${esc(t('cp_nt_seen'))}</small>` : ''}</span></li>`).join('')}</ul>`
      : `<div class="card">${emptyState('bell', t('cp_nt_none'))}</div>`}`;
  P.querySelectorAll('[data-chip="ntdays"]').forEach(b => { b.onclick = () => { ST.ntDays = +b.dataset.v; notices(P); }; });
  P.querySelectorAll('[data-st]').forEach(b => { b.onclick = () => { ST.ntStatus = b.dataset.st || null; notices(P, true); }; });
  let tm = 0; const q = $('cpNtQ');
  q.oninput = () => { clearTimeout(tm); tm = setTimeout(() => { ST.ntQ = q.value.trim(); notices(P, true); }, 350); };
  if (keepFocus) { q.focus(); q.setSelectionRange(q.value.length, q.value.length); }
}

/* ---------- Changes ---------- */
function changesTab(P) {
  P.innerHTML = `${paneHead('history', 'cp_ch_h', 'cp_ch_p')}<section class="card cpn-card">${changes()}</section>`;
}

/* ---------- Team ---------- */
async function team(P, quiet) {
  if (!quiet) P.innerHTML = skelPane();
  try { C.team = await rpc('cp_team_list'); } catch (e) { if (TAB === 'team') P.innerHTML = errHtml(e); return; }
  if (TAB !== 'team') return;
  P.innerHTML = `${paneHead('users', 'cp_tab_team', 'cp_tm_p')}
    <div class="cpn-team">${C.team.map(a => {
      const all = !a.tools, tools = a.tools || TOOLS;
      return `<article class="cpn-mate${a.me ? ' cpn-me' : ''}" data-id="${esc(a.id)}">
        <header><span class="cpn-av">${esc(initials(a.name || a.email || '?'))}</span><div><h3>${esc(a.name || '—')}${a.me ? ` <span class="cpn-pill">${esc(t('cp_tm_me'))}</span>` : ''}</h3>
          <small class="muted">${esc(a.email || '')}${a.last_in ? ' · ' + esc(t('cp_tm_last', { t: ago(a.last_in) })) : ''}</small></div>
          <span class="cpn-pills">${a.mfa ? `<span class="cpn-pill cpn-ok">${ci('shield', 13)} ${esc(t('cp_tm_mfa_on'))}</span>` : ''}${a.tg ? `<span class="cpn-pill cpn-ok">${ci('send', 13)} ${esc(t('cp_tm_tg'))}</span>` : ''}${!a.mfa && !a.tg ? `<span class="cpn-pill cpn-warn">${ci('alert', 13)} ${esc(t('cp_tm_none'))}</span>` : ''}${!a.mfa && !a.tg && a.reminded ? `<span class="cpn-pill">${ci('bell', 13)} ${esc(t('cp_tm_reminded', { t: ago(a.reminded) }))}</span>` : ''}</span></header>
        <label class="cpn-all"><span class="cpn-sw"><input type="checkbox" data-all${all ? ' checked' : ''}${a.me ? ' disabled' : ''}><i></i></span>${esc(t('cp_tm_all'))}</label>
        <div class="cpn-tools"${all ? ' hidden' : ''}>${TOOLS.map(x => `<label class="cpn-tool"><input type="checkbox" data-tool="${x}"${tools.includes(x) ? ' checked' : ''}${a.me ? ' disabled' : ''}><span>${esc(t('cp_tool_' + x))}</span></label>`).join('')}</div>
        ${!a.me && a.mfa ? `<div class="cpn-acts"><button type="button" class="btn ghost cpn-sm" data-reset>${ci('phone', 15)} ${esc(t('cp_tm_reset'))}</button></div>` : ''}</article>`;
    }).join('')}</div>`;
  P.querySelectorAll('[data-id]').forEach(el => {
    const id = el.dataset.id, a = C.team.find(x => x.id === id);
    if (a.me) return;
    const save = async () => {
      const all = el.querySelector('[data-all]').checked;
      el.querySelector('.cpn-tools').hidden = all;
      const tools = all ? null : [...el.querySelectorAll('[data-tool]:checked')].map(i => i.dataset.tool);
      try { await rpc('cp_team_set', { p_id: id, p_tools: tools }); toast(t('cp_tm_done')); } catch (e) { toast(niceError(e), 'err'); team(P, true); }
    };
    el.querySelectorAll('input').forEach(i => { i.onchange = save; });
    const rb = el.querySelector('[data-reset]');
    if (rb) rb.onclick = async () => {
      if (!await ask(t('cp_tm_q_reset', { n: a.name || a.email }), { danger: true, ok: t('cp_tm_reset') })) return;
      try { await rpc('cp_team_mfa_reset', { p_id: id }); toast(t('cp_tm_done')); team(P, true); } catch (e) { toast(niceError(e), 'err'); }
    };
  });
}

/* ---------- Security: two-factor login ---------- */
async function security(P) {
  const box = document.createElement('div'); box.className = 'cpn-sec'; box.innerHTML = skelPane();
  if (ME) P.innerHTML = ''; P.appendChild(box);
  let factors = [], aal = ME?.aal || 'aal1', list = null;
  try { const r = await sb.auth.mfa.listFactors(); factors = (r.data?.totp || []).filter(f => f.status === 'verified'); } catch { /* old library or fake: none */ }
  try { const r = await sb.auth.mfa.getAuthenticatorAssuranceLevel(); if (aal !== 'aal2') aal = r.data?.currentLevel || aal; } catch { /* keep what the database said */ }   // the database also counts a Telegram code (sql/154)
  if (ME && can('team')) { try { list = await rpc('cp_team_list'); } catch { list = null; } }
  const req = !!ME?.mfa_required, mine = factors.length > 0, without = (list || []).filter(a => !a.mfa && !a.tg), tgOn = ME && 'tg' in ME;
  const remindable = without.filter(a => !a.me && 'reminded' in a);   // 'reminded' = sql/155 was run
  const nextUrl = 'mfa.html?setup=1&next=' + encodeURIComponent('control.html#security');
  box.innerHTML = `${paneHead('lock', 'cp_sc_h', 'cp_sc_p')}
    <div class="cpn-two">
      <section class="card cpn-card cpn-mine ${mine ? 'cpn-ok' : 'cpn-warn'}"><div class="cpn-big">${ci(mine ? 'shield' : 'phone', 34)}</div>
        <h2>${esc(t(mine ? 'cp_sc_mine_on' : 'cp_sc_mine_off'))}</h2>
        <p class="muted small">${esc(t('cp_sc_session', { a: t(aal === 'aal2' ? 'cp_sc_aal2' : 'cp_sc_aal1') }))}</p>
        <div class="cpn-acts">${mine ? `<button type="button" class="btn ghost" id="cpScRemove"${req ? ' disabled' : ''}>${ci('x', 16)} ${esc(t('cp_sc_remove'))}</button>`
          : `<a class="btn" href="${esc(nextUrl)}">${ci('key', 16)} ${esc(t('cp_sc_setup'))}</a>`}</div>
        ${mine && req ? `<p class="muted small">${esc(t('cp_sc_cant_remove'))}</p>` : ''}
        ${tgOn ? `<div class="cpn-tgline ${ME.tg ? 'cpn-ok' : 'cpn-warn'}">${ci('send', 18)}<div><b>${esc(t(ME.tg ? 'cp_sc_tg_on' : 'cp_sc_tg_off'))}</b>
          ${ME.tg_step ? `<small class="muted">${esc(t('cp_sc_tg_done'))}</small>` : ''}</div>
          ${ME.tg ? `<a class="btn ghost cpn-sm" href="${esc('mfa.html?tg=1&next=' + encodeURIComponent('control.html#security'))}">${esc(t('cp_sc_tg_try'))}</a>` : `<a class="btn ghost cpn-sm" href="profile.html#notify">${esc(t('cp_sc_profile'))}</a>`}</div>` : ''}</section>
      ${ME && can('team') ? `<section class="card cpn-card"><h2>${ci('users', 19)} ${esc(t('cp_sc_rule'))}</h2>
        <label class="cpn-all cpn-rule"><span class="cpn-sw"><input type="checkbox" id="cpScRule"${req ? ' checked' : ''}${!req && aal !== 'aal2' ? ' disabled' : ''}><i></i></span>
          <span>${esc(t(req ? 'cp_sc_rule_on' : 'cp_sc_rule_off'))}</span></label>
        ${!req && aal !== 'aal2' ? `<p class="cpn-note">${ci('key', 16)} <span>${esc(t('cp_sc_need_aal2'))}</span></p>` : ''}
        ${list ? `<p class="small">${esc(t('cp_sc_ready', { n: list.length - without.length }))} · <b>${esc(t('cp_sc_without', { n: without.length }))}</b>${without.length ? ': ' + esc(without.map(a => a.name || a.email).join(', ')) : ''}</p>` : ''}
        ${remindable.length ? `<div class="cpn-acts cpn-remind"><button type="button" class="btn ghost cpn-sm" id="cpScRemind">${ci('bell', 15)} ${esc(t('cp_sc_remind'))}</button>
          <small class="muted">${esc(t('cp_sc_remind_p'))}</small></div>` : ''}
        <details class="cpn-restore"><summary>${ci('alert', 16)} SQL${ci('chev', 15)}</summary><p class="small">${esc(t('cp_sc_emergency'))}</p></details></section>` : ''}
    </div>`;
  const rm = $('cpScRemove');
  if (rm) rm.onclick = async () => {
    if (!await ask(t('cp_sc_q_remove'), { danger: true, ok: t('cp_sc_remove') })) return;
    try { for (const f of factors) { const { error } = await sb.auth.mfa.unenroll({ factorId: f.id }); if (error) throw error; } toast(t('cp_tm_done')); security(P); }
    catch (e) { toast(niceError(e), 'err'); }
  };
  const rmd = $('cpScRemind');
  if (rmd) rmd.onclick = async () => {
    if (!await ask(t('cp_sc_remind_q', { n: remindable.length, names: remindable.map(a => a.name || a.email).join(', ') }), { ok: t('cp_sc_remind') })) return;
    rmd.disabled = true;
    try {
      const r = await rpc('cp_mfa_remind');
      toast(r.sent ? t('cp_sc_remind_sent', { n: r.sent }) : t('cp_sc_remind_none'));
      security(P);
    } catch (e) { rmd.disabled = false; toast(niceError(e), 'err'); }
  };
  const rule = $('cpScRule');
  if (rule) rule.onchange = async () => {
    const on = rule.checked;
    if (!await ask(on ? t('cp_sc_q_on', { n: without.length }) : t('cp_sc_q_off'), { danger: !on })) { rule.checked = !on; return; }
    try { await rpc('cp_mfa_set', { p_on: on }); try { sessionStorage.removeItem('kq-mfa-n'); } catch { /* private mode */ } toast(t('cp_tm_done')); await load(true); security(P); }
    catch (e) { rule.checked = !on; toast(/code first/.test(e.message) ? t('cp_sc_need_aal2') : niceError(e), 'err'); }
  };
}

/* ---------- shared bits of the tabs ---------- */
function paneHead(ic, title, sub, right = '') {
  return `<div class="cpn-phead"><span class="cpn-logo cpn-logo-s">${ci(ic, 21)}</span><div><h2>${esc(t(title))}</h2><p class="muted">${esc(t(sub))}</p></div>${right}</div>`;
}
function chips(name, opts, cur) {
  return `<div class="cpn-seg" role="group">${opts.map(([v, l]) => `<button type="button" data-chip="${name}" data-v="${v}" aria-pressed="${String(v) === String(cur)}">${esc(l)}</button>`).join('')}</div>`;
}
const skelPane = () => `<div class="card skel" style="height:120px"></div><div class="card skel" style="height:220px;margin-top:14px"></div>`;
