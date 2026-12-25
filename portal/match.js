// University match for counsellors of OTHER schools (match.html, sql/182). Labels match-i18n.js (gm_) + essay-i18n.js (um_, ec_) + dtm-i18n.js (gx_),
// styles match.css (gm-) + essay.css (um-, ec-) + dtm.css (gx-). Stands apart from the portal like dtm.html.
// Sign up (same guest account as the DTM tests: gx_register) → an admin approves in guests.html, which switches the match on (sql/186) → the counsellor
// keeps her own small student records (full name (never sent to Claude), grade, certificates, averages, universities from the school's list) and runs the same Claude
// match as the school (Edge Function essay-coach, action "match", guest: true). The page reads no table: only gm_* functions. Text only through esc().
const $ = (id) => document.getElementById(id);
const rpc = async (name, args) => { const { data, error } = await sb.rpc(name, args); if (error) throw error; return data; };
const FIT = { safety: 'g5', match: 'g4', reach: 'g3', unknown: 'off' };
const MODELS = [['claude-haiku-5-5', 'ec_m_haiku'], ['claude-sonnet-5-5', 'ec_m_sonnet']], LANGS = ['en', 'kaa', 'uz', 'ru'];
const CTYPES = [['IELTS', 'gm_ct_ielts', 'result'], ['SAT', 'gm_ct_sat', 'result'], ['TOEFL', 'gm_ct_toefl', 'result'],
  ['National foreign-language certificate', 'gm_ct_lang', 'level'], ['National subject certificate', 'gm_ct_subj', 'subject level'], ['', 'gm_ct_other', 'subject level result']];
let H = null, UNIS = null, MODE = location.hash === '#signup' ? 'up' : 'in', lang = null, model = null, working = 0;

function errText(e) {
  const m = String(e?.message || e || ''), map = [['not allowed', 'gm_r_off'], ['label needed', 'gm_e_label'], ['already in the list', 'gm_e_exists'], ['too many', 'gm_e_many'],
    ['day limit', 'ec_r_day'], ['month limit', 'ec_r_month'], ['busy', 'ec_r_busy'], ['no applications', 'gm_noapps'], ['school accounts', 'gm_member'], ['name and school', 'gx_e_fields'],
    ['Invalid login', 'gx_e_login'], ['not confirmed', 'gx_e_confirm'], ['already registered', 'gx_e_exists'], ['Password should', 'gx_e_pw']];
  const hit = map.find(([k]) => m.includes(k)); return hit ? t(hit[1]) : niceError(e);
}
const fld = (id, label, type = 'text', extra = '') => `<label class="gx-f">${esc(t(label))}<input id="${id}" type="${type}" ${extra}></label>`;
const msg = (ic, h, p) => { $('view').innerHTML = `<section class="card gx-msg">${emptyState(ic, h)}${p ? `<p class="muted">${p}</p>` : ''}</section>`; hydrateIcons($('view')); };
const day = (d) => d ? String(d).split('-').reverse().join('.') : '';
const when = (x) => { try { return new Date(x).toLocaleString('ru-RU', { timeZone: 'Asia/Tashkent', day: '2-digit', month: '2-digit', year: 'numeric', hour: '2-digit', minute: '2-digit' }); } catch (e) { return ''; } };
const fitChip = (f) => `<span class="um-fit ${FIT[f] || 'off'}">${esc(t('um_f_' + (FIT[f] ? f : 'unknown')))}</span>`;

/* ---------- not signed in: what it is + sign in / create an account (same account as dtm.html) ---------- */
function viewOut(note) {
  $('gmOut').hidden = true;
  $('view').innerHTML = `<section class="gx-hero"><h1>${esc(t('gm_title'))}</h1><p>${esc(t('gm_intro'))}</p>
      <ol class="gx-steps">${['gm_s1', 'gm_s2', 'gm_s3', 'gm_s4'].map((k, i) => `<li><b>${i + 1}</b><span>${esc(t(k))}</span></li>`).join('')}</ol></section>
    <section class="card gx-auth"><div class="qb-chips gx-mode" role="group">${['in', 'up'].map(k => `<button type="button" class="chip${MODE === k ? ' on' : ''}" data-m="${k}" aria-pressed="${MODE === k}">${esc(t('gx_' + k))}</button>`).join('')}</div>
      ${note ? `<p class="gx-note">${esc(note)}</p>` : ''}
      <div data-pr-google="match.html"></div>
      <form id="gmF" novalidate>${MODE === 'up' ? fld('fN', 'gx_name', 'text', 'autocomplete="name" maxlength="120" required') + fld('fS', 'gx_school', 'text', 'maxlength="160" required')
        + `<div class="gx-2">${fld('fR', 'gx_region', 'text', 'maxlength="120"')}${fld('fP', 'gx_phone', 'tel', 'autocomplete="tel" maxlength="30" placeholder="+998"')}</div>` : ''}
        ${fld('fE', 'gx_email', 'email', 'autocomplete="email" required')}${fld('fW', 'gx_pw', 'password', `autocomplete="${MODE === 'up' ? 'new-password' : 'current-password'}" minlength="8" required`)}
        <p class="ask-err" hidden></p><button class="btn gx-go">${esc(t('gx_' + MODE))}</button>
        ${MODE === 'in' ? `<a class="gx-small" href="forgot.html">${esc(t('gx_forgot'))}</a>` : ''}</form></section>`;
  prMountGoogle();
  document.querySelectorAll('[data-m]').forEach(b => { b.onclick = () => { MODE = b.dataset.m; viewOut(); }; });
  $('gmF').onsubmit = async (e) => {
    e.preventDefault(); const er = e.target.querySelector('.ask-err'), go = e.target.querySelector('.gx-go'), v = (id) => ($(id)?.value || '').trim();
    er.hidden = true; const fail = (x) => { er.textContent = typeof x === 'string' ? x : errText(x); er.hidden = false; go.disabled = false; };
    if (!/^\S+@\S+\.\S+$/.test(v('fE'))) return fail(t('gx_email') + '?');
    if (v('fW').length < 8) return fail(t('gx_e_pw'));
    go.disabled = true;
    if (MODE === 'in') {
      const { error } = await sb.auth.signInWithPassword({ email: v('fE').toLowerCase(), password: $('fW').value }); if (error) return fail(error);
      return start();
    }
    if (v('fN').length < 3 || v('fS').length < 3) return fail(t('gx_e_fields'));
    const { data, error } = await sb.auth.signUp({ email: v('fE').toLowerCase(), password: $('fW').value,
      options: { emailRedirectTo: prUrl('match.html'), data: { full_name: v('fN'), phone: v('fP'), gx_school: v('fS'), gx_region: v('fR'), gm_match: true } } });
    if (error) return fail(error);
    if (data?.session) return start();
    MODE = 'in'; viewOut(t('gx_sent'));
  };
}
function viewDetails(meta) {
  $('view').innerHTML = `<section class="card gx-auth"><h2>${esc(t('gx_reg_h'))}</h2><form id="gmD" novalidate>
      ${fld('fN', 'gx_name', 'text', 'maxlength="120" required')}${fld('fS', 'gx_school', 'text', 'maxlength="160" required')}
      <div class="gx-2">${fld('fR', 'gx_region', 'text', 'maxlength="120"')}${fld('fP', 'gx_phone', 'tel', 'maxlength="30" placeholder="+998"')}</div>
      <p class="ask-err" hidden></p><button class="btn">${esc(t('save'))}</button></form></section>`;
  $('fN').value = meta.full_name || ''; $('fP').value = meta.phone || '';
  $('gmD').onsubmit = async (e) => { e.preventDefault(); const er = e.target.querySelector('.ask-err');
    try { await rpc('gx_register', { p_name: $('fN').value, p_school: $('fS').value, p_region: $('fR').value || null, p_phone: $('fP').value || null, p_match: true }); start(); }
    catch (x) { er.textContent = errText(x); er.hidden = false; } };
}

/* ---------- a small dialog with Save / Cancel ---------- */
function dlg(html, save, okLabel = 'save') {
  const d = document.createElement('dialog'); d.className = 'gm-dlg';
  d.innerHTML = `<form method="dialog" novalidate>${html}<p class="ask-err" hidden></p><div class="dlg-actions"><button type="button" class="btn ghost" data-close>${esc(t('cancel'))}</button><button class="btn" data-ok>${esc(t(okLabel))}</button></div></form>`;
  document.body.appendChild(d); d.addEventListener('close', () => d.remove());
  d.addEventListener('click', (e) => { if (e.target.closest('[data-close]')) d.close(); });
  d.querySelector('form').onsubmit = async (e) => {
    e.preventDefault(); const b = d.querySelector('[data-ok]'), er = d.querySelector('.ask-err'); b.disabled = true; er.hidden = true;
    try { await save(d.querySelector('form'), d); d.close(); toast(t('saved')); await load(); } catch (x) { er.textContent = typeof x === 'string' ? x : errText(x); er.hidden = false; b.disabled = false; }
  };
  d.showModal(); hydrateIcons(d); return d;
}

/* ---------- approved + switched on: the students ---------- */
async function load() { H = await rpc('gm_home'); draw(); }
function draw() {
  if (!H || H.state !== 'ok') return;
  const S = H.students || [];
  if (!lang) lang = (LANG === 'kaa' || LANG === 'uz' || LANG === 'ru') ? LANG : 'en';
  $('view').innerHTML = `<section class="card ec-hero"><span class="ec-hi">${icon('compass', 22)}</span><div><h3>${esc(t('gm_title'))}</h3>
      <p class="muted">${esc(t('gm_hello', { s: H.account.school, n: H.day_left, m: H.per_day }))}</p></div></section>
    <section class="gm-head"><h2>${esc(t('gm_students'))} <small class="muted">${esc(t('gm_by', { n: S.length }))}</small></h2><button type="button" class="btn" data-gm="add">${icon('plus', 16)} ${esc(t('gm_add'))}</button></section>
    ${S.length ? S.map(student).join('') : `<section class="card">${emptyState('users', t('gm_none'))}</section>`}`;
  hydrateIcons($('view')); USG.mount(async (s) => { location.hash = '#s' + s.gm; await load(); });
}
function student(s) {
  const f = s.facts || {}, apps = f.applications || [], res = s.last && s.last.result, open = location.hash === '#s' + s.id;
  return `<details class="card gm-st" data-s="${s.id}"${open ? ' open' : ''}><summary><div class="gm-st-h"><b>${esc(s.label)}</b><span class="um-fit">${esc(s.grade)}-${esc(t('gm_grade').toLowerCase())}</span>
      <small class="muted">${esc(t('um_sees_n', { a: (s.certs || []).length, b: apps.length }))}</small>${res ? `<small class="muted">· ${esc(when(s.last.created_at))}</small>` : ''}</div>
      <span class="gm-st-acts"><button type="button" class="btn sm ghost" data-gm="edit" data-id="${s.id}">${icon('edit', 14)} ${esc(t('gm_edit'))}</button><button type="button" class="btn sm ghost danger" data-gm="del" data-id="${s.id}" aria-label="${esc(t('gm_x'))}">${icon('trash', 14)}</button></span></summary>
    <div class="um-grid gm-facts">
      <div><h4>${esc(t('gm_certs'))}</h4>${(s.certs || []).length ? `<ul class="um-tags">${s.certs.map(c => `<li>${esc([c.type, c.subject, c.level, c.result].filter(Boolean).join(' · '))}</li>`).join('')}</ul>` : `<p class="muted small">${esc(t('um_none'))}</p>`}</div>
      <div><h4>${esc(t('gm_avgs'))}</h4>${(s.avgs || []).length ? `<ul class="um-avg">${s.avgs.slice(0, 12).map(a => `<li><span>${esc(a.subject)}</span><span class="ec-bar"><i class="${a.avg10 >= 8.5 ? 'g5' : a.avg10 >= 7 ? '' : a.avg10 >= 5 ? 'g3' : 'g2'}" style="width:${a.avg10 * 10}%"></i></span><b>${a.avg10}</b></li>`).join('')}</ul>` : `<p class="muted small">${esc(t('um_none'))}</p>`}</div>
    </div>${s.note ? `<p class="small muted gm-note">${esc(s.note)}</p>` : ''}
    <div class="gm-sub"><h4>${esc(t('gm_unis'))}</h4><button type="button" class="btn sm ghost" data-gm="uni" data-id="${s.id}">${icon('plus', 14)} ${esc(t('gm_uni_add'))}</button></div>
    ${apps.length ? `<ul class="um-reqs">${apps.map(a => { const r = a.requirements || {};
      return `<li class="gm-app"><div><b>${esc(a.university)}</b> <small class="muted">${esc([a.country, a.program, a.intake_year, a.deadline ? t('um_deadline', { d: day(a.deadline) }) : ''].filter(Boolean).join(' · '))}</small>
        <small>${esc([r.ielts_min ? 'IELTS ' + r.ielts_min : '', r.sat_min ? 'SAT ' + r.sat_min : '', r.tests || ''].filter(Boolean).join(' · ') || t('um_noreq'))}</small></div>
        <span class="gm-app-r">${a.now_category ? fitChip(a.now_category) : ''}<button type="button" class="btn sm ghost danger" data-gm="unidel" data-id="${a.id}" aria-label="${esc(t('gm_x'))}">${icon('x', 14)}</button></span></li>`; }).join('')}</ul>` : `<p class="muted small">${esc(t('gm_noapps'))}</p>`}
    ${USG.slot({ gm: s.id })}
    <div class="ec-form gm-run"><div class="ec-row ec-opts">
        <div><span class="ec-lab">${esc(t('ec_lang'))}</span><div class="ec-chips">${LANGS.map(l => `<button type="button" class="ec-chip${l === lang ? ' on' : ''}" data-gm-lang="${l}">${esc(t('ec_l_' + l))}</button>`).join('')}</div></div>
        <div><span class="ec-lab">${esc(t('ec_model'))}</span><div class="ec-chips">${MODELS.map(([v, k]) => `<button type="button" class="ec-chip${v === (model || MODELS[0][0]) ? ' on' : ''}" data-gm-model="${v}">${esc(t(k))}</button>`).join('')}</div></div></div>
      <div class="ec-go">${working === s.id ? `<div class="ec-wait"><span class="ec-spin" aria-hidden="true"></span><div><b>${esc(t('um_working'))}</b><small class="muted">${esc(t('ec_working_p'))}</small></div></div>`
        : apps.length ? `<button type="button" class="btn" data-gm="go" data-id="${s.id}">${icon('compass', 16)} ${esc(t(res ? 'um_again' : 'um_go'))}</button>` : ''}
        ${apps.length ? `<p class="ec-left small muted">${esc(t('um_left', { n: H.day_left }))}</p>` : ''}</div></div>
    ${res ? result(res, s.last, apps) : ''}
  </details>`;
}
function result(res, last, apps) {
  const byId = new Map(apps.map(a => [a.id, a])), n = { safety: 0, match: 0, reach: 0, unknown: 0 };
  res.apps.forEach(x => { n[x.fit in n ? x.fit : 'unknown']++; });
  return `<section class="um-sum gm-sum"><div class="um-mix">${['safety', 'match', 'reach', 'unknown'].map(k => `<div class="um-m ${FIT[k]}"><b>${n[k]}</b><span>${esc(t('um_f_' + k))}</span></div>`).join('')}</div>
      <p class="ec-over-t">${esc(res.summary)}</p>${res.profile ? `<p class="small muted">${icon('user', 14)} ${esc(res.profile)}</p>` : ''}
      <p class="small muted">${esc([when(last.created_at), last.model.replace('claude-', '')].filter(Boolean).join(' · '))}</p></section>
    <ol class="um-list">${res.apps.map(x => { const a = byId.get(x.id), gone = !a, same = a && a.now_category === x.fit;
      return `<li class="um-app gm-res"><div class="um-h"><div><b>${esc(a ? a.university : t('um_gone'))}</b><small class="muted">${esc(a ? [a.country, a.program].filter(Boolean).join(' · ') : '')}</small></div>${fitChip(x.fit)}</div>
        ${x.why ? `<p>${esc(x.why)}</p>` : ''}
        ${x.missing.length ? `<ul class="um-miss">${x.missing.map(m => `<li>${icon('alert', 13)} ${esc(m)}</li>`).join('')}</ul>` : ''}
        ${x.next ? `<p class="ec-how"><span>${esc(t('ec_how'))}:</span> ${esc(x.next)}</p>` : ''}
        ${gone ? '' : `<div class="um-act"><small class="muted">${esc(t('gm_now'))}: ${a.now_category ? fitChip(a.now_category) : esc(t('um_unset'))}</small>
          ${x.fit !== 'unknown' && !same ? `<button type="button" class="btn ghost sm" data-gm="save" data-id="${x.id}" data-cat="${x.fit}">${icon('check', 14)} ${esc(t('gm_save_here'))}</button>` : ''}</div>`}</li>`; }).join('')}</ol>
    ${res.gaps.length ? `<section class="ec-qs gm-gaps"><h3>${icon('flag', 18)} ${esc(t('um_gaps'))}</h3><ol>${res.gaps.map(g => `<li>${esc(g)}</li>`).join('')}</ol></section>` : ''}`;
}

/* ---------- student form ---------- */
function certRow(c = {}) {
  const cur = CTYPES.find(([v]) => v === c.type) || (c.type ? CTYPES[5] : CTYPES[0]);
  return `<div class="gm-row" data-cert><select name="ct">${CTYPES.map(([v, k]) => `<option value="${esc(v)}"${v === cur[0] ? ' selected' : ''}>${esc(t(k))}</option>`).join('')}</select>
    <input name="cx" placeholder="${esc(t('gm_ct_other'))}" maxlength="60" value="${esc(cur[0] === '' ? (c.type || '') : '')}" ${cur[0] === '' ? '' : 'hidden'}>
    <input name="cs" placeholder="${esc(t('gm_c_subject'))}" maxlength="60" value="${esc(c.subject || '')}" ${cur[2].includes('subject') ? '' : 'hidden'}>
    <input name="cl" placeholder="${esc(t('gm_c_level'))}" maxlength="20" value="${esc(c.level || '')}" ${cur[2].includes('level') ? '' : 'hidden'}>
    <input name="cr" placeholder="${esc(t('gm_c_result'))}" maxlength="20" value="${esc(c.result || '')}" ${cur[2].includes('result') ? '' : 'hidden'}>
    <button type="button" class="btn sm ghost danger" data-rm aria-label="${esc(t('gm_x'))}">×</button></div>`;
}
const avgRow = (a = {}) => `<div class="gm-row gm-row-a" data-avg><input name="as" placeholder="${esc(t('gm_a_subject'))}" maxlength="60" value="${esc(a.subject || '')}">
  <input name="aa" type="number" min="0" max="10" step="0.1" inputmode="decimal" placeholder="${esc(t('gm_a_avg'))}" value="${a.avg10 ?? ''}"><button type="button" class="btn sm ghost danger" data-rm aria-label="${esc(t('gm_x'))}">×</button></div>`;
function studentDlg(s) {
  const d = dlg(`<h2>${esc(t(s ? 'gm_edit' : 'gm_add'))}</h2>
    <div class="gx-2"><label class="gx-f">${esc(t('gm_label'))}<input name="lb" maxlength="120" required value="${esc(s?.label || '')}"></label>
      <label class="gx-f">${esc(t('gm_grade'))}<select name="gr">${[9, 10, 11, 12].map(g => `<option${g === (s?.grade || 11) ? ' selected' : ''}>${g}</option>`).join('')}</select></label></div>
    <h3>${esc(t('gm_certs'))}</h3><div id="gmC">${(s?.certs || []).map(certRow).join('')}</div><button type="button" class="btn sm ghost" data-addc>${esc(t('gm_cert_add'))}</button>
    <h3>${esc(t('gm_avgs'))} <small class="muted">${esc(t('gm_avgs_p'))}</small></h3><div id="gmA">${(s?.avgs || []).map(avgRow).join('')}</div><button type="button" class="btn sm ghost" data-adda>${esc(t('gm_avg_add'))}</button>
    <label class="gx-f">${esc(t('gm_note'))}<input name="nt" maxlength="300" value="${esc(s?.note || '')}" placeholder="${esc(t('gm_note_ph'))}"></label>`,
  async (f) => {
    const certs = [...d.querySelectorAll('[data-cert]')].map(r => { const v = (n) => { const el = r.querySelector(`[name=${n}]`); return el.hidden ? '' : el.value.trim(); }, ty = v('ct') || v('cx');
      return { type: ty, subject: v('cs') || null, level: v('cl') || null, result: v('cr') || null }; }).filter(c => c.type);
    const avgs = [...d.querySelectorAll('[data-avg]')].map(r => ({ subject: r.querySelector('[name=as]').value.trim(), avg10: r.querySelector('[name=aa]').value })).filter(a => a.subject && a.avg10 !== '');
    if (!f.elements.lb.value.trim()) throw t('gm_e_label');
    const id = await rpc('gm_student_save', { p_id: s?.id || null, p_label: f.elements.lb.value, p_grade: +f.elements.gr.value, p_certs: certs, p_avgs: avgs, p_note: f.elements.nt.value || null });
    location.hash = '#s' + id;
  });
  const wire = () => d.querySelectorAll('[data-cert] select').forEach(sel => { sel.onchange = () => { const r = sel.closest('[data-cert]'), k = CTYPES.find(([v]) => v === sel.value) || CTYPES[5];
    r.querySelector('[name=cx]').hidden = k[0] !== ''; r.querySelector('[name=cs]').hidden = !k[2].includes('subject'); r.querySelector('[name=cl]').hidden = !k[2].includes('level'); r.querySelector('[name=cr]').hidden = !k[2].includes('result'); }; });
  wire();
  d.addEventListener('click', (e) => {
    if (e.target.closest('[data-rm]')) return e.target.closest('.gm-row').remove();
    if (e.target.closest('[data-addc]')) { d.querySelector('#gmC').insertAdjacentHTML('beforeend', certRow()); wire(); }
    if (e.target.closest('[data-adda]')) d.querySelector('#gmA').insertAdjacentHTML('beforeend', avgRow());
  });
}
/* ---------- add a university from the school's list ---------- */
async function uniDlg(sid) {
  if (!UNIS) UNIS = await rpc('gm_unis');
  const now = new Date(), gr = H.students.find(s => s.id === sid)?.grade || 11;
  const y = now.getFullYear() + (now.getMonth() >= 8 ? 1 : 0) + Math.max(11 - gr, 0); let pick = null;   // the summer after grade 11, as in us_add (sql/187)
  const d = dlg(`<h2>${esc(t('gm_uni_add'))}</h2><input class="gm-find" id="gmQ" placeholder="${esc(t('gm_uni_find'))}" autocomplete="off"><div class="gm-ulist" id="gmU"></div>
    <div class="gx-2"><label class="gx-f">${esc(t('gm_program'))}<input name="pg" maxlength="160"></label><label class="gx-f">${esc(t('gm_year'))}<input name="yr" type="number" min="2025" max="2040" value="${y}"></label></div>`,
  async (f) => { if (!pick) throw t('gm_uni_find'); await rpc('gm_app_add', { p_student: sid, p_university: pick, p_program: f.elements.pg.value || null, p_year: +f.elements.yr.value || null }); location.hash = '#s' + sid; }, 'gm_uni_add');
  const list = () => { const q = d.querySelector('#gmQ').value.trim().toLowerCase(), hit = UNIS.filter(u => !q || (u.name + ' ' + u.country + ' ' + (u.city || '')).toLowerCase().includes(q)).slice(0, 40);
    d.querySelector('#gmU').innerHTML = hit.length ? hit.map(u => `<button type="button" class="gm-u${u.id === pick ? ' on' : ''}" data-u="${u.id}"><b>${esc(u.name)}</b><small>${esc([u.country, u.city].filter(Boolean).join(', '))}${u.req ? ` · ${esc(t('gm_uni_req'))}` : ''}${u.deadline ? ` · ${esc(t('um_deadline', { d: day(u.deadline) }))}` : ''}</small></button>`).join('') : `<p class="muted small">${esc(t('gm_uni_none'))}</p>`; };
  d.querySelector('#gmQ').oninput = list; list();
  d.querySelector('#gmU').addEventListener('click', (e) => { const b = e.target.closest('[data-u]'); if (!b) return; pick = +b.dataset.u; list(); });
  setTimeout(() => d.querySelector('#gmQ').focus(), 50);
}

/* ---------- run the match ---------- */
async function go(sid) {
  if (working) return;
  const { data: { session } } = await sb.auth.getSession(); if (!session) return;
  working = sid; draw();
  let res = {}, status = 0;
  try {
    const r = await fetch(SUPABASE_URL + '/functions/v1/essay-coach', { method: 'POST',
      headers: { Authorization: 'Bearer ' + session.access_token, apikey: SUPABASE_KEY, 'Content-Type': 'application/json' },
      body: JSON.stringify({ action: 'match', guest: true, student: sid, lang, model }) });
    status = r.status; res = await r.json().catch(() => ({}));
  } catch (e) { res = { ok: false, reason: 'ai' }; }
  working = 0; location.hash = '#s' + sid;
  if (status === 404 && !res.reason) { draw(); return toast(t('ec_r_fn'), 'err'); }
  await load();
  if (!res.ok) toast(t({ 'day limit': 'ec_r_day', 'month limit': 'ec_r_month', busy: 'ec_r_busy', 'no applications': 'gm_noapps', 'not allowed': 'gm_r_off' }[res.reason] || 'ec_r_ai'), 'err');
}

document.addEventListener('click', async (e) => {
  const lg = e.target.closest('[data-gm-lang]'); if (lg) { lang = lg.dataset.gmLang; keepOpen(lg); return draw(); }
  const md = e.target.closest('[data-gm-model]'); if (md) { model = md.dataset.gmModel; keepOpen(md); return draw(); }
  const b = e.target.closest('[data-gm]'); if (!b) return;
  e.preventDefault(); const id = +b.dataset.id, k = b.dataset.gm;
  try {
    if (k === 'add') return studentDlg(null);
    if (k === 'edit') return studentDlg(H.students.find(s => s.id === id));
    if (k === 'del') { if (await ask(t('gm_del_s'), { danger: true })) { await rpc('gm_student_delete', { p_id: id }); await load(); } return; }
    if (k === 'uni') return uniDlg(id);
    if (k === 'unidel') { keepOpen(b); if (await ask(t('gm_del_a'), { danger: true })) { await rpc('gm_app_delete', { p_id: id }); await load(); } return; }
    if (k === 'go') return go(id);
    if (k === 'save') { keepOpen(b); await rpc('gm_apply', { p_app: id, p_category: b.dataset.cat }); toast(t('ec_saved')); await load(); }
  } catch (x) { toast(errText(x), 'err'); }
});
const keepOpen = (el) => { const s = el.closest('[data-s]'); if (s) location.hash = '#s' + s.dataset.s; };

/* ---------- start: who is this? ---------- */
async function start() {
  const { data: { session } } = await sb.auth.getSession();
  if (!session) return viewOut();
  $('gmOut').hidden = false;
  try { H = await rpc('gm_home'); } catch (x) { return msg('alert', errText(x)); }
  if (H.state === 'member') return msg('quiz', t('gm_member'), `<a class="btn" href="dashboard.html">${esc(t('dashboard'))}</a>`);
  if (H.state === 'blocked') return msg('lock', t('gx_blocked'));
  if (H.state === 'none') {
    const m = session.user.user_metadata || {};
    if (m.gx_school) { try { await rpc('gx_register', { p_name: m.full_name || '', p_school: m.gx_school, p_region: m.gx_region || null, p_phone: m.phone || null, p_match: true }); return start(); } catch (x) { if (!/name and school/.test(x.message)) return msg('alert', errText(x)); } }
    return viewDetails(m);
  }
  if (H.state === 'waiting') return msg('clock', t('gx_wait_h'), esc(t('gm_wait_p')) + `<br><b>${esc(H.account.school)}</b>`);
  if (H.state === 'off') return msg('lock', t('gm_off_h'), esc(t('gm_off_p')) + `<br><b>${esc(H.account.school)}</b>`);
  draw();
}
applyI18n();
$('gmOut').onclick = async () => { await sb.auth.signOut(); H = null; MODE = 'in'; viewOut(); };
start();
