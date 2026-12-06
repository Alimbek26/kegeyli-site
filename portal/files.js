// ===== Files: staff upload photos and documents to Cloudflare R2 and copy their links =====
// Uploads go through the Edge Function "files" (portal/functions/files). Public files get a permanent link
// that can be pasted into news posts and pages; "staff only" files open with a 10-minute signed link.
const $ = (id) => document.getElementById(id);
const FREE_BYTES = 10 * 1024 * 1024 * 1024; // R2 free tier: 10 GB
const FOLDERS = ['news', 'gallery', 'documents', 'site', 'general'];
let ME = null, FILES = [], FILTER = 'all';

(async () => {
  ME = await getMe();
  if (!ME) return location.replace('index.html?next=' + encodeURIComponent(location.pathname));
  if (!isStaff(ME.profile)) return location.replace('dashboard.html');
  fillUser(ME.profile, ME.user);
  $('nav').innerHTML = navHtml('fl_title', ME.profile);
  $('folder').innerHTML = FOLDERS.map(f => `<option value="${f}">${esc(t('fl_f_' + f))}</option>`).join('');
  $('chips').innerHTML = ['all', 'public', 'private', 'image', 'doc'].map(k =>
    `<button type="button" class="chip ${k === 'all' ? 'on' : ''}" data-f="${k}">${esc(t('fl_c_' + k))}</button>`).join('');
  hydrateIcons();
  setVisHint();
  document.querySelectorAll('input[name=vis]').forEach(r => r.addEventListener('change', setVisHint));
  $('chips').addEventListener('click', (e) => {
    const b = e.target.closest('[data-f]'); if (!b) return;
    FILTER = b.dataset.f;
    $('chips').querySelectorAll('.chip').forEach(c => c.classList.toggle('on', c === b));
    render();
  });
  $('q').addEventListener('input', render);
  $('mine').addEventListener('change', render);
  wireDrop();
  load();
})();

const visValue = () => document.querySelector('input[name=vis]:checked').value;
function setVisHint() { $('visHint').textContent = t(visValue() === 'public' ? 'fl_public_hint' : 'fl_private_hint'); }
const kindOf = (f) => (/^image\//.test(f.mime || '') ? 'image' : /pdf/.test(f.mime || '') ? 'pdf' : 'file');

/* ---------- Upload ---------- */
function wireDrop() {
  const d = $('drop'), inp = $('fileIn');
  d.addEventListener('click', () => inp.click());
  d.addEventListener('keydown', (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); inp.click(); } });
  inp.addEventListener('change', () => { if (inp.files.length) uploadAll([...inp.files]); inp.value = ''; });
  ['dragenter', 'dragover'].forEach(ev => d.addEventListener(ev, (e) => { e.preventDefault(); d.classList.add('over'); }));
  ['dragleave', 'drop'].forEach(ev => d.addEventListener(ev, (e) => { e.preventDefault(); d.classList.remove('over'); }));
  d.addEventListener('drop', (e) => { const fl = [...(e.dataTransfer?.files || [])]; if (fl.length) uploadAll(fl); });
  // Paste a screenshot or photo straight onto the page
  document.addEventListener('paste', (e) => {
    const fl = [...(e.clipboardData?.files || [])];
    if (fl.length && !e.target.closest('input, textarea')) { e.preventDefault(); uploadAll(fl); }
  });
}

async function uploadAll(list) {
  const visibility = visValue(), purpose = $('folder').value, shrink = $('shrink').checked;
  let ok = 0;
  for (const original of list) {
    const row = document.createElement('div');
    row.className = 'fl-q';
    row.innerHTML = `<span class="fl-th">${icon(/^image\//.test(original.type) ? 'image' : 'file', 20)}</span>
      <div><div class="nm">${esc(original.name)}</div><small>${esc(t('uploading'))}</small><div class="prog"><i></i></div></div><span></span>`;
    $('queue').prepend(row);
    const bar = row.querySelector('.prog i'), note = row.querySelector('small'), end = row.lastElementChild;
    try {
      const f = shrink ? await compressImage(original, 2000, 0.85) : original;
      const up = await r2Upload(f, { visibility, purpose, name: f.name, onPct: (p) => { bar.style.width = Math.round(p * 100) + '%'; } });
      bar.style.width = '100%';
      row.classList.add('done');
      note.textContent = fmtSize(f.size) + (f.size < original.size ? ' · ' + t('fl_saved', { x: fmtSize(original.size - f.size) }) : '');
      if (up.public_url) {
        if (/^image\//.test(f.type)) row.firstElementChild.innerHTML = `<img src="${esc(up.public_url)}" alt="">`;
        end.innerHTML = `<button type="button" class="btn sm" data-copy="${esc(up.public_url)}">${icon('paste', 15)} ${esc(t('fl_copy'))}</button>`;
      } else end.innerHTML = icon('check', 20);
      ok++;
    } catch (e) {
      row.classList.add('fail');
      note.textContent = niceError(e);
    }
  }
  if (ok) { toast(t('fl_done', { n: ok })); load(); }
}

/* ---------- List ---------- */
async function load() {
  try {
    const r = await filesApi({ action: 'list', limit: 500 });
    FILES = r.files || [];
  } catch (e) {
    $('list').innerHTML = emptyState('x', niceError(e));
    return;
  }
  const total = FILES.reduce((s, f) => s + (f.size || 0), 0);
  $('usage').hidden = false;
  $('usageText').textContent = t('fl_usage', { x: total ? fmtSize(total) : '0 MB', y: '10 GB' });
  $('usageBar').style.width = (total ? Math.max(1, Math.min(100, total / FREE_BYTES * 100)) : 0) + '%';
  render();
}

function render() {
  const q = $('q').value.trim().toLowerCase(), mine = $('mine').checked;
  const list = FILES.filter(f => (!mine || f.mine)
    && (FILTER === 'all' || (FILTER === 'public' && f.visibility === 'public') || (FILTER === 'private' && f.visibility === 'private')
      || (FILTER === 'image' && kindOf(f) === 'image') || (FILTER === 'doc' && kindOf(f) !== 'image'))
    && (!q || (f.name + ' ' + (f.owner_name || '') + ' ' + f.purpose).toLowerCase().includes(q)));
  if (!list.length) { $('list').innerHTML = emptyState('file', t(FILES.length ? 'fl_none_match' : 'fl_none')); return; }
  const canDel = (f) => f.mine || ME.profile.role === 'admin';
  $('list').innerHTML = list.map(f => {
    const k = kindOf(f);
    const th = k === 'image' && f.public_url ? `<img src="${esc(f.public_url)}" alt="" loading="lazy">` : icon(k === 'image' ? 'image' : 'file', 22);
    return `<div class="fl-row">
      <span class="fl-th ${k === 'pdf' ? 'pdf' : ''}">${th}</span>
      <div><div class="nm" title="${esc(f.name)}">${esc(f.name)}</div>
        <div class="meta"><span class="fl-tag ${f.visibility === 'private' ? 'priv' : ''}">${esc(t(f.visibility === 'public' ? 'fl_public' : 'fl_private'))}</span>
          <span>${esc(TR['fl_f_' + f.purpose] ? t('fl_f_' + f.purpose) : f.purpose)}</span>
          <span>${fmtSize(f.size || 0)}</span><span>${esc(fmtDate(f.created_at))}</span>
          ${f.owner_name ? `<span>${icon('user', 12)} ${esc(f.owner_name)}</span>` : ''}</div></div>
      <div class="acts">
        ${f.public_url ? `<button type="button" class="btn sm" data-copy="${esc(f.public_url)}">${icon('paste', 15)} ${esc(t('fl_copy'))}</button>` : ''}
        <button type="button" class="btn sm ghost" data-open="r2:${esc(f.id)}">${icon('eye', 15)} ${esc(t('open'))}</button>
        <button type="button" class="btn sm ghost" data-dl="${esc(f.id)}" title="${esc(t('fl_download'))}">${icon('download', 15)}</button>
        ${canDel(f) ? `<button type="button" class="btn sm danger" data-del="${esc(f.id)}" title="${esc(t('delete'))}">${icon('trash', 15)}</button>` : ''}
      </div></div>`;
  }).join('');
}

/* ---------- Actions ---------- */
document.addEventListener('click', async (e) => {
  const c = e.target.closest('[data-copy]');
  if (c) {
    try { await navigator.clipboard.writeText(c.dataset.copy); toast(t('fl_copied')); }
    catch { prompt(t('fl_copy'), c.dataset.copy); }
    return;
  }
  const dl = e.target.closest('[data-dl]');
  if (dl) {
    const url = await signedUrl('r2:' + dl.dataset.dl, true);
    if (url) location.href = url;
    return;
  }
  const del = e.target.closest('[data-del]');
  if (del) {
    const f = FILES.find(x => x.id === del.dataset.del);
    if (!f || !(await ask(t(f.visibility === 'public' ? 'fl_del_public' : 'fl_del', { x: f.name }), { danger: true }))) return;
    del.disabled = true;
    try { await filesApi({ action: 'delete', id: f.id }); toast(t('fl_deleted')); FILES = FILES.filter(x => x.id !== f.id); render(); }
    catch (err) { del.disabled = false; toast(niceError(err), 'err'); }
  }
});
