// Student portfolio (portfolio.html, sql/93). Labels portfolio-i18n.js (po_), styles portfolio.css (po-), rules portfolio-core.js (PFC),
// PDF portfolio-pdf.js (PFP). Students: own portfolio. Admin, counsellor, class teacher: list, checking, any portfolio of theirs (?id=).
// Other teachers: only the entries where a student named them. Every change to entries and PDFs goes through database functions.
const $ = (id) => document.getElementById(id);
let ME = null, STAFF = false, SID = null, ST = null, ABOUT = null, ITEMS = [], AUTO = { exams: [], school: [], books: [] }, VERS = [], ISS = [], CONF = null;
let QUEUE = [], LIST = [], F_CLS = '', F_Q = '', F_NP = false, PHOTO = '', FACES = {};
const rpc = async (name, args) => { const { data, error } = await sb.rpc(name, args); if (error) throw error; return data; };
const take = (r) => { if (r.error) throw r.error; return r.data; };

function errText(e) {
  const m = String(e?.message || e || '');
  const map = [['at most 15 PDFs', 'po_e_limit'], ['at most 80', 'po_e_80'], ['not allowed', 'po_e_rights'], ['row-level security', 'po_e_rights'], ['in the future', 'po_e_future'],
    ['write the reason', 'po_e_reason'], ['choose at least one', 'po_b_pick'], ['link_url', 'po_e_link'], ['email_check', 'po_e_email'], ['does not exist', 'po_not_ready'], ['Could not find', 'po_not_ready']];
  const hit = map.find(([k]) => m.includes(k));
  return hit ? t(hit[1]) : niceError(e);
}
const stop = (ic, msg) => { $('view').innerHTML = `<div class="card">${emptyState(ic, msg)}</div>`; };
function dlg(html, cls = '') {
  const d = document.createElement('dialog');
  d.className = 'po-dlg ' + cls; d.innerHTML = html;
  document.body.appendChild(d);
  d.addEventListener('close', () => d.remove());
  d.showModal();
  return d;
}

(async () => {
  ME = await getMe();
  if (!ME) return location.replace('index.html?next=' + encodeURIComponent(location.pathname + location.search + location.hash));
  if (!isMember(ME.profile) || !requireFeature('portfolio')) return location.replace('dashboard.html');
  fillUser(ME.profile, ME.user);
  $('nav').innerHTML = navHtml('po_title', ME.profile);
  STAFF = isStaff(ME.profile);
  SID = new URLSearchParams(location.search).get('id');
  try {
    if (!STAFF) {
      SID = take(await sb.from('students').select('id').eq('profile_id', ME.user.id).maybeSingle())?.id;
      if (!SID) return stop('user', t('po_no_record'));
    }
    if (SID) { await loadOne(); drawOne(); }
    else { await loadStaff(); window.addEventListener('hashchange', drawStaff); drawStaff(); }
  } catch (e) { console.warn(e); stop('shield', errText(e)); }
})();

/* ================= one portfolio ================= */
async function loadOne() {
  if (STAFF && !(await rpc('portfolio_can', { sid: SID }))) throw new Error('not allowed');
  const s = take(await sb.from('students').select('id, full_name, import_key, current_class_id').eq('id', SID).maybeSingle());
  if (!s) throw new Error('not allowed');
  const [c, a, i, au, v, p, ph] = await Promise.all([
    sb.from('classes').select('id, name').eq('id', s.current_class_id).maybeSingle(),
    sb.from('portfolio_about').select('*').eq('student_id', SID).maybeSingle(),
    sb.from('portfolio_items').select('*').eq('student_id', SID), rpc('portfolio_auto', { p_student: SID }),
    sb.from('portfolio_versions').select('*').eq('student_id', SID).order('updated_at', { ascending: false }),
    sb.from('portfolio_issues').select('*').eq('student_id', SID).order('issued_at', { ascending: false }),
    photoMap()
  ]);
  ST = { id: s.id, full_name: nameCase(s.full_name), cls: c.data?.name || '' };
  PHOTO = PFC.photoOf(ph, s).big;
  ABOUT = take(a); ITEMS = take(i) || []; AUTO = au || AUTO; VERS = take(v) || []; ISS = take(p) || [];
}
let _map = null;
const photoMap = () => _map ??= fetch('data/students.json', { cache: 'no-cache' }).then(r => r.ok ? r.json() : null).then(j => j?.students || {}).catch(() => ({}));
// a photo that cannot be loaded gives its place back to the frame / the initials
document.addEventListener('error', (e) => { const i = e.target; if (i.matches?.('img[data-face]')) i.replaceWith(...faceless(i.dataset.face)); }, true);
const faceless = (kind) => { const x = document.createElement('template'); x.innerHTML = kind === 'big' ? noPhoto() : esc(kind); return x.content.childNodes; };
const noPhoto = () => `<span class="po-noph">${icon('user', 40)}<small>${esc(t('po_ph_soon'))}</small></span>`;
const face = (id, name) => `<span class="avatar po-av">${FACES[id] ? `<img src="${esc(FACES[id])}" alt="" loading="lazy" data-face="${esc(initials(name))}">` : esc(initials(name))}</span>`;
async function refresh() { await loadOne(); drawOne(); }

function statusChip(x) {
  if (x.kind === 'book') return '';
  const M = { confirmed: ['ok', 'check'], waiting: ['wait', 'clock'], returned: ['back', 'reply'] }[x.status];
  return `<span class="po-st po-${M[0]}"${x.status === 'confirmed' && x.reviewed_name ? ` title="${esc(x.reviewed_name)} · ${esc(fmtDate(x.reviewed_at))}"` : ''}>${icon(M[1], 13)} ${esc(t('po_s_' + x.status))}</span>`;
}
function entryHtml(x, acts) {
  const m = PFP.meta(x, LANG), p = PFP.period(x, LANG);
  return `<li class="po-it${x.status === 'returned' ? ' ret' : ''}" data-it="${x.id}">
    <span class="po-when">${esc(p)}</span>
    <div class="po-body"><h3>${esc(x.title)}${x.result ? ` <span class="po-res">${esc(x.result)}</span>` : ''}</h3>
      ${x.kind === 'book' && x.org ? `<p class="po-meta">${esc(x.org)}</p>` : ''}${m ? `<p class="po-meta">${esc(m)}</p>` : ''}
      ${x.description ? `<p class="po-desc">${esc(x.description)}</p>` : ''}
      ${x.status === 'returned' && x.review_note ? `<p class="po-note">${icon('reply', 14)} <span><b>${esc(x.reviewed_name || '')}</b> ${esc(x.review_note)}</span></p>` : ''}
      <div class="po-foot">${statusChip(x)}
        ${x.proof_file ? `<button type="button" class="po-lnk" data-proof="${esc(x.proof_file)}">${icon('file', 13)} ${esc(t('po_proof'))}</button>` : ''}
        ${x.link_url ? `<a class="po-lnk" href="${esc(x.link_url)}" target="_blank" rel="noopener noreferrer">${icon('globe', 13)} ${esc(t('po_link'))}</a>` : ''}</div></div>
    <div class="po-acts">${acts}</div></li>`;
}
const autoRow = (title, date, foot) => `<li class="po-it"><span class="po-when">${esc(date)}</span><div class="po-body"><h3>${title}</h3><div class="po-foot">${foot}</div></div></li>`;
const secHtml = (k, ic, h, rows, add, note) => `<section class="card po-sec" id="sec-${k}"><div class="po-sec-h"><span class="po-ic">${icon(ic, 19)}</span><h2>${esc(h)}</h2>${note ? `<small>${esc(note)}</small>` : ''}
    ${add ? `<button type="button" class="iconbtn po-plus" data-add="${k}" title="${esc(t('po_add'))}" aria-label="${esc(t('po_add'))}: ${esc(h)}">${icon('plus', 17)}</button>` : ''}</div><ul class="po-list">${rows.join('')}</ul></section>`;

function drawOne() {
  const st = PFC.steps(ABOUT, ITEMS, AUTO), pc = PFC.percent(st), next = st.find(x => !x[1]);
  const own = ITEMS.filter(x => x.kind !== 'book'), n = (s) => own.filter(x => x.status === s).length;
  const R = 34, C = 2 * Math.PI * R;
  const stat = (v, k) => `<span><b>${v}</b> ${esc(t(k))}</span>`;
  const secs = [];
  if (AUTO.exams.length) secs.push(secHtml('exams', 'award', t('po_exams'), AUTO.exams.map(x => autoRow(`${esc(PFP.examTitle(x, LANG))} <span class="po-res">${esc(PFP.examScore(x))}</span>`, PFP.period({ kind: 'olympiad', start_on: x.date }, LANG),
    x.ok ? `<span class="po-st po-ok">${icon('check', 13)} ${esc(t('po_s_confirmed'))}</span>` : `<span class="po-st po-wait">${icon('clock', 13)} ${esc(t('po_s_unver'))}</span>`)), false, t('po_auto')));
  PFC.KINDS.forEach(k => {
    const rows = PFC.sorted(ITEMS.filter(x => x.kind === k)).map(x => entryHtml(x, `<button type="button" class="${x.status === 'returned' ? 'btn sm' : 'iconbtn'}" data-edit="${x.id}" title="${esc(t('po_edit'))}" aria-label="${esc(t('po_edit'))}: ${esc(x.title)}">${icon('edit', 15)}${x.status === 'returned' ? ' ' + esc(t('po_fix')) : ''}</button>`));
    if (k === 'book') AUTO.books.forEach(x => rows.push(autoRow(`${esc(x.title)}`, PFP.period({ kind: 'book', start_on: x.date }, LANG), `${x.author ? `<span class="po-meta">${esc(x.author)}</span>` : ''}<span class="po-st po-lib">${icon('book', 13)} ${esc(t('po_lib'))}</span>`)));
    if (rows.length) secs.push(secHtml(k, PFC.ICON[k], t('po_k_' + k), rows, true));
    if (k === 'olympiad' && AUTO.school.length) secs.push(secHtml('school', 'file', t('po_school'), AUTO.school.map(x => autoRow(esc(x.reason), PFP.period({ kind: 'olympiad', start_on: x.date }, LANG), `<span class="po-st po-ok">${icon('check', 13)} ${esc(t('po_s_confirmed'))}</span>`)), false, t('po_auto')));
  });
  const A = ABOUT || {};
  $('view').innerHTML = `${STAFF ? `<a class="po-backl" href="portfolio.html#students">${icon('arrowLeft', 16)} ${esc(t('po_back'))}</a>` : ''}
  <section class="po-hero">
    <div class="po-who"><span class="po-ph">${PHOTO ? `<img src="${esc(PHOTO)}" alt="${esc(ST.full_name)}" data-face="big">` : noPhoto()}</span>
      <div><h1>${esc(ST.full_name)}</h1><p class="po-hl">${A.headline ? esc(A.headline) : `<button type="button" data-about>${esc(t('po_headline_empty'))} ${icon('edit', 14)}</button>`}</p>
      <p class="po-stats">${ST.cls ? `<span class="po-cls">${esc(ST.cls)}</span>` : ''}${stat(n('confirmed'), 'po_n_confirmed')}${n('waiting') ? stat(n('waiting'), 'po_n_waiting') : ''}${stat(AUTO.exams.length + AUTO.school.length, 'po_n_certs')}${stat(ITEMS.length - own.length + AUTO.books.length, 'po_n_books')}</p></div></div>
    <div class="po-ring" role="img" aria-label="${pc}% ${esc(t('po_full'))}"><svg viewBox="0 0 84 84" aria-hidden="true"><circle cx="42" cy="42" r="${R}"/><circle class="v" cx="42" cy="42" r="${R}" stroke-dasharray="${(C * pc / 100).toFixed(1)} ${C.toFixed(1)}" transform="rotate(-90 42 42)"/></svg><b>${pc}%</b><small>${esc(t('po_full'))}</small></div>
    <div class="po-hero-f">${next ? `<button type="button" class="po-next" data-step="${next[0]}"><small>${esc(t('po_next'))}</small><b>${esc(t('po_st_' + next[0]))}</b>${icon('arrowRight', 18)}</button>` : ''}
      <button type="button" class="btn po-w" data-add="">${icon('plus', 17)} ${esc(t('po_add'))}</button><button type="button" class="btn gold" id="mk">${icon('download', 17)} ${esc(t('po_make'))}</button></div>
  </section>
  <div class="po-grid"><div class="po-main">${secs.length ? secs.join('') : `<div class="card po-start"><h2>${esc(t('po_empty'))}</h2><p>${esc(t('po_empty_p'))}</p>${tiles()}</div>`}</div>
  <aside class="po-side">
    <section class="card"><div class="po-sec-h"><h2>${esc(t('po_about'))}</h2><button type="button" class="iconbtn" data-about title="${esc(t('po_edit'))}" aria-label="${esc(t('po_edit'))}: ${esc(t('po_about'))}">${icon('edit', 15)}</button></div>
      ${A.about ? `<p class="po-about">${esc(A.about)}</p>` : `<p class="muted">${esc(t('po_about_ph'))}</p>`}
      ${[['po_languages', A.languages], ['po_skills', A.skills], ['po_email', A.email]].filter(r => r[1]).map(([k, v]) => `<p class="po-kv"><small>${esc(t(k))}</small>${esc(v)}</p>`).join('')}</section>
    <section class="card" id="issued"><div class="po-sec-h"><h2>${esc(t('po_i_h'))}</h2></div>${ISS.length ? `<ul class="po-iss">${ISS.map(issHtml).join('')}</ul>` : `<p class="muted">${esc(t('po_i_none'))}</p>`}</section>
  </aside></div>`;
}
function issHtml(x) {
  return `<li class="${x.revoked_at ? 'off' : ''}"><b>${esc(x.name)}</b> <small>${esc(x.lang === 'kaa' ? 'QQ' : x.lang.toUpperCase())} · ${esc(fmtDate(x.issued_at))}</small>
    <small>${x.revoked_at ? esc(t('po_i_revoked')) : `<code>${esc(PFC.fmtCode(x.code))}</code>${x.checks ? ' · ' + esc(t('po_i_checks', { n: x.checks })) : ''}`}</small>
    ${x.revoked_at ? '' : `<span class="po-iss-a"><button type="button" class="po-lnk" data-dl="${x.id}">${icon('download', 13)} ${esc(t('po_b_again'))}</button><a class="po-lnk" href="${PFP.VERIFY + x.code}" target="_blank" rel="noopener">${icon('shield', 13)} ${esc(t('po_i_open'))}</a><button type="button" class="po-lnk red" data-revoke="${x.id}">${esc(t('po_i_revoke'))}</button></span>`}</li>`;
}
const tiles = () => `<div class="po-tiles">${PFC.KINDS.map(k => `<button type="button" data-add="${k}"><span class="po-ic">${icon(PFC.ICON[k], 20)}</span>${esc(t('po_k_' + k))}</button>`).join('')}</div>`;

document.addEventListener('click', async (e) => {
  const b = e.target.closest('[data-add],[data-edit],[data-about],[data-step],[data-proof],[data-dl],[data-revoke],#mk,[data-ok],[data-ret]');
  if (!b) return;
  const D = b.dataset;
  if (b.id === 'mk') return builder();
  if ('add' in D) { b.closest('dialog')?.close(); return D.add ? form(null, D.add) : dlgTiles(); }
  if (D.edit) return form(ITEMS.find(x => x.id === +D.edit));
  if ('about' in D) return aboutDlg();
  if (D.step) return ['headline', 'about', 'skills'].includes(D.step) ? aboutDlg(D.step) : D.step === 'books' ? form(null, 'book') : D.step === 'confirmed' ? ($('view').querySelector('.po-it') || $('view')).scrollIntoView({ behavior: 'smooth', block: 'center' }) : dlgTiles();
  if (D.proof) {   // the window is opened at once: browsers block windows opened after a wait
    const w = window.open('', '_blank'); const u = await signedUrl('r2:' + D.proof);
    if (u && w) w.location = u; else if (u) location.href = u; else w?.close(); return;
  }
  if (D.ok) return review(+D.ok, true, b);
  if (D.ret) return returnDlg(+D.ret);
  b.disabled = true;
  try {
    if (D.dl) { const x = ISS.find(i => i.id === +D.dl); await download(x.snap, { lang: x.lang, code: x.code, issued: tashDay(x.issued_at) }, x.name); }
    else if (D.revoke && await ask(t('po_i_revoke_q'), { danger: true, ok: t('po_i_revoke') })) { await rpc('portfolio_revoke', { p_id: +D.revoke }); await refresh(); }
  } catch (er) { console.warn(er); toast(D.dl ? t('po_e_pdf') : errText(er), 'err'); }
  b.disabled = false;
});
const tashDay = (iso) => new Date(new Date(iso).getTime() + 5 * 3600e3).toISOString().slice(0, 10);   // the school's date (UTC+5), as printed the first time

function dlgTiles() {
  const d = dlg(`<div class="po-form"><div class="po-dh"><h2>${esc(t('po_what'))}</h2><button type="button" class="iconbtn" data-x aria-label="${esc(t('cancel'))}">${icon('x', 17)}</button></div>${tiles()}</div>`);
  d.querySelector('[data-x]').onclick = () => d.close();
}
// closing with unsaved changes asks first (✕, Esc, Cancel)
function guard(d, dirty) {
  const leave = async () => { if (!dirty() || await ask(t('po_leave_q'), { danger: true, ok: t('yes') })) d.close(); };
  d.addEventListener('cancel', (e) => { if (e.target === d) { e.preventDefault(); leave(); } });
  d.querySelectorAll('[data-x]').forEach(b => { b.onclick = leave; });
}
const snapForm = (f) => JSON.stringify([...new FormData(f)].filter(([, v]) => typeof v === 'string'));

async function form(x, kind) {
  kind = x?.kind || kind;
  const lab = (f) => t(TR[`po_f_${f}_${kind}`] ? `po_f_${f}_${kind}` : 'po_f_' + f), val = (f) => esc(x?.[f] ?? '');
  const fld = (f) => {
    if (f === 'description') return `<label class="full">${esc(lab(f))}<textarea name="${f}" rows="3" maxlength="500">${val(f)}</textarea><small>${esc(t('po_f_desc_tip'))}</small></label>`;
    if (f === 'level') return `<label>${esc(lab(f))}<select name="level"><option value="">—</option>${PFC.LEVELS.map(l => `<option value="${l}" ${x?.level === l ? 'selected' : ''}>${esc(t('po_l_' + l))}</option>`).join('')}</select></label>`;
    if (f === 'start_on' || f === 'end_on') return `<label>${esc(lab(f))}<input type="date" name="${f}" value="${val(f)}" min="2005-01-01"${f === 'start_on' ? ` max="${localDay()}"` : ''}>${f === 'end_on' ? `<small>${esc(t('po_f_end_tip'))}</small>` : ''}</label>`;
    if (f === 'hours_week') return `<label>${esc(lab(f))}<input type="number" name="${f}" min="0.5" max="60" step="0.5" inputmode="decimal" value="${val(f)}"></label>`;
    if (f === 'link_url') return `<label class="full">${esc(lab(f))}<input type="url" name="${f}" maxlength="300" placeholder="https://" value="${val(f)}"></label>`;
    const max = { title: 140, org: 140, role: 100, subject: 60, result: 100 }[f];
    return `<label class="${f === 'title' ? 'full' : ''}">${esc(lab(f))}<input name="${f}" maxlength="${max}" value="${val(f)}"${f === 'result' ? ` placeholder="${esc(t('po_f_result_ph'))}"` : ''}${f === 'title' ? ' required' : ''}></label>`;
  };
  const check = kind !== 'book';
  if (check && !STAFF && !CONF) CONF = await rpc('portfolio_confirmers').catch(() => []) || [];
  let proof = x?.proof_file || null, file = null;
  const d = dlg(`<form class="po-form" novalidate><div class="po-dh"><h2><span class="po-ic">${icon(PFC.ICON[kind], 19)}</span> ${esc(t('po_k_' + kind))}</h2><button type="button" class="iconbtn" data-x aria-label="${esc(t('cancel'))}">${icon('x', 17)}</button></div>
    ${check && STAFF ? `<p class="po-tip">${esc(t('po_f_staff'))}</p>` : x?.status === 'confirmed' ? `<p class="po-tip">${esc(t('po_f_recheck'))}</p>` : ''}
    ${x?.status === 'returned' && x.review_note ? `<p class="po-note">${icon('reply', 14)} <span>${esc(x.review_note)}</span></p>` : ''}
    <div class="fgrid">${PFC.FIELDS[kind].map(fld).join('')}
      ${check ? `<div class="full po-proof"><span class="po-lbl">${esc(t('po_f_proof'))}</span><div id="pfBox"></div><small>${esc(t('po_f_proof_tip'))}</small></div>` : ''}
      ${check && !STAFF ? `<label class="full">${esc(t('po_f_confirmer'))}<select name="confirmer_id"><option value="">${esc(t('po_f_conf_any'))}</option>${CONF.map(c => `<option value="${c.id}" ${x?.confirmer_id === c.id ? 'selected' : ''}>${esc(nameCase(c.full_name))}${c.subject ? ' · ' + esc(c.subject) : ''}</option>`).join('')}</select></label>` : ''}</div>
    <p class="err" role="alert" hidden></p>
    <div class="dlg-actions">${x ? `<button type="button" class="btn danger po-left" data-del>${icon('trash', 15)} ${esc(t('po_del'))}</button>` : ''}<button type="button" class="btn ghost" data-x>${esc(t('cancel'))}</button><button class="btn" type="submit">${esc(t('po_save'))}</button></div></form>`);
  const f = d.querySelector('form'), err = d.querySelector('.err'), first = snapForm(f);
  guard(d, () => snapForm(f) !== first || !!file || proof !== (x?.proof_file || null));
  const box = d.querySelector('#pfBox');
  const drawProof = () => {
    if (!box) return;
    box.innerHTML = file || proof ? `<span class="po-file">${icon('file', 15)} <b>${esc(file ? file.name : t('po_proof'))}</b><button type="button" class="po-lnk red">${esc(t('po_f_remove'))}</button></span>`
      : `<label class="btn ghost sm">${icon('upload', 15)} ${esc(t('po_f_choose'))}<input type="file" accept="application/pdf,image/*" class="po-hid"></label>`;
    const i = box.querySelector('input'), r = box.querySelector('button');
    if (i) i.onchange = () => { const g = i.files[0]; if (g && g.size > MAX_FILE) return say(t('file_too_big', { x: g.name })); if (g) { file = g; drawProof(); } };
    if (r) r.onclick = () => { file = null; proof = null; drawProof(); };
  };
  const say = (m) => { err.textContent = m; err.hidden = false; err.scrollIntoView({ block: 'nearest' }); };
  drawProof();
  d.querySelector('[data-del]')?.addEventListener('click', async () => {
    if (!await ask(t('po_del_q'), { danger: true, ok: t('po_del') })) return;
    try { const p = await rpc('portfolio_delete', { p_id: x.id }); if (p) filesApi({ action: 'delete', id: p }).catch(() => {}); d.close(); toast(t('po_deleted')); await refresh(); } catch (e) { say(errText(e)); }
  });
  f.onsubmit = async (e) => {
    e.preventDefault(); err.hidden = true;
    const p = { kind, proof_file: proof, confirmer_id: x?.confirmer_id || null, ...Object.fromEntries([...new FormData(f)].filter(([, v]) => typeof v === 'string').map(([k, v]) => [k, v.trim()])) };
    if (p.title.length < 2) { say(t('po_e_title')); return f.title.focus(); }
    if (p.link_url && !/^https?:\/\/[^\s<>"]+$/i.test(p.link_url)) return say(t('po_e_link'));
    if (p.start_on && p.start_on > localDay()) return say(t('po_e_future'));
    if (p.start_on && p.end_on && p.end_on < p.start_on) return say(t('po_e_dates'));
    if (!f.checkValidity()) return f.reportValidity();
    const go = f.querySelector('[type=submit]'); go.disabled = true;
    let up = null;
    try {
      if (file) { const g = await compressImage(file); up = await r2Upload(g, { purpose: 'portfolio', name: g.name }); p.proof_file = up.id; }
      await rpc('portfolio_save', { p_student: SID, p, p_id: x?.id ?? null });
      if (x?.proof_file && x.proof_file !== p.proof_file) filesApi({ action: 'delete', id: x.proof_file }).catch(() => {});
      d.close(); toast(t(check && !STAFF ? 'po_sent' : 'po_saved')); await refresh();
    } catch (er) { console.warn(er); if (up) filesApi({ action: 'delete', id: up.id }).catch(() => {}); say(errText(er)); go.disabled = false; }
  };
  if (!x) f.querySelector('input').focus();
}

function aboutDlg(focus) {
  const A = ABOUT || {}, v = (k) => esc(A[k] || '');
  const d = dlg(`<form class="po-form" novalidate><div class="po-dh"><h2>${esc(t('po_about'))}</h2><button type="button" class="iconbtn" data-x aria-label="${esc(t('cancel'))}">${icon('x', 17)}</button></div>
    <div class="fgrid"><label class="full">${esc(t('po_headline'))}<input name="headline" maxlength="120" placeholder="${esc(t('po_headline_ph'))}" value="${v('headline')}"></label>
    <label class="full">${esc(t('po_about'))}<textarea name="about" rows="5" maxlength="900" placeholder="${esc(t('po_about_ph'))}">${v('about')}</textarea><small>${esc(t('po_f_desc_tip'))}</small></label>
    <label class="full">${esc(t('po_languages'))}<input name="languages" maxlength="200" placeholder="${esc(t('po_languages_ph'))}" value="${v('languages')}"></label>
    <label class="full">${esc(t('po_skills'))}<input name="skills" maxlength="300" placeholder="${esc(t('po_skills_ph'))}" value="${v('skills')}"></label>
    <label class="full">${esc(t('po_email'))}<input type="email" name="email" maxlength="120" value="${v('email')}"><small>${esc(t('po_email_tip'))}</small></label></div>
    <p class="err" role="alert" hidden></p><div class="dlg-actions"><button type="button" class="btn ghost" data-x>${esc(t('cancel'))}</button><button class="btn" type="submit">${esc(t('po_save'))}</button></div></form>`);
  const f = d.querySelector('form'), first = snapForm(f), err = d.querySelector('.err');
  guard(d, () => snapForm(f) !== first);
  f[focus === 'skills' ? 'languages' : focus || 'headline'].focus();
  f.onsubmit = async (e) => {
    e.preventDefault(); err.hidden = true;
    const row = { student_id: SID, updated_at: new Date().toISOString() };
    for (const [k, x] of new FormData(f)) row[k] = x.trim() || null;
    if (row.email && !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(row.email)) { err.textContent = t('po_e_email'); err.hidden = false; return f.email.focus(); }
    const go = f.querySelector('[type=submit]'); go.disabled = true;
    try { take(await sb.from('portfolio_about').upsert(row)); d.close(); toast(t('po_saved')); await refresh(); }
    catch (er) { err.textContent = errText(er); err.hidden = false; go.disabled = false; }
  };
}

/* ================= the PDF ================= */
// the photo belongs to the page, not to the copy in the database: a PDF downloaded again gets the newest one
const withPhoto = async (snap, opt) => (snap.photo && PHOTO ? { ...opt, photo: await PFP.photo(PHOTO) } : opt);
async function download(snap, opt, name) {
  const { bytes } = await PFP.make(snap, await withPhoto(snap, opt));
  const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([bytes], { type: 'application/pdf' }));
  a.download = PFC.fileName(snap.student && nameCase(snap.student), name); document.body.appendChild(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 60000);
}
const PDFJS = 'https://cdn.jsdelivr.net/npm/pdfjs-dist@4.10.38/build/';   // same version as certs-import.js
let _pdfjs = null;
async function paint(bytes, box, alive) {
  if (!_pdfjs) { _pdfjs = await import(PDFJS + 'pdf.min.mjs'); _pdfjs.GlobalWorkerOptions.workerSrc = PDFJS + 'pdf.worker.min.mjs'; }
  const doc = await _pdfjs.getDocument({ data: bytes.slice(0) }).promise, out = [];
  for (let i = 1; i <= Math.min(doc.numPages, 5); i++) {
    const pg = await doc.getPage(i), c = document.createElement('canvas'), vp = pg.getViewport({ scale: 1.6 });
    c.width = vp.width; c.height = vp.height;
    await pg.render({ canvasContext: c.getContext('2d'), viewport: vp }).promise;
    out.push(c);
  }
  doc.destroy();
  if (alive()) box.replaceChildren(...out);
}

function builder() {
  let pick = PFC.defaultPick(ITEMS, AUTO, ABOUT), lang = 'en', run = 0, tm = null;
  const groups = [['exams', t('po_exams'), AUTO.exams.map(x => [x.id, `${PFP.examTitle(x, LANG)} ${PFP.examScore(x)}`, x.ok])]]
    .concat(PFC.KINDS.flatMap(k => {
      const own = [['items', t('po_k_' + k), PFC.sorted(ITEMS.filter(x => x.kind === k && x.status !== 'returned')).map(x => [x.id, x.title, x.status !== 'waiting'])]];
      return k === 'olympiad' ? own.concat([['school', t('po_school'), AUTO.school.map(x => [x.id, x.reason, true])]]) : k === 'book' ? own.concat([['books', t('po_lib'), AUTO.books.map(x => [x.id, x.title, true])]]) : own;
    })).filter(g => g[2].length);
  const d = dlg(`<div class="po-dh po-bar"><h2>${esc(t('po_b_h'))}</h2><button type="button" class="iconbtn" data-x aria-label="${esc(t('po_b_close'))}">${icon('x', 17)}</button></div>
  <div class="po-b"><div class="po-opt">
    ${VERS.length ? `<div class="po-o"><span class="po-lbl">${esc(t('po_b_saved'))}</span><div class="po-vers">${VERS.map(v => `<button type="button" class="chip" data-v="${v.id}">${esc(v.name)}</button>`).join('')}</div></div>` : ''}
    <label class="po-o">${esc(t('po_b_for'))}<input id="bName" maxlength="60" placeholder="${esc(t('po_b_for_ph'))}"><small>${esc(t('po_b_for_tip'))}</small></label>
    <div class="po-o"><span class="po-lbl" id="blL">${esc(t('po_b_lang'))}</span><div class="po-seg" role="group" aria-labelledby="blL">${[['en', 'English'], ['uz', 'O‘zbekcha'], ['ru', 'Русский'], ['kaa', 'Qaraqalpaqsha']].map(([k, n]) => `<button type="button" data-l="${k}">${n}</button>`).join('')}</div><small>${esc(t('po_b_lang_tip'))}</small></div>
    <div class="po-o"><div class="po-allr"><span class="po-lbl">${esc(t('po_b_what'))}</span><button type="button" class="po-lnk" data-all="1">${esc(t('po_b_all'))}</button><button type="button" class="po-lnk" data-all="0">${esc(t('po_b_none'))}</button></div>
      <label class="po-ck"><input type="checkbox" data-flag="photo"> <span>${esc(t(PHOTO ? 'po_b_photo' : 'po_b_photo_no'))}</span></label>
      ${ABOUT?.about ? `<label class="po-ck"><input type="checkbox" data-flag="about"> <span>${esc(t('po_about'))}</span></label>` : ''}${ABOUT?.email ? `<label class="po-ck"><input type="checkbox" data-flag="contact"> <span>${esc(t('po_b_contact'))}</span></label>` : ''}
      ${groups.map(([k, h, rows]) => `<fieldset><legend>${esc(h)}</legend>${rows.map(([id, n, ok]) => `<label class="po-ck"><input type="checkbox" data-k="${k}" value="${esc(id)}"> <span>${esc(n)}${ok ? '' : ` <small class="po-wt">${icon('clock', 12)} ${esc(t(k === 'exams' ? 'po_s_unver' : 'po_s_waiting'))}</small>`}</span></label>`).join('')}</fieldset>`).join('')}</div></div>
   <div class="po-prev"><div class="po-ph-h"><b>${esc(t('po_b_preview'))}</b> <span id="bPages" role="status"></span></div><div class="po-paper" id="bPaper"><div class="skel"></div></div></div></div>
  <div class="po-bf"><p id="bNote"></p><button type="button" class="btn gold" id="bGo">${icon('download', 17)} ${esc(t('po_b_go'))}</button></div>`, 'po-build');
  const q = (s) => d.querySelector(s), all = (s) => [...d.querySelectorAll(s)];
  q('[data-x]').onclick = () => d.close();
  const paper = q('#bPaper');
  const sync = () => {
    all('[data-k]').forEach(c => { c.checked = pick[c.dataset.k].map(String).includes(c.value); });
    all('[data-flag]').forEach(c => { c.checked = pick[c.dataset.flag]; });
    all('[data-l]').forEach(b => { b.classList.toggle('on', b.dataset.l === lang); b.setAttribute('aria-pressed', b.dataset.l === lang); });
    draw();
  };
  const draw = () => {
    clearTimeout(tm); const my = ++run, n = PFC.countPick(pick);
    q('#bGo').disabled = !n;
    const w = ITEMS.filter(x => pick.items.includes(x.id) && x.status === 'waiting').length + AUTO.exams.filter(x => pick.exams.includes(x.id) && !x.ok).length;
    q('#bNote').textContent = !n ? t('po_b_pick') : w ? t('po_b_wait', { n: w }) : '';
    if (!n) { paper.innerHTML = emptyState('file', t('po_b_pick')); q('#bPages').textContent = ''; return; }
    tm = setTimeout(async () => {
      try {
        paper.classList.add('busy');
        const sn = PFC.snapOf(pick, ST, ABOUT, ITEMS, AUTO), r = await PFP.make(sn, await withPhoto(sn, { lang }));
        if (my !== run || !d.open) return;
        q('#bPages').textContent = t(r.pages > 2 ? 'po_b_long' : 'po_b_pages', { n: r.pages }); q('#bPages').classList.toggle('warn', r.pages > 2);
        await paint(r.bytes, paper, () => my === run && d.open);
      } catch (e) { console.warn(e); if (my === run) paper.innerHTML = emptyState('alert', t(/photo|fetch/i.test(e.message) && pick.photo && PHOTO ? 'po_b_photo_err' : 'po_e_pdf')); }
      if (my === run) paper.classList.remove('busy');
    }, 250);
  };
  d.addEventListener('change', (e) => {
    const c = e.target;
    if (c.dataset.flag) pick[c.dataset.flag] = c.checked;
    else if (c.dataset.k) pick[c.dataset.k] = all(`[data-k="${c.dataset.k}"]`).filter(x => x.checked).map(x => c.dataset.k === 'school' ? x.value : +x.value);
    else return;
    draw();
  });
  d.addEventListener('click', (e) => {
    const b = e.target.closest('[data-l],[data-all],[data-v]'); if (!b) return;
    if (b.dataset.l) lang = b.dataset.l;
    else if (b.dataset.all) { const f = { about: pick.about, contact: pick.contact, photo: pick.photo }; pick = { ...(b.dataset.all === '1' ? PFC.defaultPick(ITEMS, AUTO, ABOUT) : { items: [], exams: [], school: [], books: [] }), ...f }; }
    else { const v = VERS.find(x => x.id === +b.dataset.v); pick = PFC.cleanPick(v.pick, ITEMS, AUTO); lang = v.lang; q('#bName').value = v.name; all('[data-v]').forEach(x => x.classList.toggle('on', x === b)); }
    sync();
  });
  q('#bGo').onclick = async () => {
    const go = q('#bGo'), name = q('#bName').value.trim() || 'Portfolio', lg = lang, pk = pick;
    go.disabled = true; go.textContent = t('po_b_work');
    let r;
    try { await LD.tools(); if (pk.photo && PHOTO) await PFP.photo(PHOTO); r = await rpc('portfolio_issue', { p_student: SID, p_name: name, p_lang: lg, p_pick: pk }); }
    catch (e) { console.warn(e); toast(String(e?.message || '').includes('portfolio') ? errText(e) : t('po_e_pdf'), 'err'); go.disabled = false; go.innerHTML = `${icon('download', 17)} ${esc(t('po_b_go'))}`; return; }
    const opt = { lang: lg, code: r.code, issued: r.issued };
    // keep the choice under its name (the same name is replaced)
    const old = VERS.find(v => v.name === name), row = { student_id: SID, name, lang: lg, pick: pk, updated_at: new Date().toISOString() };
    const keep = old ? sb.from('portfolio_versions').update(row).eq('id', old.id) : sb.from('portfolio_versions').insert(row);
    await Promise.all([download(r.snap, opt, name).catch(e => { console.warn(e); toast(t('po_e_pdf'), 'err'); }), keep.then(x => x.error && console.warn(x.error))]);
    d.close(); refresh().catch(e => console.warn(e));
    const url = PFP.VERIFY + r.code;
    const ok = dlg(`<div class="po-form po-done"><div class="po-qr">${QR.svg(url, { ecl: 'M', dark: '#0b3a48', border: 1 })}</div><h2>${esc(t('po_b_done'))}</h2><p>${esc(t('po_b_done_p'))}</p><p><code>${esc(PFC.fmtCode(r.code))}</code></p>
      <div class="dlg-actions"><a class="btn ghost" href="${url}" target="_blank" rel="noopener">${icon('shield', 15)} ${esc(t('po_i_open'))}</a><button type="button" class="btn ghost" id="dAgain">${icon('download', 15)} ${esc(t('po_b_again'))}</button><button type="button" class="btn" data-x>${esc(t('po_b_close'))}</button></div></div>`);
    ok.querySelector('[data-x]').onclick = () => ok.close();
    ok.querySelector('#dAgain').onclick = () => download(r.snap, opt, name).catch(() => toast(t('po_e_pdf'), 'err'));
  };
  sync();
}

/* ================= teachers, counsellor, admins ================= */
async function loadStaff() {
  let map, keys;
  [QUEUE, LIST, map, keys] = await Promise.all([rpc('portfolio_queue'), rpc('portfolio_students'), photoMap(), fetchAll(() => sb.from('students').select('id, full_name, import_key').eq('status', 'studying').order('id'))]);
  QUEUE = QUEUE || []; LIST = LIST || [];
  FACES = Object.fromEntries((keys.data || []).map(s => [s.id, PFC.photoOf(map, s).small]));
}
function drawStaff() {
  const tabs = [['check', QUEUE.length]].concat(LIST.length ? [['students', 0]] : []);
  let k = location.hash.slice(1); if (!tabs.some(x => x[0] === k)) k = 'check';
  $('view').innerHTML = `<div class="po-top"><h1>${esc(t('po_title'))}</h1><p class="muted">${esc(t('po_sub_staff'))}</p></div>
    <nav class="po-tabs">${tabs.map(([x, n]) => `<a href="#${x}" class="${x === k ? 'on' : ''}"${x === k ? ' aria-current="page"' : ''}>${esc(t('po_tab_' + x))}${n ? ` <b>${n}</b>` : ''}</a>`).join('')}</nav><div id="tab"></div>`;
  k === 'check' ? drawQueue() : drawList();
}
function drawQueue() {
  const by = new Map(); QUEUE.forEach(r => { if (!by.has(r.student_id)) by.set(r.student_id, []); by.get(r.student_id).push(r); });
  const mine = new Set(LIST.map(x => x.student_id));
  $('tab').innerHTML = by.size ? [...by.values()].map(rows => `<section class="card po-sec"><div class="po-sec-h">${face(rows[0].student_id, nameCase(rows[0].full_name))}<h2>${esc(nameCase(rows[0].full_name))} <small>${esc(rows[0].class_name || '')}</small></h2>${mine.has(rows[0].student_id) ? `<a class="po-lnk" href="portfolio.html?id=${rows[0].student_id}">${esc(t('po_open'))} ${icon('arrowRight', 13)}</a>` : ''}</div>
    <ul class="po-list">${rows.map(({ item: x }) => entryHtml({ ...x, status: 'waiting' }, `<button type="button" class="btn sm" data-ok="${x.id}">${icon('check', 14)} ${esc(t('po_c_ok'))}</button><button type="button" class="btn ghost sm" data-ret="${x.id}">${esc(t('po_c_back'))}</button>`)
      .replace(/<span class="po-st po-wait">.*?<\/span>/s, `<span class="po-st po-kind">${icon(PFC.ICON[x.kind], 13)} ${esc(t('po_k_' + x.kind))}</span>${x.proof_file ? '' : `<span class="po-st po-wait">${icon('alert', 13)} ${esc(t('po_c_noproof'))}</span>`}`)).join('')}</ul></section>`).join('')
    : `<div class="card">${emptyState('check', t('po_c_none'))}</div>`;
}
async function review(id, ok, btn, note) {
  if (btn) btn.disabled = true;
  try { await rpc('portfolio_review', { p_id: id, p_ok: ok, p_note: note || null }); toast(t(ok ? 'po_c_done' : 'po_c_returned')); await loadStaff(); drawStaff(); return true; }
  catch (e) { toast(errText(e), 'err'); if (btn) btn.disabled = false; return false; }
}
function returnDlg(id) {
  const x = QUEUE.find(r => r.item.id === id)?.item;
  const d = dlg(`<form class="po-form" novalidate><div class="po-dh"><h2>${esc(t('po_c_back'))}</h2></div><p class="muted">${esc(x?.title || '')}</p><label>${esc(t('po_c_note'))}<textarea name="n" rows="3" maxlength="300"></textarea></label><p class="err" role="alert" hidden></p>
    <div class="dlg-actions"><button type="button" class="btn ghost" data-x>${esc(t('cancel'))}</button><button class="btn" type="submit">${esc(t('po_c_back'))}</button></div></form>`);
  const f = d.querySelector('form'); d.querySelector('[data-x]').onclick = () => d.close(); f.n.focus();
  f.onsubmit = async (e) => {
    e.preventDefault(); const n = f.n.value.trim(), er = d.querySelector('.err');
    if (n.length < 3) { er.textContent = t('po_e_reason'); er.hidden = false; return; }
    if (await review(id, false, f.querySelector('[type=submit]'), n)) d.close();
  };
}
function drawList() {
  const cls = [...new Set(LIST.map(x => x.class_name))];
  $('tab').innerHTML = `<div class="po-flt"><div class="search"><span>${icon('search', 16)}</span><input id="fq" type="search" placeholder="${esc(t('po_search'))}" aria-label="${esc(t('po_search'))}" value="${esc(F_Q)}"></div>
    ${cls.length > 1 ? `<select id="fc" aria-label="${esc(t('po_all_classes'))}"><option value="">${esc(t('po_all_classes'))}</option>${cls.map(c => `<option ${c === F_CLS ? 'selected' : ''}>${esc(c)}</option>`).join('')}</select>` : ''}<button type="button" class="chip${F_NP ? ' on' : ''}" id="fn" aria-pressed="${F_NP}"></button></div><div class="card po-tblc" id="rows"></div>`;
  const key = (s) => s.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/ı/g, 'i');
  const rows = () => {
    const all = LIST.filter(x => (!F_CLS || x.class_name === F_CLS) && key(x.full_name).includes(key(F_Q))), np = all.filter(x => !FACES[x.student_id]), l = F_NP ? np : all;
    $('fn').textContent = `${t('po_nophoto')}: ${np.length}`; $('fn').classList.toggle('on', F_NP); $('fn').setAttribute('aria-pressed', F_NP);
    $('rows').innerHTML = l.length ? `<ul class="po-stu">${l.map(x => `<li><a href="portfolio.html?id=${x.student_id}">${face(x.student_id, nameCase(x.full_name))}<span class="n"><b>${esc(nameCase(x.full_name))}</b><small>${esc(x.class_name)}${x.has_account ? '' : ' · ' + esc(t('po_noacc'))}</small></span>
      <span class="c"><b>${x.entries}</b><small>${esc(t('po_th_entries'))}</small></span><span class="c"><b>${x.confirmed}</b><small>${esc(t('po_n_confirmed'))}</small></span><span class="c"><b>${x.exams}</b><small>${esc(t('po_th_exams'))}</small></span><span class="c"><b>${x.pdfs}</b><small>PDF</small></span></a></li>`).join('')}</ul>` : emptyState('search', t('po_s_none'));
  };
  $('fn').onclick = () => { F_NP = !F_NP; rows(); };
  $('fq').oninput = (e) => { F_Q = e.target.value; rows(); };
  if ($('fc')) $('fc').onchange = (e) => { F_CLS = e.target.value; rows(); };
  rows();
}
