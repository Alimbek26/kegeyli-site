// Student page (student.html) card "Parent account" (sql/147): the class teacher or an admin makes a one-time code for the
// family and prints a slip; admins also see and remove linked parents. Loaded after student.js (reads its S).
// Shown on the Overview tab when FEATURES.parents is on, or with ?preview=1 in the address. The database decides who may
// make a code (parent_can_code): for anyone else parent_links_list fails and the card stays away.
(function () {
  const PREVIEW = /[?&]preview=1\b/.test(location.search);
  if (typeof FEATURES === 'undefined' || (!FEATURES.parents && !PREVIEW)) return;
  const rpc = async (name, args) => { const { data, error } = await sb.rpc(name, args); if (error) throw error; return data; };
  let busy = false, CODE = null;

  async function draw() {
    const host = document.getElementById('pane');
    if (busy || !host || typeof S === 'undefined' || !S || S.status !== 'studying') return;
    if (!/#overview|^$/.test(location.hash || '') || host.querySelector('.par-st')) return;
    busy = true;
    let links;
    try { links = await rpc('parent_links_list', { p_student: S.id }); } catch (e) { links = null; }   // not the class teacher / admin, or 147 not run
    if (!Array.isArray(links) || !/#overview|^$/.test(location.hash || '')) { busy = false; return; }   // also when another tab was opened meanwhile
    const box = document.createElement('section');
    box.className = 'card mt par-st';
    const admin = typeof isAdmin === 'function' && isAdmin();
    box.innerHTML = `<div class="card-h"><h2><span class="ic">${icon('users', 18)}</span>${esc(t('par_st_h'))}</h2></div>
      <p class="muted small">${esc(t('par_st_p'))}</p>
      <div class="par-codebox">${CODE ? `<code class="par-big">${esc(CODE)}</code><button type="button" class="btn ghost sm" data-par="print">${icon('download', 15)} ${esc(t('par_st_print'))}</button>` : ''}
        <button type="button" class="btn sm" data-par="make">${icon('key', 15)} ${esc(t(CODE ? 'par_st_new' : 'par_st_make'))}</button>
        ${mates().length > 1 ? `<button type="button" class="btn ghost sm" data-par="class">${icon('users', 15)} ${esc(t('par_cl_btn'))}</button>` : ''}</div>
      ${links.length ? `<h3 class="sp-mini-h">${esc(t('par_st_linked'))} <small class="muted">${links.length}</small></h3><ul>${links.map(l => `<li><span>${esc(l.parent_name || '—')} <small class="muted">${esc(fmtDate(l.created_at))}</small></span>
        ${admin ? `<button type="button" class="btn ghost sm" data-par="unlink" data-p="${esc(l.parent_id)}">${esc(t('par_st_unlink'))}</button>` : ''}</li>`).join('')}</ul>` : ''}`;
    host.querySelector('.par-st')?.remove();
    host.appendChild(box);
    hydrateIcons(box);
    busy = false;
  }

  // classmates still studying (student.js fills MATES for staff), in name order
  const mates = () => (typeof MATES !== 'undefined' && Array.isArray(MATES) ? MATES : []).filter(m => m.status === 'studying');
  const className = () => (typeof classById === 'function' && classById(S.current_class_id)?.name) || '';
  const SLIP_CSS = `body{font:15px/1.45 Inter,Arial,sans-serif;margin:18px;color:#0e1b24}
    .b{border:2px dashed #f2b230;border-radius:14px;padding:16px 20px;break-inside:avoid;page-break-inside:avoid}
    .g{display:grid;grid-template-columns:1fr 1fr;gap:12px}h1{font-size:17px;margin:0 0 4px}p{margin:5px 0}
    code{display:inline-block;font:700 24px ui-monospace,Menlo,monospace;letter-spacing:.12em;padding:6px 12px;border:1px solid #ccc;border-radius:10px;margin:4px 0}
    small{color:#555}.one{max-width:520px}.one code{font-size:28px}`;
  const slipHtml = (name, cls, code, until) => `<div class="b"><h1>${esc(t('par_slip_h'))} · Kegeyli QM</h1>
    <p><b>${esc(name)}</b>${cls ? ` <small>${esc(cls)}</small>` : ''}</p><p>${esc(t('par_slip_1'))} <b>${esc(location.origin + '/portal/parent.html')}</b></p>
    <p>${esc(t('par_slip_2'))}<br><code>${esc(code)}</code></p><p><small>${esc(t('par_slip_3', { d: fmtDate(until) }))}</small></p></div>`;

  // codes for the whole class: choose pupils (those without a linked parent are ticked), make the codes one by one,
  // print them on one sheet (two slips a row, cut along the dashed lines). A new code stops an earlier unused one.
  async function classDlg(list = mates(), cls = className(), done) {
    if (!list.length) return;
    const d = document.createElement('dialog'); d.className = 'par-cl';
    d.innerHTML = `<form method="dialog" novalidate><h2>${esc(t('par_cl_h', { c: cls }))}</h2><p class="muted small">${esc(t('par_cl_p'))}</p>
      <div class="par-cl-tools"><button type="button" class="chip" data-all="1">${esc(t('par_cl_all'))}</button><button type="button" class="chip" data-all="0">${esc(t('par_cl_none'))}</button></div>
      <ul class="par-cl-list">${list.map(m => `<li><label><input type="checkbox" value="${esc(m.id)}" checked> <span>${esc(m.full_name)}</span> <small class="muted" data-has="${esc(m.id)}"></small></label></li>`).join('')}</ul>
      <p class="ask-err" hidden></p><div class="par-cl-go"><button type="button" class="btn ghost" value="x">${esc(t('cancel'))}</button>
      <button type="button" class="btn" data-cgo>${icon('key', 15)} <span></span></button></div></form>`;
    document.body.appendChild(d); hydrateIcons(d); d.showModal();
    const boxes = [...d.querySelectorAll('input[type=checkbox]')], go = d.querySelector('[data-cgo]');
    const count = () => { const n = boxes.filter(b => b.checked).length; go.querySelector('span').textContent = t('par_cl_go', { n }); go.disabled = !n; };
    count(); d.addEventListener('change', count);
    d.querySelectorAll('[data-all]').forEach(b => { b.onclick = () => { boxes.forEach(x => { x.checked = b.dataset.all === '1'; }); count(); }; });
    d.querySelector('[value=x]').onclick = () => d.close();
    d.addEventListener('close', () => d.remove());
    // pupils who already have a parent: unticked, with a note (one request per pupil, 6 at a time)
    for (let i = 0; i < list.length; i += 6) {
      await Promise.all(list.slice(i, i + 6).map(async m => {
        let n = 0; try { const r = await rpc('parent_links_list', { p_student: m.id }); n = Array.isArray(r) ? r.length : 0; } catch (e) { /* not allowed: making the code will say so */ }
        if (!n || !d.open) return;
        const box = boxes.find(b => b.value === m.id); if (box) box.checked = false;
        const s = d.querySelector(`[data-has="${m.id}"]`); if (s) s.textContent = t('par_cl_has', { n });
      }));
      count();
    }
    go.onclick = async () => {
      const pick = boxes.filter(b => b.checked).map(b => list.find(m => m.id === b.value));
      const w = window.open('', '_blank', 'width=820,height=640');   // opened now: after the requests a browser may block it
      if (w) w.document.write(`<p style="font:16px Inter,Arial,sans-serif;margin:24px">${esc(t('par_cl_wait'))}</p>`);
      go.disabled = true; const er = d.querySelector('.ask-err'); er.hidden = true;
      const made = [], failed = [];
      for (const [i, m] of pick.entries()) {
        go.querySelector('span').textContent = `${i + 1} / ${pick.length}`;
        try { made.push({ name: m.full_name, code: await rpc('parent_code_make', { p_student: m.id }) }); } catch (x) { failed.push(m.full_name + ': ' + niceError(x)); }
      }
      if (made.length) printSheet(w, made, cls); else w?.close();
      if (made.length && done) done();
      if (failed.length) { er.textContent = t('par_cl_fail', { n: failed.length }) + ' ' + failed.slice(0, 3).join('; '); er.hidden = false; count(); }
      else { d.close(); toast(t('par_cl_done', { n: made.length })); }
    };
  }
  function printSheet(w, made, cls) {
    w = w || window.open('', '_blank', 'width=820,height=640'); if (!w) return toast(t('par_cl_popup'), 'err');
    const until = new Date(Date.now() + 14 * 864e5);
    w.document.open();
    w.document.write(`<!DOCTYPE html><html><head><meta charset="utf-8"><title>${esc(t('par_slip_h'))} · ${esc(cls)}</title><style>${SLIP_CSS}</style></head>
      <body><div class="g">${made.map(m => slipHtml(m.name, cls, m.code, until)).join('')}</div><script>window.print()<\/script></body></html>`);
    w.document.close();
  }

  function slip() {
    const until = new Date(Date.now() + 14 * 864e5);
    const w = window.open('', '_blank', 'width=640,height=520'); if (!w) return;
    w.document.write(`<!DOCTYPE html><html><head><meta charset="utf-8"><title>${esc(t('par_slip_h'))}</title>
      <style>${SLIP_CSS}</style></head><body><div class="one">${slipHtml(S.full_name, className(), CODE, until)}</div><script>window.print()<\/script></body></html>`);
    w.document.close();
  }

  document.addEventListener('click', async (e) => {
    const b = e.target.closest('[data-par]'); if (!b) return;
    if (b.dataset.par === 'print') return slip();
    if (b.dataset.par === 'class') return classDlg();
    if (b.dataset.par === 'make') {
      b.disabled = true;
      try { CODE = await rpc('parent_code_make', { p_student: S.id }); document.querySelector('.par-st')?.remove(); draw(); }
      catch (x) { b.disabled = false; toast(niceError(x), 'err'); }
    }
    if (b.dataset.par === 'unlink') {
      if (!(await ask(t('par_st_unlink_q'), { danger: true }))) return;
      try { await rpc('parent_unlink', { p_parent: b.dataset.p, p_student: S.id }); document.querySelector('.par-st')?.remove(); draw(); }
      catch (x) { toast(niceError(x), 'err'); }
    }
  });
  // the Parents page (parents.html) uses the same class dialog and slips
  window.PARCL = { open: classDlg, slip: (name, cls, code) => { const w = window.open('', '_blank', 'width=640,height=520'); if (!w) return toast(t('par_cl_popup'), 'err');
    w.document.write(`<!DOCTYPE html><html><head><meta charset="utf-8"><title>${esc(t('par_slip_h'))}</title><style>${SLIP_CSS}</style></head><body><div class="one">${slipHtml(name, cls, code, new Date(Date.now() + 14 * 864e5))}</div><script>window.print()<\/script></body></html>`); w.document.close(); } };
  if (!/student\.html$/.test(location.pathname)) return;   // the card belongs to the student page only
  // student.js redraws #pane on every tab change: add the card again after it
  const watch = () => { const p = document.getElementById('pane'); if (!p) return setTimeout(watch, 300); new MutationObserver(() => { if (!p.querySelector('.par-st')) draw(); }).observe(p, { childList: true }); draw(); };
  watch();
})();
