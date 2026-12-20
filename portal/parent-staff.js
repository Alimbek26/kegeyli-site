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
    if (!Array.isArray(links)) { busy = false; return; }
    const box = document.createElement('section');
    box.className = 'card mt par-st';
    const admin = typeof isAdmin === 'function' && isAdmin();
    box.innerHTML = `<div class="card-h"><h2><span class="ic">${icon('users', 18)}</span>${esc(t('par_st_h'))}</h2></div>
      <p class="muted small">${esc(t('par_st_p'))}</p>
      <div class="par-codebox">${CODE ? `<code class="par-big">${esc(CODE)}</code><button type="button" class="btn ghost sm" data-par="print">${icon('download', 15)} ${esc(t('par_st_print'))}</button>` : ''}
        <button type="button" class="btn sm" data-par="make">${icon('key', 15)} ${esc(t(CODE ? 'par_st_new' : 'par_st_make'))}</button></div>
      ${links.length ? `<h3 class="sp-mini-h">${esc(t('par_st_linked'))} <small class="muted">${links.length}</small></h3><ul>${links.map(l => `<li><span>${esc(l.parent_name || '—')} <small class="muted">${esc(fmtDate(l.created_at))}</small></span>
        ${admin ? `<button type="button" class="btn ghost sm" data-par="unlink" data-p="${esc(l.parent_id)}">${esc(t('par_st_unlink'))}</button>` : ''}</li>`).join('')}</ul>` : ''}`;
    host.querySelector('.par-st')?.remove();
    host.appendChild(box);
    hydrateIcons(box);
    busy = false;
  }

  function slip() {
    const until = new Date(Date.now() + 14 * 864e5);
    const w = window.open('', '_blank', 'width=640,height=520'); if (!w) return;
    const url = location.origin + '/portal/parent.html';
    w.document.write(`<!DOCTYPE html><html><head><meta charset="utf-8"><title>${esc(t('par_slip_h'))}</title>
      <style>body{font:16px/1.5 Inter,Arial,sans-serif;margin:32px;color:#0e1b24}.b{border:2px dashed #f2b230;border-radius:14px;padding:22px 26px;max-width:520px}
      h1{font-size:20px;margin:0 0 6px}code{display:inline-block;font:700 28px ui-monospace,Menlo,monospace;letter-spacing:.14em;padding:8px 14px;border:1px solid #ccc;border-radius:10px;margin:6px 0}
      small{color:#555}</style></head><body><div class="b"><h1>${esc(t('par_slip_h'))} · Kegeyli QM</h1>
      <p><b>${esc(S.full_name)}</b></p><p>${esc(t('par_slip_1'))} <b>${esc(url)}</b></p><p>${esc(t('par_slip_2'))}<br><code>${esc(CODE)}</code></p>
      <p><small>${esc(t('par_slip_3', { d: fmtDate(until) }))}</small></p></div><script>window.print()<\/script></body></html>`);
    w.document.close();
  }

  document.addEventListener('click', async (e) => {
    const b = e.target.closest('[data-par]'); if (!b) return;
    if (b.dataset.par === 'print') return slip();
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
  // student.js redraws #pane on every tab change: add the card again after it
  const watch = () => { const p = document.getElementById('pane'); if (!p) return setTimeout(watch, 300); new MutationObserver(() => { if (!p.querySelector('.par-st')) draw(); }).observe(p, { childList: true }); draw(); };
  watch();
})();
