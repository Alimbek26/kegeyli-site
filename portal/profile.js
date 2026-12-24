let ME = null, CERTS = [], TG = null;
applyI18n();   // labels from profile-i18n.js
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
  const tabs = [['profile', 'user', 'my_profile']];
  if (ME.profile.role === 'student') tabs.push(['record', 'idcard', 'pf_tab_record']);
  tabs.push(['certificates', 'award', 'my_certificates'], ['notify', 'bell', 'pf_tab_notify'], ['security', 'shield', 'pf_tab_safety']);
  $('ptabs').innerHTML = tabs.map(([k, ic, l]) => `<a class="chip" data-t="${k}" href="#${k}">${icon(ic, 15)} ${esc(t(l))}</a>`).join('');
  $('cKind').innerHTML = KINDS.map(k => `<option value="${k}">${esc(t('kind_' + k))}</option>`).join('');
  fillForm();
  // Students send certificates to an administrator (cert-send.js, sql/190); nothing is added to the record before the answer.
  if (ME.profile.role === 'student') {
    $('addCert').remove(); $('certGrid').remove(); $('certsNote').remove();
    if (FEATURES.certUpload) mountCertSend($('certSend'), ME).catch(() => {});
  } else loadCerts();
  loadOfficialCerts();
  if (typeof prMountPhone === 'function') prMountPhone($('fPhone'));
  if (typeof prMountMeter === 'function') prMountMeter($('newPw'), $('pwMeter'));
  renderSafety(); loadTelegram(); renderMute();
  if (ME.profile.role === 'student') loadRecord();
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
  let tab = (location.hash || '#profile').slice(1);
  if (tab === 'record' && ME.profile.role !== 'student') tab = 'profile';
  $('vProfile').hidden = tab !== 'profile';
  $('vRecord').hidden = tab !== 'record';
  $('vCerts').hidden = tab !== 'certificates';
  $('vNotify').hidden = tab !== 'notify';
  $('vSecurity').hidden = tab !== 'security';
  document.querySelectorAll('#ptabs [data-t]').forEach(a => a.classList.toggle('on', a.dataset.t === tab));
}

/* ---------- Public profile of someone else ---------- */
async function openPublic(id) {
  $('ptabs').hidden = true;
  const [full, cards, posts, threads, blog] = await Promise.all([
    sb.rpc('member_profile', { p_id: id }),
    sb.rpc('member_cards', { ids: [id] }),
    sb.from('forum_posts').select('id', { count: 'exact', head: true }).eq('author_id', id),
    sb.from('forum_threads').select('id, title, created_at, reply_count').eq('author_id', id).order('created_at', { ascending: false }).limit(5),
    sb.from('blog_posts').select('id, title, published_at').eq('author_id', id).eq('status', 'published').order('published_at', { ascending: false }).limit(5)
  ]);
  const p = full.data || (cards.data || [])[0];          // member_profile needs sql/63; member_cards works before it
  if (!p) { $('pName').textContent = '—'; $('vPublic').hidden = false; $('vPublic').innerHTML = emptyState('lock', t('not_available_l')); return; }
  renderHero(p);
  const tch = p.teacher;
  if (tch) $('pMeta').insertAdjacentHTML('beforeend',
    `${tch.subject ? `<span>${icon('book', 15)} ${esc(t('pf_pub_teaches', { s: tch.subject }))}</span>` : ''}
     ${(tch.head_classes || []).length ? `<span>${icon('users', 15)} ${esc(t('pf_pub_head', { c: tch.head_classes.join(', ') }))}</span>` : ''}`);
  const facts = [['pf_interests', 'heart', p.interests], ['pf_languages', 'lang', p.languages], ['pf_goal', 'flag', p.goal]].filter(x => x[2]);
  const nThreads = full.data ? full.data.topics : (threads.data?.length ?? 0);
  const nReplies = Math.max(0, (full.data ? full.data.posts : (posts.count || 0)) - nThreads);
  const blogs = blog.data || [];
  const safeLink = p.link_url && /^https?:\/\//i.test(p.link_url) ? p.link_url : '';
  $('vPublic').hidden = false;
  $('vPublic').innerHTML = `
    ${p.bio ? `<p class="pf-bio">${esc(p.bio)}</p>` : ''}
    ${facts.length ? `<dl class="pf-facts">${facts.map(([l, ic, v]) => `<div><dt>${icon(ic, 15)} ${esc(t(l))}</dt><dd>${esc(v)}</dd></div>`).join('')}</dl>` : ''}
    ${!p.bio && !facts.length ? `<p class="muted">${esc(t('pf_pub_empty', { n: (p.full_name || '').split(' ')[0] || '—' }))}</p>` : ''}
    <div class="pf-links">
      ${safeLink ? `<a class="btn ghost sm" href="${esc(safeLink)}" target="_blank" rel="noopener nofollow">${icon('globe', 15)} ${esc(safeLink.replace(/^https?:\/\/(www\.)?/i, '').slice(0, 40))}</a>` : ''}
      ${tch?.slug ? `<a class="btn ghost sm" href="/teachers/${encodeURIComponent(tch.slug)}/" target="_blank">${icon('user', 15)} ${esc(t('pf_pub_site'))}</a>` : ''}
    </div>
    <div class="stat-row"><div><b>${nThreads}</b><small>${esc(t('topics'))}</small></div>
      <div><b>${nReplies}</b><small>${esc(t('replies'))}</small></div>
      <div><b>${blogs.length}${blogs.length === 5 ? '+' : ''}</b><small>${esc(t('pf_pub_posts'))}</small></div></div>
    ${blogs.length ? `<h3 class="pf-sub">${icon('edit', 15)} ${esc(t('pf_pub_posts'))}</h3>
      <div class="threads">${blogs.map(b => `<a class="thread-row" href="blog.html#p${b.id}"><div style="flex:1"><h3>${esc(b.title)}</h3>
      <div class="meta">${b.published_at ? fmtDate(b.published_at) : ''}</div></div></a>`).join('')}</div>` : ''}
    ${threads.data?.length ? `<h3 class="pf-sub">${icon('chat', 15)} ${esc(t('recent_topics'))}</h3>
      <div class="threads">${threads.data.map(th => `<a class="thread-row" href="forum.html#t/${th.id}"><div style="flex:1"><h3>${esc(th.title)}</h3>
      <div class="meta">${fmtDate(th.created_at)} · ${esc(t('n_replies', { n: th.reply_count }))}</div></div></a>`).join('')}</div>` : ''}`;
  // chess rating (games/chess/, portal/sql/72-chess.sql); nothing is shown before the first rated game or before sql/72 is run
  sb.rpc('chess_card', { p_who: id }).then(({ data }) => {
    const box = $('vPublic').querySelector('.pf-links');
    if (data && box) box.insertAdjacentHTML('beforeend', `<a class="btn ghost sm" href="/games/chess/">♟ ${esc(t('pf_chess'))}: <b>${+data.rating}</b> · #${+data.rank}</a>`);
  }, () => {});
}

/* ---------- Edit my profile ---------- */
function fillForm() {
  const p = ME.profile;
  $('fName').value = p.full_name || '';
  $('fPhone').value = p.phone || '';
  $('fBio').value = p.bio || '';
  $('fEmail').value = ME.user.email || '';
  $('fEmail').parentElement.hidden = !ME.user.email;     // Telegram accounts have none
  $('fClass').value = p.class_name || '—';
  $('fClass').parentElement.hidden = p.role !== 'student';   // staff have no class here
  $('photoRm').hidden = !p.avatar_path;
  $('fInterests').value = p.interests || '';
  $('fLangs').value = p.languages || '';
  $('fGoal').value = p.goal || '';
  $('fLink').value = p.link_url || '';
  $('pfMore').dataset.ready = 'interests' in p ? '1' : '';   // sql/63 run?
  bioCount(); renderDone();
}

// "Profile 80 % complete · Add: photo, interests"
function renderDone() {
  const p = ME.profile;
  const items = [['photo', !!p.avatar_path], ['about_me', !!($('fBio').value.trim())], ['phone', !!($('fPhone').value.trim())]];
  if ($('pfMore').dataset.ready) items.push(['pf_interests', !!$('fInterests').value.trim()], ['pf_languages', !!$('fLangs').value.trim()], ['pf_goal', !!$('fGoal').value.trim()]);
  const done = items.filter(x => x[1]).length, n = Math.round(100 * done / items.length);
  const missing = items.filter(x => !x[1]).map(x => t(x[0]).replace(/\s*\(.*\)\s*$/, '').toLowerCase());
  $('pfDoneT').textContent = n === 100 ? t('pf_done_all') : t('pf_done', { n });
  $('pfDoneAdd').textContent = missing.length ? t('pf_done_add', { x: missing.join(', ') }) : '';
  $('pfDoneBar').style.width = n + '%';
  $('pfDone').classList.toggle('full', n === 100);
}
['fBio', 'fPhone', 'fInterests', 'fLangs', 'fGoal'].forEach(id => $(id).addEventListener('input', renderDone));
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
async function saveAbout() {
  if (!$('pfMore').dataset.ready) return true;
  const link = $('fLink').value.trim();
  if (link && !/^(https?:\/\/)?[^\s.]+\.[^\s]{2,}$/i.test(link)) { toast(t('pf_link_bad'), 'err'); $('fLink').focus(); return false; }
  const { error } = await sb.rpc('update_my_about', { p_interests: $('fInterests').value, p_languages: $('fLangs').value,
    p_goal: $('fGoal').value, p_link: link });
  if (error) { toast(/function .* does not exist|schema cache/i.test(error.message || '') ? t('pf_not_ready') : niceError(error), 'err'); return false; }
  return true;
}
$('saveProfile').addEventListener('click', async (e) => {
  if (!$('fName').value.trim()) return toast(t('v_title_l'), 'err');
  if (typeof prPhoneOk === 'function' && !prPhoneOk($('fPhone').value)) return toast(t('pr_phone_bad'), 'err');
  const b = e.currentTarget; b.disabled = true;
  try { if (await saveAbout() && await saveProfile()) toast(t('saved')); } finally { b.disabled = false; }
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
  const today = localDay();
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

/* ---------- Sign-in & safety ---------- */
const WAY = {
  email: ['pf_way_email', 'key'], google: ['Google', 'globe'], apple: ['Apple', 'lock'], 'custom:telegram': ['Telegram', 'send'], phone: ['phone', 'idcard']
};
function renderSafety() {
  const u = ME.user;
  const ids = (u.identities || []).map(i => i.provider);
  if (!ids.length) ids.push(u.app_metadata?.provider || 'email');
  const hasEmailLogin = ids.includes('email');
  $('pfWays').innerHTML = [...new Set(ids)].map(pr => {
    const [label, ic] = WAY[pr] || [pr, 'user'];
    const name = TR[label] ? t(label) : label;
    const who = pr === 'email' || pr === 'google' || pr === 'apple' ? (u.email || '') : '';
    return `<div class="pf-way">${icon(ic, 18)}<div><b>${esc(name)}</b>${who ? `<small class="muted">${esc(who)}</small>` : ''}</div>${icon('check', 16)}</div>`;
  }).join('') + (u.last_sign_in_at ? `<p class="muted small">${esc(t('pf_last', { d: fmtDateTime(u.last_sign_in_at) }))}</p>` : '');
  // no email at all (Telegram): offer a backup email first; a password needs an email
  $('pfBackup').hidden = !!u.email;
  $('pfPwBox').hidden = !u.email;
  $('pfPwH').textContent = t(hasEmailLogin ? 'change_password' : 'pf_pw_set_h');
  $('pfPwP').hidden = hasEmailLogin;
}
$('bkAdd').addEventListener('click', async (e) => {
  const em = $('bkEmail').value.trim().toLowerCase();
  if (!/^[^@\s]+@[^@\s]+\.[^@\s]{2,}$/.test(em)) { $('bkEmail').focus(); return toast(t('email') + '?', 'err'); }
  const b = e.currentTarget; b.disabled = true;
  const { error } = await sb.auth.updateUser({ email: em }, { emailRedirectTo: prUrl('profile.html') + '#security' });
  b.disabled = false;
  if (error) return toast(niceError(error), 'err');
  $('bkSent').textContent = t('pf_backup_sent', { e: em }); $('bkSent').hidden = false;
  if (typeof prCooldown === 'function') prCooldown(b);
});

$('changePw').addEventListener('click', async () => {
  const a = $('newPw').value, b = $('newPw2').value;
  if (a.length < 8) return toast(t('pw_short'), 'err');
  if (typeof prIsWeak === 'function' && prIsWeak(a)) return toast(t('pr_weak_pw'), 'err');
  if (a !== b) return toast(t('pw_mismatch'), 'err');
  const { error } = await sb.auth.updateUser({ password: a });
  if (error) return toast(niceError(error), 'err');
  $('newPw').value = $('newPw2').value = '';
  $('newPw').dispatchEvent(new Event('input'));
  toast(t('pw_changed'));
  const me = await sb.auth.getUser(); if (me.data?.user) { ME.user = me.data.user; renderSafety(); }
});
$('logoutAll').addEventListener('click', async () => {
  if (!(await ask(t('confirm_logout_all'), { key: 'confirm_logout_all' }))) return;
  await sb.auth.signOut({ scope: 'global' });
  location.replace('index.html');
});

/* ---------- Notifications: Telegram link + which groups go to Telegram (sql/20, sql/63) ---------- */
async function notifyApi(body) {
  const { data: { session } } = await sb.auth.getSession();
  const r = await fetch(SUPABASE_URL + '/functions/v1/notify', { method: 'POST', body: JSON.stringify(body),
    headers: { 'Authorization': 'Bearer ' + session.access_token, 'apikey': SUPABASE_KEY, 'Content-Type': 'application/json' } });
  const j = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(j.error || 'HTTP ' + r.status);
  return j;
}
async function loadTelegram() {
  const { data } = await sb.from('telegram_links').select('chat_id, username').eq('profile_id', ME.user.id).maybeSingle();
  TG = data || null;
  renderTelegram();
}
function renderTelegram() {
  $('pfTg').innerHTML = TG
    ? `<div class="pf-tg-on">${icon('check', 18)} <b>${esc(t('pf_tg_on', { u: TG.username ? '@' + TG.username : 'Telegram' }))}</b></div>
       <button class="btn ghost sm" id="tgOff">${esc(t('pf_tg_disconnect'))}</button>`
    : `<p class="muted">${esc(t('pf_tg_off'))}</p>
       <div class="pf-row"><button class="btn" id="tgOn">${icon('send', 15)} ${esc(t('pf_tg_connect'))}</button>
       <button class="btn ghost" id="tgCheck" hidden>${icon('check', 15)} ${esc(t('check_again'))}</button></div>
       <p class="muted small" id="tgHint" hidden>${esc(t('pf_tg_wait'))}</p>`;
  if ($('tgOff')) $('tgOff').onclick = async () => {
    const { error } = await sb.rpc('telegram_unlink'); if (error) return toast(niceError(error), 'err');
    TG = null; renderTelegram();
  };
  if ($('tgCheck')) $('tgCheck').onclick = loadTelegram;
  if ($('tgOn')) $('tgOn').onclick = async () => {
    const w = window.open('', '_blank');
    try {
      const [{ username }, code] = await Promise.all([notifyApi({ action: 'bot' }), sb.rpc('telegram_link_code')]);
      if (!username || code.error) throw new Error(t('pf_tg_notready'));
      w.location = `https://t.me/${username}?start=${code.data}`;
      $('tgHint').hidden = false; $('tgCheck').hidden = false;
    } catch (e) { if (w) w.close(); toast(/not configured/.test(e.message) ? t('pf_tg_notready') : (e.message || niceError(e)), 'err'); }
  };
}
// Which groups each role can get at all
function muteGroups() {
  const r = ME.profile.role;
  if (r === 'student') return ['university', 'library', 'community', 'psych', 'certs', 'chess'];
  const g = ['tasks', 'university', 'library', 'community', 'psych', 'observe', 'certs', 'chess'];
  if (r === 'admin') g.push('admin');
  return g;
}
function renderMute() {
  const ready = Array.isArray(ME.profile.tg_muted);
  const muted = ME.profile.tg_muted || [];
  $('pfMute').innerHTML = ready ? muteGroups().map(g => `<label class="pf-switch"><input type="checkbox" data-g="${g}"${muted.includes(g) ? '' : ' checked'}>
      <span class="pf-knob" aria-hidden="true"></span><span>${esc(t('pf_g_' + g))}</span></label>`).join('')
    : `<p class="muted small">${esc(t('pf_not_ready'))}</p>`;
}
$('pfMute').addEventListener('change', async (e) => {
  if (!e.target.matches('[data-g]')) return;
  const off = [...$('pfMute').querySelectorAll('[data-g]')].filter(x => !x.checked).map(x => x.dataset.g);
  const { data, error } = await sb.rpc('set_my_tg_muted', { p_groups: off });
  if (error) { e.target.checked = !e.target.checked; return toast(niceError(error), 'err'); }
  ME.profile.tg_muted = data || off; toast(t('saved'));
});

/* ---------- My school record (students; read-only) ---------- */
async function loadRecord() {
  const box = $('vRecord');
  const head = `<div class="card-h"><h2><span class="ic">${icon('idcard', 18)}</span> ${esc(t('pf_rec_h'))}</h2></div>`;
  const { data: st } = await sb.from('students').select('id, student_code, full_name, admission_year, current_class_id, status').eq('profile_id', ME.user.id).maybeSingle();
  if (!st) { box.innerHTML = head + emptyState('users', t('pf_rec_none')); return hydrateIcons(box); }
  const [cls, extra, certs, apps, letters] = await Promise.all([
    st.current_class_id ? sb.from('classes').select('name').eq('id', st.current_class_id).maybeSingle() : Promise.resolve({ data: null }),
    sb.from('student_profile_extra').select('*').eq('student_id', st.id).maybeSingle(),
    sb.from('student_exam_certificates').select('id, subject, result, valid_to').eq('student_id', st.id),
    sb.from('uni_applications').select('id, stage, university_id, program, deadline').eq('student_id', st.id).order('deadline', { ascending: true, nullsFirst: false }),
    sb.from('uni_letters').select('id, status').eq('student_id', st.id)
  ]);
  let unames = {};
  const ids = [...new Set((apps.data || []).map(a => a.university_id))];
  if (ids.length) { const u = await sb.from('universities').select('id, name, country').in('id', ids); unames = Object.fromEntries((u.data || []).map(x => [x.id, x])); }
  const today = localDay();
  const validCerts = (certs.data || []).filter(c => !c.valid_to || c.valid_to >= today).length;
  const lt = letters.data || [], ltDone = lt.filter(l => ['written', 'sent'].includes(l.status)).length;
  const x = extra.data || {};
  const goals = [['pf_g_unis', x.goal_universities], ['pf_g_major', x.goal_major], ['pf_g_career', x.goal_career], ['pf_g_exams', x.exam_plans],
    ['pf_g_clubs', x.clubs], ['pf_g_sports', x.sports], ['pf_g_hobbies', x.hobbies], ['pf_g_languages', x.languages], ['pf_g_volunteer', x.volunteering]]
    .filter(g => g[1] && String(g[1]).trim());
  const countries = (x.goal_countries || []).join(', ');
  if (countries) goals.unshift(['pf_g_countries', countries]);
  const stage = (s) => TR['un_st_' + s] ? t('un_st_' + s) : s;
  box.innerHTML = head + `<p class="muted small">${icon('lock', 13)} ${esc(t('pf_rec_ro'))}</p>
    <div class="pf-tiles">
      <div><small>${esc(t('pf_rec_code'))}</small><b>${esc(st.student_code || '—')}</b></div>
      <div><small>${esc(t('class'))}</small><b>${esc(cls.data?.name || ME.profile.class_name || '—')}</b></div>
      <div><small>${esc(t('pf_rec_since'))}</small><b>${esc(st.admission_year || '—')}</b></div>
      <a href="#certificates"><small>${esc(t('pf_rec_certs'))}</small><b>${validCerts}</b></a>
      <a href="universities.html"><small>${esc(t('pf_rec_unis'))}</small><b>${(apps.data || []).length}</b></a>
      <a href="letters.html"><small>${esc(t('pf_rec_letters'))}</small><b title="${lt.length ? esc(t('pf_rec_letters_n', { a: lt.length, b: ltDone })) : ''}">${lt.length ? ltDone + ' / ' + lt.length : '0'}</b></a>
    </div>
    ${goals.length ? `<h3 class="pf-sub">${icon('flag', 16)} ${esc(t('pf_rec_goals'))}</h3>
      <dl class="pf-facts">${goals.map(([l, v]) => `<div><dt>${esc(t(l))}</dt><dd>${esc(v)}</dd></div>`).join('')}</dl>` : ''}
    <h3 class="pf-sub">${icon('grad', 16)} ${esc(t('pf_rec_unis'))} <a class="pf-more" href="universities.html">${esc(t('pf_rec_open'))} →</a></h3>
    ${(apps.data || []).length ? `<div class="pf-unis">${apps.data.slice(0, 8).map(a => `<div><b>${esc(unames[a.university_id]?.name || '—')}</b>
        <small class="muted">${esc([unames[a.university_id]?.country, a.program].filter(Boolean).join(' · '))}${a.deadline ? ' · ' + esc(fmtDate(a.deadline)) : ''}</small>
        <span class="pf-stage pf-st-${esc(a.stage)}">${esc(stage(a.stage))}</span></div>`).join('')}</div>`
      : `<p class="muted small">${esc(t('pf_rec_no_unis'))}</p>`}`;
  hydrateIcons(box);
}
