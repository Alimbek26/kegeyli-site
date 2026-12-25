// Meetings with the school counsellor (counsel.html, sql/64). Labels in counsel-i18n.js (prefix cs_), styles in counsel.css (prefix cs-).
// Students: book a free time with a topic, cancel, read the counsellor's next steps.
// Counsellor (cns_staff: a teacher or admin account): open times, see who booked, mark done / missed, write next steps.
// Admins: read every meeting, name the counsellor. Every change goes through the database functions (rules in sql/64).
const $ = (id) => document.getElementById(id);
let ME = null, CNS = false, ADMIN = false, PUPIL = null;
let STAFF = [], NAMES = {}, SLOTS = [], OPEN = [], MINE = [], PEOPLE = [];
const KINDS = ['uni', 'career', 'exams', 'docs', 'abroad', 'other'];
const KIC = { uni: 'grad', career: 'star', exams: 'award', docs: 'file', abroad: 'globe', other: 'chat' };

const fmtT = (iso) => new Date(iso).toLocaleTimeString(LANG === 'en' ? 'en-GB' : 'ru-RU', { hour: '2-digit', minute: '2-digit' });
const dayOf = (iso) => { const d = new Date(iso); return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); };
const WD = () => [L('Ekshembi', 'Sunday', 'Yakshanba', 'Воскресенье'), L('Dúyshembi', 'Monday', 'Dushanba', 'Понедельник'), L('Siyshembi', 'Tuesday', 'Seshanba', 'Вторник'),
  L('Sárshembi', 'Wednesday', 'Chorshanba', 'Среда'), L('Piyshembi', 'Thursday', 'Payshanba', 'Четверг'), L('Juma', 'Friday', 'Juma', 'Пятница'), L('Shembi', 'Saturday', 'Shanba', 'Суббота')].map(x => x[LANG] ?? x.en);
const fmtDay = (day) => { const d = new Date(day + 'T00:00:00'); return `${WD()[d.getDay()]}, ${fmtDate(d)}`; };
const nameOf = (id) => NAMES[id]?.full_name || '—';
const future = (s) => new Date(s.starts_at) > new Date();
const rpc = async (name, args) => { const { data, error } = await sb.rpc(name, args); if (error) throw error; return data; };
const kindChip = (k) => k ? `<span class="cs-kind">${icon(KIC[k] || 'chat', 13)} ${esc(t('cs_k_' + k))}</span>` : '';

function errText(e) {
  const m = String(e?.message || e || '');
  const map = [['not free any more', 'cs_e_taken'], ['at most 2 upcoming', 'cs_e_two'], ['only students', 'cs_e_students'],
    ['time is in the past', 'cs_e_past'], ['only after its time', 'cs_e_after'], ['cannot be cancelled now', 'cs_e_late'],
    ['only a free time', 'cs_e_onlyfree'], ['next steps only after', 'cs_e_steps'], ['row-level security', 'cs_e_rights'],
    ['only the counsellor', 'cs_e_rights'], ['not your meeting', 'cs_e_rights'], ['does not exist', 'cs_e_setup'], ['Could not find the function', 'cs_e_setup']];
  const hit = map.find(([k]) => m.includes(k));
  return hit ? t(hit[1]) : niceError(e);
}
// join each label with the field right after it (screen readers, a tap on the label)
const tie = (root) => root.querySelectorAll('.cs-form label').forEach(l => { const f = l.nextElementSibling;
  if (!l.control && f?.matches('input, select, textarea')) { f.id = f.id || 'cs-f-' + f.name; l.htmlFor = f.id; } });
function dlg(html) {
  const d = document.createElement('dialog');
  d.className = 'cs-dlg';
  d.innerHTML = html;
  document.body.appendChild(d); tie(d);
  d.addEventListener('close', () => d.remove());
  let from = null;   // selecting text and letting go outside the window must not close it
  d.addEventListener('pointerdown', (e) => { from = e.target; });
  d.addEventListener('click', (e) => { if ((e.target === d && from === d) || e.target.closest('[data-close]')) d.close(); });
  d.showModal();
  return d;
}
async function act(btn, fn, okMsg) {
  if (btn) btn.disabled = true;
  try { await fn(); if (okMsg) toast(okMsg); await reload(); return true; }
  catch (e) { toast(errText(e), 'err'); return false; }
  finally { if (btn) btn.disabled = false; }
}
const formErr = (el, e) => { el.textContent = typeof e === 'string' ? e : errText(e); el.hidden = false; };

(async () => {
  ME = await getMe();
  if (!ME) return location.replace('index.html?next=' + encodeURIComponent(location.pathname + location.hash));
  if (!isMember(ME.profile) || !requireFeature('counsel')) return location.replace('dashboard.html');
  fillUser(ME.profile, ME.user);
  $('nav').innerHTML = navHtml('cs_title', ME.profile);
  ADMIN = ME.profile.role === 'admin';
  const [c, me] = await Promise.all([sb.rpc('cns_is'), sb.rpc('cns_me')]);
  if (c.error) { $('view').innerHTML = `<div class="card">${emptyState('calendar', errText(c.error))}</div>`; return; }
  CNS = !!c.data; PUPIL = (me.data || [])[0] || null;
  await load();
  window.addEventListener('hashchange', route);
  route();
})();

async function load() {
  const s = await sb.from('cns_staff').select('*').order('created_at');
  STAFF = s.data || [];
  const ids = new Set(STAFF.map(x => x.profile_id));
  if (CNS || ADMIN) {
    const a = await fetchAll(() => sb.from('cns_slots').select('*').order('starts_at').order('id'));
    if (a.error) toast(errText(a.error), 'err');   // an error must not look like "no meetings"
    SLOTS = a.data || [];
    SLOTS.forEach(x => ids.add(x.cns_id));
  }
  if (!CNS && !ADMIN) {
    const [o, m] = await Promise.all([sb.rpc('cns_open_slots'), sb.rpc('cns_my_meetings')]);
    if (o.error || m.error) toast(errText(o.error || m.error), 'err');
    OPEN = o.data || []; MINE = m.data || [];
    MINE.forEach(x => ids.add(x.cns_id));
  }
  const need = [...ids].filter(i => i && !NAMES[i]);
  if (need.length) { const { data } = await sb.rpc('member_cards', { ids: need }); (data || []).forEach(x => { NAMES[x.id] = x; }); }
}
async function reload() { await load(); route(); }

/* ---------------- routing ---------------- */
function tabsFor() {
  if (CNS) return ['meetings', 'staff'];
  if (ADMIN) return ['meetings', 'staff'];
  return ['book', 'mine'];
}
function seenKey() { return 'cs-steps-seen-' + ME.user.id; }
function stepsSeen() { try { return localStorage.getItem(seenKey()) || ''; } catch { return ''; } }
function route() {
  const tabs = tabsFor();
  const h = location.hash.slice(1);
  const tab = tabs.includes(h) ? h : tabs[0];
  const now = new Date();
  const badge = {
    meetings: SLOTS.filter(s => s.status === 'booked' && new Date(s.starts_at) < now).length,
    mine: MINE.filter(s => s.steps_at && s.steps_at > stepsSeen()).length
  };
  $('tabs').innerHTML = tabs.map(k => `<a href="#${k}" class="${k === tab ? 'on' : ''}"${k === tab ? ' aria-current="page"' : ''}>${esc(t('cs_tab_' + k))}${badge[k] ? ` <b class="cs-count">${badge[k]}</b>` : ''}</a>`).join('');
  $('sub').textContent = t(CNS ? 'cs_sub_staff' : ADMIN ? 'cs_sub_admin' : 'cs_sub');
  $('acts').innerHTML = CNS ? `<button type="button" class="btn sm" id="aSlot">${icon('plus', 16)} ${esc(t('cs_slot_add'))}</button>` : '';
  if (CNS) $('aSlot').onclick = slotDlg;
  $('hero').innerHTML = CNS || ADMIN ? '' : heroHtml();
  if (!CNS && !ADMIN) fillAvatars($('hero'));
  ({ meetings: viewMeetings, staff: viewStaff, book: viewBook, mine: viewMine })[tab]();
  hydrateIcons($('view'));
}

/* ---------------- who the counsellor is (students) ---------------- */
function heroHtml() {
  const people = STAFF.map(s => `<div class="cs-who">${avatarHtml(NAMES[s.profile_id] || { full_name: '?' }, 'cs-av')}
      <span><b>${esc(nameOf(s.profile_id))}</b><small class="muted">${esc(t('cs_role'))}${s.room ? ' · ' + esc(s.room) : ''}</small>
      ${s.about ? `<small>${esc(s.about)}</small>` : ''}</span></div>`).join('');
  return `<div class="card cs-hero">${people || `<p class="muted">${esc(t('cs_none_yet'))}</p>`}</div>`;
}

/* ================= STUDENT: book ================= */
function viewBook() {
  const mine = MINE.filter(s => s.status === 'booked' && future(s));
  const byDay = {};
  OPEN.forEach(s => { (byDay[dayOf(s.starts_at)] ||= []).push(s); });
  const days = Object.keys(byDay).sort();
  $('view').innerHTML = `
    ${mine.length ? `<div class="card cs-card"><div class="card-h"><h2>${icon('calendar', 18)} ${esc(t('cs_my_next'))}</h2></div>
      ${mine.map(mineRow).join('')}</div>` : ''}
    <div class="card cs-card mt"><div class="card-h"><h2>${icon('clock', 18)} ${esc(t('cs_free_t'))}</h2></div>
      ${PUPIL ? `<p class="muted small">${esc(t('cs_free_p'))}</p>` : `<p class="cs-warn small">${esc(t('cs_e_students'))}</p>`}
      ${days.length ? days.map(d => `<div class="cs-day"><h3>${esc(fmtDay(d))}</h3><div class="cs-times">
        ${byDay[d].map(s => `<button type="button" class="cs-time" data-book="${s.id}"${PUPIL ? '' : ' disabled'}><b>${esc(fmtT(s.starts_at))}</b><small>${esc(t('cs_min', { n: s.minutes }))}${STAFF.length > 1 ? ' · ' + esc(nameOf(s.cns_id)) : ''}</small></button>`).join('')}
        </div></div>`).join('') : emptyState('calendar', t('cs_free_none'))}
    </div>`;
  bindMine();
  $('view').querySelectorAll('[data-book]').forEach(b => { b.onclick = () => bookDlg(OPEN.find(s => s.id === +b.dataset.book)); });
}
function mineRow(s) {
  const up = s.status === 'booked' && future(s);
  return `<div class="cs-row"><span><b>${esc(fmtDay(dayOf(s.starts_at)))} · ${esc(fmtT(s.starts_at))}</b>
      <small class="muted">${esc(t('cs_min', { n: s.minutes }))}${s.place ? ' · ' + esc(s.place) : ''} · ${esc(nameOf(s.cns_id))}</small>
      ${kindChip(s.kind)}${s.topic ? `<small>«${esc(s.topic)}»</small>` : ''}
      ${s.cancel_note ? `<small class="muted">${esc(s.cancel_note)}</small>` : ''}</span>
    ${up ? `<button type="button" class="btn sm ghost" data-cancel="${s.id}">${esc(t('cs_cancel'))}</button>` : `<span class="badge cs-st-${s.status}">${esc(t('cs_st_' + s.status))}</span>`}</div>
    ${s.next_steps ? `<div class="cs-steps"><b>${icon('check', 15)} ${esc(t('cs_steps'))}${s.steps_at > stepsSeen() ? ` <span class="badge new">${esc(t('cs_steps_new'))}</span>` : ''}</b><p>${esc(s.next_steps).replace(/\n/g, '<br>')}</p></div>` : ''}`;
}
function bindMine() {
  $('view').querySelectorAll('[data-cancel]').forEach(b => { b.onclick = async () => {
    if (!(await ask(t('cs_cancel_q'), { danger: true }))) return;
    act(b, () => rpc('cns_cancel', { p_slot: +b.dataset.cancel }), t('cs_cancelled'));
  }; });
}
function viewMine() {
  const up = MINE.filter(s => s.status === 'booked' && future(s));
  const past = MINE.filter(s => !(s.status === 'booked' && future(s)));
  $('view').innerHTML = `
    ${up.length ? `<div class="card cs-card"><div class="card-h"><h2>${icon('calendar', 18)} ${esc(t('cs_my_next'))}</h2></div>${up.map(mineRow).join('')}</div>` : ''}
    <div class="card cs-card mt"><div class="card-h"><h2>${icon('clock', 18)} ${esc(t('cs_my_past'))}</h2></div>
      ${past.length ? past.map(mineRow).join('') : emptyState('calendar', t('cs_mine_none'))}</div>`;
  bindMine();
  // next steps are "read" once this tab is open
  const last = MINE.map(s => s.steps_at || '').sort().pop();
  if (last) { try { localStorage.setItem(seenKey(), last); } catch {} }
}
function bookDlg(s) {
  if (!s) return;
  const d = dlg(`<form method="dialog" class="cs-form" novalidate>
    <h2>${esc(t('cs_book_t'))}</h2>
    <p class="cs-big">${icon('calendar', 18)} <b>${esc(fmtDay(dayOf(s.starts_at)))} · ${esc(fmtT(s.starts_at))}</b></p>
    <p class="muted small">${esc(t('cs_min', { n: s.minutes }))}${s.place ? ' · ' + esc(s.place) : ''} · ${esc(nameOf(s.cns_id))}</p>
    <label>${esc(t('cs_kind'))}</label>
    <div class="cs-kinds">${KINDS.map((k, i) => `<label><input type="radio" name="kind" value="${k}"${i === 0 ? ' checked' : ''}><span class="pill">${icon(KIC[k], 15)} ${esc(t('cs_k_' + k))}</span></label>`).join('')}</div>
    <label>${esc(t('cs_topic'))}</label><input name="topic" maxlength="300" placeholder="${esc(t('cs_topic_ph'))}">
    <p class="ask-err" id="bErr" hidden></p>
    <div class="dlg-actions"><button type="button" class="btn ghost" data-close>${esc(t('cancel'))}</button><button class="btn" id="bOk">${esc(t('cs_book'))}</button></div>
  </form>`);
  d.querySelector('form').onsubmit = async (e) => {
    e.preventDefault();
    $('bOk').disabled = true;
    try {
      await rpc('cns_book', { p_slot: s.id, p_kind: d.querySelector('[name=kind]:checked').value, p_topic: d.querySelector('[name=topic]').value });
      d.close(); toast(t('cs_booked')); await reload();
    } catch (err) { formErr($('bErr'), err); $('bOk').disabled = false; }
  };
}

/* ================= COUNSELLOR (and admins, read only): meetings ================= */
function slotRow(s) {
  const past = !future(s), w = CNS;
  const acts = !w ? '' : s.status === 'booked' ? (past
      ? `<button type="button" class="btn sm" data-set="done" data-id="${s.id}">${esc(t('cs_done'))}</button>
         <button type="button" class="btn sm ghost" data-set="missed" data-id="${s.id}">${esc(t('cs_missed'))}</button>`
      : `<button type="button" class="btn sm ghost" data-pcancel="${s.id}">${esc(t('cs_cancel'))}</button>`)
    : s.status === 'open' ? `<button type="button" class="btn sm ghost" data-del="${s.id}" title="${esc(t('delete'))}">${icon('trash', 15)}</button>`
    : s.status === 'done' ? `<button type="button" class="btn sm" data-steps="${s.id}">${icon('edit', 14)} ${esc(t('cs_steps_write'))}</button>
       <button type="button" class="btn sm ghost" data-set="booked" data-id="${s.id}">${esc(t('cs_undo'))}</button>`
    : s.status === 'missed' ? `<button type="button" class="btn sm ghost" data-set="booked" data-id="${s.id}">${esc(t('cs_undo'))}</button>` : '';
  return `<div class="cs-row cs-slot ${s.status}">
    <span class="cs-when"><b>${esc(fmtT(s.starts_at))}</b><small class="muted">${esc(t('cs_min', { n: s.minutes }))}</small></span>
    <span class="cs-who2">${s.student_name ? `${s.student_id ? `<a href="student.html?id=${esc(s.student_id)}"><b>${esc(s.student_name)}</b></a>` : `<b>${esc(s.student_name)}</b>`}<small class="muted">${esc(s.student_class || '')}${s.place ? ' · ' + esc(s.place) : ''}${STAFF.length > 1 ? ' · ' + esc(nameOf(s.cns_id)) : ''}</small>${kindChip(s.kind)}${s.topic ? `<small>«${esc(s.topic)}»</small>` : ''}`
      : `<span class="muted">${esc(t('cs_st_' + s.status))}${s.place ? ' · ' + esc(s.place) : ''}</span>`}
      ${s.cancel_note ? `<small class="muted">${esc(s.cancel_note)}</small>` : ''}
      ${s.next_steps ? `<small class="cs-steps-s">${icon('check', 13)} ${esc(s.next_steps)}</small>` : ''}</span>
    <span class="badge cs-st-${s.status}">${esc(t('cs_st_' + s.status))}</span>
    ${acts ? `<span class="cs-acts">${acts}</span>` : ''}</div>`;
}
function viewMeetings() {
  const now = new Date(), today = localDay();
  const toMark = SLOTS.filter(s => s.status === 'booked' && new Date(s.starts_at) < now);
  const coming = SLOTS.filter(s => (s.status === 'booked' || s.status === 'open') && new Date(s.starts_at) >= now);
  const past = SLOTS.filter(s => ['done', 'missed', 'cancelled'].includes(s.status) || (s.status === 'open' && new Date(s.starts_at) < now))
    .sort((a, b) => b.starts_at.localeCompare(a.starts_at)).slice(0, 100);
  const byDay = {};
  coming.forEach(s => { (byDay[dayOf(s.starts_at)] ||= []).push(s); });
  const kinds = {}; SLOTS.filter(s => s.kind && s.status !== 'cancelled').forEach(s => { kinds[s.kind] = (kinds[s.kind] || 0) + 1; });
  $('view').innerHTML = `
    ${toMark.length ? `<div class="card cs-card cs-warnc"><div class="card-h"><h2>${icon('alert', 18)} ${esc(t('cs_to_mark'))}</h2></div>
      ${toMark.map(s => `<div class="cs-dayline">${esc(fmtDate(s.starts_at))}</div>${slotRow(s)}`).join('')}</div>` : ''}
    <div class="card cs-card mt"><div class="card-h"><h2>${icon('calendar', 18)} ${esc(t('cs_coming'))}</h2>
      <span class="muted small">${esc(t('cs_coming_n', { b: coming.filter(s => s.status === 'booked').length, o: coming.filter(s => s.status === 'open').length }))}</span></div>
      ${Object.keys(byDay).sort().map(d => `<div class="cs-dayline">${esc(fmtDay(d))}${d === today ? ` · <b>${esc(t('today'))}</b>` : ''}</div>${byDay[d].map(slotRow).join('')}`).join('')
        || emptyState('calendar', t('cs_coming_none'))}
    </div>
    ${Object.keys(kinds).length ? `<div class="cs-kindsum mt">${KINDS.filter(k => kinds[k]).map(k => `<span class="cs-kind">${icon(KIC[k], 13)} ${esc(t('cs_k_' + k))} <b>${kinds[k]}</b></span>`).join('')}</div>` : ''}
    ${past.length ? `<details class="card cs-card mt"><summary>${esc(t('cs_past'))} (${past.length})</summary>
      ${past.map(s => `<div class="cs-dayline">${esc(fmtDate(s.starts_at))}</div>${slotRow(s)}`).join('')}</details>` : ''}`;
  const v = $('view');
  v.querySelectorAll('[data-set]').forEach(b => { b.onclick = () => act(b, () => rpc('cns_slot_set', { p_slot: +b.dataset.id, p_status: b.dataset.set }), t('saved')); });
  v.querySelectorAll('[data-del]').forEach(b => { b.onclick = () => act(b, () => rpc('cns_slot_set', { p_slot: +b.dataset.del, p_status: 'delete' }), t('cs_deleted')); });
  v.querySelectorAll('[data-pcancel]').forEach(b => { b.onclick = () => cancelDlg(SLOTS.find(s => s.id === +b.dataset.pcancel)); });
  v.querySelectorAll('[data-steps]').forEach(b => { b.onclick = () => stepsDlg(SLOTS.find(s => s.id === +b.dataset.steps)); });
}
function slotDlg() {
  const mine = STAFF.find(s => s.profile_id === ME.user.id);
  const d = dlg(`<form method="dialog" class="cs-form" novalidate>
    <h2>${esc(t('cs_slot_add'))}</h2>
    <p class="muted small">${esc(t('cs_slot_p'))}</p>
    <div class="two">
      <div><label>${esc(t('cs_f_day'))} *</label><input name="day" type="date" min="${localDay()}" value="${localDay(1)}" required></div>
      <div><label>${esc(t('cs_f_place'))}</label><input name="place" maxlength="80" value="${esc(mine?.room || '')}"></div>
    </div>
    <label>${esc(t('cs_f_times'))} *</label><input name="times" value="14:00, 14:30, 15:00, 15:30" placeholder="14:00, 14:30" required>
    <div class="two">
      <div><label>${esc(t('cs_f_len'))}</label><select name="min">${[15, 20, 30, 40, 45, 60].map(n => `<option value="${n}"${n === 20 ? ' selected' : ''}>${esc(t('cs_min', { n }))}</option>`).join('')}</select></div>
      <div><label>${esc(t('cs_f_weeks'))}</label><select name="weeks">${[1, 2, 4, 8, 12].map(n => `<option value="${n}">${esc(n === 1 ? t('cs_once') : t('cs_weeks', { n }))}</option>`).join('')}</select></div>
    </div>
    <p class="ask-err" id="slErr" hidden></p>
    <div class="dlg-actions"><button type="button" class="btn ghost" data-close>${esc(t('cancel'))}</button><button class="btn" id="slOk">${esc(t('save'))}</button></div>
  </form>`);
  const f = d.querySelector('form'), F = f.elements;
  f.onsubmit = async (e) => {
    e.preventDefault();
    const times = F.times.value.split(/[,;\s]+/).map(x => x.trim()).filter(Boolean);
    if (!F.day.value || !times.length || times.some(x => !/^([01]?\d|2[0-3])[:.][0-5]\d$/.test(x))) return formErr($('slErr'), t('cs_e_times'));
    $('slOk').disabled = true;
    try {
      let n = 0;
      for (const x of times) {
        const [h, m] = x.split(/[:.]/).map(Number);
        const [y, mo, dd] = F.day.value.split('-').map(Number);
        n += await rpc('cns_slot_add', { p_starts: new Date(y, mo - 1, dd, h, m).toISOString(), p_minutes: +F.min.value, p_place: F.place.value, p_weeks: +F.weeks.value });
      }
      d.close(); toast(t('cs_slots_made', { n })); await reload();
    } catch (err) { formErr($('slErr'), err); $('slOk').disabled = false; }
  };
}
function cancelDlg(s) {
  const d = dlg(`<form method="dialog" class="cs-form" novalidate>
    <h2>${esc(t('cs_pcancel_t'))}</h2>
    <p><b>${esc(s.student_name || '')}</b> · ${esc(fmtDate(s.starts_at))} ${esc(fmtT(s.starts_at))}</p>
    <label>${esc(t('cs_pcancel_why'))}</label><input name="note" maxlength="300" placeholder="${esc(t('cs_pcancel_ph'))}">
    <label class="cs-check"><input type="checkbox" name="reopen" checked> <span>${esc(t('cs_reopen'))}</span></label>
    <p class="ask-err" id="cErr" hidden></p>
    <div class="dlg-actions"><button type="button" class="btn ghost" data-close>${esc(t('cancel'))}</button><button class="btn danger" id="cOk">${esc(t('cs_cancel'))}</button></div>
  </form>`);
  const f = d.querySelector('form');
  f.onsubmit = async (e) => {
    e.preventDefault(); $('cOk').disabled = true;
    try { await rpc('cns_cancel', { p_slot: s.id, p_note: f.elements.note.value, p_reopen: f.elements.reopen.checked }); d.close(); toast(t('cs_cancelled')); await reload(); }
    catch (err) { formErr($('cErr'), err); $('cOk').disabled = false; }
  };
}
function stepsDlg(s) {
  const d = dlg(`<form method="dialog" class="cs-form" novalidate>
    <h2>${esc(t('cs_steps_write'))}</h2>
    <p><b>${esc(s.student_name || '')}</b> · ${esc(s.student_class || '')} · ${esc(fmtDate(s.starts_at))}</p>
    ${kindChip(s.kind)}${s.topic ? ` <small>«${esc(s.topic)}»</small>` : ''}
    <label>${esc(t('cs_steps'))}</label><textarea name="steps" rows="6" maxlength="1000" placeholder="${esc(t('cs_steps_ph'))}">${esc(s.next_steps || '')}</textarea>
    <p class="small muted">${esc(t('cs_steps_p'))}</p>
    <p class="ask-err" id="stErr" hidden></p>
    <div class="dlg-actions"><button type="button" class="btn ghost" data-close>${esc(t('cancel'))}</button><button class="btn" id="stOk">${esc(t('save'))}</button></div>
  </form>`);
  const f = d.querySelector('form');
  f.onsubmit = async (e) => {
    e.preventDefault(); $('stOk').disabled = true;
    try { await rpc('cns_set_steps', { p_slot: s.id, p_text: f.elements.steps.value }); d.close(); toast(t('saved')); await reload(); }
    catch (err) { formErr($('stErr'), err); $('stOk').disabled = false; }
  };
}

/* ================= counsellors: who they are (admins name them; a counsellor edits their own card) ================= */
async function viewStaff() {
  const mine = STAFF.find(s => s.profile_id === ME.user.id);
  if (ADMIN && !PEOPLE.length) {
    const { data } = await sb.from('profiles').select('id, full_name, role').in('role', ['teacher', 'admin']).order('full_name');
    PEOPLE = data || [];
  }
  const free = PEOPLE.filter(p => !STAFF.some(s => s.profile_id === p.id));
  $('view').innerHTML = `
    <div class="card cs-card"><div class="card-h"><h2>${icon('users', 18)} ${esc(t('cs_tab_staff'))}</h2></div>
      <p class="muted small">${esc(t('cs_staff_p'))}</p>
      ${STAFF.length ? STAFF.map(s => `<div class="cs-row"><span class="cs-who">${avatarHtml(NAMES[s.profile_id] || { full_name: '?' }, 'cs-av')}
          <span><b>${esc(nameOf(s.profile_id))}</b><small class="muted">${esc(s.room || '')}</small>${s.about ? `<small>${esc(s.about)}</small>` : ''}</span></span>
          ${ADMIN ? `<button type="button" class="btn sm ghost" data-rm="${esc(s.profile_id)}">${esc(t('cs_staff_remove'))}</button>` : ''}</div>`).join('')
        : emptyState('user', t('cs_none_yet'))}
      ${ADMIN ? `<div class="cs-add">
        ${!mine ? `<button type="button" class="btn sm" id="csMe">${icon('user', 15)} ${esc(t('cs_staff_me'))}</button>` : ''}
        ${free.length ? `<select id="csPick" aria-label="${esc(t('cs_staff_pick'))}"><option value="">${esc(t('cs_staff_pick'))}</option>${free.filter(p => p.id !== ME.user.id).map(p => `<option value="${esc(p.id)}">${esc(p.full_name || '—')}</option>`).join('')}</select>
          <button type="button" class="btn sm ghost" id="csAdd">${icon('plus', 15)} ${esc(t('cs_staff_add'))}</button>` : ''}</div>` : ''}
    </div>
    ${mine ? `<div class="card cs-card mt"><div class="card-h"><h2>${icon('idcard', 18)} ${esc(t('cs_card'))}</h2></div>
      <form class="cs-form cs-own" id="csOwn" novalidate>
        <label>${esc(t('cs_room'))}</label><input name="room" maxlength="80" value="${esc(mine.room || '')}">
        <label>${esc(t('cs_about'))}</label><textarea name="about" rows="3" maxlength="600" placeholder="${esc(t('cs_about_ph'))}">${esc(mine.about || '')}</textarea>
        <div class="dlg-actions"><button class="btn sm" id="csOwnOk">${esc(t('save'))}</button></div>
      </form></div>` : ''}`;
  const add = async (btn, id) => act(btn, async () => { const { error } = await sb.from('cns_staff').insert({ profile_id: id, added_by: ME.user.id }); if (error) throw error; CNS = CNS || id === ME.user.id; }, t('saved'));
  if ($('csMe')) $('csMe').onclick = () => add($('csMe'), ME.user.id);
  if ($('csAdd')) $('csAdd').onclick = () => { const v = $('csPick').value; if (v) add($('csAdd'), v); };
  $('view').querySelectorAll('[data-rm]').forEach(b => { b.onclick = async () => {
    if (!(await ask(t('cs_staff_remove_q'), { danger: true }))) return;
    act(b, async () => { const { error } = await sb.from('cns_staff').delete().eq('profile_id', b.dataset.rm); if (error) throw error; if (b.dataset.rm === ME.user.id) CNS = false; }, t('saved'));
  }; });
  if ($('csOwn')) $('csOwn').onsubmit = (e) => {
    e.preventDefault(); const F = e.target.elements;
    act($('csOwnOk'), async () => { const { error } = await sb.from('cns_staff').update({ room: F.room.value.trim() || null, about: F.about.value.trim() || null }).eq('profile_id', ME.user.id); if (error) throw error; }, t('saved'));
  };
  hydrateIcons($('view')); fillAvatars($('view')); tie($('view'));
}
