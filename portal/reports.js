// Report builder (sql/22-report-builder.sql): write a report (title, date, text, photos), sign it with a drawn
// signature and send it; the director or a deputy signs and accepts it; the A4 document then carries a QR code.
// The document is drawn here from the database record and printed / saved as PDF by the browser.
let RDX_ON = false;   // may draft with Claude (report-draft.js, sql/178)
let ME = null, LEVEL = null, REPORTS = [], NAMES = {}, REVIEWERS = [], MYSIG = null, TASKS = {}, PHOTO_URL = {};
const $ = (id) => document.getElementById(id);
const VERIFY_URL = 'https://kegeyliqm.uz/portal/report.html';
const MGR = () => !!LEVEL;
const isAdmin = () => ME.profile.role === 'admin';
const repOf = (id) => REPORTS.find(r => r.id === id);
const nm = (id) => NAMES[id]?.full_name || '—';
const pos = (id) => NAMES[id]?.job_title || '';
const state = { q: '' };

(async () => {
  ME = await getMe();
  if (!ME) return location.replace('index.html');
  if (!isStaff(ME.profile)) return location.replace('dashboard.html');
  fillUser(ME.profile, ME.user);
  $('nav').innerHTML = navHtml('rp_title', ME.profile);
  const [{ data: lvl }, { data: rv }] = await Promise.all([sb.rpc('task_level'), sb.rpc('report_reviewers')]);
  LEVEL = lvl || null; REVIEWERS = rv || [];
  if (typeof RDX !== 'undefined') RDX_ON = await RDX.check().catch(() => false);
  REVIEWERS.forEach(p => { NAMES[p.id] = p; });
  window.addEventListener('hashchange', route);
  await load();
  route();
})();

async function load() {
  const [rs, sg] = await Promise.all([
    fetchAll(() => sb.from('staff_reports').select('*').order('updated_at', { ascending: false }).order('id')),
    sb.from('staff_signatures').select('*').eq('profile_id', ME.user.id).maybeSingle()
  ]);
  if (rs.error) return toast(niceError(rs.error), 'err');
  REPORTS = rs.data || []; MYSIG = sg.data || null;
  const ids = [...new Set([ME.user.id, ...REPORTS.flatMap(r => [r.author_id, r.reviewer_id]).filter(Boolean)])].filter(i => !NAMES[i]);
  if (ids.length) { const { data } = await sb.rpc('task_names', { ids }); (data || []).forEach(p => { NAMES[p.id] = p; }); }
  // task titles for reports that belong to a task
  const asgIds = REPORTS.map(r => r.assignment_id).filter(Boolean);
  if (asgIds.length) {
    const { data } = await sb.from('staff_task_assignees').select('id, task_id, staff_tasks(id, title)').in('id', asgIds);
    (data || []).forEach(a => { const t0 = Array.isArray(a.staff_tasks) ? a.staff_tasks[0] : a.staff_tasks; if (t0) TASKS[a.id] = t0; });
  }
}
async function act(fn, args, okMsg) {
  const { data, error } = await sb.rpc(fn, args);
  if (error) { toast(niceError(error), 'err'); return null; }
  if (okMsg) toast(okMsg);
  flushTelegram();
  await load();
  return data ?? true;
}
async function flushTelegram() {
  try {
    const { data: { session } } = await sb.auth.getSession();
    fetch(SUPABASE_URL + '/functions/v1/notify', { method: 'POST', body: JSON.stringify({ action: 'flush' }),
      headers: { 'Authorization': 'Bearer ' + session.access_token, 'apikey': SUPABASE_KEY, 'Content-Type': 'application/json' } }).catch(() => {});
  } catch {}
}

/* ---------------- routing ---------------- */
const toReview = () => REPORTS.filter(r => r.status === 'submitted' && r.author_id !== ME.user.id && (r.reviewer_id === ME.user.id || isAdmin()));
function route() {
  const h = location.hash, cur = h.slice(1).split('/')[0];
  const tabs = [['mine', 'rp_tab_mine']];
  if (MGR() || toReview().length) tabs.push(['review', 'rp_tab_review', toReview().length]);
  if (MGR()) tabs.push(['all', 'rp_tab_all']);
  tabs.push(['sig', 'rp_tab_sig']);
  const tab = (k) => { $('tabs').innerHTML = tabs.map(([key, label, n]) => `<a href="#${key}" class="${key === k ? 'on' : ''}">${esc(t(label))}${n ? ` <b class="tk-count">${n}</b>` : ''}</a>`).join(''); window.scrollTo({ top: 0 }); };
  if (/^r\d+$/.test(cur)) { tab(null); return viewDoc(+cur.slice(1)); }
  if (cur === 'new') { tab(null); return viewEditor(null, h.startsWith('#new/task/') ? +h.split('/')[2] : null); }
  if (cur === 'edit') { tab(null); return viewEditor(+h.split('/')[1], null); }
  const k = tabs.some(x => x[0] === cur) ? cur : 'mine';
  tab(k);
  ({ mine: viewMine, review: viewReview, all: viewAll, sig: viewSig })[k]();
}

// Only the author's unsent draft (sent reports are school documents and stay)
async function deleteDraft(r) {
  if (!(await ask(t('rp_del_draft_q', { x: r.title }), { danger: true, ok: t('rp_del_draft') }))) return;
  if (await act('report_delete_draft', { p_id: r.id }, t('rp_del_draft_ok'))) location.hash = '#mine';
}

/* ---------------- lists ---------------- */
const stBadge = (r) => `<span class="tk-st rp-${r.status}">${esc(t('rp_st_' + r.status))}</span>`;
function repCard(r) {
  return `<a class="card tk-card" href="#r${r.id}">
    <div class="tk-card-top">${stBadge(r)}${r.assignment_id ? `<span class="tk-tag">${esc(t('tk_title'))}</span>` : ''}${r.report_no ? `<span class="tk-no">${esc(r.report_no)}</span>` : ''}</div>
    <h3>${esc(r.title)}</h3>
    <div class="tk-meta"><span>${icon('calendar', 14)} ${esc(fmtDate(r.report_date))}</span><span>${icon('user', 14)} ${esc(nm(r.author_id))}</span>
      ${r.reviewer_id ? `<span>${icon('check', 14)} ${esc(nm(r.reviewer_id))}</span>` : ''}</div></a>`;
}
function viewMine() {
  const mine = REPORTS.filter(r => r.author_id === ME.user.id);
  $('view').innerHTML = `${!MYSIG?.sig_data ? `<div class="card rp-note">${icon('edit', 16)} ${esc(t('rp_sig_none'))} <a href="#sig">${esc(t('rp_sig_h'))} →</a></div>` : ''}
    <div class="tk-list">${mine.length ? mine.map(repCard).join('') : emptyState('file', t('rp_empty'))}</div>`;
}
function viewReview() {
  const q = toReview();
  $('view').innerHTML = `<div class="tk-list">${q.length ? q.map(repCard).join('') : emptyState('check', t('rp_empty_review'))}</div>`;
}
function viewAll() {
  const draw = () => {
    const s = state.q.trim().toLowerCase();
    const list = REPORTS.filter(r => r.status !== 'draft' && (!s || [r.title, nm(r.author_id), r.report_no].join(' ').toLowerCase().includes(s)));
    $('allList').innerHTML = list.length ? list.map(repCard).join('') : emptyState('file', t('rp_empty'));
  };
  $('view').innerHTML = `<div class="card tk-arch-f"><input id="rpQ" type="search" aria-label="${esc(t('rp_search'))}" placeholder="${esc(t('rp_search'))}" value="${esc(state.q)}"></div><div class="tk-list" id="allList"></div>`;
  $('rpQ').oninput = (e) => { state.q = e.target.value; draw(); };
  draw();
}

/* ---------------- signature pad ---------------- */
function mountPad(root, onSaved) {
  root.innerHTML = `<div class="rp-pad"><canvas width="900" height="320"></canvas><span class="rp-pad-hint">${esc(t('rp_sig_draw'))}</span></div>
    <div class="tk-acts"><button type="button" class="btn ghost sm" data-clear>${esc(t('rp_sig_clear'))}</button>
    <button type="button" class="btn sm" data-save>${icon('check', 15)} ${esc(t('rp_sig_save'))}</button></div>`;
  const c = root.querySelector('canvas'), g = c.getContext('2d');
  let drawing = false, last = null, inked = false;
  const pt = (e) => { const r = c.getBoundingClientRect(); return { x: (e.clientX - r.left) * c.width / r.width, y: (e.clientY - r.top) * c.height / r.height }; };
  g.lineCap = 'round'; g.lineJoin = 'round'; g.strokeStyle = '#0b2a6b'; g.lineWidth = 5;
  c.addEventListener('pointerdown', (e) => { drawing = true; last = pt(e); c.setPointerCapture(e.pointerId); root.querySelector('.rp-pad-hint').hidden = true; e.preventDefault(); });
  c.addEventListener('pointermove', (e) => {
    if (!drawing) return;
    const p = pt(e); g.beginPath(); g.moveTo(last.x, last.y); g.lineTo(p.x, p.y); g.stroke(); last = p; inked = true; e.preventDefault();
  });
  const stop = () => { drawing = false; };
  c.addEventListener('pointerup', stop); c.addEventListener('pointercancel', stop);
  root.querySelector('[data-clear]').onclick = () => { g.clearRect(0, 0, c.width, c.height); inked = false; root.querySelector('.rp-pad-hint').hidden = false; };
  root.querySelector('[data-save]').onclick = async () => {
    const png = inked && trimCanvas(c);
    if (!png) return toast(t('rp_sig_empty'), 'err');
    if (await act('my_signature_set', { p_sig: png }, t('rp_sig_saved'))) onSaved && onSaved();
  };
}
// Crop the drawing to its ink and return a small PNG (data URL)
function trimCanvas(c) {
  const g = c.getContext('2d'), d = g.getImageData(0, 0, c.width, c.height).data;
  let x0 = c.width, y0 = c.height, x1 = -1, y1 = -1;
  for (let y = 0; y < c.height; y++) for (let x = 0; x < c.width; x++) if (d[(y * c.width + x) * 4 + 3] > 10) {
    if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y;
  }
  if (x1 < 0 || x1 - x0 < 20) return null;
  const pad = 8, w = x1 - x0 + pad * 2, h = y1 - y0 + pad * 2, k = Math.min(1, 600 / w);
  const o = document.createElement('canvas'); o.width = Math.round(w * k); o.height = Math.round(h * k);
  o.getContext('2d').drawImage(c, x0 - pad, y0 - pad, w, h, 0, 0, o.width, o.height);
  return o.toDataURL('image/png');
}
function askSignature() {
  return new Promise((resolve) => {
    $('sigModal').hidden = false;
    mountPad($('sigPadModal'), () => { $('sigModal').hidden = true; resolve(true); });
    $('sigModal').onclick = (e) => { if (e.target.id === 'sigModal') { $('sigModal').hidden = true; resolve(false); } };
  });
}
function viewSig() {
  $('view').innerHTML = `<div class="tk-grid"><div class="card rp-sig">
      <div class="card-h"><h2><span class="ic">${icon('edit', 18)}</span> ${esc(t('rp_sig_h'))}</h2></div>
      <p class="muted">${esc(t('rp_sig_p'))}</p>
      ${MYSIG?.sig_data ? `<div class="rp-sig-now"><img src="${MYSIG.sig_data}" alt=""></div>` : `<p class="muted">${esc(t('rp_sig_none'))}</p>`}
      <div id="sigPad"></div>
      <p class="muted small">${esc(t('rp_sig_legal'))}</p></div>
    <aside>${isAdmin() ? `<div class="card rp-stamp"><div class="card-h"><h2><span class="ic">${icon('award', 18)}</span> ${esc(t('rp_stamp_h'))}</h2></div>
      <p class="muted small">${esc(t('rp_stamp_p'))}</p>
      <select id="stWho" aria-label="${esc(t('rp_f_reviewer'))}">${[{ id: ME.user.id, full_name: nm(ME.user.id) }, ...REVIEWERS].map(p => `<option value="${p.id}">${esc(p.full_name)}</option>`).join('')}</select>
      <label class="btn ghost sm tk-pick">${icon('upload', 15)} ${esc(t('rp_stamp_set'))}<input type="file" id="stFile" accept="image/png,image/jpeg" hidden></label></div>` : ''}</aside></div>`;
  mountPad($('sigPad'), () => route());
  if ($('stFile')) $('stFile').onchange = async (e) => {
    const f = e.target.files[0]; if (!f) return;
    const url = await shrinkImage(f, 420, 'image/png');
    act('signature_stamp_set', { p_profile: $('stWho').value, p_stamp: url }, t('rp_stamp_ok'));
  };
}
function shrinkImage(file, max, type) {
  return new Promise((ok, bad) => {
    const img = new Image(), u = URL.createObjectURL(file);
    img.onload = () => {
      const k = Math.min(1, max / Math.max(img.width, img.height));
      const c = document.createElement('canvas'); c.width = Math.round(img.width * k); c.height = Math.round(img.height * k);
      c.getContext('2d').drawImage(img, 0, 0, c.width, c.height); URL.revokeObjectURL(u); ok(c.toDataURL(type));
    };
    img.onerror = bad; img.src = u;
  });
}

/* ---------------- editor ---------------- */
async function viewEditor(id, asgId) {
  let r = id ? repOf(id) : null;
  if (id && (!r || r.author_id !== ME.user.id || !['draft', 'returned'].includes(r.status))) { location.hash = '#r' + id; return; }
  let task = null;
  if (!r && asgId) {
    const existing = REPORTS.find(x => x.assignment_id === asgId);
    if (existing) { location.hash = '#edit/' + existing.id; return; }
    const { data } = await sb.from('staff_task_assignees').select('id, status, staff_tasks(id, title, description)').eq('id', asgId).maybeSingle();
    task = data && (Array.isArray(data.staff_tasks) ? data.staff_tasks[0] : data.staff_tasks);
    if (!task) { location.hash = '#mine'; return; }
  }
  const linked = r ? r.assignment_id : asgId;
  const taskTitle = task?.title || (r && TASKS[r.assignment_id]?.title);
  const blocks = (r?.body || []).map(b => ({ ...b }));
  const today = new Date(); today.setMinutes(today.getMinutes() - today.getTimezoneOffset());
  $('view').innerHTML = `<a class="back" href="${r ? '#r' + r.id : '#mine'}">${icon('arrowLeft', 16)} ${esc(t('tk_back'))}</a>
  <div class="tk-form">
    <div class="card">
      <h2 class="tk-h">${esc(t(r ? 'rp_edit' : 'rp_new'))}</h2>
      ${taskTitle ? `<div class="tk-from box">${icon('check', 15)} ${esc(t('rp_for_task', { x: taskTitle }))}</div>` : ''}
      ${r?.status === 'returned' && r.review_note ? `<div class="tk-returned"><b>${esc(t('rp_return_note'))}:</b> ${esc(r.review_note)}</div>` : ''}
      <label for="eTitle">${esc(t('rp_f_title'))}</label><input id="eTitle" maxlength="200" value="${esc(r?.title || taskTitle || '')}">
      <div id="blocks" class="rp-blocks"></div>
      <div class="rp-add">
        <button type="button" class="btn ghost sm" data-add="h">${icon('plus', 14)} ${esc(t('rp_add_h'))}</button>
        <button type="button" class="btn ghost sm" data-add="p">${icon('plus', 14)} ${esc(t('rp_add_p'))}</button>
        <button type="button" class="btn ghost sm" data-add="list">${icon('plus', 14)} ${esc(t('rp_add_list'))}</button>
        <label class="btn ghost sm">${icon('image', 14)} ${esc(t('rp_add_photo'))}<input type="file" id="ePhotos" accept="image/*" multiple hidden></label>
        ${RDX_ON ? `<button type="button" class="btn sm rdx-open" id="eDraft">${icon('star', 14)} ${esc(t('rd_btn'))}</button>` : ''}
        <span class="muted small" id="eMsg"></span>
      </div>
    </div>
    <aside class="card">
      <div class="fgrid one">
        <div><label for="eDate">${esc(t('rp_f_date'))}</label><input id="eDate" type="date" value="${esc(r?.report_date || today.toISOString().slice(0, 10))}"></div>
        ${linked ? '' : `<div><label for="eRev">${esc(t('rp_f_reviewer'))}</label><select id="eRev"><option value="">${esc(t('rp_f_choose'))}</option>
          ${REVIEWERS.map(p => `<option value="${p.id}" ${r?.reviewer_id === p.id ? 'selected' : ''}>${esc(p.full_name)}${p.job_title ? ' — ' + esc(p.job_title) : ''}</option>`).join('')}</select></div>`}
      </div>
      <button class="btn ghost tk-wide" id="eSave">${icon('check', 16)} ${esc(t('rp_save'))}</button>
      <button class="btn tk-wide" id="eSend">${icon('send', 16)} ${esc(t('rp_send'))}</button>
      ${r && r.status === 'draft' && !r.author_signed_at ? `<button class="btn danger sm tk-wide" id="eDel">${icon('trash', 15)} ${esc(t('rp_del_draft'))}</button>` : ''}
    </aside>
  </div>`;
  const form = $('view').querySelector('.tk-form'), box = $('blocks'), fTitle = $('eTitle'), fDate = $('eDate'), msg = $('eMsg');   // kept: the person may leave while photos upload
  const draw = async () => {
    box.innerHTML = blocks.length ? blocks.map((b, i) => `<div class="rp-block" data-i="${i}">
      <div class="rp-block-h"><span class="tk-tag">${esc(t(b.t === 'h' ? 'rp_add_h' : b.t === 'list' ? 'rp_add_list' : b.t === 'photo' ? 'rp_add_photo' : 'rp_add_p'))}</span>
        <span><button type="button" class="iconbtn sm" data-mv="-1" title="${esc(t('rp_up'))}">${icon('up', 15)}</button>
        <button type="button" class="iconbtn sm" data-mv="1" title="${esc(t('rp_down'))}">${icon('down', 15)}</button>
        <button type="button" class="iconbtn sm" data-del title="${esc(t('rp_del_block'))}">${icon('trash', 15)}</button></span></div>
      ${b.t === 'photo' ? `<div class="rp-photo-ed"><img data-photo="${esc(b.path)}" alt=""><input data-cap aria-label="${esc(t('rp_caption'))}" placeholder="${esc(t('rp_caption'))}" value="${esc(b.caption || '')}"></div>`
        : b.t === 'h' ? `<input data-txt aria-label="${esc(t('rp_add_h'))}" class="rp-h-in" value="${esc(b.text || '')}">`
        : `<textarea data-txt aria-label="${esc(t(b.t === 'list' ? 'rp_add_list' : 'rp_add_p'))}" rows="${b.t === 'list' ? 4 : 5}" placeholder="${b.t === 'list' ? esc(t('rp_list_hint')) : ''}">${esc(b.text || '')}</textarea>`}</div>`).join('')
      : `<p class="muted rp-start">${esc(t('rp_start'))}</p>`;
    box.querySelectorAll('.rp-block').forEach(el => {
      const i = +el.dataset.i;
      el.querySelector('[data-txt]')?.addEventListener('input', (e) => { blocks[i].text = e.target.value; });
      el.querySelector('[data-cap]')?.addEventListener('input', (e) => { blocks[i].caption = e.target.value; });
      el.querySelector('[data-del]').onclick = () => { blocks.splice(i, 1); draw(); };
      el.querySelectorAll('[data-mv]').forEach(b => b.onclick = () => { const j = i + +b.dataset.mv; if (j < 0 || j >= blocks.length) return; [blocks[i], blocks[j]] = [blocks[j], blocks[i]]; draw(); });
    });
    await fillPhotos(box);
  };
  // keep the editor's content on this device until it is saved (title, date, text blocks, uploaded photos)
  const store = draftStore('report-' + (r ? r.id : asgId ? 'task' + asgId : 'new'));
  const dr = store.get();
  const baseAt = r ? new Date(r.updated_at).getTime() : 0;
  if (dr && dr.v && dr.at > baseAt && JSON.stringify(dr.v.blocks) !== JSON.stringify(blocks)) {
    const orig = { title: $('eTitle').value, date: $('eDate').value, blocks: JSON.parse(JSON.stringify(blocks)) };
    $('eTitle').value = dr.v.title ?? $('eTitle').value; if (dr.v.date) $('eDate').value = dr.v.date;
    blocks.splice(0, blocks.length, ...dr.v.blocks);
    draftNote($('eTitle').closest('.card'), dr.at, () => { $('eTitle').value = orig.title; $('eDate').value = orig.date; blocks.splice(0, blocks.length, ...orig.blocks); store.clear(); draw(); });
  }
  let stm;
  const keep = () => { clearTimeout(stm); stm = setTimeout(() => store.put({ title: fTitle.value, date: fDate.value, blocks }), 500); };
  // on the form, not on #view: #view outlives the editor, and an old editor would write into its draft from the next page
  form.addEventListener('input', keep); form.addEventListener('click', (e) => { if (e.target.closest('[data-add], [data-del], [data-mv]')) setTimeout(keep, 0); });
  draw();
  $('view').querySelectorAll('[data-add]').forEach(b => b.onclick = () => { blocks.push({ t: b.dataset.add, text: '' }); draw().then(() => { const all = $('blocks').querySelectorAll('[data-txt]'); all[all.length - 1]?.focus(); }); });
  $('ePhotos').onchange = async (e) => {
    const list = [...e.target.files]; e.target.value = '';
    let i = 0;
    for (const f0 of list) {
      msg.textContent = t('rp_uploading', { i: ++i, n: list.length });
      try {
        const f = await compressImage(f0, 1800, 0.85);
        const up = await r2Upload(f, { purpose: 'task-report', name: f.name });
        blocks.push({ t: 'photo', path: 'r2:' + up.id, caption: '', name: f0.name });
      } catch (err) { toast(f0.name + ': ' + niceError(err), 'err'); }
    }
    msg.textContent = ''; draw(); keep();
  };
  let saving = false;   // two quick presses on a new report made two drafts
  const save = async () => {
    if (saving) return null;
    const title = $('eTitle').value.trim();
    if (title.length < 3) { toast(t('rp_need_title'), 'err'); return null; }
    saving = true; try { return await saveNow(title); } finally { saving = false; }
  };
  const saveNow = async (title) => {
    const body = blocks.filter(b => b.t === 'photo' || (b.text || '').trim());
    const rid = await act('report_save', { p_id: r ? r.id : null, p_assignment: r ? null : asgId, p_title: title, p_date: $('eDate').value || null,
      p_body: body, p_reviewer: $('eRev') ? ($('eRev').value || null) : null });
    if (rid) { r = repOf(rid); store.clear(); clearTimeout(stm); }
    return rid;
  };
  if ($('eDraft')) $('eDraft').onclick = () => RDX.open(async (res) => {
    const has = blocks.some(b => b.t === 'photo' || (b.text || '').trim());
    const add = res.blocks.map(b => ({ t: b.t, text: b.text }));
    if (has && (await ask(t('rd_replace_q'), { ok: t('rd_replace_ok'), danger: false }))) blocks.splice(0, blocks.length, ...add);
    else blocks.push(...add);
    if (res.title && !$('eTitle').value.trim()) $('eTitle').value = res.title;
    await draw(); keep(); toast(t('rd_done'));
  });
  if ($('eDel')) $('eDel').onclick = () => deleteDraft(r);
  $('eSave').onclick = async () => { const rid = await save(); if (rid) { toast(t('rp_saved')); location.hash = '#edit/' + rid; } };
  $('eSend').onclick = async () => {
    if (!blocks.some(b => b.t === 'photo' || (b.text || '').trim())) return toast(t('rp_need_body'), 'err');
    if ($('eRev') && !$('eRev').value) return toast(t('rp_need_reviewer'), 'err');
    if (!(await ask(t('rp_send_confirm'), { key: 'rp_send_confirm' }))) return;
    const rid = await save(); if (!rid) return;
    if (!MYSIG?.sig_data && !(await askSignature())) { location.hash = '#edit/' + rid; return; }
    if (await act('report_sign_send', { p_id: rid }, t('rp_sent'))) location.hash = '#r' + rid; else location.hash = '#edit/' + rid;
  };
}
// Photos are private: ask the files function for short-lived links (cached for this page)
async function fillPhotos(root) {
  for (const img of root.querySelectorAll('img[data-photo]')) {
    const p = img.dataset.photo;
    if (!PHOTO_URL[p]) PHOTO_URL[p] = await signedUrl(p);
    if (PHOTO_URL[p]) img.src = PHOTO_URL[p];
  }
}

/* ---------------- the document ---------------- */
function docHtml(r) {
  const block = (b) => b.t === 'h' ? `<h3>${esc(b.text)}</h3>`
    : b.t === 'list' ? `<ul>${b.text.split('\n').map(x => x.trim()).filter(Boolean).map(x => `<li>${esc(x)}</li>`).join('')}</ul>`
    : b.t === 'photo' ? `<figure><img data-photo="${esc(b.path)}" alt="">${b.caption ? `<figcaption>${esc(b.caption)}</figcaption>` : ''}</figure>`
    : b.text.split(/\n{2,}/).map(par => `<p>${esc(par).replace(/\n/g, '<br>')}</p>`).join('');
  const ok = r.status === 'approved';
  const url = ok ? `${VERIFY_URL}?n=${encodeURIComponent(r.report_no)}&c=${encodeURIComponent(r.check_code)}` : '';
  const sigBox = (label, who, sig, at, stamp) => `<div class="doc-sig"><span class="doc-sig-l">${esc(t(label))}</span>
    <div class="doc-sig-img">${sig ? `<img src="${sig}" alt="">` : ''}${stamp ? `<img class="doc-stamp" src="${stamp}" alt="">` : ''}</div>
    <div class="doc-sig-who"><b>${esc(nm(who))}</b>${pos(who) ? `<small>${esc(pos(who))}</small>` : ''}<small>${at ? esc(t('rp_signed_at', { d: fmtDateTime(at) })) : esc(t('rp_waiting'))}</small></div></div>`;
  return `<article class="doc ${ok ? '' : 'draft'}">
    ${ok ? '' : `<div class="doc-mark">${esc(t('rp_draft_mark'))}</div>`}
    <header class="doc-head"><img src="/logo-80.png" alt=""><div><b>${esc(t('school'))}</b><span>kegeyliqm.uz</span></div>
      ${r.report_no ? `<span class="doc-no">${esc(r.report_no)}</span>` : ''}</header>
    <h1 class="doc-title">${esc(r.title)}</h1>
    <p class="doc-date">${esc(fmtDate(r.report_date))}${r.assignment_id && TASKS[r.assignment_id] ? ` · ${esc(t('rp_for_task', { x: TASKS[r.assignment_id].title }))}` : ''}</p>
    <div class="doc-body">${(r.body || []).map(block).join('')}</div>
    <div class="doc-sigs">${sigBox('rp_author', r.author_id, r.author_sig, r.author_signed_at)}
      ${r.reviewer_id ? sigBox('rp_accepted_by', r.reviewer_id, ok ? r.reviewer_sig : null, ok ? r.reviewed_at : null, ok ? r.reviewer_stamp : null) : ''}</div>
    ${ok ? `<footer class="doc-foot"><div class="slip-qr">${QR.svg(url, { ecl: 'M', dark: '#0b3a48', border: 0 })}</div>
      <div><b>${esc(t('tk_report_no'))}: ${esc(r.report_no)}</b><br><b>${esc(t('tk_check_code'))}: <span class="slip-code">${esc(r.check_code)}</span></b>
      <p>${esc(t('tk_slip_check'))}</p>${r.content_sha256 ? `<small>${esc(t('rp_check_fp'))}: ${esc(r.content_sha256)}</small>` : ''}</div></footer>` : ''}
  </article>`;
}
async function viewDoc(id) {
  const r = repOf(id);
  if (!r) { $('view').innerHTML = emptyState('shield', t('something_wrong')); return; }
  const mineDraft = r.author_id === ME.user.id && ['draft', 'returned'].includes(r.status);
  const canReview = r.status === 'submitted' && r.author_id !== ME.user.id && (r.reviewer_id === ME.user.id || isAdmin());
  const taskRef = r.assignment_id && TASKS[r.assignment_id];
  $('view').innerHTML = `<a class="back" href="#mine">${icon('arrowLeft', 16)} ${esc(t('tk_back'))}</a>
    <div class="rp-bar card">${stBadge(r)}
      <button class="btn sm" id="dPdf">${icon('download', 15)} ${esc(t('rp_pdf'))}</button>
      ${mineDraft ? `<a class="btn ghost sm" href="#edit/${r.id}">${icon('edit', 15)} ${esc(t('rp_edit'))}</a>
        <button class="btn sm" id="dSend">${icon('send', 15)} ${esc(t('rp_send'))}</button>` : ''}
      ${mineDraft && r.status === 'draft' && !r.author_signed_at ? `<button class="btn danger sm" id="dDel">${icon('trash', 15)} ${esc(t('rp_del_draft'))}</button>` : ''}
      ${isAdmin() && r.status === 'approved' && r.report_no ? `<button class="btn danger sm" id="dDelDoc">${icon('trash', 15)} ${esc(t('dd_title'))}</button>` : ''}
      ${taskRef ? `<a class="btn ghost sm" href="tasks.html#t${taskRef.id}">${icon('check', 15)} ${esc(t('rp_open_task'))}</a>` : ''}
      <span class="muted small">${esc(t('rp_pdf_hint'))}</span></div>
    ${r.status === 'returned' && r.review_note ? `<div class="tk-returned">${esc(t('rp_return_note'))}: ${esc(r.review_note)}</div>` : ''}
    ${canReview ? `<div class="card rp-review"><textarea id="dNote" rows="2" aria-label="${esc(t('rp_return_note'))}" placeholder="${esc(t('tk_note_opt'))}"></textarea>
      <div class="tk-acts"><button class="btn" id="dOk">${icon('check', 16)} ${esc(t('rp_accept'))}</button>
      <button class="btn ghost" id="dBack">${icon('reply', 16)} ${esc(t('rp_return'))}</button></div></div>` : ''}
    <div class="doc-wrap" id="docBox">${docHtml(r)}</div>`;
  await fillPhotos($('docBox'));
  $('dPdf').onclick = () => printDoc(r);
  if ($('dDel')) $('dDel').onclick = () => deleteDraft(r);
  if ($('dDelDoc')) $('dDelDoc').onclick = async () => { if (await askDeleteDocument(r.report_no, r.title)) { await load(); location.hash = '#all'; } };
  if ($('dSend')) $('dSend').onclick = async () => {
    if (!(await ask(t('rp_send_confirm'), { key: 'rp_send_confirm' }))) return;
    if (!MYSIG?.sig_data && !(await askSignature())) return;
    if (await act('report_sign_send', { p_id: r.id }, t('rp_sent'))) route();
  };
  if ($('dOk')) $('dOk').onclick = async () => {
    if (!MYSIG?.sig_data && !(await askSignature())) return;
    const no = await act('report_review', { p_id: r.id, p_approve: true, p_note: $('dNote').value });
    if (no) { toast(t('tk_approved_ok', { no: repOf(r.id)?.report_no || no })); route(); }
  };
  if ($('dBack')) $('dBack').onclick = async () => {
    const note = $('dNote').value.trim();
    if (!note) { $('dNote').placeholder = t('tk_return_why'); $('dNote').classList.add('need'); $('dNote').focus(); return; }
    if (await act('report_review', { p_id: r.id, p_approve: false, p_note: note })) route();
  };
}
async function printDoc(r) {
  $('printArea').innerHTML = docHtml(r);
  await fillPhotos($('printArea'));
  await Promise.all([...$('printArea').querySelectorAll('img')].map(i => i.complete ? null : new Promise(ok => { i.onload = i.onerror = ok; })));
  document.body.classList.add('print-slip');
  setTimeout(() => window.print(), 60);
}
window.addEventListener('afterprint', () => document.body.classList.remove('print-slip'));
