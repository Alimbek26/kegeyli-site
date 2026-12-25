let ME = null, PROFILES = [], ANN = [];
let editPersonId = null;

const $ = (id) => document.getElementById(id);
const canEdit = () => ME.profile.role === 'admin';
const members = () => PROFILES.filter(p => isMember(p));
const pending = () => PROFILES.filter(p => p.role === 'pending');

/* ---------- Tabs ---------- */
const DEFAULT_TAB = 'students';
function showTab() {
  let tab = (location.hash || '#' + DEFAULT_TAB).slice(1);
  if (!document.querySelector(`[data-panel="${CSS.escape(tab)}"]`) && tab !== 'events') tab = DEFAULT_TAB;   // an old or mistyped address; the events panel is added later (events-admin.js)
  if ((tab === 'reports' && !FEATURES.forum) || ((tab === 'join' || tab === 'use') && ME && !canEdit())) tab = 'students';
  document.querySelectorAll('[data-panel]').forEach(p => p.hidden = p.dataset.panel !== tab);
  document.querySelectorAll('[data-tab]').forEach(a => a.classList.toggle('active', a.dataset.tab === tab));
  window.scrollTo({ top: 0 });
  if (tab === 'join' && ME) AJN.open();   // who has joined (admin-join.js)
  if (tab === 'use' && ME) AUS.open();   // page use (admin-use.js, sql/148)
  document.querySelector('#tabs a.active')?.scrollIntoView({ block: 'nearest', inline: 'center' });
}
window.addEventListener('hashchange', showTab);

/* ---------- Start ---------- */
(async () => {
  ME = await getMe();
  if (!ME) return location.replace('index.html');
  if (!isStaff(ME.profile)) return location.replace('dashboard.html');
  fillUser(ME.profile, ME.user);
  if (!canEdit()) $('teacherNote').hidden = false;
  document.querySelector('[data-tab=join]').hidden = !canEdit();
  document.querySelector('[data-tab=use]').hidden = !canEdit();
  $('pRole').innerHTML = ['student', 'teacher', 'admin', 'pending', 'blocked']
    .map(r => `<option value="${r}">${esc(ROLE_LABEL(r))}</option>`).join('');
  $('nav').innerHTML = navHtml('admin', ME.profile);
  $('nav').hidden = false;
  document.querySelector('[data-tab=reports]').hidden = !FEATURES.forum;
  showTab();
  await Promise.all([loadAnnouncements(), loadProfiles()]);
  if (FEATURES.forum) loadReports();
  loadComments();
  loadSprint();
})();

/* ---------- Number of accounts waiting for approval on the People tab ---------- */
function renderPendingDot() {
  const n = pending().length;
  $('pendingDot').hidden = !n;
  $('pendingDot').textContent = n;
}

/* ---------- Announcements ---------- */
async function loadAnnouncements() {
  const { data, error } = await sb.from('announcements').select('*').order('created_at', { ascending: false });
  if (error) return toast(niceError(error), 'err');
  ANN = data;
  $('annList').innerHTML = ANN.length
    ? ANN.map(a => `<li><h3>${esc(a.title)}</h3><div class="d">${fmtDate(a.created_at)}</div>
        ${a.body ? `<p>${esc(a.body)}</p>` : ''}
        <div class="acts"><button class="btn sm danger" data-del-ann="${a.id}">${icon('trash', 15)} ${esc(t('delete'))}</button></div></li>`).join('')
    : '<li style="border:0;padding:0;margin:0">' + emptyState('megaphone', t('no_ann_first')) + '</li>';
}

$('annForm').addEventListener('submit', async (e) => {
  e.preventDefault();
  const btn = e.target.querySelector('button');
  btn.disabled = true;
  const { error } = await sb.from('announcements').insert({
    title: $('annTitle').value.trim(), body: $('annBody').value.trim() || null
  });
  btn.disabled = false;
  if (error) return toast(niceError(error), 'err');
  e.target.reset();
  toast(t('ann_published'));
  loadAnnouncements();
});

$('annList').addEventListener('click', async (e) => {
  const id = e.target.closest('[data-del-ann]')?.dataset.delAnn;
  if (!id || !(await ask(t('confirm_del_ann'), { key: 'confirm_del_ann' }))) return;
  const { error } = await sb.from('announcements').delete().eq('id', id);
  if (error) return toast(niceError(error), 'err');
  toast(t('ann_deleted'));
  loadAnnouncements();
});

/* ---------- People ---------- */
async function loadProfiles() {
  const { data, error } = await (ME.profile.role === 'admin' ? sb.from('profiles') : sb.rpc('people')).select('*').order('full_name');
  if (error) return toast(niceError(error), 'err');
  PROFILES = data;
  if (ME.profile.role === 'admin') { await loadAccounts(); loadJoinCode(); }
  const classes = [...new Set(members().map(p => p.class_name).filter(Boolean))].sort((a, b) => parseInt(a) - parseInt(b) || a.localeCompare(b));
  const keep = $('classFilter').value;
  $('classFilter').innerHTML = `<option value="">${esc(t('all_classes'))}</option>` + classes.map(c => `<option>${esc(c)}</option>`).join('');
  $('classFilter').value = keep;
  renderPending();
  renderProfiles();
  renderPendingDot();
}

/* ---------- Registration join code (sql/59, 61): admin reads and changes it ---------- */
async function loadJoinCode() {
  const { data, error } = await sb.rpc('reg_get_code');
  if (error) return;                                   // not admin or sql/61 not installed
  $('codeCard').hidden = false;
  $('codeInput').value = data || '';
  $('codeState').textContent = data ? '' : t('pr_code_off');
}
$('codeForm').addEventListener('submit', async (e) => {
  e.preventDefault();
  const v = $('codeInput').value.trim();
  const { error } = await sb.rpc('reg_set_code', { p_code: v });
  if (error) return toast(niceError(error), 'err');
  toast(t('pr_code_saved'));
  $('codeState').textContent = v ? '' : t('pr_code_off');
});

/* ---------- Account status (sql/58 admin_accounts): confirmed email, sign-in method, last login ---------- */
let ACCT = {};
async function loadAccounts() {
  const { data, error } = await sb.rpc('admin_accounts');
  ACCT = {};
  if (error) return;                                   // sql/58 not installed yet: just no badges
  // sign-in services (Google, Apple, Telegram) count as confirmed, even before sql/62 is run
  (data || []).forEach(a => { if (!['email', 'phone'].includes(a.provider || 'email')) a.confirmed = true; ACCT[a.id] = a; });
  const old = (data || []).filter(a => !a.confirmed && Date.now() - new Date(a.created_at) > 14 * 86400000).length;
  $('cleanCard').hidden = !old;
  $('cleanText').textContent = t('pr_clean_p', { n: old });
}
const unconfBadge = (id) => ACCT[id] && !ACCT[id].confirmed
  ? ` <span class="badge pr-unconf" title="${esc(t('pr_unconf_tip'))}">${icon('alert', 12)} ${esc(t('pr_unconf'))}</span>` : '';

function renderPending() {
  const list = pending();
  $('pendingCard').hidden = !list.length || !canEdit();
  $('pendingTitle').textContent = t('pending_h', { n: list.length });
  $('pendingList').innerHTML = list.map(p => {
    const asT = p.requested_role === 'teacher';
    return `<div class="pending-row">
      <div class="person"><span class="avatar sm">${esc(initials(p.full_name))}</span>
        <div><b>${esc(p.full_name || '—')}</b>${unconfBadge(p.id)}
          <small>${esc(t('wants_as', { r: ROLE_LABEL(p.requested_role || 'student') }))}${p.class_name ? ' · ' + esc(p.class_name) : ''}${p.phone ? ' · ' + esc(p.phone) : ''} · ${esc(t('registered_at', { d: fmtDate(p.created_at) }))}</small></div></div>
      <div class="filters">
        <button class="btn sm ${asT ? 'ghost' : ''}" data-approve="${p.id}" data-as="student">${icon('check', 15)} ${esc(t('approve_student'))}</button>
        <button class="btn sm ${asT ? '' : 'ghost'}" data-approve="${p.id}" data-as="teacher">${icon('check', 15)} ${esc(t('approve_teacher'))}</button>
        <button class="btn sm danger" data-reject="${p.id}">${icon('x', 15)} ${esc(t('reject'))}</button>
      </div></div>`;
  }).join('');
}

$('pendingList').addEventListener('click', async (e) => {
  const ap = e.target.closest('[data-approve]'), rj = e.target.closest('[data-reject]');
  const id = ap?.dataset.approve || rj?.dataset.reject;
  if (!id) return;
  const p = PROFILES.find(x => x.id === id);
  if (rj && !(await ask(t('confirm_reject', { x: p.full_name }), { key: 'confirm_reject' }))) return;
  const role = ap ? ap.dataset.as : 'blocked';
  const update = { role };
  if (role === 'teacher') update.class_name = null;
  const { error } = await sb.from('profiles').update(update).eq('id', id);
  if (error) return toast(niceError(error), 'err');
  menuCountsSoon();
  toast(t(ap ? 'approved_x' : 'rejected_x', { x: p.full_name }));
  loadProfiles();
});

function renderProfiles() {
  const q = $('studentSearch').value.trim().toLowerCase();
  const cls = $('classFilter').value;
  const rows = PROFILES.filter(p => p.role !== 'pending' &&
    (!q || (p.full_name || '').toLowerCase().includes(q)) && (!cls || p.class_name === cls));
  $('peopleCount').textContent = rows.length;
  $('studentRows').innerHTML = rows.length
    ? rows.map(p => `<tr>
        <td><div class="person"><span class="avatar sm">${esc(initials(p.full_name))}</span>
          <div><b>${esc(p.full_name || '—')}</b>${unconfBadge(p.id)}${p.id === ME.user.id ? `<small>${esc(t('you'))}</small>` : ''}</div></div></td>
        <td>${esc(p.class_name || '—')}</td>
        <td><span class="badge role-${esc(p.role)}">${esc(ROLE_LABEL(p.role))}</span>
          ${p.muted_until && new Date(p.muted_until) > Date.now() ? `<span class="badge rejected" title="${esc(fmtDate(p.muted_until))}">${icon('mute', 12)} ${esc(t('muted'))}</span>
            ${canEdit() ? `<button class="act" data-unmute="${p.id}">${esc(t('unmute'))}</button>` : ''}` : ''}</td>
        <td style="text-align:right">${canEdit() ? `<button class="btn sm ghost" data-edit-person="${p.id}">${icon('edit', 15)} ${esc(t('edit'))}</button>` : ''}</td>
      </tr>`).join('')
    : `<tr><td colspan="4">${emptyState('users', t('no_match'))}</td></tr>`;
}
$('studentSearch').addEventListener('input', renderProfiles);
$('classFilter').addEventListener('change', renderProfiles);

$('studentRows').addEventListener('click', async (e) => {
  const um = e.target.closest('[data-unmute]')?.dataset.unmute;
  if (um) {
    const { error } = await sb.from('profiles').update({ muted_until: null }).eq('id', um);
    if (error) return toast(niceError(error), 'err');
    toast(t('unmuted')); return loadProfiles();
  }
  const id = e.target.closest('[data-edit-person]')?.dataset.editPerson;
  if (!id) return;
  const p = PROFILES.find(x => x.id === id);
  editPersonId = id;
  $('pName').value = p.full_name || '';
  $('pClass').value = p.class_name || '';
  $('pRole').value = p.role;
  $('pReset').hidden = id === ME.user.id;
  const a = ACCT[id];
  $('pAcc').hidden = !a;
  if (a) $('pAcc').innerHTML = `<div>${esc(t('pr_acc_email', { e: a.email || '—' }))}${a.provider === 'google' ? ' · ' + esc(t('pr_acc_google')) : a.provider === 'apple' ? ' · ' + esc(t('pr_acc_apple')) : /telegram/.test(a.provider || '') ? ' · ' + esc(t('pr_acc_telegram')) : ''}</div>
    <div class="muted small">${esc(a.last_sign_in_at ? t('pr_acc_last', { d: fmtDate(a.last_sign_in_at) }) : t('pr_acc_never'))}</div>
    ${a.confirmed ? '' : `<div class="pr-unconf-box">${icon('alert', 15)} ${esc(t('pr_unconf_tip'))}
      <button type="button" class="btn sm ghost" id="pResend">${icon('send', 15)} ${esc(t('pr_resend_for'))}</button></div>`}`;
  if ($('pResend')) $('pResend').onclick = async (ev) => {
    const b = ev.currentTarget; b.disabled = true;
    const { error } = await sb.auth.resend({ type: 'signup', email: a.email, options: { emailRedirectTo: new URL('dashboard.html', location.href).href } });
    if (error) { b.disabled = false; return toast(/rate|seconds/i.test(error.message || '') ? t('pr_too_many') : niceError(error), 'err'); }
    toast(t('pr_resent'));
  };
  $('pResetOut').hidden = true; $('pResetOut').innerHTML = '';
  $('personDlg').showModal();
});

$('personForm').addEventListener('submit', async (e) => {
  if (e.submitter?.value !== 'save') return;
  e.preventDefault();
  if (editPersonId === ME.user.id && $('pRole').value !== 'admin' && !(await ask(t('self_demote'), { key: 'self_demote' }))) return;
  const update = {
    full_name: $('pName').value.trim() || null,
    class_name: $('pClass').value.trim() || null,
    role: $('pRole').value
  };
  const { error } = await sb.from('profiles').update(update).eq('id', editPersonId);
  if (error) return toast(niceError(error), 'err');
  $('personDlg').close();
  toast(t('saved_x', { x: update.full_name || '' }));
  if (editPersonId === ME.user.id) { ME.profile = { ...ME.profile, ...update }; fillUser(ME.profile, ME.user); }
  await loadProfiles();
});

/* ---------- Forum reports ---------- */
async function loadReports() {
  const { data, error } = await sb.from('forum_reports')
    .select('id, reason, created_at, reporter_id, post_id, forum_posts(id, body, thread_id, author_id, hidden)')
    .eq('resolved', false).order('created_at', { ascending: false });
  if (error) return;
  const list = (data || []).filter(r => r.forum_posts);
  $('reportDot').hidden = !list.length;
  $('reportDot').textContent = list.length;
  const who = (id) => PROFILES.find(p => p.id === id) || {};
  $('reportList').innerHTML = list.length ? list.map(r => {
    const post = r.forum_posts, author = who(post.author_id);
    return `<div class="report-row" data-rid="${r.id}" data-pid="${post.id}" data-author="${post.author_id}">
      <div class="row-between"><div class="person">${avatarHtml(author, 'sm')}<div><b>${esc(author.full_name || '—')}</b>
        <small>${esc(t('reported_by', { x: who(r.reporter_id).full_name || '—' }))} · ${esc(fmtDateTime(r.created_at))}</small></div></div>
        <a class="btn ghost sm" href="forum.html#t/${post.thread_id}" target="_blank">${icon('chat', 15)} ${esc(t('open'))}</a></div>
      <div class="answer-box">${esc(post.body.length > 600 ? post.body.slice(0, 600) + '…' : post.body)}</div>
      ${r.reason ? `<div class="small"><b>${esc(t('reason'))}:</b> ${esc(r.reason)}</div>` : ''}
      <div class="filters">
        <button class="btn sm danger" data-ract="hide">${icon('eyeOff', 15)} ${esc(t(post.hidden ? 'already_hidden' : 'hide_post'))}</button>
        ${canEdit() ? `<button class="btn sm danger" data-ract="mute">${icon('mute', 15)} ${esc(t('mute_7'))}</button>` : ''}
        <button class="btn sm ghost" data-ract="dismiss">${icon('check', 15)} ${esc(t('dismiss'))}</button>
      </div></div>`;
  }).join('') : emptyState('check', t('no_reports'));
  fillAvatars($('reportList'));
}
$('reportList').addEventListener('click', async (e) => {
  const b = e.target.closest('[data-ract]'); if (!b) return;
  const row = b.closest('[data-rid]'), rid = row.dataset.rid;
  if (b.dataset.ract === 'hide') {
    const { error } = await sb.from('forum_posts').update({ hidden: true }).eq('id', row.dataset.pid);
    if (error) return toast(niceError(error), 'err');
  }
  if (b.dataset.ract === 'mute') {
    if (!(await ask(t('confirm_mute'), { key: 'confirm_mute' }))) return;
    const until = new Date(Date.now() + 7 * 864e5).toISOString();
    const { error } = await sb.from('profiles').update({ muted_until: until }).eq('id', row.dataset.author);
    if (error) return toast(niceError(error), 'err');
    toast(t('muted_ok'));
  }
  await sb.from('forum_reports').update({ resolved: true }).eq('id', rid);
  if (b.dataset.ract !== 'mute') toast(t(b.dataset.ract === 'hide' ? 'post_hidden' : 'report_dismissed'));
  loadReports();
});

/* ---------- Comments under news posts (public site) ---------- */
let cmFilter = 'approved';
// "New" = comments written since you last opened this tab (remembered in this browser)
const cmSeen = () => { try { return localStorage.getItem('kq-cm-seen') || '1970-01-01T00:00:00Z'; } catch (_) { return '1970-01-01T00:00:00Z'; } };
const cmMarkSeen = () => { try { localStorage.setItem('kq-cm-seen', new Date().toISOString()); } catch (_) {} };
window.addEventListener('hashchange', () => { if (location.hash === '#comments') { cmMarkSeen(); $('commentDot').hidden = true; } });
// Book comments use keys like 2026-12-04-komfort-zonani-joq-etiw(-N) and live under projects/
const BOOKS = ['komfort-zonani-joq-etiw'];
const COURSE = { curricula: 'curricula/', 'course-admissions': 'course/admissions/', 'course-sop-case': 'course/sop-case/' };   // lessons of the counsellor course
const postUrl = (c) => { const base = 'https://kegeyliqm.uz/' + ({ kaa: '', en: 'en/', uz: 'uz/', ru: 'ru/' }[c.lang] || ''), s = c.post.slice(11);
  for (const b of BOOKS) { if (s === b) return base + 'projects/' + b + '/'; const m = s.match(new RegExp('^' + b + '-(\\d+)$')); if (m) return base + 'projects/' + b + '/' + m[1] + '/'; }
  if (COURSE[s]) return base + COURSE[s];
  if (s === 'seminar') return base + 'teachers/seminars/' + c.post.slice(0, 10) + '/';  // seminar pages: key <date>-seminar
  return base + 'news/' + c.post + '/'; };
const postTitle = (slug) => slug.slice(11) === 'seminar' ? 'Seminar ' + slug.slice(0, 10) : slug.slice(11).replace(/-/g, ' ');
async function loadComments() {
  const [{ data, error }, { count }] = await Promise.all([
    sb.from('news_comments').select('*').eq('status', cmFilter).order('created_at', { ascending: false }).limit(200),
    sb.from('news_comments').select('id', { count: 'exact', head: true }).eq('status', 'approved').gt('created_at', cmSeen())
  ]);
  if (location.hash === '#comments') cmMarkSeen();
  $('commentDot').hidden = !count; $('commentDot').textContent = count || '';
  if (error) { $('commentList').innerHTML = emptyState('x', niceError(error)); return; }
  const list = data || [];
  $('commentList').innerHTML = list.length ? list.map(c => `<div class="report-row" data-cid="${c.id}">
    <div class="row-between"><div><b>${esc(c.name)}</b>
      ${c.staff ? '<small style="background:var(--teal);color:#fff;border-radius:99px;padding:1px 7px;font-weight:700">✓ Mektep</small>' : ''}
      <small class="muted"> · ${esc(fmtDateTime(c.created_at))} · ${esc(c.lang.toUpperCase())}${c.parent_id ? ' · ↳ #' + c.parent_id + (c.reply_to ? ' @' + esc(c.reply_to) : '') : ''}${c.likes ? ' · ❤ ' + c.likes : ''}${c.reports ? ' · <b style="color:var(--red)">⚑ ' + c.reports + '</b>' : ''}${c.deleted ? ' · 🗑' : ''}</small></div>
      <a class="btn ghost sm" href="${esc(postUrl(c))}#c-${c.id}" target="_blank" rel="noopener">${icon('globe', 15)} ${esc(postTitle(c.post))}</a></div>
    <div class="answer-box">${esc(c.body)}</div>
    <label class="small"><span>${esc(t('cm_reply'))}</span>
      <textarea rows="2" maxlength="1000" data-reply placeholder="${esc(t('cm_reply_ph'))}">${esc(c.reply || '')}</textarea></label>
    <div class="filters">
      ${c.status !== 'approved' ? `<button class="btn sm" data-cact="approve">${icon('check', 15)} ${esc(t('cm_approve'))}</button>` : `<button class="btn sm ghost" data-cact="save">${icon('check', 15)} ${esc(t('cm_save_reply'))}</button>`}
      ${c.status !== 'hidden' ? `<button class="btn sm ghost" data-cact="hide">${icon('eyeOff', 15)} ${esc(t('cm_hide'))}</button>` : ''}
      <button class="btn sm danger" data-cact="delete">${icon('trash', 15)} ${esc(t('cm_delete'))}</button>
    </div></div>`).join('') : emptyState('check', t('cm_none'));
}
$('cmFilter').addEventListener('click', (e) => {
  const b = e.target.closest('[data-cf]'); if (!b) return;
  cmFilter = b.dataset.cf;
  document.querySelectorAll('#cmFilter [data-cf]').forEach(x => x.classList.toggle('ghost', x !== b));
  loadComments();
});
$('commentList').addEventListener('click', async (e) => {
  const b = e.target.closest('[data-cact]'); if (!b) return;
  const row = b.closest('[data-cid]'), id = row.dataset.cid, act = b.dataset.cact;
  const reply = row.querySelector('[data-reply]').value.trim() || null;
  let res;
  if (act === 'delete') {
    if (!(await ask(t('cm_confirm_delete'), { key: 'cm_confirm_delete' }))) return;
    res = await sb.from('news_comments').delete().eq('id', id);
  } else {
    const upd = { reply, reviewed_at: new Date().toISOString(), reviewed_by: ME.user.id };
    if (act === 'approve') upd.status = 'approved';
    if (act === 'hide') upd.status = 'hidden';
    res = await sb.from('news_comments').update(upd).eq('id', id);
  }
  if (res.error) return toast(niceError(res.error), 'err');
  toast(t({ approve: 'cm_approved', hide: 'cm_hidden_ok', delete: 'cm_deleted', save: 'cm_saved' }[act]));
  loadComments();
});

/* ---------- Maths sprint scores (public game sprint/) ---------- */
async function loadSprint() {
  const box = $('sprintList'); if (!box) return;
  const [a, g, st] = await Promise.all([
    sb.from('sprint_scores').select('id,name,cls,level,score,lang,created_at').order('created_at', { ascending: false }).limit(100),
    sb.from('game_scores').select('id,name,cls,game,score,lang,created_at').order('created_at', { ascending: false }).limit(100),
    sb.from('study_scores').select('id,name,cls,minutes,lang,created_at').order('created_at', { ascending: false }).limit(100)]);
  if (a.error) { box.innerHTML = emptyState('x', niceError(a.error)); return; }
  // other games (words, flags, elements) share one list; the table may not exist yet
  const data = a.data.map(r => ({ ...r, t: 'sprint_scores', tag: 'L' + r.level }))
    .concat(g.error ? [] : g.data.map(r => ({ ...r, t: 'game_scores', tag: r.game })))
    // study timer leaderboard (sql/45); minutes shown as the score
    .concat(st.error ? [] : st.data.map(r => ({ ...r, t: 'study_scores', tag: 'study', score: r.minutes + ' min' })))
    .sort((x, y) => y.created_at.localeCompare(x.created_at)).slice(0, 120);
  box.innerHTML = (data || []).length ? data.map(r => `<div class="report-row row-between" data-sid="${r.id}" data-t="${r.t}">
    <div><b>${esc(r.name)}</b> <small class="muted">· ${esc(r.cls === 'guest' ? '—' : r.cls)} · ${esc(r.tag)} · ${esc(fmtDateTime(r.created_at))}</small></div>
    <div class="filters"><b>${r.score}</b> <button class="btn sm danger" data-sdel>${icon('trash', 15)} ${esc(t('cm_delete'))}</button></div></div>`).join('') : emptyState('check', t('sp_none'));
}
$('sprintList')?.addEventListener('click', async (e) => {
  const b = e.target.closest('[data-sdel]'); if (!b) return;
  if (!(await ask(t('sp_confirm'), { key: 'sp_confirm' }))) return;
  const row = b.closest('[data-sid]'); const tbl = ['game_scores', 'study_scores'].includes(row.dataset.t) ? row.dataset.t : 'sprint_scores';
  const { error } = await sb.from(tbl).delete().eq('id', row.dataset.sid);
  if (error) return toast(niceError(error), 'err');
  toast(t('cm_deleted')); loadSprint();
});

/* ---------- Admin: temporary password for someone who can't open their email (functions/admin-users) ---------- */
$('pResetBtn').addEventListener('click', async () => {
  const p = PROFILES.find(x => x.id === editPersonId); if (!p) return;
  if (!(await ask(t('pr_ad_reset_ask', { n: p.full_name || '—' }), { danger: false, ok: t('pr_ad_reset') }))) return;
  const btn = $('pResetBtn'); btn.disabled = true;
  try {
    const { data: { session } } = await sb.auth.getSession();
    const r = await fetch(SUPABASE_URL + '/functions/v1/admin-users', { method: 'POST',
      headers: { Authorization: 'Bearer ' + session.access_token, apikey: SUPABASE_KEY, 'Content-Type': 'application/json' },
      body: JSON.stringify({ action: 'reset', user_id: p.id }) });
    const out = await r.json().catch(() => ({}));
    if (r.status === 404 && !out.error) return toast(t('pr_ad_fn_missing'), 'err');
    if (!r.ok) return toast(out.error || t('something_wrong'), 'err');
    const box = $('pResetOut');
    box.innerHTML = `<b>${esc(t('pr_ad_reset_h'))}</b><code>${esc(out.password)}</code>
      <p class="small muted" style="margin:0 0 10px">${esc(t('pr_ad_reset_p', { n: p.full_name || '—', e: out.email || '—' }))}</p>
      <button type="button" class="btn sm" id="pCopy">${icon('paste', 15)} ${esc(t('pr_copy'))}</button>`;
    box.hidden = false;
    $('pCopy').addEventListener('click', () => navigator.clipboard?.writeText(out.password).then(() => toast(t('pr_copied'))));
  } catch (e) { toast(t('pr_ad_fn_missing'), 'err'); }
  finally { btn.disabled = false; }
});

/* ---------- Delete old unconfirmed accounts (functions/admin-users "cleanup"; only when the admin presses) ---------- */
async function usersFn(body) {
  const { data: { session } } = await sb.auth.getSession();
  const r = await fetch(SUPABASE_URL + '/functions/v1/admin-users', { method: 'POST',
    headers: { Authorization: 'Bearer ' + session.access_token, apikey: SUPABASE_KEY, 'Content-Type': 'application/json' },
    body: JSON.stringify(body) });
  const out = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(out.error || (r.status === 404 ? t('pr_ad_fn_missing') : t('something_wrong')));
  return out;
}
$('cleanBtn').addEventListener('click', async () => {
  const btn = $('cleanBtn'); btn.disabled = true;
  try {
    const { count } = await usersFn({ action: 'cleanup', dry: true });
    if (!count) { toast(t('pr_clean_none')); return; }
    if (!(await ask(t('pr_clean_ask', { n: count }), { danger: true, ok: t('pr_clean_btn') }))) return;
    const { deleted } = await usersFn({ action: 'cleanup' });
    toast(t('pr_clean_done', { n: deleted }));
    loadProfiles();
  } catch (e) { toast(niceError(e), 'err'); }
  finally { btn.disabled = false; }
});
