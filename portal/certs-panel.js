/* ===== Certificate tracker · student panel (certs.html) =====
   Click a student's name: a side panel with everything about them in one place — field and required certificates,
   all 12 subjects, every certificate (number, dates, file, edit, delete), preparation groups and quick actions.
   The panel has its own link (?c=<class>&s=<student id>) to send to a colleague. Uses the globals of certs.js. */

let SP = null;
function spEl() {
  let el = $('sp');
  if (el) return el;
  el = document.createElement('aside');
  el.id = 'sp'; el.className = 'sp'; el.hidden = true; el.setAttribute('role', 'dialog'); el.setAttribute('aria-modal', 'false');
  const sh = document.createElement('div'); sh.id = 'spShade'; sh.className = 'sp-shade'; sh.hidden = true;
  sh.onclick = closePanel;
  document.body.append(sh, el);
  el.addEventListener('click', onPanelClick);
  return el;
}
function setLink(id) {
  const u = new URLSearchParams(location.search);
  if (id) u.set('s', id); else u.delete('s');
  history.replaceState(null, '', location.pathname + '?' + u.toString() + location.hash);
}
function closePanel() {
  if (!SP) return;
  $('sp').hidden = true; $('spShade').hidden = true; document.body.classList.remove('sp-open');
  const back = SP.from; SP = null; setLink(null);
  if (back && back.isConnected) back.focus();
}
function panelAfterLoad() {
  const id = new URLSearchParams(location.search).get('s');
  if (!id) return;
  const s = S.find(x => x.id === id);
  if (s) openPanel(s); else setLink(null);
}
const spSoon = (c) => c.valid_to && CERT.valid(c, CERT.today()) && c.valid_to <= CERT_SOON();
function openPanel(s) {
  if (!s) return;
  const el = spEl(), can = canS(s), now = CERT.today();
  SP = { s, from: (SP && SP.from) || document.activeElement };
  const pos = VIS.indexOf(s);
  setLink(s.id);
  const req = s.req ? Object.keys(s.req).sort((a, b) => CERT.COLS.indexOf(a) - CERT.COLS.indexOf(b)) : [];
  const all = s.all.slice().sort((a, b) => String(b.from || b.valid_to || '').localeCompare(String(a.from || a.valid_to || '')));
  const gs = []; Object.values(s.groups).forEach(l => l.forEach(g => { if (!gs.includes(g)) gs.push(g); }));
  const colOfC = (c) => (CERT.kind(c) === 'ielts' ? 'ielts' : CERT.kind(c) === 'sat' ? 'sat' : c.col);
  const certRow = (c) => {
    const r = CROW[c.id] || {}, ok = CERT.valid(c, now), soon = spSoon(c);
    const st = !c.valid_to ? '' : ok ? (soon ? `<em class="w">⚠ ${esc(t('ct_valid', { d: fmtD(c.valid_to) }))}</em>` : `<em>${esc(t('ct_valid', { d: fmtD(c.valid_to) }))}</em>`) : `<em class="x">${esc(t('ct_expired'))} · ${esc(fmtD(c.valid_to))}</em>`;
    const acts = (c.file && c.id ? `<button type="button" class="ct-ib" data-cfile="${c.id}" title="${esc(t('ca_file'))}" aria-label="${esc(t('ca_file'))}">${icon('download', 16)}</button>` : '') +
      (c.id && canCert(s, r) ? `<button type="button" class="ct-ib" data-cedit="${c.id}" data-k="${colOfC(c)}" title="${esc(t('sc_edit'))}" aria-label="${esc(t('sc_edit'))}">${icon('edit', 16)}</button>
        <button type="button" class="ct-ib dng" data-cdel="${c.id}" title="${esc(t('ct_del'))}" aria-label="${esc(t('ct_del'))}">${icon('trash', 16)}</button>` : '');
    return `<li class="${ok ? (soon ? 'soon' : '') : 'ex'}"><span class="sp-lv k-${CERT.kind(c)}">${esc(CERT.label(c))}</span>
      <div><b>${esc(CERT.kind(c) === 'nat' ? colName(c.col) : (CERT.kind(c) === 'sat' ? 'SAT' : 'IELTS'))}</b>
      <small>${esc([c.subject, r.cert_number, c.from ? t('sc_valid_from') + ': ' + fmtD(c.from) : ''].filter(Boolean).join(' · '))}</small>${st}</div><span class="sp-acts">${acts}</span></li>`;
  };
  const cell = (k) => `<button type="button" class="ct-c k-${s.st[k]}${s.req && s.req[k] ? ' need' : ''}${soonCert(s, k) ? ' soon' : ''}" data-spk="${k}" title="${esc(colName(k) + ': ' + t('ct_s_' + s.st[k]))}">
      <span class="sp-cn">${esc(colShort(k))}</span><span>${cellTxt(s, k) || '·'}</span></button>`;
  const nextExam = Object.entries(s.tracks).filter(([, tr]) => tr.status === 'registered' && tr.exam_date && tr.exam_date >= now).sort((a, b) => a[1].exam_date.localeCompare(b[1].exam_date))[0];
  const missing = req.filter(k => s.st[k] !== 'g');
  el.innerHTML = `
    <header class="sp-h"><div><small>${esc(s.cls)}${pos >= 0 ? ` · ${pos + 1}/${VIS.length}` : ''}</small><h2 id="spT">${esc(s.name)}</h2></div>
      <span class="sp-nav"><button type="button" class="ct-ib" data-sp="prev" aria-label="${esc(t('pn_prev'))}" title="${esc(t('pn_prev'))} (←)"${pos > 0 ? '' : ' disabled'}>‹</button><button type="button" class="ct-ib" data-sp="next" aria-label="${esc(t('pn_next_st'))}" title="${esc(t('pn_next_st'))} (→)"${pos >= 0 && pos < VIS.length - 1 ? '' : ' disabled'}>›</button></span>
      <button type="button" class="ct-ib sp-x" data-sp="close" aria-label="${esc(t('ga_close'))}">${icon('x', 20)}</button></header>
    <div class="sp-b">
      <div class="sp-ks"><div><b>${s.cnt}</b><span>${esc(t('k_valid_short'))}</span></div>
        <div><b>${s.req ? s.got + '/' + s.need : '—'}</b><span>${esc(t('ct_req_done'))}</span></div>
        <div><b>${nextExam ? esc(fmtD(nextExam[1].exam_date).slice(0, 5)) : '—'}</b><span>${esc(nextExam ? t('pn_next', { s: colName(nextExam[0]) }) : t('pn_noexam'))}</span></div></div>
      <section><h3>${icon('flag', 16)} ${esc(t('ct_field'))}</h3>
        ${s.req ? `<p class="sp-f">${esc(fieldText(s))}</p><div class="sp-bar"><i style="width:${Math.round(s.got / (s.need || 1) * 100)}%"></i></div>
          ${missing.length ? `<p class="muted small">${esc(t('pn_missing', { s: missing.map(colName).join(', ') }))}</p>` : `<p class="sp-ok">${icon('check', 15)} ${esc(t('pn_alldone'))}</p>`}`
          : `<p class="muted small">${esc(t('ct_choose'))}</p>`}
        ${can ? `<button type="button" class="btn ghost sm" data-sp="field">${icon('flag', 15)} ${esc(s.req ? t('pn_change_field') : t('ct_choose'))}</button>` : ''}</section>
      ${typeof dtmPanel === 'function' ? dtmPanel(s) : ''}
      <section><h3>${icon('grad', 16)} ${esc(t('pn_subjects'))}</h3><div class="sp-grid">${CERT.COLS.map(cell).join('')}</div>
        <p class="muted small">${esc(t('pn_tap_cell'))}</p></section>
      <section><h3>${icon('award', 16)} ${esc(t('ct_h_cert'))} <em class="sp-n">${all.length}</em></h3>
        ${all.length ? `<ul class="sp-cl">${all.map(certRow).join('')}</ul>` : `<p class="muted small">${esc(t('ct_nocert'))}</p>`}
        ${can ? `<div class="sp-add"><select id="spAddK" aria-label="${esc(t('ct_subject'))}">${CERT.COLS.map(k => `<option value="${k}"${k === (missing[0] || 'ma') ? ' selected' : ''}>${esc(colName(k))}</option>`).join('')}</select>
          <button type="button" class="btn sm" data-sp="add">${icon('plus', 15)} ${esc(t('sc_add'))}</button></div>` : ''}</section>
      ${gs.length ? `<section><h3>${icon('calendar', 16)} ${esc(t('cg_tab_groups'))}</h3><ul class="sp-gl">${gs.map(g => `<li><b>${esc(g.title)}</b>
        <small>${esc([colName(g.subject), CERT.schedule(g, typeof dayNames === 'function' ? dayNames() : ['1', '2', '3', '4', '5', '6', '7']), g.room, g.teacher ? tName(g.teacher) : g.tutor].filter(Boolean).join(' · '))}</small></li>`).join('')}</ul></section>` : ''}
      <p class="sp-links"><a href="student.html?id=${encodeURIComponent(s.id)}">${icon('user', 15)} ${esc(t('pn_record'))} →</a>
        <button type="button" class="ct-freset" data-sp="print">${icon('file', 15)} ${esc(t('ps_btn'))}</button>
        <button type="button" class="ct-freset" data-sp="copy">${icon('paste', 15)} ${esc(t('pn_copy'))}</button></p>
    </div>`;
  el.setAttribute('aria-labelledby', 'spT');
  el.hidden = false; $('spShade').hidden = false; document.body.classList.add('sp-open');
  el.querySelector('.sp-x').focus();
}
async function onPanelClick(e) {
  if (!SP) return;
  const s = SP.s, b = e.target.closest('button'); if (!b) return;
  const a = b.dataset.sp;
  if (a === 'close') return closePanel();
  if (a === 'prev' || a === 'next') return stepPanel(a === 'next' ? 1 : -1);
  if (a === 'field') return fieldDialog(s);
  if (a === 'add') { CAN = canS(s); return openCertAdd(s, $('spAddK').value); }
  if (a === 'print') return printSheet(s);
  if (a === 'dtm') { closePanel(); return showTab('d'); }
  if (a === 'copy') {
    try { await navigator.clipboard.writeText(location.href); toast(t('pn_copied')); } catch { toast(location.href); }
    return;
  }
  if (b.dataset.spk) return cellDialog(s, b.dataset.spk);
  if (b.dataset.cedit) { CAN = canS(s); return openCertAdd(s, b.dataset.k, CROW[b.dataset.cedit]); }
  if (b.dataset.cdel) return delCert(+b.dataset.cdel);
  if (b.dataset.cfile) {
    const w = window.open('', '_blank'); b.disabled = true;
    try { const j = await filesApi({ action: 'cert-download', cert_id: Number(b.dataset.cfile) }); if (w) w.location.href = j.url; else location.href = j.url; }
    catch { if (w) w.close(); toast(t('sp_cert_pdf_err'), 'err'); }
    finally { b.disabled = false; }
  }
}
function stepPanel(d) {
  if (!SP) return;
  const i = VIS.indexOf(SP.s), to = VIS[i + d];
  if (i >= 0 && to) { openPanel(to); const b = $('sp').querySelector(`[data-sp="${d > 0 ? 'next' : 'prev'}"]`); if (b && !b.disabled) b.focus(); }
}
document.addEventListener('keydown', (e) => {
  if (!SP || document.querySelector('dialog[open]') || (e.key !== 'ArrowLeft' && e.key !== 'ArrowRight')) return;
  const a = document.activeElement; if (a && /^(INPUT|TEXTAREA|SELECT)$/.test(a.tagName)) return;
  e.preventDefault(); stepPanel(e.key === 'ArrowRight' ? 1 : -1);
});
document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && SP && !document.querySelector('dialog[open]')) { e.preventDefault(); closePanel(); } });

/* ---------- one A4 page about one student, for parents (in the portal's language) ---------- */
function printSheet(s) {
  let el = $('psheet');
  if (!el) { el = document.createElement('div'); el.id = 'psheet'; document.body.appendChild(el); }
  el.className = 'psheet';
  const now = CERT.today(), req = s.req ? Object.keys(s.req).sort((a, b) => CERT.COLS.indexOf(a) - CERT.COLS.indexOf(b)) : [];
  const all = s.all.slice().sort((a, b) => String(b.from || '').localeCompare(String(a.from || '')));
  const gs = []; Object.values(s.groups).forEach(l => l.forEach(g => { if (!gs.includes(g)) gs.push(g); }));
  const exams = Object.entries(s.tracks).filter(([, tr]) => tr.status === 'registered' && tr.exam_date && tr.exam_date >= now);
  const stTxt = (k) => t('ct_s_' + s.st[k]) + (s.st[k] === 'g' ? ' · ' + CERT.label(CERT.best(s.certs[k], now)) : s.st[k] === 'b' && s.tracks[k].exam_date ? ' · ' + fmtD(s.tracks[k].exam_date) : '');
  el.innerHTML = `<header><b>Kegeyli rayonı qánigelestirilgen mektebi</b><h1>${esc(t('ps_title'))}</h1>
      <p><b>${esc(s.name)}</b> · ${esc(s.cls)} · ${esc(fmtD(localDay()))}</p></header>
    <h2>${esc(t('ct_field'))}</h2>
    ${s.req ? `<p>${esc(fieldText(s))} — ${esc(t('mc_done_p', { a: s.got, b: s.need }))}</p>
      <table><thead><tr><th>${esc(t('ct_subject'))}</th><th>${esc(t('ct_state'))}</th></tr></thead><tbody>${req.map(k => `<tr data-st="${s.st[k]}"><td>${esc(colName(k))}</td><td>${esc(stTxt(k))}</td></tr>`).join('')}</tbody></table>`
      : `<p>${esc(t('ps_nofield'))}</p>`}
    ${typeof dtmPrint === 'function' ? dtmPrint(s) : ''}
    <h2>${esc(t('ct_h_cert'))} (${all.length})</h2>
    ${all.length ? `<table><thead><tr><th>${esc(t('ct_subject'))}</th><th>${esc(t('sp_cert_level'))}</th><th>${esc(t('sp_cert_no'))}</th><th>${esc(t('sc_valid_from'))}</th><th>${esc(t('sc_valid_to'))}</th></tr></thead><tbody>
      ${all.map(c => `<tr${CERT.valid(c, now) ? '' : ' class="ex"'}><td>${esc(c.subject || '')}</td><td><b>${esc(CERT.label(c))}</b></td><td>${esc((CROW[c.id] || {}).cert_number || '')}</td><td>${esc(fmtD(c.from))}</td><td>${esc(fmtD(c.valid_to))}${CERT.valid(c, now) ? '' : ' (' + esc(t('ct_expired')) + ')'}</td></tr>`).join('')}</tbody></table>` : `<p>${esc(t('ct_nocert'))}</p>`}
    ${exams.length ? `<h2>${esc(t('ps_exams'))}</h2><ul>${exams.map(([k, tr]) => `<li>${esc(colName(k))}: <b>${esc(fmtD(tr.exam_date))}</b></li>`).join('')}</ul>` : ''}
    ${gs.length ? `<h2>${esc(t('cg_tab_groups'))}</h2><ul>${gs.map(g => `<li><b>${esc(g.title)}</b> — ${esc([CERT.schedule(g, typeof dayNames === 'function' ? dayNames() : []), g.room, g.teacher ? tName(g.teacher) : g.tutor].filter(Boolean).join(' · '))}</li>`).join('')}</ul>` : ''}
    <p class="ps-note">${esc(t('ps_note'))}</p>
    <footer><span>${esc(t('ps_sign'))} ____________________</span><span>${esc(t('ps_parent'))} ____________________</span></footer>`;
  document.body.classList.add('ps-printing');
  setTimeout(() => window.print(), 30);
}
addEventListener('afterprint', () => document.body.classList.remove('ps-printing'));
