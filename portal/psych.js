// School psychologist (psych.html, sql/43). Labels in psych-i18n.js (prefix py_), styles in psych.css (prefix py-).
// Students: book a talk, question box (with or without name), surveys. Teachers: question box.
// Psychologist (psy_staff, a teacher account): talks, questions, private notes (only the writer reads them),
// surveys with results, totals. Admins (sql/49): see everything read-only, name the psychologist; an admin can also be the psychologist.
const $ = (id) => document.getElementById(id);
let ME = null, PSY = false, ADMIN = false, PUPIL = null;
let STAFF = [], NAMES = {};
let SLOTS = [], QUESTIONS = [], PNOTES = [], SURVEYS = [], ANSWERS = [];      // psychologist
let OPEN = [], MYTALKS = [], MYQ = [], MYSURV = [];
let REFS = [];                                                               // referrals (psych-refs.js, sql/52)                         // students
const NF = { q: '', sid: null };
const QF = { st: 'new' };
const GRADES = [5, 6, 7, 8, 9, 10, 11];

const fmtT = (iso) => new Date(iso).toLocaleTimeString(LANG === 'en' ? 'en-GB' : 'ru-RU', { hour: '2-digit', minute: '2-digit' });
const dayOf = (iso) => { const d = new Date(iso); return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); };
const fmtDay = (day) => { const d = new Date(day + 'T00:00:00'); return `${t('py_wd' + d.getDay())}, ${fmtDate(d)}`; };
const fmtD = (d) => (d ? fmtDate(d + 'T00:00:00') : '—');
const nameOf = (id) => NAMES[id]?.full_name || '—';
const future = (s) => new Date(s.starts_at) > new Date();
const rpc = async (name, args) => { const { data, error } = await sb.rpc(name, args); if (error) throw error; return data; };

function errText(e) {
  const m = String(e?.message || e || '');
  const map = [['not free any more', 'py_e_taken'], ['at most 2 upcoming', 'py_e_two'], ['only students', 'py_e_students'],
    ['time is in the past', 'py_e_past'], ['at most 5 questions', 'py_e_five'], ['already answered', 'py_e_answered'],
    ['not open for you', 'py_e_closed'], ['answer at least one', 'py_e_empty'], ['already has answers', 'py_e_locked'],
    ['needs 2 to 10 options', 'py_e_opts'], ['needs a text and a type', 'py_e_qtext'], ['add at least one question', 'py_e_noq'],
    ['only after its time', 'py_e_after'], ['only a free time', 'py_e_onlyfree'], ['cannot be cancelled now', 'py_e_late'],
    ['row-level security', 'py_e_rights'], ['only the psychologist', 'py_e_rights'], ['only the admin', 'py_e_rights'],
    ['does not exist', 'py_e_setup'], ['violates check constraint', 'py_e_check']];
  const hit = map.find(([k]) => m.includes(k));
  return hit ? t(hit[1]) : niceError(e);
}
function dlg(html, cls = '') {
  const d = document.createElement('dialog');
  d.className = 'py-dlg ' + cls;
  d.innerHTML = html;
  document.body.appendChild(d);
  d.addEventListener('close', () => d.remove());
  d.addEventListener('click', (e) => { if (e.target === d || e.target.closest('[data-close]')) d.close(); });
  d.showModal();
  return d;
}
async function act(btn, fn, okMsg) {
  if (btn) btn.disabled = true;
  try { await fn(); if (okMsg) toast(okMsg); await reload(); return true; }
  catch (e) { toast(errText(e), 'err'); return false; }
  finally { if (btn) btn.disabled = false; }
}
const formErr = (el, e) => { el.textContent = errText(e); el.hidden = false; };

(async () => {
  ME = await getMe();
  if (!ME) return location.replace('index.html');
  if (!isMember(ME.profile) || !requireFeature('psych')) return location.replace('dashboard.html');
  fillUser(ME.profile, ME.user);
  $('nav').innerHTML = navHtml('py_title', ME.profile);
  ADMIN = ME.profile.role === 'admin';
  const [p, me] = await Promise.all([sb.rpc('psy_is_psy'), sb.rpc('psy_me')]);
  if (p.error) { $('view').innerHTML = `<div class="card">${emptyState('heart', errText(p.error))}</div>`; return; }
  PSY = !!p.data; PUPIL = (me.data || [])[0] || null;
  await load();
  window.addEventListener('hashchange', route);
  route();
})();

async function load() {
  const s = await sb.from('psy_staff').select('*').order('created_at');
  STAFF = s.data || [];
  const ids = new Set(STAFF.map(x => x.profile_id));
  if (PSY || ADMIN) {
    const [a, b, c, d, e] = await Promise.all([
      fetchAll(() => sb.from('psy_slots').select('*').order('starts_at').order('id')),
      fetchAll(() => sb.from('psy_questions').select('*').order('id', { ascending: false })),
      fetchAll(() => sb.from('psy_notes').select('*').order('noted_on', { ascending: false }).order('id', { ascending: false })),
      sb.from('psy_surveys').select('*').order('id', { ascending: false }),
      fetchAll(() => sb.from('psy_answers').select('*').order('id'))
    ]);
    SLOTS = a.data || []; QUESTIONS = b.data || []; PNOTES = c.data || []; SURVEYS = d.data || []; ANSWERS = e.data || [];
    SLOTS.forEach(x => ids.add(x.psy_id)); PNOTES.forEach(x => ids.add(x.psy_id));
  }
  if (PSY || ADMIN || isStaff(ME.profile)) {   // the psychologist and admins: every referral; a teacher: their own (the database decides)
    const r = await fetchAll(() => sb.from('psy_referrals').select('*').order('created_at', { ascending: false }).order('id'));
    REFS = r.data || [];
    REFS.forEach(x => { ids.add(x.referred_by); ids.add(x.handled_by); });
  }
  if (PSY || ADMIN) {   // watch list and group sessions (psych-more.js, sql/55)
    const [w, g, m] = await Promise.all([
      fetchAll(() => sb.from('psy_watch').select('*').order('id')),
      fetchAll(() => sb.from('psy_groups').select('*').order('starts_at').order('id')),
      fetchAll(() => sb.from('psy_group_members').select('*').order('group_id').order('student_id'))
    ]);
    WATCH = w.data || []; GROUPS = g.data || []; GMEM = m.data || [];
  }
  if (PUPIL) { const g = await sb.rpc('psy_groups_open'); MYGROUPS = g.data || []; }
  if (!PSY && !ADMIN) {
    const [o, m, q, v] = await Promise.all([sb.rpc('psy_open_slots'), sb.rpc('psy_my_talks'), sb.rpc('psy_my_questions'), sb.rpc('psy_survey_list')]);
    OPEN = o.data || []; MYTALKS = m.data || []; MYQ = q.data || []; MYSURV = v.data || [];
  }
  const need = [...ids].filter(i => i && !NAMES[i]);
  if (need.length) { const { data } = await sb.rpc('member_cards', { ids: need }); (data || []).forEach(x => { NAMES[x.id] = x; }); }
}
async function reload() { await load(); route(); }

/* ---------------- routing ---------------- */
function tabsFor() {
  if (PSY) return ['talks', 'refs', 'watch', 'groups', 'box', 'notes', 'psurveys', 'stats'].concat(ADMIN ? ['staff'] : []);
  if (ADMIN) return ['talks', 'refs', 'watch', 'groups', 'box', 'notes', 'psurveys', 'stats', 'staff', 'refer'];
  if (PUPIL) return ['book', 'ask', 'surveys'];
  if (isStaff(ME.profile)) return ['refer', 'ask'];
  return ['ask'];
}
function route() {
  const tabs = tabsFor();
  const [h, arg] = location.hash.slice(1).split(':');   // #refer:<pupil id> opens the form with that pupil
  const tab = tabs.includes(h) ? h : tabs[0];
  const now = new Date();
  const badge = {
    talks: SLOTS.filter(s => s.status === 'booked' && new Date(s.starts_at) < now).length,   // to mark done / missed
    box: QUESTIONS.filter(q => q.status === 'new').length,
    notes: PNOTES.filter(n => n.follow_up && n.follow_up <= localDay()).length,
    ask: MYQ.filter(q => q.answer && !q.seen).length,
    surveys: MYSURV.length,
    refs: REFS.filter(r => r.status === 'new').length,
    watch: watchBadge(),
    refer: REFS.filter(r => r.referred_by === ME.user.id && r.reply && r.status !== 'withdrawn' && !refSeen(r)).length
  };
  const urgentNew = REFS.some(r => r.status === 'new' && r.urgency === 'urgent');
  $('tabs').innerHTML = tabs.map(k => `<a href="#${k}" class="${k === tab ? 'on' : ''}"${k === tab ? ' aria-current="page"' : ''}>${esc(t('py_tab_' + k))}${badge[k] ? ` <b class="py-count${k === 'refs' && urgentNew ? ' red' : ''}">${badge[k]}</b>` : ''}</a>`).join('');
  $('sub').textContent = t(PSY ? 'py_sub_psy' : ADMIN ? 'py_sub_admin' : 'py_sub');
  $('acts').innerHTML = PSY ? `<button type="button" class="btn sm" id="aSlot">${icon('plus', 16)} ${esc(t('py_slot_add'))}</button>
    <button type="button" class="btn sm ghost" id="aNote">${icon('edit', 16)} ${esc(t('py_note_add'))}</button>` : '';
  if (PSY) { $('aSlot').onclick = slotDlg; $('aNote').onclick = () => noteDlg(null); }
  $('hero').innerHTML = PSY || ADMIN ? '' : heroHtml();
  if (!PSY && !ADMIN) fillAvatars($('hero'));
  ({ talks: viewTalks, box: viewBox, notes: viewNotes, psurveys: viewSurveysPsy, stats: viewStats, staff: viewStaff,
     book: viewBook, ask: viewAsk, surveys: viewSurveysStudent, refs: viewRefs, refer: () => viewRefer(arg), watch: viewWatch, groups: viewGroups })[tab]();
  if (!PSY) readOnly($('view'));
}

// admins who are not the psychologist only look: the database refuses their writes, so the buttons go too
const WRITE_CTRL = '[data-rx],[data-wx],[data-gx],[data-grm],[data-set],[data-del],[data-pcancel],[data-note],[data-ans],[data-hide],[data-qnote],[data-add-for],#svNew,#svTpl,[data-open],[data-close-sv],[data-edit],[data-copy],[data-delsv]';
function readOnly(root) {
  root.querySelectorAll(WRITE_CTRL).forEach(el => el.remove());
  root.querySelectorAll('.py-filters:empty').forEach(el => el.remove());
}

/* ---------------- who is the psychologist + safety note (everyone but the psychologist) ---------------- */
function heroHtml() {
  const people = STAFF.map(s => `<div class="py-who">${avatarHtml(NAMES[s.profile_id] || { full_name: '?' }, 'py-av')}
      <span><b>${esc(nameOf(s.profile_id))}</b><small class="muted">${esc(t('py_role'))}${s.room ? ' · ' + esc(s.room) : ''}</small>
      ${s.about ? `<small>${esc(s.about)}</small>` : ''}</span></div>`).join('');
  return `<div class="card py-hero">
      <div class="py-hero-l">${people || `<p class="muted">${esc(t('py_none_yet'))}</p>`}</div>
      <div class="py-safe">${icon('heart', 18)}<span><b>${esc(t('py_safe_t'))}</b> ${esc(t('py_safe'))}</span></div>
    </div>`;
}

/* ================= STUDENT: book a talk ================= */
function viewBook() {
  const mine = MYTALKS.filter(s => s.status === 'booked' && future(s));
  const past = MYTALKS.filter(s => !(s.status === 'booked' && future(s)));
  const byDay = {};
  OPEN.forEach(s => { (byDay[dayOf(s.starts_at)] ||= []).push(s); });
  const days = Object.keys(byDay).sort();
  $('view').innerHTML = `
    ${mine.length ? `<div class="card py-card"><div class="card-h"><h2>${icon('calendar', 18)} ${esc(t('py_my_next'))}</h2></div>
      ${mine.map(s => `<div class="py-row"><span><b>${esc(fmtDay(dayOf(s.starts_at)))} · ${esc(fmtT(s.starts_at))}</b>
        <small class="muted">${esc(t('py_min', { n: s.minutes }))}${s.place ? ' · ' + esc(s.place) : ''} · ${esc(nameOf(s.psy_id))}</small>
        ${s.topic ? `<small>${esc(s.topic)}</small>` : ''}</span>
        <button type="button" class="btn sm ghost" data-cancel="${s.id}">${esc(t('py_cancel'))}</button></div>`).join('')}</div>` : ''}
    <div class="card py-card mt"><div class="card-h"><h2>${icon('clock', 18)} ${esc(t('py_free_t'))}</h2></div>
      <p class="muted small">${esc(t('py_free_p'))}</p>
      ${days.length ? days.map(d => `<div class="py-day"><h3>${esc(fmtDay(d))}</h3><div class="py-times">
        ${byDay[d].map(s => `<button type="button" class="py-time" data-book="${s.id}"><b>${esc(fmtT(s.starts_at))}</b><small>${esc(t('py_min', { n: s.minutes }))}${STAFF.length > 1 ? ' · ' + esc(nameOf(s.psy_id)) : ''}</small></button>`).join('')}
        </div></div>`).join('') : emptyState('calendar', t('py_free_none'))}
    </div>
    ${past.length ? `<details class="card py-card mt"><summary>${esc(t('py_my_past', { n: past.length }))}</summary>
      ${past.map(s => `<div class="py-row"><span><b>${esc(fmtDate(s.starts_at))} · ${esc(fmtT(s.starts_at))}</b>
        ${s.cancel_note ? `<small class="muted">${esc(s.cancel_note)}</small>` : ''}</span>
        <span class="badge py-st-${s.status}">${esc(t('py_st_' + s.status))}</span></div>`).join('')}</details>` : ''}
    ${studentGroupsHtml()}`;
  bindStudentGroups();
  $('view').querySelectorAll('[data-book]').forEach(b => { b.onclick = () => bookDlg(OPEN.find(s => s.id === +b.dataset.book)); });
  $('view').querySelectorAll('[data-cancel]').forEach(b => { b.onclick = async () => {
    if (!(await ask(t('py_cancel_q'), { danger: true }))) return;
    act(b, () => rpc('psy_cancel', { p_slot: +b.dataset.cancel }), t('py_cancelled'));
  }; });
}
function bookDlg(s) {
  if (!s) return;
  const d = dlg(`<form method="dialog" class="py-form" novalidate>
    <h2>${esc(t('py_book_t'))}</h2>
    <p class="py-big">${icon('calendar', 18)} <b>${esc(fmtDay(dayOf(s.starts_at)))} · ${esc(fmtT(s.starts_at))}</b></p>
    <p class="muted small">${esc(t('py_min', { n: s.minutes }))}${s.place ? ' · ' + esc(s.place) : ''} · ${esc(nameOf(s.psy_id))}</p>
    <label>${esc(t('py_topic'))}</label><input name="topic" maxlength="300" placeholder="${esc(t('py_topic_ph'))}">
    <p class="small muted">${icon('lock', 13)} ${esc(t('py_book_private'))}</p>
    <p class="ask-err" id="bErr" hidden></p>
    <div class="dlg-actions"><button type="button" class="btn ghost" data-close>${esc(t('cancel'))}</button><button class="btn" id="bOk">${esc(t('py_book'))}</button></div>
  </form>`);
  d.querySelector('form').onsubmit = async (e) => {
    e.preventDefault();
    $('bOk').disabled = true;
    try { await rpc('psy_book', { p_slot: s.id, p_topic: d.querySelector('[name=topic]').value }); d.close(); toast(t('py_booked')); await reload(); }
    catch (err) { formErr($('bErr'), err); $('bOk').disabled = false; }
  };
}

/* ================= EVERYONE: question box ================= */
function viewAsk() {
  $('view').innerHTML = `<div class="py-two">
    <form class="card py-card py-form" id="askF" novalidate>
      <div class="card-h"><h2>${icon('chat', 18)} ${esc(t('py_ask_t'))}</h2></div>
      <p class="muted small">${esc(t('py_ask_p'))}</p>
      <textarea name="body" rows="6" maxlength="2000" required placeholder="${esc(t('py_ask_ph'))}"></textarea>
      <label class="py-check"><input type="checkbox" name="named"> <span>${esc(t('py_ask_named'))}</span></label>
      <p class="small py-anon" id="askHint">${icon('eyeOff', 14)} ${esc(t('py_ask_anon'))}</p>
      <p class="ask-err" id="askErr" hidden></p>
      <div class="dlg-actions"><button class="btn" id="askOk">${icon('send', 16)} ${esc(t('py_send'))}</button></div>
    </form>
    <div class="card py-card"><div class="card-h"><h2>${icon('reply', 18)} ${esc(t('py_my_q'))}</h2></div>
      ${MYQ.length ? MYQ.map(q => `<div class="py-mq${q.answer && !q.seen ? ' fresh' : ''}">
        <p class="py-mq-b">${esc(q.body)}</p>
        <small class="muted">${esc(fmtD(q.created_on))} · ${esc(t(q.named ? 'py_q_named' : 'py_q_anon'))}</small>
        ${q.answer ? `<div class="py-ans">${icon('heart', 14)} <span>${esc(q.answer)}</span></div>` : `<p class="small muted">${esc(t('py_q_wait'))}</p>`}
      </div>`).join('') : emptyState('chat', t('py_my_q_none'))}
    </div></div>`;
  const f = $('askF');
  f.elements.named.onchange = (e) => { $('askHint').innerHTML = `${icon(e.target.checked ? 'user' : 'eyeOff', 14)} ${esc(t(e.target.checked ? 'py_ask_shown' : 'py_ask_anon'))}`; };
  f.onsubmit = async (e) => {
    e.preventDefault();
    const body = f.elements.body.value.trim();
    if (body.length < 5) return formErr($('askErr'), t('py_e_short'));
    $('askOk').disabled = true;
    try { await rpc('psy_ask', { p_body: body, p_show_name: f.elements.named.checked }); toast(t('py_sent')); await reload(); }
    catch (err) { formErr($('askErr'), err); $('askOk').disabled = false; }
  };
  if (MYQ.some(q => q.answer && !q.seen)) sb.rpc('psy_seen').then(() => { MYQ.forEach(q => { q.seen = true; }); });
}

/* ================= STUDENT: surveys ================= */
function viewSurveysStudent() {
  $('view').innerHTML = MYSURV.length ? `<div class="py-grid">${MYSURV.map(v => `<button type="button" class="card py-sv" data-sv="${v.id}">
      <b>${esc(v.title)}</b>${v.intro ? `<small class="muted">${esc(v.intro.slice(0, 140))}</small>` : ''}
      <span class="py-meta"><span>${esc(t('py_n_q', { n: v.questions.length }))}</span><span>${esc(t(v.anonymous ? 'py_sv_anon' : 'py_sv_named'))}</span>
      ${v.closes_on ? `<span>${esc(t('py_until', { d: fmtD(v.closes_on) }))}</span>` : ''}</span></button>`).join('')}</div>`
    : `<div class="card">${emptyState('check', t('py_sv_none'))}</div>`;
  $('view').querySelectorAll('[data-sv]').forEach(b => { b.onclick = () => fillSurvey(MYSURV.find(v => v.id === +b.dataset.sv)); });
}
function fillSurvey(v) {
  const qHtml = (q, i) => {
    const name = 'q' + i;
    if (q.t === 'scale') return `<div class="py-scale" role="radiogroup">${[1, 2, 3, 4, 5].map(n => `<label><input type="radio" name="${name}" value="${n}"><span>${n}</span></label>`).join('')}</div>
      <div class="py-scale-k small muted"><span>${esc(t('py_scale_lo'))}</span><span>${esc(t('py_scale_hi'))}</span></div>`;
    if (q.t === 'choice') return `<div class="py-opts">${q.o.map((o, j) => `<label class="py-check"><input type="radio" name="${name}" value="${j}"> <span>${esc(o)}</span></label>`).join('')}</div>`;
    return `<textarea name="${name}" rows="3" maxlength="1000"></textarea>`;
  };
  const d = dlg(`<form method="dialog" class="py-form" novalidate>
    <h2>${esc(v.title)}</h2>${v.intro ? `<p class="py-pre">${esc(v.intro)}</p>` : ''}
    <p class="small py-anon">${icon(v.anonymous ? 'eyeOff' : 'user', 14)} ${esc(t(v.anonymous ? 'py_sv_anon_p' : 'py_sv_named_p'))}</p>
    ${v.questions.map((q, i) => `<fieldset class="py-fq"><legend>${i + 1}. ${esc(q.q)}</legend>${qHtml(q, i)}</fieldset>`).join('')}
    <p class="small muted">${esc(t('py_skip_ok'))}</p>
    <p class="ask-err" id="sErr" hidden></p>
    <div class="dlg-actions"><button type="button" class="btn ghost" data-close>${esc(t('cancel'))}</button><button class="btn" id="sOk">${esc(t('py_send'))}</button></div>
  </form>`, 'wide');
  const f = d.querySelector('form');
  f.onsubmit = async (e) => {
    e.preventDefault();
    const answers = v.questions.map((q, i) => {
      if (q.t === 'text') { const s = f.elements['q' + i].value.trim(); return s || null; }
      const r = f.querySelector(`[name="q${i}"]:checked`); return r ? +r.value : null;
    });
    if (answers.every(a => a === null)) return formErr($('sErr'), t('py_e_empty'));
    $('sOk').disabled = true;
    try { await rpc('psy_survey_submit', { p_survey: v.id, p_answers: answers }); d.close(); toast(t('py_thanks')); await reload(); }
    catch (err) { formErr($('sErr'), err); $('sOk').disabled = false; }
  };
}

/* ================= PSYCHOLOGIST: talks ================= */
function slotRow(s) {
  const past = !future(s);
  const acts = s.status === 'booked' ? (past
      ? `<button type="button" class="btn sm" data-set="done" data-id="${s.id}">${esc(t('py_done'))}</button>
         <button type="button" class="btn sm ghost" data-set="missed" data-id="${s.id}">${esc(t('py_missed'))}</button>`
      : `<button type="button" class="btn sm ghost" data-pcancel="${s.id}">${esc(t('py_cancel'))}</button>`)
    + `<button type="button" class="btn sm ghost" data-note="${s.id}" title="${esc(t('py_note_add'))}">${icon('edit', 15)}</button>`
    : s.status === 'open' ? `<button type="button" class="btn sm ghost" data-del="${s.id}" title="${esc(t('delete'))}">${icon('trash', 15)}</button>`
    : (s.status === 'done' || s.status === 'missed') ? `<button type="button" class="btn sm ghost" data-set="booked" data-id="${s.id}">${esc(t('py_undo'))}</button>
       ${s.student_id ? `<button type="button" class="btn sm ghost" data-note="${s.id}" title="${esc(t('py_note_add'))}">${icon('edit', 15)}</button>` : ''}` : '';
  return `<div class="py-row py-slot ${s.status}">
    <span class="py-when"><b>${esc(fmtT(s.starts_at))}</b><small class="muted">${esc(t('py_min', { n: s.minutes }))}</small></span>
    <span class="py-who2">${s.student_name ? `<b>${esc(s.student_name)}</b><small class="muted">${esc(s.student_class || '')}${s.place ? ' · ' + esc(s.place) : ''}</small>${s.topic ? `<small>«${esc(s.topic)}»</small>` : ''}`
      : `<span class="muted">${esc(t('py_st_' + s.status))}${s.place ? ' · ' + esc(s.place) : ''}</span>`}
      ${s.cancel_note ? `<small class="muted">${esc(s.cancel_note)}</small>` : ''}</span>
    <span class="badge py-st-${s.status}">${esc(t('py_st_' + s.status))}</span>
    <span class="py-acts">${acts}</span></div>`;
}
function viewTalks() {
  const now = new Date(), today = localDay();
  const toMark = SLOTS.filter(s => s.status === 'booked' && new Date(s.starts_at) < now);
  const coming = SLOTS.filter(s => (s.status === 'booked' || s.status === 'open') && new Date(s.starts_at) >= now);
  const past = SLOTS.filter(s => ['done', 'missed', 'cancelled'].includes(s.status) || (s.status === 'open' && new Date(s.starts_at) < now))
    .sort((a, b) => b.starts_at.localeCompare(a.starts_at)).slice(0, 80);
  const byDay = {};
  coming.forEach(s => { (byDay[dayOf(s.starts_at)] ||= []).push(s); });
  const follow = PNOTES.filter(n => n.follow_up && n.follow_up <= localDay(7));
  $('view').innerHTML = `
    ${toMark.length ? `<div class="card py-card py-warnc"><div class="card-h"><h2>${icon('alert', 18)} ${esc(t('py_to_mark'))}</h2></div>
      ${toMark.map(s => `<div class="py-dayline">${esc(fmtDate(s.starts_at))}</div>${slotRow(s)}`).join('')}</div>` : ''}
    ${follow.length ? `<div class="card py-card mt"><div class="card-h"><h2>${icon('bell', 18)} ${esc(t('py_follow_t'))}</h2></div>
      ${follow.map(n => `<button type="button" class="py-row py-link" data-open-note="${n.id}"><span><b>${esc(n.student_name || '—')}</b>
        <small class="muted">${esc(n.student_class || '')}${n.topic ? ' · ' + esc(n.topic) : ''}</small></span>
        <span class="${n.follow_up < today ? 'py-red' : 'py-gold'}">${esc(fmtD(n.follow_up))}</span></button>`).join('')}</div>` : ''}
    <div class="card py-card mt"><div class="card-h"><h2>${icon('calendar', 18)} ${esc(t('py_coming'))}</h2>
      <span class="muted small">${esc(t('py_coming_n', { b: coming.filter(s => s.status === 'booked').length, o: coming.filter(s => s.status === 'open').length }))}</span></div>
      ${Object.keys(byDay).sort().map(d => `<div class="py-dayline">${esc(fmtDay(d))}${d === today ? ` · <b>${esc(t('today'))}</b>` : ''}</div>${byDay[d].map(slotRow).join('')}`).join('')
        || emptyState('calendar', t('py_coming_none'))}
    </div>
    ${past.length ? `<details class="card py-card mt"><summary>${esc(t('py_past'))}</summary>
      ${past.map(s => `<div class="py-dayline">${esc(fmtDate(s.starts_at))}</div>${slotRow(s)}`).join('')}</details>` : ''}`;
  const v = $('view');
  v.querySelectorAll('[data-set]').forEach(b => { b.onclick = () => act(b, () => rpc('psy_slot_set', { p_slot: +b.dataset.id, p_status: b.dataset.set }), t('saved')); });
  v.querySelectorAll('[data-del]').forEach(b => { b.onclick = () => act(b, () => rpc('psy_slot_set', { p_slot: +b.dataset.del, p_status: 'delete' }), t('py_deleted')); });
  v.querySelectorAll('[data-pcancel]').forEach(b => { b.onclick = () => cancelDlg(SLOTS.find(s => s.id === +b.dataset.pcancel)); });
  v.querySelectorAll('[data-note]').forEach(b => { b.onclick = () => { const s = SLOTS.find(x => x.id === +b.dataset.note); noteDlg(null, { student_id: s.student_id, student_name: s.student_name, student_class: s.student_class, slot_id: s.id, topic: s.topic ? s.topic.slice(0, 120) : '', noted_on: dayOf(s.starts_at) }); }; });
  v.querySelectorAll('[data-open-note]').forEach(b => { b.onclick = () => noteDlg(PNOTES.find(n => n.id === +b.dataset.openNote)); });
}
function slotDlg() {
  const d = dlg(`<form method="dialog" class="py-form" novalidate>
    <h2>${esc(t('py_slot_add'))}</h2>
    <p class="muted small">${esc(t('py_slot_p'))}</p>
    <div class="two">
      <div><label>${esc(t('py_f_day'))} *</label><input name="day" type="date" min="${localDay()}" value="${localDay(1)}" required></div>
      <div><label>${esc(t('py_f_place'))}</label><input name="place" maxlength="80" value="${esc(STAFF.find(s => s.profile_id === ME.user.id)?.room || '')}"></div>
    </div>
    <label>${esc(t('py_f_times'))} *</label><input name="times" value="14:00, 14:40, 15:20" placeholder="14:00, 14:40" required>
    <div class="two">
      <div><label>${esc(t('py_f_len'))}</label><select name="min">${[20, 30, 40, 45, 60].map(n => `<option value="${n}"${n === 30 ? ' selected' : ''}>${esc(t('py_min', { n }))}</option>`).join('')}</select></div>
      <div><label>${esc(t('py_f_weeks'))}</label><select name="weeks">${[1, 2, 4, 8, 12].map(n => `<option value="${n}">${esc(t(n === 1 ? 'py_once' : 'py_weeks', { n }))}</option>`).join('')}</select></div>
    </div>
    <p class="ask-err" id="slErr" hidden></p>
    <div class="dlg-actions"><button type="button" class="btn ghost" data-close>${esc(t('cancel'))}</button><button class="btn" id="slOk">${esc(t('save'))}</button></div>
  </form>`);
  const f = d.querySelector('form'), F = f.elements;
  f.onsubmit = async (e) => {
    e.preventDefault();
    const times = F.times.value.split(/[,;\s]+/).map(x => x.trim()).filter(Boolean);
    if (!F.day.value || !times.length || times.some(x => !/^([01]?\d|2[0-3])[:.][0-5]\d$/.test(x))) return formErr($('slErr'), t('py_e_times'));
    $('slOk').disabled = true;
    try {
      let n = 0;
      for (const x of times) {
        const [h, m] = x.split(/[:.]/).map(Number);
        const [y, mo, dd] = F.day.value.split('-').map(Number);
        n += await rpc('psy_slot_add', { p_starts: new Date(y, mo - 1, dd, h, m).toISOString(), p_minutes: +F.min.value, p_place: F.place.value, p_weeks: +F.weeks.value });
      }
      d.close(); toast(t('py_slots_made', { n })); await reload();
    } catch (err) { formErr($('slErr'), err); $('slOk').disabled = false; }
  };
}
function cancelDlg(s) {
  const d = dlg(`<form method="dialog" class="py-form" novalidate>
    <h2>${esc(t('py_pcancel_t'))}</h2>
    <p><b>${esc(s.student_name || '')}</b> · ${esc(fmtDate(s.starts_at))} ${esc(fmtT(s.starts_at))}</p>
    <label>${esc(t('py_pcancel_why'))}</label><input name="note" maxlength="300" placeholder="${esc(t('py_pcancel_ph'))}">
    <label class="py-check"><input type="checkbox" name="reopen" checked> <span>${esc(t('py_reopen'))}</span></label>
    <p class="ask-err" id="cErr" hidden></p>
    <div class="dlg-actions"><button type="button" class="btn ghost" data-close>${esc(t('cancel'))}</button><button class="btn danger" id="cOk">${esc(t('py_cancel'))}</button></div>
  </form>`);
  const f = d.querySelector('form');
  f.onsubmit = async (e) => {
    e.preventDefault(); $('cOk').disabled = true;
    try { await rpc('psy_cancel', { p_slot: s.id, p_note: f.elements.note.value, p_reopen: f.elements.reopen.checked }); d.close(); toast(t('py_cancelled')); await reload(); }
    catch (err) { formErr($('cErr'), err); $('cOk').disabled = false; }
  };
}

/* ================= PSYCHOLOGIST: question box ================= */
function viewBox() {
  const list = QUESTIONS.filter(q => q.status === QF.st);
  $('view').innerHTML = `<div class="py-filters">${['new', 'answered', 'hidden'].map(s => `<button type="button" class="chip${QF.st === s ? ' on' : ''}" data-st="${s}">${esc(t('py_qs_' + s))} (${QUESTIONS.filter(q => q.status === s).length})</button>`).join('')}</div>
    <p class="muted small">${icon('lock', 13)} ${esc(t('py_box_p'))}</p>
    ${list.length ? list.map(q => `<div class="card py-card py-qq">
      <div class="py-qq-h"><span class="badge ${q.asker_name ? 'py-st-booked' : 'py-st-open'}">${esc(q.asker_name ? q.asker_name + (q.asker_class ? ' · ' + q.asker_class : '') : t('py_q_anon'))}</span>
        <small class="muted">#${q.id} · ${esc(fmtD(q.created_on))}</small></div>
      <p class="py-pre">${esc(q.body)}</p>
      ${q.status === 'answered' ? `<div class="py-ans">${icon('reply', 14)} <span>${esc(q.answer)}</span></div><small class="muted">${esc(fmtDateTime(q.answered_at))}</small>` : ''}
      <div class="py-acts mt">
        <button type="button" class="btn sm" data-ans="${q.id}">${icon('reply', 15)} ${esc(t(q.status === 'answered' ? 'py_edit_ans' : 'py_answer'))}</button>
        ${q.status === 'new' ? `<button type="button" class="btn sm ghost" data-hide="${q.id}">${icon('eyeOff', 15)} ${esc(t('py_hide'))}</button>` : ''}
        ${q.asker_name ? `<button type="button" class="btn sm ghost" data-qnote="${q.id}">${icon('edit', 15)} ${esc(t('py_note_add'))}</button>` : ''}
      </div></div>`).join('') : `<div class="card">${emptyState('chat', t('py_box_none'))}</div>`}`;
  const v = $('view');
  v.querySelectorAll('[data-st]').forEach(b => { b.onclick = () => { QF.st = b.dataset.st; viewBox(); if (!PSY) readOnly(v); }; });
  v.querySelectorAll('[data-hide]').forEach(b => { b.onclick = async () => {
    if (!(await ask(t('py_hide_q')))) return;
    act(b, () => rpc('psy_answer', { p_id: +b.dataset.hide, p_answer: null, p_hide: true }), t('saved'));
  }; });
  v.querySelectorAll('[data-ans]').forEach(b => { b.onclick = () => answerDlg(QUESTIONS.find(q => q.id === +b.dataset.ans)); });
  v.querySelectorAll('[data-qnote]').forEach(b => { b.onclick = () => {
    const q = QUESTIONS.find(x => x.id === +b.dataset.qnote);
    pickStudent(q.asker_name, (st) => noteDlg(null, { student_id: st.id, student_name: st.name, student_class: st.cls, body: q.body }));
  }; });
}
function answerDlg(q) {
  const d = dlg(`<form method="dialog" class="py-form" novalidate>
    <h2>${esc(t('py_answer'))}</h2>
    <p class="py-pre py-quote">${esc(q.body)}</p>
    <label>${esc(t('py_answer_l'))}</label><textarea name="a" rows="7" maxlength="3000">${esc(q.answer || '')}</textarea>
    <p class="small muted">${esc(t(q.asker_name ? 'py_answer_named' : 'py_answer_anon'))}</p>
    <p class="ask-err" id="aErr" hidden></p>
    <div class="dlg-actions"><button type="button" class="btn ghost" data-close>${esc(t('cancel'))}</button><button class="btn" id="aOk">${icon('send', 16)} ${esc(t('py_send'))}</button></div>
  </form>`);
  const f = d.querySelector('form');
  f.onsubmit = async (e) => {
    e.preventDefault(); $('aOk').disabled = true;
    try { await rpc('psy_answer', { p_id: q.id, p_answer: f.elements.a.value, p_hide: false }); d.close(); toast(t('py_sent')); await reload(); }
    catch (err) { formErr($('aErr'), err); $('aOk').disabled = false; }
  };
}

/* ================= PSYCHOLOGIST: private notes ================= */
function viewNotes() {
  const q = norm(NF.q);
  const list = PNOTES.filter(n => (!NF.sid || n.student_id === NF.sid) && (!q || norm([n.student_name, n.student_class, n.topic, n.body].join(' ')).includes(q)));
  const groups = {};
  list.forEach(n => { (groups[n.student_id] ||= []).push(n); });
  const people = Object.values(groups).sort((a, b) => b[0].noted_on.localeCompare(a[0].noted_on));
  $('view').innerHTML = `<p class="py-lock">${icon('lock', 16)} <span>${esc(t('py_notes_p'))}</span></p>
    <div class="py-filters">
      <label class="search py-q"><span>${icon('search', 16)}</span><input id="nQ" type="search" value="${esc(NF.q)}" placeholder="${esc(t('py_notes_ph'))}" aria-label="${esc(t('py_notes_ph'))}"></label>
      ${NF.sid ? `<button type="button" class="chip on" id="nAll">${esc(groups[NF.sid]?.[0]?.student_name || '')} ✕</button>` : ''}
      <span class="muted small">${esc(t('py_notes_n', { n: list.length, p: people.length }))}</span>
    </div>
    ${people.length ? people.map(g => `<div class="card py-card">
      <div class="card-h"><h2>${icon('user', 18)} ${esc(g[0].student_name || '—')} <small class="muted">${esc(g[0].student_class || '')}</small></h2>
        <span><button type="button" class="btn sm ghost" data-only="${g[0].student_id}">${esc(t('py_n_only', { n: g.length }))}</button>
        <button type="button" class="btn sm ghost" data-add-for="${g[0].student_id}">${icon('plus', 15)}</button></span></div>
      ${(NF.sid ? g : g.slice(0, 3)).map(n => `<button type="button" class="py-note" data-open-note="${n.id}">
        <span class="py-note-h"><b>${esc(fmtD(n.noted_on))}</b>${n.topic ? `<span class="badge py-st-open">${esc(n.topic)}</span>` : ''}
          ${n.follow_up ? `<small class="${n.follow_up < localDay() ? 'py-red' : 'muted'}">${icon('bell', 12)} ${esc(fmtD(n.follow_up))}</small>` : ''}</span>
        <span class="py-note-b">${esc(n.body.length > 260 && !NF.sid ? n.body.slice(0, 260) + '…' : n.body)}</span></button>`).join('')}
    </div>`).join('') : `<div class="card">${emptyState('edit', t('py_notes_none'))}</div>`}`;
  let tm;
  const v = $('view');
  $('nQ').oninput = (e) => { clearTimeout(tm); tm = setTimeout(() => { NF.q = e.target.value; if (!$('nQ')) return; viewNotes(); if (!PSY) readOnly(v); $('nQ').focus(); $('nQ').setSelectionRange(NF.q.length, NF.q.length); }, 250); };
  if ($('nAll')) $('nAll').onclick = () => { NF.sid = null; viewNotes(); if (!PSY) readOnly(v); };
  v.querySelectorAll('[data-only]').forEach(b => { b.onclick = () => { NF.sid = b.dataset.only; viewNotes(); if (!PSY) readOnly(v); }; });
  v.querySelectorAll('[data-add-for]').forEach(b => { b.onclick = () => { const n = PNOTES.find(x => x.student_id === b.dataset.addFor); noteDlg(null, { student_id: n.student_id, student_name: n.student_name, student_class: n.student_class }); }; });
  v.querySelectorAll('[data-open-note]').forEach(b => { b.onclick = () => noteDlg(PNOTES.find(n => n.id === +b.dataset.openNote)); });
}
const norm = (s) => String(s || '').normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[‘’ʻʼ'`]/g, '').replace(/ı/g, 'i').toLowerCase().trim();

// choose a pupil from the school records (search by name), then call done({ id, name, cls })
function pickStudent(start, done) {
  const d = dlg(`<div class="py-form"><h2>${esc(t('py_pick_t'))}</h2>
    <input id="pkQ" type="search" value="${esc(start || '')}" placeholder="${esc(t('py_pick_ph'))}" autocomplete="off">
    <div class="py-res" id="pkRes"></div>
    <div class="dlg-actions"><button type="button" class="btn ghost" data-close>${esc(t('cancel'))}</button></div></div>`);
  let tm;
  const run = async () => {
    const q = $('pkQ').value.trim();
    if (q.length < 2) { $('pkRes').innerHTML = ''; return; }
    const { data } = await sb.rpc('psy_students', { q });
    $('pkRes').innerHTML = (data || []).map(x => `<button type="button" data-pk="${x.id}"><b>${esc(x.name)}</b><small>${esc(x.cls || '')}</small></button>`).join('') || `<p class="small muted">${esc(t('py_nobody'))}</p>`;
    $('pkRes').querySelectorAll('[data-pk]').forEach(b => { b.onclick = () => { const x = data.find(y => y.id === b.dataset.pk); d.close(); done(x); }; });
  };
  $('pkQ').oninput = () => { clearTimeout(tm); tm = setTimeout(run, 220); };
  $('pkQ').focus();
  if (start) run();
}
const TOPICS = ['py_tp_study', 'py_tp_exam', 'py_tp_friends', 'py_tp_family', 'py_tp_stress', 'py_tp_career', 'py_tp_behaviour', 'py_tp_other'];
function noteDlg(n, preset = {}) {
  if (!n && !preset.student_id) return pickStudent('', (st) => noteDlg(null, { student_id: st.id, student_name: st.name, student_class: st.cls }));
  const v = n || { noted_on: localDay(), ...preset };
  const history = PNOTES.filter(x => x.student_id === v.student_id && x.id !== n?.id);
  const d = dlg(`<form method="dialog" class="py-form" novalidate>
    <h2>${esc(t(n ? 'py_note_edit' : 'py_note_add'))}</h2>
    <div class="py-pick">${icon('user', 18)}<span><b>${esc(v.student_name || '')}</b><small class="muted">${esc(v.student_class || '')}</small></span></div>
    <div class="two">
      <div><label>${esc(t('py_f_date'))}</label><input name="noted_on" type="date" value="${esc(v.noted_on)}" max="${localDay()}"></div>
      <div><label>${esc(t('py_f_topic'))}</label><input name="topic" list="tpL" maxlength="120" value="${esc(v.topic || '')}"><datalist id="tpL">${TOPICS.map(k => `<option value="${esc(t(k))}">`).join('')}</datalist></div>
    </div>
    <label>${esc(t('py_f_note'))} *</label><textarea name="body" rows="8" maxlength="8000">${esc(v.body || '')}</textarea>
    <label>${esc(t('py_f_follow'))}</label><input name="follow_up" type="date" value="${esc(v.follow_up || '')}" min="${localDay()}">
    <p class="small muted">${icon('lock', 13)} ${esc(t('py_notes_p'))}</p>
    ${history.length ? `<details class="mt"><summary>${esc(t('py_history', { n: history.length }))}</summary>${history.map(h => `<div class="py-hist"><b>${esc(fmtD(h.noted_on))}</b> ${h.topic ? `<span class="badge py-st-open">${esc(h.topic)}</span>` : ''}<p class="py-pre">${esc(h.body)}</p></div>`).join('')}</details>` : ''}
    <p class="ask-err" id="nErr" hidden></p>
    <div class="dlg-actions">${n ? `<button type="button" class="btn ghost danger-t" id="nDel">${icon('trash', 15)} ${esc(t('delete'))}</button>` : ''}
      <button type="button" class="btn ghost" data-close>${esc(t('cancel'))}</button><button class="btn" id="nOk">${esc(t('save'))}</button></div>
  </form>`, 'wide');
  const f = d.querySelector('form'), F = f.elements;
  if (!PSY) {   // an admin reads the note, cannot change it
    [...F].forEach(x => { if (x.name) x.disabled = true; });
    ['nOk', 'nDel'].forEach(id => $(id)?.remove());
    d.querySelector('h2').textContent = t('py_note_view');
    if (n && n.psy_id) f.querySelector('.py-pick small').textContent += ' · ' + t('py_note_by', { x: nameOf(n.psy_id) });
  }
  f.onsubmit = async (e) => {
    e.preventDefault();
    if (!PSY) return;
    if (!F.body.value.trim()) return formErr($('nErr'), t('py_e_note'));
    const row = { noted_on: F.noted_on.value || localDay(), topic: F.topic.value.trim() || null, body: F.body.value.trim(), follow_up: F.follow_up.value || null };
    $('nOk').disabled = true;
    const r = n ? await sb.from('psy_notes').update(row).eq('id', n.id)
      : await sb.from('psy_notes').insert({ ...row, student_id: v.student_id, slot_id: v.slot_id || null, psy_id: ME.user.id });
    if (r.error) { formErr($('nErr'), r.error); $('nOk').disabled = false; return; }
    d.close(); toast(t('saved')); await reload();
  };
  if ($('nDel')) $('nDel').onclick = async () => {
    if (!(await ask(t('py_note_del_q'), { danger: true }))) return;
    const { error } = await sb.from('psy_notes').delete().eq('id', n.id);
    if (error) return toast(errText(error), 'err');
    d.close(); toast(t('py_deleted')); await reload();
  };
}

/* ================= PSYCHOLOGIST: surveys ================= */
const answersOf = (id) => ANSWERS.filter(a => a.survey_id === id);
function viewSurveysPsy() {
  $('view').innerHTML = `<div class="py-filters"><button type="button" class="btn sm" id="svNew">${icon('plus', 16)} ${esc(t('py_sv_new'))}</button>
      <button type="button" class="btn sm ghost" id="svTpl">${icon('file', 16)} ${esc(t('py_sv_tpl'))}</button>
      <button type="button" class="btn sm ghost" id="svCmp">${icon('chart', 16)} ${esc(t('py_cmp_btn'))}</button></div>
    ${SURVEYS.length ? `<div class="py-grid">${SURVEYS.map(v => { const n = answersOf(v.id).length; return `<div class="card py-sv">
      <div class="py-qq-h"><span class="badge py-sv-${v.status}">${esc(t('py_svs_' + v.status))}</span><small class="muted">${esc(t('py_n_ans', { n }))}</small></div>
      <b>${esc(v.title)}</b>
      <span class="py-meta"><span>${esc(t('py_n_q', { n: v.questions.length }))}</span><span>${esc(v.grades.length ? t('py_grades', { g: v.grades.join(', ') }) : t('py_all_grades'))}</span>
        <span>${esc(t(v.anonymous ? 'py_sv_anon' : 'py_sv_named'))}</span>${v.closes_on ? `<span>${esc(t('py_until', { d: fmtD(v.closes_on) }))}</span>` : ''}</span>
      <div class="py-acts mt">
        ${n ? `<button type="button" class="btn sm" data-res="${v.id}">${icon('chart', 15)} ${esc(t('py_results'))}</button>` : ''}
        ${v.status !== 'open' ? `<button type="button" class="btn sm${n ? ' ghost' : ''}" data-open="${v.id}">${icon('send', 15)} ${esc(t(v.status === 'draft' ? 'py_sv_open' : 'py_sv_reopen'))}</button>`
          : `<button type="button" class="btn sm ghost" data-close-sv="${v.id}">${esc(t('py_sv_close'))}</button>`}
        <button type="button" class="btn sm ghost" data-edit="${v.id}" title="${esc(t('edit'))}">${icon('edit', 15)}</button>
        <button type="button" class="btn sm ghost" data-copy="${v.id}" title="${esc(t('py_copy'))}">${icon('paste', 15)}</button>
        ${!n ? `<button type="button" class="btn sm ghost" data-delsv="${v.id}" title="${esc(t('delete'))}">${icon('trash', 15)}</button>` : ''}
      </div></div>`; }).join('')}</div>` : `<div class="card">${emptyState('quiz', t('py_sv_empty'))}</div>`}`;
  $('svNew').onclick = () => surveyDlg(null);
  $('svTpl').onclick = () => surveyDlg(null, TEMPLATE());
  $('svCmp').onclick = compareDlg;
  const v = $('view'), byId = (id) => SURVEYS.find(s => s.id === +id);
  v.querySelectorAll('[data-res]').forEach(b => { b.onclick = () => resultsDlg(byId(b.dataset.res)); });
  v.querySelectorAll('[data-edit]').forEach(b => { b.onclick = () => surveyDlg(byId(b.dataset.edit)); });
  v.querySelectorAll('[data-copy]').forEach(b => { b.onclick = () => { const s = byId(b.dataset.copy); surveyDlg(null, { ...s, title: s.title + ' (2)', status: 'draft', closes_on: null }); }; });
  v.querySelectorAll('[data-open]').forEach(b => { b.onclick = async () => {
    const s = byId(b.dataset.open);
    if (!(await ask(t(s.status === 'draft' ? 'py_sv_open_q' : 'py_sv_reopen_q', { g: s.grades.length ? s.grades.join(', ') : t('py_all_grades') })))) return;
    act(b, async () => { const n = await rpc('psy_survey_open', { p_survey: s.id }); if (n) toast(t('py_sv_told', { n })); }, t('saved'));
  }; });
  v.querySelectorAll('[data-close-sv]').forEach(b => { b.onclick = () => act(b, async () => {
    const { error } = await sb.from('psy_surveys').update({ status: 'closed' }).eq('id', +b.dataset.closeSv); if (error) throw error; }, t('saved')); });
  v.querySelectorAll('[data-delsv]').forEach(b => { b.onclick = async () => {
    if (!(await ask(t('py_sv_del_q'), { danger: true }))) return;
    act(b, async () => { const { error } = await sb.from('psy_surveys').delete().eq('id', +b.dataset.delsv); if (error) throw error; }, t('py_deleted'));
  }; });
}
// a ready start: short well-being check (the psychologist can change every question)
const TEMPLATE = () => ({ title: t('py_tpl_title'), intro: t('py_tpl_intro'), anonymous: true, grades: [],
  questions: [{ q: t('py_tpl_q1'), t: 'scale' }, { q: t('py_tpl_q2'), t: 'scale' }, { q: t('py_tpl_q3'), t: 'scale' }, { q: t('py_tpl_q4'), t: 'scale' },
    { q: t('py_tpl_q5'), t: 'choice', o: [t('py_tpl_o1'), t('py_tpl_o2'), t('py_tpl_o3'), t('py_tpl_o4'), t('py_tpl_o5')] }, { q: t('py_tpl_q6'), t: 'text' }] });

function surveyDlg(s, preset) {
  const v = s || preset || { title: '', intro: '', anonymous: true, grades: [], questions: [] };
  const locked = s && answersOf(s.id).length > 0;
  let Qs = JSON.parse(JSON.stringify(v.questions || []));
  const d = dlg(`<form method="dialog" class="py-form" novalidate>
    <h2>${esc(t(s ? 'py_sv_edit' : 'py_sv_new'))}</h2>
    <label>${esc(t('py_f_title'))} *</label><input name="title" maxlength="160" value="${esc(v.title)}">
    <label>${esc(t('py_f_intro'))}</label><textarea name="intro" rows="2" maxlength="1000">${esc(v.intro || '')}</textarea>
    <label>${esc(t('py_f_grades'))}</label>
    <div class="py-gr">${GRADES.map(g => `<label class="chip${v.grades.includes(g) ? ' on' : ''}"><input type="checkbox" name="g" value="${g}"${v.grades.includes(g) ? ' checked' : ''}> ${g}</label>`).join('')}
      <small class="muted">${esc(t('py_f_grades_p'))}</small></div>
    <div class="two">
      <div><label>${esc(t('py_f_close'))}</label><input name="closes_on" type="date" value="${esc(v.closes_on || '')}" min="${localDay()}"></div>
      <div><label class="py-check mt"><input type="checkbox" name="anon"${v.anonymous ? ' checked' : ''}${locked ? ' disabled' : ''}> <span>${esc(t('py_f_anon'))}</span></label></div>
    </div>
    <h3 class="py-h3">${esc(t('py_f_questions'))}</h3>
    ${locked ? `<p class="small py-red">${esc(t('py_e_locked'))}</p>` : ''}
    <div id="qList"></div>
    ${locked ? '' : `<div class="py-acts"><button type="button" class="btn sm ghost" data-addq="scale">+ ${esc(t('py_qt_scale'))}</button>
      <button type="button" class="btn sm ghost" data-addq="choice">+ ${esc(t('py_qt_choice'))}</button>
      <button type="button" class="btn sm ghost" data-addq="text">+ ${esc(t('py_qt_text'))}</button></div>`}
    <p class="ask-err" id="svErr" hidden></p>
    <div class="dlg-actions"><button type="button" class="btn ghost" data-close>${esc(t('cancel'))}</button><button class="btn" id="svOk">${esc(t('save'))}</button></div>
  </form>`, 'wide');
  const f = d.querySelector('form');
  const sync = () => { if (locked) return; f.querySelectorAll('.py-qe').forEach((el, i) => {
    Qs[i].q = el.querySelector('[data-k=q]').value;
    if (Qs[i].t === 'choice') Qs[i].o = el.querySelector('[data-k=o]').value.split('\n').map(x => x.trim()).filter(Boolean);
  }); };
  const draw = () => {
    $('qList').innerHTML = Qs.map((q, i) => `<div class="py-qe"><div class="py-qe-h"><b>${i + 1}.</b> <span class="badge py-st-open">${esc(t('py_qt_' + q.t))}</span>
        ${locked ? '' : `<span class="py-acts"><button type="button" class="btn sm ghost" data-up="${i}" aria-label="↑"${i ? '' : ' disabled'}>${icon('up', 14)}</button>
        <button type="button" class="btn sm ghost" data-rmq="${i}" aria-label="${esc(t('delete'))}">${icon('x', 14)}</button></span>`}</div>
      <input data-k="q" maxlength="300" value="${esc(q.q || '')}" placeholder="${esc(t('py_q_ph'))}"${locked ? ' disabled' : ''}>
      ${q.t === 'choice' ? `<textarea data-k="o" rows="3" placeholder="${esc(t('py_o_ph'))}"${locked ? ' disabled' : ''}>${esc((q.o || []).join('\n'))}</textarea>` : ''}
      ${q.t === 'scale' ? `<small class="muted">${esc(t('py_scale_p'))}</small>` : ''}</div>`).join('') || `<p class="muted small">${esc(t('py_no_q'))}</p>`;
    $('qList').querySelectorAll('[data-rmq]').forEach(b => { b.onclick = () => { sync(); Qs.splice(+b.dataset.rmq, 1); draw(); }; });
    $('qList').querySelectorAll('[data-up]').forEach(b => { b.onclick = () => { sync(); const i = +b.dataset.up; [Qs[i - 1], Qs[i]] = [Qs[i], Qs[i - 1]]; draw(); }; });
  };
  draw();
  f.querySelectorAll('[data-addq]').forEach(b => { b.onclick = () => { sync(); Qs.push({ q: '', t: b.dataset.addq, ...(b.dataset.addq === 'choice' ? { o: [] } : {}) }); draw(); f.querySelector('.py-qe:last-child [data-k=q]').focus(); }; });
  f.querySelectorAll('.py-gr input').forEach(c => { c.onchange = () => c.parentElement.classList.toggle('on', c.checked); });
  f.onsubmit = async (e) => {
    e.preventDefault(); sync();
    const F = f.elements;
    if (F.title.value.trim().length < 3) return formErr($('svErr'), t('py_e_title'));
    const row = { title: F.title.value.trim(), intro: F.intro.value.trim() || null, closes_on: F.closes_on.value || null,
      grades: [...f.querySelectorAll('.py-gr input:checked')].map(c => +c.value) };
    if (!locked) { row.questions = Qs.map(q => ({ q: q.q.trim(), t: q.t, ...(q.t === 'choice' ? { o: q.o } : {}) })); row.anonymous = F.anon.checked; }
    $('svOk').disabled = true;
    const r = s ? await sb.from('psy_surveys').update(row).eq('id', s.id) : await sb.from('psy_surveys').insert(row);
    if (r.error) { formErr($('svErr'), r.error); $('svOk').disabled = false; return; }
    d.close(); toast(t('saved')); await reload();
  };
}

// results: per question, and per class for scale questions. Anonymous surveys hide classes with fewer than 3 answers.
const MIN_GROUP = 3;
function resultsDlg(s) {
  const all = answersOf(s.id);
  const [cls, setCls] = [{ v: '' }, (x) => { cls.v = x; paint(); }];
  const classes = [...new Set(all.map(a => a.class_name || '?'))].sort((a, b) => a.localeCompare(b, undefined, { numeric: true }));
  const small = (c) => s.anonymous && all.filter(a => (a.class_name || '?') === c).length < MIN_GROUP;
  const bar = (k, n, max, extra = '') => `<div class="py-bar"><span class="py-bar-k">${esc(k)}</span><span class="py-bar-t"><i style="width:${Math.round(n / Math.max(1, max) * 100)}%"></i></span><b>${n}${extra}</b></div>`;
  const d = dlg(`<div class="py-form"><button type="button" class="btn sm ghost py-x" data-close aria-label="${esc(t('cancel'))}">${icon('x', 16)}</button>
    <h2>${esc(s.title)}</h2><p class="muted small">${esc(t('py_n_ans', { n: all.length }))} · ${esc(t(s.anonymous ? 'py_sv_anon' : 'py_sv_named'))}</p>
    <div class="py-filters"><select id="rCls" aria-label="${esc(t('py_f_class'))}"><option value="">${esc(t('all_classes'))}</option>${classes.map(c => `<option${small(c) ? ' disabled' : ''}>${esc(c)}</option>`).join('')}</select>
      <button type="button" class="btn sm ghost" id="rXls">${icon('download', 15)} Excel</button></div>
    ${s.anonymous && classes.some(small) ? `<p class="small muted">${icon('lock', 13)} ${esc(t('py_small_groups', { n: MIN_GROUP }))}</p>` : ''}
    <div id="rBody"></div></div>`, 'wide');
  const paint = () => {
    const rows = cls.v ? all.filter(a => (a.class_name || '?') === cls.v) : all;
    $('rBody').innerHTML = s.questions.map((q, i) => {
      const got = rows.map(a => a.answers[i]).filter(x => x !== null && x !== undefined);
      let body = '';
      if (q.t === 'scale') {
        const avg = got.length ? (got.reduce((x, y) => x + y, 0) / got.length).toFixed(2) : '—';
        const counts = [1, 2, 3, 4, 5].map(n => got.filter(x => x === n).length);
        const perCls = !cls.v && classes.length > 1 ? classes.filter(c => !small(c)).map(c => {
          const g = all.filter(a => (a.class_name || '?') === c).map(a => a.answers[i]).filter(x => x !== null && x !== undefined);
          return [c, g.length ? g.reduce((x, y) => x + y, 0) / g.length : 0];
        }) : [];
        body = `<p class="py-avg">${esc(t('py_avg'))}: <b>${avg}</b> / 5</p>${counts.map((n, j) => bar(String(j + 1), n, Math.max(...counts))).join('')}
          ${perCls.length ? `<h4 class="py-h4">${esc(t('py_by_class'))}</h4>${perCls.map(([c, a]) => bar(c, +a.toFixed(2), 5)).join('')}` : ''}`;
      } else if (q.t === 'choice') {
        const counts = q.o.map((o, j) => got.filter(x => x === j).length);
        body = q.o.map((o, j) => bar(o, counts[j], Math.max(...counts), got.length ? ` · ${Math.round(counts[j] / got.length * 100)}%` : '')).join('');
      } else {
        const texts = rows.map(a => [a.answers[i], a]).filter(([x]) => x);
        body = texts.length ? `<ul class="py-texts">${texts.slice(0, 300).map(([x, a]) => `<li>${esc(x)}${!s.anonymous && a.student_name ? `<small class="muted"> — ${esc(a.student_name)}, ${esc(a.class_name || '')}</small>` : ''}</li>`).join('')}</ul>`
          : `<p class="muted small">—</p>`;
      }
      return `<div class="py-res-q"><h3 class="py-h3">${i + 1}. ${esc(q.q)} <small class="muted">(${got.length})</small></h3>${body}</div>`;
    }).join('');
  };
  $('rCls').onchange = (e) => setCls(e.target.value);
  $('rXls').onclick = () => {
    const head = ['#', t('py_f_class')].concat(s.anonymous ? [] : [t('py_name')]).concat(s.questions.map((q, i) => `${i + 1}. ${q.q}`));
    // anonymous: a class with fewer than MIN_GROUP answers is not named in the file either
    const rows = all.map((a, k) => [k + 1, small(a.class_name || '?') ? '—' : (a.class_name || '')].concat(s.anonymous ? [] : [a.student_name || ''])
      .concat(s.questions.map((q, i) => { const x = a.answers[i]; return x === null || x === undefined ? '' : q.t === 'choice' ? (q.o[x] ?? '') : x; })));
    downloadXlsx(`${s.title.replace(/[^\p{L}\p{N} _-]/gu, '').slice(0, 60) || 'survey'}.xlsx`, [{ name: t('py_results').slice(0, 30), rows: [head, ...rows], widths: [5, 10].concat(s.anonymous ? [] : [28]).concat(s.questions.map(() => 22)), title: s.title }]);
  };
  paint();
  return d;
}

/* ================= TOTALS (psychologist and admin) ================= */
async function viewStats() {
  $('view').innerHTML = `<div class="card skel" style="height:160px"></div>`;
  const { data, error } = await sb.rpc('psy_stats', {});
  if (!$('tabs').querySelector('a.on[href="#stats"]')) return;   // another tab was opened meanwhile
  if (error) { $('view').innerHTML = `<div class="card">${emptyState('chart', errText(error))}</div>`; return; }
  const st = data;
  const tile = (ic, k, v, c = '') => `<div class="card stat"><div class="ic ${c}">${icon(ic, 22)}</div><div><div class="k">${esc(t(k))}</div><div class="v">${v}</div></div></div>`;
  const bars = (obj, label) => { const rows = Object.entries(obj || {}).sort((a, b) => a[0].localeCompare(b[0], undefined, { numeric: true })); const max = Math.max(1, ...rows.map(r => r[1]));
    return rows.length ? rows.map(([k, n]) => `<div class="py-bar"><span class="py-bar-k">${esc(label(k))}</span><span class="py-bar-t"><i style="width:${Math.round(n / max * 100)}%"></i></span><b>${n}</b></div>`).join('') : `<p class="muted small">${esc(t('py_no_data'))}</p>`; };
  const mon = (k) => { const [y, m] = k.split('-'); return monShort(+m - 1) + ' ' + y.slice(2); };
  const me = STAFF.find(s => s.profile_id === ME.user.id);
  $('view').innerHTML = `<p class="muted small">${esc(t('py_k_period', { a: fmtD(st.from), b: fmtD(st.to) }))}</p>
    <div class="py-tiles">${tile('check', 'py_k_done', st.talks_done, 'green')}${tile('users', 'py_k_students', st.students_seen)}
      ${tile('calendar', 'py_k_booked', st.talks_booked, 'gold')}${tile('x', 'py_k_missed', st.talks_missed, st.talks_missed ? 'red' : '')}
      ${tile('chat', 'py_k_q', st.questions)}${tile('alert', 'py_k_q_open', st.questions_open, st.questions_open ? 'gold' : 'green')}
      ${tile('quiz', 'py_k_sv', st.surveys)}${tile('file', 'py_k_sv_ans', st.survey_answers)}
      ${st.referrals !== undefined ? tile('flag', 'py_k_refs', st.referrals) + tile('bell', 'py_k_refs_open', st.referrals_open, st.referrals_open ? 'gold' : 'green') : ''}
      ${st.watch_active !== undefined ? tile('user', 'py_k_parents', st.parent_requests) + tile('alert', 'py_k_watch', st.watch_active, st.watch_active ? 'gold' : '')
        + tile('users', 'py_k_groups', st.groups) + tile('check', 'py_k_group_came', st.group_attended, 'green') : ''}</div>
    <div class="py-two mt">
      <div class="card"><div class="card-h"><h2>${icon('chart', 18)} ${esc(t('py_k_months'))}</h2></div>${bars(st.by_month, mon)}</div>
      <div class="card"><div class="card-h"><h2>${icon('users', 18)} ${esc(t('py_k_grades'))}</h2></div>${bars(st.by_grade, (g) => t('py_grade_n', { g }))}</div>
    </div>
    <p class="muted small mt">${icon('lock', 13)} ${esc(t('py_k_private'))}</p>
    ${PSY && me ? `<form class="card py-card py-form mt" id="meF"><div class="card-h"><h2>${icon('user', 18)} ${esc(t('py_card_t'))}</h2></div>
      <p class="muted small">${esc(t('py_card_p'))}</p>
      <label>${esc(t('py_f_room'))}</label><input name="room" maxlength="80" value="${esc(me.room || '')}">
      <label>${esc(t('py_f_about'))}</label><textarea name="about" rows="3" maxlength="600">${esc(me.about || '')}</textarea>
      <div class="dlg-actions"><button class="btn" id="meOk">${esc(t('save'))}</button></div></form>` : ''}`;
  if ($('meF')) $('meF').onsubmit = (e) => { e.preventDefault(); const F = e.target.elements;
    act($('meOk'), async () => { const { error } = await sb.from('psy_staff').update({ room: F.room.value.trim() || null, about: F.about.value.trim() || null }).eq('profile_id', ME.user.id); if (error) throw error; }, t('saved')); };
}

/* ================= ADMIN: who is the psychologist ================= */
function viewStaff() {
  $('view').innerHTML = `<div class="card py-card"><div class="card-h"><h2>${icon('shield', 18)} ${esc(t('py_staff_t'))}</h2></div>
    <p class="muted small">${esc(t('py_staff_p'))}</p>
    ${STAFF.length ? STAFF.map(s => `<div class="py-row">${icon('user', 18)}<span><b>${esc(nameOf(s.profile_id))}</b><small class="muted">${esc(t('py_since', { d: fmtDate(s.created_at) }))}</small></span>
      <button type="button" class="btn sm danger" data-rm="${s.profile_id}">${esc(t('py_staff_rm'))}</button></div>`).join('') : `<p class="muted">${esc(t('py_none_yet'))}</p>`}
    <label class="mt">${esc(t('py_staff_add'))}</label><input id="sQ" type="search" placeholder="${esc(t('py_staff_ph'))}" autocomplete="off"><div class="py-res" id="sRes"></div></div>`;
  $('view').querySelectorAll('[data-rm]').forEach(x => { x.onclick = async () => {
    if (!(await ask(t('py_staff_rm_q', { x: nameOf(x.dataset.rm) }), { danger: true }))) return;
    act(x, async () => { const { error } = await sb.from('psy_staff').delete().eq('profile_id', x.dataset.rm); if (error) throw error; }, t('saved'));
  }; });
  let teachers = null;
  $('sQ').oninput = async (e) => {
    const q = norm(e.target.value);
    if (q.length < 2) { $('sRes').innerHTML = ''; return; }
    if (!teachers) { const { data } = await sb.rpc('people').select('id, full_name, role').order('full_name'); teachers = (data || []).filter(x => x.role === 'teacher' || x.role === 'admin'); }
    const list = teachers.filter(x => norm(x.full_name).includes(q) && !STAFF.some(s => s.profile_id === x.id)).slice(0, 10);
    $('sRes').innerHTML = list.map(x => `<button type="button" data-add="${x.id}"><b>${esc(x.full_name)}</b></button>`).join('') || `<p class="small muted">${esc(t('py_nobody'))}</p>`;
    $('sRes').querySelectorAll('[data-add]').forEach(b => { b.onclick = () => act(b, async () => {
      const { error } = await sb.from('psy_staff').insert({ profile_id: b.dataset.add, added_by: ME.user.id }); if (error) throw error;
    }, t('py_staff_added')); });
  };
}
