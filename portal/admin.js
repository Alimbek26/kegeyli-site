let ME = null, PROFILES = [], APPS = [], ANN = [];
let editPersonId = null, editAppId = null, statusFilter = 'all';

const $ = (id) => document.getElementById(id);
const OPEN = (s) => !['submitted', 'accepted', 'rejected', 'waitlisted'].includes(s);
const STATUS_COLORS = {
  planning: 'var(--line)', in_progress: 'var(--gold)', submitted: 'var(--teal)',
  accepted: 'var(--green)', rejected: 'var(--red)', waitlisted: '#d49a2a'
};
const statusOptions = (sel) => Object.entries(STATUS_LABELS)
  .map(([v, l]) => `<option value="${v}" ${v === sel ? 'selected' : ''}>${esc(l)}</option>`).join('');
const numOrNull = (v, isInt) => {
  if (v === '' || v == null) return null;
  const n = isInt ? parseInt(v, 10) : parseFloat(v);
  return Number.isNaN(n) ? null : n;
};
const canEdit = () => ME.profile.role === 'admin';
const members = () => PROFILES.filter(p => isMember(p));
const pending = () => PROFILES.filter(p => p.role === 'pending');

/* ---------- Tabs ---------- */
const DEFAULT_TAB = FEATURES.overview ? 'overview' : 'students';
function showTab() {
  let tab = (location.hash || '#' + DEFAULT_TAB).slice(1);
  if ((tab === 'overview' && !FEATURES.overview) || (tab === 'applications' && !FEATURES.applications) || (tab === 'reports' && !FEATURES.forum) || ((tab === 'join' || tab === 'use') && ME && !canEdit())) tab = 'students';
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
  $('greet').textContent = greeting() + ', ' + (ME.profile.full_name || ME.user.email);
  $('appStatus').innerHTML = statusOptions('planning');
  $('pRole').innerHTML = ['student', 'teacher', 'admin', 'pending', 'blocked']
    .map(r => `<option value="${r}">${esc(ROLE_LABEL(r))}</option>`).join('');
  $('nav').innerHTML = navHtml('admin', ME.profile);
  $('nav').hidden = false;
  document.querySelector('[data-tab=reports]').hidden = !FEATURES.forum;
  document.body.classList.toggle('no-scores', !FEATURES.scores);
  document.body.classList.toggle('no-apps', !FEATURES.applications);
  if (!FEATURES.overview) document.querySelector('[data-tab=overview]').hidden = true;
  if (!FEATURES.applications) document.querySelector('[data-tab=applications]').hidden = true;
  showTab();
  await Promise.all([loadAnnouncements(), loadProfiles(), loadApplications()]);
  if (FEATURES.forum) loadReports();
  loadComments();
  loadSprint();
})();

/* ---------- Overview ---------- */
function renderOverview() {
  const students = PROFILES.filter(p => p.role === 'student');
  const accepted = APPS.filter(a => a.status === 'accepted').length;
  const soon = APPS.filter(a => a.deadline && OPEN(a.status) && daysLeft(a.deadline) >= 0 && daysLeft(a.deadline) <= 30)
    .sort((a, b) => a.deadline.localeCompare(b.deadline));
  const tile = (ic, color, k, v) => `<div class="card stat"><div class="ic ${color}">${icon(ic, 22)}</div>
    <div><div class="k">${esc(k)}</div><div class="v">${v}</div></div></div>`;
  $('ovStats').innerHTML =
    tile('users', '', t('students'), students.length) +
    tile('grad', 'gold', t('applications'), APPS.length) +
    tile('award', 'green', t('accepted'), accepted) +
    tile('clock', soon.length ? 'red' : '', t('due_30'), soon.length);

  const pend = pending();
  $('pendingBanner').hidden = !(pend.length && canEdit());
  $('pendingBanner').innerHTML = `<div class="ic">${icon('users', 24)}</div>
    <div style="flex:1"><b>${esc(t('pending_banner', { n: pend.length }))}</b>
    <div class="muted small">${pend.slice(0, 4).map(p => esc(p.full_name)).join(' · ')}</div></div>
    <span class="btn sm">${esc(t('review_now'))}</span>`;
  $('pendingDot').hidden = !pend.length;
  $('pendingDot').textContent = pend.length;

  $('ovDeadlines').innerHTML = soon.length
    ? soon.slice(0, 8).map(a => {
        const dt = new Date(a.deadline + 'T00:00:00'), d = daysLeft(a.deadline);
        return `<li><div class="dl-date"><b>${dt.getDate()}</b><small>${esc(monShort(dt.getMonth()))}</small></div>
          <div style="flex:1"><b>${esc(a.university)}</b><div class="muted small">${esc(a.profiles?.full_name || '')}</div></div>
          <span class="${d <= 7 ? 'due' : 'muted'} small">${d === 0 ? esc(t('today')) : esc(t('n_days', { n: d }))}</span></li>`;
      }).join('')
    : '<li style="border:0;padding:0">' + emptyState('check', t('no_deadlines')) + '</li>';

  const counts = {};
  APPS.forEach(a => counts[a.status] = (counts[a.status] || 0) + 1);
  const used = Object.keys(STATUS_LABELS).filter(s => counts[s]);
  $('ovBars').innerHTML = APPS.length
    ? `<div class="bars">${used.map(s => `<i style="width:${counts[s] / APPS.length * 100}%;background:${STATUS_COLORS[s]}" title="${esc(STATUS_LABELS[s])}"></i>`).join('')}</div>
       <div class="legend">${used.map(s => `<span><i style="background:${STATUS_COLORS[s]}"></i>${esc(STATUS_LABELS[s])} <b>${counts[s]}</b></span>`).join('')}</div>`
    : emptyState('chart', t('no_apps'));

  $('ovAnn').innerHTML = ANN.length
    ? `<div><b>${esc(ANN[0].title)}</b><div class="muted small">${fmtDate(ANN[0].created_at)}</div>
       <a href="#announcements" class="small">${esc(t('see_all_ann'))}</a></div>`
    : emptyState('megaphone', t('nothing_published'));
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
  renderOverview();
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
  $('appStudent').innerHTML = `<option value="">${esc(t('choose_student'))}</option>` + PROFILES
    .filter(p => p.role === 'student')
    .map(p => `<option value="${p.id}">${esc(p.full_name)}${p.class_name ? ' · ' + esc(p.class_name) : ''}</option>`).join('');
  renderPending();
  renderProfiles();
  renderOverview();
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
  const appCount = {};
  APPS.forEach(a => appCount[a.student_id] = (appCount[a.student_id] || 0) + 1);
  $('studentRows').innerHTML = rows.length
    ? rows.map(p => `<tr>
        <td><div class="person"><span class="avatar sm">${esc(initials(p.full_name))}</span>
          <div><b>${esc(p.full_name || '—')}</b>${unconfBadge(p.id)}${p.id === ME.user.id ? `<small>${esc(t('you'))}</small>` : ''}</div></div></td>
        <td>${esc(p.class_name || '—')}</td>
        <td class="col-score">${p.sat_score ?? '<span class="muted">—</span>'}</td>
        <td class="col-score">${p.ielts_score ?? '<span class="muted">—</span>'}</td>
        <td class="col-apps">${appCount[p.id] || '<span class="muted">0</span>'}</td>
        <td><span class="badge role-${esc(p.role)}">${esc(ROLE_LABEL(p.role))}</span>
          ${p.muted_until && new Date(p.muted_until) > Date.now() ? `<span class="badge rejected" title="${esc(fmtDate(p.muted_until))}">${icon('mute', 12)} ${esc(t('muted'))}</span>
            ${canEdit() ? `<button class="act" data-unmute="${p.id}">${esc(t('unmute'))}</button>` : ''}` : ''}</td>
        <td style="text-align:right">${canEdit() ? `<button class="btn sm ghost" data-edit-person="${p.id}">${icon('edit', 15)} ${esc(t('edit'))}</button>` : ''}</td>
      </tr>`).join('')
    : `<tr><td colspan="7">${emptyState('users', t('no_match'))}</td></tr>`;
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
  $('pSat').value = p.sat_score ?? '';
  $('pIelts').value = p.ielts_score ?? '';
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
    role: $('pRole').value,
    sat_score: numOrNull($('pSat').value, true),
    ielts_score: numOrNull($('pIelts').value, false)
  };
  const { error } = await sb.from('profiles').update(update).eq('id', editPersonId);
  if (error) return toast(niceError(error), 'err');
  $('personDlg').close();
  toast(t('saved_x', { x: update.full_name || '' }));
  if (editPersonId === ME.user.id) { ME.profile = { ...ME.profile, ...update }; fillUser(ME.profile, ME.user); }
  await loadProfiles();
  loadApplications();
});

/* ---------- Applications ---------- */
async function loadApplications() {
  const { data, error } = await sb.from('applications')
    .select('*, profiles(full_name, class_name)')
    .order('deadline', { ascending: true, nullsFirst: false });
  if (error) return toast(niceError(error), 'err');
  APPS = data;
  renderChips();
  renderApps();
  renderProfiles();
  renderOverview();
}

function renderChips() {
  const counts = { all: APPS.length };
  APPS.forEach(a => counts[a.status] = (counts[a.status] || 0) + 1);
  $('statusChips').innerHTML = [['all', t('all')], ...Object.entries(STATUS_LABELS)]
    .map(([v, l]) => `<button class="chip ${statusFilter === v ? 'on' : ''}" data-chip="${v}">${esc(l)} ${counts[v] || 0}</button>`).join('');
}
$('statusChips').addEventListener('click', (e) => {
  const v = e.target.closest('[data-chip]')?.dataset.chip;
  if (!v) return;
  statusFilter = v;
  renderChips(); renderApps();
});

function renderApps() {
  const rows = APPS.filter(a => statusFilter === 'all' || a.status === statusFilter);
  $('appRows').innerHTML = rows.length
    ? rows.map(a => {
        const d = daysLeft(a.deadline);
        const soon = d !== null && d >= 0 && d <= 14 && OPEN(a.status);
        return `<tr>
          <td><div class="person"><span class="avatar sm">${esc(initials(a.profiles?.full_name))}</span>
            <div><b>${esc(a.profiles?.full_name || '—')}</b><small>${esc(a.profiles?.class_name || '')}</small></div></div></td>
          <td><b>${esc(a.university)}</b><div class="muted small">${esc([a.country, a.program].filter(Boolean).join(' · '))}</div></td>
          <td>${fmtDate(a.deadline)}${soon ? `<div class="due small">${esc(daysText(d))}</div>` : ''}</td>
          <td><select data-status="${a.id}">${statusOptions(a.status)}</select></td>
          <td style="text-align:right;white-space:nowrap">
            <button class="btn sm ghost" data-edit-app="${a.id}" title="${esc(t('edit'))}">${icon('edit', 15)}</button>
            <button class="btn sm danger" data-del-app="${a.id}" title="${esc(t('delete'))}">${icon('trash', 15)}</button></td>
        </tr>`;
      }).join('')
    : `<tr><td colspan="5">${emptyState('grad', statusFilter === 'all' ? t('no_apps_add') : t('nothing_status'))}</td></tr>`;
}

function openAppDialog(app) {
  editAppId = app ? app.id : null;
  $('appDlgTitle').textContent = t(app ? 'edit_app' : 'add_app');
  $('appStudent').value = app ? app.student_id : '';
  $('appUni').value = app?.university || '';
  $('appCountry').value = app?.country || '';
  $('appProgram').value = app?.program || '';
  $('appDeadline').value = app?.deadline || '';
  $('appStatus').value = app?.status || 'planning';
  $('appNotes').value = app?.notes || '';
  $('appDlg').showModal();
}
$('newAppBtn').addEventListener('click', () => openAppDialog(null));

$('appForm').addEventListener('submit', async (e) => {
  if (e.submitter?.value !== 'save') return;
  e.preventDefault();
  const row = {
    student_id: $('appStudent').value,
    university: $('appUni').value.trim(),
    country: $('appCountry').value.trim() || null,
    program: $('appProgram').value.trim() || null,
    deadline: $('appDeadline').value || null,
    status: $('appStatus').value,
    notes: $('appNotes').value.trim() || null
  };
  const { error } = editAppId
    ? await sb.from('applications').update(row).eq('id', editAppId)
    : await sb.from('applications').insert(row);
  if (error) return toast(niceError(error), 'err');
  $('appDlg').close();
  toast(t(editAppId ? 'app_updated' : 'app_added'));
  loadApplications();
});

$('appRows').addEventListener('change', async (e) => {
  const id = e.target.dataset.status;
  if (!id) return;
  const { error } = await sb.from('applications').update({ status: e.target.value }).eq('id', id);
  if (error) return toast(niceError(error), 'err');
  toast(t('status_x', { x: STATUS_LABELS[e.target.value] }));
  loadApplications();
});

$('appRows').addEventListener('click', async (e) => {
  const editId = e.target.closest('[data-edit-app]')?.dataset.editApp;
  if (editId) return openAppDialog(APPS.find(a => String(a.id) === editId));
  const id = e.target.closest('[data-del-app]')?.dataset.delApp;
  if (!id || !(await ask(t('confirm_del_app'), { key: 'confirm_del_app' }))) return;
  const { error } = await sb.from('applications').delete().eq('id', id);
  if (error) return toast(niceError(error), 'err');
  toast(t('app_deleted'));
  loadApplications();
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
const postUrl = (c) => { const base = 'https://kegeyliqm.uz/' + ({ kaa: '', en: 'en/', uz: 'uz/', ru: 'ru/' }[c.lang] || ''), s = c.post.slice(11);
  for (const b of BOOKS) { if (s === b) return base + 'projects/' + b + '/'; const m = s.match(new RegExp('^' + b + '-(\\d+)$')); if (m) return base + 'projects/' + b + '/' + m[1] + '/'; }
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
