/* ===== Student page · Documents (student_documents, sql/35) =====
   Spravka, mandat, kvota, application, school-leaving certificate… kept in Cloudflare R2, folder "student-docs".
   The admin and the class teacher see the list (database rules); only the admin can open, add or delete files
   (the files function). PDFs and photos are made smaller in the browser before upload.
   Passports, ID cards and STIR numbers are never kept here. */
let DOCS = null, DOCS_ERR = null;
const SD_KINDS = ['spravka', 'mandat', 'kvota', 'application', 'shahodatnama', 'certificate', 'other'];
const SD_IC = { spravka: 'file', mandat: 'award', kvota: 'flag', application: 'edit', shahodatnama: 'book', certificate: 'star', other: 'file' };
const sdAdmin = () => ME.profile.role === 'admin';

function sdLoad(sid) {
  DOCS = null; DOCS_ERR = null;
  return sb.from('student_documents').select('id, kind, title, file_path, file_name, size_kb, source, created_at').eq('student_id', sid)
    .order('created_at', { ascending: false }).then(r => { DOCS = r.error ? [] : r.data || []; DOCS_ERR = r.error || null; });
}

function sdCard() {
  if (DOCS === null) return '';
  const head = `<div class="card-h"><h2><span class="ic">${icon('file', 18)}</span>${esc(t('sd_title'))}${DOCS.length ? ` <small class="muted">${DOCS.length}</small>` : ''}</h2>
    ${sdAdmin() && !DOCS_ERR ? `<button class="btn sm" type="button" data-sd="add">${icon('plus', 15)} ${esc(t('sd_add'))}</button>` : ''}</div>`;
  if (DOCS_ERR) return `<div class="card sd-card">${head}${emptyState('shield', tableMissing(DOCS_ERR) ? t('sd_not_ready') : niceError(DOCS_ERR))}</div>`;
  // group by kind, in a fixed order
  const groups = SD_KINDS.map(k => [k, DOCS.filter(d => d.kind === k)]).filter(g => g[1].length);
  const row = (d) => {
    const name = d.title || d.file_name || t('sd_k_' + d.kind);
    return `<li class="sd-row"><span class="sd-ic sd-k-${d.kind}">${icon(SD_IC[d.kind] || 'file', 16)}</span>
      <span class="sd-tx"><b title="${esc(name)}">${esc(name)}</b><small class="muted">${esc(fmtDate(d.created_at))}${d.size_kb ? ` · ${d.size_kb} KB` : ''}${(d.source || '').startsWith('notion:') ? ` · ${esc(t('sd_from_notion'))}` : ''}</small></span>
      ${sdAdmin() ? `<span class="sd-acts"><button class="btn ghost sm" type="button" data-sd="open" data-id="${d.id}">${icon('eye', 14)} <span>${esc(t('sd_open'))}</span></button>
        <button class="iconbtn" type="button" data-sd="del" data-id="${d.id}" title="${esc(t('sd_del'))}" aria-label="${esc(t('sd_del'))}">${icon('trash', 15)}</button></span>` : ''}</li>`;
  };
  return `<div class="card sd-card">${head}
    <p class="sd-note">${icon('shield', 14)} ${esc(t('sd_private'))}</p>
    ${groups.length ? groups.map(([k, list]) => `<h3 class="sd-h">${esc(t('sd_k_' + k))} <small class="muted">${list.length}</small></h3><ul class="sd-list">${list.map(row).join('')}</ul>`).join('')
      : emptyState('file', t('sd_none'))}</div>`;
}

/* ---------- add (admin) ---------- */
(function sdDialog() {
  const d = document.createElement('dialog');
  d.id = 'sdDlg'; d.className = 'sd-dlg';
  d.innerHTML = `<form method="dialog" id="sdForm" novalidate>
    <h2>${icon('file', 20)} ${esc(t('sd_add'))}</h2>
    <div class="fgrid">
      <div class="full"><label>${esc(t('sd_kind'))}</label><div class="sd-kinds">${SD_KINDS.map((k, i) => `<label class="sd-kind"><input type="radio" name="kind" value="${k}"${i ? '' : ' checked'}><span>${icon(SD_IC[k], 15)} ${esc(t('sd_k_' + k))}</span></label>`).join('')}</div></div>
      <div class="full"><label for="sdTitle">${esc(t('sd_name'))}</label><input id="sdTitle" name="title" maxlength="200"></div>
      <div class="full"><label for="sdFile">${esc(t('sd_file'))}</label><input id="sdFile" name="file" type="file" accept="application/pdf,image/*" required></div>
    </div>
    <p class="err-text" id="sdErr" hidden></p>
    <p class="muted small" id="sdBusy" hidden>${esc(t('sd_working'))}</p>
    <div class="dlg-actions"><button class="btn ghost" value="cancel" formnovalidate>${esc(t('cancel'))}</button>
      <button class="btn" id="sdSave" value="default">${icon('upload', 16)} ${esc(t('sd_add'))}</button></div></form>`;
  document.body.appendChild(d);
  const f = d.querySelector('form'), err = (m) => { $('sdErr').textContent = m; $('sdErr').hidden = !m; };
  f.addEventListener('submit', async (e) => {
    e.preventDefault();
    if (e.submitter && e.submitter.value === 'cancel') return d.close();
    const file = f.file.files[0];
    if (!file) return err(t('sd_need_file'));
    if (file.size > 40 * 1024 * 1024) return err(t('file_too_big', { x: file.name }));
    err(''); $('sdSave').disabled = true; $('sdBusy').hidden = false;
    let up = null;
    try {
      // make it smaller first: PDF scans re-saved as JPEG inside, photos resized
      let small = file;
      if (file.type === 'application/pdf' || /\.pdf$/i.test(file.name)) {
        const bytes = new Uint8Array(await file.arrayBuffer()), out = await compressPdf(bytes);
        if (out.length < bytes.length) small = new File([out], file.name, { type: 'application/pdf' });
      } else small = await compressImage(file);
      up = await r2Upload(small, { purpose: 'student-docs', name: file.name });
      const kb = Math.round(small.size / 1024);
      const { error } = await sb.from('student_documents').insert({ student_id: S.id, kind: f.kind.value, title: f.title.value.trim() || null,
        file_path: 'r2:' + up.id, file_name: file.name.slice(0, 200), size_kb: kb });
      if (error) throw error;
      d.close();
      toast(t('sd_saved', { k: kb }) + (small !== file ? ' · ' + t('sd_smaller', { a: Math.round(file.size / 1024), b: kb }) : ''));
      await sdLoad(S.id); sdRefresh();
    } catch (ex) {
      if (up) filesApi({ action: 'delete', id: up.id }).catch(() => {});
      err(niceError(ex));
    } finally { $('sdSave').disabled = false; $('sdBusy').hidden = true; }
  });
})();
function sdRefresh() { const c = document.querySelector('.sd-card'); if (c) { c.outerHTML = sdCard(); hydrateIcons(); } }

$('box').addEventListener('click', async (e) => {
  const b = e.target.closest('[data-sd]'); if (!b) return;
  const a = b.dataset.sd, doc = DOCS && DOCS.find(x => String(x.id) === b.dataset.id);
  if (a === 'add') { $('sdForm').reset(); $('sdErr').hidden = true; return $('sdDlg').showModal(); }
  if (a === 'open' && doc) {
    const w = window.open('', '_blank');   // opened now, so pop-up blockers allow it
    b.disabled = true;
    try { const j = await filesApi({ action: 'sign-download', id: doc.file_path.slice(3) }); if (w) w.location.href = j.url; else location.href = j.url; }
    catch (ex) { if (w) w.close(); toast(niceError(ex), 'err'); }
    finally { b.disabled = false; }
    return;
  }
  if (a === 'del' && doc) {
    if (!confirm(t('sd_del_q', { x: doc.title || doc.file_name || t('sd_k_' + doc.kind) }))) return;
    b.disabled = true;
    const { error } = await sb.from('student_documents').delete().eq('id', doc.id);
    if (error) { b.disabled = false; return toast(niceError(error), 'err'); }
    filesApi({ action: 'delete', id: doc.file_path.slice(3) }).catch(() => {});
    toast(t('sd_deleted'));
    await sdLoad(S.id); sdRefresh();
  }
});
