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
      <a class="btn ghost sm" href="/absence/">${icon('calendar', 15)} ${esc(t('par_absence'))}</a></section>
    <div class="par-grid"><section class="card" id="parG"><div class="skel"></div></section><section class="card" id="parH"><div class="skel"></div></section></div>
    <p class="muted small par-src">${esc(t('par_src'))}</p>` + codeForm(false);
  document.querySelectorAll('[data-kid]').forEach(b => { b.onclick = () => viewKid(KIDS.find(k => k.student_id === b.dataset.kid)); });
  mountCode(); hydrateIcons();
  const [g, h] = await Promise.all([rpc('parent_grades', { p_student: AT, p_days: 30 }).catch(e => e), rpc('parent_homework', { p_student: AT }).catch(e => e)]);
  $('parG').innerHTML = `<div class="card-h"><h2><span class="ic">${icon('star', 18)}</span> ${esc(t('par_grades'))}</h2><small class="muted">${esc(t('par_last30'))}</small></div>` + gradesHtml(g);
  $('parH').innerHTML = `<div class="card-h"><h2><span class="ic">${icon('book', 18)}</span> ${esc(t('par_hw'))}</h2><small class="muted">${esc(t('par_last14'))}</small></div>` + hwHtml(h);
}
const ten = (r) => { const g = parseFloat(String(r.grade || '').replace(',', '.')); return isFinite(g) ? g / ((+r.max_score) || 10) * 10 : null; };
const band = (x) => x >= 8.5 ? 'hi' : x >= 6 ? 'mid' : 'lo';
function gradesHtml(rows) {
  if (rows instanceof Error) return `<p class="muted">${esc(errText(rows))}</p>`;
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
  if (rows instanceof Error) return `<p class="muted">${esc(errText(rows))}</p>`;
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
