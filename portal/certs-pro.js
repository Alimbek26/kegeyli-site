/* Certificate tracker (certs.html), tools on top of certs.js:
   filters · "my students" · selection with bulk field/status/teacher · quick status menu (right-click / long-press)
   · edit and delete certificates · change history (admins) · classes compared · print.
   Excel export is in certs-xlsx.js. Uses the globals of certs.js (S, CUR, CAN, ADMIN, MYSLUG, ...). */

let SEL = new Set(), VIS = [], PRINTING = false;
const FL = { flags: new Set(), subj: '', st: '' };
const FLAGS = ['gap', 'missing', 'soon', 'nofield', 'prep', 'none'];
const FL_ICON = { gap: 'shield', missing: 'flag', soon: 'clock', nofield: 'pin', prep: 'book', none: 'x' };

/* ---------- who is "mine": responsible, helped, group teacher, or the default teacher of a subject still to do ---------- */
function isMine(s, k) {
  if (!MYSLUG) return false;
  const tr = s.tracks[k] || {}, st = s.st[k];
  if (tr.teacher === MYSLUG || tr.helped === MYSLUG) return st !== 'n' && st !== 'e';
  if ((s.groups[k] || []).some(g => g.teacher === MYSLUG)) return true;
  return !tr.teacher && ['r', 'y', 'b', 'o'].includes(st) && dfltOf(s, k).includes(MYSLUG);
}

/* ---------- filters ---------- */
const viewCols = () => (FL.subj ? [FL.subj] : CERT.COLS);
function flagTest(f, s) {
  if (f === 'gap') return !!s.req && CERT.COLS.some(k => s.req[k] && s.st[k] === 'r');   // needed for the field, nobody preparing yet
  if (f === 'missing') return !!s.req && s.got < s.need;
  if (f === 'soon') return CERT.COLS.some(k => soonCert(s, k));
  if (f === 'nofield') return !s.req && s.grade >= 8;
  if (f === 'prep') return CERT.COLS.some(k => s.st[k] === 'y' || s.st[k] === 'b');
  if (f === 'none') return s.cnt === 0;
  return true;
}
function stTest(s, k) {
  const v = s.st[k];
  if (FL.st === 'g') return v === 'g';
  if (FL.st === 'need') return v === 'r';
  if (FL.st === 'prep') return v === 'y' || v === 'b';
  if (FL.st === 'o') return v === 'o';
  if (FL.st === 'soon') return !!soonCert(s, k);
  if (FL.st === 'mine') return isMine(s, k);
  return true;
}
function visible() {
  const q = normName($('q').value || '');
  // a name, a class ("10-a") or a field ("physics", "fizika") — in the language shown
  let list = S.filter(s => !q || normName(s.name).includes(q) || normName(s.cls) === q || (s.req && normName(fieldText(s)).includes(q)));
  if (CUR && CUR.id === 'mine') list = list.filter(s => CERT.COLS.some(k => isMine(s, k)));
  FL.flags.forEach(f => { list = list.filter(s => flagTest(f, s)); });
  if (FL.st) list = list.filter(s => viewCols().some(k => stTest(s, k)));
  return sortList(list);
}
function filtersUi() {
  const cnt = (f) => S.filter(s => flagTest(f, s)).length;
  $('flags').innerHTML = FLAGS.map(f => { const n = S.length ? cnt(f) : 0, on = FL.flags.has(f);
    return `<button type="button" class="ct-flag${on ? ' on' : ''}" data-flag="${f}" aria-pressed="${on}"${!n && !on ? ' disabled' : ''}>${icon(FL_ICON[f], 14)} ${esc(t('ct_f_' + f))} <em>${n}</em></button>`; }).join('');
  $('fSubj').innerHTML = `<option value="">${esc(t('ct_f_allsubj'))}</option>` + CERT.COLS.map(k => `<option value="${k}"${k === FL.subj ? ' selected' : ''}>${esc(colName(k))}</option>`).join('');
  $('fSt').innerHTML = ['', 'g', 'need', 'prep', 'o', 'soon'].concat(MYSLUG ? ['mine'] : []).map(v => `<option value="${v}"${v === FL.st ? ' selected' : ''}>${esc(t('ct_fs_' + (v || 'any')))}</option>`).join('');
  $('fReset').hidden = !(FL.flags.size || FL.subj || FL.st);
}
// the address carries the view (f = flags, subj, st, sort) so it can be shared or bookmarked
function syncUrl() {
  const u = new URLSearchParams(location.search);
  const put = (k, v) => { if (v) u.set(k, v); else u.delete(k); };
  put('f', [...FL.flags].join(',')); put('subj', FL.subj); put('st', FL.st); put('sort', SORT !== 'name' ? SORT : '');
  history.replaceState(null, '', location.pathname + '?' + u.toString() + location.hash);
}
function refilter() {
  LIMIT = 150; syncUrl(); viewsUi();
  try { localStorage.setItem('ct-fl', JSON.stringify({ f: [...FL.flags], subj: FL.subj, st: FL.st })); } catch {}
  render();
}
function toggleFlag(f) { FL.flags.has(f) ? FL.flags.delete(f) : FL.flags.add(f); refilter(); }

/* ---------- selection and bulk actions ---------- */
function clearSel() { SEL.clear(); if (S.length) { $('rows').querySelectorAll('.ct-sel').forEach(c => { c.checked = false; c.closest('tr')?.classList.remove('sel'); }); } selBar(); }
function selBar() {
  const n = SEL.size;
  $('selbar').hidden = !n;
  document.body.classList.toggle('ct-hassel', !!n);
  if (n) $('selN').textContent = t('ct_sel_n', { n });
}
const selected = () => [...SEL].map(i => S[i]).filter(s => s && canS(s));
function miniDialog(title, body, onOk, sub) {
  const d = $('dlg'), n = selected().length;
  d.innerHTML = `<form method="dialog" novalidate><div class="ct-dh"><small>${esc(sub || t('ct_sel_n', { n }))}</small><h2>${esc(title)}</h2></div>
    <div class="ct-db">${body}<p class="ct-err" id="merr" hidden></p></div>
    <div class="ct-df"><span class="grow"></span><button type="button" class="btn ghost" id="mcan">${esc(t('ct_cancel'))}</button><button type="submit" class="btn" id="mok">${esc(t('ct_apply'))}</button></div></form>`;
  $('mcan').onclick = () => d.close();
  d.querySelector('form').onsubmit = async (e) => {
    e.preventDefault(); $('mok').disabled = true;
    try { const msg = await onOk(); if (msg) { $('merr').textContent = msg; $('merr').hidden = false; return; } d.close(); toast(sub ? t('ct_saved') : t('ct_bulk_done', { n })); if (!sub) clearSel(); openClass(CUR.id); }
    catch (err) { $('merr').textContent = niceError(err); $('merr').hidden = false; }
    finally { $('mok').disabled = false; }
  };
  d.showModal();
}
const subjSel = (id, extra) => `<select id="${id}">${CERT.COLS.filter(k => extra || !CERT.EXTRA[k]).map(k => `<option value="${k}"${k === FL.subj ? ' selected' : ''}>${esc(colName(k))}</option>`).join('')}</select>`;
function bulkField() {
  const opt = `<option value="">${esc(t('ct_pick'))}</option>` + CERT.BLOCKS.map(k => `<option value="${k}">${esc(blockName(k))}</option>`).join('');
  miniDialog(t('ct_sel_field'), `
    <div class="ct-pairs"><small>${esc(t('ct_common'))}</small><div>${(D.pairs || []).slice(0, 10).map(([a, b]) => `<button type="button" class="ct-pair" data-a="${a}" data-b="${b}">${esc(blockName(a))} + ${esc(blockName(b))}</button>`).join('')}</div></div>
    <div class="ct-2"><div><label for="mb1">${esc(t('ct_b1'))}</label><select id="mb1">${opt}</select></div><div><label for="mb2">${esc(t('ct_b2'))}</label><select id="mb2">${opt}</select></div></div>
    <div><label>${esc(t('ct_native'))}</label><div class="seg ct-seg3">${CERT.LANGS.map((l, i) => `<label><input type="radio" name="mnat" value="${l}"${i ? '' : ' checked'}><span class="pill">${esc(colName(l))}</span></label>`).join('')}</div></div>
    <p class="muted small">${esc(t('ct_sel_field_note'))}</p>`, async () => {
    const b1 = $('mb1').value, b2 = $('mb2').value, nat = ($('dlg').querySelector('[name=mnat]:checked') || {}).value || 'kaa';
    if (!b1 || !b2) return t('ct_both');
    if (b1 === b2) return t('ct_same');
    const list = selected(), row = { block1: b1, block2: b2, native: nat };
    const before = list.map(s => ({ s, had: !!(s.plan.block1 || s.plan.block2 || s.plan.native), plan: { block1: s.plan.block1 || null, block2: s.plan.block2 || null, native: s.plan.native || null } }));
    showUndo(t('ct_undo_field', { n: list.length }), async () => {
      for (const b of before) {
        const { error } = b.had ? await sb.from('cert_plans').update(b.plan).eq('student_id', b.s.id) : await sb.from('cert_plans').delete().eq('student_id', b.s.id);
        if (error) throw error;
      }
    }, true);
    const have = list.filter(s => s.plan.block1 || s.plan.block2 || s.plan.native), fresh = list.filter(s => !have.includes(s));
    if (have.length) { const { error } = await sb.from('cert_plans').update(row).in('student_id', have.map(s => s.id)); if (error) throw error; }
    if (fresh.length) { const { error } = await sb.from('cert_plans').insert(fresh.map(s => ({ student_id: s.id, ...row }))); if (error) throw error; }
    armUndo();
  });
  $('dlg').querySelectorAll('.ct-pair').forEach(b => { b.onclick = () => { $('mb1').value = b.dataset.a; $('mb2').value = b.dataset.b; }; });
}
async function saveStatus(list, k, status, date) {
  const before = list.map(s => ({ s, had: !!s.tracks[k], status: (s.tracks[k] || {}).status || 'none', exam_date: (s.tracks[k] || {}).exam_date || null }));
  showUndo(t('ct_undo_status', { n: list.length, s: colName(k) }), async () => {
    for (const b of before) {
      const q = b.had ? sb.from('cert_tracks').update({ status: b.status, exam_date: b.exam_date }).eq('student_id', b.s.id).eq('subject', k)
        : sb.from('cert_tracks').delete().eq('student_id', b.s.id).eq('subject', k);
      const { error } = await q; if (error) throw error;
    }
  }, true);
  const have = list.filter(s => s.tracks[k]), fresh = list.filter(s => !s.tracks[k]);
  const exam_date = status === 'registered' ? (date || null) : null;
  if (have.length) { const { error } = await sb.from('cert_tracks').update({ status, exam_date }).in('student_id', have.map(s => s.id)).eq('subject', k); if (error) throw error; }
  if (fresh.length && status !== 'none') { const { error } = await sb.from('cert_tracks').insert(fresh.map(s => ({ student_id: s.id, subject: k, status, exam_date }))); if (error) throw error; }
  armUndo();
}
function bulkStatus() {
  miniDialog(t('ct_sel_status'), `
    <div><label for="msub">${esc(t('ct_subject'))}</label>${subjSel('msub')}</div>
    <div><label>${esc(t('ct_status'))}</label><div class="seg ct-seg3">${['preparing', 'registered', 'none'].map((v, i) => `<label><input type="radio" name="mst" value="${v}"${i ? '' : ' checked'}><span class="pill">${esc(t('ct_st_' + v))}</span></label>`).join('')}</div></div>
    <div id="mdate" hidden><label for="mexam">${esc(t('ct_exam'))}</label><input type="date" id="mexam"></div>`, async () => {
    const st = ($('dlg').querySelector('[name=mst]:checked') || {}).value || 'preparing';
    await saveStatus(selected(), $('msub').value, st, $('mexam').value);
  });
  $('dlg').querySelectorAll('[name=mst]').forEach(r => { r.onchange = () => { $('mdate').hidden = r.value !== 'registered'; }; });
}
function bulkTeach() {
  miniDialog(t('ct_sel_teach'), `
    <div><label for="msub">${esc(t('ct_subject'))}</label>${subjSel('msub')}</div>
    <div><label for="mtch">${esc(t('ct_teacher'))}</label><select id="mtch"><option value="">${esc(t('ct_dflt_back'))}</option>${TEACH.map(x => `<option value="${esc(x)}">${esc(tName(x))}</option>`).join('')}</select></div>`, async () => {
    const k = $('msub').value, sl = $('mtch').value || null, list = selected();
    const before = list.map(s => ({ s, had: !!s.tracks[k], teacher: (s.tracks[k] || {}).teacher || null }));
    showUndo(t('ct_undo_teach', { n: list.length, s: colName(k) }), async () => {
      for (const b of before) {
        const { error } = b.had ? await sb.from('cert_tracks').update({ teacher_slug: b.teacher }).eq('student_id', b.s.id).eq('subject', k)
          : await sb.from('cert_tracks').delete().eq('student_id', b.s.id).eq('subject', k);
        if (error) throw error;
      }
    }, true);
    const have = list.filter(s => s.tracks[k]), fresh = list.filter(s => !s.tracks[k]);
    if (have.length) { const { error } = await sb.from('cert_tracks').update({ teacher_slug: sl }).in('student_id', have.map(s => s.id)).eq('subject', k); if (error) throw error; }
    if (fresh.length && sl) { const { error } = await sb.from('cert_tracks').insert(fresh.map(s => ({ student_id: s.id, subject: k, teacher_slug: sl }))); if (error) throw error; }
    armUndo();
  });
}

/* ---------- quick status menu: right-click (or long-press on a phone) on a cell ---------- */
let QM = null, QMT = 0;
function quickMenu(btn, x, y) {
  const s = S[+btn.dataset.i], k = btn.dataset.k;
  if (!s) return;
  const can = canS(s), ex = !!CERT.EXTRA[k], tr = s.tracks[k] || {}, cur = tr.status || 'none';
  const it = (act, ic, label, on) => `<button type="button" role="menuitem" data-q="${act}"${on ? ' class="on"' : ''}>${icon(ic, 15)} ${esc(label)}</button>`;
  let h = `<div class="ct-qmh"><b>${esc(colName(k))}</b><small>${esc(s.name)}</small></div>`;
  if (can && !ex) h += it('preparing', 'book', t('ct_st_preparing'), cur === 'preparing') + it('registered', 'calendar', t('ct_st_registered'), cur === 'registered') + it('none', 'x', t('ct_st_none'), cur === 'none');
  if (can) h += '<hr>' + it('add', 'plus', t('sc_add'));
  h += it('open', 'eye', t('ct_open'));
  const m = $('qm'); m.innerHTML = h; m.hidden = false; QM = { s, k }; QMT = Date.now();
  const r = m.getBoundingClientRect();
  m.style.left = Math.max(8, Math.min(x, innerWidth - r.width - 8)) + 'px';
  m.style.top = Math.max(8, Math.min(y, innerHeight - r.height - 8)) + 'px';
  m.querySelector('button')?.focus();
}
function closeQm() { $('qm').hidden = true; QM = null; }
async function quickAct(a) {
  const { s, k } = QM || {}; closeQm(); if (!s) return;
  if (a === 'open') return cellDialog(s, k);
  if (a === 'add') { CAN = canS(s); return openCertAdd(s, k); }
  if (a === 'registered') {   // needs a date: ask in a small window
    miniDialog(t('ct_st_registered') + ' · ' + colName(k), `<div><label for="mexam">${esc(t('ct_exam'))}</label><input type="date" id="mexam" value="${esc((s.tracks[k] || {}).exam_date || '')}"></div>`,
      async () => { await saveStatus([s], k, 'registered', $('mexam').value); }, s.name + ' · ' + s.cls);
    return;
  }
  try { await saveStatus([s], k, a); toast(t('ct_saved')); openClass(CUR.id); } catch (err) { toast(niceError(err), 'err'); }
}

/* ---------- certificates: who may change them, edit, delete ---------- */
// head teachers change only certificates added by hand; rows copied from Eduerp are admin-only (sql/19)
const canCert = (s, r) => ADMIN || (canS(s) && r && !r.eduerp_id);
async function delCert(id) {
  const r = CROW[id]; if (!r) return;
  if (!(await ask(t('sc_del_q', { x: (r.subject || '') + (r.level ? ' ' + r.level : '') }), { key: 'sc_del_q' }))) return;
  const { error } = await sb.from('student_exam_certificates').delete().eq('id', id);
  if (error) return toast(niceError(error), 'err');
  if (r.file_id) filesApi({ action: 'delete', id: r.file_id }).catch(() => {});
  toast(t('sc_deleted')); openClass(CUR.id);
}

/* ---------- change history (admins: the audit log, sql/06 + sql/32) ---------- */
function histBlock() {
  return ADMIN ? `<details class="ct-hist" id="chist"><summary>${icon('clock', 15)} ${esc(t('ct_hist'))}</summary><div id="chistb" class="muted small">${esc(t('ct_loading'))}</div></details>` : '';
}
const HF = { status: 'ct_status', exam_date: 'ct_exam', teacher_slug: 'ct_resp', helped_slug: 'ct_helped', note: 'ct_note', block1: 'ct_b1', block2: 'ct_b2', native: 'ct_native' };
function histVal(f, v) {
  if (v == null || v === '') return '—';
  if (f === 'teacher_slug' || f === 'helped_slug') return tName(v);
  if (f === 'status') return t('ct_st_' + v);
  if (f === 'block1' || f === 'block2') return blockName(v);
  if (f === 'native' || f === 'subject') return colName(v);
  if (f === 'exam_date') return fmtD(v);
  return String(v);
}
function histLine(h, k) {
  const c = h.changed || {}, tbl = h.table_name;
  const what = tbl === 'cert_plans' ? t('ct_field') : tbl === 'student_exam_certificates' ? t('ct_h_cert') : colName(c.subject || '') || t('ct_h_track');
  let det = '';
  if (h.action === 'update') det = Object.keys(c).filter(f => HF[f]).map(f => `${t(HF[f])}: ${histVal(f, c[f][0])} → ${histVal(f, c[f][1])}`).join(' · ');
  else if (tbl === 'student_exam_certificates') det = [c.subject, c.level, c.result].filter(Boolean).join(' · ');
  else det = Object.keys(HF).filter(f => c[f]).map(f => `${t(HF[f])}: ${histVal(f, c[f])}`).join(' · ');
  const mineK = c.subject === k;
  return `<li${mineK ? ' class="hk"' : ''}><time>${esc(fmtD(h.at))} ${esc(String(h.at).slice(11, 16))}</time><b>${esc(h.actor_name || '—')}</b><span>${esc(t('ct_h_' + h.action))} · ${esc(what)}</span>${det ? `<small>${esc(det)}</small>` : ''}</li>`;
}
function bindHist(s, k) {
  const d = $('chist'); if (!d) return;
  d.addEventListener('toggle', async () => {
    if (!d.open || d.dataset.done) return; d.dataset.done = '1';
    const { data, error } = await sb.from('audit_log').select('at, actor_name, table_name, action, changed')
      .in('table_name', ['cert_plans', 'cert_tracks', 'student_exam_certificates']).eq('row_id', s.id).order('at', { ascending: false }).limit(40);
    $('chistb').innerHTML = error ? esc(niceError(error)) : (data || []).length ? `<ol class="ct-hl">${data.map(h => histLine(h, k)).join('')}</ol>` : esc(t('ct_hist_none'));
  });
}

/* ---------- classes compared (whole school, from the public cert_matrix function) ---------- */
let CMP = null, CMPM = 'cert';
async function loadCmp() {
  try { const { data, error } = await sb.rpc('cert_matrix'); if (error || !data) return; CMP = CERT.build(data); drawCmp(); } catch {}
}
function drawCmp() {
  if (!CMP) return;
  const by = {}; CMP.forEach(s => { (by[s.cls] = by[s.cls] || []).push(s); });
  const rows = CLS.filter(c => by[c.name]).map(c => {
    const st = by[c.name], n = st.length;
    if (CMPM === 'cert') { const a = st.filter(s => s.cnt > 0).length; return { c, a, b: n, p: n ? a / n : 0 }; }
    const need = st.reduce((x, s) => x + (s.req ? s.need : 0), 0), got = st.reduce((x, s) => x + (s.req ? s.got : 0), 0);
    return { c, a: got, b: need, p: need ? got / need : 0, none: !need };
  });
  const tot = rows.reduce((x, r) => [x[0] + r.a, x[1] + r.b], [0, 0]);
  $('cmpb').innerHTML = rows.map(r => `<button type="button" class="ct-cbar${CUR && CUR.id === r.c.id ? ' on' : ''}" data-cid="${r.c.id}" title="${esc(r.c.name + ': ' + r.a + ' / ' + r.b)}">
      <span class="ct-cl">${esc(r.c.name)}</span><span class="ct-ct"><i style="width:${Math.round(r.p * 100)}%" class="${r.p >= .6 ? 'hi' : r.p >= .3 ? 'mid' : 'lo'}"></i></span>
      <span class="ct-cv">${r.none ? '—' : Math.round(r.p * 100) + '%'}<small>${r.none ? esc(t('ct_cmp_nofield')) : r.a + '/' + r.b}</small></span></button>`).join('') +
    `<p class="muted small ct-cmpt">${esc(t(CMPM === 'cert' ? 'ct_cmp_note_cert' : 'ct_cmp_note_req', { a: tot[0], b: tot[1], p: tot[1] ? Math.round(tot[0] / tot[1] * 100) : 0 }))}</p>`;
  $('cmp').hidden = false;
}

/* ---------- print: every row of the current view on A4 landscape ---------- */
function doPrint() {
  PRINTING = true; render();
  const f = [...FL.flags].map(x => t('ct_f_' + x)).concat(FL.subj ? [colName(FL.subj)] : [], FL.st ? [t('ct_fs_' + FL.st)] : [], $('q').value ? ['“' + $('q').value + '”'] : []);
  $('phead').innerHTML = `<b>Kegeyli rayonı qánigelestirilgen mektebi</b><h2>${esc(t('ct_title'))} · ${esc(CUR ? CUR.name : '')}</h2>
    <p>${esc(fmtD(localDay()))} · ${esc(t('ct_count', { a: VIS.length, b: S.length }))}${f.length ? ' · ' + esc(f.join(', ')) : ''}</p>`;
  setTimeout(() => { window.print(); }, 50);
}
addEventListener('afterprint', () => { if (PRINTING) { PRINTING = false; render(); } });

/* ---------- wiring ---------- */
(function wire() {
  // the sticky table header sits just under the portal's top bar, whatever its height
  const top = () => { const h = document.querySelector('header.top'); document.documentElement.style.setProperty('--ct-top', (h && getComputedStyle(h).position !== 'static' ? h.offsetHeight : 0) + 'px'); };
  top(); addEventListener('resize', top);
  // filters chosen last time on this device
  try { const v = JSON.parse(localStorage.getItem('ct-fl') || 'null');
    if (v) { (v.f || []).filter(f => FLAGS.includes(f)).forEach(f => FL.flags.add(f)); FL.subj = v.subj || ''; FL.st = v.st || ''; } } catch {}
  // a shared link wins over what this device remembers
  const U = new URLSearchParams(location.search);
  if (U.has('f') || U.has('subj') || U.has('st')) {
    FL.flags.clear(); (U.get('f') || '').split(',').filter(f => FLAGS.includes(f)).forEach(f => FL.flags.add(f));
    FL.subj = CERT.COLS.includes(U.get('subj')) ? U.get('subj') : ''; FL.st = U.get('st') || '';
  }
  syncUrl(); viewsUi();
  // arrow keys move between cells (Enter opens one)
  $('rows').addEventListener('keydown', (e) => {
    const b = e.target.closest('button.ct-c'); if (!b) return;
    const dir = { ArrowRight: [0, 1], ArrowLeft: [0, -1], ArrowDown: [1, 0], ArrowUp: [-1, 0] }[e.key]; if (!dir) return;
    const tr = b.closest('tr'), cells = [...tr.querySelectorAll('button.ct-c')].filter(x => x.offsetParent), i = cells.indexOf(b);
    let to = null;
    if (!dir[0]) to = cells[i + dir[1]];
    else { let r = dir[0] > 0 ? tr.nextElementSibling : tr.previousElementSibling; if (r) to = r.querySelector(`button.ct-c[data-k="${b.dataset.k}"]`); }
    if (to) { e.preventDefault(); to.focus(); to.scrollIntoView({ block: 'nearest', inline: 'nearest' }); }
  });
  // crosshair: the subject under the pointer is highlighted in the header
  let hlK = null;
  const hl = (k) => { if (k === hlK) return; hlK = k; $('th').querySelectorAll('th').forEach(th => th.classList.toggle('hl', !!k && !!th.querySelector(`[data-sort="col:${k}"]`))); };
  $('rows').addEventListener('mouseover', (e) => { const b = e.target.closest('button.ct-c'); hl(b ? b.dataset.k : null); });
  $('rows').addEventListener('mouseleave', () => hl(null));
  $('rows').addEventListener('focusin', (e) => { const b = e.target.closest('button.ct-c'); if (b) hl(b.dataset.k); });
  $('tf').addEventListener('click', (e) => { const c = e.target.closest('[data-tk]'); if (c) setSort('col:' + c.dataset.tk); });
  const go = () => {
    if (typeof D === 'undefined' || !D) return setTimeout(go, 150);
    filtersUi(); loadCmp();
  };
  go();
  $('flags').addEventListener('click', (e) => { const b = e.target.closest('[data-flag]'); if (b) toggleFlag(b.dataset.flag); });
  $('sum').addEventListener('click', (e) => { const b = e.target.closest('[data-flag]'); if (b && !FL.flags.has(b.dataset.flag)) toggleFlag(b.dataset.flag); });
  $('fSubj').onchange = () => { FL.subj = $('fSubj').value; refilter(); };
  $('fSt').onchange = () => { FL.st = $('fSt').value; refilter(); };
  $('fReset').onclick = () => { FL.flags.clear(); FL.subj = ''; FL.st = ''; refilter(); };
  $('q').addEventListener('input', () => { LIMIT = 150; });
  $('more').onclick = () => { LIMIT += 150; render(); };
  $('prnBtn').onclick = doPrint;
  // selection
  $('rows').addEventListener('change', (e) => {
    const c = e.target.closest('[data-sel]'); if (!c) return;
    const i = +c.dataset.sel; c.checked ? SEL.add(i) : SEL.delete(i); c.closest('tr').classList.toggle('sel', c.checked); selBar();
    if ($('selAll')) $('selAll').checked = false;
  });
  $('th').addEventListener('change', (e) => {
    if (e.target.id !== 'selAll') return;
    const on = e.target.checked;
    $('rows').querySelectorAll('[data-sel]').forEach(c => { const i = +c.dataset.sel; c.checked = on; on ? SEL.add(i) : SEL.delete(i); c.closest('tr').classList.toggle('sel', on); });
    selBar();
  });
  $('selClear').onclick = clearSel;
  $('selField').onclick = bulkField; $('selStatus').onclick = bulkStatus; $('selTeach').onclick = bulkTeach;
  // quick menu
  $('rows').addEventListener('contextmenu', (e) => { const b = e.target.closest('button.ct-c'); if (!b) return; e.preventDefault(); quickMenu(b, e.clientX, e.clientY); });
  let lp = null, lpFired = false;
  $('rows').addEventListener('touchstart', (e) => { const b = e.target.closest('button.ct-c'); if (!b) return; lpFired = false; const tt = e.touches[0];
    lp = setTimeout(() => { lpFired = true; quickMenu(b, tt.clientX, tt.clientY); }, 550); }, { passive: true });
  ['touchend', 'touchmove', 'touchcancel'].forEach(ev => $('rows').addEventListener(ev, () => clearTimeout(lp), { passive: true }));
  $('rows').addEventListener('click', (e) => { if (lpFired) { lpFired = false; e.stopImmediatePropagation(); e.preventDefault(); } }, true);
  $('qm').addEventListener('click', (e) => { const b = e.target.closest('[data-q]'); if (b) quickAct(b.dataset.q); });
  document.addEventListener('pointerdown', (e) => { if (!$('qm').hidden && !e.target.closest('#qm')) closeQm(); });
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && !$('qm').hidden) closeQm(); });
  addEventListener('scroll', () => { if (!$('qm').hidden && Date.now() - QMT > 400) closeQm(); }, { passive: true });
  // classes compared
  $('cmp').querySelector('.ct-cmpsw').addEventListener('click', (e) => { const b = e.target.closest('[data-m]'); if (!b) return; e.preventDefault();
    CMPM = b.dataset.m; $('cmp').querySelectorAll('.ct-cmpsw button').forEach(x => x.classList.toggle('on', x === b)); drawCmp(); });
  $('cmpb').addEventListener('click', (e) => { const b = e.target.closest('[data-cid]'); if (b) { openClass(+b.dataset.cid); scrollTo({ top: $('sum').offsetTop - 90, behavior: 'smooth' }); } });
  try { if (localStorage.getItem('ct-cmp') === '0') $('cmp').open = false; } catch {}
  $('cmp').addEventListener('toggle', () => { try { localStorage.setItem('ct-cmp', $('cmp').open ? '1' : '0'); } catch {} });
})();

/* ---------- undo: the last quick or bulk change can be taken back for 12 seconds ---------- */
let UNDO = null, UNDO_T = 0;
// prepare = remember how things were; armUndo() shows the bar once the change was saved
function showUndo(text, revert, prepare) { UNDO = { text, revert, ready: !prepare }; if (!prepare) armUndo(); }
function armUndo() {
  if (!UNDO) return;
  let bar = $('undo');
  if (!bar) { bar = document.createElement('div'); bar.id = 'undo'; bar.className = 'ct-undo'; bar.setAttribute('role', 'status'); document.body.appendChild(bar); }
  bar.innerHTML = `${icon('check', 16)}<span>${esc(UNDO.text)}</span><button type="button">${esc(t('ct_undo'))}</button>`;
  bar.hidden = false; const u = UNDO;
  bar.querySelector('button').onclick = async () => {
    bar.hidden = true; UNDO = null;
    try { await u.revert(); toast(t('ct_undone')); openClass(CUR.id); } catch (e) { toast(niceError(e), 'err'); }
  };
  clearTimeout(UNDO_T); UNDO_T = setTimeout(() => { bar.hidden = true; UNDO = null; }, 12000);
}

/* ---------- saved views: name the current class + filters + sort, open again in one tap ---------- */
// function declarations: wire() above calls viewsUi() while this file is still loading
function views() { try { return JSON.parse(localStorage.getItem('ct-views') || '[]'); } catch { return []; } }
function viewQuery() { const u = new URLSearchParams(location.search); u.delete('s'); return '?' + u.toString(); }
function viewsUi() {
  const box = $('views'); if (!box) return;
  const v = views(), cur = viewQuery();
  box.innerHTML = v.map((x, i) => `<span class="ct-view${x.q === cur ? ' on' : ''}"><a href="${esc(location.pathname + x.q)}">${icon('star', 14)} ${esc(x.n)}</a><button type="button" data-vdel="${i}" aria-label="${esc(t('ct_v_del', { n: x.n }))}" title="${esc(t('ct_v_del', { n: x.n }))}">×</button></span>`).join('') +
    `<button type="button" class="ct-vbtn" id="vSave">${icon('plus', 14)} ${esc(t('ct_v_save'))}</button>` +
    `<button type="button" class="ct-vbtn" id="vCopy">${icon('paste', 14)} ${esc(t('pn_copy'))}</button>`;
  $('vSave').onclick = saveView;
  $('vCopy').onclick = async () => { try { await navigator.clipboard.writeText(location.origin + location.pathname + viewQuery()); toast(t('pn_copied')); } catch { toast(location.href); } };
  box.querySelectorAll('[data-vdel]').forEach(b => { b.onclick = () => { const l = views(); l.splice(+b.dataset.vdel, 1); localStorage.setItem('ct-views', JSON.stringify(l)); viewsUi(); }; });
}
function saveView() {
  const d = $('dlg');
  const sug = [CUR ? CUR.name : '', ...[...FL.flags].map(f => t('ct_f_' + f)), FL.subj ? colName(FL.subj) : ''].filter(Boolean).join(' · ');
  d.innerHTML = `<form method="dialog" novalidate><div class="ct-dh"><h2>${esc(t('ct_v_save'))}</h2></div>
    <div class="ct-db"><div><label for="vName">${esc(t('ct_v_name'))}</label><input id="vName" maxlength="40" value="${esc(sug)}"></div><p class="muted small">${esc(t('ct_v_note'))}</p></div>
    <div class="ct-df"><span class="grow"></span><button type="button" class="btn ghost" id="vCan">${esc(t('ct_cancel'))}</button><button type="submit" class="btn" id="vOk">${esc(t('ct_save'))}</button></div></form>`;
  $('vCan').onclick = () => d.close();
  d.querySelector('form').onsubmit = (e) => {
    e.preventDefault(); const n = $('vName').value.trim(); if (!n) return $('vName').focus();
    const l = views().filter(x => x.n !== n); l.push({ n, q: viewQuery() }); localStorage.setItem('ct-views', JSON.stringify(l.slice(-12)));
    d.close(); viewsUi(); toast(t('ct_saved'));
  };
  d.showModal(); $('vName').select();
}

/* ---------- coming back to the page after 5 minutes or more: read the class again (others may have changed it) ---------- */
document.addEventListener('visibilitychange', async () => {
  if (document.hidden || !CUR || Date.now() - LOADED_AT < 5 * 60e3 || document.querySelector('dialog[open]') || PRINTING) return;
  const y = scrollY; await openClass(CUR.id); scrollTo(0, y);
});
