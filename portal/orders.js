// Orders of the director (orders.html, sql/103 to 107): admins, the director, the HR specialist (sees all, writes only staff orders). Labels orders-i18n.js (or_), styles orders.css (or-), papers orders-doc.js (ORD), ready drafts orders-kinds.js (ORK).
// Views: #  register · #new choose the kind · #new-<kind> · #copy<id> a new draft from an earlier text order · #o<id> one order. Class transfer = viewForm; every other kind = viewText (its words are edited here).
// Steps of one order: Steps: draft → number and date (QR code) → print → signed copy uploaded (only now the pupils move).
// All rules live in the database; the page only mirrors them. Parents' names are put on the paper and forgotten: never sent or saved.
const $ = (id) => document.getElementById(id);
let ME = null, ROLE = '', HOME = null, FIND = '', GROUP = '';
const isT = (o) => o.kind === 'class_transfer', KINDS = ['class_transfer', ...Object.keys(ORK.LIST)], kname = (k) => t('or_k_' + k);
const PARENTS = {};   // only while the page is open
const fill = (s, v) => Object.entries(v).reduce((a, [k, x]) => a.split('{' + k + '}').join(x), s);
const dmy = (d) => ORD.dmy(d);
const ERR = { 'no rights': 'rights', 'not found': 'found', closed: 'closed', date: 'date', future: 'future', early: 'early', 'same class': 'class', class: 'class', pupils: 'pupils', grade: 'class', name: 'name', moved: 'moved', full: 'full', 'number taken': 'taken', number: 'number', reason: 'reason', file: 'file', track: 'track', applied: 'applied', 'applied later': 'applied', kind: 'closed', title: 'title', points: 'points', long: 'long', rows: 'rows', blanks: 'blanks' };
const errText = (e) => { const m = String(e?.message || e || '').match(/ord: ([a-z ]+)/); return m && ERR[m[1].trim()] ? t('or_e_' + ERR[m[1].trim()]) : niceError(e); };
async function call(fn, args) { const { data, error } = await sb.rpc(fn, args); if (error) throw error; return data; }
const badge = (s) => `<span class="or-badge or-${s}">${esc(t('or_st_' + s))}</span>`;
// the database decides (ord_writes); the page only hides what would be refused
const mayWrite = (k) => ROLE !== 'hr' || ORK.group(k) === 'staff', can = (o) => o.can !== false;
const cls = (id) => HOME.classes.find(c => c.id === +id);
// run something from a button once: no double presses, errors in plain words
const busy = (b, fn) => { if (b) b.onclick = async () => { if (b.disabled) return; b.disabled = true; try { await fn(b); } catch (e) { console.warn(e); toast(errText(e), 'err'); } if (b.isConnected) b.disabled = false; }; };

(async () => {
  ME = await getMe();
  if (!ME) return location.replace('index.html');
  if (!isStaff(ME.profile) || !requireFeature('orders')) return location.replace('dashboard.html');
  try { ROLE = await call('ord_access'); } catch (e) { ROLE = ME.profile.role === 'admin' ? 'admin' : ''; }
  if (!ROLE) return location.replace('dashboard.html');
  fillUser(ME.profile, ME.user);
  $('nav').innerHTML = navHtml('or_title', ME.profile);
  window.addEventListener('hashchange', () => { route(); window.scrollTo(0, 0); });
  route();
})();

async function route() {
  try {
    HOME = await call('ord_home');
    const id = (location.hash.match(/^#o(\d+)$/) || [])[1];
    if (location.hash === '#new') return viewKinds();
    const nk = (location.hash.match(/^#new-([a-z_]+)$/) || [])[1];
    if (nk && KINDS.includes(nk) && !mayWrite(nk)) throw new Error('ord: no rights');
    if (nk && KINDS.includes(nk)) return nk === 'class_transfer' ? viewForm(null) : viewText(null, nk);
    const cid = (location.hash.match(/^#copy(\d+)$/) || [])[1];
    if (cid) { const s = HOME.orders.find(x => x.id === +cid); if (!s || isT(s)) throw new Error('ord: not found'); if (!mayWrite(s.kind)) throw new Error('ord: no rights'); return viewText(null, s.kind, s); }
    if (!id) return viewList();
    const o = HOME.orders.find(x => x.id === +id);
    if (!o) throw new Error('ord: not found');
    o.status !== 'draft' ? viewOrder(o) : !can(o) ? viewRead(o) : isT(o) ? viewForm(o) : viewText(o, o.kind);
  } catch (e) {
    $('view').innerHTML = `<div class="card">${emptyState('alert', errText(e))}<p class="or-center"><a class="btn ghost" href="#">${esc(t('or_all'))}</a></p></div>`;
  }
}
// the last day for the order: one working day after the application (the school works Monday–Saturday; holidays are not known here)
const due = (d) => { const x = new Date(d + 'T12:00:00Z'); do x.setUTCDate(x.getUTCDate() + 1); while (x.getUTCDay() === 0); return x.toISOString().slice(0, 10); };
const back = () => `<a class="or-backl" href="#">${icon('arrowLeft', 16)} ${esc(t('or_all'))}</a>`;
const route1 = (o) => !isT(o) ? '' : `${[...new Set(o.data.pupils.map(p => p.from))].join(', ')} → ${o.to}`;

/* ---------- the register ---------- */
function viewList() {
  const groups = ORK.GROUPS.filter(g => HOME.orders.some(o => ORK.group(o.kind) === g)); if (!groups.includes(GROUP)) GROUP = '';
  $('view').innerHTML = `<div class="or-head"><div><h1>${esc(t('or_title'))}</h1><p class="muted">${esc(t('or_sub'))}</p></div><a class="btn" href="#new">${icon('plus', 17)} ${esc(t('or_new'))}</a></div>
    ${ROLE === 'hr' ? `<p class="or-note info">${esc(t('or_hr_h'))}</p>` : ''}
    ${HOME.orders.length > 5 ? `<input type="search" id="orFind" class="or-find" placeholder="${esc(t('or_find'))}" aria-label="${esc(t('or_find'))}" value="${esc(FIND)}">` : ''}
    ${groups.length > 1 ? `<div class="or-chips" role="group" aria-label="${esc(t('or_kind'))}">${['', ...groups].map(g => `<button type="button" data-g="${g}">${esc(t(g ? 'or_g_' + g : 'or_g_all'))}</button>`).join('')}</div>` : ''}
    <section class="card or-list" id="orList"></section>`;
  const draw = () => {
    const q = FIND.trim().toLowerCase();
    const l = HOME.orders.filter(o => (!GROUP || ORK.group(o.kind) === GROUP) && (!q || [o.no, o.to, kname(o.kind), ...(isT(o) ? o.data.pupils.flatMap(p => [p.name, p.from]) : [o.data.title, ...(o.data.rows || []).flat()])].some(x => String(x || '').toLowerCase().includes(q))));
    $('view').querySelectorAll('[data-g]').forEach(b => b.setAttribute('aria-pressed', b.dataset.g === GROUP));
    $('orList').innerHTML = l.map(o => `<a class="or-row" href="#o${o.id}"><span class="or-num">${o.no ? '№ ' + esc(o.no) : `<small>${esc(t('or_nono'))}</small>`}</span>
      <span class="or-row-t"><b>${esc(isT(o) ? o.data.pupils.map(p => p.name).join(', ') : o.data.title)}</b><small>${esc([kname(o.kind), route1(o), dmy(o.date || o.effective)].filter(Boolean).join(' · '))}</small></span>${badge(o.status)}</a>`).join('')
      || emptyState('certDoc', t(HOME.orders.length ? 'or_none' : 'or_empty'));
  };
  draw();
  $('view').querySelectorAll('[data-g]').forEach(b => { b.onclick = () => { GROUP = b.dataset.g; draw(); }; });
  if ($('orFind')) $('orFind').oninput = (e) => { FIND = e.target.value; draw(); };
}
const lawCard = () => `<aside class="card or-law"><h2>${esc(t('or_law'))}</h2><p>${esc(t('or_law1'))} <a href="https://lex.uz/acts/-2678463" target="_blank" rel="noopener">lex.uz</a></p>
  <p>${esc(t('or_law2'))} <a href="https://lex.uz/acts/-5992874" target="_blank" rel="noopener">lex.uz</a></p><p class="muted or-small">${esc(t('or_law_d', { d: '17.12.2026' }))}</p></aside>`;

/* ---------- which kind? ---------- */
function viewKinds() {
  $('view').innerHTML = `${back()}<div class="or-head"><div><h1>${esc(t('or_new'))}</h1><p class="muted">${esc(t('or_kind_h'))}</p></div></div>` + ORK.GROUPS.filter(g => KINDS.some(k => ORK.group(k) === g && mayWrite(k))).map(g => `<section class="or-kg"><h2>${esc(t('or_g_' + g))}</h2>${g === 'staff' ? `<p class="muted or-small">${esc(t('or_staff_h'))}</p>` : ''}
    <div class="or-kinds">${KINDS.filter(k => ORK.group(k) === g).map(k => `<a class="card" href="#new-${k}">${esc(kname(k))}</a>`).join('')}</div></section>`).join('');
}

/* ---------- draft of a text order: ready words that can be changed ---------- */
// src = an earlier order of the same kind: its words are copied into a new draft (nothing is saved until the button)
function viewText(o, kind, src = null) {
  const K = ORK.LIST[kind], fresh = (d) => ORK.draft(kind, ORK.ctx(HOME, ORD.from(d), d));
  const S = o ? JSON.parse(JSON.stringify(o.data)) : src ? ORK.copy({ from: src.effective ? ORD.from(src.effective) : '', to: ORD.from(HOME.today), date: src.effective || src.date || HOME.today, today: HOME.today, data: src.data }) : fresh(HOME.today);
  let eff = o ? o.effective || '' : src && !src.effective ? '' : HOME.today;
  const gone = src ? ORK.staffGone(kind, { head: S.head || [], rows: S.rows || [], ack: S.ack || [] }, HOME.staff) : [];
  const prev = o || src ? null : HOME.orders.find(x => x.kind === kind && x.no && x.status !== 'cancelled' && x.status !== 'draft');   // the newest one
  S.head ||= []; S.rows ||= []; S.ack ||= []; S.points ||= []; S.widths ||= K.widths || [];
  // "Make an order" on an incoming letter (inbox.js, sql/180) leaves the letter's words here for one new draft
  let seed = null;
  if (!o && !src) { try { seed = JSON.parse(sessionStorage.getItem('kq-ix-order') || 'null'); } catch { seed = null; }
    if (seed && seed.kind === kind) { sessionStorage.removeItem('kq-ix-order'); Object.assign(S, { title: seed.title || S.title, intro: seed.intro || S.intro, basis: seed.basis || S.basis,
      points: seed.points?.length ? [...seed.points, ...S.points.slice(-1)] : S.points }); } else seed = null; }
  const area = (id, lab, v, n) => `<div><label for="${id}">${esc(t(lab))}</label><textarea id="${id}" rows="${n}">${esc(v)}</textarea></div>`, staff = ORK.group(kind) === 'staff';
  $('view').innerHTML = `${back()}<div class="or-head"><h1>${esc(kname(kind))} ${o ? badge('draft') : ''}</h1></div><div class="or-cols"><div>
    ${seed ? `<p class="or-note info or-prev" role="status">${icon('inbox', 16)} ${esc(fill(t('or_from_ix'), { n: seed.no || '—' }))} <a href="inbox.html#l${+seed.id}">${esc(t('or_from_ix_go'))}</a></p>` : ''}
    ${src ? `<section class="card or-card or-copied" role="status"><h2>${esc(fill(t('or_cp_from'), { n: src.no || '—' }))}</h2><ul><li>${esc(t('or_cp_1'))}</li><li>${esc(t('or_cp_2'))}</li></ul>${gone.length ? `<p class="or-note">${esc(t('or_cp_gone'))} <b>${esc(gone.join(', '))}</b></p>` : ''}</section>` : ''}
    ${prev ? `<p class="or-note info or-prev">${esc(fill(t('or_cp_prev'), { n: prev.no, d: dmy(prev.date) }))} <a href="#copy${prev.id}">${esc(t('or_cp_go'))}</a></p>` : ''}
    <section class="card or-card"><h2>${esc(t('or_x1'))}</h2><p class="or-note info">${esc(t('or_x1_h'))}</p>
      <div class="or-grid"><div><label for="xEff">${esc(t('or_xeff'))}</label><input type="date" id="xEff" value="${esc(eff)}" aria-describedby="xEffH"><small class="muted" id="xEffH">${esc(t('or_xeff_h'))}</small></div></div>
      ${area('xTitle', 'or_xtitle', S.title, 2)}${area('xIntro', 'or_xintro', S.intro, 3)}
      <div><p class="or-lab">BUYÍRAMAN:</p><div id="xPts" class="or-pts"></div><button type="button" class="btn ghost" id="xAdd">${icon('plus', 16)} ${esc(t('or_xpoint'))}</button></div>${area('xBasis', 'or_xbasis', S.basis, 2)}</section>
    ${S.head.length ? `<section class="card or-card"><h2>${esc(t('or_x2'))}</h2><p class="muted or-small">${esc(t('or_x2_h'))}</p>${K.who ? picker('p', K.who) : ''}<div id="xRows" class="or-rows"></div><button type="button" class="btn ghost or-left" id="xRow">${icon('plus', 16)} ${esc(t('or_xrow'))}</button></section>` : ''}
    <section class="card or-card"><h2>${esc(t('or_x3'))}</h2><p class="muted or-small">${esc(t('or_x3_h'))}</p>${picker('a', 'staff')}<div id="xAck" class="or-rows"></div><button type="button" class="btn ghost or-left" id="xAckAdd">${icon('plus', 16)} ${esc(t('or_xrow'))}</button></section>
    <p class="or-note" id="xBlank" role="status" hidden></p>
    <section class="card or-card"><div class="or-acts"><button type="button" class="btn" id="fSave">${icon('check', 17)} ${esc(t('or_save'))}</button>${o && !o.code ? `<button type="button" class="btn ghost" id="fDel">${icon('trash', 16)} ${esc(t('or_del'))}</button>` : ''}</div>${o ? paperButtons('draft') : ''}</section>
    ${o ? `<section class="card or-card"><h2>${esc(t('or_x4'))}</h2><div class="or-grid">
      <div><label for="iNo">${esc(t('or_no'))}</label><input id="iNo" maxlength="13" value="${esc(o.no || (staff ? HOME.next_staff : HOME.next) || '')}" aria-describedby="iNoH"><small class="muted" id="iNoH">${esc(t(staff ? 'or_no_hs' : 'or_no_h'))}</small></div>
      <div><label for="iDate">${esc(t('or_date'))}</label><input id="iDate" type="date" max="${HOME.today}" value="${HOME.today}" aria-describedby="iDateH"><small class="muted" id="iDateH">${esc(t('or_date_h'))}</small></div></div>
      <p class="or-note" id="iBack" role="alert" hidden></p>
      <div class="or-acts"><button type="button" class="btn" id="iGo">${icon('certDoc', 17)} ${esc(t('or_issue'))}</button><small class="muted">${esc(t('or_issue_h'))}</small></div></section>` : ''}</div>
    <aside class="card or-law"><h2>${esc(t('or_check'))}</h2><p>${esc(t('or_check1'))}</p><p>${esc(t(staff ? 'or_check_s' : ORK.group(kind) === 'pupil' ? 'or_check_p' : 'or_check_m'))}</p>${staff ? `<p>${esc(t('or_staff_h'))}</p>` : ''}</aside></div>`;

  const blank = () => { const n = ORK.blanks(S), el = $('xBlank'); el.hidden = !n; el.textContent = fill(t('or_blanks'), { n }); };
  const grow = (a) => { a.style.height = 'auto'; a.style.height = a.scrollHeight + 2 + 'px'; };
  const bind = (id, k) => { const a = $(id); a.oninput = () => { S[k] = a.value; grow(a); blank(); }; grow(a); };
  const x = (i, w) => `<button type="button" class="or-x" data-del="${i}" aria-label="${esc(fill(t('or_xdel'), { n: i + 1 }))}" title="${esc(t('or_xdel').split(' ')[0])}">${icon('trash', 16)}</button>`;
  const drawPts = () => { $('xPts').innerHTML = S.points.map((p, i) => `<div><span>${i + 1}.</span><textarea rows="2" aria-label="${esc(t('or_xpoint'))} ${i + 1}">${esc(p)}</textarea>${x(i)}</div>`).join('');
    $('xPts').querySelectorAll('textarea').forEach((a, i) => { a.oninput = () => { S.points[i] = a.value; grow(a); blank(); }; grow(a); });
    $('xPts').querySelectorAll('[data-del]').forEach(b => { b.onclick = () => { S.points.splice(+b.dataset.del, 1); drawPts(); }; }); blank(); };
  const grid = (el, rows, heads) => { if (!el) return; el.innerHTML = rows.map((r, i) => `<div class="or-r"><span>${i + 1}</span>${r.map((v, j) => `<input maxlength="${el.id === 'xAck' ? 150 : 200}" value="${esc(v)}" placeholder="${esc(heads[j])}" aria-label="${esc(heads[j])} ${i + 1}">`).join('')}${x(i)}</div>`).join('');
    el.querySelectorAll('.or-r').forEach((d, i) => { d.querySelectorAll('input').forEach((n, j) => { n.oninput = () => { rows[i][j] = n.value; blank(); }; }); d.querySelector('[data-del]').onclick = () => { rows.splice(i, 1); grid(el, rows, heads); }; }); blank(); };
  const ackH = ['Lawazımı', 'Atı, familiyası'], drawRows = () => grid($('xRows'), S.rows, S.head), drawAck = () => grid($('xAck'), S.ack, ackH);
  bind('xTitle', 'title'); bind('xIntro', 'intro'); bind('xBasis', 'basis'); drawPts(); drawRows(); drawAck();
  $('xAdd').onclick = () => { S.points.push(''); drawPts(); $('xPts').lastElementChild.querySelector('textarea').focus(); };
  if ($('xRow')) $('xRow').onclick = () => { S.rows.push(S.head.map(() => '')); drawRows(); $('xRows').lastElementChild.querySelector('input').focus(); };
  $('xAckAdd').onclick = () => { S.ack.push(['', '']); drawAck(); $('xAck').lastElementChild.querySelector('input').focus(); };
  // people from the lists: a person goes into the first row that has no name yet, else into a new row
  const iName = S.head.findIndex(h => /F\.A\.Á\./.test(h)), iJob = S.head.findIndex(h => /awazımı$/.test(h)), iCls = S.head.findIndex(h => /^(Házirgi )?klası$/i.test(h));
  const put = (name, job, cl) => { if (S.rows.some(r => r[iName] === name) && !/^(class_heads|method_groups|duty|clubs|olympiad|exam|labour_safety|fire_safety|lesson_replace|seal_archive|civil_protection)$/.test(kind)) return;
    let r = S.rows.find(r => !r[iName]); if (!r) S.rows.push(r = S.head.map(() => '')); r[iName] = name; if (iJob >= 0 && job) r[iJob] = job; if (iCls >= 0 && cl) r[iCls] = cl; };
  bindPicker('p', K.who, (l) => { l.forEach(p => put(p.name, p.job, p.cls)); drawRows(); });
  bindPicker('a', 'staff', (l) => { l.forEach(p => { if (S.ack.some(r => r[1] === p.name)) return; let r = S.ack.find(r => !r[0] && !r[1]); if (!r) S.ack.push(r = ['', '']); r[0] = p.job; r[1] = p.name; }); drawAck(); });
  // a new date is written into the words in place of the old one
  $('xEff').onchange = (e) => { const was = eff, now = e.target.value; if (was && now) { const re = (v) => v.split(ORD.from(was)).join(ORD.from(now)); S.points = S.points.map(re); S.intro = re(S.intro); $('xIntro').value = S.intro; drawPts(); } if (now) eff = now; };
  const save = () => { if ((S.title || '').trim().length < 5) throw new Error('ord: title'); if (!S.points.some(p => p.trim())) throw new Error('ord: points');
    return call('ord_text_save', { p_id: o ? o.id : null, p: { ...S, kind, effective: $('xEff').value || null } }); };
  busy($('fSave'), async () => { const id = await save(); toast(t('or_saved')); if (o) route(); else location.hash = '#o' + id; });
  busy($('fDel'), async () => { if (!await ask(t('or_del_ask'), { danger: true })) return; await call('ord_delete', { p_id: o.id }); location.hash = ''; });
  if (o) { $('iDate').onchange = (e) => { const d = e.target.value; $('iBack').hidden = !d || d >= HOME.today; $('iBack').textContent = fill(t('or_back'), { d: dmy(d) }); };
    const again = async () => { await save(); HOME = await call('ord_home'); return HOME.orders.find(q => q.id === o.id); };
    bindPapers(o, again);
    busy($('iGo'), async () => { if (ORK.blanks(S)) throw new Error('ord: blanks'); await save(); await call('ord_issue', { p_id: o.id, p_no: $('iNo').value, p_date: $('iDate').value || null }); await route(); }); }
}
// choose people from the portal's lists instead of typing them
const picker = (id, who) => `<details class="or-pick"><summary>${esc(t(who === 'staff' ? 'or_pick_s' : 'or_pick_p'))}</summary>${who === 'pupil' ? `<label for="${id}Cls">${esc(t('or_pick_c'))}</label><select id="${id}Cls"><option value="">${esc(t('or_choose'))}</option>${HOME.classes.map(c => `<option value="${c.id}">${esc(c.name)}</option>`).join('')}</select>` : ''}
  <div class="or-who" id="${id}Who" hidden></div><div class="or-acts"><button type="button" class="btn" id="${id}Go">${esc(t('or_pick_go'))}</button>${who === 'pupil' ? `<button type="button" class="btn ghost" id="${id}All">${esc(t('or_pick_all'))}</button>` : ''}</div></details>`;
function bindPicker(id, who, done) {
  const box = $(id + 'Who'); if (!who || !box) return; let l = [];
  const draw = () => { box.hidden = !l.length; box.innerHTML = l.map((p, i) => `<label><input type="checkbox" value="${i}"> ${esc(p.name)}</label>`).join(''); };
  if (who === 'staff') { l = HOME.staff || []; draw(); }
  else { const s = $(id + 'Cls'); let n = 0; s.onchange = async () => { const k = ++n; l = []; draw(); if (!s.value) return; try { const r = await call('ord_pupils', { p_class: +s.value }); if (k === n) { l = r.map(p => ({ ...p, cls: cls(s.value).name })); draw(); } } catch (e) { toast(errText(e), 'err'); } };
    $(id + 'All').onclick = () => box.querySelectorAll('input').forEach(i => { i.checked = true; }); }
  $(id + 'Go').onclick = () => { const c = [...box.querySelectorAll('input:checked')]; if (!c.length) return toast(t('or_pick_none'), 'err'); done(c.map(i => l[i.value])); c.forEach(i => { i.checked = false; }); };
}

/* ---------- draft of a class transfer ---------- */
function viewForm(o) {
  const S = { from: o ? o.data.pupils[0].from_id : '', to: o ? o.to_id : '', eff: o ? o.effective : HOME.today, track: o?.data.track || '', list: [], applied: Object.fromEntries((o?.data.pupils || []).map(p => [p.id, p.applied || ''])), sel: new Map((o?.data.pupils || []).map(p => [p.id, p.name])) };
  $('view').innerHTML = `${back()}<div class="or-head"><h1>${esc(t(o ? 'or_k_class_transfer' : 'or_new'))} ${o ? badge('draft') : ''}</h1></div><div class="or-cols"><div>
    <section class="card or-card"><h2>${esc(t('or_s1'))}</h2><div class="or-grid">
      <div><label for="fFrom">${esc(t('or_from'))}</label><select id="fFrom"><option value="">${esc(t('or_choose'))}</option>${HOME.classes.map(c => `<option value="${c.id}">${esc(c.name)}</option>`).join('')}</select></div>
      <div><label for="fTo">${esc(t('or_to'))}</label><select id="fTo"></select></div>
      <div><label for="fEff">${esc(t('or_eff'))}</label><input type="date" id="fEff" value="${esc(S.eff)}"></div>
      <div><label for="fTrack">${esc(t('or_track'))}</label><select id="fTrack"><option value="">${esc(t('or_choose'))}</option>${['exact', 'natural'].map(k => `<option value="${k}">${esc(t('or_t_' + k))}</option>`).join('')}</select></div></div>
      <div id="fWho"></div><div id="fNames"></div><p id="fRoom" class="or-note" role="status" hidden></p>
      <div class="or-acts"><button type="button" class="btn${o ? ' ghost' : ''}" id="fSave">${icon('check', 17)} ${esc(t('or_save'))}</button>${o && !o.code ? `<button type="button" class="btn ghost" id="fDel">${icon('trash', 16)} ${esc(t('or_del'))}</button>` : ''}</div></section>
    ${o ? `<section class="card or-card"><h2>${esc(t('or_s2'))}</h2><p class="or-note info">${esc(t('or_appl_h'))}</p>${parentFields(o)}${paperButtons('appl')}
      <div class="or-par">${o.data.pupils.map(p => `<div><label for="a${p.id}">${esc(fill(t('or_applied'), { x: ORD.init(p.name) }))}</label><input type="date" id="a${p.id}" data-a="${p.id}" max="${HOME.today}" value="${esc(p.applied || '')}"></div>`).join('')}</div></section>
    <section class="card or-card"><h2>${esc(t('or_s3n'))}</h2><div class="or-grid">
      <div><label for="iNo">${esc(t('or_no'))}</label><input id="iNo" maxlength="13" value="${esc(o.no || HOME.next || '')}" aria-describedby="iNoH"><small class="muted" id="iNoH">${esc(t('or_no_h'))}</small></div>
      <div><label for="iDate">${esc(t('or_date'))}</label><input id="iDate" type="date" max="${HOME.today}" value="${HOME.today}" aria-describedby="iDateH"><small class="muted" id="iDateH">${esc(t('or_date_h'))}</small></div></div>
      <p class="or-note" id="iBack" role="alert" hidden></p><p class="or-note" id="iAppl" role="status" hidden></p><p class="or-note info" id="iLate" hidden>${esc(t('or_late'))}</p>
      <div class="or-acts"><button type="button" class="btn" id="iGo">${icon('certDoc', 17)} ${esc(t('or_issue'))}</button><small class="muted">${esc(t('or_issue_h'))}</small></div></section>` : ''}</div>${lawCard()}</div>`;

  const drawTo = () => { const f = cls(S.from), l = f ? HOME.classes.filter(c => c.grade === f.grade && c.id !== f.id) : [];
    if (!l.some(c => c.id === +S.to)) S.to = l.length === 1 ? l[0].id : '';
    $('fTo').innerHTML = `<option value="">${esc(t(f && !l.length ? 'or_noparallel' : 'or_choose'))}</option>` + l.map(c => `<option value="${c.id}">${esc(c.name)} (${c.n}/${HOME.limit})</option>`).join('');
    $('fTo').value = S.to; $('fTo').disabled = !l.length; };
  const drawRoom = () => { const c = cls(S.to), el = $('fRoom'); el.hidden = !c || !S.sel.size; if (el.hidden) return;
    const n = c.n + S.sel.size, bad = n > HOME.limit; el.className = 'or-note ' + (bad ? 'bad' : 'ok'); el.textContent = fill(t(bad ? 'or_full' : 'or_room'), { c: c.name, n, m: HOME.limit }); };
  const drawNames = () => { $('fNames').innerHTML = S.sel.size ? `<p class="or-lab">${esc(t('or_names'))}</p>` + [...S.sel].map(([id, n]) => `<input data-n="${id}" maxlength="120" value="${esc(n)}" aria-label="${esc(t('or_names'))}">`).join('') : '';
    $('fNames').querySelectorAll('[data-n]').forEach(i => { i.oninput = () => S.sel.set(i.dataset.n, i.value); }); drawRoom(); };
  const drawWho = () => { $('fWho').innerHTML = S.list.length ? `<p class="or-lab">${esc(t('or_who'))}</p><div class="or-who">${S.list.map(p => `<label><input type="checkbox" value="${p.id}"${S.sel.has(p.id) ? ' checked' : ''}> ${esc(p.name)}</label>`).join('')}</div>` : '';
    $('fWho').querySelectorAll('input').forEach(i => { i.onchange = () => { i.checked ? S.sel.set(i.value, S.list.find(p => p.id === i.value).name) : S.sel.delete(i.value); drawNames(); }; }); };
  let ask1 = 0;
  const load = async () => { const n = ++ask1; S.list = []; drawWho(); if (!S.from) return; try { const l = await call('ord_pupils', { p_class: +S.from }); if (n === ask1) { S.list = l; drawWho(); } } catch (e) { toast(errText(e), 'err'); } };
  $('fFrom').value = S.from; $('fFrom').onchange = (e) => { S.from = e.target.value; S.sel.clear(); S.track = ''; drawTo(); drawTrack(); drawNames(); load(); };
  // the direction of a class is remembered from its last order, and can be changed
  const drawTrack = () => { if (!S.track) S.track = HOME.orders.find(x => x.to_id === +S.to && x.data.track)?.data.track || ''; $('fTrack').value = S.track; };
  $('fTo').onchange = (e) => { S.to = e.target.value; drawRoom(); drawTrack(); };
  $('fTrack').onchange = (e) => { S.track = e.target.value; };
  $('fEff').onchange = (e) => { S.eff = e.target.value; warn(); };
  const save = () => { if (!S.to) throw new Error('ord: class'); if (!S.sel.size) throw new Error('ord: pupils'); if (!S.eff) throw new Error('ord: date'); if (!S.track) throw new Error('ord: track');
    return call('ord_save', { p_id: o ? o.id : null, p: { effective: S.eff, to: +S.to, track: S.track, pupils: [...S.sel].map(([id, name]) => ({ id, name, applied: S.applied[id] || null })) } }); };
  const warn = () => { if (!o) return; const d = $('iDate').value; $('iBack').hidden = !d || d >= HOME.today; $('iBack').textContent = fill(t('or_back'), { d: dmy(d) }); $('iLate').hidden = !(d && S.eff && S.eff < d);
    const ds = [...S.sel.keys()].map(id => S.applied[id] || '').sort(), first = ds.find(Boolean), last = ds[ds.length - 1], el = $('iAppl');   // ISO dates sort as text
    const [k, v] = d && last > d ? ['or_after', { d: dmy(last) }] : d && first && d > due(first) ? ['or_slow', { d: dmy(first), m: dmy(due(first)) }] : ds[0] ? ['', {}] : ['or_noappl', {}];
    el.hidden = !k; el.className = 'or-note' + (k === 'or_after' ? ' bad' : k === 'or_noappl' ? ' info' : ''); el.textContent = k ? fill(t(k), v) : ''; };
  drawTo(); drawTrack(); drawNames(); load(); warn();
  busy($('fSave'), async () => { const id = await save(); toast(t('or_saved')); if (o) route(); else location.hash = '#o' + id; });
  busy($('fDel'), async () => { if (!await ask(t('or_del_ask'), { danger: true })) return; await call('ord_delete', { p_id: o.id }); location.hash = ''; });
  if (o) { $('iDate').onchange = warn;
    $('view').querySelectorAll('[data-a]').forEach(i => { i.onchange = () => { S.applied[i.dataset.a] = i.value; warn(); }; });
    bindPapers(o, async () => { await save(); HOME = await call('ord_home'); return HOME.orders.find(x => x.id === o.id); }, route);   // the paper says what is on the screen: saved first
    busy($('iGo'), async () => { await save(); await call('ord_issue', { p_id: o.id, p_no: $('iNo').value, p_date: $('iDate').value || null }); await route(); }); }
}

/* ---------- printing: shared by the draft (application) and the numbered order ---------- */
const parentFields = (o) => `<div class="or-par">${o.data.pupils.map(p => `<div><label for="p${p.id}">${esc(fill(t('or_parent'), { x: ORD.init(p.name) }))}</label><input id="p${p.id}" data-p="${p.id}" maxlength="90" autocomplete="off" value="${esc(PARENTS[o.id]?.[p.id] || '')}"></div>`).join('')}</div><small class="muted">${esc(t('or_parent_h'))}</small>`;
const paperButtons = (k) => `<div class="or-papers"><div><b>${esc(t('or_' + k))}</b><button type="button" class="btn${k === 'order' ? '' : ' ghost'}" data-make="${k}-pdf">${icon('file', 16)} PDF</button><button type="button" class="btn ghost" data-make="${k}-docx">${icon('download', 16)} Word</button></div></div>`;
const fileName = (o, w = 'Buyriq') => `${w}-${String(o.no || o.to || o.kind).replace(/[^\w-]/g, '-')}-${o.date || o.effective}`;
// fresh: gives the order as it must be printed (a draft is saved first); after: what to do when the paper is ready
function bindPapers(o, fresh = async () => o, after = () => {}) {
  const par = (PARENTS[o.id] ||= {});
  $('view').querySelectorAll('[data-p]').forEach(i => { i.oninput = () => { par[i.dataset.p] = i.value.trim(); }; });
  const dep = (HOME.deputies || []).find(d => /oqıw is/i.test(d.job || '')), director = ORD.init(HOME.director);
  $('view').querySelectorAll('[data-make]').forEach(btn => busy(btn, async () => {
    const [what, kind] = btn.dataset.make.split('-'), old = btn.innerHTML, win = kind === 'pdf' ? window.open('', '_blank') : null;   // opened at the press, or the browser blocks it
    btn.textContent = t('or_making');
    try {
      const q = await fresh(), ps = q.data.pupils, sign = ORD.sig(HOME.director);
      const docs = !isT(q) ? [ORD.textOrder(q, { sign })] : what === 'order' ? [ORD.order(q, { director, sign, deputy: dep ? ORD.init(dep.name) : '', parents: par })] : ps.map(p => ORD.application(q, p, par[p.id], director));
      const title = !isT(q) ? q.data.title : what === 'order' ? `Buyrıq № ${q.no}` : `Arza: ${ps.map(p => ORD.init(p.name)).join(', ')}`, file = fileName(q, what === 'order' ? 'Buyriq' : what === 'draft' ? 'Joba' : 'Arza') + '.' + kind;
      if (kind === 'docx') downloadBlob(await ORD.toWord(docs, title), file);
      else { const blob = new Blob([await ORD.toPdf(docs, title)], { type: 'application/pdf' }); if (win && !win.closed) win.location = URL.createObjectURL(blob); else downloadBlob(blob, file); }
      await after();
    } catch (e) { win?.close(); throw e; } finally { btn.innerHTML = old; }
  }));
}

/* ---------- someone else's draft: only to read ---------- */
const readNote = () => `<p class="or-note info">${esc(t('or_ro'))}</p>`;
const whoWrote = (o) => o.by ? `<dt>${esc(t('or_by'))}</dt><dd>${esc(o.by)}</dd>` : '';
function viewRead(o) {
  const tr = isT(o);
  $('view').innerHTML = `${back()}<div class="or-head"><div><h1>${esc(kname(o.kind))} ${badge('draft')}</h1>${tr ? `<p class="muted">${esc(route1(o))}</p>` : ''}</div></div>${readNote()}
    <section class="card or-card"><dl class="or-dl">${tr ? `<dt>${esc(t('or_who'))}</dt><dd>${o.data.pupils.map(p => esc(p.name)).join('<br>')}</dd>` : `<dt>${esc(t('or_xtitle'))}</dt><dd>${esc(o.data.title)}</dd>`}${o.effective ? `<dt>${esc(t(tr ? 'or_eff' : 'or_xeff'))}</dt><dd>${dmy(o.effective)}</dd>` : ''}${whoWrote(o)}</dl>${tr ? '' : paperButtons('draft')}</section>`;
  bindPapers(o);
}

/* ---------- an order with a number ---------- */
function viewOrder(o) {
  const ps = o.data.pupils || [], my = can(o), live = o.status === 'issued' && my, tr = isT(o);
  $('view').innerHTML = `${back()}<div class="or-head"><div><h1>${esc(t('or_order'))} № ${esc(o.no)} ${badge(o.status)}</h1><p class="muted">${esc([kname(o.kind), route1(o)].filter(Boolean).join(' · '))}</p></div></div><div class="or-cols"><div>${my ? '' : readNote()}
    <section class="card or-card"><dl class="or-dl">${tr ? `<dt>${esc(t('or_who'))}</dt><dd>${ps.map(p => `${esc(p.name)} <small>(${esc(p.from)} → ${esc(o.to)})</small>`).join('<br>')}</dd>` : `<dt>${esc(t('or_xtitle'))}</dt><dd>${esc(o.data.title)}</dd>`}<dt>${esc(t('or_date'))}</dt><dd>${dmy(o.date)}</dd>${o.effective ? `<dt>${esc(t(tr ? 'or_eff' : 'or_xeff'))}</dt><dd>${dmy(o.effective)}</dd>` : ''}${o.data.track ? `<dt>${esc(t('or_track'))}</dt><dd>${esc(t('or_t_' + o.data.track))}</dd>` : ''}${whoWrote(o)}
      ${o.cancel_note ? `<dt>${esc(t('or_cancel_why'))}</dt><dd>${esc(o.cancel_note)}</dd>` : ''}</dl>
      <div class="or-qr">${QR.svg(ORD.URLV + o.code, { ecl: 'M', border: 1 })}<div><b>${esc(ORD.fmtCode(o.code))}</b><a href="/verify/order/?c=${esc(o.code)}" target="_blank" rel="noopener">${esc(t('or_qr'))}</a></div></div></section>
    ${o.status !== 'cancelled' ? `<section class="card or-card"><h2>${esc(t(tr ? 'or_s3' : 'or_print'))}</h2>${tr && my ? `<p class="or-note info">${esc(t('or_basis_h'))}</p>${parentFields(o)}${paperButtons('order')}${paperButtons('appl')}` : paperButtons('order')}</section>` : ''}
    ${live ? `<section class="card or-card"><h2>${esc(t(tr ? 'or_s4' : 'or_signed'))}</h2><p>${esc(t(tr ? 'or_up_h' : 'or_up_ht'))}</p><div class="or-acts"><label class="btn or-file">${icon('upload', 17)} ${esc(t('or_up'))}<input type="file" id="oUp" accept="application/pdf,image/jpeg,image/png,image/webp"></label><small id="oPct" class="muted" role="status"></small></div></section>` : ''}
    ${o.scan ? `<section class="card or-card"><h2>${esc(t(tr ? 'or_s4' : 'or_signed'))}</h2><div class="or-acts"><button type="button" class="btn ghost" id="oScan">${icon('eye', 17)} ${esc(t('or_scan'))}</button></div>${o.status === 'signed' && my && ORK.group(o.kind) === 'pupil' ? `<p class="or-note info">${esc(t(tr ? 'or_erp' : 'or_rec'))}${tr ? '' : ` <a href="students.html">${esc(t('or_who'))}</a>`}</p>` : ''}</section>` : ''}
    ${tr || !my ? '' : `<section class="card or-card"><h2>${esc(t('or_cp'))}</h2><p class="muted">${esc(t('or_cp_h'))}</p><div class="or-acts"><a class="btn ghost" id="oCopy" href="#copy${o.id}">${icon('plus', 16)} ${esc(t('or_cp_go'))}</a></div></section>`}
    ${o.status !== 'cancelled' && my ? `<div class="or-acts or-end">${live ? `<button type="button" class="btn ghost" id="oRe">${icon('edit', 16)} ${esc(t('or_reopen'))}</button>` : ''}<button type="button" class="btn ghost or-red" id="oCancel">${esc(t('or_cancel'))}</button></div>` : ''}</div>${tr ? lawCard() : ''}</div>`;
  bindPapers(o);
  const name = fileName(o);
  if ($('oScan')) busy($('oScan'), async () => { const w = window.open('', '_blank'); try { const u = await signedUrl(o.scan); if (w) w.location = u; else location.href = u; } catch (e) { w?.close(); throw e; } });
  if ($('oRe')) busy($('oRe'), async () => { await call('ord_reopen', { p_id: o.id }); await route(); });
  if ($('oCancel')) $('oCancel').onclick = () => cancelDlg(o);
  if ($('oUp')) $('oUp').onchange = async (e) => {
    const f = e.target.files[0], el = e.target; if (!f) return;
    try {
      if (!/^(application\/pdf|image\/(jpeg|png|webp))$/.test(f.type) || f.size > 20 * 1048576) throw new Error('ord: file');
      if (tr && o.effective > HOME.today) throw new Error('ord: early');
      if (!await ask(fill(t(tr ? 'or_up_ask' : 'or_up_askt'), { f: f.name, n: ps.length, c: o.to }), { danger: false, ok: t(tr ? 'or_up_yes' : 'or_up_yest') })) { el.value = ''; return; }
      el.disabled = true;
      const pic = f.type.startsWith('image/') ? await compressImage(f, 2200, 0.85) : f;
      const up = await r2Upload(pic, { purpose: 'orders', name: `${name}.${(pic.type.split('/')[1] || 'pdf').replace('jpeg', 'jpg')}`, onPct: (p) => { $('oPct').textContent = Math.round(p * 100) + '%'; } });
      let n; try { n = await call('ord_sign', { p_id: o.id, p_file: 'r2:' + up.id }); } catch (x) { filesApi({ action: 'delete', id: up.id }).catch(() => {}); throw x; }
      toast(tr ? fill(t('or_moved_n'), { n, c: o.to }) : t('or_kept')); await route();
    } catch (x) { console.warn(x); toast(errText(x), 'err'); el.disabled = false; el.value = ''; if ($('oPct')) $('oPct').textContent = ''; }
  };
}
function cancelDlg(o) {
  const d = document.createElement('dialog');
  d.innerHTML = `<form novalidate><h2>${esc(t('or_cancel'))}: № ${esc(o.no)}</h2><p class="muted">${esc(t(isT(o) ? 'or_cancel_h' : 'or_cancel_ht'))}</p><label for="cWhy">${esc(t('or_cancel_why'))}</label><textarea id="cWhy" maxlength="300" rows="3"></textarea>
    <div class="or-acts or-end"><button type="button" class="btn ghost" data-x>${esc(t('cancel'))}</button><button type="submit" class="btn or-redb">${esc(t('or_cancel'))}</button></div></form>`;
  document.body.appendChild(d); d.showModal(); d.addEventListener('close', () => d.remove());
  d.querySelector('[data-x]').onclick = () => d.close();
  d.querySelector('form').onsubmit = async (e) => { e.preventDefault(); const b = d.querySelector('[type=submit]'); b.disabled = true;
    try { await call('ord_cancel', { p_id: o.id, p_note: $('cWhy').value }); d.close(); await route(); } catch (x) { toast(errText(x), 'err'); b.disabled = false; } };
}
