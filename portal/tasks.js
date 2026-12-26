// Assignment planner (sql/20-staff-tasks.sql).
// Managers (director, deputies, admin) give tasks; staff accept, upload a report and confirm; the giver accepts it.
// Accepted reports get a number + check code; the acceptance slip carries a QR code for portal/report.html.
let ME = null, MGR = false, LEVEL = null, REPS = {}, TASKS = [], ASG = [], NAMES = {}, PEOPLE = [], NOTIFS = [], TG = null, RETURNS = {};
const $ = (id) => document.getElementById(id);
const VERIFY_URL = 'https://kegeyliqm.uz/portal/report.html';
const CATS = ['report', 'plan', 'event', 'document', 'inspection', 'lesson', 'other'];
const PRIS = ['low', 'normal', 'high', 'urgent'];
const OPEN_ST = ['assigned', 'accepted', 'returned'];
const MAX_REPORT = 50 * 1024 * 1024;
const state = { mine: 'todo', given: 'open', onlyMine: false, per: null, arch: { q: '', cat: '', year: '', who: '' } };

const isAdmin = () => ME.profile.role === 'admin';
const taskOf = (id) => TASKS.find(t => t.id === id);
const asgOf = (taskId) => ASG.filter(a => a.task_id === taskId && a.status !== 'removed');
const myAsg = (taskId) => ASG.find(a => a.task_id === taskId && a.assignee === ME.user.id && a.status !== 'removed');
const canManage = (t) => t && (t.created_by === ME.user.id || isAdmin());
const nm = (id) => NAMES[id]?.full_name || '—';
const pos = (id) => NAMES[id]?.job_title || '';
const isOverdue = (t, a) => t && t.status === 'open' && t.due_at && new Date(t.due_at) < Date.now() && (!a || OPEN_ST.includes(a.status));
const childTasks = (asgId) => TASKS.filter(x => x.parent_assignment_id === asgId && x.status !== 'cancelled');
const parentAsg = (tk) => tk && tk.parent_assignment_id ? ASG.find(a => a.id === tk.parent_assignment_id) : null;
const lateDone = (t, a) => t.due_at && a.submitted_at && new Date(a.submitted_at) > new Date(t.due_at);

(async () => {
  ME = await getMe();
  if (!ME) return location.replace('index.html');
  if (!isStaff(ME.profile)) return location.replace('dashboard.html');
  fillUser(ME.profile, ME.user);
  $('nav').innerHTML = navHtml('tk_title', ME.profile);
  const { data: lvl } = await sb.rpc('task_level');   // 'director' (also admins), 'deputy' or null
  LEVEL = lvl || null; MGR = !!LEVEL;
  $('newBtn').hidden = !MGR;
  $('pageSub').textContent = t(MGR ? 'tk_sub_mgr' : 'tk_sub_staff');
  window.addEventListener('hashchange', route);
  await load();
  route();
})();

async function load() {
  const [tk, as, nf, tg, rp] = await Promise.all([
    fetchAll(() => sb.from('staff_tasks').select('*').order('created_at', { ascending: false }).order('id')),
    fetchAll(() => sb.from('staff_task_assignees').select('*').order('id')),
    sb.from('notifications').select('*').order('created_at', { ascending: false }).limit(40),
    sb.from('telegram_links').select('chat_id, username').eq('profile_id', ME.user.id).maybeSingle(),
    fetchAll(() => sb.from('staff_reports').select('id, assignment_id, status').not('assignment_id', 'is', null).order('id'))
  ]);
  if (tk.error) return toast(niceError(tk.error), 'err');
  TASKS = tk.data || []; ASG = as.data || []; NOTIFS = nf.data || []; TG = tg.data || null;
  REPS = {}; (rp.data || []).forEach(r => { REPS[r.assignment_id] = r; });   // reports written in the portal (sql/22)
  if (MGR && !PEOPLE.length) { const { data } = await sb.rpc('task_people'); PEOPLE = data || []; }
  if (MGR) {   // how many times each report was sent back (for the monthly report)
    const { data } = await sb.from('staff_task_events').select('assignment_id').eq('kind', 'returned');
    RETURNS = {}; (data || []).forEach(e => { RETURNS[e.assignment_id] = (RETURNS[e.assignment_id] || 0) + 1; });
  }
  const ids = new Set([ME.user.id]);
  TASKS.forEach(x => ids.add(x.created_by));
  ASG.forEach(a => { ids.add(a.assignee); if (a.reviewed_by) ids.add(a.reviewed_by); });
  PEOPLE.forEach(p => { NAMES[p.id] = p; });
  const missing = [...ids].filter(i => !NAMES[i]);
  if (missing.length) { const { data } = await sb.rpc('task_names', { ids: missing }); (data || []).forEach(p => { NAMES[p.id] = p; }); }
  renderBell();
}

// Every action: call the database, tell Telegram, reload, redraw
async function act(fn, args, okMsg) {
  const { data, error } = await sb.rpc(fn, args);
  if (error) { toast(niceError(error), 'err'); return null; }
  flushTelegram();
  if (okMsg) toast(typeof okMsg === 'function' ? okMsg(data) : okMsg);
  await load(); route();
  return data ?? true;
}
async function flushTelegram() {
  try {
    const { data: { session } } = await sb.auth.getSession();
    fetch(SUPABASE_URL + '/functions/v1/notify', { method: 'POST', body: JSON.stringify({ action: 'flush' }),
      headers: { 'Authorization': 'Bearer ' + session.access_token, 'apikey': SUPABASE_KEY, 'Content-Type': 'application/json' } }).catch(() => {});
  } catch {}
}
async function notifyApi(body) {
  const { data: { session } } = await sb.auth.getSession();
  const r = await fetch(SUPABASE_URL + '/functions/v1/notify', { method: 'POST', body: JSON.stringify(body),
    headers: { 'Authorization': 'Bearer ' + session.access_token, 'apikey': SUPABASE_KEY, 'Content-Type': 'application/json' } });
  const j = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(j.error || 'HTTP ' + r.status);
  return j;
}

/* ---------------- routing ---------------- */
function route() {
  const h = location.hash;
  const mineCount = ASG.some(a => a.assignee === ME.user.id && a.status !== 'removed');
  const tabs = [['mine', 'tk_tab_mine', ASG.filter(a => a.assignee === ME.user.id && OPEN_ST.includes(a.status) && taskOf(a.task_id)?.status === 'open').length]];
  if (MGR) tabs.push(['given', 'tk_tab_given'], ['review', 'tk_tab_review', reviewQueue().length], ['archive', 'tk_tab_archive'], ['stats', 'tk_tab_stats']);
  let cur = h.slice(1).split('/')[0];
  if (/^t\d+$/.test(cur)) { renderTabs(tabs, null); return viewTask(+cur.slice(1)); }
  if (MGR && cur === 'new') { renderTabs(tabs, null); return viewForm(null, h.startsWith('#new/from/') ? +h.split('/')[2] : null); }
  if (MGR && cur === 'edit') { renderTabs(tabs, null); return viewForm(+h.split('/')[1]); }
  if (!tabs.some(x => x[0] === cur)) cur = MGR && !mineCount ? 'given' : 'mine';
  renderTabs(tabs, cur);
  ({ mine: viewMine, given: viewGiven, review: viewReview, archive: viewArchive, stats: viewStats })[cur]();
}
function renderTabs(tabs, cur) {
  $('tabs').innerHTML = tabs.map(([k, label, n]) =>
    `<a href="#${k}" class="${k === cur ? 'on' : ''}">${esc(t(label))}${n ? ` <b class="tk-count">${n}</b>` : ''}</a>`).join('');
  window.scrollTo({ top: 0 });
}

/* ---------------- small pieces ---------------- */
function relTime(ms) {
  const h = Math.round(Math.abs(ms) / 3600000);
  return h < 48 ? t('tk_hours', { n: Math.max(1, h) }) : t('tk_days', { n: Math.round(h / 24) });
}
function dueChip(tk, a) {
  if (!tk.due_at) return `<span class="tk-due">${icon('clock', 14)} ${esc(t('tk_no_due'))}</span>`;
  const ms = new Date(tk.due_at) - Date.now();
  const done = a && ['submitted', 'approved'].includes(a.status);
  const over = !done && tk.status === 'open' && ms < 0;
  const soon = !done && !over && ms < 2 * 86400000;
  const rel = done || tk.status !== 'open' ? '' : ' · ' + t(ms < 0 ? 'tk_due_ago' : 'tk_due_in', { x: relTime(ms) });
  return `<span class="tk-due ${over ? 'over' : soon ? 'soon' : ''}">${icon('calendar', 14)} ${esc(fmtDateTime(tk.due_at))}${esc(rel)}</span>`;
}
function stBadge(a, tk) {
  const st = isOverdue(tk, a) ? 'overdue' : a.status;
  return `<span class="tk-st ${st}">${esc(t('tk_st_' + st))}</span>`;
}
const catTag = (c) => `<span class="tk-tag">${esc(t('tk_cat_' + c))}</span>`;
const priTag = (p) => (p === 'normal' ? '' : `<span class="tk-pri ${p}">${esc(t('tk_pri_' + p))}</span>`);
function personRow(id, extra = '') {
  return `<div class="tk-person">${avatarHtml(NAMES[id] || { full_name: nm(id) }, 'sm')}<div><b>${esc(nm(id))}</b>${pos(id) ? `<small>${esc(pos(id))}</small>` : ''}</div>${extra}</div>`;
}
function progress(tk) {
  const as = asgOf(tk.id).filter(a => a.status !== 'declined');
  const n = (s) => as.filter(a => a.status === s).length;
  const total = as.length || 1;
  const seg = (s, cls) => n(s) ? `<i class="${cls}" style="width:${(100 * n(s) / total).toFixed(1)}%"></i>` : '';
  return `<div class="tk-bar">${seg('approved', 'ok')}${seg('submitted', 'rev')}${seg('accepted', 'wip')}${seg('returned', 'ret')}</div>
    <small class="muted">${esc(t('tk_progress', { a: n('approved'), b: as.length }))}${as.some(a => isOverdue(tk, a)) ? ` · <span class="tk-red">${esc(t('tk_st_overdue'))}: ${as.filter(a => isOverdue(tk, a)).length}</span>` : ''}</small>`;
}
function chips(list, cur, key) {
  return `<div class="filters">${list.map(([k, label, n]) =>
    `<button type="button" class="chip ${k === cur ? 'on' : ''}" data-chip="${key}:${k}">${esc(t(label))}${n != null ? ` <b>${n}</b>` : ''}</button>`).join('')}</div>`;
}
document.addEventListener('click', (e) => {
  const c = e.target.closest('[data-chip]');
  if (!c) return;
  const [k, v] = c.dataset.chip.split(':');
  state[k] = v; route();
});

/* ---------------- My tasks ---------------- */
function viewMine() {
  const mine = ASG.filter(a => a.assignee === ME.user.id && a.status !== 'removed').map(a => ({ a, tk: taskOf(a.task_id) })).filter(x => x.tk);
  const groups = {
    todo: mine.filter(x => OPEN_ST.includes(x.a.status) && x.tk.status === 'open'),
    review: mine.filter(x => x.a.status === 'submitted'),
    done: mine.filter(x => x.a.status === 'approved'),
    all: mine
  };
  const list = groups[state.mine] || groups.todo;
  list.sort((x, y) => (x.tk.due_at ? new Date(x.tk.due_at) : 9e15) - (y.tk.due_at ? new Date(y.tk.due_at) : 9e15));
  $('view').innerHTML = `<div class="tk-grid">
    <div>${chips([['todo', 'tk_f_todo', groups.todo.length], ['review', 'tk_st_submitted', groups.review.length], ['done', 'tk_f_done', groups.done.length], ['all', 'tk_f_all', groups.all.length]], state.mine, 'mine')}
      <div class="tk-list">${list.length ? list.map(({ a, tk }) => taskCard(tk, a)).join('') : emptyState('check', t(groups.all.length ? 'tk_empty_mine_tab' : 'tk_empty_mine'))}</div></div>
    <aside>${tgCard()}</aside></div>`;
  fillAvatars($('view'));
  bindTg();
}
function taskCard(tk, a) {
  return `<a class="card tk-card ${isOverdue(tk, a) ? 'over' : ''}" href="#t${tk.id}">
    <div class="tk-card-top">${stBadge(a, tk)}${priTag(tk.priority)}${catTag(tk.category)}</div>
    <h3>${esc(tk.title)}</h3>
    <div class="tk-meta">${dueChip(tk, a)}<span>${icon('user', 14)} ${esc(nm(tk.created_by))}</span>${a.report_no ? `<span class="tk-no">${esc(a.report_no)}</span>` : ''}</div>
  </a>`;
}

/* ---------------- Telegram card ---------------- */
function tgCard() {
  return `<div class="card tk-tg"><div class="card-h"><h2><span class="ic">${icon('send', 18)}</span> ${esc(t('tk_tg'))}</h2></div>
    ${TG ? `<p>${esc(t('tk_tg_on', { u: TG.username ? '@' + TG.username : 'Telegram' }))}</p><button class="btn ghost sm" id="tgOff">${esc(t('tk_tg_disconnect'))}</button>`
         : `<p class="muted">${esc(t('tk_tg_off'))}</p><button class="btn sm" id="tgOn">${icon('send', 15)} ${esc(t('tk_tg_connect'))}</button><p class="muted small" id="tgHint" hidden>${esc(t('tk_tg_wait'))}</p>`}
    ${isAdmin() ? `<button class="btn ghost sm" id="tgSetup" style="margin-top:8px">${esc(t('tk_tg_setup'))}</button>` : ''}</div>`;
}
function bindTg() {
  if ($('tgOff')) $('tgOff').onclick = () => act('telegram_unlink', {});
  if ($('tgOn')) $('tgOn').onclick = async () => {
    const w = window.open('', '_blank');
    try {
      const [{ username }, code] = await Promise.all([notifyApi({ action: 'bot' }), sb.rpc('telegram_link_code')]);
      if (!username || code.error) throw new Error(t('tk_tg_notready'));
      w.location = `https://t.me/${username}?start=${code.data}`;
      $('tgHint').hidden = false;
    } catch (e) { if (w) w.close(); toast(/not configured/.test(e.message) ? t('tk_tg_notready') : niceError(e), 'err'); }
  };
  if ($('tgSetup')) $('tgSetup').onclick = async () => {
    try { const r = await notifyApi({ action: 'setup' }); toast(r.ok ? 'Webhook OK' : (r.description || 'Error'), r.ok ? 'ok' : 'err'); }
    catch (e) { toast(niceError(e), 'err'); }
  };
}

/* ---------------- Given tasks (managers) ---------------- */
function viewGiven() {
  let list = TASKS.filter(tk => !state.onlyMine || tk.created_by === ME.user.id);
  const has = (tk, f) => asgOf(tk.id).some(f);
  const groups = {
    open: list.filter(tk => tk.status === 'open'),
    review: list.filter(tk => has(tk, a => a.status === 'submitted')),
    overdue: list.filter(tk => has(tk, a => isOverdue(tk, a))),
    closed: list.filter(tk => tk.status === 'closed'),
    cancelled: list.filter(tk => tk.status === 'cancelled'),
    all: list
  };
  list = groups[state.given] || groups.open;
  $('view').innerHTML = `${chips([['open', 'tk_f_open', groups.open.length], ['review', 'tk_tab_review', groups.review.length], ['overdue', 'tk_st_overdue', groups.overdue.length],
      ['closed', 'tk_ts_closed', groups.closed.length], ['cancelled', 'tk_ts_cancelled', groups.cancelled.length], ['all', 'tk_f_all', groups.all.length]], state.given, 'given')}
    <label class="tk-check tk-onlymine"><input type="checkbox" id="onlyMine" ${state.onlyMine ? 'checked' : ''}> ${esc(t('tk_f_mine_only'))}</label>
    <div class="tk-list">${list.length ? list.map(tk => `<a class="card tk-card" href="#t${tk.id}">
      <div class="tk-card-top"><span class="tk-st t-${tk.status}">${esc(t('tk_ts_' + tk.status))}</span>${priTag(tk.priority)}${catTag(tk.category)}</div>
      <h3>${esc(tk.title)}</h3>
      ${parentAsg(tk) && taskOf(parentAsg(tk).task_id) ? `<small class="tk-from">${icon('reply', 13)} ${esc(taskOf(parentAsg(tk).task_id).title)}</small>` : ''}
      <div class="tk-meta">${dueChip(tk)}<span>${icon('user', 14)} ${esc(nm(tk.created_by))}</span><span>${icon('users', 14)} ${asgOf(tk.id).length}</span></div>
      ${progress(tk)}</a>`).join('') : emptyState('check', t('tk_empty_given'))}</div>`;
  $('onlyMine').onchange = (e) => { state.onlyMine = e.target.checked; route(); };
}

/* ---------------- Review queue ---------------- */
function reviewQueue() {
  return ASG.filter(a => a.status === 'submitted' && canManage(taskOf(a.task_id)))
    .sort((x, y) => new Date(x.submitted_at) - new Date(y.submitted_at));
}
function viewReview() {
  const q = reviewQueue();
  $('view').innerHTML = q.length ? `<div class="tk-list">${q.map(a => reviewCard(a, taskOf(a.task_id), true)).join('')}</div>` : emptyState('check', t('tk_empty_review'));
  bindReview();
  fillAvatars($('view'));
}
function reviewCard(a, tk, withTitle) {
  return `<div class="card tk-review" data-asg="${a.id}">
    ${withTitle ? `<a class="tk-rv-title" href="#t${tk.id}"><b>${esc(tk.title)}</b></a>` : ''}
    ${withTitle ? personRow(a.assignee, `<span class="tk-when">${esc(fmtDateTime(a.submitted_at))}${tk.due_at ? ` · ${esc(t(lateDone(tk, a) ? 'tk_late' : 'tk_on_time'))}` : ''}</span>`)
      : `<small class="tk-when muted">${icon('clock', 13)} ${esc(fmtDateTime(a.submitted_at))}${tk.due_at ? ` · ${esc(t(lateDone(tk, a) ? 'tk_late' : 'tk_on_time'))}` : ''}</small>`}
    ${a.report_text ? `<div class="rich tk-rtext">${richText(a.report_text)}</div>` : ''}
    <div class="file-list">${fileChips(a.report_files)}</div>
    ${REPS[a.id] ? `<a class="btn sm" href="reports.html#r${REPS[a.id].id}">${icon('file', 15)} ${esc(t('rp_open_to_accept'))}</a></div>` : `
    <textarea class="tk-note" rows="2" placeholder="${esc(t('tk_note_opt'))}"></textarea>
    <div class="tk-acts"><button class="btn sm" data-approve="${a.id}">${icon('check', 15)} ${esc(t('tk_approve'))}</button>
      <button class="btn ghost sm" data-return="${a.id}">${icon('reply', 15)} ${esc(t('tk_return'))}</button></div></div>`}`;
}
function bindReview() {
  $('view').querySelectorAll('[data-approve]').forEach(b => b.onclick = () => {
    const note = b.closest('[data-asg]').querySelector('.tk-note').value;
    b.disabled = true;
    act('task_review', { p_assignment: +b.dataset.approve, p_approve: true, p_note: note }, (no) => t('tk_approved_ok', { no }));
  });
  $('view').querySelectorAll('[data-return]').forEach(b => b.onclick = () => {
    const box = b.closest('[data-asg]').querySelector('.tk-note');
    if (!box.value.trim()) { box.placeholder = t('tk_return_why'); box.focus(); box.classList.add('need'); return; }
    b.disabled = true;
    act('task_review', { p_assignment: +b.dataset.return, p_approve: false, p_note: box.value });
  });
}

/* ---------------- Archive of accepted reports ---------------- */
function archiveRows() {
  const f = state.arch, q = f.q.trim().toLowerCase();
  return ASG.filter(a => a.status === 'approved').map(a => ({ a, tk: taskOf(a.task_id) })).filter(({ a, tk }) => tk
    && (!f.cat || tk.category === f.cat) && (!f.year || tk.year_id === f.year) && (!f.who || a.assignee === f.who)
    && (!q || [tk.title, nm(a.assignee), a.report_no].join(' ').toLowerCase().includes(q)))
    .sort((x, y) => new Date(y.a.reviewed_at) - new Date(x.a.reviewed_at));
}
// Administrators: the record of deleted documents (who, when, why)
async function deletedList() {
  const { data } = await sb.from('deleted_documents').select('*').order('deleted_at', { ascending: false }).limit(50);
  const box = $('aDeleted');
  if (!box || !data || !data.length) { if (box) box.innerHTML = ''; return; }
  box.innerHTML = `<details class="card tk-deleted"><summary>${icon('trash', 16)} ${esc(t('dd_list'))} <b class="tk-count">${data.length}</b></summary>
    <div class="tk-table-wrap"><table class="tk-table"><thead><tr><th>${esc(t('tk_report_no'))}</th><th>${esc(t('tk_f_title'))}</th><th>${esc(t('dd_reason'))}</th><th>${esc(t('dd_by'))}</th></tr></thead><tbody>
    ${data.map(x => `<tr><td class="tk-no">${esc(x.report_no)}</td><td>${esc(x.title || '—')}</td><td>${esc(x.reason)}</td><td>${esc(nm(x.deleted_by))}<br><small class="muted">${esc(fmtDateTime(x.deleted_at))}</small></td></tr>`).join('')}
    </tbody></table></div></details>`;
}
function viewArchive() {
  const years = [...new Set(TASKS.map(x => x.year_id).filter(Boolean))].sort().reverse();
  const who = [...new Set(ASG.filter(a => a.status === 'approved').map(a => a.assignee))].sort((x, y) => nm(x).localeCompare(nm(y)));
  const f = state.arch;
  $('view').innerHTML = `<div class="card tk-arch-f">
      <input id="aQ" type="search" placeholder="${esc(t('tk_search_arch'))}" value="${esc(f.q)}">
      <select id="aCat"><option value="">${esc(t('tk_cat'))}: ${esc(t('tk_any'))}</option>${CATS.map(c => `<option value="${c}" ${f.cat === c ? 'selected' : ''}>${esc(t('tk_cat_' + c))}</option>`).join('')}</select>
      <select id="aYear"><option value="">${esc(t('tk_year'))}: ${esc(t('tk_any'))}</option>${years.map(y => `<option ${f.year === y ? 'selected' : ''}>${esc(y)}</option>`).join('')}</select>
      <select id="aWho"><option value="">${esc(t('tk_staff'))}: ${esc(t('tk_any'))}</option>${who.map(w => `<option value="${w}" ${f.who === w ? 'selected' : ''}>${esc(nm(w))}</option>`).join('')}</select>
      <button class="btn ghost sm" id="aCsv">${icon('download', 15)} ${esc(t('tk_export'))}</button></div>
    <div id="aList"></div><div id="aDeleted"></div>`;
  const draw = () => {
    const rows = archiveRows();
    $('aList').innerHTML = rows.length ? `<div class="card tk-table-wrap"><table class="tk-table"><thead><tr>
      <th>${esc(t('tk_report_no'))}</th><th>${esc(t('tk_f_title'))}</th><th>${esc(t('tk_staff'))}</th><th>${esc(t('tk_accepted_on'))}</th><th></th></tr></thead><tbody>
      ${rows.map(({ a, tk }) => `<tr><td class="tk-no">${esc(a.report_no)}</td><td><a href="#t${tk.id}">${esc(tk.title)}</a><br><small class="muted">${esc(t('tk_cat_' + tk.category))}</small></td>
        <td>${esc(nm(a.assignee))}</td><td>${esc(fmtDate(a.reviewed_at))}</td>
        <td class="tk-row-acts">${(a.report_files || []).map(fl => `<button class="iconbtn sm" data-open="${esc(fl.path)}" title="${esc(fl.name)}">${icon('file', 16)}</button>`).join('')}
          <button class="iconbtn sm" data-slip="${a.id}" title="${esc(t('tk_slip'))}">${icon('award', 16)}</button>
          ${isAdmin() ? `<button class="iconbtn sm danger-ic" data-deldoc="${esc(a.report_no)}" data-title="${esc(tk.title)}" title="${esc(t('dd_title'))}" aria-label="${esc(t('dd_title'))}">${icon('trash', 16)}</button>` : ''}</td></tr>`).join('')}
      </tbody></table></div>` : emptyState('book', t('tk_empty_archive'));
    $('aList').querySelectorAll('[data-slip]').forEach(b => b.onclick = () => printSlip(+b.dataset.slip));
    $('aList').querySelectorAll('[data-deldoc]').forEach(b => b.onclick = async () => { if (await askDeleteDocument(b.dataset.deldoc, b.dataset.title)) { await load(); viewArchive(); } });
    if (isAdmin()) deletedList();
  };
  $('aQ').oninput = (e) => { f.q = e.target.value; draw(); };
  $('aCat').onchange = (e) => { f.cat = e.target.value; draw(); };
  $('aYear').onchange = (e) => { f.year = e.target.value; draw(); };
  $('aWho').onchange = (e) => { f.who = e.target.value; draw(); };
  $('aCsv').onclick = () => {
    const head = [t('tk_report_no'), t('tk_f_title'), t('tk_cat'), t('tk_staff'), t('tk_given_by'), t('tk_given_on'), t('tk_f_due'), t('tk_submitted_on'), t('tk_accepted_on'), t('tk_reviewer'), t('tk_files')];
    const rows = archiveRows().map(({ a, tk }) => [a.report_no, tk.title, t('tk_cat_' + tk.category), nm(a.assignee), nm(tk.created_by),
      fmtDate(tk.created_at), tk.due_at ? fmtDateTime(tk.due_at) : '', fmtDateTime(a.submitted_at), fmtDateTime(a.reviewed_at), nm(a.reviewed_by),
      (a.report_files || []).map(x => x.name).join('; ')]);
    const csv = '﻿' + [head, ...rows].map(r => r.map(c => '"' + String(c ?? '').replace(/"/g, '""') + '"').join(';')).join('\r\n');
    const link = document.createElement('a');
    link.href = URL.createObjectURL(new Blob([csv], { type: 'text/csv;charset=utf-8' }));
    link.download = `esabatlar-${new Date().toISOString().slice(0, 10)}.csv`;
    link.click();
  };
  draw();
}

/* ---------------- Statistics + monthly report (Excel / PDF) ---------------- */
const monthKey = (d) => { const x = new Date(d); return x.getFullYear() + '-' + String(x.getMonth() + 1).padStart(2, '0'); };
const RU_NOM = ['январь', 'февраль', 'март', 'апрель', 'май', 'июнь', 'июль', 'август', 'сентябрь', 'октябрь', 'ноябрь', 'декабрь'];
const monthName = (k) => { const [y, m] = k.split('-'); return `${(LANG === 'ru' ? RU_NOM : MONTHS[LANG])[+m - 1]} ${y}`.replace(/^./, c => c.toUpperCase()); };
const taskDate = (tk) => tk.due_at || tk.created_at;   // a task counts in the month of its deadline
function periodLabel(per) { return per === 'year' ? t('tk_whole_year') + (curYear() ? ' ' + curYear() : '') : monthName(per); }
function curYear() { return TASKS.find(x => x.status === 'open')?.year_id || TASKS[0]?.year_id || ''; }
function periodRows(per) {
  return ASG.filter(a => a.status !== 'removed').map(a => ({ a, tk: taskOf(a.task_id) }))
    .filter(({ tk }) => tk && tk.status !== 'cancelled' && (per === 'year' ? (!curYear() || tk.year_id === curYear()) : monthKey(taskDate(tk)) === per));
}
function personStats(rows) {
  const per = {};
  rows.forEach(({ a, tk }) => {
    const p = per[a.assignee] = per[a.assignee] || { given: 0, done: 0, ontime: 0, late: 0, returned: 0, review: 0, over: 0, active: 0, declined: 0, days: [] };
    if (a.status === 'declined') { p.declined++; return; }
    p.given++;
    p.returned += RETURNS[a.id] || 0;
    if (a.status === 'approved') { p.done++; lateDone(tk, a) ? p.late++ : p.ontime++; }
    else if (a.status === 'submitted') p.review++;
    if (isOverdue(tk, a)) p.over++; else if (OPEN_ST.includes(a.status)) p.active++;
    if (a.submitted_at) p.days.push((new Date(a.submitted_at) - new Date(tk.created_at)) / 864e5);
  });
  return Object.entries(per).map(([id, p]) => ({ id, ...p,
    avg: p.days.length ? Math.round(10 * p.days.reduce((s, d) => s + d, 0) / p.days.length) / 10 : null,
    score: p.given ? Math.round(100 * p.ontime / p.given) : 0 }))
    .sort((x, y) => y.score - x.score || y.given - x.given || nm(x.id).localeCompare(nm(y.id)));
}
function periodKpis(rows) {
  const live = rows.filter(r => r.a.status !== 'declined');
  const done = live.filter(r => r.a.status === 'approved');
  return { tasks: new Set(live.map(r => r.tk.id)).size, given: live.length, done: done.length,
    ontime: done.length ? Math.round(100 * done.filter(r => !lateDone(r.tk, r.a)).length / done.length) : null,
    over: live.filter(r => isOverdue(r.tk, r.a)).length };
}
function viewStats() {
  const now = monthKey(new Date());
  const months = [...new Set([now, ...TASKS.map(tk => monthKey(taskDate(tk)))])].sort().reverse().slice(0, 18);
  if (!state.per) state.per = now;
  const rows = periodRows(state.per), stats = personStats(rows), k = periodKpis(rows);
  const kpi = (n, label, cls = '') => `<div class="card tk-kpi ${cls}"><b>${n ?? '—'}</b><span>${esc(t(label))}</span></div>`;
  $('view').innerHTML = `<div class="card tk-rep-bar">
      <label for="perSel">${esc(t('tk_period'))}</label>
      <select id="perSel">${months.map(m => `<option value="${m}" ${state.per === m ? 'selected' : ''}>${esc(monthName(m))}</option>`).join('')}
        <option value="year" ${state.per === 'year' ? 'selected' : ''}>${esc(periodLabel('year'))}</option></select>
      <span class="tk-rep-btns"><button class="btn sm" id="repXlsx">${icon('download', 15)} ${esc(t('tk_xlsx'))}</button>
      <button class="btn ghost sm" id="repPdf">${icon('file', 15)} ${esc(t('tk_print'))}</button></span>
      <p class="muted small">${esc(t('tk_rep_hint'))}</p></div>
    <div class="tk-kpis">
      ${kpi(k.given, 'tk_k_given')}${kpi(k.done, 'tk_k_accepted', 'ok')}
      ${kpi(k.ontime == null ? null : k.ontime + '%', 'tk_k_ontime', 'rev')}${kpi(k.over, 'tk_k_overdue', 'over')}</div>
    ${stats.length ? `<div class="card tk-table-wrap"><table class="tk-table tk-stats"><thead><tr><th>${esc(t('tk_s_staff'))}</th>
      <th>${esc(t('tk_s_given'))}</th><th>${esc(t('tk_s_done'))}</th><th>${esc(t('tk_s_ontime'))}</th><th>${esc(t('tk_s_late'))}</th>
      <th>${esc(t('tk_s_returned'))}</th><th>${esc(t('tk_s_review'))}</th><th>${esc(t('tk_s_overdue'))}</th><th>${esc(t('tk_s_avg'))}</th><th>${esc(t('tk_s_score'))}</th></tr></thead><tbody>
      ${stats.map(p => `<tr><td>${esc(nm(p.id))}${pos(p.id) ? `<br><small class="muted">${esc(pos(p.id))}</small>` : ''}${p.declined ? `<br><small class="muted">${esc(t('tk_st_declined'))}: ${p.declined}</small>` : ''}</td>
        <td>${p.given}</td><td>${p.done}</td><td>${p.ontime}</td><td class="${p.late ? 'tk-amber' : ''}">${p.late}</td><td>${p.returned}</td>
        <td>${p.review}</td><td class="${p.over ? 'tk-red' : ''}">${p.over}</td><td>${p.avg ?? '—'}</td>
        <td><div class="tk-score"><i class="${p.score >= 80 ? 'ok' : p.score >= 50 ? 'mid' : 'low'}" style="width:${p.score}%"></i></div><b>${p.score}%</b></td></tr>`).join('')}
    </tbody></table></div>` : emptyState('chart', t('tk_rep_none'))}`;
  $('perSel').onchange = (e) => { state.per = e.target.value; viewStats(); };
  $('repXlsx').onclick = () => exportXlsx(state.per);
  $('repPdf').onclick = () => printReport(state.per);
}
const statusText = (tk, a) => t('tk_st_' + (isOverdue(tk, a) ? 'overdue' : a.status));
function exportXlsx(per) {
  const rows = periodRows(per), stats = personStats(rows), k = periodKpis(rows), label = periodLabel(per);
  const sum = [[t('tk_s_staff'), t('tk_pos'), t('tk_s_given'), t('tk_s_done'), t('tk_s_ontime'), t('tk_s_late'), t('tk_s_returned'),
    t('tk_s_review'), t('tk_s_active'), t('tk_s_overdue'), t('tk_st_declined'), t('tk_s_avg'), t('tk_s_score') + ', %'],
    ...stats.map(p => [nm(p.id), pos(p.id), p.given, p.done, p.ontime, p.late, p.returned, p.review, p.active, p.over, p.declined, p.avg ?? '', p.score]),
    [], [t('tk_k_given'), '', k.given], [t('tk_k_accepted'), '', k.done], [t('tk_k_ontime') + ', %', '', k.ontime ?? ''], [t('tk_k_overdue'), '', k.over]];
  const list = [[t('tk_f_title'), t('tk_cat'), t('tk_pri'), t('tk_given_by'), t('tk_staff'), t('tk_given_on'), t('tk_f_due'), t('tk_st_col'),
    t('tk_submitted_on'), t('tk_accepted_on'), t('tk_s_ontime'), t('tk_s_returned'), t('tk_report_no')],
    ...rows.sort((x, y) => new Date(taskDate(x.tk)) - new Date(taskDate(y.tk))).map(({ a, tk }) => [tk.title, t('tk_cat_' + tk.category), t('tk_pri_' + tk.priority),
      nm(tk.created_by), nm(a.assignee), fmtDate(tk.created_at), tk.due_at ? fmtDateTime(tk.due_at) : '', statusText(tk, a),
      a.submitted_at ? fmtDateTime(a.submitted_at) : '', a.reviewed_at && a.status === 'approved' ? fmtDateTime(a.reviewed_at) : '',
      a.status === 'approved' ? t(lateDone(tk, a) ? 'tk_late' : 'tk_on_time') : '', RETURNS[a.id] || 0, a.report_no || ''])];
  const title = `${t('tk_rep_title')} — ${label}`;
  downloadXlsx(`${t('tk_rep_file')}-${per}.xlsx`, [
    { name: t('tk_sheet_sum'), title, rows: sum, widths: [32, 30, 10, 11, 11, 10, 12, 12, 12, 12, 11, 14, 11] },
    { name: t('tk_sheet_tasks'), title, rows: list, widths: [44, 13, 11, 26, 26, 14, 17, 15, 17, 17, 12, 11, 17] }]);
}
function printReport(per) {
  const rows = periodRows(per), stats = personStats(rows), k = periodKpis(rows);
  const over = rows.filter(r => isOverdue(r.tk, r.a)).sort((x, y) => new Date(x.tk.due_at) - new Date(y.tk.due_at));
  $('printArea').innerHTML = `<div class="slip rep">
    <div class="slip-head"><img src="/logo-80.png" alt=""><div><b>${esc(t('school'))}</b><span>${esc(t('tk_rep_title'))}</span></div></div>
    <h2 class="rep-per">${esc(periodLabel(per))}</h2>
    <p class="rep-made">${esc(t('tk_rep_made', { d: fmtDateTime(new Date()) }))}</p>
    <div class="rep-kpis"><div><b>${k.given}</b>${esc(t('tk_k_given'))}</div><div><b>${k.done}</b>${esc(t('tk_k_accepted'))}</div>
      <div><b>${k.ontime == null ? '—' : k.ontime + '%'}</b>${esc(t('tk_k_ontime'))}</div><div><b>${k.over}</b>${esc(t('tk_k_overdue'))}</div></div>
    <table class="rep-t"><thead><tr><th>№</th><th>${esc(t('tk_s_staff'))}</th><th>${esc(t('tk_s_given'))}</th><th>${esc(t('tk_s_done'))}</th>
      <th>${esc(t('tk_s_ontime'))}</th><th>${esc(t('tk_s_late'))}</th><th>${esc(t('tk_s_returned'))}</th><th>${esc(t('tk_s_overdue'))}</th><th>${esc(t('tk_s_score'))}</th></tr></thead>
      <tbody>${stats.map((p, i) => `<tr><td>${i + 1}</td><td>${esc(nm(p.id))}${pos(p.id) ? `<br><small>${esc(pos(p.id))}</small>` : ''}</td><td>${p.given}</td><td>${p.done}</td>
        <td>${p.ontime}</td><td>${p.late}</td><td>${p.returned}</td><td>${p.over}</td><td><b>${p.score}%</b></td></tr>`).join('') || `<tr><td colspan="9">${esc(t('tk_rep_none'))}</td></tr>`}</tbody></table>
    ${over.length ? `<h3>${esc(t('tk_rep_overdue_list'))}</h3><table class="rep-t"><tbody>${over.map(({ a, tk }) =>
      `<tr><td>${esc(nm(a.assignee))}</td><td>${esc(tk.title)}</td><td>${esc(fmtDateTime(tk.due_at))}</td><td>${esc(statusText(tk, a))}</td></tr>`).join('')}</tbody></table>` : ''}
    <p class="rep-note">${esc(t('tk_rep_note'))}</p>
    <div class="rep-sign"><span>${esc(t('tk_rep_sign'))}</span><i></i><span>${esc(nm(ME.user.id))}</span></div>
  </div>`;
  document.body.classList.add('print-slip');
  setTimeout(() => { window.print(); }, 50);
}

/* ---------------- Task view ---------------- */
async function viewTask(id) {
  const tk = taskOf(id);
  if (!tk) { $('view').innerHTML = emptyState('shield', t('something_wrong')); return; }
  const mine = myAsg(id), manage = canManage(tk);
  const people = asgOf(id);
  $('view').innerHTML = `<a class="back" href="#${mine && !manage ? 'mine' : 'given'}">${icon('arrowLeft', 16)} ${esc(t('tk_back'))}</a>
  <div class="tk-detail">
    <div class="tk-main">
      <div class="card">
        <div class="tk-card-top"><span class="tk-st t-${tk.status}">${esc(t('tk_ts_' + tk.status))}</span>${priTag(tk.priority)}${catTag(tk.category)}</div>
        <h2 class="tk-h">${esc(tk.title)}</h2>
        ${parentAsg(tk) && taskOf(parentAsg(tk).task_id) ? `<a class="tk-from" href="#t${parentAsg(tk).task_id}">${icon('reply', 14)} ${esc(t('tk_passed_from', { x: taskOf(parentAsg(tk).task_id).title, by: nm(taskOf(parentAsg(tk).task_id).created_by) }))}</a>` : ''}
        <div class="tk-meta">${dueChip(tk, mine)}<span>${icon('user', 14)} ${esc(t('tk_given_by'))}: ${esc(nm(tk.created_by))}</span><span>${icon('calendar', 14)} ${esc(fmtDate(tk.created_at))}</span></div>
        ${tk.description ? `<div class="rich">${richText(tk.description)}</div>` : ''}
        ${tk.files?.length ? `<h3 class="tk-sub">${esc(t('tk_files'))}</h3><div class="file-list">${fileChips(tk.files)}</div>` : ''}
        ${manage && tk.status === 'open' ? `<div class="tk-acts"><a class="btn ghost sm" href="#edit/${tk.id}">${icon('edit', 15)} ${esc(t('tk_edit'))}</a>
           <button class="btn ghost sm" id="closeTask">${esc(t('tk_close_task'))}</button>
           <button class="btn danger sm" id="cancelTask">${esc(t('tk_cancel_task'))}</button></div>` : ''}
        ${manage && tk.status !== 'open' ? `<div class="tk-acts"><button class="btn ghost sm" id="reopenTask">${esc(t('tk_reopen'))}</button></div>` : ''}
      </div>
      ${mine ? myPanel(tk, mine) : ''}
      ${(MGR || manage) ? `<div class="card"><div class="card-h"><h2><span class="ic">${icon('users', 18)}</span> ${esc(t('tk_people'))}</h2></div>
        ${progress(tk)}
        <div class="tk-people">${people.map(a => peopleRow(tk, a, manage)).join('')}</div>
        ${manage && tk.status === 'open' ? `<details class="tk-add"><summary>${icon('plus', 15)} ${esc(t('tk_add_people'))}</summary><div id="addPicker"></div>
          <button class="btn sm" id="addBtn">${esc(t('tk_add_people'))}</button></details>` : ''}</div>` : ''}
    </div>
    <aside class="card tk-hist"><div class="card-h"><h2><span class="ic">${icon('clock', 18)}</span> ${esc(t('tk_history'))}</h2></div><div id="hist"><div class="skel" style="height:60px"></div></div></aside>
  </div>`;
  fillAvatars($('view'));
  bindTask(tk, mine);
  const { data: ev } = await sb.from('staff_task_events').select('*').eq('task_id', id).order('at');
  const need = [...new Set((ev || []).map(e => e.actor).filter(x => x && !NAMES[x]))];
  if (need.length) { const { data } = await sb.rpc('task_names', { ids: need }); (data || []).forEach(p => { NAMES[p.id] = p; }); }
  const target = (e) => { const a = ASG.find(x => x.id === e.assignment_id); return a && a.assignee !== e.actor ? ' → ' + nm(a.assignee) : ''; };
  if ($('hist')) $('hist').innerHTML = (ev || []).map(e => `<div class="tk-ev"><span class="dot ${e.kind}"></span><div>
      <b>${esc(nm(e.actor))}</b> ${esc(e.kind === 'delegated' ? t('tk_ev_delegated', { n: e.note }) : t('tk_ev_' + e.kind))}${e.kind === 'delegated' ? '' : esc(target(e))}${e.note && e.kind !== 'delegated' ? `<q>${esc(e.note)}</q>` : ''}<small>${esc(fmtDateTime(e.at))}</small></div></div>`).join('') || '—';
}

function peopleRow(tk, a, manage) {
  const extra = `${stBadge(a, tk)}${manage && a.status !== 'approved' && tk.status === 'open' ? `<button class="iconbtn sm" data-rm="${a.id}" title="${esc(t('tk_remove'))}">${icon('x', 15)}</button>` : ''}`;
  let body = '';
  if (a.status === 'declined' && a.decline_reason) body = `<q class="tk-q">${esc(a.decline_reason)}</q>`;
  if (a.status === 'submitted' && manage) body = reviewCard(a, tk, false).replace(/^<div class="card tk-review"/, '<div class="tk-review inner"');
  else if (['submitted', 'approved', 'returned'].includes(a.status) && a.report_files?.length) body = `<div class="file-list">${fileChips(a.report_files)}</div>`;
  if (a.status === 'approved') body += `<div class="tk-approved"><span class="tk-no">${esc(a.report_no)}</span> · ${esc(fmtDate(a.reviewed_at))}
     <button class="btn ghost sm" data-slip="${a.id}">${icon('award', 15)} ${esc(t('tk_slip'))}</button></div>`;
  if (a.status === 'returned' && a.review_note) body += `<q class="tk-q">${esc(a.review_note)}</q>`;
  if (REPS[a.id] && a.status !== 'submitted') body += `<a class="tk-from" href="reports.html#r${REPS[a.id].id}">${icon('file', 14)} ${esc(t('rp_written'))}</a>`;
  body += subTasksHtml(a);
  return `<div class="tk-prow">${personRow(a.assignee, extra)}${body}</div>`;
}

// a task given to oneself needs no report and no acceptance: one line and "Done" (task_submit + task_review in one go)
const isOwn = (tk, a) => tk.created_by === ME.user.id && a.assignee === ME.user.id && !tk.requires_file && !childTasks(a.id).length;
async function ownDone(a) {
  const x = $('ownText').value.trim(); if (!x) { $('ownText').focus(); return toast(t('tkm_done_e'), 'err'); }
  $('ownDone').disabled = true;
  const s = OPEN_ST.includes(a.status) ? await sb.rpc('task_submit', { p_assignment: a.id, p_text: x, p_files: [] }) : {};
  const r = s.error ? s : await sb.rpc('task_review', { p_assignment: a.id, p_approve: true, p_note: null });
  if (r.error) toast(niceError(r.error), 'err'); else toast(t('tkm_done_ok'));
  await load(); route();
}
function myPanel(tk, a) {
  const open = tk.status === 'open';
  if (open && isOwn(tk, a) && [...OPEN_ST, 'submitted'].includes(a.status)) return `<div class="card tk-my"><div class="tkm-own"><b>${esc(t('tkm_done_h'))}</b><label for="ownText">${esc(t('tkm_done_l'))}</label><textarea id="ownText" rows="2" maxlength="2000" placeholder="${esc(t('tkm_done_ph'))}">${esc(a.report_text || '')}</textarea>
    <button class="btn" id="ownDone">${icon('check', 16)} ${esc(t('tkm_done'))}</button></div></div>`;
  let inner = '';
  if (a.status === 'assigned' && open) inner = `<p class="muted">${esc(t('tk_st_assigned'))}</p>
    <div class="tk-acts"><button class="btn" id="acceptBtn">${icon('check', 16)} ${esc(t('tk_accept'))}</button>
    <button class="btn ghost" id="declineBtn">${esc(t('tk_decline'))}</button></div>
    <div id="declineBox" hidden><textarea id="declineWhy" rows="2" placeholder="${esc(t('tk_decline_why'))}"></textarea>
    <button class="btn danger sm" id="declineGo">${esc(t('tk_decline'))}</button></div>`;
  else if (a.status === 'declined') inner = `<q class="tk-q">${esc(a.decline_reason || '')}</q>${open ? `<div class="tk-acts"><button class="btn" id="acceptBtn">${icon('check', 16)} ${esc(t('tk_accept'))}</button></div>` : ''}`;
  else if (['accepted', 'returned'].includes(a.status) && open) inner = `
    ${a.status === 'returned' ? `<div class="tk-returned"><b>${esc(t('tk_review_note'))}:</b> ${esc(a.review_note || '')}</div>` : ''}
    <label for="rText">${esc(t('tk_report_text'))}</label><textarea id="rText" rows="4">${esc(a.report_text || '')}</textarea>
    <label>${esc(t('tk_report_files'))}${tk.requires_file ? ' *' : ''}</label>
    <div class="file-list" id="rFiles"></div>
    <label class="btn ghost sm tk-pick">${icon('upload', 15)} ${esc(t('tk_choose_files'))}<input type="file" id="rPick" multiple hidden></label>
    ${subFiles(a).length ? `<button type="button" class="btn ghost sm tk-pick" id="addSub">${icon('plus', 15)} ${esc(t('tk_add_sub_files', { n: subFiles(a).length }))}</button>` : ''}
    <div class="tk-acts"><button class="btn" id="submitBtn">${icon('send', 16)} ${esc(t('tk_submit'))}</button><span class="muted" id="upMsg"></span></div>`;
  else if (a.status === 'submitted') inner = `<p>${esc(t('tk_st_submitted'))} · ${esc(fmtDateTime(a.submitted_at))}</p><div class="file-list">${fileChips(a.report_files)}</div>`;
  else if (a.status === 'approved') inner = `<div class="tk-approved big">${icon('check', 20)} <div><b>${esc(t('tk_st_approved'))}</b> · <span class="tk-no">${esc(a.report_no)}</span><br>
    <small>${esc(nm(a.reviewed_by))} · ${esc(fmtDateTime(a.reviewed_at))}</small>${a.review_note ? `<q class="tk-q">${esc(a.review_note)}</q>` : ''}</div></div>
    <div class="file-list">${fileChips(a.report_files)}</div><button class="btn ghost sm" data-slip="${a.id}">${icon('award', 15)} ${esc(t('tk_slip'))}</button>`;
  const canPass = MGR && open && ['assigned', 'accepted', 'returned'].includes(a.status);
  const pass = canPass ? `<div class="tk-pass"><div><b>${esc(t('tk_pass_on'))}</b><small class="muted">${esc(t('tk_pass_hint'))}</small></div>
      <a class="btn ghost sm" href="#new/from/${a.id}">${icon('users', 15)} ${esc(t('tk_pass_on'))}</a></div>` : '';
  const wr = REPS[a.id];
  const write = wr ? `<div class="tk-pass"><div><b>${icon('file', 15)} ${esc(t('rp_written'))}</b><small class="muted">${esc(t('rp_st_' + wr.status))}</small></div>
      <a class="btn ghost sm" href="reports.html#${['draft', 'returned'].includes(wr.status) ? 'edit/' + wr.id : 'r' + wr.id}">${icon(['draft', 'returned'].includes(wr.status) ? 'edit' : 'file', 15)} ${esc(t(['draft', 'returned'].includes(wr.status) ? 'rp_edit' : 'tk_open'))}</a></div>`
    : open && ['assigned', 'accepted', 'returned'].includes(a.status) ? `<div class="tk-pass"><div><b>${esc(t('rp_write_here'))}</b><small class="muted">${esc(t('rp_write_hint'))}</small></div>
      <a class="btn sm" href="reports.html#new/task/${a.id}">${icon('edit', 15)} ${esc(t('rp_write_here'))}</a></div>` : '';
  return `<div class="card tk-my"><div class="card-h"><h2><span class="ic">${icon('file', 18)}</span> ${esc(t('tk_report'))}</h2>${stBadge(a, tk)}</div>${pass}${write}${subTasksHtml(a)}${inner}</div>`;
}
// Tasks a deputy passed on from one assignment, with progress
function subTasksHtml(a) {
  const kids = childTasks(a.id);
  if (!kids.length) return '';
  return `<div class="tk-subs"><h3 class="tk-sub">${icon('users', 15)} ${esc(t('tk_sub_tasks'))}</h3>${kids.map(k => {
    const as = asgOf(k.id).filter(x => x.status !== 'declined');
    const done = as.filter(x => x.status === 'approved').length;
    return `<a class="tk-subrow" href="#t${k.id}"><span><b>${esc(k.title)}</b><small class="muted">${esc(t('tk_passed_to', { n: as.length }))} · ${esc(nm(k.created_by))}</small></span>
      <span class="tk-mini"><i style="width:${as.length ? Math.round(100 * done / as.length) : 0}%"></i></span><small>${done}/${as.length}</small></a>`;
  }).join('')}</div>`;
}
// Files of accepted reports from the tasks passed on (they can go into the combined report)
function subFiles(a) {
  return childTasks(a.id).flatMap(k => asgOf(k.id).filter(x => x.status === 'approved')
    .flatMap(x => (x.report_files || []).map(f => ({ ...f, from: x.assignee }))));
}

function bindTask(tk, mine) {
  const v = $('view');
  bindReview();
  v.querySelectorAll('[data-slip]').forEach(b => b.onclick = () => printSlip(+b.dataset.slip));
  v.querySelectorAll('[data-rm]').forEach(b => b.onclick = () => act('task_remove_person', { p_assignment: +b.dataset.rm }));
  if ($('closeTask')) $('closeTask').onclick = () => act('task_set_status', { p_task: tk.id, p_status: 'closed' });
  if ($('reopenTask')) $('reopenTask').onclick = () => act('task_set_status', { p_task: tk.id, p_status: 'open' });
  if ($('cancelTask')) $('cancelTask').onclick = async () => { if ((await ask(t('tk_confirm_cancel'), { key: 'tk_confirm_cancel' }))) act('task_set_status', { p_task: tk.id, p_status: 'cancelled' }); };
  if ($('addPicker')) {
    const already = new Set(asgOf(tk.id).filter(a => a.status !== 'declined').map(a => a.assignee));
    const pick = new Set();
    mountPicker($('addPicker'), pick, already);
    $('addBtn').onclick = () => pick.size ? act('task_add_people', { p_task: tk.id, p_people: [...pick] }) : toast(t('tk_need_people'), 'err');
  }
  if (!mine) return;
  if ($('ownDone')) $('ownDone').onclick = () => ownDone(mine);
  if ($('acceptBtn')) $('acceptBtn').onclick = () => act('task_accept', { p_assignment: mine.id });
  if ($('declineBtn')) $('declineBtn').onclick = () => { $('declineBox').hidden = false; $('declineWhy').focus(); };
  if ($('declineGo')) $('declineGo').onclick = () => act('task_decline', { p_assignment: mine.id, p_reason: $('declineWhy').value });
  if ($('rPick')) {
    // files already handed in (when a report was returned) stay unless removed
    const files = (mine.report_files || []).map(f => ({ ...f }));
    const draw = () => {
      $('rFiles').innerHTML = fileChips(files.map(f => f.file ? { ...f, path: '' } : f), true);
      $('rFiles').querySelectorAll('[data-rm]').forEach(b => b.onclick = (e) => { e.stopPropagation(); files.splice(+b.dataset.rm, 1); draw(); });
    };
    draw();
    if ($('addSub')) $('addSub').onclick = () => {
      subFiles(mine).forEach(f => { if (!files.some(x => x.path === f.path)) files.push({ path: f.path, name: `${nm(f.from)} — ${f.name}`, size: f.size, type: f.type, sha256: f.sha256 }); });
      draw(); $('addSub').hidden = true;
    };
    $('rPick').onchange = (e) => {
      for (const f of e.target.files) {
        if (f.size > MAX_REPORT) { toast(t('file_too_big', { x: f.name }), 'err'); continue; }
        files.push({ name: f.name, size: f.size, type: f.type, file: f });
      }
      e.target.value = ''; draw();
    };
    const rDraft = keepDraft('task-report-' + mine.id, ['rText']);
    $('submitBtn').onclick = async () => {
      if (tk.requires_file && !files.length) return toast(t('tk_need_file'), 'err');
      $('submitBtn').disabled = true;
      try {
        const out = [];
        const todo = files.filter(f => f.file);
        let i = 0;
        for (const f of files) {
          if (!f.file) { out.push(f); continue; }
          $('upMsg').textContent = t('tk_uploading', { i: ++i, n: todo.length });
          const sha256 = await fileHash(f.file);   // fingerprint of the exact bytes (shown on the public check page)
          const up = await r2Upload(f.file, { purpose: 'task-report', name: f.name });
          out.push({ path: 'r2:' + up.id, name: f.name, size: f.size, type: f.type, sha256 });
        }
        $('upMsg').textContent = '';
        if (await act('task_submit', { p_assignment: mine.id, p_text: $('rText').value, p_files: out }, t('tk_submitted_ok'))) rDraft.clear();
      } catch (e) { toast(niceError(e), 'err'); }
      if ($('submitBtn')) $('submitBtn').disabled = false;
    };
  }
}
async function fileHash(file) {
  const h = await crypto.subtle.digest('SHA-256', await file.arrayBuffer());
  return [...new Uint8Array(h)].map(x => x.toString(16).padStart(2, '0')).join('');
}

/* ---------------- People picker ---------------- */
function mountPicker(root, chosen, exclude = new Set()) {
  const list = PEOPLE.filter(p => !exclude.has(p.id));
  root.innerHTML = `<div class="tk-picker">
    <div class="tk-pk-top"><input type="search" class="tk-pk-q" placeholder="${esc(t('tk_f_search'))}">
      <button type="button" class="chip" data-g="teacher">${esc(t('tk_f_all_t'))}</button>
      <button type="button" class="chip" data-g="leader">${esc(t('tk_f_all_l'))}</button>
      <button type="button" class="chip" data-g="none">${esc(t('tk_f_none'))}</button></div>
    <div class="tk-pk-n muted"></div><div class="tk-pk-list"></div></div>`;
  const q = root.querySelector('.tk-pk-q'), box = root.querySelector('.tk-pk-list');
  const draw = () => {
    const s = norm(q.value);
    box.innerHTML = list.filter(p => !s || norm(p.full_name + ' ' + (p.job_title || '') + ' ' + (p.subject || '')).includes(s)).map(p =>
      `<label class="tk-pk-item ${chosen.has(p.id) ? 'on' : ''}"><input type="checkbox" value="${p.id}" ${chosen.has(p.id) ? 'checked' : ''}>
        ${avatarHtml(p, 'sm')}<span><b>${esc(p.full_name)}${p.id === ME.user.id ? ` <em class="muted">(${esc(t('tk_me'))})</em>` : ''}</b><small>${esc(p.job_title || p.subject || t('role_teacher'))}</small></span></label>`).join('')
      || `<p class="muted tk-pk-empty">${esc(t(list.length ? 'tk_pk_nomatch' : 'tk_pk_empty'))}</p>`;
    root.querySelector('.tk-pk-n').textContent = t('tk_f_chosen', { n: chosen.size });
    fillAvatars(box);
  };
  q.oninput = draw;
  box.onchange = (e) => { const c = e.target; if (c.checked) chosen.add(c.value); else chosen.delete(c.value); draw(); };
  root.querySelectorAll('[data-g]').forEach(b => b.onclick = () => {
    if (b.dataset.g === 'none') chosen.clear(); else list.filter(p => p.kind === b.dataset.g).forEach(p => chosen.add(p.id));
    draw();
  });
  draw();
}
function norm(s) { return String(s || '').toLowerCase().normalize('NFKD').replace(/[̀-ͯ]/g, '').replace(/ı/g, 'i'); }

/* ---------------- New / edit form ---------------- */
function toLocalInput(d) {
  if (!d) return '';
  const x = new Date(d); x.setMinutes(x.getMinutes() - x.getTimezoneOffset());
  return x.toISOString().slice(0, 16);
}
function viewForm(id, fromAsg) {
  let tk = id ? taskOf(id) : null;
  if (id && (!tk || !canManage(tk))) { location.hash = '#given'; return; }
  // Passing on a task given to me: start from a copy of it (title, text, files, deadline)
  const from = fromAsg ? ASG.find(a => a.id === fromAsg && a.assignee === ME.user.id) : null;
  const src = from ? taskOf(from.task_id) : null;
  if (fromAsg && !src) { location.hash = '#mine'; return; }
  const chosen = new Set();
  const files = ((tk || src)?.files || []).map(f => ({ ...f }));
  const def = new Date(Date.now() + 3 * 86400000); def.setHours(17, 0, 0, 0);
  const base = tk || src;
  $('view').innerHTML = `<a class="back" href="${tk ? '#t' + tk.id : src ? '#t' + src.id : '#given'}">${icon('arrowLeft', 16)} ${esc(t('tk_back'))}</a>
  <div class="tk-form">
    <div class="card">
      <h2 class="tk-h">${esc(t(tk ? 'tk_edit' : src ? 'tk_pass_on' : 'tk_new'))}</h2>
      ${src ? `<div class="tk-from box">${icon('reply', 15)} ${esc(t('tk_passed_from', { x: src.title, by: nm(src.created_by) }))}<br><small class="muted">${esc(t('tk_pass_hint'))}</small></div>` : ''}
      <label for="fTitle">${esc(t('tk_f_title'))}</label><input id="fTitle" maxlength="200" placeholder="${esc(t('tk_f_title_ph'))}" value="${esc(base?.title || '')}">
      <label for="fDesc">${esc(t('tk_f_desc'))}</label><textarea id="fDesc" rows="6">${esc(base?.description || '')}</textarea>
      <label>${esc(t('tk_f_attach'))}</label><div class="file-list" id="fFiles"></div>
      <label class="btn ghost sm tk-pick">${icon('upload', 15)} ${esc(t('tk_choose_files'))}<input type="file" id="fPick" multiple hidden></label>
      ${tk ? '' : `<label>${esc(t('tk_f_people'))}</label><div id="fPeople"></div>`}
    </div>
    <aside class="card">
      <div class="fgrid one">
        <div><label for="fCat">${esc(t('tk_cat'))}</label><select id="fCat">${CATS.map(c => `<option value="${c}" ${(base?.category || 'report') === c ? 'selected' : ''}>${esc(t('tk_cat_' + c))}</option>`).join('')}</select></div>
        <div><label for="fPri">${esc(t('tk_pri'))}</label><select id="fPri">${PRIS.map(p => `<option value="${p}" ${(base?.priority || 'normal') === p ? 'selected' : ''}>${esc(t('tk_pri_' + p))}</option>`).join('')}</select></div>
        <div><label for="fDue">${esc(t('tk_f_due'))}</label><input id="fDue" type="datetime-local" value="${toLocalInput(tk ? tk.due_at : src?.due_at ? new Date(new Date(src.due_at) - 86400000) : def)}"></div>
        <label class="tk-check"><input type="checkbox" id="fNeed" ${base?.requires_file === false ? '' : 'checked'}> ${esc(t('tk_f_needfile'))}</label>
      </div>
      <button class="btn tk-wide" id="fSave">${icon(tk ? 'check' : 'send', 16)} ${esc(t(tk ? 'save_changes' : 'tk_give'))}</button>
      <span class="muted" id="fMsg"></span>
    </aside>
  </div>`;
  if (!tk) mountPicker($('fPeople'), chosen);
  fillAvatars($('view'));
  const draft = keepDraft('task-' + (tk ? tk.id : from ? 'from' + from.id : 'new'), ['fTitle', 'fDesc']);
  // quick deadlines: one tap instead of the date picker (17:00 that day)
  const at17 = (d) => { d.setHours(17, 0, 0, 0); return d; };
  const picks = [['tk_due_tomorrow', () => at17(new Date(Date.now() + 864e5))], ['tk_due_friday', () => { const d = new Date(); d.setDate(d.getDate() + ((5 - d.getDay() + 7) % 7 || 7)); return at17(d); }],
    ['tk_due_week', () => at17(new Date(Date.now() + 7 * 864e5))], ['tk_due_2weeks', () => at17(new Date(Date.now() + 14 * 864e5))]];
  $('fDue').insertAdjacentHTML('afterend', `<div class="tk-due-picks">${picks.map(([k], i) => `<button type="button" class="chip" data-due="${i}">${esc(t(k))}</button>`).join('')}</div>`);
  $('view').querySelectorAll('[data-due]').forEach(b => b.onclick = () => { $('fDue').value = toLocalInput(picks[+b.dataset.due][1]()); });
  const drawFiles = () => {
    $('fFiles').innerHTML = fileChips(files.map(f => f.file ? { ...f, path: '' } : f), true);
    $('fFiles').querySelectorAll('[data-rm]').forEach(b => b.onclick = (e) => { e.stopPropagation(); files.splice(+b.dataset.rm, 1); drawFiles(); });
  };
  drawFiles();
  $('fPick').onchange = (e) => { for (const f of e.target.files) files.push({ name: f.name, size: f.size, type: f.type, file: f }); e.target.value = ''; drawFiles(); };
  $('fSave').onclick = async () => {
    const title = $('fTitle').value.trim();
    if (title.length < 3) return toast(t('tk_need_title'), 'err');
    if (!tk && !chosen.size) return toast(t('tk_need_people'), 'err');
    $('fSave').disabled = true;
    try {
      const out = []; let i = 0; const n = files.filter(f => f.file).length;
      for (const f of files) {
        if (!f.file) { out.push(f); continue; }
        $('fMsg').textContent = t('tk_uploading', { i: ++i, n });
        const up = await r2Upload(f.file, { purpose: 'task', name: f.name });
        out.push({ path: 'r2:' + up.id, name: f.name, size: f.size, type: f.type });
      }
      $('fMsg').textContent = '';
      const due = $('fDue').value ? new Date($('fDue').value).toISOString() : null;
      const common = { p_title: title, p_description: $('fDesc').value, p_category: $('fCat').value, p_priority: $('fPri').value,
        p_due: due, p_requires_file: $('fNeed').checked, p_files: out };
      if (tk) {
        const ok = await act('task_update', { p_task: tk.id, ...common }, t('saved'));
        if (ok) { draft.clear(); location.hash = '#t' + tk.id; }
      } else {
        const newId = await act('task_create', { ...common, p_assignees: [...chosen], p_parent: from ? from.id : null }, t('tk_given_ok'));
        if (newId) { draft.clear(); location.hash = '#t' + newId; }
      }
    } catch (e) { toast(niceError(e), 'err'); }
    if ($('fSave')) $('fSave').disabled = false;
  };
}

/* ---------------- Acceptance slip with QR code (print / save as PDF) ---------------- */
function printSlip(asgId) {
  const a = ASG.find(x => x.id === asgId), tk = a && taskOf(a.task_id);
  if (!a || !tk || !a.report_no) return;
  const url = `${VERIFY_URL}?n=${encodeURIComponent(a.report_no)}&c=${encodeURIComponent(a.check_code)}`;
  const row = (k, v) => `<tr><th>${esc(t(k))}</th><td>${v}</td></tr>`;
  $('printArea').innerHTML = `<div class="slip">
    <div class="slip-head"><img src="/logo-80.png" alt=""><div><b>${esc(t('school'))}</b><span>${esc(t('tk_slip_h'))}</span></div></div>
    <div class="slip-no">${esc(a.report_no)}</div>
    <table>
      ${row('tk_f_title', esc(tk.title))}
      ${row('tk_cat', esc(t('tk_cat_' + tk.category)))}
      ${row('tk_staff', esc(nm(a.assignee)) + (pos(a.assignee) ? ' · ' + esc(pos(a.assignee)) : ''))}
      ${row('tk_given_by', esc(nm(tk.created_by)))}
      ${row('tk_given_on', esc(fmtDate(tk.created_at)))}
      ${tk.due_at ? row('tk_f_due', esc(fmtDateTime(tk.due_at))) : ''}
      ${row('tk_submitted_on', esc(fmtDateTime(a.submitted_at)) + (tk.due_at ? ` (${esc(t(lateDone(tk, a) ? 'tk_late' : 'tk_on_time'))})` : ''))}
      ${row('tk_accepted_on', esc(fmtDateTime(a.reviewed_at)))}
      ${row('tk_reviewer', esc(nm(a.reviewed_by)) + (pos(a.reviewed_by) ? ' · ' + esc(pos(a.reviewed_by)) : ''))}
      ${row('tk_files', (a.report_files || []).map(f => `${esc(f.name)}${f.sha256 ? `<br><code>${esc(f.sha256)}</code>` : ''}`).join('<br>') || '—')}
    </table>
    <div class="slip-foot"><div class="slip-qr">${QR.svg(url, { ecl: 'M', dark: '#0b3a48', border: 0 })}</div>
      <div><b>${esc(t('tk_check_code'))}: <span class="slip-code">${esc(a.check_code)}</span></b><p>${esc(t('tk_slip_check'))}</p></div></div>
  </div>`;
  document.body.classList.add('print-slip');
  setTimeout(() => { window.print(); }, 50);
}
window.addEventListener('afterprint', () => document.body.classList.remove('print-slip'));

/* ---------------- Notifications ---------------- */
// The bell lives in the shared header now (config.js); keep its count in step with this page's data
function renderBell() {
  const n = NOTIFS.filter(x => !x.read_at).length;
  document.querySelectorAll('.bell-n').forEach(b => { b.hidden = !n; b.textContent = n > 9 ? '9+' : n; });
}
