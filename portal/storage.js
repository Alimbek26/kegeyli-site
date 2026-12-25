// Storage dashboard (storage.html, sql/145), admins only: how full GitHub, Supabase, Cloudflare R2 and the Oracle server are.
// Labels storage-i18n.js (sm_), styles storage.css (smd-). Data only from sd_home(days); "Refresh now" calls the Edge Function
// storage-monitor with the admin's token (it saves new snapshots, then the page reads sd_home again).
// Then "Clean-up tips" (cleanCard, sql/152) ← sd_cleanup_info(); switch → sd_cleanup_set, "Tidy now" → sd_cleanup_now.
// Below the cards: "Where the space goes" (featCard, sql/151) = sizes per portal feature from sd_home().features.
// The Oracle card is fed by _src/tools/oracle-agent (every 5 min); the page re-reads every 60 s while it is open.
// Since sql/153 this page lives inside the control panel (control.html#storage): control.js sets window.SM_EMBED and calls SM.mount();
// storage.html only sends people there.
(() => {   // one closed block: the control panel loads this file next to control.js, whose names are the same
const $ = (id) => document.getElementById(id);
const ROOT = () => document.getElementById(window.SM_EMBED ? 'cpStorage' : 'view');
const FN = SUPABASE_URL + '/functions/v1/storage-monitor';
const INSTALL = 'curl -fsSL https://raw.githubusercontent.com/Alimbek26/kegeyli-site/main/_src/tools/oracle-agent/install.sh -o /tmp/kq-install.sh && sudo sh /tmp/kq-install.sh';
const RANGES = [7, 30, 90, 365];
let ME = null, H = null, KEYSHOWN = false, DAYS = (() => { try { return +(localStorage.getItem('kq-sm-days') || 30); } catch { return 30; } })(), OPEN = new Set(), TIMER = 0, CL = null;
if (!RANGES.includes(DAYS)) DAYS = 30;
const fill = (s, v) => Object.entries(v).reduce((a, [k, x]) => a.split('{' + k + '}').join(x), s);

/* ---------- numbers ---------- */
function bytes(n) {
  if (n == null || isNaN(n)) return '—';
  const u = ['B', 'KB', 'MB', 'GB', 'TB']; let i = 0, v = +n;
  while (v >= 1024 && i < u.length - 1) { v /= 1024; i++; }
  return (v >= 100 || i === 0 ? Math.round(v) : v.toFixed(v >= 10 ? 1 : 2)) + ' ' + u[i];
}
const num = (n) => n == null ? '—' : Number(n).toLocaleString(LANG === 'kaa' ? 'uz' : LANG);
const pct = (u, l) => (u == null || !l) ? null : Math.max(0, Math.min(100, 100 * u / l));
const level = (p) => p == null ? 'none' : p >= 90 ? 'bad' : p >= 70 ? 'warn' : 'ok';
function span(sec) {
  sec = Math.max(0, Math.round(sec));
  if (sec < 3600) return fill(t('sm_u_min'), { n: Math.max(1, Math.round(sec / 60)) });
  if (sec < 86400 * 2) return fill(t('sm_u_h'), { n: Math.round(sec / 3600) });
  return fill(t('sm_u_d'), { n: Math.round(sec / 86400) });
}
const ago = (at) => at ? fill(t('sm_ago'), { x: span((Date.now() - new Date(at)) / 1000) }) : t('sm_never');

/* ---------- start ---------- */
window.SM = {   // control.js: the Storage tab
  mount() { if (!ROOT()) return; if (!H) ROOT().innerHTML = '<div class="card skel" style="height:160px"></div>'; else draw(); load(); clearInterval(TIMER); TIMER = setInterval(() => { if (!document.hidden && ROOT()?.isConnected && !ROOT().hidden) load(true); }, 60000); },
  stop() { clearInterval(TIMER); },
  load: (quiet) => load(quiet),   // tests and the control panel
};
if (!window.SM_EMBED) (async () => {
  ME = await getMe();
  if (!ME) return location.replace('index.html');
  if (ME.profile.role !== 'admin' || !requireFeature('storage')) return location.replace('dashboard.html');
  fillUser(ME.profile, ME.user);
  $('nav').innerHTML = navHtml('sm_title', ME.profile);
  await load();
  TIMER = setInterval(() => { if (!document.hidden) load(true); }, 60000);
  document.addEventListener('visibilitychange', () => { if (!document.hidden) load(true); });
})();

async function load(quiet) {
  if (quiet && KEYSHOWN) return;   // never wipe a key that is shown only once
  KEYSHOWN = false;   // the page is drawn again now: the key is gone, so the 60-second refresh may go on
  try {
    const [home, cl] = await Promise.all([sb.rpc('sd_home', { p_days: DAYS }), sb.rpc('sd_cleanup_info')]);
    if (home.error) throw home.error;
    if (quiet && KEYSHOWN) return;   // a key was made while this refresh was on its way
    CL = cl.error ? null : cl.data;   // null = sql/152 not run: no card
    H = home.data; draw();
  } catch (e) {
    if (quiet && H) return;
    const m = String(e?.message || e);
    const txt = /sd: no rights/.test(m) ? t('sm_e_rights') : /sd_home|does not exist|PGRST202/.test(m) ? t('sm_e_sql') : niceError(e);
    ROOT().innerHTML = `<div class="card">${emptyState('alert', txt)}</div>`;
  }
}

async function refresh(btn) {
  btn.disabled = true; btn.classList.add('spin');
  btn.querySelector('span').textContent = t('sm_refreshing');
  try {
    const { data: s } = await sb.auth.getSession();
    const r = await fetch(FN, { method: 'POST', headers: { Authorization: 'Bearer ' + s.session?.access_token, apikey: SUPABASE_KEY, 'Content-Type': 'application/json' }, body: JSON.stringify({ action: 'collect' }) });
    if (!r.ok) throw new Error(t('sm_e_fn') + ' (' + r.status + ')');
    await load(); toast(t('sm_refreshed'));
  } catch (e) { toast(e.message || t('sm_e_fn'), 'err'); if (btn.isConnected) { btn.disabled = false; btn.classList.remove('spin'); btn.querySelector('span').textContent = t('sm_refresh'); } }
}

/* ---------- forecast: straight line through the points (least squares), days until the limit ---------- */
function forecast(pts, limit) {
  const p = pts.filter(x => x.v != null);
  if (p.length < 3 || !limit) return { txt: t('sm_few_points'), cls: '' };
  const x0 = p[0].t, xs = p.map(q => (q.t - x0) / 86400000), ys = p.map(q => q.v);
  const n = xs.length, mx = xs.reduce((a, b) => a + b) / n, my = ys.reduce((a, b) => a + b) / n;
  let sxy = 0, sxx = 0; xs.forEach((x, i) => { sxy += (x - mx) * (ys[i] - my); sxx += (x - mx) ** 2; });
  if (!sxx || xs[n - 1] - xs[0] < 0.5) return { txt: t('sm_few_points'), cls: '' };
  const slope = sxy / sxx, last = ys[n - 1];
  if (slope <= Math.max(1, last) * 1e-5) return { txt: t('sm_not_growing'), cls: 'ok', slope: 0 };
  const d = (limit - last) / slope;
  const txt = d > 730 ? fill(t('sm_years_full'), { y: Math.round(d / 365) }) : fill(t('sm_days_full'), { d: Math.max(0, Math.round(d)) });
  return { txt, cls: d < 30 ? 'bad' : d < 120 ? 'warn' : 'ok', slope };
}

/* ---------- pieces of the page ---------- */
function ring(p, size = 112) {
  const r = (size - 14) / 2, c = 2 * Math.PI * r, off = c * (1 - (p ?? 0) / 100);
  return `<div class="smd-ring smd-${level(p)}" style="width:${size}px;height:${size}px">
    <svg viewBox="0 0 ${size} ${size}" aria-hidden="true"><circle cx="${size / 2}" cy="${size / 2}" r="${r}" class="smd-ring-bg"/>
    <circle cx="${size / 2}" cy="${size / 2}" r="${r}" class="smd-ring-fg" stroke-dasharray="${c.toFixed(1)}" stroke-dashoffset="${off.toFixed(1)}" transform="rotate(-90 ${size / 2} ${size / 2})"/></svg>
    <b>${p == null ? '—' : (p < 1 && p > 0 ? '<1' : Math.round(p))}<small>%</small></b></div>`;
}
function bar(label, used, limit, show = bytes, extra = '') {
  const p = pct(used, limit);
  return `<div class="smd-bar smd-${level(p)}"><div class="smd-bar-t"><span>${esc(label)}</span><b>${limit ? esc(fill(t('sm_used_of'), { u: show(used), l: show(limit) })) : esc(show(used))}</b></div>
    <div class="smd-track" role="meter" aria-label="${esc(label)}" aria-valuemin="0" aria-valuemax="100" aria-valuenow="${p == null ? 0 : Math.round(p)}"><i style="width:${p ?? 0}%"></i></div>${extra ? `<small class="muted">${extra}</small>` : ''}</div>`;
}
// small area chart of one series; y from 0 so growth is honest
function spark(pts, limit, show = bytes) {
  const p = pts.filter(x => x.v != null);
  if (p.length < 2) return `<div class="smd-spark smd-spark-empty muted">${esc(t('sm_few_points'))}</div>`;
  const W = 320, Hh = 86, t0 = p[0].t, t1 = p[p.length - 1].t || t0 + 1, max = Math.max(...p.map(q => q.v)) * 1.15 || 1;
  const X = (tt) => ((tt - t0) / Math.max(t1 - t0, 1)) * W, Y = (v) => Hh - 4 - (v / max) * (Hh - 10);
  const line = p.map((q, i) => (i ? 'L' : 'M') + X(q.t).toFixed(1) + ' ' + Y(q.v).toFixed(1)).join(' ');
  const area = line + ` L${W} ${Hh} L0 ${Hh} Z`;
  const lim = limit && limit <= max ? `<line x1="0" x2="${W}" y1="${Y(limit)}" y2="${Y(limit)}" class="smd-lim"/>` : '';
  const last = p[p.length - 1];
  return `<div class="smd-spark"><svg viewBox="0 0 ${W} ${Hh}" preserveAspectRatio="none" role="img" aria-label="${esc(t('sm_history'))}">
    <path d="${area}" class="smd-area"/><path d="${line}" class="smd-line" vector-effect="non-scaling-stroke"/>${lim}</svg>
    <div class="smd-spark-ax muted"><span>${esc(fmtDate(new Date(t0)))}</span><span>${esc(show(last.v))}</span></div></div>`;
}
function series(src, key) {
  return (H.history || []).filter(h => h.s === src).map(h => ({ t: new Date(h.t).getTime(), v: h.v?.[key] == null ? null : +h.v[key] }));
}
function trend(pts, limit) {
  const f = forecast(pts, limit);
  const g = f.slope ? ` · ${fill(t('sm_grow_day'), { x: bytes(f.slope) })}` : '';
  return `<span class="smd-chip smd-${f.cls || 'none'}">${esc(f.txt)}${esc(g)}</span>`;
}
function head(src, title, sub, logo, at) {
  const fail = H.failed?.[src];
  return `<header class="smd-card-h"><span class="smd-logo smd-logo-${src}">${logo}</span><div><h2>${esc(title)}</h2><small class="muted">${esc(sub)}</small></div>
    <span class="smd-when muted" title="${esc(at ? fmtDateTime(at) : '')}">${esc(ago(at))}</span></header>
    ${fail && (!at || new Date(fail.at) > new Date(at)) ? `<p class="smd-fail">${icon('alert', 15)} ${esc(fill(t('sm_failed'), { e: fail.error || '?' }))}</p>` : ''}`;
}
function details(id, inner) {
  if (!inner) return '';
  return `<details class="smd-more" data-d="${id}"${OPEN.has(id) ? ' open' : ''}><summary>${esc(t('sm_details'))}${icon('chevDown', 15)}</summary><div>${inner}</div></details>`;
}
const list = (title, rows) => rows.length ? `<h3>${esc(title)}</h3><ul class="smd-list">${rows.join('')}</ul>` : '';

const LOGO = {
  github: '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12 2a10 10 0 0 0-3.2 19.5c.5.1.7-.2.7-.5v-1.7c-2.8.6-3.4-1.2-3.4-1.2-.4-1.2-1.1-1.5-1.1-1.5-.9-.6.1-.6.1-.6 1 .1 1.5 1 1.5 1 .9 1.6 2.4 1.1 3 .9.1-.7.4-1.1.6-1.4-2.2-.3-4.6-1.1-4.6-5a3.9 3.9 0 0 1 1-2.7 3.6 3.6 0 0 1 .1-2.7s.8-.3 2.8 1a9.6 9.6 0 0 1 5 0c1.9-1.3 2.8-1 2.8-1 .5 1.4.2 2.4.1 2.7a3.9 3.9 0 0 1 1 2.7c0 3.9-2.4 4.7-4.6 5 .4.3.7.9.7 1.9v2.8c0 .3.2.6.7.5A10 10 0 0 0 12 2z"/></svg>',
  supabase: '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M13.3 21.6c-.5.6-1.6.3-1.6-.5V14H4.4c-1.3 0-2-1.5-1.2-2.5l7.5-9.1c.5-.6 1.6-.3 1.6.5V10h7.3c1.3 0 2 1.5 1.2 2.5z"/></svg>',
  r2: '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" d="M6.5 18a4.5 4.5 0 0 1-.4-9A6 6 0 0 1 17.7 8a5 5 0 0 1-.2 10z"/></svg>',
  cl: '<svg viewBox="0 0 24 24" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 6h18"/><path d="M8 6V4h8v2"/><path d="m6 6 1 14h10l1-14"/><path d="M10 11v5M14 11v5"/></g></svg>',
  fx: '<svg viewBox="0 0 24 24" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"><path d="m12 3 9 5-9 5-9-5z"/><path d="m3 13 9 5 9-5"/></g></svg>',
  oracle: '<svg viewBox="0 0 24 24" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><rect x="3" y="4" width="18" height="7" rx="2"/><rect x="3" y="13" width="18" height="7" rx="2"/><path d="M7 7.5h.01M7 16.5h.01"/></g></svg>',
};

/* ---------- the four cards ---------- */
function ghCard() {
  const L = H.limits || {}, x = H.latest.github, d = x?.data || {};
  const p = pct(d.repo_bytes, L.gh_repo), pts = series('github', 'gh');
  const runs = (d.repos?.[0]?.runs || []).map(r => {
    const k = r.status !== 'completed' ? 'progress' : r.result === 'success' ? 'success' : r.result === 'failure' ? 'failure' : 'cancelled';
    return `<li><span><span class="smd-dot smd-run-${k}"></span><a href="${esc(r.url)}" target="_blank" rel="noopener">${esc(r.name)}</a></span><small class="muted">${esc(t('sm_run_' + k))} · ${esc(ago(r.at))}</small></li>`;
  });
  const repos = (d.repos || []).map(r => `<li><span>${esc(r.name)}${r.private ? ` <small class="smd-tag">${esc(t('sm_private'))}</small>` : ''}</span><b>${esc(bytes(r.bytes))}</b></li>`);
  return { p, name: 'GitHub', html: `<article class="smd-card">${head('github', 'GitHub', d.repos?.[0]?.name || 'kegeyli-site', LOGO.github, x?.at)}
    <div class="smd-main">${ring(p)}<div class="smd-bars">${bar(t('sm_gh_repo'), d.repo_bytes, L.gh_repo)}${bar(t('sm_gh_pages'), d.pages_bytes, L.gh_pages)}</div></div>
    ${spark(pts, L.gh_repo)}<div class="smd-foot">${trend(pts, L.gh_repo)}</div>
    ${details('github', list(t('sm_gh_runs'), runs) + (repos.length > 1 ? list(t('sm_gh_repos'), repos) : ''))}</article>` };
}
function sbCard() {
  const L = H.limits || {}, x = H.latest.supabase, d = x?.data || {};
  const pd = pct(d.db_bytes, L.sb_db), ps = pct(d.storage_bytes, L.sb_storage), pm = pct(d.mau, L.sb_mau);
  const p = Math.max(pd ?? -1, ps ?? -1, pm ?? -1); const pp = p < 0 ? null : p;
  const pts = series('supabase', 'db');
  const tables = (d.tables || []).map(r => `<li><span>${esc(r.name.replace(/^public\./, ''))} <small class="muted">${esc(fill(t('sm_rows'), { n: num(Math.max(0, r.rows)) }))}</small></span><b>${esc(bytes(r.bytes))}</b></li>`);
  return { p: pp, name: 'Supabase', html: `<article class="smd-card">${head('supabase', 'Supabase', 'kegeyli-portal · Free', LOGO.supabase, x?.at)}
    <div class="smd-main">${ring(pp)}<div class="smd-bars">${bar(t('sm_sb_db'), d.db_bytes, L.sb_db)}${bar(t('sm_sb_files'), d.storage_bytes, L.sb_storage)}
    ${bar(t('sm_sb_mau'), d.mau, L.sb_mau, num, d.users != null ? esc(fill(t('sm_sb_users'), { n: num(d.users) })) : '')}</div></div>
    ${spark(pts, L.sb_db)}<div class="smd-foot">${trend(pts, L.sb_db)}</div>
    ${details('supabase', list(t('sm_sb_tables'), tables))}</article>` };
}
function r2Card() {
  const L = H.limits || {}, x = H.latest.r2, d = x?.data || {};
  const p = pct(d.bytes, L.r2_storage), pts = series('r2', 'r2');
  const ops = d.class_a != null
    ? bar(t('sm_r2_a'), d.class_a, L.r2_class_a, num, esc(t('sm_r2_this_month'))) + bar(t('sm_r2_b'), d.class_b, L.r2_class_b, num, esc(t('sm_r2_this_month')))
    : `<p class="muted smd-note">${esc(t('sm_r2_ops_off'))}</p>`;
  const folders = (d.buckets || []).flatMap(b => (b.folders || []).map(f => ({ ...f, b: b.name }))).sort((a, c) => c.bytes - a.bytes).slice(0, 10)
    .map(f => `<li><span>${esc(f.b.replace(/^kegeyli-/, ''))}/${esc(f.name)} <small class="muted">${esc(fill(t('sm_r2_objects'), { n: num(f.n) }))}</small></span><b>${esc(bytes(f.bytes))}</b></li>`);
  const big = (d.buckets || []).flatMap(b => (b.biggest || []).map(f => ({ ...f, b: b.name }))).sort((a, c) => c.bytes - a.bytes).slice(0, 6)
    .map(f => `<li><span class="smd-key">${esc(f.key)}</span><b>${esc(bytes(f.bytes))}</b></li>`);
  return { p, name: 'Cloudflare R2', html: `<article class="smd-card">${head('r2', 'Cloudflare R2', (d.buckets || []).map(b => b.name).join(' · ') || 'R2', LOGO.r2, x?.at)}
    <div class="smd-main">${ring(p)}<div class="smd-bars">${bar(t('sm_r2_storage'), d.bytes, L.r2_storage, bytes, d.objects != null ? esc(fill(t('sm_r2_objects'), { n: num(d.objects) })) : '')}${ops}</div></div>
    ${spark(pts, L.r2_storage)}<div class="smd-foot">${trend(pts, L.r2_storage)}</div>
    ${details('r2', list(t('sm_r2_folders'), folders) + list(t('sm_r2_biggest'), big))}</article>` };
}
function orCard() {
  const x = H.latest.oracle, d = x?.data;
  if (!d) return { p: null, name: 'Oracle', html: `<article class="smd-card smd-setup">${head('oracle', 'Oracle server', 'Always Free', LOGO.oracle, null)}
    <h3>${esc(t('sm_or_setup'))}</h3><p class="muted">${esc(t('sm_or_setup_t'))}</p><div id="smKey"></div>
    <button type="button" class="btn" id="smMakeKey">${icon('key', 17)} ${esc(t(H.oracle_ready ? 'sm_or_key_new' : 'sm_or_key'))}</button></article>` };
  const disk = (d.disks || [])[0] || {}, L = { ...(H.limits || {}) };
  const silent = (Date.now() - new Date(x.at)) / 60000;
  const pDisk = pct(disk.used, disk.total), pMem = pct(d.mem_used, d.mem_total);
  const p = Math.max(pDisk ?? -1, pMem ?? -1, d.cpu_pct ?? -1); const pp = p < 0 ? null : p;
  const pts = series('oracle', 'disk');
  const live = silent < 12 ? `<span class="smd-live">${esc(t('sm_or_live'))}</span>` : `<p class="smd-fail">${icon('alert', 15)} ${esc(fill(t('sm_or_silent'), { m: Math.round(silent) }))}</p>`;
  const svc = (d.services || []).map(s => `<li><span><span class="smd-dot ${s.active ? 'smd-run-success' : 'smd-run-failure'}"></span>${esc(s.name)}</span><small class="${s.active ? 'muted' : 'smd-bad-t'}">${esc(t(s.active ? 'sm_svc_on' : 'sm_svc_off'))}</small></li>`);
  const top = (d.top || []).map(r => `<li><span>${esc(r.name)}</span><small class="muted">CPU ${esc(r.cpu)}% · RAM ${esc(r.mem)}%</small></li>`);
  const disks = (d.disks || []).slice(1).map(k => bar(k.mount, k.used, k.total)).join('');
  return { p: pp, name: 'Oracle', html: `<article class="smd-card">${head('oracle', 'Oracle server', [d.host, d.os].filter(Boolean).join(' · '), LOGO.oracle, x.at)}
    ${live}
    <div class="smd-main">${ring(pp)}<div class="smd-bars">${bar(t('sm_or_disk') + ' /', disk.used, disk.total)}${bar(t('sm_or_mem'), d.mem_used, d.mem_total)}
    ${bar(t('sm_or_cpu'), d.cpu_pct, 100, (v) => v == null ? '—' : Math.round(v) + '%', esc(`${t('sm_or_load')}: ${(d.load || []).join(' · ')} · ${d.cpus || '?'} CPU`))}</div></div>
    ${spark(pts, disk.total)}<div class="smd-foot">${trend(pts, disk.total)}<span class="smd-chip smd-none">${esc(fill(t('sm_or_up'), { d: span(d.uptime_s || 0) }))}</span></div>
    ${svc.length ? `<ul class="smd-list smd-svc">${svc.join('')}</ul>` : ''}
    ${details('oracle', disks + list(t('sm_or_top'), top) + `<button type="button" class="btn ghost smd-small" id="smMakeKey">${icon('key', 15)} ${esc(t('sm_or_key_new'))}</button><div id="smKey"></div>`)}</article>` };
}

/* ---------- where the space goes (sql/151): every table and R2 folder under a portal feature ---------- */
function featCard() {
  const F = H.features;
  if (!F || !F.now || (!F.now.db && !F.now.r2)) return '';
  const L = H.limits || {}, n = F.now, th = F.then || {};
  const db = { ...(n.db || {}) }, r2 = n.r2 || {};
  // the database also holds Postgres' own files (catalog, logs): put what the tables do not explain under "system"
  const dbAll = H.latest.supabase?.data?.db_bytes, tabs = Object.values(db).reduce((a, b) => a + +b, 0);
  if (n.db && dbAll > tabs) db.system = (+db.system || 0) + (dbAll - tabs);
  const keys = [...new Set([...Object.keys(db), ...Object.keys(r2)])];
  const rows = keys.map(k => {
    const d = +db[k] || 0, f = +r2[k] || 0;
    const gd = n.db && th.db && th.db_at !== n.db_at ? d - (k === 'system' ? +(th.db[k] || 0) + Math.max(0, dbAll - tabs) : +(th.db[k] || 0)) : null;
    const gf = n.r2 && th.r2 && th.r2_at !== n.r2_at ? f - (+th.r2[k] || 0) : null;
    return { k, d, f, all: d + f, g: gd == null && gf == null ? null : (gd || 0) + (gf || 0) };
  }).filter(r => r.all > 0).sort((a, b) => (a.k === 'other') - (b.k === 'other') || b.all - a.all);
  if (!rows.length) return '';
  const top = Math.max(...rows.map(r => r.all));
  const since = [th.db_at, th.r2_at].filter(Boolean).sort()[0];
  const lim = (v, l) => l && v ? ` <small class="muted">(${esc(fill(t('sm_fx_of'), { p: (100 * v / l) < 1 ? '<1' : Math.round(100 * v / l) }))})</small>` : '';
  const other = [...(n.unmatched || []).map(x => ({ ...x, name: x.name.replace(/^public\./, '') })), ...(n.r2_other || []).map(x => ({ ...x, name: x.name.replace(/^kegeyli-/, '') }))]
    .sort((a, b) => b.bytes - a.bytes).slice(0, 10).map(x => `<li><span class="smd-key">${esc(x.name)}</span><b>${esc(bytes(x.bytes))}</b></li>`);
  const body = rows.map(r => {
    const g = r.g == null ? '' : r.g > 1024 ? `<span class="smd-chip smd-warn">+${esc(bytes(r.g))}</span>` : r.g < -1024 ? `<span class="smd-chip smd-ok">−${esc(bytes(-r.g))}</span>` : `<span class="smd-chip smd-none">${esc(t('sm_fx_same'))}</span>`;
    const parts = [r.d ? `<span><i class="smd-fx-sw smd-fx-db"></i>${esc(t('sm_fx_db'))} ${esc(bytes(r.d))}${lim(r.d, L.sb_db)}</span>` : '',
                   r.f ? `<span><i class="smd-fx-sw smd-fx-r2"></i>${esc(t('sm_fx_r2'))} ${esc(bytes(r.f))}${lim(r.f, L.r2_storage)}</span>` : ''].join('');
    return `<li class="smd-fx-row" data-f="${esc(r.k)}"><div class="smd-fx-t"><b>${esc(TR['sm_f_' + r.k] ? t('sm_f_' + r.k) : r.k)}</b><span class="smd-fx-n">${g}<b>${esc(bytes(r.all))}</b></span></div>
      <div class="smd-fx-track" aria-hidden="true"><i class="smd-fx-db" style="width:${(100 * r.d / top).toFixed(2)}%"></i><i class="smd-fx-r2" style="width:${(100 * r.f / top).toFixed(2)}%"></i></div>
      <div class="smd-fx-sub muted">${parts}</div></li>`;
  }).join('');
  return `<section class="smd-card smd-fx"><header class="smd-card-h"><span class="smd-logo smd-logo-fx">${LOGO.fx}</span><div><h2>${esc(t('sm_fx_title'))}</h2>
      <small class="muted">${esc(t('sm_fx_sub'))}</small></div></header>
    <div class="smd-fx-legend muted"><span><i class="smd-fx-sw smd-fx-db"></i>${esc(t('sm_fx_db_l'))}</span><span><i class="smd-fx-sw smd-fx-r2"></i>${esc(t('sm_fx_r2_l'))}</span>
      <span>${esc(since ? fill(t('sm_fx_since'), { d: fmtDate(new Date(since)) }) : t('sm_fx_nogrowth'))}</span></div>
    <ul class="smd-fx-list">${body}</ul>
    ${other.length ? details('fx-other', list(t('sm_fx_other_t'), other)) : ''}</section>`;
}

/* ---------- clean-up tips (sql/152): logs that grow forever, each with a "keep tidy" switch ---------- */
function cleanCard() {
  if (!Array.isArray(CL) || !CL.length) return '';
  const rows = CL.map(c => {
    const est = c.rows > 0 && c.bytes ? Math.round(c.bytes * (c.old || 0) / c.rows) : 0;
    const opts = (c.choices || []).map(d => `<option value="${d}"${d === c.keep_days ? ' selected' : ''}>${esc(fill(t('sm_cl_keep_n'), { d }))}</option>`).join('');
    const can = c.enabled && c.old > 0;
    return `<li class="smd-cl-row" data-cl="${esc(c.key)}">
      <div class="smd-cl-t"><div><b>${esc(t('sm_cl_' + c.key + '_t'))}</b><p class="muted">${esc(t('sm_cl_' + c.key + '_d'))}</p></div>
        <label class="smd-cl-sw"><input type="checkbox" data-cl-on${c.enabled ? ' checked' : ''}><span>${esc(t(c.enabled ? 'sm_cl_on' : 'sm_cl_off'))}</span></label></div>
      <div class="smd-cl-facts muted"><span>${esc(fill(t('sm_cl_rows'), { n: num(c.rows) }))}</span><span>${esc(bytes(c.bytes))}</span>
        ${c.oldest ? `<span>${esc(fill(t('sm_cl_oldest'), { d: fmtDate(new Date(c.oldest)) }))}</span>` : ''}</div>
      <div class="smd-cl-act"><label>${esc(t('sm_cl_keep'))} <select data-cl-keep>${opts}</select></label>
        <span class="smd-chip ${c.old > 0 ? 'smd-warn' : 'smd-ok'}">${esc(c.old > 0 ? fill(t('sm_cl_would'), { n: num(c.old), b: bytes(est) }) : t('sm_cl_nothing'))}</span>
        ${can ? `<button type="button" class="btn ghost smd-small" data-cl-now>${esc(t('sm_cl_now'))}</button>` : ''}</div>
      <small class="muted">${esc(c.last_run_at ? fill(t('sm_cl_last'), { t: ago(c.last_run_at), n: num(c.last_deleted || 0) }) : c.enabled ? t('sm_cl_next') : t('sm_cl_never'))}</small></li>`;
  }).join('');
  return `<section class="smd-card smd-cl"><header class="smd-card-h"><span class="smd-logo smd-logo-cl">${LOGO.cl}</span><div><h2>${esc(t('sm_cl_title'))}</h2>
      <small class="muted">${esc(t('sm_cl_sub'))}</small></div></header><ul class="smd-cl-list">${rows}</ul></section>`;
}

function cleanWire() {
  ROOT().querySelectorAll('[data-cl]').forEach(li => {
    const key = li.dataset.cl, on = li.querySelector('[data-cl-on]'), keep = li.querySelector('[data-cl-keep]'), now = li.querySelector('[data-cl-now]');
    const save = async (enabled) => {
      try {
        const { error } = await sb.rpc('sd_cleanup_set', { p_key: key, p_enabled: enabled, p_keep: +keep.value });
        if (error) throw error;
        toast(t('sm_cl_saved')); await load();
      } catch (e) { toast(niceError(e), 'err'); await load(); }
    };
    on.onchange = () => {
      if (on.checked && !confirm(fill(t('sm_cl_q_on'), { x: t('sm_cl_' + key + '_t'), d: keep.value }))) { on.checked = false; return; }
      save(on.checked);
    };
    keep.onchange = () => save(on.checked);
    if (now) now.onclick = async () => {
      const c = CL.find(x => x.key === key);
      if (!confirm(fill(t('sm_cl_q_now'), { n: num(c.old), x: t('sm_cl_' + key + '_t') }))) return;
      now.disabled = true;
      try {
        const { data, error } = await sb.rpc('sd_cleanup_now', { p_key: key });
        if (error) throw error;
        toast(fill(t('sm_cl_done'), { n: num(data || 0) })); await load();
      } catch (e) { toast(niceError(e), 'err'); now.disabled = false; }
    };
  });
}

/* ---------- the whole page ---------- */
function draw() {
  const cards = [ghCard(), sbCard(), r2Card(), orCard()];
  const known = cards.filter(c => c.p != null), worst = known.sort((a, b) => b.p - a.p)[0];
  const lv = level(worst?.p), lastAt = ['github', 'supabase', 'r2'].map(s => H.latest[s]?.at).filter(Boolean).sort().pop();
  const sum = lv === 'bad' ? 'sm_bad_some' : lv === 'warn' ? 'sm_warn_some' : 'sm_ok_all';
  ROOT().innerHTML = `<div class="smd-head"><div><h1>${esc(t('sm_title'))}</h1><p class="muted">${esc(t('sm_sub'))}</p></div>
      <button type="button" class="btn" id="smRefresh">${icon('up', 17)} <span>${esc(t('sm_refresh'))}</span></button></div>
    <section class="smd-hero smd-${lv}">${ring(worst?.p ?? null, 92)}<div><small class="muted">${esc(t('sm_overall'))}</small>
      <h2>${esc(t(sum))}</h2><p class="muted">${worst ? esc(fill(t('sm_fullest'), { n: worst.name })) + ' · ' : ''}${esc(lastAt ? fill(t('sm_updated'), { t: ago(lastAt) }) : t('sm_never'))} · ${esc(t('sm_auto'))}</p></div>
      <div class="smd-range" role="group" aria-label="${esc(t('sm_history'))}">${RANGES.map(r => `<button type="button" data-r="${r}" aria-pressed="${r === DAYS}">${esc(t('sm_r' + r))}</button>`).join('')}</div></section>
    <div class="smd-grid">${cards.map(c => c.html).join('')}</div>${featCard()}${cleanCard()}`;
  $('smRefresh').onclick = (e) => refresh(e.currentTarget);
  ROOT().querySelectorAll('[data-r]').forEach(b => { b.onclick = () => { DAYS = +b.dataset.r; KEYSHOWN = false; try { localStorage.setItem('kq-sm-days', DAYS); } catch { /* private mode */ } load(); }; });
  ROOT().querySelectorAll('details[data-d]').forEach(d => { d.ontoggle = () => d.open ? OPEN.add(d.dataset.d) : OPEN.delete(d.dataset.d); });
  const mk = $('smMakeKey'); if (mk) mk.onclick = makeKey;
  cleanWire();
}

async function makeKey() {
  if (H.oracle_ready && !confirm(t('sm_or_key_q'))) return;
  try {
    const { data: key, error } = await sb.rpc('sd_oracle_new_key');
    if (error) throw error;
    H.oracle_ready = true; KEYSHOWN = true;
    $('smKey').innerHTML = `<div class="smd-keybox"><p class="smd-warn-t">${icon('lock', 15)} ${esc(t('sm_or_key_once'))}</p>
      <div class="smd-copy"><code id="smKeyV">${esc(key)}</code><button type="button" class="btn ghost smd-small" data-copy="smKeyV">${esc(t('sm_copy'))}</button></div>
      <p>${esc(t('sm_or_step1'))}</p><div class="smd-copy"><code id="smCmd">${esc(INSTALL)}</code><button type="button" class="btn ghost smd-small" data-copy="smCmd">${esc(t('sm_copy'))}</button></div>
      <p class="muted">${esc(t('sm_or_step2'))}</p></div>`;
    $('smKey').querySelectorAll('[data-copy]').forEach(b => { b.onclick = async () => { try { await navigator.clipboard.writeText($(b.dataset.copy).textContent); toast(t('sm_copied')); } catch { /* old browser: select by hand */ } }; });
  } catch (e) { toast(niceError(e), 'err'); }
}
})();
