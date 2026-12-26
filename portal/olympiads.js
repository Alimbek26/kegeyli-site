/* ===== Olympiad results (olympiads.html, sql/206), administrators and teachers =====
   A teacher adds a result with its documents and it waits (r.waiting); an administrator accepts it by saving and decides what the website shows (OL.adm).
   The list behind achievements/olympiads/ on the website: add, change, delete, attach diplomas. The page reads the results only through ol_home().
   Files: R2, purpose "olympiad". The original is private. A picture for the website is a second, public file that this page draws itself
   with the covered places filled in (bake), so a code or number under a cover is not in it. pics() keeps the public copies in step with the choices.
   Words and rules without a page: olympiads-core.js (OLC). Labels olympiads-i18n.js (ol_), styles olympiads.css (ol-). */
const $ = (id) => document.getElementById(id);
const LI = Math.max(0, OLC.LANGS.indexOf(LANG)), PDFJS = 'https://cdn.jsdelivr.net/npm/pdfjs-dist@4.10.38/build/', JSQR = 'https://cdn.jsdelivr.net/npm/jsqr@1.4.0/dist/jsQR.js', MAX = 20 * 1048576;
const OL = { rows: [], q: '', f: 'all', st: null, te: [], e: null, busy: false, adm: false };
const fill = (s, v) => Object.entries(v).reduce((a, [k, x]) => a.split('{' + k + '}').join(x), s), T = (k, v) => fill(t(k), v || {});
const why = (e) => { const m = String(e?.message || e), k = /ol: (\w+)/.exec(m)?.[1]; return /ol_home|PGRST202|schema cache/.test(m + (e?.code || '')) ? t('ol_off') : k && TR['ol_e_' + k] ? T('ol_e_' + k, { n: '' }).replace(/^: /, '') : niceError(e); };
const rpc = async (n, a) => { const { data, error } = await sb.rpc(n, a); if (error) throw error; return data; };

(async () => {
  const me = await getMe();
  if (!me) return location.replace('index.html?next=' + encodeURIComponent(location.pathname + location.hash));
  OL.adm = me.profile.role === 'admin';
  if (!isStaff(me.profile) || !requireFeature('olympiads')) return location.replace('dashboard.html');
  fillUser(me.profile, me.user); $('nav').innerHTML = navHtml('ol_title', me.profile);
  addEventListener('beforeunload', (e) => { if (OL.busy || OL.e?.dirty) e.preventDefault(); });
  if (location.hash === '#wait') OL.f = 'wait';
  await start(); if (location.hash === '#new' && OL.st) openForm();
})();
async function start() {
  try { await load(); await lists(); shell(); } catch (e) { $('view').innerHTML = `<div class="card">${emptyState('alert', why(e))}<p class="ol-center"><button type="button" class="btn ghost" id="again">${esc(t('ol_again'))}</button></p></div>`; $('again').onclick = start; }
}
async function load() { OL.rows = (await rpc('ol_home')) || []; }
// the school list for choosing students (studying and graduates) and the teachers
async function lists() {
  const [st, cl, te] = await Promise.all([fetchAll(() => sb.from('students').select('id, full_name, status, current_class_id, left_reason').order('full_name')), sb.from('classes').select('id, grade, letter, year_id'), sb.from('teachers').select('slug, full_name, name_cyr').order('full_name')]);
  if (cl.error || te.error) throw cl.error || te.error;
  const C = Object.fromEntries(cl.data.map(c => [c.id, c])), now = OLC.yearOf(localDay());
  OL.st = (Array.isArray(st) ? st : st.data || []).filter(s => s.status === 'studying' || s.status === 'graduated').map(s => {
    const c = C[s.current_class_id], base = s.status === 'studying' ? c && { grade: c.grade, letter: c.letter, year: now } : OLC.lastClass(s.left_reason);
    return { id: s.id, full: s.full_name, k: OLC.key(s.full_name), base, grad: s.status === 'graduated' };
  });
  OL.te = te.data;
}

/* ---------- the list ---------- */
const live = () => OL.rows.filter(r => !r.deleted_at), FIL = ['all', 'wait', 'doc', 'name', 'site', 'del'];
const inF = (r, f) => (f === 'del' ? !!r.deleted_at : !r.deleted_at && (f === 'all' || (f === 'wait' ? r.waiting : f === 'site' ? !r.waiting && !r.published : OLC.lacks(r)[f])));
function shell() {
  $('view').innerHTML = `<div class="ol-top"><div><h1>${esc(t('ol_title'))}</h1><p>${esc(t(OL.adm ? 'ol_sub' : 'ol_sub_t'))} <a href="/${LANG === 'kaa' ? '' : LANG + '/'}achievements/olympiads/" target="_blank" rel="noopener">${esc(t('ol_page'))}</a></p></div>
      <button type="button" class="btn" id="olAdd">${icon('plus', 18)} ${esc(t('ol_add'))}</button></div>
    <div class="ol-tools"><div class="ol-fil" id="olF" role="group"></div><input type="search" id="olQ" placeholder="${esc(t('ol_find'))}" aria-label="${esc(t('ol_find'))}" value="${esc(OL.q)}"></div><div id="olL"></div>`;
  $('olAdd').onclick = () => openForm(); $('olQ').oninput = (e) => { OL.q = e.target.value; draw(); };
  $('olF').onclick = (e) => { const b = e.target.closest('[data-f]'); if (b) { OL.f = b.dataset.f; draw(); $('olF').querySelector('.on')?.focus(); } };
  $('olL').onclick = (e) => { const b = e.target.closest('[data-id]'), r = b && OL.rows.find(x => x.id === +b.dataset.id); if (r) b.dataset.back !== undefined ? restore(r, b) : openForm(r); };
  draw();
}
function draw() {
  if (OL.f !== 'all' && !OL.rows.some(r => inF(r, OL.f))) OL.f = 'all';
  $('olF').innerHTML = FIL.map(f => [f, OL.rows.filter(r => inF(r, f)).length]).filter(([f, n]) => f === 'all' || n).map(([f, n]) => `<button type="button" data-f="${f}" aria-pressed="${f === OL.f}" class="${f === OL.f ? 'on' : ''}">${esc(t('ol_f_' + f))} <b>${n}</b></button>`).join('');
  const q = OLC.key(OL.q).split(' ').filter(Boolean), text = (r) => OLC.key([...Object.values(r.name), ...r.people.flatMap(p => [p.name, p.ru]), ...(OLC.SUBJ[r.subject] || []), ...OLC.STAGE[r.stage], ...OLC.AWARD[r.award], r.year].join(' '));
  const l = OL.rows.filter(r => inF(r, OL.f) && q.every(w => text(r).includes(w))), ys = [...new Set(l.map(r => r.year || ''))].sort().reverse();
  const day = (r) => r.held_on || '';
  $('olL').innerHTML = ys.map(y => `<section class="ol-yr"><h2>${esc(y || OLC.W.noyear[LI])}</h2><ol>${l.filter(r => (r.year || '') === y).sort((a, b) => day(b).localeCompare(day(a)) || a.id - b.id).map(row).join('')}</ol></section>`).join('')
    || `<div class="card">${OL.rows.length ? emptyState('search', t('ol_nofind')) : emptyState('award', t('ol_none'), { hint: t('ol_none_h') })}</div>`;
}
function row(r) {
  const x = OLC.lacks(r), on = r.published && r.show_names && r.files.some(f => f.public_id), m = [r.waiting ? ['warn', 'ol_m_wait'] : x.site && ['warn', 'ol_m_site'], !x.name && !r.show_names && ['', 'ol_m_names'], x.doc ? ['warn', 'ol_m_doc'] : ['', 'ol_m_docs'], on && ['', 'ol_m_pic']].filter(Boolean);
  const inner = `<span class="ol-aw${OLC.TOP.includes(r.award) ? ' top' : ''}">${esc(OLC.AWARD[r.award][LI])}</span><span class="ol-tx"><b>${esc(OLC.word(r.name, LI))}</b>${r.people.length ? `<span>${esc(OLC.people(r.people, LI))}</span>` : ''}<small>${esc([OLC.STAGE[r.stage][LI], OLC.SUBJ[r.subject]?.[LI], OLC.points(r.score, LI)].filter(Boolean).join(' · '))}</small></span>
    <span class="ol-mk">${r.deleted_at ? '' : m.map(([c, k]) => `<i class="${c}">${esc(T(k, { n: r.files.length }))}</i>`).join('')}</span>`;
  if (!OL.adm && !r.waiting) return `<li><div class="ol-row shut">${inner}</div></li>`;
  return r.deleted_at ? `<li><div class="ol-row">${inner}<button type="button" class="btn ghost sm" data-id="${r.id}" data-back>${esc(t('ol_back'))}</button></div></li>` : `<li><button type="button" class="ol-row" data-id="${r.id}">${inner}${icon('chevRight', 18)}</button></li>`;
}
async function restore(r, b) {
  b.disabled = OL.busy = true;
  try { await rpc('ol_delete', { p_id: r.id, p_back: true }); await pics(r, r.files.map(item)).catch(() => toast(t('ol_e_docs'), 'err')); await load(); toast(t('ol_backed')); } catch (e) { toast(why(e), 'err'); }
  OL.busy = false; draw();
}

/* ---------- the form ---------- */
const item = (f) => ({ ...f, boxes: f.boxes || [], turn: f.turn || 0 });
function openForm(r) {
  const E = OL.e = r ? { ...structuredClone({ ...r, files: [] }), seen: r.updated_at, files: r.files.map(item) }
    : { id: null, year: OLC.yearOf(localDay()), held_on: null, stage: '', award: '', subject: '', name: {}, score: '', extra: {}, people: [], teacher_slug: null, teacher_other: null, news: null, show_names: true, published: true, files: [] };
  const sent = r?.waiting && OL.adm; if (sent) E.published = true;
  E.drop = []; E.dirty = false; E.pl = LI;
  const d = document.createElement('dialog'); d.className = 'ol-dlg'; d.id = 'olDlg'; d.setAttribute('aria-labelledby', 'olH');
  const lab = (k, f, id, more = '') => `<div class="ol-f" data-f="${f}"><label for="${id}">${esc(t(k))}</label>${more}</div>`, opt = (v, x, on) => `<option value="${esc(v)}"${on ? ' selected' : ''}>${esc(x)}</option>`;
  const langs = (f, max) => OLC.LANGS.slice(1).map(l => `<label class="ol-lg"><span>${esc(t('ol_' + l))}</span><input data-w="${f}.${l}" lang="${l}" maxlength="${max}" value="${esc(E[f][l] || '')}"></label>`).join('');
  const more = (f, max) => `<details class="ol-more" data-more="${f}"><summary></summary><p>${esc(t('ol_more_h'))}</p>${langs(f, max)}</details>`;
  const rad = (n, k, x, on) => `<label><input type="radio" name="${n}" value="${k}"${on ? ' checked' : ''}><span>${esc(x)}</span></label>`;
  const ys = OLC.years(localDay()); if (E.year && !ys.includes(E.year)) ys.push(E.year);
  d.innerHTML = `<header class="ol-h"><h2 id="olH">${esc(t(sent ? 'ol_check' : r ? 'ol_edit' : 'ol_add'))}</h2><button type="button" class="iconbtn" id="olX" aria-label="${esc(t('ol_close'))}">${icon('x', 18)}</button></header>
  <div class="ol-b"><form id="olForm" novalidate autocomplete="off">
    <fieldset class="ol-f" data-f="award"><legend>${esc(t('ol_award'))}</legend>${[['gold', 'silver', 'bronze'], ['p1', 'p2', 'p3'], ['prize', 'final', 'semi']].map(g => `<div class="ol-ch">${g.map(k => rad('award', k, OLC.AWARD[k][LI], k === E.award)).join('')}</div>`).join('')}</fieldset>
    ${lab('ol_name', 'name', 'olN', `<input id="olN" data-w="name.kaa" lang="kaa" maxlength="160" list="olNs" placeholder="${esc(t('ol_kaa'))}" value="${esc(E.name.kaa || '')}"><datalist id="olNs">${[...new Set(live().map(x => x.name.kaa))].map(n => `<option value="${esc(n)}">`).join('')}</datalist>${r ? '' : `<small class="ol-hint">${esc(t('ol_name_h'))}</small>`}${more('name', 160)}`)}
    <fieldset class="ol-f" data-f="stage"><legend>${esc(t('ol_stage'))}</legend><div class="ol-ch wrap">${Object.keys(OLC.STAGE).map(k => rad('stage', k, OLC.STAGE[k][LI], k === E.stage)).join('')}</div></fieldset>
    <div class="ol-3">${lab('ol_subject', 'subject', 'olS', `<select id="olS">${opt('', t('ol_nosubj'), !E.subject)}${Object.keys(OLC.SUBJ).map(k => opt(k, OLC.SUBJ[k][LI], k === E.subject)).join('')}</select>`)}
      ${lab('ol_date', 'held_on', 'olD', `<input type="date" id="olD" min="2010-01-01" max="${localDay()}" value="${esc(E.held_on || '')}">`)}
      ${lab('ol_year', 'year', 'olY', `<select id="olY">${opt('', t('ol_year_un'), !E.year)}${ys.map(y => opt(y, y, y === E.year)).join('')}</select>`)}</div>
    <div class="ol-f" data-f="people"><label for="olP">${esc(t('ol_people'))}</label><div class="ol-find"><input type="text" id="olP" role="combobox" aria-expanded="false" aria-controls="olPs" aria-autocomplete="list" placeholder="${esc(t('ol_people_f'))}"><ul id="olPs" role="listbox" hidden></ul></div><ol class="ol-ppl" id="olPl"></ol></div>
    <div class="ol-2">${lab('ol_teacher', 'teacher', 'olT', `<select id="olT">${opt('', t('ol_t_no'), !E.teacher_slug && !E.teacher_other)}${OL.te.map(x => opt(x.slug, x.full_name, x.slug === E.teacher_slug)).join('')}${opt('*', t('ol_t_other'), E.teacher_other)}</select><input id="olTo" maxlength="80" aria-label="${esc(t('ol_t_name'))}" placeholder="${esc(t('ol_t_name'))}" value="${esc(E.teacher_other || '')}"${E.teacher_other ? '' : ' hidden'}>`)}
      ${lab('ol_score', 'score', 'olSc', `<input id="olSc" inputmode="decimal" maxlength="7" value="${esc(LI === 1 ? E.score || '' : String(E.score || '').replace('.', ','))}">`)}</div>
    ${lab('ol_extra', 'extra', 'olE', `<input id="olE" data-w="extra.kaa" lang="kaa" maxlength="240" placeholder="${esc(t('ol_extra_p'))}" value="${esc(E.extra.kaa || '')}">${more('extra', 240)}`)}
    ${lab('ol_news', 'news', 'olW', `<input id="olW" inputmode="url" maxlength="240" placeholder="https://kegeyliqm.uz/news/…" value="${esc(E.news ? `https://kegeyliqm.uz/news/${E.news}/` : '')}"><small class="ol-hint">${esc(t('ol_news_h'))}</small>`)}
    <div class="ol-f" data-f="files"><h3>${esc(t('ol_docs'))}</h3><label class="ol-drop" id="olDr"><input type="file" id="olFi" multiple accept=".pdf,.jpg,.jpeg,.png,.webp,application/pdf,image/*">${icon('upload', 20)}<span><b>${esc(t('ol_drop'))}</b><small>${esc(t('ol_drop_s'))}</small></span></label><ul class="ol-docs" id="olDs"></ul><small class="ol-hint">${esc(t(OL.adm ? 'ol_docs_h' : 'ol_docs_t'))}</small></div>
    <fieldset class="ol-f ol-sw"><legend>${esc(t('ol_site'))}</legend>${OL.adm ? `<label><input type="checkbox" role="switch" id="olPu"${E.published ? ' checked' : ''}><span>${esc(t('ol_pub'))}</span></label>` : ''}<label><input type="checkbox" role="switch" id="olSh"${E.show_names ? ' checked' : ''}><span>${esc(t('ol_names'))}<small>${esc(t('ol_names_h'))}</small></span></label></fieldset>
  </form><aside class="ol-side"><div>${sent ? `<p class="ol-sent">${esc(T('ol_sent', { n: r.sent_by || '' }))}</p>` : ''}<div class="ol-side-h"><h3>${esc(t('ol_prev'))}</h3><div class="ol-lt" id="olLt" role="group">${OLC.LANGS.map((l, i) => `<button type="button" data-i="${i}" aria-label="${esc(LANG_NAMES[l])}">${LANG_SHORT[l]}</button>`).join('')}</div></div><div id="olPv"></div><p class="ol-warn" id="olTw" hidden>${esc(t('ol_twin'))}</p>${r?.by && !sent ? `<p class="ol-byl">${esc(T('ol_by', { n: r.by, d: fmtDateTime(r.updated_at) }))}</p>` : ''}</div></aside></div>
  <footer class="ol-ft">${r ? `<button type="button" class="btn danger" id="olDel">${icon('trash', 17)} <span>${esc(t('ol_del'))}</span></button>` : ''}<p class="ol-say" id="olSay" role="status"></p><button type="button" class="btn" id="olOk">${esc(t(sent ? 'ol_accept' : OL.adm ? 'ol_save' : 'ol_send'))}</button></footer>`;
  document.body.append(d); wire(d); people(); docs(); moreN(); preview(); d.showModal(); (r ? $('olX') : d.querySelector('[name=award]')).focus();
}
const touch = () => { OL.e.dirty = true; say(''); preview(); };
const say = (m, bad) => { const s = $('olSay'); if (s) { s.textContent = m; s.classList.toggle('bad', !!bad); } };
function moreN() { document.querySelectorAll('[data-more]').forEach(x => { const f = x.dataset.more; x.querySelector('summary').textContent = T('ol_more', { n: OLC.LANGS.slice(1).filter(l => (OL.e[f][l] || '').trim()).length }); }); }
function wire(d) {
  const E = OL.e, F = $('olForm');
  F.onsubmit = (e) => e.preventDefault();
  F.addEventListener('input', (e) => {
    const x = e.target, w = x.dataset.w; x.closest('.ol-f')?.classList.remove('bad');
    if (w) { const [f, l] = w.split('.'); E[f][l] = x.value; if (w === 'name.kaa') known(x.value); moreN(); touch(); }
    else if (x.name === 'award' || x.name === 'stage') { E[x.name] = x.value; touch(); }
    else if (x.id === 'olS') { E.subject = x.value || null; touch(); }
    else if (x.id === 'olD') { E.held_on = x.value || null; if (x.value) { const y = OLC.yearOf(x.value), s = $('olY'); if (![...s.options].some(o => o.value === y)) s.add(new Option(y, y)); s.value = y; E.year = y; reclass(); } $('olY').disabled = !!x.value; touch(); }
    else if (x.id === 'olY') { E.year = x.value || null; reclass(); touch(); }
    else if (x.id === 'olT') { $('olTo').hidden = x.value !== '*'; E.teacher_slug = x.value && x.value !== '*' ? x.value : null; E.teacher_other = x.value === '*' ? $('olTo').value : null; if (x.value === '*') $('olTo').focus(); touch(); }
    else if (x.id === 'olTo') { E.teacher_other = x.value; touch(); }
    else if (x.id === 'olSc') { E.score = x.value; touch(); }
    else if (x.id === 'olW') { E.news = x.value.trim() || null; touch(); }
    else if (x.id === 'olPu') { E.published = x.checked; touch(); } else if (x.id === 'olSh') { E.show_names = x.checked; touch(); }
    else if (x.dataset.p) { const [i, k] = x.dataset.p.split('.'), p = E.people[i]; p[k] = k === 'grade' ? +x.value || null : x.value; if (k === 'grade' || k === 'letter') p.base = null; if (k === 'name' && p.auto) { p.ru = OLC.toRu(x.value); F.querySelector(`[data-p="${i}.ru"]`).value = p.ru; } if (k === 'ru') p.auto = false; touch(); }
  });
  $('olY').disabled = !!E.held_on;
  F.addEventListener('keydown', (e) => { if (e.key === 'Enter' && e.target.tagName === 'INPUT' && e.target.id !== 'olP') e.preventDefault(); });
  finder();
  $('olPl').onclick = (e) => { const b = e.target.closest('[data-rm]'); if (b) { E.people.splice(+b.dataset.rm, 1); people(); touch(); $('olP').focus(); } };
  $('olFi').onchange = (e) => { take([...e.target.files]); e.target.value = ''; };
  const dr = $('olDr'); ['dragover', 'dragenter'].forEach(n => dr.addEventListener(n, (e) => { e.preventDefault(); dr.classList.add('on'); })); ['dragleave', 'drop'].forEach(n => dr.addEventListener(n, (e) => { e.preventDefault(); dr.classList.remove('on'); })); dr.addEventListener('drop', (e) => take([...e.dataTransfer.files]));
  $('olDs').onclick = (e) => { const b = e.target.closest('[data-do]'); if (b) doc(b.dataset.do, E.files.find(f => String(f.id || f.tmp) === b.closest('li').dataset.k), b); };
  $('olLt').onclick = (e) => { const b = e.target.closest('[data-i]'); if (b) { E.pl = +b.dataset.i; preview(); } };
  $('olX').onclick = () => leave(d); d.addEventListener('cancel', (e) => { if (e.target !== d) return; e.preventDefault(); leave(d); });
  if ($('olDel')) $('olDel').onclick = () => remove(d); $('olOk').onclick = () => save(d);
}
async function leave(d) { if (OL.busy || (OL.e.dirty && !(await ask(t('ol_leave'), { danger: true, ok: t('ol_close') })))) return; shut(d); }
function shut(d) { const id = OL.e.id; OL.e = null; d.close(); d.remove(); if (location.hash) history.replaceState(null, '', location.pathname); draw(); ($('olL').querySelector(`[data-id="${id}"]`) || $('olAdd')).focus(); }
// an olympiad that is in the list already: its name in the other languages (only empty fields), stage and subject for a new result
function known(v) {
  const E = OL.e, o = live().filter(x => x.id !== E.id && x.name.kaa === v).pop(); if (!o) return;
  OLC.LANGS.slice(1).forEach(l => { if (!(E.name[l] || '').trim() && o.name[l]) { E.name[l] = o.name[l]; document.querySelector(`[data-w="name.${l}"]`).value = o.name[l]; } });
  if (!E.id && !E.stage) { E.stage = o.stage; document.querySelector(`[name=stage][value=${o.stage}]`).checked = true; }
  if (!E.id && !E.subject && o.subject) { E.subject = o.subject; $('olS').value = o.subject; }
}

/* ---------- students ---------- */
function reclass() { const E = OL.e; let ch = false; E.people.forEach(p => { if (!p.base) return; const c = OLC.classIn(p.base, E.year); p.grade = c?.grade || null; p.letter = c?.letter || ''; ch = true; }); if (ch) people(); }
function finder() {
  const E = OL.e, q = $('olP'), ul = $('olPs'); let l = [], at = 0;
  const show = () => {
    const w = OLC.key(q.value).split(' ').filter(Boolean);
    l = w.length ? OL.st.filter(s => !E.people.some(p => p.student === s.id) && w.every(x => s.k.includes(x))).slice(0, 6).map(s => ({ s })) : []; if (q.value.trim().length > 2) l.push({ hand: q.value.trim().replace(/\s+/g, ' ') }); at = Math.min(at, Math.max(0, l.length - 1));
    ul.hidden = !l.length; q.setAttribute('aria-expanded', String(!!l.length)); l.length ? q.setAttribute('aria-activedescendant', 'olO' + at) : q.removeAttribute('aria-activedescendant');
    ul.innerHTML = l.map((x, i) => `<li role="option" id="olO${i}" data-i="${i}" aria-selected="${i === at}">${x.s ? `<b>${esc(x.s.full)}</b><small>${esc(x.s.grad ? [t('ol_grad'), x.s.base?.year.slice(5)].filter(Boolean).join(' ') : x.s.base ? `${x.s.base.grade}-${x.s.base.letter}` : '')}</small>` : `<span>${esc(T('ol_hand', { n: x.hand }))}</span>`}</li>`).join('');
  };
  const take1 = (x) => {
    if (!x) return; const c = x.s && OLC.classIn(x.s.base, E.year), name = x.s ? OLC.nameOf(x.s.full) : x.hand;
    E.people.push({ student: x.s?.id || null, name, ru: OLC.toRu(name), auto: true, grade: c?.grade || null, letter: c?.letter || '', base: x.s?.base || null });
    q.value = ''; at = 0; show(); people(); touch(); q.closest('.ol-f').classList.remove('bad'); q.focus();
  };
  q.oninput = (e) => { e.stopPropagation(); at = 0; show(); }; q.onblur = () => setTimeout(() => { ul.hidden = true; q.setAttribute('aria-expanded', 'false'); }, 150); q.onfocus = show;
  q.onkeydown = (e) => { if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); if (l.length) { at = (at + (e.key === 'ArrowDown' ? 1 : -1) + l.length) % l.length; show(); } } else if (e.key === 'Enter') { e.preventDefault(); take1(l[at]); } else if (e.key === 'Escape' && !ul.hidden) { e.preventDefault(); e.stopPropagation(); ul.hidden = true; } };
  ul.onmousedown = (e) => e.preventDefault(); ul.onclick = (e) => { const o = e.target.closest('[data-i]'); if (o) take1(l[+o.dataset.i]); };
}
function people() {
  const E = OL.e, inp = (i, k, v, lab, o = '') => `<label><span>${esc(t(lab))}</span><input data-p="${i}.${k}" value="${esc(v ?? '')}" ${o}></label>`;
  $('olPl').innerHTML = E.people.map((p, i) => `<li>${inp(i, 'name', p.name, 'ol_p_name', 'maxlength="80"')}${inp(i, 'grade', p.grade, 'ol_grade', 'inputmode="numeric" maxlength="2"')}${inp(i, 'letter', p.letter, 'ol_letter', 'maxlength="2"')}${inp(i, 'ru', p.ru, 'ol_p_ru', 'lang="ru" maxlength="80"')}<button type="button" class="iconbtn" data-rm="${i}" aria-label="${esc(t('ol_remove') + ': ' + p.name)}">${icon('x', 16)}</button></li>`).join('') + (E.people.some(p => p.auto) ? `<li class="ol-hint">${esc(t('ol_p_ru_h'))}</li>` : '');
}

/* ---------- what the website will say ---------- */
function preview() {
  const E = OL.e, i = E.pl; $('olLt').querySelectorAll('button').forEach((b, k) => b.setAttribute('aria-pressed', String(k === i)));
  const te = E.teacher_slug ? OL.te.find(x => x.slug === E.teacher_slug) : null, tn = te ? OLC.nameOf((i === 3 && OLC.ruOf(te.name_cyr)) || te.full_name) : (E.teacher_other || '').trim();
  const who = E.show_names ? OLC.who(E, tn, i) : '', ex = OLC.note(E, i);
  const pic = E.show_names ? E.files.filter(f => f.on_site) : [], n = OLC.word(E.name, i);
  $('olPv').innerHTML = E.published || !OL.adm ? `<div class="ol-pv" lang="${OLC.LANGS[i]}"><h4>${esc(E.year || OLC.W.noyear[i])}</h4><div><b class="${OLC.TOP.includes(E.award) ? 'top' : ''}">${esc(OLC.AWARD[E.award]?.[i] || '…')}</b><h5${n ? '' : ' class="no"'}>${esc(n || t('ol_prev_e'))}</h5>${who ? `<p>${esc(who)}</p>` : ''}${ex ? `<p class="s">${esc(ex)}</p>` : ''}<p class="s">${esc([OLC.STAGE[E.stage]?.[i], OLC.SUBJ[E.subject]?.[i]].filter(Boolean).join(' · '))}</p>${pic.length ? `<div class="ol-pv-p">${pic.map(f => `<canvas data-pv="${esc(f.id || f.tmp)}" width="4" height="3"></canvas>`).join('')}</div>` : ''}${OLC.newsOf(E.news) && E.show_names ? `<p class="go">${esc(OLC.W.news[i])} →</p>` : ''}</div></div>` : `<p class="ol-pv off">${esc(t('ol_prev_off'))}</p>`;
  pic.forEach(f => paint(f, document.querySelector(`[data-pv="${f.id || f.tmp}"]`), 560));
  $('olTw').hidden = !(E.name.kaa && E.stage && E.award && OLC.twin(E, OL.rows));
}

/* ---------- documents ---------- */
let TMP = 0;
function take(fs) {
  const E = OL.e, bad = [];
  for (const f of fs) { if (!(/^(application\/pdf|image\/(jpeg|png|webp))$/.test(f.type) && f.size <= MAX && f.size)) { bad.push(f.name); continue; } E.files.push({ tmp: 'n' + (++TMP), id: null, name: f.name, mime: f.type, size: f.size, blob: f, on_site: false, boxes: [], turn: 0, public_id: null }); }
  docs(); touch(); if (bad.length) say(T('ol_e_file', { n: bad.join(', ') }), true);
}
function docs() {
  const E = OL.e, bt = (k, l, ic, c = 'ghost') => `<button type="button" class="btn sm ${c}" data-do="${k}">${icon(ic, 15)} ${esc(t(l))}</button>`;
  $('olDs').innerHTML = E.files.map(f => `<li data-k="${esc(f.id || f.tmp)}"><canvas width="4" height="3" aria-hidden="true"></canvas><div><b>${esc(f.name)}</b><small class="${f.on_site ? 'on' : ''}">${esc(t(f.on_site ? 'ol_d_on' : f.id ? 'ol_d_private' : 'ol_d_new'))}</small><div>${!OL.adm ? '' : f.on_site ? bt('cover', 'ol_d_cover', 'edit') + bt('off', 'ol_d_off', 'eyeOff') : bt('cover', 'ol_d_show', 'globe')}${bt('open', 'ol_d_open', 'eye')}${bt('rm', 'ol_remove', 'trash')}</div></div></li>`).join('');
  E.files.forEach(f => paint(f, $('olDs').querySelector(`[data-k="${f.id || f.tmp}"] canvas`), 260));
}
async function doc(what, f, b) {
  const E = OL.e; if (!f) return;
  if (what === 'open') { const w = window.open('', '_blank'); const u = f.blob ? URL.createObjectURL(f.blob) : await signedUrl('r2:' + f.file_id); if (u && w) w.location.href = u; else w?.close(); return; }
  if (what === 'rm') { E.files.splice(E.files.indexOf(f), 1); if (f.id) E.drop.push(f); }
  if (what === 'off') { f.on_site = false; f.ch = true; }
  if (what === 'cover') { b.disabled = true; const x = await cover(f); b.disabled = false; if (!x) return; Object.assign(f, x, { on_site: true, ch: true, bake: true }); }
  docs(); touch();
}
// the file as an upright picture without the turn (first page of a PDF), at most 2000 px; kept while the form is open
function src(f) {
  return f._src ||= (async () => {
    const blob = f.blob || await (async () => { const r = await fetch((await filesApi({ action: 'sign-download', id: f.file_id })).url); if (!r.ok) throw new Error('HTTP ' + r.status); return r.blob(); })();
    const c = document.createElement('canvas'), g = c.getContext('2d');
    if (/pdf/.test(f.mime || blob.type)) {
      const lib = await import(PDFJS + 'pdf.min.mjs'); lib.GlobalWorkerOptions.workerSrc = PDFJS + 'pdf.worker.min.mjs';
      const page = await (await lib.getDocument({ data: new Uint8Array(await blob.arrayBuffer()), isEvalSupported: false }).promise).getPage(1), v = page.getViewport({ scale: 1 }), v2 = page.getViewport({ scale: 2000 / Math.max(v.width, v.height) });
      c.width = Math.round(v2.width); c.height = Math.round(v2.height); await page.render({ canvasContext: g, viewport: v2 }).promise;
    } else {
      const im = await createImageBitmap(blob, { imageOrientation: 'from-image' }), k = Math.min(1, 2000 / Math.max(im.width, im.height));
      c.width = Math.round(im.width * k); c.height = Math.round(im.height * k); g.fillStyle = '#fff'; g.fillRect(0, 0, c.width, c.height); g.drawImage(im, 0, 0, c.width, c.height); im.close();
    }
    return c;
  })().catch(e => { f._src = null; throw e; });
}
const COVER = '#c9d3d7';
// the picture turned, and with its covers when asked; side = the longer side in pixels
async function draws(f, c, side, covers = true, turn = f.turn, boxes = f.boxes) {
  const s = await src(f), odd = turn % 2, k = Math.min(1, side / Math.max(s.width, s.height)), w = Math.round(s.width * k), h = Math.round(s.height * k), g = c.getContext('2d');
  c.width = odd ? h : w; c.height = odd ? w : h; g.save(); g.translate(c.width / 2, c.height / 2); g.rotate(turn * Math.PI / 2); g.drawImage(s, -w / 2, -h / 2, w, h); g.restore();
  if (covers) { g.fillStyle = COVER; boxes.forEach(([x, y, bw, bh]) => g.fillRect(Math.floor(x * c.width) - 1, Math.floor(y * c.height) - 1, Math.ceil(bw * c.width) + 2, Math.ceil(bh * c.height) + 2)); }
  return c;
}
function paint(f, c, side) { if (c) draws(f, c, side, f.on_site).catch(() => { c.classList.add('no'); }); }
async function bake(f) {
  const c = await draws(f, document.createElement('canvas'), 1600), b = await new Promise(ok => c.toBlob(ok, 'image/jpeg', .85)); if (!b) throw new Error(t('ol_e_open'));
  return new File([b], 'diplom.jpg', { type: 'image/jpeg' });   // no name of a person: the address of a public file shows it
}

/* ---------- covering codes and numbers ---------- */
async function qr(c) {   // place of a QR code: [x, y, w, h] with a small margin, or null
  try {
    if (!window.jsQR) await new Promise((ok, no) => { const s = document.createElement('script'); s.src = JSQR; s.onload = ok; s.onerror = no; document.head.append(s); });
    const g = c.getContext('2d', { willReadFrequently: true }), r = window.jsQR(g.getImageData(0, 0, c.width, c.height).data, c.width, c.height); if (!r) return null;
    const p = Object.values(r.location).filter(o => o && 'x' in o), xs = p.map(o => o.x), ys = p.map(o => o.y), m = (Math.max(...xs) - Math.min(...xs)) * .08, x = Math.max(0, Math.min(...xs) - m), y = Math.max(0, Math.min(...ys) - m);
    return [x / c.width, y / c.height, (Math.min(c.width, Math.max(...xs) + m) - x) / c.width, (Math.min(c.height, Math.max(...ys) + m) - y) / c.height];
  } catch { return null; }
}
async function cover(f) {
  try { await src(f); } catch { say(t('ol_e_open'), true); return null; }
  let boxes = structuredClone(f.boxes), turn = f.turn, found = false;
  const d = document.createElement('dialog'); d.className = 'ol-cov'; d.setAttribute('aria-labelledby', 'olCh');
  d.innerHTML = `<header class="ol-h"><div><h2 id="olCh">${esc(t('ol_c_h'))}</h2><p>${esc(t('ol_c_p'))}</p></div><button type="button" class="iconbtn" data-a="x" aria-label="${esc(t('ol_close'))}">${icon('x', 18)}</button></header>
    <div class="ol-cv"><div class="ol-cv-in"><canvas></canvas><div class="ol-bx"></div></div></div>
    <footer class="ol-ft"><button type="button" class="btn ghost" data-a="add">${icon('plus', 16)} ${esc(t('ol_c_add'))}</button><button type="button" class="btn ghost" data-a="turn">${icon('reply', 16)} ${esc(t('ol_c_turn'))}</button><p class="ol-say" role="status"></p><button type="button" class="btn" data-a="ok">${esc(t('ol_c_ok'))}</button></footer>`;
  document.body.append(d); const c = d.querySelector('canvas'), bx = d.querySelector('.ol-bx'), msg = d.querySelector('.ol-say');
  const show = (sel) => {
    bx.innerHTML = boxes.map(([x, y, w, h], i) => `<div class="ol-b1" tabindex="0" role="button" aria-label="${esc(t('ol_c_box'))}" data-i="${i}" style="left:${x * 100}%;top:${y * 100}%;width:${w * 100}%;height:${h * 100}%"><button type="button" tabindex="-1" data-rm="${i}" aria-label="${esc(t('ol_remove'))}">${icon('x', 14)}</button></div>`).join('');
    msg.textContent = boxes.length ? (found ? t('ol_c_qr') + ' ' : '') + T('ol_c_n', { n: boxes.length }) : t('ol_c_none'); if (sel !== undefined) bx.querySelector(`[data-i="${sel}"]`)?.focus();
  };
  const picture = () => draws(f, c, 1600, false, turn);
  await picture(); d.showModal();
  if (!f.on_site && !boxes.length) { const b = await qr(c); if (b) { boxes.push(b); found = true; } }
  show();
  const lim = (v, a, b) => Math.max(a, Math.min(b, v)), at = (e) => { const r = bx.getBoundingClientRect(); return [lim((e.clientX - r.left) / r.width, 0, 1), lim((e.clientY - r.top) / r.height, 0, 1)]; };
  let dr = null;
  bx.onpointerdown = (e) => { if (e.target.closest('[data-rm]') || e.button) return; e.preventDefault(); bx.setPointerCapture(e.pointerId); const p = at(e), o = e.target.closest('.ol-b1'); if (o) { const i = +o.dataset.i; dr = { i, p, b: [...boxes[i]] }; } else { boxes.push([...p, 0, 0]); dr = { i: boxes.length - 1, p, fresh: true }; } };
  bx.onpointermove = (e) => { if (!dr) return; const [x, y] = at(e), [a, b] = dr.p; boxes[dr.i] = dr.fresh ? [Math.min(a, x), Math.min(b, y), Math.abs(x - a), Math.abs(y - b)] : [lim(dr.b[0] + x - a, 0, 1 - dr.b[2]), lim(dr.b[1] + y - b, 0, 1 - dr.b[3]), dr.b[2], dr.b[3]]; show(); };
  bx.onpointerup = bx.onpointercancel = () => { if (!dr) return; const i = dr.i; if (dr.fresh && (boxes[i][2] < .012 || boxes[i][3] < .012)) { boxes.splice(i, 1); show(); } else show(i); dr = null; };
  bx.onclick = (e) => { const b = e.target.closest('[data-rm]'); if (b) { boxes.splice(+b.dataset.rm, 1); show(); } };
  bx.onkeydown = (e) => { const o = e.target.closest('.ol-b1'); if (!o) return; const i = +o.dataset.i, b = boxes[i], m = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[e.key];
    if (m) { e.preventDefault(); if (e.shiftKey) { b[2] = lim(b[2] + m[0] * .01, .02, 1 - b[0]); b[3] = lim(b[3] + m[1] * .01, .02, 1 - b[1]); } else { b[0] = lim(b[0] + m[0] * .01, 0, 1 - b[2]); b[1] = lim(b[1] + m[1] * .01, 0, 1 - b[3]); } show(i); } else if (e.key === 'Delete' || e.key === 'Backspace') { e.preventDefault(); boxes.splice(i, 1); show(); } };
  return new Promise(ok => {
    const end = (v) => { d.close(); d.remove(); ok(v); };
    d.addEventListener('cancel', (e) => { e.preventDefault(); e.stopPropagation(); end(null); });
    d.querySelectorAll('[data-a]').forEach(b => { b.onclick = async () => { const a = b.dataset.a; if (a === 'x') return end(null); if (a === 'ok') { const left = await qr(await draws(f, document.createElement('canvas'), 1600, true, turn, boxes)); if (left) { boxes.push(left); found = true; show(boxes.length - 1); return; } return end({ boxes: boxes.map(x => x.map(v => +v.toFixed(4))), turn }); } if (a === 'add') { boxes.push([.35, .45, .3, .1]); return show(boxes.length - 1); } turn = (turn + 1) % 4; boxes = OLC.turned(boxes); await picture(); show(); }; });
  });
}

/* ---------- saving ---------- */
// public copies follow the choices: made when a picture is wanted on the website, deleted when it is not
async function pics(r, files) {
  if (!OL.adm) return; const vis = r.published && r.show_names;
  for (const f of files) {
    const want = vis && f.on_site; if (want ? f.public_id && !f.bake : !f.public_id) continue;
    let up = null; if (want) up = await r2Upload(await bake(f), { visibility: 'public', purpose: 'olympiad' });
    let old; try { old = await rpc('ol_file_public', { p_id: f.id, p_public: up?.id || null }); } catch (e) { if (up) filesApi({ action: 'delete', id: up.id }).catch(() => {}); throw e; }
    f.public_id = up?.id || null; f.bake = false; if (old) await filesApi({ action: 'delete', id: old });
  }
}
async function shrink(f) {   // a photo without the place and phone model that a camera writes into it
  if (/pdf/.test(f.mime)) return f.blob;
  const im = await createImageBitmap(f.blob, { imageOrientation: 'from-image' }), k = Math.min(1, 2600 / Math.max(im.width, im.height)), c = document.createElement('canvas'); c.width = Math.round(im.width * k); c.height = Math.round(im.height * k);
  const g = c.getContext('2d'); g.fillStyle = '#fff'; g.fillRect(0, 0, c.width, c.height); g.drawImage(im, 0, 0, c.width, c.height); im.close();
  const b = await new Promise(ok => c.toBlob(ok, 'image/jpeg', .88)); if (!b) throw new Error(t('ol_e_open')); return new File([b], f.name.replace(/\.\w+$/, '') + '.jpg', { type: 'image/jpeg' });
}
async function save(d) {
  const E = OL.e, bad = OLC.problem(E, localDay()); if (OL.busy) return;
  if (bad) { say(t(bad[0]), true); const x = d.querySelector(`[data-f="${bad[1]}"]`); x.classList.add('bad'); x.scrollIntoView({ block: 'center' }); (x.querySelector('input:not([type=radio]), select') || x.querySelector('input')).focus({ preventScroll: true }); return; }
  OL.busy = true; d.classList.add('busy'); $('olOk').disabled = true; say(t('ol_saving')); let saved = false;
  try {
    E.id = await rpc('ol_save', { p: { id: E.id, seen: E.seen, year: E.year, held_on: E.held_on, stage: E.stage, award: E.award, subject: E.subject || null, name: E.name, score: E.score || null, extra: E.extra, people: E.people.map(({ student, name, ru, grade, letter }) => ({ student, name, ru, grade, letter })), teacher_slug: E.teacher_slug, teacher_other: E.teacher_other, news: OLC.newsOf(E.news) || null, show_names: E.show_names, published: E.published } });
    saved = true; await load(); E.seen = OL.rows.find(r => r.id === E.id)?.updated_at;
    while (E.drop.length) { const ids = await rpc('ol_file_del', { p_id: E.drop[0].id }); E.drop.shift(); for (const id of ids || []) await filesApi({ action: 'delete', id }).catch(() => {}); }
    for (const f of E.files) {
      const a = () => ({ p_result: E.id, p_file: f.file_id, p_on_site: f.on_site, p_boxes: f.boxes, p_turn: f.turn });
      if (!f.id) {
        const up = await r2Upload(await shrink(f), { purpose: 'olympiad', onPct: (p) => say(T('ol_up', { p: Math.min(99, Math.round(p * 100)) })) }); f.file_id = up.id;
        try { f.id = await rpc('ol_file', a()); } catch (e) { filesApi({ action: 'delete', id: up.id }).catch(() => {}); throw e; }
        f.ch = false;
      } else if (f.ch) { await rpc('ol_file', a()); f.ch = false; }
    }
    say(t('ol_saving')); await pics(E, E.files); await load(); E.dirty = false; OL.busy = false; shut(d); toast(t(!OL.adm ? 'ol_ok_t' : E.published ? 'ol_ok' : 'ol_ok_off'));
  } catch (e) { console.warn(e); say(saved ? t('ol_e_docs') : why(e), true); if (saved) { E.dirty = true; docs(); } }
  finally { OL.busy = false; d.classList.remove('busy'); if ($('olOk')) $('olOk').disabled = false; }
}
async function remove(d) {
  const E = OL.e; if (OL.busy || !(await ask(t(OL.adm ? 'ol_del_q' : 'ol_del_qt'), { danger: true, ok: t('ol_del') }))) return;
  OL.busy = true; $('olDel').disabled = $('olOk').disabled = true;
  try {
    const r = OL.rows.find(x => x.id === E.id); await rpc('ol_delete', { p_id: E.id });
    await pics({ published: false }, r.files.map(item)).catch(() => toast(t('ol_e_docs'), 'err')); await load(); E.dirty = false; OL.busy = false; shut(d); toast(t('ol_deleted'));
  } catch (e) { say(why(e), true); $('olDel').disabled = $('olOk').disabled = false; } finally { OL.busy = false; }
}
