// Scanning and results of a paper test: #tests/<id>/scan in bank.html, admins only (sql/112). Loaded before bank.js and uses its helpers.
// Photos are read on this device (bank-scan-worker.js) and never leave it: only the letters go to the database, which works out the points.
// A sheet is saved by itself when every mark is clear; otherwise the unclear questions are shown and a person decides.
// API: the database functions; dtm.html (tests of other schools, sql/117) swaps in its own gx_* set and lets the teacher write names.
const SC_QX = { get: 'qx_get', list: 'qx_results_list', save: 'qx_save_result', del: 'qx_result_delete', arg: 'p_exam', back: (id) => '#tests/' + id, name: null };
const SC = { api: SC_QX, id: 0, D: null, res: new Map(), scans: [], n: 0, busy: Promise.resolve(), worker: null, wait: new Map(), left: 0 };
const ABCD = 'ABCD', scV = (document.currentScript?.src.split('v=')[1]) || '';
const scSheet = (code) => SC.D.sheets.find(s => s.code === code), scBook = (no) => SC.D.booklets.find(b => b.no === no);
const scParts = () => BP.ORDER.filter(p => SC.D.exam.parts.includes(p)), scOwn = (s) => BP.ORDER.filter(p => (s.parts || SC.D.exam.parts).includes(p)), scMax = () => BP.maxPts(scParts());
const scKey = (no) => { const k = {}; (scBook(no)?.items || []).forEach(i => { k[i.n] = ABCD[i.a]; }); return k; };
// questions cancelled after the test (sql/114, item.v): right for everybody, whatever was marked
const scVoid = (no) => new Set((scBook(no)?.items || []).filter(i => i.v).map(i => i.n));
const scName = (s) => !s ? '' : s.name ? `${esc(s.name)} <span class="muted">${esc(s.class)}</span>` : `${esc(t('qb_r_seat', { n: s.seat }))} <span class="muted">${s.code}</span>`;
const cOf = (s) => typeof BC === 'undefined' ? 0 : BC.of(s);

function scRead(buf, w, h) {
  if (!SC.worker) {
    SC.worker = new Worker('bank-scan-worker.js?v=' + scV);
    SC.worker.onmessage = (e) => { SC.wait.get(e.data.id)?.(e.data.r); SC.wait.delete(e.data.id); };
    SC.worker.onerror = (e) => { e.preventDefault?.(); SC.wait.forEach(f => f({ error: 'reader' })); SC.wait.clear(); SC.worker.terminate(); SC.worker = null; };
  }
  return new Promise(r => { const id = ++SC.n; SC.wait.set(id, r); SC.worker.postMessage({ id, buf, w, h }, [buf]); });
}
// one photo: read, keep a small copy for looking, cut out the unclear questions
async function scPhoto(file, id) {
  if (id !== SC.id) return;   // another test was opened meanwhile
  const o = { k: ++SC.n, file: file.name, state: 'read', ask: [] }; SC.scans.unshift(o); scDraw();
  try {
    const im = await createImageBitmap(file, { imageOrientation: 'from-image' }), q = Math.min(1, 4000 / Math.max(im.width, im.height)), c = document.createElement('canvas');
    c.width = Math.round(im.width * q); c.height = Math.round(im.height * q); const x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(im, 0, 0, c.width, c.height); im.close?.();
    const r = await scRead(x.getImageData(0, 0, c.width, c.height).data.buffer, c.width, c.height);
    if (id !== SC.id) return;
    if (r.error) { o.state = 'bad'; o.why = r.error; if (r.code) o.code = r.code; return; }
    const s = scSheet(r.code); o.code = r.code; o.small = r.small;
    if (!s || s.booklet !== r.booklet) { o.state = 'bad'; o.why = 'other'; return; }
    // the same sheet again: the newer photo counts
    SC.scans = SC.scans.filter(y => y === o || y.code !== r.code || y.state === 'bad');
    const key = scKey(s.booklet), z = Math.min(1, 1400 / Math.max(c.width, c.height)), m = document.createElement('canvas'); m.width = c.width * z; m.height = c.height * z; m.getContext('2d').drawImage(c, 0, 0, m.width, m.height);
    o.img = await new Promise(f => m.toBlob(b => f(b && URL.createObjectURL(b)), 'image/jpeg', .8));
    o.size = [m.width, m.height]; o.px = r.rows.map(y => y.px.map(p => [p[0] * z, p[1] * z])); o.R = Math.max(4, r.pxmm * z * 2.9);
    o.ans = r.rows.map(y => key[y.n] && y.a ? y.a : '-'); o.fixed = [];
    o.ask = r.rows.filter(y => key[y.n] && y.strip).map(y => ({ n: y.n, two: y.st === 'double', pic: scCut(c, y.strip) }));
    if (o.ask.length) o.state = 'ask'; else await scSave(o);
  } catch (e) { console.warn(e); o.state = 'bad'; o.why = 'photo'; } finally { if (id === SC.id) { SC.left--; scDraw(); } }
}
function scCut(c, [a, b, e]) {   // the strip of one question, made straight
  const W = 360, G = 79, z = document.createElement('canvas'); z.width = W; z.height = G; const x = z.getContext('2d'), A = (b[0] - a[0]) / W, B = (b[1] - a[1]) / W, C = (e[0] - a[0]) / G, D = (e[1] - a[1]) / G, d = A * D - B * C;
  x.setTransform(D / d, -B / d, -C / d, A / d, (C * a[1] - D * a[0]) / d, (B * a[0] - A * a[1]) / d); x.drawImage(c, 0, 0); return z.toDataURL('image/jpeg', .85);
}
async function scSave(o, replace = false) {
  const s = scSheet(o.code); o.state = 'save'; scDraw();
  try {
    const r = await rpc(SC.api.save, { [SC.api.arg]: SC.id, p_code: o.code, p_booklet: s.booklet, p_answers: o.ans.join(''), p_fixed: o.fixed, p_replace: replace });
    o.points = r.points; o.state = r.state === 'differs' ? 'differs' : 'ok'; o.same = r.state === 'same'; if (r.state === 'differs') o.now = r.new;
    if (r.state === 'saved') SC.res.set(o.code, { code: o.code, answers: o.ans.join(''), fixed: o.fixed, rights: r.rights, points: r.points });
  } catch (e) { o.state = 'fail'; o.err = errText(e); }
}
const scAdd = (files) => { const id = SC.id, l = [...files].filter(f => f.type.startsWith('image/') || /\.(jpe?g|png|heic|webp)$/i.test(f.name)); SC.left += l.length; l.forEach(f => { SC.busy = SC.busy.then(() => scPhoto(f, id)); }); };
const scOpen = () => SC.scans.some(o => ['read', 'ask', 'save', 'fail', 'differs'].includes(o.state)) || SC.left > 0;
window.addEventListener('beforeunload', (e) => { if (scOpen()) { e.preventDefault(); e.returnValue = ''; } });

async function viewScan(id) {
  const h = location.hash, A = SC.api, [D, R] = await Promise.all([rpc(A.get, { p_id: id }), rpc(A.list, { [A.arg]: id })]); if (location.hash !== h) return;   // another page was opened meanwhile
  if (!D || !D.exam) { location.hash = A.back(0); return; }
  D.sheets = D.sheets || []; D.booklets = D.booklets || [];
  if (SC.id !== id) { SC.scans.forEach(o => o.img && URL.revokeObjectURL(o.img)); SC.scans = []; SC.left = 0; SC.busy = Promise.resolve(); }
  SC.id = id; SC.D = D; SC.res = new Map(R.map(r => [r.code, r]));
  $('view').innerHTML = `<a class="qb-backl" href="${A.back(id)}">${icon('arrowLeft', 15)} ${esc(D.exam.title)}</a>
    <div class="card qb-drop" id="scDrop"><h2>${esc(t('qb_r_scan'))}</h2><p class="muted">${esc(t('qb_r_tip'))}</p>
      <div class="qb-chips"><label class="btn qb-file">${icon('camera', 17)} ${esc(t('qb_r_cam'))}<input type="file" id="scCam" accept="image/*" capture="environment"></label><label class="btn ghost qb-file">${icon('image', 17)} ${esc(t('qb_r_pick'))}<input type="file" id="scPick" accept="image/*" multiple></label></div>
      <p class="small muted">${esc(t('qb_r_priv'))}</p></div>
    <div id="scList" aria-live="polite"></div><div class="card mt" id="scRes"></div>`;
  for (const k of ['scCam', 'scPick']) $(k).onchange = (e) => { scAdd(e.target.files); e.target.value = ''; };
  const dr = $('scDrop'); dr.ondragover = (e) => { e.preventDefault(); dr.classList.add('on'); }; dr.ondragleave = () => dr.classList.remove('on'); dr.ondrop = (e) => { e.preventDefault(); dr.classList.remove('on'); scAdd(e.dataTransfer.files); };
  scDraw();
}
function scDraw() {
  const L = $('scList'); if (!L) return;
  // what waits for a person stays on top; of the finished ones only the last 5 (all of them are in the table below)
  const rank = { ask: 0, differs: 0, fail: 0, bad: 1, read: 2, save: 2, ok: 3 }, list = [...SC.scans].sort((a, b) => rank[a.state] - rank[b.state] || b.k - a.k), done = list.filter(o => o.state === 'ok'), ico = (n) => icon(n, 18);
  L.innerHTML = (list.some(o => o.state === 'ask') ? `<p class="qb-note mt">${ico('eye')} <span>${esc(t('qb_r_ask_p'))}</span></p>` : '') + list.filter(o => o.state !== 'ok').map(o => {
    const s = o.code && scSheet(o.code), btn = (a, l, g = '') => `<button type="button" class="btn sm ${g}" data-a="${a}" data-k="${o.k}">${esc(t(l))}</button>`;
    if (o.state === 'read' || o.state === 'save') return `<div class="card qb-sc"><p>${ico('clock')} <span>${s ? scName(s) : esc(o.file)}: ${esc(t(o.state === 'read' ? 'qb_r_reading' : 'qb_r_saving'))}</span></p></div>`;
    if (o.state === 'bad') return `<div class="card qb-sc s-bad"><p>${ico('alert')} <span><b>${s ? scName(s) : esc(o.file)}</b><br>${esc(t('qb_r_b_' + o.why))}</span></p><div class="qb-chips">${s ? btn('hand', 'qb_r_hand', 'ghost') : ''}${btn('drop', 'qb_r_hide', 'ghost')}</div></div>`;
    if (o.state === 'fail') return `<div class="card qb-sc s-bad"><p>${ico('alert')} <span><b>${scName(s)}</b><br>${esc(t('qb_r_notsaved'))} ${esc(o.err)}</span></p><div class="qb-chips">${btn('again', 'qb_r_again')}</div></div>`;
    if (o.state === 'differs') return `<div class="card qb-sc s-wait"><p>${ico('alert')} <span><b>${scName(s)}</b><br>${esc(t('qb_r_differs', { a: BP.num(+o.points + cOf(s)), b: BP.num(+o.now + cOf(s)) }))}</span></p><div class="qb-chips">${btn('look', 'qb_r_look', 'ghost')}${btn('drop', 'qb_r_keep', 'ghost')}${btn('repl', 'qb_r_repl')}</div></div>`;
    return `<div class="card qb-sc s-wait"><p>${ico('eye')} <span><b>${scName(s)}</b><br>${esc(t('qb_r_ask', { n: o.ask.filter(q => !q.done).length }))}${o.small ? ' ' + esc(t('qb_r_small')) : ''}</span></p>${o.ask.map(q => `<div class="qb-ask${q.done ? ' q-done' : ''}"><b>${q.n}</b><img src="${q.pic}" alt="${esc(t('qb_r_mark', { n: q.n }))}" width="180" height="40"><span class="qb-abcd" role="group" aria-label="${esc(t('qb_r_mark', { n: q.n }))}">${[...ABCD, '-'].map(a => `<button type="button" data-k="${o.k}" data-n="${q.n}" data-v="${a}" aria-pressed="${!!q.done && o.ans[q.n - 1] === a}">${a === '-' ? esc(t('qb_r_none')) : a}</button>`).join('')}</span></div>`).join('')}</div>`;
  }).join('') + (done.length ? `<div class="card qb-sc s-ok"><p>${ico('check')} <span><b>${esc(t('qb_r_done', { n: done.length }))}</b></span></p>${done.slice(0, 5).map(o => `<button type="button" class="qb-okr" data-a="look" data-k="${o.k}"><span>${scName(scSheet(o.code))}</span>${o.small ? `<small>${esc(t('qb_r_small'))}</small>` : ''}<b>${BP.num(+o.points + cOf(scSheet(o.code)))}</b></button>`).join('')}</div>` : '');
  L.onclick = async (e) => {
    const b = e.target.closest('button[data-k]'), o = b && SC.scans.find(x => x.k === +b.dataset.k); if (!o) return;
    const gone = () => { SC.scans = SC.scans.filter(x => x !== o); if (o.img) URL.revokeObjectURL(o.img); scDraw(); };
    if (b.dataset.v) { const n = +b.dataset.n, q = o.ask.find(x => x.n === n); o.ans[n - 1] = b.dataset.v; q.done = true; if (!o.fixed.includes(n)) o.fixed.push(n); if (o.ask.every(x => x.done)) await scSave(o); scDraw();
      document.querySelector(`#scList .qb-ask:not(.q-done) button[data-k="${o.k}"]`)?.focus({ preventScroll: true }); return; }
    if (b.dataset.a === 'drop') gone(); else if (b.dataset.a === 'again') { await scSave(o); scDraw(); } else if (b.dataset.a === 'repl') { await scSave(o, true); scDraw(); }
    else scEdit(o.code, b.dataset.a === 'look' ? o : null, b.dataset.a === 'hand' ? gone : null);
  };
  hydrateIcons(L); scTable();
}
// results: everybody of the test, best first, then those without a result. all = test + certificates; a student with nothing to sit is ready at once
const scCert = () => SC.D.sheets.some(s => cOf(s) > 0);
function scRows() { return SC.D.sheets.map(s => { const r = SC.res.get(s.code), c = cOf(s), test = r ? +r.points : 0, ready = !!r || !s.booklet; return { s, r, c, test, ready, all: ready ? test + c : 0 }; })
  .sort((a, b) => b.ready - a.ready || b.all - a.all || a.s.seat - b.s.seat); }
function scTable() {
  const P = scParts(), rows = scRows(), got = rows.filter(x => x.ready), gs = got.filter(x => !x.s.who), avg = gs.length ? gs.reduce((s, x) => s + x.all, 0) / gs.length : 0, C = scCert();   // staff and guests (s.who, sql/181) stay out of the average
  const cell = ({ s, r }, p) => { const c = s.certs?.[p]; return c?.s ? `<td class="crt" title="${esc(c.l)}">${BP.num(c.p)}<small>${esc(t('qb_c_tag'))}</small></td>` : !r ? '<td class="muted">—</td>'
    : `<td${c ? ` title="${esc(t('qb_c_would', { n: BP.num(c.p), c: c.l }))}"` : ''}>${r.rights[p] ?? 0}<small>/${BP.COUNT[p]}</small>${c && +c.p > (r.rights[p] || 0) * BP.PTS[p] ? '<sup>*</sup>' : ''}</td>`; };
  const star = rows.some(x => x.r && Object.entries(x.s.certs || {}).some(([p, c]) => !c.s && +c.p > (x.r.rights[p] || 0) * BP.PTS[p]));
  $('scRes').innerHTML = `<div class="qb-rh"><div><h2>${esc(t('qb_r_res'))}</h2><p class="muted">${esc(t('qb_r_of', { a: got.length, b: rows.length }))}${gs.length ? ' · ' + esc(t('qb_r_avg', { a: BP.num(avg), b: BP.num(scMax()) })) : ''}</p></div>${got.length ? `<button type="button" class="btn ghost" id="scXls">${icon('download', 16)} Excel</button>` : ''}</div>
    <div class="qb-tw"><table class="qb-t"><thead><tr><th>${esc(t('qb_x_name'))}</th>${P.map(p => `<th>${esc(t('qb_rs_' + p))}</th>`).join('')}${C ? `<th>${esc(t('qb_c_test'))}</th><th>${esc(t('qb_c_cert'))}</th><th>${esc(t('qb_c_all'))}</th>` : `<th>${esc(t('qb_r_pts'))}</th>`}<th></th></tr></thead><tbody>${rows.map(x => { const { s, r } = x;
      return `<tr${x.ready ? '' : ' class="no"'}><td>${scName(s)}</td>${!x.ready && !C ? `<td colspan="${P.length + 1}" class="muted">${esc(t('qb_r_nores'))}</td>` : P.map(p => cell(x, p)).join('') + (C ? `<td>${r ? BP.num(x.test) : '—'}</td><td>${x.c ? BP.num(x.c) : '—'}</td>` : '') + `<td>${x.ready ? `<b>${BP.num(x.all)}</b>` : `<small>${esc(t('qb_r_nores'))}</small>`}</td>`}<td>${s.booklet ? `<button type="button" class="btn sm ghost" data-c="${s.code}" aria-label="${esc(t(r ? 'qb_x_open' : 'qb_r_hand'))}: ${esc(s.name)}">${esc(t(r ? 'qb_x_open' : 'qb_r_hand'))}</button>` : ''}</td></tr>`; }).join('')}</tbody></table></div>
    ${star ? `<p class="muted small">* ${esc(t('qb_c_star'))}</p>` : ''}`;
  $('scRes').querySelectorAll('[data-c]').forEach(b => { b.onclick = () => scEdit(+b.dataset.c, SC.scans.find(o => o.code === +b.dataset.c && o.img)); });
  if ($('scXls')) $('scXls').onclick = scXls; hydrateIcons($('scRes'));
}
// one student: every answer beside the key. Also the way to type in a sheet that the phone cannot read
function scEdit(code, o, after) {
  const s = scSheet(code), r = SC.res.get(code), key = scKey(s.booklet), vd = scVoid(s.booklet), P = scOwn(s), cp = cOf(s), use = o && o.ans && o.state !== 'ok' ? o.ans.slice() : r ? [...r.answers] : Array(90).fill('-'), start = use.join(''), fx = new Set(o && o.state !== 'ok' ? o.fixed : r?.fixed || []);
  const d = document.createElement('dialog'); d.className = 'qb-dlg qb-sd'; d.addEventListener('close', () => d.remove());
  const pts = () => P.reduce((z, p) => z + Object.keys(key).filter(n => +n >= BP.FIRST[p] && +n < BP.FIRST[p] + BP.COUNT[p] && (vd.has(+n) || use[n - 1] === key[n])).length * BP.PTS[p], 0);
  const row = (n) => `<div class="qb-ar"><b>${n}</b><span class="qb-abcd" role="group" aria-label="${esc(t('qb_r_mark', { n }))}">${[...ABCD].map(a => `<button type="button" data-n="${n}" data-v="${a}" aria-pressed="${use[n - 1] === a}" class="${key[n] === a ? 'key' : ''}">${a}</button>`).join('')}</span><i class="${vd.has(n) ? 'y' : use[n - 1] === '-' ? '' : use[n - 1] === key[n] ? 'y' : 'n'}"${vd.has(n) ? ` title="${esc(t('qb_fx_k_void'))}"` : ''}>${vd.has(n) ? '✓' : use[n - 1] === '-' ? '–' : use[n - 1] === key[n] ? '✓' : '✗'}</i></div>`;
  d.innerHTML = `<h2>${scName(s)}</h2>${SC.api.name ? `<label class="qb-sdn">${esc(t('qb_r_name'))}<input id="sdN" maxlength="120" autocomplete="off" value="${esc(s.name || '')}"></label>` : ''}<p class="qb-big"><b id="sdP"></b> <span class="muted">/ ${BP.num(scMax())} · ${esc(t('qb_x_book', { n: s.booklet }))}</span></p>${cp ? `<p class="small">${esc(t('qb_c_cert'))}: ${esc(certTxt(s.certs))}</p>` : ''}<p class="muted small">${esc(t('qb_r_edit'))}</p>
    ${o && o.img ? `<details class="qb-ph"><summary>${esc(t('qb_r_photo'))}</summary><svg viewBox="0 0 ${o.size[0]} ${o.size[1]}" role="img" aria-label="${esc(t('qb_r_photo'))}"><image href="${o.img}" width="${o.size[0]}" height="${o.size[1]}"/><g id="sdC" fill="none" stroke-width="${o.R / 4}"></g></svg></details>` : ''}
    ${P.map(p => `<h3>${esc(t('qb_p_' + p))}</h3><div class="qb-ag">${Array.from({ length: BP.COUNT[p] }, (_, i) => row(BP.FIRST[p] + i)).join('')}</div>`).join('')}
    <p class="ask-err" hidden></p><div class="dlg-actions">${r ? `<button type="button" class="btn ghost danger" data-del>${esc(t('qb_r_del'))}</button>` : ''}<button type="button" class="btn ghost" data-close>${esc(t('cancel'))}</button><button type="button" class="btn" data-ok>${esc(t('save'))}</button></div>`;
  const paint = () => { d.querySelector('#sdP').textContent = BP.num(pts() + cp); const g = d.querySelector('#sdC'); if (g) g.innerHTML = use.map((a, i) => a === '-' ? '' : `<circle cx="${o.px[i][ABCD.indexOf(a)][0]}" cy="${o.px[i][ABCD.indexOf(a)][1]}" r="${o.R}" stroke="${vd.has(i + 1) || a === key[i + 1] ? '#12a150' : '#e5484d'}"/>`).join(''); };
  d.onclick = async (e) => {
    const b = e.target.closest('button'); if (!b) return; const er = d.querySelector('.ask-err');
    if (b.dataset.v) { const n = +b.dataset.n; use[n - 1] = use[n - 1] === b.dataset.v ? '-' : b.dataset.v; fx.add(n); const v = b.dataset.v, w = b.closest('.qb-ar'); w.outerHTML = row(n); d.querySelector(`[data-n="${n}"][data-v="${v}"]`).focus(); paint(); return; }
    if ('close' in b.dataset) return d.close();
    if ('del' in b.dataset) { if (!(await ask(t('qb_r_del_q'), { danger: true }))) return; try { await rpc(SC.api.del, { p_code: code }); SC.res.delete(code); SC.scans = SC.scans.filter(x => x.code !== code); d.close(); toast(t('saved')); scDraw(); } catch (x) { er.textContent = errText(x); er.hidden = false; } return; }
    if ('ok' in b.dataset) { b.disabled = true; er.hidden = true;
      const nm = d.querySelector('#sdN')?.value.trim();
      if (nm !== undefined && nm !== (s.name || '')) { try { await rpc(SC.api.name, { p_code: code, p_name: nm }); s.name = nm; scDraw(); } catch (x) { er.textContent = errText(x); er.hidden = false; b.disabled = false; return; } }
      if (r && use.join('') === r.answers && (!o || o.state === 'ok')) return d.close();
      try { const v = await rpc(SC.api.save, { [SC.api.arg]: SC.id, p_code: code, p_booklet: s.booklet, p_answers: use.join(''), p_fixed: [...fx], p_replace: true });
        SC.res.set(code, { code, answers: use.join(''), fixed: [...fx], rights: v.rights, points: v.points });
        if (o) { o.ans = use; o.fixed = [...fx]; o.points = v.points; o.state = 'ok'; } after?.(); d.close(); toast(t('saved')); scDraw(); }
      catch (x) { er.textContent = errText(x); er.hidden = false; b.disabled = false; } }
  };
  document.body.appendChild(d); paint(); d.showModal();
}
// Excel: results, all answers, and how many students solved every question (by its number in the bank)
function scXls() {
  const P = scParts(), e = SC.D.exam, rows = scRows(), h = (v) => ({ v, s: 1 }), ti = { v: `${e.title} · ${fmtDate(e.held_on)}`, s: 2 }, per = new Map();
  const C = scCert(), A = [[ti], [], ['№', t('qb_x_name'), t('qb_x_class'), t('qb_r_bk'), ...P.map(p => `${t('qb_p_' + p)} (${BP.COUNT[p]})`), ...(C ? [t('qb_c_test'), t('qb_c_cert')] : []), `${t(C ? 'qb_c_all' : 'qb_r_pts')} (${BP.num(scMax())})`, '%', ...(C ? [t('qb_c_which')] : [])].map(h)];
  const two = (n) => ({ n: Math.round(n * 100) / 100 });
  rows.forEach(({ s, r, c, test, ready, all }, i) => A.push([{ n: i + 1 }, { v: s.name }, { v: s.class }, s.booklet ? { n: s.booklet } : { v: '' }, ...P.map(p => s.certs?.[p]?.s ? { v: `${BP.num(s.certs[p].p)} ${t('qb_c_tag')}`, s: 4 } : r ? { n: r.rights[p] ?? 0 } : { v: '' }),
    ...(C ? [r ? two(test) : { v: '' }, c ? two(c) : { v: '' }] : []), ready ? two(all) : { v: t('qb_r_nores') }, ready ? { n: Math.round(all / scMax() * 100) } : { v: '' }, ...(C ? [{ v: certTxt(s.certs) }] : [])]));
  const N = P.flatMap(p => Array.from({ length: BP.COUNT[p] }, (_, i) => BP.FIRST[p] + i)), B = [[ti], [], ['№', t('qb_x_name'), t('qb_r_bk'), ...N.map(String)].map(h)];
  rows.filter(x => x.r).forEach(({ s, r }, i) => { const K = scKey(s.booklet), V = scVoid(s.booklet); B.push([{ n: i + 1 }, { v: s.name }, { n: s.booklet }, ...N.map(n => { const a = r.answers[n - 1]; return { v: a === '-' ? '' : a, s: V.has(n) ? 3 : a === '-' ? 8 : a === K[n] ? 3 : 6 }; })]);
    scBook(s.booklet).items.forEach(q => { const z = per.get(q.q) || { q: q.q, p: q.p, part: q.part, n: 0, y: 0 }; z.n++; if (q.v || r.answers[q.n - 1] === ABCD[q.a]) z.y++; per.set(q.q, z); }); });
  const Z = [[ti], [], ['№', t('qb_x_parts'), t('qb_f_prompt'), t('qb_r_x_n'), t('qb_r_x_y'), '%'].map(h)];
  [...per.values()].sort((a, b) => a.y / a.n - b.y / b.n).forEach(z => Z.push([{ n: z.q }, { v: t('qb_p_' + z.part) }, { v: z.p }, { n: z.n }, { n: z.y }, { n: Math.round(z.y / z.n * 100) }]));
  const blob = CT_XLSX.book([{ name: t('qb_r_res'), rows: A, widths: [5, 32, 8, 10, ...P.map(() => 16), ...(C ? [10, 12] : []), 14, 7, ...(C ? [60] : [])], freeze: [2, 3], filterRow: 3, fEnd: A.length }, { name: t('qb_r_x_ans'), rows: B, widths: [5, 32, 10, ...N.map(() => 4)], freeze: [2, 3], filterRow: 3, fEnd: B.length }, { name: t('qb_tab_questions'), rows: Z, widths: [7, 24, 80, 12, 12, 7], freeze: [1, 3], filterRow: 3, fEnd: Z.length }]);
  const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = `${e.title} ${e.held_on}`.replace(/[\\/:*?"<>|]+/g, ' ') + '.xlsx'; document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 4000);
}
