let ME = null, CERTS = [];
const $ = (id) => document.getElementById(id);
const KINDS = ['olympiad', 'language', 'test', 'course', 'qualification', 'award', 'other'];
const viewId = new URLSearchParams(location.search).get('id');

(async () => {
  ME = await getMe();
  if (!ME) return location.replace('index.html');
  if (!isMember(ME.profile)) return location.replace('dashboard.html');
  fillUser(ME.profile, ME.user);
  $('nav').innerHTML = navHtml('', ME.profile);
  if (viewId && viewId !== ME.user.id) return openPublic(viewId);
  renderHero(ME.profile, ME.user.email);
  $('ptabs').innerHTML = [['profile', 'user', 'my_profile'], ['certificates', 'award', 'my_certificates'], ['security', 'key', 'password']]
    .map(([k, ic, l]) => `<a class="chip" data-t="${k}" href="#${k}">${icon(ic, 15)} ${esc(t(l))}</a>`).join('');
  $('cKind').innerHTML = KINDS.map(k => `<option value="${k}">${esc(t('kind_' + k))}</option>`).join('');
  fillForm();
  // Students cannot upload certificates; their class teacher or an admin adds them to the student record.
  if (ME.profile.role === 'student') {
    $('addCert').remove(); $('certGrid').remove(); $('certsNote').remove();
  } else loadCerts();
  loadOfficialCerts();
  window.addEventListener('hashchange', showTab);
  showTab();
})();

function renderHero(p, email) {
  $('bigAvatar').innerHTML = avatarHtml(p, 'xl');
  $('pName').textContent = p.full_name || email || '—';
  $('pMeta').innerHTML = `<span><span class="badge role-${esc(p.role)}">${esc(ROLE_LABEL(p.role))}</span></span>
    ${p.class_name ? `<span>${icon('users', 15)} ${esc(t('class_n', { c: p.class_name }))}</span>` : ''}
    ${p.created_at ? `<span>${icon('calendar', 15)} ${esc(t('member_since', { x: fmtDate(p.created_at) }))}</span>` : ''}`;
  fillAvatars($('bigAvatar'));
}

function showTab() {
  const tab = (location.hash || '#profile').slice(1);
  $('vProfile').hidden = tab !== 'profile';
  $('vCerts').hidden = tab !== 'certificates';
  $('vSecurity').hidden = tab !== 'security';
  document.querySelectorAll('#ptabs [data-t]').forEach(a => a.classList.toggle('on', a.dataset.t === tab));
}

/* ---------- Public profile of someone else ---------- */
async function openPublic(id) {
  $('ptabs').hidden = true;
  const [{ data }, posts, threads] = await Promise.all([
    sb.rpc('member_cards', { ids: [id] }),
    sb.from('forum_posts').select('id', { count: 'exact', head: true }).eq('author_id', id),
    sb.from('forum_threads').select('id, title, created_at, reply_count').eq('author_id', id).order('created_at', { ascending: false }).limit(10)
  ]);
  const p = (data || [])[0];
  if (!p) { $('pName').textContent = '—'; $('vPublic').hidden = false; $('vPublic').innerHTML = emptyState('lock', t('not_available_l')); return; }
  renderHero(p);
  $('vPublic').hidden = false;
  $('vPublic').innerHTML = `
    ${p.bio ? `<p style="font-size:16px;white-space:pre-wrap;margin-top:0">${esc(p.bio)}</p>` : ''}
    <div class="stat-row"><div><b>${threads.data?.length ?? 0}</b><small>${esc(t('topics'))}</small></div>
      <div><b>${Math.max(0, (posts.count || 0) - (threads.data?.length || 0))}</b><small>${esc(t('replies'))}</small></div></div>
    ${threads.data?.length ? `<h3 class="mt" style="font-family:Inter;font-size:15px">${esc(t('recent_topics'))}</h3>
      <div class="threads">${threads.data.map(th => `<a class="thread-row" href="forum.html#t/${th.id}"><div style="flex:1"><h3>${esc(th.title)}</h3>
      <div class="meta">${fmtDate(th.created_at)} · ${esc(t('n_replies', { n: th.reply_count }))}</div></div></a>`).join('')}</div>` : ''}`;
}

/* ---------- Edit my profile ---------- */
function fillForm() {
  const p = ME.profile;
  $('fName').value = p.full_name || '';
  $('fPhone').value = p.phone || '';
  $('fBio').value = p.bio || '';
  $('fEmail').value = ME.user.email || '';
  $('fClass').value = p.class_name || '—';
  $('fClass').parentElement.hidden = p.role !== 'student';   // staff have no class here
  $('photoRm').hidden = !p.avatar_path;
  bioCount();
}
function bioCount() { $('bioCount').textContent = `${$('fBio').value.length}/300`; }
$('fBio').addEventListener('input', bioCount);

async function saveProfile(avatarPath = ME.profile.avatar_path || null) {
  const { error } = await sb.rpc('update_my_profile', {
    p_full_name: $('fName').value, p_phone: $('fPhone').value, p_bio: $('fBio').value, p_avatar_path: avatarPath
  });
  if (error) { toast(niceError(error), 'err'); return false; }
  const me = await getMe(); ME.profile = me.profile;
  try { sessionStorage.removeItem('kq-av'); } catch {}
  renderHero(ME.profile, ME.user.email);
  document.querySelector('.user-menu')?.remove();
  const span = document.createElement('span'); span.className = 'avatar'; span.id = 'avatar';
  document.querySelector('.user').appendChild(span);
  fillUser(ME.profile, ME.user);
  fillForm();
  return true;
}
$('saveProfile').addEventListener('click', async () => {
  if (!$('fName').value.trim()) return toast(t('v_title_l'), 'err');
  if (await saveProfile()) toast(t('saved'));
});

// Square-crop and shrink a photo to 400×400 before uploading
function squarePhoto(file) {
  return new Promise((resolve, reject) => {
    const img = new Image(), url = URL.createObjectURL(file);
    img.onload = () => {
      const s = Math.min(img.width, img.height), c = document.createElement('canvas');
      c.width = c.height = 400;
      c.getContext('2d').drawImage(img, (img.width - s) / 2, (img.height - s) / 2, s, s, 0, 0, 400, 400);
      URL.revokeObjectURL(url);
      c.toBlob(b => (b ? resolve(new File([b], 'avatar.jpg', { type: 'image/jpeg' })) : reject()), 'image/jpeg', 0.85);
    };
    img.onerror = () => { URL.revokeObjectURL(url); reject(); };
    img.src = url;
  });
}
$('photoIn').addEventListener('change', async (e) => {
  const f = e.target.files[0]; e.target.value = '';
  if (!f) return;
  try {
    const photo = await squarePhoto(f);
    const path = `avatars/${ME.user.id}/${Date.now().toString(36)}.jpg`;
    const { error } = await sb.storage.from(BUCKET).upload(path, photo, { contentType: 'image/jpeg' });
    if (error) return toast(niceError(error), 'err');
    const old = ME.profile.avatar_path;
    if (await saveProfile(path)) { if (old) removeFiles([old]); toast(t('photo_saved')); }
  } catch { toast(t('photo_bad'), 'err'); }
});
$('photoRm').addEventListener('click', async () => {
  const old = ME.profile.avatar_path;
  if (await saveProfile(null)) { if (old) removeFiles([old]); toast(t('photo_removed')); }
});

/* ---------- Official exam certificates (student_exam_certificates, from Eduerp) ----------
   Shown to a student whose login is linked to their school record (students.profile_id).
   The PDF opens through the "files" function, which checks again that the certificate is theirs. */
function officialType(c) {
  const ty = c.cert_type || '';
  if (/SAT/.test(ty)) return 'SAT';
  if (/IELTS/.test(ty)) return 'IELTS';
  if (/Chet tili/i.test(ty)) return t('sp_cert_lang');
  if (/Umumta/i.test(ty)) return t('sp_cert_nat');
  return ty.replace(/\s*\(.*\)\s*$/, '') || '—';
}
async function loadOfficialCerts() {
  const box = $('officialCerts');
  if (ME.profile.role !== 'student') return;
  const { data: st } = await sb.from('students').select('id').eq('profile_id', ME.user.id).maybeSingle();
  if (!st) return;
  const { data, error } = await sb.from('student_exam_certificates')
    .select('id, subject, cert_type, level, result, valid_from, valid_to, file_key, file_id')
    .eq('student_id', st.id).order('valid_from', { ascending: false });
  if (error || !data) return;
  if (!data.length) { box.innerHTML = emptyState('award', t('no_certs_student')); box.hidden = false; return; }
  const today = new Date().toISOString().slice(0, 10);
  box.innerHTML = `<h3 class="oc-h">${icon('shield', 16)} ${esc(t('official_certs'))} <small class="muted">${data.length}</small></h3>
    <p class="muted small">${esc(t('official_certs_note'))}</p>
    <div class="oc-list">${data.map(c => {
      const exp = c.valid_to && c.valid_to < today;
      const soon = !exp && c.valid_to && daysLeft(c.valid_to) <= 90;
      return `<div class="oc-row${exp ? ' exp' : ''}">
        <div class="oc-main"><b>${esc(c.subject || '—')}</b><small class="muted">${esc(officialType(c))} · ${esc(c.valid_from ? fmtDate(c.valid_from) : '—')}${exp ? ' · ' + esc(t('sp_cert_expired')) : ''}${soon ? ` <span class="cert-soon">${esc(t('sp_cert_soon'))}</span>` : ''}</small></div>
        <div class="oc-score">${c.level ? `<span class="oc-lvl">${esc(c.level)}</span>` : ''}<b>${esc(c.result || '')}</b></div>
        ${(c.file_key || c.file_id) ? `<button type="button" class="btn sm" data-ocpdf="${esc(String(c.id))}">${icon('download', 14)} PDF</button>` : '<span></span>'}
      </div>`;
    }).join('')}</div>`;
  box.hidden = false;
}
$('officialCerts').addEventListener('click', async (e) => {
  const b = e.target.closest('[data-ocpdf]');
  if (!b) return;
  const w = window.open('', '_blank');   // opened during the click, so pop-up blockers allow it
  b.disabled = true;
  try {
    const j = await filesApi({ action: 'cert-download', cert_id: Number(b.dataset.ocpdf) });
    if (w) w.location.href = j.url; else location.href = j.url;
  } catch (err) {
    if (w) w.close();
    toast(t('sp_cert_pdf_err') + (err && err.message ? ' (' + err.message + ')' : ''), 'err');
  } finally { b.disabled = false; }
});

/* ---------- Certificates ---------- */
async function loadCerts() {
  const { data, error } = await sb.from('certificates').select('*').eq('owner_id', ME.user.id).order('issued_on', { ascending: false, nullsFirst: false });
  if (error) return toast(niceError(error), 'err');
  CERTS = data || [];
  $('certGrid').innerHTML = CERTS.length ? CERTS.map(c => `<div class="cert">
      <div class="seal">${icon(c.kind === 'olympiad' ? 'award' : c.kind === 'language' ? 'globe' : c.kind === 'qualification' ? 'grad' : 'star', 22)}</div>
      <span class="badge submitted" style="justify-self:start">${esc(t('kind_' + c.kind))}</span>
      <h3>${esc(c.title)}</h3>
      <div class="muted small">${esc([c.issuer, c.issued_on ? fmtDate(c.issued_on) : ''].filter(Boolean).join(' · '))}</div>
      <div class="acts">
        ${c.file ? `<button class="btn sm" data-open="${esc(c.file.path)}">${icon('download', 15)} ${esc(t('open'))}</button>` : ''}
        <button class="btn sm danger" data-del="${c.id}" title="${esc(t('delete'))}">${icon('trash', 15)}</button>
      </div></div>`).join('')
    : `<div style="grid-column:1/-1">${emptyState('award', t('no_certs'))}</div>`;
}
$('addCert').addEventListener('click', () => { $('certForm').reset(); $('certDlg').showModal(); });
$('certForm').addEventListener('submit', async (e) => {
  if (e.submitter?.value !== 'save') return;
  e.preventDefault();
  const btn = e.submitter; btn.disabled = true;
  try {
    let file = null;
    const f = $('cFile').files[0];
    if (f) {
      const up = await uploadFiles(`certificates/${ME.user.id}`, [f]);
      if (!up.length) return;
      file = up[0];
    }
    const { error } = await sb.from('certificates').insert({
      title: $('cTitle').value.trim(), kind: $('cKind').value, issuer: $('cIssuer').value.trim() || null,
      issued_on: $('cDate').value || null, file
    });
    if (error) { if (file) removeFiles([file.path]); return toast(niceError(error), 'err'); }
    $('certDlg').close(); toast(t('cert_saved')); loadCerts();
  } finally { btn.disabled = false; }
});
$('certGrid').addEventListener('click', async (e) => {
  const id = e.target.closest('[data-del]')?.dataset.del; if (!id) return;
  if (!(await ask(t('confirm_del_cert'), { key: 'confirm_del_cert' }))) return;
  const c = CERTS.find(x => String(x.id) === id);
  const { error } = await sb.from('certificates').delete().eq('id', id);
  if (error) return toast(niceError(error), 'err');
  if (c?.file) removeFiles([c.file.path]);
  toast(t('cert_deleted')); loadCerts();
});

/* ---------- Password ---------- */
$('changePw').addEventListener('click', async () => {
  const a = $('newPw').value, b = $('newPw2').value;
  if (a.length < 8) return toast(t('pw_short'), 'err');
  if (a !== b) return toast(t('pw_mismatch'), 'err');
  const { error } = await sb.auth.updateUser({ password: a });
  if (error) return toast(niceError(error), 'err');
  $('newPw').value = $('newPw2').value = '';
  toast(t('pw_changed'));
});
$('logoutAll').addEventListener('click', async () => {
  if (!(await ask(t('confirm_logout_all'), { key: 'confirm_logout_all' }))) return;
  await sb.auth.signOut({ scope: 'global' });
  location.replace('index.html');
});
