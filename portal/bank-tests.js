// Test builder: tab "Tests" of bank.html, admins only (sql/111). Loaded before bank.js and uses its helpers (rpc, esc, errText, refresh). Papers: bank-paper.js (BP).
let XF = null, CLS = null;
async function viewTests() {
  const id = +(location.hash.split('/')[1] || 0); if (id) return /\/scan$/.test(location.hash) ? viewScan(id) : viewTest(id);
  const R = await rpc('qx_list');
  $('acts').innerHTML = `<button type="button" class="btn" id="xNew">${icon('plus', 16)} ${esc(t('qb_x_new'))}</button>`; $('xNew').onclick = () => newTest().catch(e => toast(errText(e), 'err'));
  $('view').innerHTML = R.length ? `<div class="card">${R.map(x => `<a class="qb-row qb-xrow" href="#tests/${x.id}"><span><b>${esc(x.title)}</b><small class="muted">${esc(fmtDate(x.held_on))} · ${esc(x.classes || '')} · ${esc(x.parts.map(p => t('qb_p_' + p)).join(', '))}</small></span><span class="qb-xn">${esc(t('qb_x_st', { n: x.students }))}</span></a>`).join('')}</div>`
    : `<div class="card">${emptyState('quiz', t('qb_x_none'))}<p class="qb-center muted">${esc(t('qb_x_none_p'))}</p></div>`;
  hydrateIcons($('view'));
}
const sumLine = (parts) => t('qb_x_sum', { q: BP.total(parts), m: BP.minutes(parts), p: BP.num(BP.maxPts(parts)) });
const grpName = (g) => [[g.b1, g.b2].filter(Boolean).map(sName).join(' + '), lName(g.lang)].filter(Boolean).join(' · ');
async function newTest() {
  if (!CLS) { const { data, error } = await sb.from('classes').select('id, name, grade, letter, year_id').order('grade').order('letter'); if (error) throw error;
    const yr = (data || []).map(c => c.year_id).sort().pop(); CLS = (data || []).filter(c => c.year_id === yr && c.grade >= 9); }
  const d0 = new Date(Date.now() + 5 * 36e5).toISOString().slice(0, 10);   // Tashkent day
  XF = { classes: [], parts: ['mam'], lang: 'uz', ok: false };
  const d = document.createElement('dialog'); d.className = 'qb-dlg qb-xdlg';
  d.innerHTML = `<form novalidate><h2>${esc(t('qb_x_new'))}</h2><div class="qb-f2"><label>${esc(t('qb_x_title'))}<input name="nm" maxlength="120" value="${esc(t('qb_x_title_d'))}"></label><label>${esc(t('qb_x_date'))}<input name="dt" type="date" value="${d0}"></label></div>
    <fieldset><legend>${esc(t('qb_x_classes'))}</legend><div class="qb-chips">${CLS.map(c => `<button type="button" class="chip" data-c="${c.id}" aria-pressed="false">${esc(c.name)}</button>`).join('')}</div></fieldset>
    <fieldset><legend>${esc(t('qb_x_parts'))}</legend><div class="qb-chips">${BP.ORDER.map(p => `<button type="button" class="chip${p === 'mam' ? ' on' : ''}" data-p="${p}" aria-pressed="${p === 'mam'}">${esc(t('qb_p_' + p))}</button>`).join('')}</div></fieldset>
    <div class="qb-f2 even"><label>${esc(t('qb_x_lang'))}<select name="lg"><option value="">${esc(t('qb_x_own'))}</option>${['uz', 'kaa', 'ru'].map(l => `<option value="${l}"${l === 'uz' ? ' selected' : ''}>${esc(lName(l))}</option>`).join('')}</select></label>
      <label>${esc(t('qb_x_vers'))}<select name="vr">${[1, 2, 3, 4, 5, 6].map(n => `<option${n === 4 ? ' selected' : ''}>${n}</option>`).join('')}</select><small class="muted">${esc(t('qb_x_vers_p'))}</small></label></div>
    <div id="xLook" aria-live="polite"></div><p class="ask-err" hidden></p><div class="dlg-actions"><button type="button" class="btn ghost" data-close>${esc(t('cancel'))}</button><button class="btn" data-ok disabled>${esc(t('qb_x_make'))}</button></div></form>`;
  document.body.appendChild(d); d.addEventListener('close', () => d.remove()); d.querySelector('[data-close]').onclick = () => d.close();
  const f = d.querySelector('form'), E = f.elements, ok = d.querySelector('[data-ok]'), er = d.querySelector('.ask-err'); let seq = 0;
  const look = async () => {
    const my = ++seq, box = d.querySelector('#xLook'); ok.disabled = true; er.hidden = true; XF.lang = E.lg.value;
    if (!XF.classes.length || !XF.parts.length) { box.innerHTML = `<p class="qb-note">${esc(t('qb_x_pick'))}</p>`; return; }
    try {
      const r = await rpc('qx_check', { p_classes: XF.classes, p_parts: XF.parts, p_lang: XF.lang || null }); if (my !== seq) return;
      const miss = r.need.filter(n => n.ready < n.places || n.planned !== n.places), few = r.ok && r.least < +E.vr.value;
      box.innerHTML = `<div class="qb-look"><p><b>${esc(t('qb_x_st', { n: r.students }))}</b> · ${esc(sumLine(XF.parts))}</p>${r.groups.length > 1 || r.groups.some(g => g.b1 || g.b2) ? `<ul>${r.groups.map(g => `<li>${esc(grpName(g))}: ${g.n}</li>`).join('')}</ul>` : ''}</div>
        ${miss.length ? `<div class="qb-fixn col"><b>${esc(t('qb_x_miss'))}</b>${miss.map(n => `<span>${esc(t('qb_p_' + n.part))}${n.level === 'b' ? ': ' + esc(sName(n.subject)) : ''}, ${esc(lName(n.lang))}: ${esc(t('qb_x_miss1', { a: n.ready, b: n.places }))}</span>`).join('')}</div>` : ''}
        ${few ? `<p class="qb-note">${esc(t('qb_x_few', { n: r.least }))}</p>` : ''}
        ${r.out.length ? `<details class="qb-out"><summary>${esc(t('qb_x_out', { n: r.out.length }))}</summary><p class="muted small">${esc(t('qb_x_fixplan'))}</p>${r.out.map(o => `<div>${esc(o.name)} · ${esc(o.class)} <span class="muted">${esc(t('qb_x_w_' + o.why))}</span></div>`).join('')}</details>` : ''}`;
      ok.disabled = !r.ok;
    } catch (e) { if (my === seq) { er.textContent = errText(e); er.hidden = false; } }
  };
  const tog = (list, v, b) => { const i = list.indexOf(v); i < 0 ? list.push(v) : list.splice(i, 1); b.classList.toggle('on', i < 0); b.setAttribute('aria-pressed', i < 0); look(); };
  d.querySelectorAll('[data-c]').forEach(b => { b.onclick = () => tog(XF.classes, +b.dataset.c, b); }); d.querySelectorAll('[data-p]').forEach(b => { b.onclick = () => tog(XF.parts, b.dataset.p, b); });
  E.lg.onchange = look; E.vr.onchange = look;
  f.onsubmit = async (e) => { e.preventDefault(); if (ok.disabled) return; if (E.nm.value.trim().length < 3 || !E.dt.value) { er.textContent = t('qb_e_fields'); er.hidden = false; return; } ok.disabled = true;
    try { const id = await rpc('qx_make', { p_title: E.nm.value.trim(), p_date: E.dt.value, p_classes: XF.classes, p_parts: BP.ORDER.filter(p => XF.parts.includes(p)), p_lang: XF.lang || null, p_versions: +E.vr.value }); d.close(); toast(t('saved')); location.hash = '#tests/' + id; }
    catch (x) { er.textContent = errText(x); er.hidden = false; ok.disabled = false; } };
  d.showModal(); look();
}
async function viewTest(id) {
  const D = await rpc('qx_get', { p_id: id }); if (!D || !D.exam) { location.hash = '#tests'; return; }
  const got = (await rpc('qx_results_list', { p_exam: id })).length;
  const e = D.exam, B = D.booklets || [], S = D.sheets || []; D.sheets = S; D.booklets = B;
  const item = (ic, h, p, k, extra = '') => `<div class="qb-row"><span class="qb-xi">${icon(ic, 20)}</span><span><b>${h}</b><small class="muted">${p}</small></span>${extra}<button type="button" class="btn sm" data-open="${k}">${esc(t('qb_x_open'))}</button></div>`;
  $('view').innerHTML = `<a class="qb-backl" href="#tests">${icon('arrowLeft', 15)} ${esc(t('qb_x_back'))}</a>
    <div class="card"><h2>${esc(e.title)}</h2><p class="muted">${esc(fmtDate(e.held_on))} · ${esc(t('qb_x_st', { n: S.length }))} · ${esc(sumLine(e.parts))}<br>${esc(e.parts.map(p => t('qb_p_' + p)).join(', '))}</p></div>
    <div class="card mt"><h2>${esc(t('qb_x_print_t'))}</h2>
      ${B.map((b, i) => item('book', esc(t('qb_x_book', { n: b.no })), esc([grpName(b), t('qb_x_copies', { n: b.students })].filter(Boolean).join(' · ')), 'b' + i)).join('')}
      ${item('idcard', esc(t('qb_x_sheets')), esc(t('qb_x_sheets_p', { n: S.length })), 'sheets')}${item('users', esc(t('qb_x_seats')), esc(t('qb_x_seats_p')), 'seats')}${item('shield', esc(t('qb_x_keys')), esc(t('qb_x_secret')), 'keys')}</div>
    <div class="card mt"><h2>${esc(t('qb_r_title'))}</h2><div class="qb-row"><span class="qb-xi">${icon('camera', 20)}</span><span><b>${esc(t('qb_r_of', { a: got, b: S.length }))}</b><small class="muted">${esc(t('qb_r_title_p'))}</small></span><a class="btn sm" href="#tests/${id}/scan">${esc(t('qb_x_open'))}</a></div></div>
    <p class="qb-center"><button type="button" class="btn ghost danger" id="xDel">${esc(t('qb_x_del'))}</button></p>`;
  $('view').querySelectorAll('[data-open]').forEach(b => { b.onclick = () => { const k = b.dataset.open; (k[0] === 'b' ? BP.open('booklet', { ...D, one: B[+k.slice(1)] }, t) : BP.open(k, D, t)).catch(x => toast(errText(x), 'err')); }; });
  $('xDel').onclick = async () => { if (!(await ask((got ? t('qb_r_del_all', { n: got }) + ' ' : '') + t('qb_x_del_q'), { danger: true }))) return; try { await rpc('qx_delete', { p_id: id }); toast(t('saved')); location.hash = '#tests'; } catch (x) { toast(errText(x), 'err'); } };
  hydrateIcons($('view'));
}
