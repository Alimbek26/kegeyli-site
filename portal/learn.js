if (!FEATURES.lessons) location.replace('dashboard.html');
let ME = null, LESSONS = [], subjectFilter = '', ED = null;
const $ = (id) => document.getElementById(id);
const canManage = (l) => isStaff(ME.profile) && (l.created_by === ME.user.id || ME.profile.role === 'admin');

(async () => {
  ME = await getMe();
  if (!ME) return location.replace('index.html');
  if (!isMember(ME.profile)) return location.replace('dashboard.html');
  fillUser(ME.profile, ME.user);
  $('nav').innerHTML = navHtml('lessons', ME.profile);
  $('newBtn').hidden = !isStaff(ME.profile);
  $('subjectList').innerHTML = SUBJECTS.map(s => `<option>${esc(s)}</option>`).join('');
  window.addEventListener('hashchange', route);
  await load();
  route();
})();

async function load() {
  const { data, error } = await sb.from('lessons').select('*').order('created_at', { ascending: false });
  if (error) return toast(niceError(error), 'err');
  LESSONS = data || [];
}

function show(id) {
  ['vList', 'vLesson', 'vEdit'].forEach(v => $(v).hidden = v !== id);
  window.scrollTo({ top: 0 });
}
function route() {
  const h = location.hash;
  if (h === '#new' && isStaff(ME.profile)) return openEditor(null);
  if (h.startsWith('#edit/')) return openEditor(+h.split('/')[1]);
  if (h.startsWith('#lesson/')) return openLesson(+h.split('/')[1]);
  show('vList'); renderList();
}

/* ---------- Library ---------- */
function renderList() {
  const subjects = [...new Set(LESSONS.map(l => l.subject).filter(Boolean))].sort();
  $('listSub').textContent = t('n_lessons', { n: LESSONS.filter(l => l.published).length });
  $('subjectChips').innerHTML = [['', t('all')], ...subjects.map(s => [s, s])]
    .map(([v, l]) => `<button class="chip ${subjectFilter === v ? 'on' : ''}" data-s="${esc(v)}">${esc(l)}</button>`).join('');
  const q = $('search').value.trim().toLowerCase();
  const list = LESSONS.filter(l => (!subjectFilter || l.subject === subjectFilter) &&
    (!q || (l.title + ' ' + (l.body || '') + ' ' + (l.subject || '')).toLowerCase().includes(q)));
  $('lessonGrid').innerHTML = list.length ? list.map(l => {
    const snippet = (l.body || '').replace(/[#*\-•]/g, '').replace(/\s+/g, ' ').trim().slice(0, 130);
    return `<a class="card lesson-card" href="#lesson/${l.id}">
      <div class="lc-cover ${youtubeId(l.video_url) ? 'has-video' : ''}" ${youtubeId(l.video_url) ? `style="background-image:url(https://i.ytimg.com/vi/${youtubeId(l.video_url)}/mqdefault.jpg)"` : ''}>
        ${youtubeId(l.video_url) ? `<span class="play">${icon('play', 22)}</span>` : `<span class="lc-ic">${icon('book', 30)}</span>`}
        ${!l.published ? `<span class="state draft">${esc(t('q_draft'))}</span>` : ''}
      </div>
      <div class="lc-body">
        <div class="qc-top">${l.subject ? `<span class="badge submitted">${esc(l.subject)}</span>` : '<span></span>'}
          <span class="muted small">${esc(l.class_name || t('all_classes'))}</span></div>
        <h3>${esc(l.title)}</h3>
        ${snippet ? `<p class="muted small">${esc(snippet)}${(l.body || '').length > 130 ? '…' : ''}</p>` : ''}
        <div class="qc-meta">${(l.files || []).length ? `<span>${icon('file', 14)} ${l.files.length}</span>` : ''}
          <span>${icon('calendar', 14)} ${fmtDate(l.created_at)}</span></div>
      </div></a>`;
  }).join('') : `<div class="card" style="grid-column:1/-1">${emptyState('book', isStaff(ME.profile) ? t('no_lessons_teacher') : t('no_lessons'))}</div>`;
}
$('subjectChips').addEventListener('click', (e) => {
  const b = e.target.closest('[data-s]'); if (!b) return;
  subjectFilter = b.dataset.s; renderList();
});
$('search').addEventListener('input', renderList);

/* ---------- One lesson ---------- */
function openLesson(id) {
  const l = LESSONS.find(x => x.id === id);
  show('vLesson');
  if (!l) { $('vLesson').innerHTML = `<div class="card">${emptyState('lock', t('not_available_l'))}</div>`; return; }
  const docs = (l.files || []).filter(f => !isImage(f));
  $('vLesson').innerHTML = `
    <a href="#" class="back-link">${icon('arrowLeft', 16)} ${esc(t('lesson_library'))}</a>
    <div class="lv-head">
      <div>${l.subject ? `<span class="badge submitted">${esc(l.subject)}</span>` : ''} ${!l.published ? `<span class="state draft">${esc(t('q_draft'))}</span>` : ''}
        <h1>${esc(l.title)}</h1>
        <div class="qc-meta"><span>${icon('users', 15)} ${esc(l.class_name || t('all_classes'))}</span><span>${icon('calendar', 15)} ${fmtDate(l.created_at)}</span></div></div>
      ${canManage(l) ? `<a class="btn ghost" href="#edit/${l.id}">${icon('edit', 17)} ${esc(t('edit'))}</a>` : ''}
    </div>
    ${l.video_url ? videoEmbed(l.video_url) : ''}
    ${l.body ? `<div class="card rich">${richText(l.body)}</div>` : ''}
    ${imageGallery(l.files)}
    ${docs.length ? `<div class="card"><div class="card-h"><h2><span class="ic">${icon('file', 20)}</span> ${esc(t('files'))}</h2></div>
      <div class="file-list">${fileChips(docs)}</div></div>` : ''}`;
  loadThumbs($('vLesson'));
}

/* ---------- Editor ---------- */
function openEditor(id) {
  const l = id ? LESSONS.find(x => x.id === id) : null;
  if (id && (!l || !canManage(l))) { location.hash = ''; return; }
  ED = { id: l?.id || null, published: !!l?.published, files: [...(l?.files || [])], pending: [], removed: [] };
  show('vEdit');
  $('editTitle').textContent = l ? l.title : t('new_lesson');
  $('lTitle').value = l?.title || '';
  $('lVideo').value = l?.video_url || '';
  $('lBody').value = l?.body || '';
  $('lSubject').value = l?.subject || '';
  $('lClass').innerHTML = classOptions(l?.class_name || '');
  $('delBtn').hidden = !l;
  $('pubBtn').lastElementChild.textContent = t(ED.published ? 'save_keep_pub' : 'publish');
  $('draftBtn').textContent = t(ED.published ? 'unpublish' : 'save_draft');
  renderEdFiles(); previewVideo();
}
function previewVideo() { $('videoPreview').innerHTML = youtubeId($('lVideo').value) ? videoEmbed($('lVideo').value) : ''; }
$('lVideo').addEventListener('input', previewVideo);

function renderEdFiles() {
  const pend = ED.pending.map((f, i) => `<div class="file-chip pending"><span class="fc-open"><span class="fc-ic">${icon('upload', 18)}</span>
    <span class="fc-name">${esc(f.name)}</span><span class="fc-size">${fmtSize(f.size)}</span></span>
    <button type="button" class="iconbtn sm" data-rmp="${i}">${icon('x', 15)}</button></div>`).join('');
  $('lFiles').innerHTML = fileChips(ED.files, true) + pend;
}
$('lFiles').addEventListener('click', (e) => {
  const r = e.target.closest('[data-rm]'), rp = e.target.closest('[data-rmp]');
  if (r) { ED.removed.push(ED.files[+r.dataset.rm].path); ED.files.splice(+r.dataset.rm, 1); renderEdFiles(); }
  if (rp) { ED.pending.splice(+rp.dataset.rmp, 1); renderEdFiles(); }
});
$('lFileInput').addEventListener('change', (e) => { ED.pending.push(...e.target.files); e.target.value = ''; renderEdFiles(); });
const drop = $('drop');
['dragover', 'dragenter'].forEach(ev => drop.addEventListener(ev, (e) => { e.preventDefault(); drop.classList.add('over'); }));
['dragleave', 'drop'].forEach(ev => drop.addEventListener(ev, () => drop.classList.remove('over')));
drop.addEventListener('drop', (e) => { e.preventDefault(); ED.pending.push(...e.dataTransfer.files); renderEdFiles(); });

async function save(publish) {
  const title = $('lTitle').value.trim();
  if (!title) { $('lTitle').focus(); return toast(t('v_title_l'), 'err'); }
  const btns = [$('pubBtn'), $('draftBtn')]; btns.forEach(b => b.disabled = true);
  try {
    const row = { title, subject: $('lSubject').value.trim() || null, class_name: $('lClass').value || null,
      video_url: $('lVideo').value.trim() || null, body: $('lBody').value.trim() || null,
      published: publish, updated_at: new Date().toISOString() };
    if (!ED.id) {
      const { data, error } = await sb.from('lessons').insert({ ...row, files: [] }).select('id').single();
      if (error) throw error;
      ED.id = data.id;
    }
    if (ED.pending.length) {
      toast(t('uploading'));
      ED.files.push(...await uploadFiles(`lessons/${ED.id}`, ED.pending));
      ED.pending = [];
    }
    const { error } = await sb.from('lessons').update({ ...row, files: ED.files }).eq('id', ED.id);
    if (error) throw error;
    await removeFiles(ED.removed); ED.removed = [];
    toast(t(publish ? 'lesson_pub' : 'draft_ok'));
    await load();
    location.hash = '#lesson/' + ED.id;
  } catch (err) {
    toast(niceError(err), 'err');
  } finally { btns.forEach(b => b.disabled = false); }
}
$('pubBtn').addEventListener('click', () => save(true));
$('draftBtn').addEventListener('click', () => save(false));
$('delBtn').addEventListener('click', async () => {
  if (!(await ask(t('confirm_del_lesson'), { key: 'confirm_del_lesson' }))) return;
  const { error } = await sb.from('lessons').delete().eq('id', ED.id);
  if (error) return toast(niceError(error), 'err');
  await removeFiles([...ED.files.map(f => f.path), ...ED.removed]);
  toast(t('lesson_deleted')); await load(); location.hash = '';
});
