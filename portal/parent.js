// Parent accounts (parent.html, sql/147). Labels parent-i18n.js (par_), styles parent.css (par-).
// Stands apart from the portal menu, like dtm.html: a parent signs up, types the one-time code from the class teacher,
// and then sees ONLY their own children through parent_children / parent_grades / parent_homework (no table is read).
// Switches: FEATURES.parents in config.js (page) and parent_settings.on in the database. While the page switch is off,
// ?preview=1 shows the page for checking; the database switch still decides whether anything is returned.
const $ = (id) => document.getElementById(id);
const rpc = async (name, args) => { const { data, error } = await sb.rpc(name, args); if (error) throw error; return data; };
const PREVIEW = /[?&]preview=1\b/.test(location.search);
let MODE = location.hash === '#signup' ? 'up' : 'in', KIDS = [], AT = null;

function errText(e) {
  const m = String(e?.message || e || '');
  const map = [['not switched on', 'par_off'], ['too many tries', 'par_wait'], ['cannot be a parent', 'par_school_acc'], ['Invalid login', 'gx_e_login'],
    ['already registered', 'gx_e_exists'], ['Password should', 'gx_e_pw']];
  const hit = map.find(([k]) => m.includes(k)); return hit && TR[hit[1]] ? t(hit[1]) : niceError(e);
}
const fld = (id, label, type = 'text', extra = '') => `<label class="par-f">${esc(t(label))}<input id="${id}" type="${type}" ${extra}></label>`;
const note = (ic, text, extra = '') => { $('view').innerHTML = `<section class="card par-msg">${icon(ic, 30)}<p>${esc(text)}</p>${extra}</section>`; hydrateIcons(); };
const banner = () => (!FEATURES.parents && PREVIEW ? `<p class="par-pv">${icon('eye', 15)} ${esc(t('par_preview'))}</p>` : '');

/* ---------- not signed in ---------- */
function viewOut(msg) {
  $('parOut').hidden = true;
  $('view').innerHTML = banner() + `<section class="par-hero"><h1>${esc(t('par_title'))}</h1><p>${esc(t('par_intro'))}</p>
      <ol class="par-steps">${['par_s1', 'par_s2', 'par_s3'].map((k, i) => `<li><b>${i + 1}</b><span>${esc(t(k))}</span></li>`).join('')}</ol></section>
    <section class="card par-auth"><div class="par-mode" role="group">${['in', 'up'].map(k => `<button type="button" class="chip${MODE === k ? ' on' : ''}" data-m="${k}" aria-pressed="${MODE === k}">${esc(t('par_' + k))}</button>`).join('')}</div>
      ${msg ? `<p class="par-note">${esc(msg)}</p>` : ''}
      <div data-pr-google="parent.html"></div>
      <form id="parF" novalidate>${MODE === 'up' ? fld('fN', 'par_name', 'text', 'autocomplete="name" maxlength="120" required') : ''}
        ${fld('fE', 'par_email', 'email', 'autocomplete="email" required')}${fld('fW', 'par_pw', 'password', `autocomplete="${MODE === 'up' ? 'new-password' : 'current-password'}" minlength="8" required`)}
        <p class="ask-err" hidden></p><button class="btn par-go">${esc(t('par_' + MODE))}</button>
        ${MODE === 'in' ? `<a class="par-small" href="forgot.html">${esc(t('pr_forgot_link'))}</a>` : ''}</form></section>`;
  if (typeof prMountGoogle === 'function') prMountGoogle();
  document.querySelectorAll('[data-m]').forEach(b => { b.onclick = () => { MODE = b.dataset.m; viewOut(); }; });
  $('parF').onsubmit = async (e) => {
    e.preventDefault(); const er = e.target.querySelector('.ask-err'), go = e.target.querySelector('.par-go'), v = (id) => ($(id)?.value || '').trim();
    er.hidden = true; const fail = (x) => { er.textContent = typeof x === 'string' ? x : errText(x); er.hidden = false; go.disabled = false; };
    if (!/^\S+@\S+\.\S+$/.test(v('fE'))) return fail(t('par_email') + '?');
    if (v('fW').length < 8) return fail(t('par_pw'));
    go.disabled = true;
    if (MODE === 'in') {
      const { error } = await sb.auth.signInWithPassword({ email: v('fE').toLowerCase(), password: $('fW').value });
      return error ? fail(error) : start();
    }
    if (v('fN').length < 3) return fail(t('par_name') + '?');
    const { data, error } = await sb.auth.signUp({ email: v('fE').toLowerCase(), password: $('fW').value,
      options: { emailRedirectTo: prUrl('parent.html'), data: { full_name: v('fN'), kq_parent: true } } });
    if (error) return fail(error);
    if (data?.session) return start();
    MODE = 'in'; viewOut(t('par_sent'));
  };
}

/* ---------- signed in: add a child with a code ---------- */
function codeForm(first) {
  return `<section class="card par-code"><h2>${esc(t(first ? 'par_code_h' : 'par_add_more'))}</h2><p class="muted">${esc(t('par_code_p'))}</p>
    <form id="parC" novalidate class="par-row">${fld('fC', 'par_code', 'text', 'autocomplete="off" autocapitalize="characters" spellcheck="false" maxlength="14" placeholder="ABCDE-FGHJK"')}
    <button class="btn">${esc(t('par_add'))}</button></form><p class="ask-err" id="parCErr" hidden></p></section>`;
}
function mountCode() {
  const f = $('parC'); if (!f) return;
  f.onsubmit = async (e) => {
    e.preventDefault(); const er = $('parCErr'), b = f.querySelector('button'); er.hidden = true; b.disabled = true;
    try {
      const id = await rpc('parent_join', { p_code: $('fC').value });
      if (!id) { er.textContent = t('par_bad'); er.hidden = false; b.disabled = false; return; }
      AT = id; start();
    } catch (x) { er.textContent = errText(x); er.hidden = false; b.disabled = false; }
  };
}

/* ---------- one child: grades + homework ---------- */
async function viewKid(kid) {
  AT = kid.student_id;
  const tabs = KIDS.length > 1 ? `<div class="par-kids" role="tablist">${KIDS.map(k => `<button type="button" role="tab" class="chip${k.student_id === AT ? ' on' : ''}" data-kid="${k.student_id}" aria-selected="${k.student_id === AT}">${esc(k.full_name)}${k.class_name ? ` · ${esc(k.class_name)}` : ''}</button>`).join('')}</div>` : '';
  $('view').innerHTML = banner() + tabs + `<section class="par-head"><h1>${esc(kid.full_name)}</h1>${kid.class_name ? `<span class="par-cls">${icon('users', 15)} ${esc(kid.class_name)}</span>` : ''}
      <a class="btn ghost sm" href="/${{ kaa: '', en: 'en/', uz: 'uz/', ru: 'ru/' }[LANG]}absence/">${icon('calendar', 15)} ${esc(t('par_absence'))}</a></section>
    <div class="par-grid"><section class="card" id="parG"><div class="skel"></div></section><section class="card" id="parH"><div class="skel"></div></section></div>
    <p class="muted small par-src">${esc(t('par_src'))}</p>` + tgCard() + appCard() + codeForm(false);
  document.querySelectorAll('[data-kid]').forEach(b => { b.onclick = () => viewKid(KIDS.find(k => k.student_id === b.dataset.kid)); });
  mountCode(); hydrateIcons(); tgLoad();
  const id = AT;
  const [g, h] = await Promise.all([rpc('parent_grades', { p_student: id, p_days: 30 }).catch(e => ({ err: e })), rpc('parent_homework', { p_student: id }).catch(e => ({ err: e }))]);
  if (AT !== id || !$('parG')) return;   // another child was chosen meanwhile: never show one child's grades under the other's name
  $('parG').innerHTML = `<div class="card-h"><h2><span class="ic">${icon('star', 18)}</span> ${esc(t('par_grades'))}</h2><small class="muted">${esc(t('par_last30'))}</small></div>` + gradesHtml(g);
  $('parH').innerHTML = `<div class="card-h"><h2><span class="ic">${icon('book', 18)}</span> ${esc(t('par_hw'))}</h2><small class="muted">${esc(t('par_last14'))}</small></div>` + hwHtml(h);
}
const ten = (r) => { const g = parseFloat(String(r.grade || '').replace(',', '.')); return isFinite(g) ? g / ((+r.max_score) || 10) * 10 : null; };
const band = (x) => x >= 8.5 ? 'hi' : x >= 6 ? 'mid' : 'lo';
function gradesHtml(rows) {   // database errors are plain objects, not Error: { err } keeps them apart from an empty list
  if (rows?.err) return `<p class="muted">${esc(errText(rows.err))}</p>`;
  rows = rows || [];
  if (!rows.length) return `<p class="muted">${esc(t('par_none_g'))}</p>`;
  const by = {};
  rows.forEach(r => { (by[r.subject] = by[r.subject] || []).push(r); });
  return `<ul class="par-subj">${Object.keys(by).sort().map(s => {
    const rs = by[s], nums = rs.map(ten).filter(x => x != null), nb = rs.filter(r => r.absent), ex = nb.filter(r => r.excused).length;
    const avg = nums.length ? Math.round(nums.reduce((a, b) => a + b, 0) / nums.length * 10) / 10 : null;
    return `<li><div class="par-s1"><b>${esc(s)}</b>${avg != null ? `<span class="par-avg par-${band(avg)}" title="${esc(t('par_avg'))}">${avg}</span>` : ''}</div>
      <div class="par-marks">${rs.filter(r => r.grade != null).slice(0, 12).map(r => `<span class="par-m par-${band(ten(r) ?? 0)}" title="${esc(fmtDate(new Date(r.date + 'T00:00:00')))}${r.type_name ? ' · ' + esc(r.type_name) : ''}">${esc(r.grade)}${(+r.max_score || 10) !== 10 ? `<small>/${+r.max_score}</small>` : ''}</span>`).join('')}</div>
      ${nb.length ? `<small class="muted">${esc(t('par_nb_n', { n: nb.length, e: ex }))}</small>` : ''}</li>`;
  }).join('')}</ul>`;
}
function hwHtml(rows) {
  if (rows?.err) return `<p class="muted">${esc(errText(rows.err))}</p>`;
  rows = rows || [];
  if (!rows.length) return `<p class="muted">${esc(t('par_none_hw'))}</p>`;
  return `<ul class="par-hw">${rows.slice(0, 30).map(r => `<li><small class="muted">${esc(fmtDate(new Date(r.date + 'T00:00:00')))}</small><b>${esc(r.subject)}</b><span>${esc(r.homework)}</span></li>`).join('')}</ul>`;
}

/* ---------- admin: every link (notice reg_parent opens parent.html#links) ---------- */
async function viewLinks() {
  let rows;
  try { rows = await rpc('parent_links_list', { p_student: null }); } catch (x) { return note('alert', errText(x)); }
  $('view').innerHTML = banner() + `<section class="card"><div class="card-h"><h2>${esc(t('par_links'))}</h2><span class="badge">${rows.length}</span></div>
    ${rows.length ? `<table class="par-tab"><tbody>${rows.map(r => `<tr><td>${esc(r.class_name || '')}</td><td><a href="student.html?id=${esc(r.student_id)}">${esc(r.student_name)}</a></td><td>${esc(r.parent_name || '')}</td><td class="muted small">${esc(fmtDate(r.created_at))}</td></tr>`).join('')}</tbody></table>`
      : `<p class="muted">${esc(t('par_links_none'))}</p>`}</section>`;
}

/* ---------- Telegram (sql/149): the portal bot sends one message a day with new grades and NB ---------- */
let TGS = null;
const tgCard = () => '<section class="card par-tg" id="parTg" hidden></section>';
async function tgLoad() {
  const box = $('parTg'); if (!box) return;
  try { TGS = await rpc('parent_tg_state'); } catch (e) { return; }   // 149 not run yet
  if (!TGS?.on) return;
  box.hidden = false;
  box.innerHTML = TGS.linked
    ? `<p>${icon('check', 18)} <b>${esc(t('par_tg_on'))}</b></p><button type="button" class="btn ghost sm" data-tg="off">${esc(t('par_tg_stop'))}</button>`
    : `<p>${icon('send', 18)} <span><b>${esc(t('par_tg_h'))}</b><small class="muted">${esc(t('par_tg_p'))}</small></span></p>
       <button type="button" class="btn sm" data-tg="on">${esc(t('par_tg_go'))}</button><button type="button" class="btn ghost sm" data-tg="check" hidden>${esc(t('par_tg_check'))}</button>`;
  hydrateIcons(box);
}
document.addEventListener('click', async (e) => {
  const k = e.target.closest('[data-tg]')?.dataset.tg; if (!k) return;
  if (k === 'check') return tgLoad();
  if (k === 'off') { try { await rpc('parent_tg_off'); } catch (x) { return toast(errText(x), 'err'); } return tgLoad(); }
  const w = window.open('', '_blank');
  try {
    const { data: { session } } = await sb.auth.getSession();
    const r = await fetch(SUPABASE_URL + '/functions/v1/notify', { method: 'POST', body: JSON.stringify({ action: 'bot' }),
      headers: { 'Authorization': 'Bearer ' + session.access_token, 'apikey': SUPABASE_KEY, 'Content-Type': 'application/json' } });
    const j = await r.json().catch(() => ({})), code = await rpc('parent_tg_code');
    if (!j.username || !code) throw new Error(t('par_tg_notready'));
    const u = `https://t.me/${j.username}?start=${code}`;
    document.querySelector('[data-tg=check]')?.removeAttribute('hidden');
    if (w) w.location = u; else location.href = u;   // w is null when the browser blocks new windows
  } catch (x) { w?.close(); toast(errText(x), 'err'); }
});

/* ---------- phone app (parent.webmanifest + the portal's sw.js): one tap where the browser allows it, steps elsewhere ---------- */
const UA = navigator.userAgent || '', IOS = /iPad|iPhone|iPod/.test(UA) || (/Macintosh/.test(UA) && navigator.maxTouchPoints > 1);
const inApp = () => matchMedia('(display-mode: standalone)').matches || navigator.standalone === true;
const appSt = { get: () => { try { return localStorage.getItem('par-app'); } catch { return null; } }, set: (v) => { try { v ? localStorage.setItem('par-app', v) : localStorage.removeItem('par-app'); } catch {} } };
let ASK = null;
function appCard() {
  if (inApp() || appSt.get()) return '';
  return `<section class="card par-app"><img src="app/par-icon-192.png" width="44" height="44" alt=""><p><b>${esc(t('par_app_t'))}</b><span>${esc(t('par_app_p'))}</span></p>
    <button type="button" class="btn sm" data-app="go">${esc(t('par_app_go'))}</button><button type="button" class="btn ghost sm" data-app="hide" aria-label="${esc(t('sp_close'))}">${icon('x', 16)}</button></section>`;
}
const appDraw = () => { const c = document.querySelector('.par-app'); if (c && !appCard()) c.remove(); };
function appSteps() {
  const d = document.createElement('dialog'); d.className = 'par-dlg';
  d.innerHTML = `<form method="dialog"><h2>${esc(t('par_app_how'))}</h2><ol>${(IOS ? ['par_app_i1', 'par_app_i2'] : ['par_app_a1', 'par_app_a2']).map(k => `<li>${esc(t(k))}</li>`).join('')}</ol><button class="btn">${esc(t('sp_close'))}</button></form>`;
  d.onclose = () => d.remove(); document.body.append(d); d.showModal();
}
if ('serviceWorker' in navigator && location.protocol === 'https:') addEventListener('load', () => { navigator.serviceWorker.register('sw.js', { scope: './' }).catch(() => {}); });
addEventListener('beforeinstallprompt', (e) => { e.preventDefault(); ASK = e; });
addEventListener('appinstalled', () => { ASK = null; appSt.set('on'); appDraw(); toast(t('par_app_done')); });
document.addEventListener('click', async (e) => {
  const k = e.target.closest('[data-app]')?.dataset.app; if (!k) return;
  if (k === 'hide') { appSt.set('hide'); return appDraw(); }
  if (!ASK) return appSteps();
  const p = ASK; ASK = null; try { p.prompt(); const r = await p.userChoice; if (r?.outcome === 'accepted') appSt.set('on'); } catch {} appDraw();
});

/* ---------- start ---------- */
async function start() {
  if (!FEATURES.parents && !PREVIEW) return note('clock', t('par_off'));
  const { data: { session } } = await sb.auth.getSession();
  if (!session) return viewOut();
  $('parOut').hidden = false;
  const { data: prof } = await sb.from('profiles').select('role').eq('id', session.user.id).maybeSingle();
  const role = prof?.role || 'pending';
  if (role === 'admin' && location.hash === '#links') return viewLinks();
  if (['student', 'teacher', 'admin', 'guest', 'blocked'].includes(role)) return note('lock', t('par_school_acc'), `<a class="btn" href="dashboard.html">${esc(t('my_dashboard'))}</a>`);
  try { KIDS = await rpc('parent_children'); } catch (x) { return note('clock', errText(x)); }
  if (!KIDS.length) { $('view').innerHTML = banner() + codeForm(true); mountCode(); return; }
  viewKid(KIDS.find(k => k.student_id === AT) || KIDS[0]);
}
$('parOut').onclick = async () => { await sb.auth.signOut(); location.replace('parent.html' + (PREVIEW ? '?preview=1' : '')); };
start().catch(e => note('alert', errText(e)));
