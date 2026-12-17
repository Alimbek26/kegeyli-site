// Orders of the director (orders.html, sql/103), admins only. Labels orders-i18n.js (or_), styles orders.css (or-), papers orders-doc.js (ORD).
// Views: #  register · #new · #o<id> one order. Steps: draft → number and date (QR code) → print → signed copy uploaded (only now the pupils move).
// All rules live in the database; the page only mirrors them. Parents' names are put on the paper and forgotten: never sent or saved.
const $ = (id) => document.getElementById(id);
let ME = null, HOME = null, FIND = '';
const PARENTS = {};   // only while the page is open
const fill = (s, v) => Object.entries(v).reduce((a, [k, x]) => a.split('{' + k + '}').join(x), s);
const dmy = (d) => ORD.dmy(d);
const ERR = { 'no rights': 'rights', 'not found': 'found', closed: 'closed', date: 'date', future: 'future', early: 'early', 'same class': 'class', class: 'class', pupils: 'pupils', grade: 'class', name: 'name', moved: 'moved', full: 'full', 'number taken': 'taken', number: 'number', reason: 'reason', file: 'file', track: 'track', applied: 'applied', 'applied later': 'applied' };
const errText = (e) => { const m = String(e?.message || e || '').match(/ord: ([a-z ]+)/); return m && ERR[m[1].trim()] ? t('or_e_' + ERR[m[1].trim()]) : niceError(e); };
async function call(fn, args) { const { data, error } = await sb.rpc(fn, args); if (error) throw error; return data; }
const badge = (s) => `<span class="or-badge or-${s}">${esc(t('or_st_' + s))}</span>`;
const cls = (id) => HOME.classes.find(c => c.id === +id);
// run something from a button once: no double presses, errors in plain words
const busy = (b, fn) => { if (b) b.onclick = async () => { if (b.disabled) return; b.disabled = true; try { await fn(b); } catch (e) { console.warn(e); toast(errText(e), 'err'); } if (b.isConnected) b.disabled = false; }; };

(async () => {
  ME = await getMe();
  if (!ME) return location.replace('index.html');
  if (ME.profile.role !== 'admin' || !requireFeature('orders')) return location.replace('dashboard.html');
  fillUser(ME.profile, ME.user);
  $('nav').innerHTML = navHtml('or_title', ME.profile);
  window.addEventListener('hashchange', () => { route(); window.scrollTo(0, 0); });
  route();
})();

async function route() {
  try {
    HOME = await call('ord_home');
    const id = (location.hash.match(/^#o(\d+)$/) || [])[1];
    if (location.hash === '#new') return viewForm(null);
    if (!id) return viewList();
    const o = HOME.orders.find(x => x.id === +id);
    if (!o) throw new Error('ord: not found');
    o.status === 'draft' ? viewForm(o) : viewOrder(o);
  } catch (e) {
    $('view').innerHTML = `<div class="card">${emptyState('alert', errText(e))}<p class="or-center"><a class="btn ghost" href="#">${esc(t('or_all'))}</a></p></div>`;
  }
}
// the last day for the order: one working day after the application (the school works Monday–Saturday; holidays are not known here)
const due = (d) => { const x = new Date(d + 'T12:00:00Z'); do x.setUTCDate(x.getUTCDate() + 1); while (x.getUTCDay() === 0); return x.toISOString().slice(0, 10); };
const back = () => `<a class="or-backl" href="#">${icon('arrowLeft', 16)} ${esc(t('or_all'))}</a>`;
const route1 = (o) => `${[...new Set(o.data.pupils.map(p => p.from))].join(', ')} → ${o.to}`;

/* ---------- the register ---------- */
function viewList() {
  $('view').innerHTML = `<div class="or-head"><div><h1>${esc(t('or_title'))}</h1><p class="muted">${esc(t('or_sub'))}</p></div><a class="btn" href="#new">${icon('plus', 17)} ${esc(t('or_new'))}</a></div>
    ${HOME.orders.length > 5 ? `<input type="search" id="orFind" class="or-find" placeholder="${esc(t('or_find'))}" aria-label="${esc(t('or_find'))}" value="${esc(FIND)}">` : ''}
    <section class="card or-list" id="orList"></section>`;
  const draw = () => {
    const q = FIND.trim().toLowerCase();
    const l = HOME.orders.filter(o => !q || [o.no, o.to, ...o.data.pupils.flatMap(p => [p.name, p.from])].some(x => String(x || '').toLowerCase().includes(q)));
    $('orList').innerHTML = l.map(o => `<a class="or-row" href="#o${o.id}"><span class="or-num">${o.no ? '№ ' + esc(o.no) : `<small>${esc(t('or_nono'))}</small>`}</span>
      <span class="or-row-t"><b>${esc(o.data.pupils.map(p => p.name).join(', '))}</b><small>${esc(t('or_k_' + o.kind))} · ${esc(route1(o))} · ${esc(dmy(o.date || o.effective))}</small></span>${badge(o.status)}</a>`).join('')
      || emptyState('certDoc', t(HOME.orders.length ? 'or_none' : 'or_empty'));
  };
  draw();
  if ($('orFind')) $('orFind').oninput = (e) => { FIND = e.target.value; draw(); };
}
const lawCard = () => `<aside class="card or-law"><h2>${esc(t('or_law'))}</h2><p>${esc(t('or_law1'))} <a href="https://lex.uz/acts/-2678463" target="_blank" rel="noopener">lex.uz</a></p>
  <p>${esc(t('or_law2'))} <a href="https://lex.uz/acts/-5992874" target="_blank" rel="noopener">lex.uz</a></p><p class="muted or-small">${esc(t('or_law_d', { d: '17.12.2026' }))}</p></aside>`;

/* ---------- draft ---------- */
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
const fileName = (o, w = 'Buyriq') => `${w}-${String(o.no || o.to).replace(/[^\w-]/g, '-')}-${o.date || o.effective}`;
// fresh: gives the order as it must be printed (a draft is saved first); after: what to do when the paper is ready
function bindPapers(o, fresh = async () => o, after = () => {}) {
  const par = (PARENTS[o.id] ||= {});
  $('view').querySelectorAll('[data-p]').forEach(i => { i.oninput = () => { par[i.dataset.p] = i.value.trim(); }; });
  const dep = (HOME.deputies || []).find(d => /oqıw is/i.test(d.job || '')), director = ORD.init(HOME.director);
  $('view').querySelectorAll('[data-make]').forEach(btn => busy(btn, async () => {
    const [what, kind] = btn.dataset.make.split('-'), old = btn.innerHTML, win = kind === 'pdf' ? window.open('', '_blank') : null;   // opened at the press, or the browser blocks it
    btn.textContent = t('or_making');
    try {
      const q = await fresh(), ps = q.data.pupils;
      const docs = what === 'order' ? [ORD.order(q, { director, deputy: dep ? ORD.init(dep.name) : '', parents: par })] : ps.map(p => ORD.application(q, p, par[p.id], director));
      const title = what === 'order' ? `Buyrıq № ${q.no}` : `Arza: ${ps.map(p => ORD.init(p.name)).join(', ')}`, file = fileName(q, what === 'order' ? 'Buyriq' : 'Arza') + '.' + kind;
      if (kind === 'docx') downloadBlob(await ORD.toWord(docs, title), file);
      else { const blob = new Blob([await ORD.toPdf(docs, title)], { type: 'application/pdf' }); if (win && !win.closed) win.location = URL.createObjectURL(blob); else downloadBlob(blob, file); }
      await after();
    } catch (e) { win?.close(); throw e; } finally { btn.innerHTML = old; }
  }));
}

/* ---------- an order with a number ---------- */
function viewOrder(o) {
  const ps = o.data.pupils, live = o.status === 'issued';
  $('view').innerHTML = `${back()}<div class="or-head"><div><h1>${esc(t('or_order'))} № ${esc(o.no)} ${badge(o.status)}</h1><p class="muted">${esc(t('or_k_' + o.kind))} · ${esc(route1(o))}</p></div></div><div class="or-cols"><div>
    <section class="card or-card"><dl class="or-dl"><dt>${esc(t('or_who'))}</dt><dd>${ps.map(p => `${esc(p.name)} <small>(${esc(p.from)} → ${esc(o.to)})</small>`).join('<br>')}</dd><dt>${esc(t('or_date'))}</dt><dd>${dmy(o.date)}</dd><dt>${esc(t('or_eff'))}</dt><dd>${dmy(o.effective)}</dd>${o.data.track ? `<dt>${esc(t('or_track'))}</dt><dd>${esc(t('or_t_' + o.data.track))}</dd>` : ''}
      ${o.cancel_note ? `<dt>${esc(t('or_cancel_why'))}</dt><dd>${esc(o.cancel_note)}</dd>` : ''}</dl>
      <div class="or-qr">${QR.svg(ORD.URLV + o.code, { ecl: 'M', border: 1 })}<div><b>${esc(ORD.fmtCode(o.code))}</b><a href="/verify/order/?c=${esc(o.code)}" target="_blank" rel="noopener">${esc(t('or_qr'))}</a></div></div></section>
    ${o.status !== 'cancelled' ? `<section class="card or-card"><h2>${esc(t('or_s3'))}</h2><p class="or-note info">${esc(t('or_basis_h'))}</p>
      ${parentFields(o)}${paperButtons('order')}${paperButtons('appl')}</section>` : ''}
    ${live ? `<section class="card or-card"><h2>${esc(t('or_s4'))}</h2><p>${esc(t('or_up_h'))}</p><div class="or-acts"><label class="btn or-file">${icon('upload', 17)} ${esc(t('or_up'))}<input type="file" id="oUp" accept="application/pdf,image/jpeg,image/png,image/webp"></label><small id="oPct" class="muted" role="status"></small></div></section>` : ''}
    ${o.scan ? `<section class="card or-card"><h2>${esc(t('or_s4'))}</h2><div class="or-acts"><button type="button" class="btn ghost" id="oScan">${icon('eye', 17)} ${esc(t('or_scan'))}</button></div>${o.status === 'signed' ? `<p class="or-note info">${esc(t('or_erp'))}</p>` : ''}</section>` : ''}
    ${o.status !== 'cancelled' ? `<div class="or-acts or-end">${live ? `<button type="button" class="btn ghost" id="oRe">${icon('edit', 16)} ${esc(t('or_reopen'))}</button>` : ''}<button type="button" class="btn ghost or-red" id="oCancel">${esc(t('or_cancel'))}</button></div>` : ''}</div>${lawCard()}</div>`;
  bindPapers(o);
  const name = fileName(o);
  if ($('oScan')) busy($('oScan'), async () => { const w = window.open('', '_blank'); try { const u = await signedUrl(o.scan); if (w) w.location = u; else location.href = u; } catch (e) { w?.close(); throw e; } });
  if ($('oRe')) busy($('oRe'), async () => { await call('ord_reopen', { p_id: o.id }); await route(); });
  if ($('oCancel')) $('oCancel').onclick = () => cancelDlg(o);
  if ($('oUp')) $('oUp').onchange = async (e) => {
    const f = e.target.files[0], el = e.target; if (!f) return;
    try {
      if (!/^(application\/pdf|image\/(jpeg|png|webp))$/.test(f.type) || f.size > 20 * 1048576) throw new Error('ord: file');
      if (o.effective > HOME.today) throw new Error('ord: early');
      if (!await ask(fill(t('or_up_ask'), { f: f.name, n: ps.length, c: o.to }), { danger: false, ok: t('or_up_yes') })) { el.value = ''; return; }
      el.disabled = true;
      const pic = f.type.startsWith('image/') ? await compressImage(f, 2200, 0.85) : f;
      const up = await r2Upload(pic, { purpose: 'student-docs', name: `${name}.${(pic.type.split('/')[1] || 'pdf').replace('jpeg', 'jpg')}`, onPct: (p) => { $('oPct').textContent = Math.round(p * 100) + '%'; } });
      let n; try { n = await call('ord_sign', { p_id: o.id, p_file: 'r2:' + up.id }); } catch (x) { filesApi({ action: 'delete', id: up.id }).catch(() => {}); throw x; }
      toast(fill(t('or_moved_n'), { n, c: o.to })); await route();
    } catch (x) { console.warn(x); toast(errText(x), 'err'); el.disabled = false; el.value = ''; if ($('oPct')) $('oPct').textContent = ''; }
  };
}
function cancelDlg(o) {
  const d = document.createElement('dialog');
  d.innerHTML = `<form novalidate><h2>${esc(t('or_cancel'))}: № ${esc(o.no)}</h2><p class="muted">${esc(t('or_cancel_h'))}</p><label for="cWhy">${esc(t('or_cancel_why'))}</label><textarea id="cWhy" maxlength="300" rows="3"></textarea>
    <div class="or-acts or-end"><button type="button" class="btn ghost" data-x>${esc(t('cancel'))}</button><button type="submit" class="btn or-redb">${esc(t('or_cancel'))}</button></div></form>`;
  document.body.appendChild(d); d.showModal(); d.addEventListener('close', () => d.remove());
  d.querySelector('[data-x]').onclick = () => d.close();
  d.querySelector('form').onsubmit = async (e) => { e.preventDefault(); const b = d.querySelector('[type=submit]'); b.disabled = true;
    try { await call('ord_cancel', { p_id: o.id, p_note: $('cWhy').value }); d.close(); await route(); } catch (x) { toast(errText(x), 'err'); b.disabled = false; } };
}
