if (!FEATURES.homework) location.replace('dashboard.html');
let ME = null, HW = [], SUBS = [], PROFILES = [], filter = null, ED = null, MY = null;
const $ = (id) => document.getElementById(id);
const staff = () => isStaff(ME.profile);
const canManage = (a) => staff() && (a.created_by === ME.user.id || ME.profile.role === 'admin');
const isPast = (d) => d && new Date(d) < Date.now();

(async () => {
  ME = await getMe();
  if (!ME) return location.replace('index.html');
  if (!isMember(ME.profile)) return location.replace('dashboard.html');
  fillUser(ME.profile, ME.user);
  $('nav').innerHTML = navHtml('homework', ME.profile);
  $('newBtn').hidden = !staff();
  $('subjectList').innerHTML = SUBJECTS.map(s => `<option>${esc(s)}</option>`).join('');
  filter = staff() ? 'active' : 'todo';
  if (staff()) {
    const { data } = await sb.rpc('people').select('id, full_name, class_name, role').order('full_name');
    PROFILES = data || [];
  }
  window.addEventListener('hashchange', route);
  await load();
  route();
})();

async function load() {
  const [a, s] = await Promise.all([
    sb.from('assignments').select('*').order('due_at', { ascending: true, nullsFirst: false }),
    sb.from('submissions').select('*')
  ]);
  if (a.error) return toast(niceError(a.error), 'err');
  HW = staff() && ME.profile.role !== 'admin' ? a.data.filter(x => x.created_by === ME.user.id) : a.data;
  SUBS = s.data || [];
}

function show(id) {
  ['vList', 'vStudent', 'vEdit', 'vCheck'].forEach(v => $(v).hidden = v !== id);
  window.scrollTo({ top: 0 });
}
function route() {
  const h = location.hash;
  if (staff() && h === '#new') return openEditor(null);
  if (staff() && h.startsWith('#edit/')) return openEditor(+h.split('/')[1]);
  if (staff() && h.startsWith('#check/')) return openCheck(+h.split('/')[1]);
  if (h.startsWith('#hw/')) return openStudent(+h.split('/')[1]);
  show('vList'); renderList();
}

const dateBox = (d, over) => {
  if (!d) return `<div class="hw-date">${icon('calendar', 20)}</div>`;
  const x = new Date(d);
  return `<div class="hw-date ${over ? 'over' : ''}"><b>${x.getDate()}</b><small>${esc(monShort(x.getMonth()))}</small></div>`;
};

/* =====================================================================
   LIST
   ===================================================================== */
function studentState(a) {
  const s = SUBS.find(x => x.assignment_id === a.id);
  if (s && s.graded_at) return 'graded';
  if (s) return 'handed';
  if (isPast(a.due_at) && !a.allow_late) return 'missed';
  return 'todo';
}
function renderList() {
  if (staff()) return renderTeacherList();
  const groups = { todo: t('f_todo'), handed: t('handed_in'), graded: t('graded'), missed: t('f_missed') };
  const counts = {};
  HW.forEach(a => { const s = studentState(a); counts[s] = (counts[s] || 0) + 1; });
  $('listSub').textContent = t('hw_sub_student');
  $('chips').innerHTML = Object.entries(groups).map(([k, l]) =>
    `<button class="chip ${filter === k ? 'on' : ''}" data-f="${k}">${esc(l)} ${counts[k] || 0}</button>`).join('');
  const list = HW.filter(a => studentState(a) === filter);
  $('hwList').innerHTML = list.length ? list.map(a => {
    const s = SUBS.find(x => x.assignment_id === a.id), st = studentState(a);
    const over = st === 'todo' && isPast(a.due_at);
    let right = '';
    if (st === 'graded') right = s.points != null ? `<span class="grade-pill">${s.points} / ${a.max_points}</span>` : `<span class="badge accepted">${esc(t('graded'))}</span>`;
    else if (st === 'handed') right = `<span class="badge submitted">${icon('check', 13)} ${esc(t('handed_in'))}</span>`;
    else if (over) right = `<span class="badge rejected">${esc(t('overdue'))}</span>`;
    return `<a class="card hw-row" href="#hw/${a.id}">${dateBox(a.due_at, over)}
      <div class="hw-main">${a.subject ? `<span class="muted small">${esc(a.subject)}</span>` : ''}<h3>${esc(a.title)}</h3>
        <div class="muted small">${a.due_at ? esc(t('due_x', { x: fmtDateTime(a.due_at) })) : esc(t('no_due'))}</div></div>${right}</a>`;
  }).join('') : `<div class="card">${emptyState('edit', filter === 'todo' ? t('no_hw_todo') : t('nothing_yet'))}</div>`;
}

function renderTeacherList() {
  const groups = { active: t('q_open'), past: t('past'), draft: t('q_draft') };
  const kind = (a) => (!a.published ? 'draft' : isPast(a.due_at) ? 'past' : 'active');
  const counts = {};
  HW.forEach(a => { counts[kind(a)] = (counts[kind(a)] || 0) + 1; });
  $('listSub').textContent = t('hw_sub_teacher');
  $('chips').innerHTML = Object.entries(groups).map(([k, l]) =>
    `<button class="chip ${filter === k ? 'on' : ''}" data-f="${k}">${esc(l)} ${counts[k] || 0}</button>`).join('');
  const list = HW.filter(a => kind(a) === filter);
  $('hwList').innerHTML = list.length ? list.map(a => {
    const subs = SUBS.filter(s => s.assignment_id === a.id);
    const cls = PROFILES.filter(p => p.role === 'student' && (!a.class_name || p.class_name === a.class_name)).length;
    const toGrade = subs.filter(s => !s.graded_at).length;
    return `<div class="card hw-row">${dateBox(a.due_at, false)}
      <div class="hw-main"><span class="muted small">${esc([a.subject, a.class_name || t('all_classes')].filter(Boolean).join(' · '))}</span>
        <h3>${esc(a.title)}</h3>
        <div class="muted small">${esc(t('handed_n', { n: subs.length, t: cls }))}${toGrade ? ` · <b class="due">${esc(t('to_grade_n', { n: toGrade }))}</b>` : ''}</div></div>
      <div class="filters"><a class="btn sm" href="#check/${a.id}">${icon('check', 15)} ${esc(t('check_work'))}</a>
        <a class="btn ghost sm" href="#edit/${a.id}">${icon('edit', 15)}</a></div></div>`;
  }).join('') : `<div class="card">${emptyState('edit', t('no_hw_teacher'))}</div>`;
}
$('chips').addEventListener('click', (e) => {
  const f = e.target.closest('[data-f]')?.dataset.f; if (!f) return;
  filter = f; renderList();
});

/* =====================================================================
   STUDENT: one assignment
   ===================================================================== */
function openStudent(id) {
  const a = HW.find(x => x.id === id);
  show('vStudent');
  if (!a) { $('vStudent').innerHTML = `<div class="card">${emptyState('lock', t('not_available_l'))}</div>`; return; }
  const s = SUBS.find(x => x.assignment_id === a.id && x.student_id === ME.user.id);
  MY = { a, s, files: [...(s?.files || [])], pending: [], removed: [] };
  const closed = isPast(a.due_at) && !a.allow_late;
  const docs = (a.files || []).filter(f => !isImage(f));
  $('vStudent').innerHTML = `
    <a href="#" class="back-link">${icon('arrowLeft', 16)} ${esc(t('homework'))}</a>
    <div class="lv-head"><div>${a.subject ? `<span class="badge submitted">${esc(a.subject)}</span>` : ''}
      <h1>${esc(a.title)}</h1>
      <div class="qc-meta"><span class="${isPast(a.due_at) && !s ? 'due' : ''}">${icon('calendar', 15)} ${a.due_at ? esc(t('due_x', { x: fmtDateTime(a.due_at) })) : esc(t('no_due'))}</span>
        <span>${icon('star', 15)} ${esc(t('max_pts', { n: a.max_points }))}</span></div></div></div>
    ${a.instructions ? `<div class="card rich">${richText(a.instructions)}</div>` : ''}
    ${imageGallery(a.files)}
    ${docs.length ? `<div class="file-list">${fileChips(docs)}</div>` : ''}
    <div class="card" id="myWork"></div>`;
  loadThumbs($('vStudent'));
  renderMyWork(closed);
}

function renderMyWork(closed) {
  const { a, s } = MY;
  const box = $('myWork');
  if (s && s.graded_at) {
    box.innerHTML = `<div class="card-h"><h2><span class="ic">${icon('star', 20)}</span> ${esc(t('your_grade'))}</h2></div>
      <div class="feedback">${s.points != null ? `<b class="big">${s.points} / ${a.max_points}</b>` : ''}
        ${s.feedback ? `<p style="margin:6px 0 0;white-space:pre-wrap">${esc(s.feedback)}</p>` : ''}</div>
      <h3 class="small muted mt">${esc(t('your_work'))} · ${fmtDateTime(s.submitted_at)}</h3>
      ${s.text_answer ? `<div class="answer-box">${esc(s.text_answer)}</div>` : ''}
      ${imageGallery(s.files)}<div class="file-list mt">${fileChips((s.files || []).filter(f => !isImage(f)))}</div>`;
    return loadThumbs(box);
  }
  if (closed && !s) { box.innerHTML = emptyState('lock', t('hw_closed')); return; }
  const late = isPast(a.due_at);
  box.innerHTML = `<div class="card-h"><h2><span class="ic">${icon('edit', 20)}</span> ${esc(t('your_work'))}</h2>
      ${s ? `<span class="badge submitted">${icon('check', 13)} ${esc(t('handed_at', { x: fmtDateTime(s.submitted_at) }))}</span>` : ''}</div>
    ${late && !s ? `<div class="notice-bar">${icon('clock', 17)} <span>${esc(t('late_warn'))}</span></div>` : ''}
    <label for="ans" data-i18n="answer">${esc(t('answer'))}</label>
    <textarea id="ans" style="min-height:140px" placeholder="${esc(t('answer_ph'))}">${esc(s?.text_answer || '')}</textarea>
    <div class="file-list mt" id="myFiles"></div>
    <div class="cam-row">
      <label class="btn ghost sm"><input type="file" id="camIn" accept="image/*" capture="environment" hidden>${icon('camera', 16)} ${esc(t('take_photo'))}</label>
      <label class="btn ghost sm"><input type="file" id="fileIn" multiple hidden>${icon('upload', 16)} ${esc(t('upload_file'))}</label>
    </div>
    <div class="submit-row mt">
      ${s ? `<button class="btn danger sm" id="unsubmit">${icon('x', 15)} ${esc(t('unsubmit'))}</button>` : '<span></span>'}
      <button class="btn" id="handIn" style="padding:12px 24px">${icon('send', 17)} ${esc(t(s ? 'update_work' : 'hand_in'))}</button>
    </div>`;
  renderMyFiles();
  const add = (e) => { MY.pending.push(...e.target.files); e.target.value = ''; renderMyFiles(); };
  $('camIn').addEventListener('change', add);
  $('fileIn').addEventListener('change', add);
  $('handIn').addEventListener('click', handIn);
  if (s) $('unsubmit').addEventListener('click', unsubmit);
}
function renderMyFiles() {
  const pend = MY.pending.map((f, i) => `<div class="file-chip pending"><span class="fc-open"><span class="fc-ic ${isImage(f) ? 'image' : ''}">${icon(isImage(f) ? 'image' : 'upload', 18)}</span>
    <span class="fc-name">${esc(f.name)}</span><span class="fc-size">${fmtSize(f.size)}</span></span>
    <button type="button" class="iconbtn sm" data-rmp="${i}">${icon('x', 15)}</button></div>`).join('');
  $('myFiles').innerHTML = fileChips(MY.files, true) + pend;
}
document.addEventListener('click', (e) => {
  if (!MY || !$('myFiles') || !$('myFiles').contains(e.target)) return;
  const r = e.target.closest('[data-rm]'), rp = e.target.closest('[data-rmp]');
  if (r) { MY.removed.push(MY.files[+r.dataset.rm].path); MY.files.splice(+r.dataset.rm, 1); renderMyFiles(); }
  if (rp) { MY.pending.splice(+rp.dataset.rmp, 1); renderMyFiles(); }
});

async function handIn() {
  const text = $('ans').value.trim();
  if (!text && !MY.files.length && !MY.pending.length) return toast(t('empty_work'), 'err');
  const btn = $('handIn'); btn.disabled = true; btn.textContent = t('submitting');
  try {
    if (MY.pending.length) {
      MY.files.push(...await uploadFiles(`submissions/${MY.a.id}/${ME.user.id}`, MY.pending, (i, n) => { btn.textContent = `${t('uploading')} ${i}/${n}`; }));
      MY.pending = [];
    }
    const row = { assignment_id: MY.a.id, text_answer: text || null, files: MY.files };
    const res = MY.s
      ? await sb.from('submissions').update(row).eq('id', MY.s.id)
      : await sb.from('submissions').insert(row);
    if (res.error) throw res.error;
    await removeFiles(MY.removed); MY.removed = [];
    toast(t('handed_ok'));
    await load(); openStudent(MY.a.id);
  } catch (err) {
    toast(niceError(err), 'err');
    btn.disabled = false; btn.innerHTML = icon('send', 17) + ' ' + esc(t('try_again'));
  }
}
async function unsubmit() {
  if (!confirm(t('confirm_unsubmit'))) return;
  const { error } = await sb.from('submissions').delete().eq('id', MY.s.id);
  if (error) return toast(niceError(error), 'err');
  await removeFiles((MY.s.files || []).map(f => f.path));
  toast(t('unsubmitted')); await load(); openStudent(MY.a.id);
}

/* =====================================================================
   TEACHER: editor
   ===================================================================== */
function openEditor(id) {
  const a = id ? HW.find(x => x.id === id) : null;
  if (id && (!a || !canManage(a))) { location.hash = ''; return; }
  ED = { id: a?.id || null, published: !!a?.published, files: [...(a?.files || [])], pending: [], removed: [] };
  show('vEdit');
  $('editTitle').textContent = a ? a.title : t('new_hw');
  $('hTitle').value = a?.title || '';
  $('hInstr').value = a?.instructions || '';
  $('hSubject').value = a?.subject || '';
  $('hClass').innerHTML = classOptions(a?.class_name || '');
  $('hDue').value = toLocalInput(a?.due_at);
  $('hMax').value = a?.max_points || 10;
  $('hLate').checked = a ? a.allow_late : true;
  $('delBtn').hidden = !a;
  $('pubBtn').lastElementChild.textContent = t(ED.published ? 'save_keep_pub' : 'publish');
  $('draftBtn').textContent = t(ED.published ? 'unpublish' : 'save_draft');
  renderEdFiles();
}
function renderEdFiles() {
  const pend = ED.pending.map((f, i) => `<div class="file-chip pending"><span class="fc-open"><span class="fc-ic">${icon('upload', 18)}</span>
    <span class="fc-name">${esc(f.name)}</span><span class="fc-size">${fmtSize(f.size)}</span></span>
    <button type="button" class="iconbtn sm" data-rmp="${i}">${icon('x', 15)}</button></div>`).join('');
  $('hFiles').innerHTML = fileChips(ED.files, true) + pend;
}
$('hFiles').addEventListener('click', (e) => {
  const r = e.target.closest('[data-rm]'), rp = e.target.closest('[data-rmp]');
  if (r) { ED.removed.push(ED.files[+r.dataset.rm].path); ED.files.splice(+r.dataset.rm, 1); renderEdFiles(); }
  if (rp) { ED.pending.splice(+rp.dataset.rmp, 1); renderEdFiles(); }
});
$('hFileInput').addEventListener('change', (e) => { ED.pending.push(...e.target.files); e.target.value = ''; renderEdFiles(); });
const drop = $('drop');
['dragover', 'dragenter'].forEach(ev => drop.addEventListener(ev, (e) => { e.preventDefault(); drop.classList.add('over'); }));
['dragleave', 'drop'].forEach(ev => drop.addEventListener(ev, () => drop.classList.remove('over')));
drop.addEventListener('drop', (e) => { e.preventDefault(); ED.pending.push(...e.dataTransfer.files); renderEdFiles(); });

async function save(publish) {
  const title = $('hTitle').value.trim();
  if (!title) { $('hTitle').focus(); return toast(t('v_title_l'), 'err'); }
  const btns = [$('pubBtn'), $('draftBtn')]; btns.forEach(b => b.disabled = true);
  try {
    const row = { title, instructions: $('hInstr').value.trim() || null, subject: $('hSubject').value.trim() || null,
      class_name: $('hClass').value || null, due_at: fromLocalInput($('hDue').value),
      max_points: Math.max(1, Math.min(1000, +$('hMax').value || 10)), allow_late: $('hLate').checked, published: publish };
    if (!ED.id) {
      const { data, error } = await sb.from('assignments').insert({ ...row, files: [] }).select('id').single();
      if (error) throw error;
      ED.id = data.id;
    }
    if (ED.pending.length) { toast(t('uploading')); ED.files.push(...await uploadFiles(`assignments/${ED.id}`, ED.pending)); ED.pending = []; }
    const { error } = await sb.from('assignments').update({ ...row, files: ED.files }).eq('id', ED.id);
    if (error) throw error;
    await removeFiles(ED.removed); ED.removed = [];
    toast(t(publish ? 'hw_pub' : 'draft_ok'));
    await load(); filter = publish ? 'active' : 'draft'; location.hash = '';
  } catch (err) { toast(niceError(err), 'err'); }
  finally { btns.forEach(b => b.disabled = false); }
}
$('pubBtn').addEventListener('click', () => save(true));
$('draftBtn').addEventListener('click', () => save(false));
$('delBtn').addEventListener('click', async () => {
  if (!confirm(t('confirm_del_hw'))) return;
  const { error } = await sb.from('assignments').delete().eq('id', ED.id);
  if (error) return toast(niceError(error), 'err');
  await removeFiles(ED.files.map(f => f.path));
  toast(t('hw_deleted')); await load(); location.hash = '';
});

/* =====================================================================
   TEACHER: check & grade
   ===================================================================== */
function openCheck(id) {
  const a = HW.find(x => x.id === id);
  if (!a) { location.hash = ''; return; }
  show('vCheck');
  const subs = SUBS.filter(s => s.assignment_id === a.id)
    .sort((x, y) => (!!x.graded_at - !!y.graded_at) || new Date(x.submitted_at) - new Date(y.submitted_at));
  const students = PROFILES.filter(p => p.role === 'student' && (!a.class_name || p.class_name === a.class_name));
  const missing = students.filter(p => !subs.some(s => s.student_id === p.id));
  const graded = subs.filter(s => s.graded_at);
  const avg = graded.filter(s => s.points != null).length
    ? Math.round(graded.filter(s => s.points != null).reduce((t2, s) => t2 + s.points, 0) / graded.filter(s => s.points != null).length * 10) / 10 : null;
  const name = (id2) => PROFILES.find(p => p.id === id2)?.full_name || '—';
  const tile = (ic, color, k, v) => `<div class="card stat"><div class="ic ${color}">${icon(ic, 22)}</div><div><div class="k">${esc(k)}</div><div class="v">${v}</div></div></div>`;
  $('vCheck').innerHTML = `
    <div class="page-h"><div><a href="#" class="back-link">${icon('arrowLeft', 16)} ${esc(t('homework'))}</a>
      <h1>${esc(a.title)}</h1><p class="muted">${esc([a.subject, a.class_name || t('all_classes'), a.due_at ? t('due_x', { x: fmtDateTime(a.due_at) }) : ''].filter(Boolean).join(' · '))}</p></div>
      <a class="btn ghost" href="#edit/${a.id}">${icon('edit', 17)} ${esc(t('edit'))}</a></div>
    <div class="grid cols-4">
      ${tile('send', '', t('handed_in'), `${subs.length}<small> / ${students.length}</small>`)}
      ${tile('clock', subs.length - graded.length ? 'red' : '', t('to_grade'), subs.length - graded.length)}
      ${tile('check', 'green', t('graded'), graded.length)}
      ${tile('star', 'gold', t('Average'), avg == null ? '—' : `${avg}<small> / ${a.max_points}</small>`)}
    </div>
    <div class="grid mt" id="subCards">${subs.length ? subs.map(s => `
      <div class="card sub-card" data-sid="${s.id}">
        <div class="row-between"><div class="person"><span class="avatar sm">${esc(initials(name(s.student_id)))}</span>
          <div><b>${esc(name(s.student_id))}</b><small>${esc(fmtDateTime(s.submitted_at))}${a.due_at && new Date(s.submitted_at) > new Date(a.due_at) ? ` · ${esc(t('late'))}` : ''}</small></div></div>
          ${s.graded_at ? `<span class="badge accepted">${icon('check', 13)} ${esc(t('graded'))}</span>` : `<span class="badge in_progress">${esc(t('to_grade'))}</span>`}</div>
        ${s.text_answer ? `<div class="answer-box">${esc(s.text_answer)}</div>` : ''}
        ${imageGallery(s.files)}
        ${(s.files || []).some(f => !isImage(f)) ? `<div class="file-list">${fileChips(s.files.filter(f => !isImage(f)))}</div>` : ''}
        <div class="grade-row">
          <div><label>${esc(t('points'))} (/${a.max_points})</label><input type="number" min="0" max="${a.max_points}" value="${s.points ?? ''}" data-f="points"></div>
          <div><label>${esc(t('feedback'))}</label><input data-f="feedback" value="${esc(s.feedback || '')}" placeholder="${esc(t('feedback_ph'))}"></div>
          <button class="btn" data-grade="${s.id}">${icon('check', 16)} ${esc(t('save'))}</button>
        </div>
      </div>`).join('') : `<div class="card">${emptyState('send', t('nobody_handed'))}</div>`}</div>
    ${missing.length ? `<div class="not-taken mt"><b>${esc(t('not_handed', { n: missing.length }))}</b> ${missing.map(p => esc(p.full_name)).join(', ')}</div>` : ''}`;
  loadThumbs($('vCheck'));
}
$('vCheck').addEventListener('click', async (e) => {
  const b = e.target.closest('[data-grade]'); if (!b) return;
  const card = b.closest('[data-sid]');
  const raw = card.querySelector('[data-f=points]').value;
  const max = +card.querySelector('[data-f=points]').max;
  const points = raw === '' ? null : Math.max(0, Math.min(max, parseInt(raw, 10)));
  const feedback = card.querySelector('[data-f=feedback]').value.trim() || null;
  b.disabled = true;
  const { error } = await sb.from('submissions').update({ points, feedback }).eq('id', b.dataset.grade);
  b.disabled = false;
  if (error) return toast(niceError(error), 'err');
  toast(t('grade_saved'));
  const y = window.scrollY;
  await load(); openCheck(+location.hash.split('/')[1]); window.scrollTo({ top: y });
});
