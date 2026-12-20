// List of topics (bank.html#topics, sql/158). Loaded BEFORE bank.js and uses its helpers ($, rpc, esc, t, sName, subjects, F, keep).
// Read only in step 1: the school curriculum as a tree (section → sub-section → topic), finer than the 1–30 places of a test.
// Labels qb_mz_*, styles qb-mz-. Names come from the database only (never kept in this public repository).
let MZ = null;   // { counts: {subject: {sections, topics}}, q: '' }
async function viewTopics() {
  if (!MZ) MZ = { counts: {}, q: '' };
  const C = await rpc('qb_mz_counts'); MZ.counts = Object.fromEntries(C.map(c => [c.subject, c]));
  const rows = await rpc('qb_mz_list', { p_subject: F.subject }); keep();
  const c = MZ.counts[F.subject];
  $('view').innerHTML = `<div class="qb-bar">
      ${subjects().length > 1 ? `<label><span>${esc(t('qb_subject'))}</span><select id="mzS">${subjects().map(s => { const n = MZ.counts[s]; return `<option value="${s}"${s === F.subject ? ' selected' : ''}>${esc(sName(s))}${n ? ' · ' + n.topics : ''}</option>`; }).join('')}</select></label>` : `<b class="qb-one">${icon('book', 17)} ${esc(sName(F.subject))}</b>`}
      ${rows.length ? `<label class="qb-mz-q"><span>${esc(t('qb_mz_find'))}</span><input type="search" id="mzQ" value="${esc(MZ.q)}" placeholder="${esc(t('qb_mz_find_ph'))}" autocomplete="off"></label>` : ''}
    </div>
    <div class="card qb-mz">
      <p class="muted small">${esc(t('qb_mz_p'))}</p>
      ${rows.length ? `<p class="qb-mz-sum">${esc(t('qb_mz_sum', { a: c ? c.sections : 0, b: c ? c.topics : 0 }))}
        <span class="qb-mz-tools"><button type="button" class="btn sm ghost" data-all="1">${esc(t('qb_mz_open'))}</button><button type="button" class="btn sm ghost" data-all="0">${esc(t('qb_mz_close'))}</button></span></p>
        <div id="mzTree">${tree(rows)}</div><p class="muted small" id="mzNone" hidden>${esc(t('qb_mz_nohit'))}</p>`
      : emptyState('book', t('qb_mz_none'))}
    </div>`;
  const v = $('view');
  if ($('mzS')) $('mzS').onchange = (e) => { F.subject = e.target.value; F.topic = 0; MZ.q = ''; viewTopics().catch(fail); };
  if ($('mzQ')) { $('mzQ').oninput = (e) => { MZ.q = e.target.value; find(); }; if (MZ.q) find(); }
  v.querySelectorAll('[data-all]').forEach(b => { b.onclick = () => v.querySelectorAll('#mzTree details').forEach(d => { d.open = b.dataset.all === '1'; }); });
  hydrateIcons(v);
}
// rows come ordered from the database (path), each with its depth: build nested <details> for parents, <li> for leaves
function tree(rows) {
  const kids = new Map(); rows.forEach(r => { const k = r.parent_id || 0; if (!kids.has(k)) kids.set(k, []); kids.get(k).push(r); });
  const leaves = (id) => { const k = kids.get(id) || []; return k.reduce((s, r) => s + (r.leaf ? 1 : leaves(r.id)), 0); };
  const draw = (pid, depth) => {
    const list = kids.get(pid) || [], open = depth === 1 && list.length <= 3;
    const parts = list.map((r, i) => r.leaf
      ? `<li class="qb-mz-leaf" data-n="${esc(r.name.toLowerCase())}"><span class="qb-mz-no">${i + 1}</span>${esc(r.name)}</li>`
      : `<li class="qb-mz-node" data-n="${esc(r.name.toLowerCase())}"><details${open ? ' open' : ''}><summary><b>${esc(r.name)}</b><small class="muted">${esc(t('qb_mz_n', { n: leaves(r.id) }))}</small></summary>${draw(r.id, depth + 1)}</details></li>`);
    return `<ul class="qb-mz-l${depth}">${parts.join('')}</ul>`;
  };
  return draw(0, 1);
}
// search: show a leaf when it or any parent matches; open the parents of hits
function find() {
  const q = MZ.q.trim().toLowerCase(), root = $('mzTree'); if (!root) return;
  // a row stays when the search is empty, when it or a parent matches, or when something inside it matches
  const walk = (li, parentHit) => {
    const self = !q || li.dataset.n.includes(q), sub = li.querySelector(':scope > details > ul');
    let child = false;
    if (sub) sub.querySelectorAll(':scope > li').forEach(c => { if (walk(c, parentHit || (q && self))) child = true; });
    const show = !q || self || parentHit || child;
    if (sub && q) li.querySelector(':scope > details').open = child;
    li.hidden = !show; return show;
  };
  let n = 0; root.querySelectorAll(':scope > ul > li').forEach(li => { if (walk(li, false)) n++; });
  $('mzNone').hidden = !q || n > 0;
}
