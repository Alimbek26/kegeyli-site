// Teacher referrals to the psychologist (psych.html, sql/52). Loaded BEFORE psych.js (which may call route() at once);
// the functions here use psych.js helpers only when they run.
// Teachers (and admins): tab "refer" — a short form (who, what you noticed, how urgent, details) and "My referrals"
// with progress and the psychologist's reply. Psychologist: tab "refs" — the inbox: take on, invite to a talk,
// write a note, close with a reply. Admins who are not the psychologist see the inbox read-only ([data-rx] buttons go).
// Labels: py_rf_* in psych-i18n.js. Styles: py-rf-* in psych.css.

const CONCERNS = [['mood', '😔'], ['behaviour', '😤'], ['conflict', '⚡'], ['bullying', '🛑'], ['grades', '📉'],
  ['absence', '🚪'], ['family', '🏠'], ['health', '🩺'], ['other', '✏️']];
const URGENCY = [['normal', '🟢'], ['soon', '🟠'], ['urgent', '🔴']];
const STEPS = ['new', 'seen', 'working', 'closed'];
const RF = { pupil: null, concerns: new Set(), urgency: 'normal', note: '', knows: false, sent: null };   // the form keeps what was typed
const RX = { f: 'open', q: '' };
const emo = (k) => (CONCERNS.find(c => c[0] === k) || [k, '•'])[1];
const concernChip = (k) => `<span class="py-rf-chip">${emo(k)} ${esc(t('py_rf_c_' + k))}</span>`;
const urgBadge = (u) => `<span class="badge py-rf-u-${u}">${(URGENCY.find(x => x[0] === u) || [])[1] || ''} ${esc(t('py_rf_u_' + u))}</span>`;
const ago = (iso) => { const d = Math.round((new Date(localDay() + 'T00:00:00') - new Date(dayOf(iso) + 'T00:00:00')) / 86400000); return d <= 0 ? t('today') : t('py_rf_days_ago', { n: d }); };

// replies the teacher has already looked at (kept on this device only)
const RF_SEEN_KEY = 'py_rf_seen_v1';
const rfSeenMap = () => { try { return JSON.parse(localStorage.getItem(RF_SEEN_KEY) || '{}'); } catch { return {}; } };
function refSeen(r) { return rfSeenMap()[r.id] === r.updated_at; }
function markRefsSeen(list) {
  try { const m = rfSeenMap(); list.forEach(r => { m[r.id] = r.updated_at; }); localStorage.setItem(RF_SEEN_KEY, JSON.stringify(m)); } catch {}
}

/* ---------------- progress line: sent → seen → working → closed ---------------- */
function stepper(r) {
  if (r.status === 'withdrawn') return `<p class="small muted">${icon('x', 13)} ${esc(t('py_rf_st_withdrawn'))}</p>`;
  const at = STEPS.indexOf(r.status);
  return `<ol class="py-rf-steps" aria-label="${esc(t('py_rf_progress'))}">${STEPS.map((s, i) =>
    `<li class="${i < at ? 'done' : i === at ? 'now' : ''}"${i === at ? ' aria-current="step"' : ''}><i>${i < at || (i === at && s === 'closed') ? icon('check', 12) : ''}</i><span>${esc(t('py_rf_st_' + s))}</span></li>`).join('')}</ol>`;
}

/* ================= TEACHERS: refer a pupil ================= */
async function viewRefer(presetId) {
  const mine = REFS.filter(r => r.referred_by === ME.user.id).sort((a, b) => b.created_at.localeCompare(a.created_at));
  const psyName = STAFF.length ? STAFF.map(s => nameOf(s.profile_id)).join(', ') : '';
  if (RF.sent) {   // the "sent" screen stays until the teacher starts a new one
    $('view').innerHTML = `<div class="py-rf-wrap"><div class="card py-rf-done" role="status">
        <div class="py-rf-tick">${icon('check', 34)}</div>
        <h2>${esc(t('py_rf_sent_t'))}</h2>
        <p>${esc(psyName ? t('py_rf_sent_p', { x: psyName }) : t('py_rf_sent_p0'))}</p>
        ${RF.sent.urgency === 'urgent' ? `<p class="py-rf-urgent-note">${icon('alert', 16)} <span>${esc(t('py_rf_sent_urgent'))}</span></p>` : ''}
        <button type="button" class="btn" id="rfAgain">${icon('plus', 16)} ${esc(t('py_rf_again'))}</button></div>
      ${myRefsHtml(mine)}</div>`;
    $('rfAgain').onclick = () => { RF.sent = null; viewRefer(); };
    bindMyRefs(); markRefsSeen(mine); return;
  }
  if (presetId && (!RF.pupil || RF.pupil.id !== presetId)) {
    const { data } = await sb.rpc('psy_ref_students', { q: '' });
    let p = (data || []).find(x => x.id === presetId);
    if (!p) { const s = await sb.from('students').select('id, full_name').eq('id', presetId).maybeSingle(); if (s.data) p = { id: s.data.id, name: s.data.full_name, cls: '' }; }
    if (p) RF.pupil = p;
    history.replaceState(null, '', '#refer');
  }
  $('view').innerHTML = `<div class="py-rf-wrap">
    <form class="card py-rf-form" id="rfF" novalidate>
      <div class="py-rf-head">${icon('flag', 22)}<div><h2>${esc(t('py_rf_t'))}</h2><p class="muted small">${esc(t('py_rf_p'))}</p></div></div>

      <section class="py-rf-step"><h3><b>1</b> ${esc(t('py_rf_s1'))}</h3>
        <div id="rfWho"></div></section>

      <section class="py-rf-step"><h3><b>2</b> ${esc(t('py_rf_s2'))}</h3>
        <p class="small muted">${esc(t('py_rf_s2_p'))}</p>
        <div class="py-rf-concerns" role="group" aria-label="${esc(t('py_rf_s2'))}">${CONCERNS.map(([k, e]) =>
          `<button type="button" class="py-rf-c${RF.concerns.has(k) ? ' on' : ''}" data-rf-c="${k}" aria-pressed="${RF.concerns.has(k)}"><span class="py-rf-e" aria-hidden="true">${e}</span><span>${esc(t('py_rf_c_' + k))}</span></button>`).join('')}</div></section>

      <section class="py-rf-step"><h3><b>3</b> ${esc(t('py_rf_s3'))}</h3>
        <div class="py-rf-urg" role="radiogroup" aria-label="${esc(t('py_rf_s3'))}">${URGENCY.map(([k, e]) =>
          `<label class="py-rf-u py-rf-u-${k}"><input type="radio" name="urg" value="${k}"${RF.urgency === k ? ' checked' : ''}><span><b>${e} ${esc(t('py_rf_u_' + k))}</b><small>${esc(t('py_rf_u_' + k + '_p'))}</small></span></label>`).join('')}</div>
        <div class="py-rf-danger" id="rfDanger"${RF.urgency === 'urgent' ? '' : ' hidden'}>${icon('alert', 18)}<span><b>${esc(t('py_rf_danger_t'))}</b> ${esc(t('py_rf_danger'))}</span></div></section>

      <section class="py-rf-step"><h3><b>4</b> ${esc(t('py_rf_s4'))}</h3>
        <ul class="py-rf-hints">${['py_rf_h1', 'py_rf_h2', 'py_rf_h3'].map(k => `<li>${esc(t(k))}</li>`).join('')}</ul>
        <textarea name="note" rows="5" maxlength="2000" placeholder="${esc(t('py_rf_note_ph'))}">${esc(RF.note)}</textarea>
        <div class="py-rf-count small muted"><span id="rfN">${RF.note.length}</span> / 2000</div>
        <label class="py-rf-switch"><input type="checkbox" name="knows"${RF.knows ? ' checked' : ''}><span class="py-rf-sw" aria-hidden="true"></span><span>${esc(t('py_rf_knows'))}</span></label></section>

      <p class="py-rf-privacy">${icon('lock', 15)} <span>${esc(t('py_rf_privacy'))}</span></p>
      <p class="ask-err" id="rfErr" hidden></p>
      <button class="btn py-rf-send" id="rfOk">${icon('send', 17)} ${esc(t(psyName ? 'py_rf_send_to' : 'py_rf_send', { x: psyName }))}</button>
    </form>
    ${myRefsHtml(mine)}
  </div>`;
  drawWho();
  const f = $('rfF');
  f.querySelectorAll('[data-rf-c]').forEach(b => { b.onclick = () => {
    const k = b.dataset.rfC; RF.concerns.has(k) ? RF.concerns.delete(k) : RF.concerns.add(k);
    b.classList.toggle('on', RF.concerns.has(k)); b.setAttribute('aria-pressed', RF.concerns.has(k));
  }; });
  f.querySelectorAll('[name=urg]').forEach(r => { r.onchange = () => { RF.urgency = r.value; $('rfDanger').hidden = r.value !== 'urgent'; }; });
  f.elements.note.oninput = (e) => { RF.note = e.target.value; $('rfN').textContent = RF.note.length; };
  f.elements.knows.onchange = (e) => { RF.knows = e.target.checked; };
  f.onsubmit = async (e) => {
    e.preventDefault();
    const err = !RF.pupil ? 'py_rf_e_who' : !RF.concerns.size ? 'py_rf_e_what' : '';
    if (err) { formErr($('rfErr'), t(err)); (RF.pupil ? f.querySelector('[data-rf-c]') : $('rfQ'))?.focus(); return; }
    $('rfOk').disabled = true;
    try {
      await rpc('psy_refer', { p_student: RF.pupil.id, p_concerns: [...RF.concerns], p_urgency: RF.urgency, p_note: RF.note, p_knows: RF.knows });
      RF.sent = { urgency: RF.urgency };
      Object.assign(RF, { pupil: null, concerns: new Set(), urgency: 'normal', note: '', knows: false });
      await reload();
      window.scrollTo({ top: 0, behavior: 'smooth' });
    } catch (err2) { formErr($('rfErr'), err2); $('rfOk').disabled = false; }
  };
  bindMyRefs(); markRefsSeen(mine);
}

// step 1: the chosen pupil, or a search box with the teacher's own class below it
let RF_CLASS = null;
async function drawWho() {
  const box = $('rfWho');
  if (!box) return;
  if (RF.pupil) {
    const open = REFS.find(r => r.student_id === RF.pupil.id && r.referred_by === ME.user.id && ['new', 'seen', 'working'].includes(r.status));
    box.innerHTML = `<div class="py-rf-pupil">${avatarHtml({ full_name: RF.pupil.name }, 'py-av')}<span><b>${esc(nameCase(RF.pupil.name))}</b><small class="muted">${esc(RF.pupil.cls || '')}</small></span>
        <button type="button" class="btn sm ghost" id="rfChange">${esc(t('py_rf_change'))}</button></div>
      ${open ? `<p class="py-rf-warn">${icon('alert', 15)} <span>${esc(t('py_rf_already', { d: fmtDate(open.created_at) }))}</span></p>` : ''}`;
    $('rfChange').onclick = () => { RF.pupil = null; drawWho(); setTimeout(() => $('rfQ')?.focus(), 0); };
    return;
  }
  box.innerHTML = `<label class="search py-rf-q"><span>${icon('search', 16)}</span><input id="rfQ" type="search" placeholder="${esc(t('py_rf_q_ph'))}" aria-label="${esc(t('py_rf_q_ph'))}" autocomplete="off"></label>
    <div class="py-rf-res" id="rfRes"></div>`;
  const show = (rows, title) => {
    $('rfRes').innerHTML = (title && rows.length ? `<p class="py-rf-res-t">${esc(title)}</p>` : '') + (rows.length
      ? `<div class="py-rf-people">${rows.map(x => `<button type="button" class="py-rf-person" data-rf-p="${x.id}">${avatarHtml({ full_name: x.name }, 'py-av sm')}<span><b>${esc(nameCase(x.name))}</b><small>${esc(x.cls || '')}</small></span></button>`).join('')}</div>`
      : (title === null ? `<p class="small muted">${esc(t('py_nobody'))}</p>` : ''));
    $('rfRes').querySelectorAll('[data-rf-p]').forEach(b => { b.onclick = () => { RF.pupil = rows.find(x => x.id === b.dataset.rfP); drawWho(); }; });
  };
  if (RF_CLASS === null) { const { data } = await sb.rpc('psy_ref_students', { q: '' }); RF_CLASS = data || []; }
  if (!$('rfQ')) return;
  const cls = [...new Set(RF_CLASS.map(x => x.cls).filter(Boolean))].join(', ');
  show(RF_CLASS, RF_CLASS.length ? t('py_rf_my_class', { c: cls }) : '');
  let tm;
  $('rfQ').oninput = (e) => {
    clearTimeout(tm); const q = e.target.value.trim();
    if (q.length < 2) { show(RF_CLASS, RF_CLASS.length ? t('py_rf_my_class', { c: cls }) : ''); return; }
    tm = setTimeout(async () => { const { data } = await sb.rpc('psy_ref_students', { q }); if ($('rfQ') && $('rfQ').value.trim() === q) show(data || [], null); }, 220);
  };
}

// "My referrals": progress and the psychologist's reply
function myRefsHtml(mine) {
  return `<div class="card py-rf-mine"><div class="card-h"><h2>${icon('clock', 18)} ${esc(t('py_rf_mine'))}</h2><span class="muted small">${mine.length || ''}</span></div>
    ${mine.length ? mine.map(r => `<article class="py-rf-item${r.reply && !refSeen(r) ? ' fresh' : ''}">
      <div class="py-rf-item-h"><b>${esc(nameCase(r.student_name || '—'))}</b><small class="muted">${esc(r.student_class || '')} · ${esc(fmtDate(r.created_at))}</small>${urgBadge(r.urgency)}</div>
      <div class="py-rf-chips">${r.concerns.map(concernChip).join('')}</div>
      ${stepper(r)}
      ${r.reply ? `<div class="py-ans">${icon('reply', 14)} <span><b>${esc(nameOf(r.handled_by))}:</b> ${esc(r.reply)}</span></div>` : ''}
      ${r.status === 'new' ? `<button type="button" class="btn sm ghost" data-rf-wd="${r.id}">${esc(t('py_rf_withdraw'))}</button>` : ''}
    </article>`).join('') : `<p class="muted small">${esc(t('py_rf_mine_none'))}</p>`}</div>`;
}
function bindMyRefs() {
  $('view').querySelectorAll('[data-rf-wd]').forEach(b => { b.onclick = async () => {
    if (!(await ask(t('py_rf_withdraw_q'), { danger: true }))) return;
    act(b, () => rpc('psy_ref_withdraw', { p_id: +b.dataset.rfWd }), t('py_rf_withdrawn'));
  }; });
}

/* ================= PSYCHOLOGIST: the inbox ================= */
const urgRank = { urgent: 0, soon: 1, normal: 2 }, stRank = { new: 0, seen: 1, working: 2, closed: 3, withdrawn: 4 };
function viewRefs() {
  const q = norm(RX.q);
  const pick = { open: (r) => ['new', 'seen', 'working'].includes(r.status), new: (r) => r.status === 'new', closed: (r) => r.status === 'closed', all: (r) => r.status !== 'withdrawn' };
  const count = (k) => REFS.filter(pick[k]).length;
  const list = REFS.filter(pick[RX.f]).filter(r => !q || norm([r.student_name, r.student_class, r.note, nameOf(r.referred_by)].join(' ')).includes(q))
    .sort((a, b) => (RX.f === 'closed' || RX.f === 'all' ? 0 : (urgRank[a.urgency] - urgRank[b.urgency]) || (stRank[a.status] - stRank[b.status])) || b.created_at.localeCompare(a.created_at));
  $('view').innerHTML = `<div class="py-filters">
      ${['open', 'new', 'closed', 'all'].map(k => `<button type="button" class="chip${RX.f === k ? ' on' : ''}" data-rf-f="${k}">${esc(t('py_rf_f_' + k))} (${count(k)})</button>`).join('')}
      <label class="search py-q"><span>${icon('search', 16)}</span><input id="rxQ" type="search" value="${esc(RX.q)}" placeholder="${esc(t('py_rf_search'))}" aria-label="${esc(t('py_rf_search'))}"></label>
    </div>
    ${list.length ? `<div class="py-rf-inbox">${list.map(refCard).join('')}</div>` : `<div class="card">${emptyState('flag', t(RX.f === 'open' || RX.f === 'new' ? 'py_rf_inbox_none' : 'py_rf_none'))}</div>`}`;
  const v = $('view');
  v.querySelectorAll('[data-rf-f]').forEach(b => { b.onclick = () => { RX.f = b.dataset.rfF; viewRefs(); if (!PSY) readOnly(v); }; });
  let tm;
  $('rxQ').oninput = (e) => { clearTimeout(tm); tm = setTimeout(() => { RX.q = e.target.value; if (!$('rxQ')) return; viewRefs(); if (!PSY) readOnly(v); const i = $('rxQ'); i.focus(); i.setSelectionRange(RX.q.length, RX.q.length); }, 250); };
  v.querySelectorAll('[data-rx]').forEach(b => { b.onclick = () => refAction(REFS.find(r => r.id === +b.dataset.id), b.dataset.rx, b); });
}
function refCard(r) {
  const talk = r.slot_id && SLOTS.find(s => s.id === r.slot_id);
  const linked = !!r.student_id, parent = r.source === 'parent';
  const others = linked ? REFS.filter(x => x.student_id === r.student_id && x.id !== r.id && x.status !== 'withdrawn').length : 0;
  const notes = linked ? PNOTES.filter(n => n.student_id === r.student_id).length : 0;
  const talks = linked ? SLOTS.filter(s => s.student_id === r.student_id && s.status === 'done').length : 0;
  const watched = linked && typeof WATCH !== 'undefined' && WATCH.find(w => w.active && w.student_id === r.student_id);
  const btn = (a, ic, k, cls = 'ghost') => `<button type="button" class="btn sm ${cls}" data-rx="${a}" data-id="${r.id}">${icon(ic, 15)} ${esc(t(k))}</button>`;
  const acts = r.status === 'closed' ? btn('reopen', 'arrowLeft', 'py_rf_reopen') + btn('reply', 'reply', 'py_rf_edit_reply')
    : (r.status === 'new' ? btn('seen', 'eye', 'py_rf_mark_seen') : '')
      + (r.status !== 'working' ? btn('take', 'check', 'py_rf_take', r.status === 'new' ? '' : 'ghost') : '')
      + (linked ? btn('invite', 'calendar', 'py_rf_invite') + btn('note', 'edit', 'py_note_add') + (watched ? '' : btn('watch', 'bell', 'py_w_add'))
                : btn('link', 'user', 'py_pr_link', 'ghost'))
      + btn('close', 'flag', 'py_rf_close');
  return `<article class="card py-rf-card py-rf-k-${r.urgency}${r.status === 'new' ? ' is-new' : ''}${parent ? ' is-parent' : ''}">
    <div class="py-rf-card-h">
      <div class="py-rf-card-who">${avatarHtml({ full_name: r.student_name || '?' }, 'py-av')}<span><b>${esc(nameCase(r.student_name || '—'))}</b>
        <small class="muted">${esc(r.student_class || '')}${parent && !linked ? ` · <span class="py-pr-unlinked">${esc(t('py_pr_unlinked'))}</span>` : ''}${r.status === 'new' ? ` · <b class="py-rf-new">${esc(t('py_rf_st_new'))}</b>` : ''}</small></span></div>
      <span class="py-rf-badges">${parent ? `<span class="badge py-pr-badge">👪 ${esc(t('py_pr_badge'))}</span>` : ''}${watched ? `<span class="badge py-w-l-${watched.level}">${esc(t('py_w_l_' + watched.level))}</span>` : ''}${urgBadge(r.urgency)}</span>
    </div>
    <div class="py-rf-chips">${r.concerns.map(concernChip).join('')}</div>
    ${r.note ? `<p class="py-pre py-rf-note">${esc(r.note)}</p>` : ''}
    ${parent ? `<div class="py-pr-box">${icon('user', 16)}<span><b>${esc(r.parent_name || '')}</b> · ${esc(t('py_pr_rel_' + (r.parent_relation || 'other')))}
        <small class="muted">${esc(t('py_pr_c_' + (r.contact_pref || 'call')))} · ${esc(ago(r.created_at))}</small></span>
        ${r.parent_phone ? `<a class="btn sm" href="tel:${esc(r.parent_phone)}">${icon('chat', 15)} ${esc(r.parent_phone)}</a>` : ''}</div>`
      : `<p class="py-rf-meta small muted">${icon('user', 13)} ${esc(t('py_rf_from', { x: nameOf(r.referred_by) }))} · ${esc(ago(r.created_at))} ·
      ${icon(r.student_knows ? 'eye' : 'eyeOff', 13)} ${esc(t(r.student_knows ? 'py_rf_knows_y' : 'py_rf_knows_n'))}</p>`}
    ${others || notes || talks ? `<p class="py-rf-hist small">${icon('clock', 13)} ${esc(t('py_rf_before'))} ${esc([[others, 'py_rf_h_r'], [notes, 'py_rf_h_n'], [talks, 'py_rf_h_t']]
      .filter(([n]) => n).map(([n, k]) => t(k, { n })).join(' · '))}</p>` : ''}
    ${talk ? `<p class="py-rf-talk small">${icon('calendar', 14)} ${esc(t('py_rf_talk', { d: fmtDay(dayOf(talk.starts_at)), h: fmtT(talk.starts_at) }))} <span class="badge py-st-${talk.status}">${esc(t('py_st_' + talk.status))}</span></p>` : ''}
    ${stepper(r)}
    ${r.reply ? `<div class="py-ans">${icon('reply', 14)} <span>${esc(r.reply)}</span></div>` : ''}
    <div class="py-acts mt">${acts}</div>
  </article>`;
}
async function refAction(r, a, btn) {
  if (!r) return;
  if (a === 'seen') return act(btn, () => rpc('psy_ref_set', { p_id: r.id, p_status: 'seen' }), t('saved'));
  if (a === 'take') return act(btn, () => rpc('psy_ref_set', { p_id: r.id, p_status: 'working' }), t('py_rf_taken'));
  if (a === 'reopen') return act(btn, () => rpc('psy_ref_set', { p_id: r.id, p_status: 'working' }), t('saved'));
  if (a === 'note') return noteDlg(null, { student_id: r.student_id, student_name: r.student_name, student_class: r.student_class,
    topic: r.concerns.map(k => t('py_rf_c_' + k)).join(', ').slice(0, 120) });
  if (a === 'invite') return inviteDlg(r);
  if (a === 'watch') return watchDlg(null, { student_id: r.student_id, student_name: r.student_name, student_class: r.student_class,
    reason: r.concerns.map(k => t('py_rf_c_' + k)).join(', '), level: r.urgency === 'urgent' ? 'priority' : r.urgency === 'soon' ? 'support' : 'watch' });
  if (a === 'link') return pickStudent(r.student_name, (st) => act(null, () => rpc('psy_ref_link', { p_id: r.id, p_student: st.id }), t('py_pr_linked')));
  if (a === 'close' || a === 'reply') return closeDlg(r, a === 'reply');
}
function inviteDlg(r) {
  const room = STAFF.find(s => s.profile_id === ME.user.id)?.room || '';
  const d = dlg(`<form method="dialog" class="py-form" novalidate>
    <h2>${esc(t('py_rf_invite_t'))}</h2>
    <div class="py-pick">${icon('user', 18)}<span><b>${esc(nameCase(r.student_name || ''))}</b><small class="muted">${esc(r.student_class || '')}</small></span></div>
    <div class="two">
      <div><label>${esc(t('py_f_day'))} *</label><input name="day" type="date" min="${localDay()}" value="${localDay(1)}"></div>
      <div><label>${esc(t('py_rf_time'))} *</label><input name="time" type="time" value="14:00" step="300"></div>
      <div><label>${esc(t('py_f_len'))}</label><select name="min">${[20, 30, 40, 45, 60].map(n => `<option value="${n}"${n === 30 ? ' selected' : ''}>${esc(t('py_min', { n }))}</option>`).join('')}</select></div>
      <div><label>${esc(t('py_f_place'))}</label><input name="place" maxlength="80" value="${esc(room)}"></div>
    </div>
    <p class="small muted">${icon('bell', 13)} ${esc(t('py_rf_invite_p'))}</p>
    <p class="ask-err" id="ivErr" hidden></p>
    <div class="dlg-actions"><button type="button" class="btn ghost" data-close>${esc(t('cancel'))}</button><button class="btn" id="ivOk">${icon('send', 16)} ${esc(t('py_rf_invite'))}</button></div>
  </form>`);
  const f = d.querySelector('form'), F = f.elements;
  f.onsubmit = async (e) => {
    e.preventDefault();
    if (!F.day.value || !/^\d{2}:\d{2}$/.test(F.time.value)) return formErr($('ivErr'), t('py_e_times'));
    const [y, mo, dd] = F.day.value.split('-').map(Number), [h, m] = F.time.value.split(':').map(Number);
    $('ivOk').disabled = true;
    try {
      await rpc('psy_invite', { p_student: r.student_id, p_starts: new Date(y, mo - 1, dd, h, m).toISOString(), p_minutes: +F.min.value, p_place: F.place.value, p_referral: r.id });
      d.close(); toast(t('py_rf_invited')); await reload();
    } catch (err) { formErr($('ivErr'), err); $('ivOk').disabled = false; }
  };
}
function closeDlg(r, onlyReply) {
  const quick = ['py_rf_q1', 'py_rf_q2', 'py_rf_q3', 'py_rf_q4'];
  const d = dlg(`<form method="dialog" class="py-form" novalidate>
    <h2>${esc(t(onlyReply ? 'py_rf_edit_reply' : 'py_rf_close_t'))}</h2>
    <p class="muted small">${esc(r.source === 'parent' ? t('py_pr_close_p') : t('py_rf_close_p', { x: nameOf(r.referred_by) }))}</p>
    <div class="py-rf-quick">${quick.map(k => `<button type="button" class="chip" data-q="${esc(t(k))}">${esc(t(k))}</button>`).join('')}</div>
    <label>${esc(t('py_rf_reply'))}</label><textarea name="reply" rows="4" maxlength="600">${esc(r.reply || '')}</textarea>
    <p class="small py-anon">${icon('lock', 13)} ${esc(t('py_rf_reply_p'))}</p>
    <p class="ask-err" id="clErr" hidden></p>
    <div class="dlg-actions"><button type="button" class="btn ghost" data-close>${esc(t('cancel'))}</button><button class="btn" id="clOk">${esc(t(onlyReply ? 'save' : 'py_rf_close'))}</button></div>
  </form>`);
  const f = d.querySelector('form');
  f.querySelectorAll('[data-q]').forEach(b => { b.onclick = () => { f.elements.reply.value = b.dataset.q; f.elements.reply.focus(); }; });
  f.onsubmit = async (e) => {
    e.preventDefault(); $('clOk').disabled = true;
    try { await rpc('psy_ref_set', { p_id: r.id, p_status: onlyReply ? r.status : 'closed', p_reply: f.elements.reply.value }); d.close(); toast(t('saved')); await reload(); }
    catch (err) { formErr($('clErr'), err); $('clOk').disabled = false; }
  };
}
