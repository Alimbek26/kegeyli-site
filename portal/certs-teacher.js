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
  function select(attr, st, dis, first = '—') {
    const other = st.other != null;
    return `<select class="ci-in" ${attr} data-k="teacher" aria-label="${esc(t('cx_col'))}"${dis ? ' disabled' : ''}><option value="">${esc(first)}</option>` +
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

  /* ---------- tab "Teachers" (26 Dec 2026): "To check" = one card per suggested teacher with one button,
     first the certificates where a person has to choose; "All certificates" = the full list with search ---------- */
  const V = { rows: null, m: 'todo', f: 'all', who: '', subj: '', q: '', lim: 60, sure: false, busy: false, open: null, done: [] };
  const canEdit = (r) => ADMIN || (!r.c.eduerp_id && MYHEAD.includes(r.s.current_class_id));
  const isSet = (r) => !!r.st.teacher || r.st.other != null;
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
  // this year's certificates that this person may edit: the only ones the portal can know a teacher for
  const fresh = () => V.rows.filter(r => r.s.status === 'studying' && r.c.valid_from && !r.h.old && canEdit(r));
  const ready = () => fresh().filter(r => !isSet(r) && !r.skip && r.h.one);
  const choose = () => fresh().filter(r => (!isSet(r) || r.typing) && (r.skip || !r.h.one));
  const subjOf = (r) => (/ielts/i.test(r.c.cert_type || '') ? 'IELTS' : r.c.subject || '');
  const hue = (n) => { let h = 0; for (const ch of n) h = (h * 31 + ch.charCodeAt(0)) % 360; return `hsl(${h} 45% 40%)`; };
  const face = (s) => `<span class="cxc-ph" style="--c:${hue(tName(s))}">${esc(initials(tName(s)))}<img src="/photos/teachers/${encodeURIComponent(s)}.jpg" alt="" loading="lazy"></span>`;
  const byId = (e) => { const el = e.target.closest('[data-c]'); return el && V.rows.find(r => String(r.c.id) === el.dataset.c); };

  async function view() {
    const box = $('viewT');
    box.innerHTML = '<div class="skel" style="height:240px"></div>';
    try { await load(true); if (off) { box.innerHTML = emptyState('clock', t('cx_off')); return; } await read(); } catch (e) { box.innerHTML = emptyState('shield', niceError(e)); return; }
    Object.assign(V, { done: [], sure: false, open: null });
    const subs = [...new Set(V.rows.map(r => r.c.subject))].sort();
    box.innerHTML = `<div class="cxc-top" id="cxTop"></div>
      <div class="cxc-seg" id="cxSeg" role="group"></div>
      <div id="cxTodo"></div>
      <div id="cxAllV" hidden><div class="card cx-head"><div class="cx-tools"><input type="search" class="ci-in" id="cxQ" placeholder="${esc(t('ct_search'))}" aria-label="${esc(t('ct_search'))}">
        <select class="ci-in" id="cxW" aria-label="${esc(t('ct_class'))}"><option value="">${esc(t('cx_everyone'))}</option><option value="c">${esc(t('cx_now'))}</option><option value="g">${esc(t('cx_left'))}</option></select>
        <select class="ci-in" id="cxS" aria-label="${esc(t('ct_subject'))}"><option value="">${esc(t('ct_subject'))}</option>${subs.map(s => `<option>${esc(s)}</option>`).join('')}</select>
        <div class="cx-chips" id="cxChips" role="group"></div></div></div>
        <div class="card ct-tw"><table class="ct-t ci-t"><thead><tr><th class="ct-nm">${esc(t('ct_student'))}</th><th>${esc(t('ct_subject'))}</th><th>${esc(t('sp_cert_level'))}</th><th>${esc(t('sc_valid_from'))}</th><th>${esc(t('cx_col'))}</th></tr></thead><tbody id="cxRows"></tbody></table></div>
        <button type="button" class="btn ghost ct-more" id="cxMore" hidden></button></div>`;
    $('cxQ').value = V.q; $('cxW').value = V.who; $('cxS').value = V.subj;
    const set = (k) => (e) => { V[k] = e.target.value; V.lim = 60; draw(); };
    $('cxQ').oninput = set('q'); $('cxW').onchange = set('who'); $('cxS').onchange = set('subj');
    $('cxSeg').onclick = (e) => { const b = e.target.closest('[data-m]'); if (b) { V.m = b.dataset.m; V.sure = false; V.open = null; draw(); } };
    $('cxChips').onclick = (e) => { const b = e.target.closest('[data-f]'); if (b) { V.f = b.dataset.f; V.lim = 60; draw(); } };
    $('cxMore').onclick = () => { V.lim += 60; draw(); };
    $('cxTop').onclick = (e) => { if (!e.target.closest('#cxGo')) return; if (!V.sure) { V.sure = true; return draw(); } V.sure = false; confirm(ready()); };
    box.querySelectorAll('#cxTodo, #cxRows').forEach(el => { el.addEventListener('click', onClick); el.addEventListener('change', onChange); });
    $('cxTodo').addEventListener('error', (e) => { if (e.target.tagName === 'IMG') e.target.remove(); }, true);   // no photo: the initials stay
    draw();
  }
  function onClick(e) {
    const b = e.target.closest('button'); if (!b || V.busy) return;
    if (b.dataset.ok) return confirm(ready().filter(r => r.h.one === b.dataset.ok));
    if (b.dataset.undo) return undo(+b.dataset.undo);
    const r = byId(e); if (!r) return;
    if (b.dataset.sug) return save([[r, { teacher: b.dataset.sug, other: null }]]);
    if (b.dataset.edit) { V.open = V.open === r.c.id ? null : r.c.id; draw(); const s = V.open && $('cxTodo').querySelector('.cxc-row.on select'); if (s) s.focus(); }
    if (b.dataset.later) { r.skip = true; V.open = null; draw(); }
  }
  function onChange(e) {
    const r = byId(e); if (!r || V.busy) return; const st = { ...r.st };
    if (e.target.dataset.k === 'other') { st.teacher = null; st.other = e.target.value.trim(); if (st.other.length < 2) return; }
    else { setTo(st, e.target.value); if (e.target.value === '*') { r.st = st; r.typing = true; r.skip = true; V.open = null; draw(); const i = document.querySelector('#viewT [data-k="other"]'); if (i) i.focus(); return; } }
    V.open = null; save([[r, st]]);
  }
  // one press on a teacher's card; the green line that takes the card's place can take it back
  async function confirm(l) {
    const ch = l.map(r => [r, { teacher: r.h.one, other: null }]); if (!ch.length) return;
    const n = await save(ch, true), saved = l.filter(r => r.st.teacher === r.h.one);
    if (n) { const by = {}; saved.forEach(r => (by[r.h.one] = by[r.h.one] || []).push(r)); Object.entries(by).forEach(([s, rows]) => V.done.push({ s, rows })); draw(); }
  }
  async function undo(i) {
    const d = V.done[i - 1]; if (!d) return;
    await save(d.rows.map(r => [r, { teacher: null, other: null }]), true);
    d.rows = d.rows.filter(isSet); if (!d.rows.length) V.done.splice(i - 1, 1);
    draw();
  }

  function draw() {
    const fr = fresh(), okN = fr.filter(r => isSet(r) && !r.typing).length, rd = ready(), pick = choose(), todo = rd.length + pick.length, pc = fr.length ? Math.round(okN / fr.length * 100) : 100;
    $('cxTop').innerHTML = `<div class="cxc-ring" style="--p:${pc}" role="img" aria-label="${esc(t('cx_prog', { a: okN, b: fr.length }))}"><b>${okN}</b><small>/ ${fr.length}</small></div>
      <div class="cxc-say"><h2>${esc(t(todo ? 'cx_h_todo' : 'cx_h_done', { n: todo }))}</h2><p>${esc(t('cx_say'))}</p></div>
      ${rd.length > 1 && V.m === 'todo' ? `<button type="button" class="btn ${V.sure ? 'cxc-sure' : 'ghost'}" id="cxGo"${V.busy ? ' disabled' : ''}>${icon('check', 18)} ${esc(t(V.sure ? 'cx_go2' : 'cx_go', { n: rd.length }))}</button>` : ''}`;
    $('cxSeg').innerHTML = [['todo', todo], ['all', V.rows.length]].map(([k, n]) => `<button type="button" data-m="${k}" aria-pressed="${V.m === k}">${esc(t('cx_m_' + k))} <b>${n}</b></button>`).join('');
    $('cxTodo').hidden = V.m !== 'todo'; $('cxAllV').hidden = V.m !== 'all';
    if (V.m === 'todo') drawTodo(rd, pick); else drawAll();
  }
  const meta = (r, sub) => `<small>${esc([clsOf(r), sub ? subjOf(r) : '', fmtD(r.c.valid_from)].filter(Boolean).join(' · '))}</small>`;
  const lev = (r) => `<span class="cxc-lv">${esc(r.c.level || r.c.result || '—')}</span>`;
  function drawTodo(rd, pick) {
    const by = {}; rd.forEach(r => (by[r.h.one] = by[r.h.one] || []).push(r));
    const dis = V.busy ? ' disabled' : '';
    const cards = Object.entries(by).sort((a, b) => b[1].length - a[1].length || tName(a[0]).localeCompare(tName(b[0]))).map(([s, l]) => {
      const subs = [...new Set(l.map(subjOf))];
      return `<article class="card cxc-card"><header>${face(s)}<div><h3>${esc(tName(s))}</h3><p>${esc(subs.join(', '))}</p></div></header>
        <ul>${l.map(r => `<li class="cxc-row${V.open === r.c.id ? ' on' : ''}" data-c="${r.c.id}">${lev(r)}<span class="cxc-nm"><b>${esc(r.s.full_name)}</b>${meta(r, subs.length > 1)}</span>
          <button type="button" class="cxc-ed" data-edit="1" aria-expanded="${V.open === r.c.id}" aria-label="${esc(t('cx_change') + ': ' + r.s.full_name)}" title="${esc(t('cx_change'))}">${icon(V.open === r.c.id ? 'x' : 'edit', 17)}</button>
          ${V.open === r.c.id ? `<div class="cxc-chg">${select('', { teacher: r.h.one, other: null }, V.busy)}<button type="button" class="btn ghost" data-later="1">${esc(t('cx_later'))}</button></div>` : ''}</li>`).join('')}</ul>
        <button type="button" class="btn cxc-ok" data-ok="${esc(s)}"${dis}>${icon('check', 18)} ${esc(t(l.length > 1 ? 'cx_ok_n' : 'cx_ok_1', { n: l.length }))}</button></article>`; }).join('');
    const done = V.done.map((d, i) => `<div class="cxc-done">${icon('check', 18)}<span><b>${esc(tName(d.s))}</b> ${esc(t('cx_done', { n: d.rows.length }))}</span><button type="button" class="btn ghost" data-undo="${i + 1}"${dis}>${esc(t('cx_undo'))}</button></div>`).reverse().join('');
    const need = pick.length ? `<section class="card cxc-pick"><h3>${esc(t('cx_pick', { n: pick.length }))}</h3><p>${esc(t('cx_pick_d'))}</p><ul>${pick.map(r => `<li class="cxc-row" data-c="${r.c.id}">${lev(r)}<span class="cxc-nm"><b>${esc(r.s.full_name)}</b>${meta(r, true)}</span>
        <div class="cxc-opt">${r.skip ? '' : r.h.all.map(([s]) => `<button type="button" class="cxc-who" data-sug="${esc(s)}"${dis}>${face(s)}${esc(tName(s))}</button>`).join('')}${select('', r.st, V.busy, t('cx_choose'))}</div></li>`).join('')}</ul></section>` : '';
    $('cxTodo').innerHTML = (done ? `<div class="cxc-dones" role="status">${done}</div>` : '') + need + (cards ? `<div class="cxc-grid">${cards}</div>` : '') +
      (!cards && !need ? `<div class="card">${emptyState('award', t('cx_none_left'))}</div>` : '');
  }
  function drawAll() {
    const q = normName(V.q), is = { all: () => true, none: (r) => !isSet(r) || r.typing, set: isSet };
    const l = V.rows.filter(r => (V.who === '' || (r.s.status === 'studying') === (V.who === 'c')) && (!V.subj || r.c.subject === V.subj) && (!q || normName(r.s.full_name).includes(q)));
    const m = l.filter(is[V.f]), sh = m.slice(0, V.lim);
    $('cxChips').innerHTML = ['all', 'none', 'set'].map(k => `<button type="button" class="ct-chip" data-f="${k}" aria-pressed="${V.f === k}">${esc(t('cx_f_' + k))}: <b>${l.filter(is[k]).length}</b></button>`).join('');
    $('cxRows').innerHTML = sh.map(r => `<tr data-c="${r.c.id}"><td class="ct-nm"><b>${esc(r.s.full_name)}</b><small>${esc(clsOf(r))}</small></td><td>${esc(r.c.subject || '')}${/ielts/i.test(r.c.cert_type || '') ? ' <small>IELTS</small>' : ''}</td><td><b>${esc(r.c.level || r.c.result || '')}</b></td><td>${esc(r.c.valid_from ? fmtD(r.c.valid_from) : '—')}</td>
        <td class="cx-td">${select('', r.st, !canEdit(r) || V.busy)}</td></tr>`).join('') || `<tr><td colspan="5">${emptyState('check', t('cx_empty'))}</td></tr>`;
    $('cxMore').hidden = m.length <= sh.length; $('cxMore').textContent = t('cx_more', { n: m.length - sh.length });
  }
  // → how many were saved; quiet = no "Saved" note, the page shows it in another way
  async function save(ch, quiet) {
    if (!ch.length || V.busy) return 0; V.busy = true; draw();
    const by = {}; ch.forEach(([r, st]) => { const p = clean(st), k = JSON.stringify(p); (by[k] = by[k] || { p, l: [] }).l.push([r, st]); });
    let ok = 0, err = null;
    for (const { p, l } of Object.values(by)) {
      const { data, error } = await sb.from('student_exam_certificates').update(p).in('id', l.map(([r]) => r.c.id)).select('id');
      if (error) { err = niceError(error); continue; }
      const done = new Set((data || []).map(x => String(x.id)));
      l.forEach(([r]) => { if (done.has(String(r.c.id))) { r.st = { teacher: p.teacher_slug, other: p.teacher_other }; r.typing = false; if (isSet(r)) r.skip = false; ok++; } });
    }
    V.busy = false; draw();
    if (err || ok < ch.length) toast(err || t('ci_st_rights'), 'err'); else if (!quiet) toast(t('cx_saved', { n: ok }), 'ok');
    RP.data = null;   // the tab "Report" counts by teacher: read again
    return ok;
  }
  return { load, hint, cell, pick, click, patch, bar, view };
})();
const certTeachView = () => CTT.view();
