// Control panel (control.html, sql/150), administrators only: one light for each thing that must work behind the website and the portal.
// Labels control-i18n.js (cp_), styles control.css (cpn-). Data only from cp_home(); the lights are decided in the database (cp_state),
// this page draws them. One exception: the journal light goes off in a school holiday (calendar in data/timetable.json).
// "Check now" calls the Edge Function storage-monitor (the same as on storage.html), then the page reads cp_home again.
const $ = (id) => document.getElementById(id);
const FN = SUPABASE_URL + '/functions/v1/storage-monitor';
const ORDER = ['site', 'backup', 'storage', 'oracle', 'jobs', 'telegram', 'journal'];
const ICON = { site: 'globe', backup: 'shield', storage: 'database', oracle: 'layers', jobs: 'clock', telegram: 'send', journal: 'notebook' };
const LINK = { storage: 'storage.html', oracle: 'storage.html', journal: 'journal.html' };
const LIGHTS = ['ok', 'warn', 'bad', 'none'];
let H = null, BREAKS = [], OPEN = new Set(), BUSY = false;

/* ---------- small helpers ---------- */
function ago(at) {
  const s = (Date.now() - new Date(at)) / 1000;
  if (s < 90) return t('cp_u_now');
  if (s < 5400) return t('cp_u_min', { n: Math.round(s / 60) });
  if (s < 86400 * 2) return t('cp_u_h', { n: Math.round(s / 3600) });
  return t('cp_u_d', { n: Math.round(s / 86400) });
}
const when = (at) => at ? `${fmtDateTime(at)} (${ago(at)})` : '—';
const size = (b) => b >= 1048576 ? (b / 1048576).toFixed(1) + ' MB' : Math.max(1, Math.round((b || 0) / 1024)) + ' KB';
const label = (prefix, name) => { const k = prefix + String(name).replace(/-/g, '_'); return TR[k] ? t(k) : String(name); };   // a new job or list shows its own name
const light = (x) => LIGHTS.includes(x) ? x : 'none';

/* ---------- start ---------- */
(async () => {
  const me = await getMe();
  if (!me) return location.replace('index.html');
  if (me.profile.role !== 'admin' || !requireFeature('control')) return location.replace('dashboard.html');
  fillUser(me.profile, me.user);
  $('nav').innerHTML = navHtml('cp_title', me.profile);
  document.addEventListener('kq-menu-n', () => { const b = $('cpWait'); if (b) b.innerHTML = waiting(); });
  try { const r = await fetch('data/timetable.json'); if (r.ok) BREAKS = (await r.json()).cal?.breaks || []; } catch { /* no calendar: the journal light stays as the database says */ }
  await load();
  setInterval(() => { if (!document.hidden) load(true); }, 60000);
  document.addEventListener('visibilitychange', () => { if (!document.hidden) load(true); });
})();

async function load(quiet) {
  if (quiet && BUSY) return;
  try {
    const { data, error } = await sb.rpc('cp_home');
    if (error) throw error;
    H = data; draw();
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
    const { data: s } = await sb.auth.getSession();
    const r = await fetch(FN, { method: 'POST', headers: { Authorization: 'Bearer ' + s.session?.access_token, apikey: SUPABASE_KEY, 'Content-Type': 'application/json' }, body: JSON.stringify({ action: 'collect' }) });
    if (!r.ok) throw new Error(`${t('cp_e_fn')} (${r.status})`);
    await load(); toast(t('cp_refreshed'));
  } catch (e) { toast(e instanceof TypeError ? t('cp_e_fn') : e.message || t('cp_e_fn'), 'err'); }
  BUSY = false; button();
}
function button() {
  const b = $('cpCheck'); if (!b) return;
  b.disabled = BUSY; b.querySelector('span').textContent = t(BUSY ? 'cp_refreshing' : 'cp_refresh');
}

/* ---------- one tile ---------- */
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
function tile(x) {
  const m = more(x), wide = ['warn', 'bad'].includes(x.light) && ['site', 'oracle'].includes(x.id);   // what is wrong is readable at once
  return `<article class="cpn-tile cpn-${x.light}" id="cp-${x.id}">
    <header><span class="cpn-ic">${icon(ICON[x.id], 20)}</span><h2>${esc(t('cp_t_' + x.id))}</h2><span class="cpn-light"><i class="cpn-dot cpn-${x.light}" aria-hidden="true"></i>${esc(t('cp_l_' + x.light))}</span></header>
    <p>${esc(sentence(x))}</p>
    ${!m ? '' : wide ? m : `<details data-d="${x.id}"${OPEN.has(x.id) ? ' open' : ''}><summary>${esc(t('cp_details'))}${icon('chevDown', 15)}</summary>${m}</details>`}
    ${LINK[x.id] ? `<a class="cpn-go" href="${LINK[x.id]}">${esc(t('cp_open'))}<span class="cpn-sr"> ${esc(t('cp_t_' + x.id))}</span> ${icon('arrowRight', 15)}</a>` : ''}</article>`;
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

/* ---------- the whole page ---------- */
function draw() {
  const all = tiles(), look = all.filter(x => ['bad', 'warn'].includes(x.light)), dark = all.filter(x => x.light === 'none');
  const lv = look.some(x => x.light === 'bad') ? 'bad' : look.length ? 'warn' : dark.length === all.length ? 'none' : 'ok';
  const focus = document.activeElement?.id === 'cpCheck';
  $('view').querySelectorAll('details[data-d]').forEach(d => d.open ? OPEN.add(d.dataset.d) : OPEN.delete(d.dataset.d));   // what is open now stays open
  $('view').innerHTML = `<div class="cpn-head"><div><h1>${esc(t('cp_title'))}</h1><p class="muted">${esc(t('cp_sub'))}</p></div>
      <button type="button" class="btn" id="cpCheck">${icon('check', 17)} <span></span></button></div>
    <section class="cpn-sum cpn-${lv}"><i class="cpn-dot cpn-${lv}" aria-hidden="true"></i><div>
      <h2>${esc(look.length ? t('cp_attention', { n: look.length }) : lv === 'none' ? t('cp_nodata') : t('cp_all_ok'))}</h2>
      ${look.length ? `<p>${look.map(x => `<a href="#cp-${x.id}">${esc(t('cp_t_' + x.id))}</a>`).join(' · ')}</p>` : ''}
      <p class="muted small">${dark.length && lv !== 'none' ? esc(t('cp_unknown', { n: dark.map(x => t('cp_t_' + x.id)).join(', ') })) + ' · ' : ''}${esc(t('cp_checked', { t: ago(H.now) }))}</p></div></section>
    <div class="cpn-grid">${all.map(tile).join('')}</div>
    <section class="card mt"><h2>${esc(t('cp_w_h'))}</h2><div id="cpWait" class="cpn-waits">${waiting()}</div></section>
    <section class="card mt"><h2>${esc(t('cp_ch_h'))}</h2><p class="muted small">${esc(t('cp_ch_p'))}</p>${changes()}</section>`;
  $('cpCheck').onclick = checkNow; button(); if (focus) $('cpCheck').focus();
}
