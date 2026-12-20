// List of topics (bank.html#topics, sql/158 + 159). Loaded BEFORE bank.js and uses its helpers ($, rpc, esc, t, sName, subjects, F, keep, dlg, errText).
// Step 1: the school curriculum as a tree (section → sub-section → topic), finer than the 1–30 places of a test.
// Step 2 (sql/159): every place is linked to the topics its questions may come from. A link is a proposal ('ai') until a
// subject teacher or an admin confirms it ('ok'); people add / remove links themselves (always 'ok').
// Labels qb_mz_*, styles qb-mz-. Names come from the database only (never kept in this public repository).
let MZ = null;   // { counts: {subject: {sections, topics}}, q: '', mode: 'tree' | 'places' }
const mzPlace = (l) => t(l.level === 'm' ? 'qb_mz_lm' : 'qb_mz_lb') + l.pos;
async function viewTopics() {
  if (!MZ) MZ = { counts: {}, q: '', mode: 'tree' };
  const C = await rpc('qb_mz_counts'); MZ.counts = Object.fromEntries(C.map(c => [c.subject, c]));
  const rows = await rpc('qb_mz_list', { p_subject: F.subject }); keep();
  let links = null, places = [];   // null = sql/159 not run yet: only the tree
  try { links = await rpc('qb_mz_links', { p_subject: F.subject }); places = await rpc('qb_mz_places', { p_subject: F.subject }); } catch { links = null; }
  if (!links) MZ.mode = 'tree';
  const c = MZ.counts[F.subject], byMz = new Map(), byPlace = new Map();
  (links || []).forEach(l => { (byMz.get(l.mz_id) || byMz.set(l.mz_id, []).get(l.mz_id)).push(l); (byPlace.get(l.topic_id) || byPlace.set(l.topic_id, []).get(l.topic_id)).push(l); });
  const ai = (links || []).filter(l => l.status === 'ai').length;
  let tags = null, qn = new Map();   // null = sql/160 not run yet
  try { tags = await rpc('qb_tag_stats'); (await rpc('qb_mz_qcounts', { p_subject: F.subject })).forEach(r => qn.set(r.mz_id, r.n)); } catch { tags = null; }
  const chip = (on, k) => `<button type="button" class="chip${on ? ' on' : ''}" data-mode="${k}" aria-pressed="${on}">${esc(t('qb_mz_m_' + k))}</button>`;
  $('view').innerHTML = `<div class="qb-bar">
      ${subjects().length > 1 ? `<label><span>${esc(t('qb_subject'))}</span><select id="mzS">${subjects().map(s => { const n = MZ.counts[s]; return `<option value="${s}"${s === F.subject ? ' selected' : ''}>${esc(sName(s))}${n ? ' · ' + n.topics : ''}</option>`; }).join('')}</select></label>` : `<b class="qb-one">${icon('book', 17)} ${esc(sName(F.subject))}</b>`}
      ${links && rows.length ? `<div class="qb-chips" role="group" aria-label="${esc(t('qb_mz_view'))}">${chip(MZ.mode === 'tree', 'tree')}${chip(MZ.mode === 'places', 'places')}</div>` : ''}
      ${rows.length && MZ.mode === 'tree' ? `<label class="qb-mz-q"><span>${esc(t('qb_mz_find'))}</span><input type="search" id="mzQ" value="${esc(MZ.q)}" placeholder="${esc(t('qb_mz_find_ph'))}" autocomplete="off"></label>` : ''}
    </div>
    <div class="card qb-mz">
      <p class="muted small">${esc(t(MZ.mode === 'places' ? 'qb_mz_pp' : 'qb_mz_p'))}</p>
      ${tags ? tagCard(tags) : ''}
      ${!rows.length ? emptyState('book', t('qb_mz_none')) : MZ.mode === 'places' ? placesView(rows, places, byPlace, ai) : `<p class="qb-mz-sum">${esc(t('qb_mz_sum', { a: c ? c.sections : 0, b: c ? c.topics : 0 }))}
        <span class="qb-mz-tools"><button type="button" class="btn sm ghost" data-all="1">${esc(t('qb_mz_open'))}</button><button type="button" class="btn sm ghost" data-all="0">${esc(t('qb_mz_close'))}</button></span></p>
        <div id="mzTree">${tree(rows, byMz, qn)}</div><p class="muted small" id="mzNone" hidden>${esc(t('qb_mz_nohit'))}</p>`}
    </div>`;
  const v = $('view');
  if ($('mzS')) $('mzS').onchange = (e) => { F.subject = e.target.value; F.topic = 0; MZ.q = ''; viewTopics().catch(fail); };
  if ($('mzQ')) { $('mzQ').oninput = (e) => { MZ.q = e.target.value; find(); }; if (MZ.q) find(); }
  v.querySelectorAll('[data-mode]').forEach(b => { b.onclick = () => { MZ.mode = b.dataset.mode; viewTopics().catch(fail); }; });
  v.querySelectorAll('[data-all]').forEach(b => { b.onclick = () => v.querySelectorAll('#mzTree details').forEach(d => { d.open = b.dataset.all === '1'; }); });
  // places view: confirm proposals, remove a link, add a link
  const act = async (b, fn) => { b.disabled = true; try { await fn(); toast(t('saved')); await viewTopics(); } catch (e) { b.disabled = false; toast(errText(e)); } };
  v.querySelectorAll('[data-ok]').forEach(b => { b.onclick = () => act(b, () => rpc('qb_mz_link_confirm', { p_topic: +b.dataset.ok })); });
  v.querySelectorAll('[data-rm]').forEach(b => { b.onclick = () => { const [tp, mz] = b.dataset.rm.split(':').map(Number); act(b, () => rpc('qb_mz_link_set', { p_topic: tp, p_mz: mz, p_on: false })); }; });
  if ($('tgGo')) $('tgGo').onclick = () => act($('tgGo'), () => rpc('qb_tag_pause', { p_on: true }));   // only switches on: work is added with tgAdd (sql/161)
  if ($('tgAdd')) $('tgAdd').onclick = () => { const b = $('tgAdd'), n = $('tgAn').value; b.disabled = true;
    rpc('qb_tag_add', { p_subject: $('tgAs').value || null, p_n: n ? +n : null })
      .then(async r => { await viewTopics(); toast(t('qb_tg_added', { a: r.auto, b: r.queued, l: r.left })); })
      .catch(e => { b.disabled = false; toast(errText(e)); }); };
  if ($('tgStop')) $('tgStop').onclick = () => act($('tgStop'), () => rpc('qb_tag_pause', { p_on: false }));
  v.querySelectorAll('[data-add]').forEach(b => { b.onclick = () => addDlg(+b.dataset.add, rows, byPlace.get(+b.dataset.add) || []); });
  hydrateIcons(v);
}
// rows come ordered from the database (path), each with its depth: build nested <details> for parents, <li> for leaves
function tree(rows, byMz, qn = new Map()) {
  const kids = new Map(); rows.forEach(r => { const k = r.parent_id || 0; if (!kids.has(k)) kids.set(k, []); kids.get(k).push(r); });
  const leaves = (id) => { const k = kids.get(id) || []; return k.reduce((s, r) => s + (r.leaf ? 1 : leaves(r.id)), 0); };
  const tags = (id) => (byMz.get(id) || []).map(l => `<span class="qb-mz-tag${l.status === 'ai' ? ' ai' : ''}" title="${esc(l.place)}">${esc(mzPlace(l))}</span>`).join('');
  const draw = (pid, depth) => {
    const list = kids.get(pid) || [], open = depth === 1 && list.length <= 3;
    const parts = list.map((r, i) => r.leaf
      ? `<li class="qb-mz-leaf" data-n="${esc(r.name.toLowerCase())}"><span class="qb-mz-no">${i + 1}</span><span class="qb-mz-nm">${esc(r.name)}</span>${tags(r.id)}${qn.has(r.id) ? `<span class="qb-mz-qn" title="${esc(t('qb_tg_qn'))}">${qn.get(r.id)}</span>` : ''}</li>`
      : `<li class="qb-mz-node" data-n="${esc(r.name.toLowerCase())}"><details${open ? ' open' : ''}><summary><b>${esc(r.name)}</b><small class="muted">${esc(t('qb_mz_n', { n: leaves(r.id) }))}</small></summary>${draw(r.id, depth + 1)}</details></li>`);
    return `<ul class="qb-mz-l${depth}">${parts.join('')}</ul>`;
  };
  return draw(0, 1);
}
// one row per place: its linked topics as chips (dashed = proposal), confirm / remove / add
function placesView(rows, places, byPlace, ai) {
  const name = new Map(rows.map(r => [r.id, r.name])), linked = places.filter(p => (byPlace.get(p.topic_id) || []).length).length;
  if (!places.length) return emptyState('quiz', t('qb_plan_none'));
  return `<p class="qb-mz-sum">${esc(t('qb_mz_psum', { a: places.length, b: linked, c: ai }))}</p>
    <ul class="qb-mz-pl">${places.map(p => {
      const L = byPlace.get(p.topic_id) || [], n = L.filter(l => l.status === 'ai').length;
      return `<li class="qb-mz-p"><div class="qb-mz-ph"><b class="qb-mz-pn">${esc(mzPlace(p))}</b><span>${esc(p.place)}${p.lang ? ` <small class="muted">${esc(lName(p.lang))}</small>` : ''}</span>
          <span class="qb-mz-pa">${n ? `<button type="button" class="btn sm" data-ok="${p.topic_id}">${icon('check', 15)} ${esc(t('qb_mz_ok', { n }))}</button>` : ''}<button type="button" class="btn sm ghost" data-add="${p.topic_id}">${icon('plus', 15)} ${esc(t('qb_mz_add'))}</button></span></div>
        <div class="qb-mz-cs">${L.length ? L.map(l => `<span class="qb-mz-c${l.status === 'ai' ? ' ai' : ''}">${l.status === 'ai' ? `<small>${esc(t('qb_mz_ai'))}</small>` : ''}${esc(name.get(l.mz_id) || '?')}<button type="button" data-rm="${p.topic_id}:${l.mz_id}" aria-label="${esc(t('qb_mz_rm'))}" title="${esc(t('qb_mz_rm'))}">×</button></span>`).join('') : `<span class="muted small">${esc(t('qb_mz_empty'))}</span>`}</div></li>`;
    }).join('')}</ul>`;
}
// progress of "a topic on every question" (sql/160): this subject, the whole bank, and the admin switch
function tagCard(T) {
  const sum = (k) => T.reduce((a, r) => a + r[k], 0), me = T.find(r => r.subject === F.subject), on = T[0] ? T[0].on_ : false;
  const all = sum('total'), done = sum('auto') + sum('ai') + sum('ok'), pct = all ? Math.round(100 * done / all) : 0;
  const mine = me ? me.auto + me.ai + me.ok : 0;
  return `<div class="qb-tg"><div class="qb-tg-h"><b>${esc(t('qb_tg_title'))}</b><span class="qb-tg-st ${on ? 'on' : ''}">${esc(t(on ? 'qb_tg_on' : 'qb_tg_off'))}</span>
      ${ADMIN ? (on ? `<button type="button" class="btn sm ghost" id="tgStop">${esc(t('qb_tg_stop'))}</button>` : `<button type="button" class="btn sm" id="tgGo">${esc(t('qb_tg_go'))}</button>`) : ''}</div>
    <i class="qb-tg-bar" aria-hidden="true"><i style="width:${pct}%"></i></i>
    <p class="small">${esc(t('qb_tg_all', { a: done, b: all, p: pct, w: sum('waiting') }))}${me ? ' · ' + esc(t('qb_tg_me', { s: sName(F.subject), a: mine, b: me.total })) : ''}${sum('failed') ? ' · ' + esc(t('qb_tg_fail', { n: sum('failed') })) : ''}</p>
    ${on && T[0] ? `<p class="muted small">${esc(t('qb_tg_model', { m: T[0].model }))}</p>` : ''}
    ${ADMIN ? `<div class="qb-tg-add"><label><span>${esc(t('qb_subject'))}</span><select id="tgAs"><option value="">${esc(t('qb_tg_alls'))}</option>${T.map(r => `<option value="${esc(r.subject)}">${esc(sName(r.subject))}</option>`).join('')}</select></label>
      <label><span>${esc(t('qb_tg_n'))}</span><select id="tgAn">${[200, 1000, 5000].map(n => `<option value="${n}">${n.toLocaleString()}</option>`).join('')}<option value="">${esc(t('qb_tg_nall'))}</option></select></label>
      <button type="button" class="btn sm" id="tgAdd">${esc(t('qb_tg_add'))}</button></div>
      ${!on && sum('waiting') ? `<p class="small qb-tg-hint">${esc(t('qb_tg_hint'))}</p>` : ''}` : ''}</div>`;
}
// pick a topic of the tree for a place (search by name)
function addDlg(topic, rows, have) {
  const has = new Set(have.map(l => l.mz_id)), parent = new Map(rows.map(r => [r.id, r])), leaves = rows.filter(r => r.leaf && !has.has(r.id));
  const path = (r) => { const p = []; let x = parent.get(r.parent_id); while (x) { p.unshift(x.name); x = parent.get(x.parent_id); } return p.join(' › '); };
  const d = dlg(`<h3>${esc(t('qb_mz_add'))}</h3><input type="search" id="mzAq" placeholder="${esc(t('qb_mz_find_ph'))}" autocomplete="off" aria-label="${esc(t('qb_mz_find'))}"><ul class="qb-mz-pick" id="mzAl"></ul>`, async () => {});
  d.querySelector('[data-ok]').hidden = true;
  const draw = () => {
    const q = d.querySelector('#mzAq').value.trim().toLowerCase(), hit = leaves.filter(r => !q || (r.name + ' ' + path(r)).toLowerCase().includes(q)).slice(0, 60);
    d.querySelector('#mzAl').innerHTML = hit.length ? hit.map(r => `<li><button type="button" data-pick="${r.id}"><span>${esc(r.name)}</span><small class="muted">${esc(path(r))}</small></button></li>`).join('') : `<li class="muted small">${esc(t('qb_mz_nohit'))}</li>`;
    d.querySelectorAll('[data-pick]').forEach(b => { b.onclick = async () => {
      b.disabled = true;
      try { await rpc('qb_mz_link_set', { p_topic: topic, p_mz: +b.dataset.pick, p_on: true }); d.close(); toast(t('saved')); await viewTopics(); }
      catch (e) { b.disabled = false; const er = d.querySelector('.ask-err'); er.textContent = errText(e); er.hidden = false; }
    }; });
  };
  d.querySelector('#mzAq').oninput = draw; draw(); d.querySelector('#mzAq').focus();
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
