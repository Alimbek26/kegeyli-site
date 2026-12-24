/* ===== Certificate tracker · the teacher who prepared the student (sql/189) =====
   Two places use it: a column in the tab "Import" (certs-import.js) and the tab "Teachers" (certs.html#teachers).
   A suggestion is worked out when the page opens and is NEVER saved by itself: only a name that a person picked or
   confirmed goes into student_exam_certificates.teacher_slug, and the website shows only those.
   Suggested = the teacher in whose journal the student has marks this school year, only for certificates issued from
   `from` on. If the student's preparation group has another teacher, both are offered and none is suggested. */
const CTT = (() => {
  let H = null, off = false;   // off: sql/189 has not been run, the column stays empty
  async function load(again) {
    if (H && !again) return;
    const { data, error } = await sb.rpc('cert_teacher_hints', {});
    off = !!error || !data; H = { from: (data && data.from) || '9999', j: {}, g: {} };
    if (off) return;
    ['j', 'g'].forEach(k => (data[k] || []).forEach(([s, sub, slug]) => { const key = s + '|' + sub; (H[k][key] = H[k][key] || []).push(slug); }));
  }
  // c = {student, subject, type, from} → {one: slug|null, all: [[slug, 'j'|'g']], old: issued before this year's teachers}
  function hint(c) {
    if (off || !H || !c.student || !c.from) return { one: null, all: [] };
    if (c.from < H.from) return { one: null, all: [], old: true };
    const col = /sat/i.test(c.type || '') || c.subject === 'SAT' ? 'sat' : CERT.colOf(c.subject, c.type), keys = /ielts/i.test(c.type || '') ? ['en', 'ielts'] : [col];
    const all = [];
    ['j', 'g'].forEach(k => keys.forEach(x => (H[k][c.student + '|' + x] || []).forEach(s => { if (!all.some(a => a[0] === s)) all.push([s, k]); })));
    return { one: all.length === 1 ? all[0][0] : null, all };
  }
  const KT = { ielts: 'IELTS (Academic)', sat: 'SAT' };
  const ofRow = (r) => hint({ student: r.sid, subject: r.subject, type: KT[r.kind] || '', from: r.from });
  // the list of teachers + "another person" (typed); st = {teacher, other}
  function select(attr, st, dis) {
    const other = st.other != null;
    return `<select class="ci-in" ${attr} data-k="teacher" aria-label="${esc(t('cx_col'))}"${dis ? ' disabled' : ''}><option value="">—</option>` +
      TEACH.map(s => `<option value="${esc(s)}"${!other && s === st.teacher ? ' selected' : ''}>${esc(tName(s))}</option>`).join('') +
      `<option value="*"${other ? ' selected' : ''}>${esc(t('cx_other'))}</option></select>` +
      (other ? `<input class="ci-in cx-o" ${attr} data-k="other" maxlength="80" value="${esc(st.other)}" placeholder="${esc(t('cx_other_ph'))}"${dis ? ' disabled' : ''}>` : '');
  }
  const offer = (attr, h) => h.all.map(([s, k]) => `<button type="button" class="cx-sug" ${attr} data-sug="${esc(s)}" title="${esc(t('cx_why_' + k))}">${icon('check', 14)} ${esc(tName(s))}<small>${esc(t('cx_why_' + k))}</small></button>`).join('');
  const setTo = (st, v) => { if (v === '*') { st.teacher = null; st.other = st.other || ''; } else { st.teacher = v || null; st.other = null; } };
  const clean = (st) => { const o = String(st.other || '').trim(); return { teacher_slug: st.teacher || null, teacher_other: !st.teacher && o.length > 1 ? o.slice(0, 80) : null }; };

  /* ---------- Import: one cell of a row; the choice is kept on the row (r.tch) ---------- */
  function cell(r) {
    if (off) return '';
    const st = r.tch || {}, set = st.teacher || st.other != null;
    return select(`data-r="${r.id}"`, st, r.done) + (set || r.done ? '' : offer(`data-tr="${r.id}"`, ofRow(r)));
  }
  function pick(r, v) { r.tch = r.tch || {}; setTo(r.tch, v); }
  function click(e, rows) {
    const b = e.target.closest('[data-sug]'), r = b && rows.find(x => x.id === b.dataset.tr); if (!r || r.done) return false;
    pick(r, b.dataset.sug); return true;
  }
  const patch = (r) => { if (off || !r.tch) return {}; const c = clean(r.tch); return c.teacher_slug || c.teacher_other ? c : {}; };
  const open = (rows) => rows.filter(r => r.on && !r.done && !(r.tch && (r.tch.teacher || r.tch.other != null)) && ofRow(r).one);
  function bar(rows) {
    let b = $('cxAll'); const n = off ? 0 : open(rows).length;
    if (!b) { b = document.createElement('button'); b.type = 'button'; b.id = 'cxAll'; b.className = 'btn ghost'; $('ciGo').insertBefore(b, $('ciClear')); b.onclick = () => { open(IM.rows).forEach(r => pick(r, ofRow(r).one)); drawRows(); }; }
    b.hidden = !n; b.textContent = t('cx_all', { n });
  }

  /* ---------- tab "Teachers": every certificate, what is suggested, what is still empty ---------- */
  const V = { rows: null, f: 'sug', who: '', subj: '', q: '', lim: 60, sure: false, busy: false };
  const canEdit = (r) => ADMIN || (!r.c.eduerp_id && MYHEAD.includes(r.s.current_class_id));
  const kindOf = (r) => (r.st.teacher || r.st.other != null ? 'set' : r.h.all.length ? 'sug' : 'none');
  async function read() {
    const [st, ce] = await Promise.all([
      fetchAll(() => sb.from('students').select('id, full_name, current_class_id, status, left_reason').order('id')),
      fetchAll(() => sb.from('student_exam_certificates').select('id, student_id, subject, cert_type, level, result, valid_from, eduerp_id, teacher_slug, teacher_other').order('id')), load(true)]);
    if (st.error || ce.error) throw st.error || ce.error;
    const S = {}; (st.data || []).forEach(s => { S[s.id] = s; });
    V.rows = (ce.data || []).filter(c => S[c.student_id]).map(c => ({ c, s: S[c.student_id], st: { teacher: c.teacher_slug || null, other: c.teacher_other || null },
      h: hint({ student: S[c.student_id].status === 'studying' ? c.student_id : null, subject: c.subject, type: c.cert_type, from: c.valid_from }) }))
      .sort((a, b) => String(b.c.valid_from || '').localeCompare(String(a.c.valid_from || '')) || a.s.full_name.localeCompare(b.s.full_name));
  }
  const clsOf = (r) => (r.s.status === 'studying' ? (CLSBY[r.s.current_class_id] || {}).name || '' : (/(\d{4})-jılı pitkergen/.exec(r.s.left_reason || '') || [])[1] || t('ci_left'));
  const list = () => { const q = normName(V.q); return V.rows.filter(r => (V.who === '' || (r.s.status === 'studying') === (V.who === 'c')) && (!V.subj || r.c.subject === V.subj) && (!q || normName(r.s.full_name).includes(q))); };
  const ready = (l) => l.filter(r => kindOf(r) === 'sug' && r.h.one && canEdit(r));
  async function view() {
    const box = $('viewT');
    box.innerHTML = '<div class="skel" style="height:240px"></div>';
    try { await load(true); if (off) { box.innerHTML = emptyState('clock', t('cx_off')); return; } await read(); } catch (e) { box.innerHTML = emptyState('shield', niceError(e)); return; }
    const subs = [...new Set(V.rows.map(r => r.c.subject))].sort();
    box.innerHTML = `<div class="card cx-head"><p>${esc(t('cx_help'))}</p><div class="cx-tools"><div class="cx-chips" id="cxChips" role="group"></div>
      <input type="search" class="ci-in" id="cxQ" placeholder="${esc(t('ct_search'))}" aria-label="${esc(t('ct_search'))}">
      <select class="ci-in" id="cxW" aria-label="${esc(t('ct_class'))}"><option value="">${esc(t('cx_everyone'))}</option><option value="c">${esc(t('cx_now'))}</option><option value="g">${esc(t('cx_left'))}</option></select>
      <select class="ci-in" id="cxS" aria-label="${esc(t('ct_subject'))}"><option value="">${esc(t('ct_subject'))}</option>${subs.map(s => `<option>${esc(s)}</option>`).join('')}</select>
      <button type="button" class="btn" id="cxGo" hidden></button></div></div><div class="card ct-tw"><table class="ct-t ci-t"><thead><tr><th class="ct-nm">${esc(t('ct_student'))}</th><th>${esc(t('ct_subject'))}</th><th>${esc(t('sp_cert_level'))}</th><th>${esc(t('sc_valid_from'))}</th><th>${esc(t('cx_col'))}</th></tr></thead><tbody id="cxRows"></tbody></table></div><button type="button" class="btn ghost ct-more" id="cxMore" hidden></button>`;
    $('cxQ').value = V.q; $('cxW').value = V.who; $('cxS').value = V.subj;
    const set = (k) => (e) => { V[k] = e.target.value; V.lim = 60; V.sure = false; draw(); };
    $('cxQ').oninput = set('q'); $('cxW').onchange = set('who'); $('cxS').onchange = set('subj');
    $('cxChips').onclick = (e) => { const b = e.target.closest('[data-f]'); if (b) { V.f = b.dataset.f; V.lim = 60; V.sure = false; draw(); } };
    $('cxMore').onclick = () => { V.lim += 60; draw(); };
    $('cxGo').onclick = () => { if (!V.sure) { V.sure = true; return draw(); } V.sure = false; save(ready(shown()).map(r => [r, { teacher: r.h.one, other: null }])); };
    const row = (e) => { const el = e.target.closest('[data-c]'); return el && V.rows.find(r => String(r.c.id) === el.dataset.c); };
    $('cxRows').addEventListener('click', (e) => { const b = e.target.closest('[data-sug]'), r = b && row(e); if (r) save([[r, { teacher: b.dataset.sug, other: null }]]); });
    $('cxRows').addEventListener('change', (e) => {
      const r = row(e); if (!r) return; const st = { ...r.st };
      if (e.target.dataset.k === 'other') { st.teacher = null; st.other = e.target.value.trim(); if (st.other.length < 2) return; }
      else { setTo(st, e.target.value); if (e.target.value === '*') { r.st = st; r.typing = true; return draw(); } }
      save([[r, st]]);
    });
    draw();
  }
  const shown = () => list().filter(r => r.typing || kindOf(r) === V.f).slice(0, V.lim);
  function draw() {
    const l = list(), n = (k) => l.filter(r => kindOf(r) === k).length, sh = shown(), rd = V.f === 'sug' ? ready(sh).length : 0;
    $('cxChips').innerHTML = ['sug', 'none', 'set'].map(k => `<button type="button" class="ct-chip" data-f="${k}" aria-pressed="${V.f === k}">${esc(t('cx_f_' + k))}: <b>${n(k)}</b></button>`).join('');
    $('cxGo').hidden = !rd; $('cxGo').disabled = V.busy; $('cxGo').textContent = t(V.sure ? 'cx_go2' : 'cx_go', { n: rd });
    $('cxRows').innerHTML = sh.map(r => { const a = `data-c="${r.c.id}"`, ed = canEdit(r);
      return `<tr><td class="ct-nm"><b>${esc(r.s.full_name)}</b><small>${esc(clsOf(r))}</small></td><td>${esc(r.c.subject || '')}${/ielts/i.test(r.c.cert_type || '') ? ' <small>IELTS</small>' : ''}</td><td><b>${esc(r.c.level || r.c.result || '')}</b></td><td>${esc(r.c.valid_from ? fmtD(r.c.valid_from) : '—')}</td>
        <td class="cx-td">${kindOf(r) === 'sug' && ed ? offer(a, r.h) : ''}${select(a, r.st, !ed || V.busy)}</td></tr>`; }).join('') || `<tr><td colspan="5">${emptyState('check', t('cx_empty'))}</td></tr>`;
    const left = l.filter(r => r.typing || kindOf(r) === V.f).length - sh.length;
    $('cxMore').hidden = left <= 0; $('cxMore').textContent = t('cx_more', { n: left });
  }
  async function save(ch) {
    if (!ch.length || V.busy) return; V.busy = true; draw();
    const by = {}; ch.forEach(([r, st]) => { const p = clean(st), k = JSON.stringify(p); (by[k] = by[k] || { p, l: [] }).l.push([r, st]); });
    let ok = 0, err = null;
    for (const { p, l } of Object.values(by)) {
      const { data, error } = await sb.from('student_exam_certificates').update(p).in('id', l.map(([r]) => r.c.id)).select('id');
      if (error) { err = niceError(error); continue; }
      const done = new Set((data || []).map(x => String(x.id)));
      l.forEach(([r, st]) => { if (done.has(String(r.c.id))) { r.st = { teacher: p.teacher_slug, other: p.teacher_other }; r.typing = false; ok++; } });
    }
    V.busy = false; draw();
    if (err || ok < ch.length) toast(err || t('ci_st_rights'), 'err'); else toast(t('cx_saved', { n: ok }), 'ok');
    RP.data = null;   // the tab "Report" counts by teacher: read again
  }
  return { load, hint, cell, pick, click, patch, bar, view };
})();
const certTeachView = () => CTT.view();
