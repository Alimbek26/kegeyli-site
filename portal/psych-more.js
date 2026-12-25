// Psychologist, part 3 (psych.html, sql/55): watch list, group sessions, comparing survey terms.
// Loaded BEFORE psych.js (which may call route() at once); everything here uses psych.js helpers only when it runs.
// Labels: py_w_* (watch), py_g_* (groups), py_cmp_* (compare) in psych-i18n.js. Styles: py-w-, py-g-, py-cmp- in psych.css.
// Admins who are not the psychologist see the watch list and groups read-only: their buttons carry data-rx / data-wx /
// data-gx, which readOnly() in psych.js removes.

let WATCH = [], GROUPS = [], GMEM = [], MYGROUPS = [];
const W_LEVELS = [['priority', '🔴'], ['support', '🟠'], ['watch', '🟡']];
const WF = { f: 'active', q: '' };
const GF = { past: false };

/* ================= WATCH LIST ================= */
const wDue = (w) => w.active && w.check_on && w.check_on <= localDay();
function watchBadge() { return WATCH.filter(wDue).length; }
function wLevel(l) { const x = W_LEVELS.find(v => v[0] === l) || W_LEVELS[2]; return `<span class="badge py-w-l-${l}">${x[1]} ${esc(t('py_w_l_' + l))}</span>`; }
function lastContact(sid) {
  const ds = [].concat(SLOTS.filter(s => s.student_id === sid && s.status === 'done').map(s => dayOf(s.starts_at)),
    PNOTES.filter(n => n.student_id === sid).map(n => n.noted_on),
    GMEM.filter(m => m.student_id === sid && m.attended).map(m => dayOf((GROUPS.find(g => g.id === m.group_id) || {}).starts_at || '1970-01-01')));
  return ds.sort().pop() || null;
}
function viewWatch() {
  const q = norm(WF.q), today = localDay();
  const rank = { priority: 0, support: 1, watch: 2 };
  const pool = WATCH.filter(w => WF.f === 'closed' ? !w.active : w.active).filter(w => WF.f !== 'due' || wDue(w))
    .filter(w => !q || norm([w.student_name, w.student_class, w.reason].join(' ')).includes(q))
    .sort((a, b) => WF.f === 'closed' ? (b.closed_at || '').localeCompare(a.closed_at || '')
      : (wDue(b) - wDue(a)) || (rank[a.level] - rank[b.level]) || (a.check_on || '9999').localeCompare(b.check_on || '9999'));
  const act_ = WATCH.filter(w => w.active);
  const count = (l) => act_.filter(w => w.level === l).length;
  $('view').innerHTML = `
    <div class="py-w-sum">
      ${W_LEVELS.map(([l, e]) => `<div class="py-w-tile py-w-t-${l}"><span>${e}</span><b>${count(l)}</b><small>${esc(t('py_w_l_' + l))}</small></div>`).join('')}
      <div class="py-w-tile py-w-t-due"><span>⏰</span><b>${watchBadge()}</b><small>${esc(t('py_w_due_n'))}</small></div>
    </div>
    <div class="py-filters">
      ${['active', 'due', 'closed'].map(k => `<button type="button" class="chip${WF.f === k ? ' on' : ''}" data-wf="${k}">${esc(t('py_w_f_' + k))}</button>`).join('')}
      <label class="search py-q"><span>${icon('search', 16)}</span><input id="wQ" type="search" value="${esc(WF.q)}" placeholder="${esc(t('py_w_search'))}" aria-label="${esc(t('py_w_search'))}"></label>
      <button type="button" class="btn sm" data-wx="add">${icon('plus', 16)} ${esc(t('py_w_add'))}</button>
    </div>
    <p class="py-lock">${icon('lock', 16)} <span>${esc(t('py_w_private'))}</span></p>
    ${pool.length ? `<div class="py-w-list">${pool.map(w => {
      const refs = REFS.filter(r => r.student_id === w.student_id && r.status !== 'withdrawn').length;
      const notes = PNOTES.filter(n => n.student_id === w.student_id).length;
      const talks = SLOTS.filter(s => s.student_id === w.student_id && s.status === 'done').length;
      const nextTalk = SLOTS.filter(s => s.student_id === w.student_id && s.status === 'booked' && future(s)).sort((a, b) => a.starts_at.localeCompare(b.starts_at))[0];
      const lc = lastContact(w.student_id);
      const due = wDue(w), late = w.active && w.check_on && w.check_on < today;
      return `<article class="card py-w-card py-w-k-${w.level}${due ? ' is-due' : ''}${w.active ? '' : ' closed'}">
        <div class="py-w-h">${avatarHtml({ full_name: w.student_name || '?' }, 'py-av')}
          <span class="py-w-who"><b>${esc(nameCase(w.student_name || '—'))}</b><small class="muted">${esc(w.student_class || '')}</small></span>
          ${wLevel(w.level)}</div>
        ${w.reason ? `<p class="py-w-reason">${esc(w.reason)}</p>` : ''}
        <div class="py-w-facts">
          <span class="${late ? 'py-red' : due ? 'py-gold' : ''}">${icon('bell', 14)} ${w.check_on ? esc(t(due ? 'py_w_check_due' : 'py_w_check_on', { d: fmtD(w.check_on) })) : esc(t('py_w_no_date'))}</span>
          <span>${icon('clock', 14)} ${esc(lc ? t('py_w_last', { d: fmtD(lc) }) : t('py_w_last_none'))}</span>
          ${nextTalk ? `<span class="py-w-next">${icon('calendar', 14)} ${esc(t('py_rf_talk', { d: fmtDay(dayOf(nextTalk.starts_at)), h: fmtT(nextTalk.starts_at) }))}</span>` : ''}
        </div>
        <div class="py-w-counts"><span><b>${refs}</b> ${esc(t('py_w_c_refs'))}</span><span><b>${notes}</b> ${esc(t('py_w_c_notes'))}</span><span><b>${talks}</b> ${esc(t('py_w_c_talks'))}</span></div>
        ${w.active ? `<div class="py-acts">
          <button type="button" class="btn sm" data-wx="checked" data-id="${w.id}">${icon('check', 15)} ${esc(t('py_w_checked'))}</button>
          <button type="button" class="btn sm ghost" data-wx="invite" data-id="${w.id}">${icon('calendar', 15)} ${esc(t('py_rf_invite'))}</button>
          <button type="button" class="btn sm ghost" data-wx="note" data-id="${w.id}">${icon('edit', 15)} ${esc(t('py_note_add'))}</button>
          <button type="button" class="btn sm ghost" data-wx="edit" data-id="${w.id}">${icon('tool', 15)} ${esc(t('edit'))}</button>
          <button type="button" class="btn sm ghost" data-wx="close" data-id="${w.id}">${icon('flag', 15)} ${esc(t('py_w_close'))}</button>
          <button type="button" class="btn sm ghost" data-wnotes="${w.student_id}">${icon('file', 15)} ${esc(t('py_w_history'))}</button>
        </div>` : `<p class="small muted">${icon('check', 13)} ${esc(t('py_w_closed_on', { d: fmtDate(w.closed_at) }))}${w.close_note ? ' · ' + esc(w.close_note) : ''}</p>`}
      </article>`; }).join('')}</div>`
    : `<div class="card">${emptyState('bell', t(WF.f === 'closed' ? 'py_w_none_closed' : 'py_w_none'))}</div>`}`;
  const v = $('view');
  v.querySelectorAll('[data-wf]').forEach(b => { b.onclick = () => { WF.f = b.dataset.wf; viewWatch(); if (!PSY) readOnly(v); }; });
  let tm;
  $('wQ').oninput = (e) => { clearTimeout(tm); tm = setTimeout(() => { WF.q = e.target.value; if (!$('wQ')) return; viewWatch(); if (!PSY) readOnly(v); const i = $('wQ'); i.focus(); i.setSelectionRange(WF.q.length, WF.q.length); }, 250); };
  v.querySelectorAll('[data-wnotes]').forEach(b => { b.onclick = () => { NF.sid = b.dataset.wnotes; NF.q = ''; location.hash = '#notes'; }; });
  v.querySelectorAll('[data-wx]').forEach(b => { b.onclick = () => {
    const w = WATCH.find(x => x.id === +b.dataset.id);
    const a = b.dataset.wx;
    if (a === 'add') return watchDlg(null);
    if (a === 'edit') return watchDlg(w);
    if (a === 'checked') return checkedDlg(w);
    if (a === 'close') return closeWatchDlg(w);
    if (a === 'note') return noteDlg(null, { student_id: w.student_id, student_name: w.student_name, student_class: w.student_class });
    if (a === 'invite') return inviteDlg({ id: null, student_id: w.student_id, student_name: w.student_name, student_class: w.student_class });
  }; });
}
const plusDays = (n) => localDay(n);
function dateChips(name) {
  return `<div class="py-w-dates">${[[7, 'py_w_d7'], [14, 'py_w_d14'], [30, 'py_w_d30']].map(([n, k]) => `<button type="button" class="chip" data-d="${n}" data-for="${name}">${esc(t(k))}</button>`).join('')}</div>`;
}
function bindDateChips(f) { f.querySelectorAll('[data-d]').forEach(b => { b.onclick = () => { f.elements[b.dataset.for].value = plusDays(+b.dataset.d); }; }); }
function watchDlg(w, preset = {}) {
  if (!w && !preset.student_id) return pickStudent('', (st) => watchDlg(null, { student_id: st.id, student_name: st.name, student_class: st.cls }));
  const v = w || { level: 'watch', check_on: plusDays(14), ...preset };
  const d = dlg(`<form method="dialog" class="py-form" novalidate>
    <h2>${esc(t(w ? 'py_w_edit_t' : 'py_w_add_t'))}</h2>
    <div class="py-pick">${icon('user', 18)}<span><b>${esc(nameCase(v.student_name || ''))}</b><small class="muted">${esc(v.student_class || '')}</small></span></div>
    <label>${esc(t('py_w_level'))}</label>
    <div class="py-w-levels" role="radiogroup">${W_LEVELS.slice().reverse().map(([l, e]) => `<label class="py-rf-u py-w-u-${l}"><input type="radio" name="level" value="${l}"${v.level === l ? ' checked' : ''}><span><b>${e} ${esc(t('py_w_l_' + l))}</b><small>${esc(t('py_w_l_' + l + '_p'))}</small></span></label>`).join('')}</div>
    <label>${esc(t('py_w_reason'))}</label><textarea name="reason" rows="3" maxlength="600" placeholder="${esc(t('py_w_reason_ph'))}">${esc(v.reason || '')}</textarea>
    <label>${esc(t('py_w_check'))}</label><input name="check_on" type="date" min="${localDay()}" value="${esc(v.check_on || '')}">
    ${dateChips('check_on')}
    <p class="small muted">${icon('bell', 13)} ${esc(t('py_w_remind_p'))}</p>
    <p class="ask-err" id="wErr" hidden></p>
    <div class="dlg-actions"><button type="button" class="btn ghost" data-close>${esc(t('cancel'))}</button><button class="btn" id="wOk">${esc(t('save'))}</button></div>
  </form>`);
  const f = d.querySelector('form');
  bindDateChips(f);
  f.onsubmit = async (e) => {
    e.preventDefault(); $('wOk').disabled = true;
    try {
      await rpc('psy_watch_set', { p_student: v.student_id, p_level: f.querySelector('[name=level]:checked')?.value || 'watch', p_reason: f.elements.reason.value, p_check_on: f.elements.check_on.value || null });
      d.close(); toast(t('saved')); await reload();
    } catch (err) { formErr($('wErr'), err); $('wOk').disabled = false; }
  };
}
function checkedDlg(w) {
  const d = dlg(`<form method="dialog" class="py-form" novalidate>
    <h2>${esc(t('py_w_checked_t'))}</h2>
    <p class="muted small">${esc(nameCase(w.student_name || ''))} · ${esc(w.student_class || '')}</p>
    <label>${esc(t('py_w_next'))}</label><input name="next" type="date" min="${localDay()}" value="${plusDays(14)}">
    ${dateChips('next')}
    <p class="small muted">${esc(t('py_w_next_p'))}</p>
    <p class="ask-err" id="ckErr" hidden></p>
    <div class="dlg-actions"><button type="button" class="btn ghost" data-close>${esc(t('cancel'))}</button><button class="btn" id="ckOk">${icon('check', 16)} ${esc(t('save'))}</button></div>
  </form>`);
  const f = d.querySelector('form');
  bindDateChips(f);
  f.onsubmit = async (e) => {
    e.preventDefault(); $('ckOk').disabled = true;
    try { await rpc('psy_watch_checked', { p_id: w.id, p_next: f.elements.next.value || null }); d.close(); toast(t('saved')); await reload(); }
    catch (err) { formErr($('ckErr'), err); $('ckOk').disabled = false; }
  };
}
function closeWatchDlg(w) {
  const d = dlg(`<form method="dialog" class="py-form" novalidate>
    <h2>${esc(t('py_w_close_t'))}</h2>
    <p class="muted small">${esc(nameCase(w.student_name || ''))} · ${esc(w.student_class || '')}</p>
    <div class="py-rf-quick">${['py_w_cq1', 'py_w_cq2', 'py_w_cq3'].map(k => `<button type="button" class="chip" data-q="${esc(t(k))}">${esc(t(k))}</button>`).join('')}</div>
    <label>${esc(t('py_w_close_note'))}</label><input name="note" maxlength="300">
    <p class="ask-err" id="wcErr" hidden></p>
    <div class="dlg-actions"><button type="button" class="btn ghost" data-close>${esc(t('cancel'))}</button><button class="btn" id="wcOk">${esc(t('py_w_close'))}</button></div>
  </form>`);
  const f = d.querySelector('form');
  f.querySelectorAll('[data-q]').forEach(b => { b.onclick = () => { f.elements.note.value = b.dataset.q; }; });
  f.onsubmit = async (e) => {
    e.preventDefault(); $('wcOk').disabled = true;
    try { await rpc('psy_watch_close', { p_id: w.id, p_note: f.elements.note.value }); d.close(); toast(t('saved')); await reload(); }
    catch (err) { formErr($('wcErr'), err); $('wcOk').disabled = false; }
  };
}

/* ================= GROUP SESSIONS (psychologist) ================= */
const gPast = (g) => new Date(g.starts_at).getTime() + g.minutes * 60000 < Date.now();
const gMembers = (g) => GMEM.filter(m => m.group_id === g.id).sort((a, b) => (a.student_class || '').localeCompare(b.student_class || '', undefined, { numeric: true }) || (a.student_name || '').localeCompare(b.student_name || ''));
function seatsBar(taken, seats) {
  const pct = Math.min(100, Math.round(taken / Math.max(1, seats) * 100));
  return `<div class="py-g-seats" title="${taken}/${seats}"><span class="py-g-bar"><i style="width:${pct}%"${pct >= 100 ? ' class="full"' : ''}></i></span><b>${taken}/${seats}</b></div>`;
}
function viewGroups() {
  const list = GROUPS.filter(g => GF.past ? gPast(g) || g.status === 'cancelled' : !gPast(g) && g.status === 'open')
    .sort((a, b) => GF.past ? b.starts_at.localeCompare(a.starts_at) : a.starts_at.localeCompare(b.starts_at));
  $('view').innerHTML = `<div class="py-filters">
      <button type="button" class="chip${GF.past ? '' : ' on'}" data-gf="0">${esc(t('py_g_f_coming'))}</button>
      <button type="button" class="chip${GF.past ? ' on' : ''}" data-gf="1">${esc(t('py_g_f_past'))}</button>
      <button type="button" class="btn sm" data-gx="new">${icon('plus', 16)} ${esc(t('py_g_new'))}</button>
      <button type="button" class="btn sm ghost" data-gx="tpl">${icon('file', 16)} ${esc(t('py_g_tpl'))}</button>
    </div>
    ${list.length ? `<div class="py-g-list">${list.map(groupCard).join('')}</div>` : `<div class="card">${emptyState('users', t(GF.past ? 'py_g_none_past' : 'py_g_none'))}</div>`}`;
  const v = $('view');
  v.querySelectorAll('[data-gf]').forEach(b => { b.onclick = () => { GF.past = b.dataset.gf === '1'; viewGroups(); if (!PSY) readOnly(v); }; });
  v.querySelectorAll('[data-gx]').forEach(b => { b.onclick = () => groupAction(b.dataset.gx, GROUPS.find(g => g.id === +b.dataset.id), b); });
  v.querySelectorAll('[data-att]').forEach(b => { b.onclick = () => {
    const [gid, sid, val] = b.dataset.att.split('|');
    act(b, () => rpc('psy_group_mark', { p_group: +gid, p_student: sid, p_attended: val === '1' }));
  }; });
  v.querySelectorAll('[data-grm]').forEach(b => { b.onclick = async () => {
    const [gid, sid] = b.dataset.grm.split('|');
    if (!(await ask(t('py_g_rm_q'), { danger: true }))) return;
    act(b, () => rpc('psy_group_remove', { p_group: +gid, p_student: sid }), t('saved'));
  }; });
}
function groupCard(g) {
  const mem = gMembers(g), past = gPast(g), started = new Date(g.starts_at) <= new Date(Date.now() + 30 * 60000);
  const came = mem.filter(m => m.attended === true).length;
  const date = new Date(g.starts_at);
  return `<article class="card py-g-card${g.status === 'cancelled' ? ' cancelled' : ''}">
    <div class="py-g-date"><b>${date.getDate()}</b><span>${esc(monShort(date.getMonth()))}</span><small>${esc(fmtT(g.starts_at))}</small></div>
    <div class="py-g-main">
      <div class="py-g-h"><h3>${esc(g.title)}</h3>
        ${g.status === 'cancelled' ? `<span class="badge py-st-cancelled">${esc(t('py_g_cancelled'))}</span>` : g.announced_at ? `<span class="badge py-st-open">${icon('send', 12)} ${esc(t('py_g_told'))}</span>` : ''}</div>
      <p class="py-meta"><span>${esc(t('py_wd' + date.getDay()))}</span><span>${esc(t('py_min', { n: g.minutes }))}</span>${g.place ? `<span>${esc(g.place)}</span>` : ''}
        <span>${esc(g.grades.length ? t('py_grades', { g: g.grades.join(', ') }) : t('py_all_grades'))}</span></p>
      ${g.about ? `<p class="py-g-about">${esc(g.about)}</p>` : ''}
      ${g.cancel_note ? `<p class="small muted">${esc(g.cancel_note)}</p>` : ''}
      ${seatsBar(mem.length, g.seats)}
      <details class="py-g-mem"${past && mem.length ? ' open' : ''}><summary>${esc(t('py_g_members', { n: mem.length }))}${past && mem.length ? ` · ${esc(t('py_g_came', { n: came }))}` : ''}</summary>
        ${mem.length ? `<ul>${mem.map(m => `<li><span><b>${esc(nameCase(m.student_name || '—'))}</b> <small class="muted">${esc(m.student_class || '')}${m.added_by_psy ? ' · ' + esc(t('py_g_added')) : ''}</small></span>
          ${started && g.status === 'open' ? `<span class="py-g-att" role="group" aria-label="${esc(t('py_g_att'))}">
            <button type="button" class="py-g-yes${m.attended === true ? ' on' : ''}" data-att="${g.id}|${m.student_id}|1" aria-pressed="${m.attended === true}" data-rx>${icon('check', 14)} ${esc(t('py_g_here'))}</button>
            <button type="button" class="py-g-no${m.attended === false ? ' on' : ''}" data-att="${g.id}|${m.student_id}|0" aria-pressed="${m.attended === false}" data-rx>${icon('x', 14)} ${esc(t('py_g_away'))}</button></span>`
            : g.status === 'open' ? `<button type="button" class="btn sm ghost" data-grm="${g.id}|${m.student_id}" data-rx aria-label="${esc(t('delete'))}">${icon('x', 14)}</button>` : ''}</li>`).join('')}</ul>`
          : `<p class="small muted">${esc(t('py_g_no_members'))}</p>`}
      </details>
      ${g.status === 'open' && !past ? `<div class="py-acts mt">
        ${g.announced_at ? '' : `<button type="button" class="btn sm" data-gx="announce" data-id="${g.id}">${icon('send', 15)} ${esc(t('py_g_announce'))}</button>`}
        <button type="button" class="btn sm ghost" data-gx="add" data-id="${g.id}">${icon('plus', 15)} ${esc(t('py_g_add'))}</button>
        <button type="button" class="btn sm ghost" data-gx="edit" data-id="${g.id}">${icon('edit', 15)} ${esc(t('edit'))}</button>
        <button type="button" class="btn sm ghost" data-gx="cancel" data-id="${g.id}">${icon('x', 15)} ${esc(t('py_g_cancel'))}</button>
      </div>` : ''}
    </div>
  </article>`;
}
async function groupAction(a, g, btn) {
  if (a === 'new') return groupDlg(null);
  if (a === 'tpl') return groupDlg(null, { title: t('py_g_tpl_title'), about: t('py_g_tpl_about'), grades: [9, 11], minutes: 45, seats: 15 });
  if (!g) return;
  if (a === 'edit') return groupDlg(g);
  if (a === 'add') return pickStudent('', (st) => act(null, () => rpc('psy_group_add', { p_group: g.id, p_student: st.id }), t('py_g_added_ok')));
  if (a === 'announce') {
    if (!(await ask(t('py_g_announce_q', { g: g.grades.length ? g.grades.join(', ') : t('py_all_grades') })))) return;
    return act(btn, async () => { const n = await rpc('psy_group_announce', { p_group: g.id }); toast(t('py_sv_told', { n })); });
  }
  if (a === 'cancel') {
    const d = dlg(`<form method="dialog" class="py-form" novalidate><h2>${esc(t('py_g_cancel_t'))}</h2><p class="muted small">${esc(g.title)}</p>
      <label>${esc(t('py_pcancel_why'))}</label><input name="note" maxlength="300" placeholder="${esc(t('py_pcancel_ph'))}">
      <p class="small muted">${icon('bell', 13)} ${esc(t('py_g_cancel_p'))}</p>
      <p class="ask-err" id="gcErr" hidden></p>
      <div class="dlg-actions"><button type="button" class="btn ghost" data-close>${esc(t('cancel'))}</button><button class="btn danger" id="gcOk">${esc(t('py_g_cancel'))}</button></div></form>`);
    const f = d.querySelector('form');
    f.onsubmit = async (e) => { e.preventDefault(); $('gcOk').disabled = true;
      try { await rpc('psy_group_cancel', { p_group: g.id, p_note: f.elements.note.value }); d.close(); toast(t('py_cancelled')); await reload(); }
      catch (err) { formErr($('gcErr'), err); $('gcOk').disabled = false; } };
  }
}
function groupDlg(g, preset) {
  const v = g || { title: '', about: '', grades: [], minutes: 45, seats: 15, place: STAFF.find(s => s.profile_id === ME.user.id)?.room || '', ...(preset || {}) };
  const dt = g ? new Date(g.starts_at) : null;
  const day = dt ? dayOf(g.starts_at) : localDay(3), time = dt ? String(dt.getHours()).padStart(2, '0') + ':' + String(dt.getMinutes()).padStart(2, '0') : '14:30';
  const has = gMembers(v.id ? v : { id: -1 }).length;
  const d = dlg(`<form method="dialog" class="py-form" novalidate>
    <h2>${esc(t(g ? 'py_g_edit_t' : 'py_g_new'))}</h2>
    <label>${esc(t('py_f_title'))} *</label><input name="title" maxlength="120" value="${esc(v.title)}" placeholder="${esc(t('py_g_title_ph'))}">
    <label>${esc(t('py_g_about'))}</label><textarea name="about" rows="3" maxlength="800" placeholder="${esc(t('py_g_about_ph'))}">${esc(v.about || '')}</textarea>
    <div class="two">
      <div><label>${esc(t('py_f_day'))} *</label><input name="day" type="date" min="${localDay()}" value="${day}"></div>
      <div><label>${esc(t('py_rf_time'))} *</label><input name="time" type="time" value="${time}" step="300"></div>
      <div><label>${esc(t('py_f_len'))}</label><select name="min">${[30, 40, 45, 60, 90].map(n => `<option value="${n}"${n === v.minutes ? ' selected' : ''}>${esc(t('py_min', { n }))}</option>`).join('')}</select></div>
      <div><label>${esc(t('py_g_seats'))}</label><input name="seats" type="number" min="${Math.max(1, has)}" max="200" value="${v.seats}"></div>
    </div>
    <label>${esc(t('py_f_place'))}</label><input name="place" maxlength="80" value="${esc(v.place || '')}">
    <label>${esc(t('py_f_grades'))}</label>
    <div class="py-gr">${GRADES.map(n => `<label class="chip${v.grades.includes(n) ? ' on' : ''}"><input type="checkbox" name="g" value="${n}"${v.grades.includes(n) ? ' checked' : ''}> ${n}</label>`).join('')}
      <small class="muted">${esc(t('py_f_grades_p'))}</small></div>
    <p class="ask-err" id="gErr" hidden></p>
    <div class="dlg-actions"><button type="button" class="btn ghost" data-close>${esc(t('cancel'))}</button><button class="btn" id="gOk">${esc(t('save'))}</button></div>
  </form>`);
  const f = d.querySelector('form'), F = f.elements;
  f.querySelectorAll('.py-gr input').forEach(c => { c.onchange = () => c.parentElement.classList.toggle('on', c.checked); });
  f.onsubmit = async (e) => {
    e.preventDefault();
    if (F.title.value.trim().length < 3) return formErr($('gErr'), t('py_e_title'));
    if (!F.day.value || !/^\d{2}:\d{2}$/.test(F.time.value)) return formErr($('gErr'), t('py_e_times'));
    const [y, mo, dd] = F.day.value.split('-').map(Number), [h, m] = F.time.value.split(':').map(Number);
    const row = { title: F.title.value.trim(), about: F.about.value.trim() || null, starts_at: new Date(y, mo - 1, dd, h, m).toISOString(),
      minutes: +F.min.value, seats: Math.max(1, +F.seats.value || 15), place: F.place.value.trim() || null,
      grades: [...f.querySelectorAll('.py-gr input:checked')].map(c => +c.value) };
    $('gOk').disabled = true;
    const r = g ? await sb.from('psy_groups').update(row).eq('id', g.id) : await sb.from('psy_groups').insert(row);
    if (r.error) { formErr($('gErr'), r.error); $('gOk').disabled = false; return; }
    d.close(); toast(t('saved')); await reload();
  };
}

/* ================= GROUP SESSIONS (students: inside "Book a talk") ================= */
function studentGroupsHtml() {
  if (!MYGROUPS.length) return '';
  return `<div class="card py-card mt"><div class="card-h"><h2>${icon('users', 18)} ${esc(t('py_g_for_you'))}</h2></div>
    <p class="muted small">${esc(t('py_g_for_you_p'))}</p>
    <div class="py-g-student">${MYGROUPS.map(g => {
      const full = g.taken >= g.seats, date = new Date(g.starts_at), started = date <= new Date();
      return `<article class="py-g-sc${g.joined ? ' joined' : ''}">
        <div class="py-g-date sm"><b>${date.getDate()}</b><span>${esc(monShort(date.getMonth()))}</span><small>${esc(fmtT(g.starts_at))}</small></div>
        <div class="py-g-main"><h3>${esc(g.title)}</h3>
          <p class="py-meta"><span>${esc(t('py_wd' + date.getDay()))}</span><span>${esc(t('py_min', { n: g.minutes }))}</span>${g.place ? `<span>${esc(g.place)}</span>` : ''}</p>
          ${g.about ? `<p class="py-g-about">${esc(g.about)}</p>` : ''}
          ${seatsBar(g.taken, g.seats)}
          ${started ? '' : g.joined ? `<p class="py-g-in">${icon('check', 15)} ${esc(t('py_g_youre_in'))} <button type="button" class="btn sm ghost" data-gleave="${g.id}">${esc(t('py_g_leave'))}</button></p>`
            : `<button type="button" class="btn sm" data-gjoin="${g.id}"${full ? ' disabled' : ''}>${esc(t(full ? 'py_g_full' : 'py_g_join'))}</button>`}
        </div></article>`; }).join('')}</div>
    <p class="small muted">${icon('lock', 13)} ${esc(t('py_g_private'))}</p></div>`;
}
function bindStudentGroups() {
  $('view').querySelectorAll('[data-gjoin]').forEach(b => { b.onclick = () => act(b, () => rpc('psy_group_join', { p_group: +b.dataset.gjoin }), t('py_g_joined')); });
  $('view').querySelectorAll('[data-gleave]').forEach(b => { b.onclick = async () => {
    if (!(await ask(t('py_g_leave_q'), { danger: true }))) return;
    act(b, () => rpc('psy_group_leave', { p_group: +b.dataset.gleave }), t('saved'));
  }; });
}

/* ================= COMPARE SURVEY TERMS ================= */
// Surveys that share scale questions (same text, any order) are compared: average per survey, change, by grade.
const qKey = (q) => norm(q.q).replace(/[^\p{L}\p{N} ]/gu, '').replace(/\s+/g, ' ');
function compareDlg() {
  const usable = SURVEYS.filter(s => s.questions.some(q => q.t === 'scale') && answersOf(s.id).length);
  const sel = new Set(usable.slice(0, 3).map(s => s.id));
  const d = dlg(`<div class="py-form"><button type="button" class="btn sm ghost py-x" data-close aria-label="${esc(t('cancel'))}">${icon('x', 16)}</button>
    <h2>${esc(t('py_cmp_t'))}</h2><p class="muted small">${esc(t('py_cmp_p'))}</p>
    ${usable.length < 2 ? `<p class="py-rf-warn">${icon('alert', 15)} <span>${esc(t('py_cmp_few'))}</span></p>` : ''}
    <div class="py-cmp-pick">${usable.map(s => `<label class="chip${sel.has(s.id) ? ' on' : ''}"><input type="checkbox" value="${s.id}"${sel.has(s.id) ? ' checked' : ''}> ${esc(s.title)} <small>${esc(fmtDate(s.created_at))}</small></label>`).join('')}</div>
    <div id="cmpBody"></div></div>`, 'wide');
  const paint = () => {
    const ss = usable.filter(s => sel.has(s.id)).sort((a, b) => a.created_at.localeCompare(b.created_at));
    if (ss.length < 2) { $('cmpBody').innerHTML = `<p class="muted small">${esc(t('py_cmp_pick2'))}</p>`; return; }
    // questions that every chosen survey asks (scale only)
    const keys = ss.map(s => new Map(s.questions.map((q, i) => [qKey(q), i]).filter(([, i]) => s.questions[i].t === 'scale')));
    const common = [...keys[0].keys()].filter(k => keys.every(m => m.has(k)));
    if (!common.length) { $('cmpBody').innerHTML = `<p class="py-rf-warn">${icon('alert', 15)} <span>${esc(t('py_cmp_none'))}</span></p>`; return; }
    const avg = (arr) => arr.length ? arr.reduce((x, y) => x + y, 0) / arr.length : null;
    const valsOf = (s, k, grade) => answersOf(s.id).filter(a => grade == null || a.grade === grade).map(a => a.answers[keys[ss.indexOf(s)].get(k)]).filter(x => typeof x === 'number');
    const okGroup = (s, grade) => !s.anonymous || answersOf(s.id).filter(a => a.grade === grade).length >= MIN_GROUP;
    const grades = [...new Set(ss.flatMap(s => answersOf(s.id).map(a => a.grade)).filter(Boolean))].sort((a, b) => a - b);
    const q0 = ss[0].questions[keys[0].get(common[0])];
    const arrow = (a, b) => (a == null || b == null) ? '' : Math.abs(b - a) < 0.05 ? `<span class="py-cmp-eq">＝</span>` : b > a ? `<span class="py-cmp-up">▲ ${(b - a).toFixed(2)}</span>` : `<span class="py-cmp-dn">▼ ${(a - b).toFixed(2)}</span>`;
    const COLORS = ['var(--line)', '#8fb8c4', 'var(--teal)', '#0a3f50'];
    $('cmpBody').innerHTML = `
      <div class="py-cmp-legend">${ss.map((s, i) => `<span><i style="background:${COLORS[(i + Math.max(0, 4 - ss.length)) % 4]}"></i>${esc(s.title)} · ${esc(fmtDate(s.created_at))} · ${esc(t('py_n_ans', { n: answersOf(s.id).length }))}</span>`).join('')}</div>
      <div class="py-cmp-table"><table><thead><tr><th>${esc(t('py_f_questions'))}</th>${ss.map(s => `<th>${esc(fmtDate(s.created_at))}</th>`).join('')}<th>${esc(t('py_cmp_change'))}</th></tr></thead><tbody>
        ${common.map(k => { const vals = ss.map(s => avg(valsOf(s, k))); const qq = ss[0].questions[keys[0].get(k)];
          return `<tr><td>${esc(qq.q)}</td>${vals.map(v => `<td><b>${v == null ? '—' : v.toFixed(2)}</b></td>`).join('')}<td>${arrow(vals[0], vals[vals.length - 1])}</td></tr>`; }).join('')}
      </tbody></table></div>
      <h3 class="py-h3">${esc(t('py_cmp_by_grade'))}</h3>
      <select id="cmpQ" aria-label="${esc(t('py_f_questions'))}">${common.map((k, i) => `<option value="${i}">${esc(ss[0].questions[keys[0].get(k)].q)}</option>`).join('')}</select>
      <div id="cmpChart" class="py-cmp-chart"></div>
      <p class="small muted">${icon('lock', 13)} ${esc(t('py_cmp_small', { n: MIN_GROUP }))}</p>`;
    const chart = () => {
      const k = common[+$('cmpQ').value];
      $('cmpChart').innerHTML = grades.length ? grades.map(g => `<div class="py-cmp-g"><span class="py-cmp-gk">${esc(t('py_grade_n', { g }))}</span><div class="py-cmp-bars">
        ${ss.map((s, i) => { const ok = okGroup(s, g), v = ok ? avg(valsOf(s, k, g)) : null;
          return `<div class="py-cmp-bar" title="${esc(s.title)}"><i style="width:${v == null ? 0 : v / 5 * 100}%;background:${COLORS[(i + Math.max(0, 4 - ss.length)) % 4]}"></i><b>${v == null ? (ok ? '—' : '🔒') : v.toFixed(2)}</b></div>`; }).join('')}
        </div></div>`).join('') : `<p class="muted small">${esc(t('py_no_data'))}</p>`;
    };
    $('cmpQ').onchange = chart; chart();
  };
  d.querySelectorAll('.py-cmp-pick input').forEach(c => { c.onchange = () => { c.checked ? sel.add(+c.value) : sel.delete(+c.value); c.parentElement.classList.toggle('on', c.checked); paint(); }; });
  paint();
}
