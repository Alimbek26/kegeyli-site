// Recommendation letter desk (letters.html, sql/45 on top of uni_letters from sql/27).
// Labels in letters-i18n.js (prefix lt_), styles in letters.css (prefix lt-).
// Student: asks a teacher (4-step form with a "brag sheet"), follows each step; never sees the letter itself.
// Teacher: requests sent to them, what the student shared, an outline, upload → the page stamps the letter number on
//   every page and a QR code on the last page (pdf-lib), saves its SHA-256, then the public page verify/letter/ checks it.
// Counsellor (admin or the class's head teacher): every letter of their students as a board or a table, reminders,
//   withdraw/restore, Excel.
const $ = (id) => document.getElementById(id);
const PDFLIB_URL = 'https://cdn.jsdelivr.net/npm/pdf-lib@1.17.1/+esm';
const VERIFY_URL = 'https://kegeyliqm.uz/verify/letter/?c=';
const SCHOOL_EN = 'Kegeyli District Specialized School';
const STEPS = ['requested', 'accepted', 'written', 'sent'];
const OPEN_ST = ['requested', 'accepted'];
let ME = null, STAFF = false, ADMIN = false, COUNSEL = false, MY_SID = null;
let LETTERS = [], RECS = [], TEACH = {}, STUDENTS = {}, LCLS = {}, MYAPPS = [], UNIS = {}, LOAD = null;
const KIND_IC = { teacher: 'user', counselor: 'star', transcript: 'file', school_report: 'quiz' };
const kindOf = (x) => x.kind || 'teacher';
// a small label for documents that are not ordinary teacher letters
const kindTag = (x, always) => (kindOf(x) === 'teacher' && !always ? '' : `<span class="lt-kind lt-kind-${kindOf(x)}">${icon(KIND_IC[kindOf(x)], 12)} ${esc(t('lt_kind_' + kindOf(x)))}</span>`);
const BF = (() => { try { return JSON.parse(sessionStorage.getItem('lt-board') || '{}'); } catch { return {}; } })();

const st = (x) => (x.revoked_at ? 'withdrawn' : x.status);
const tName = (id) => TEACH[id]?.full_name || '—';
const tJob = (id) => TEACH[id]?.subject || TEACH[id]?.job_title || '';
const sName = (sid) => nameCase(STUDENTS[sid]?.full_name || (sid === MY_SID ? ME?.profile?.full_name : '') || '—');
const sClass = (sid) => LCLS[STUDENTS[sid]?.current_class_id]?.name || '';
const fmtCode = (c) => String(c || '').replace(/(.{4})(?=.)/g, '$1-');
const daysTo = (d) => (d ? Math.round((new Date(d + 'T00:00:00') - new Date(localDay() + 'T00:00:00')) / 86400000) : null);
const rpc = async (name, args) => { const { data, error } = await sb.rpc(name, args); if (error) throw error; return data; };
const mine = (x) => x.teacher_id === ME.user.id;
// search key: lower case, no accents or apostrophes, Cyrillic and Latin both kept
const normName = (v) => String(v || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[‘’'ʻʼ`ı]/g, (c) => (c === 'ı' ? 'i' : '')).replace(/\s+/g, ' ').trim();

function errText(e) {
  const m = String(e?.message || e || '');
  const map = [['already asked this teacher', 'lt_e_twice'], ['due date is in the past', 'lt_e_past'], ['short reason', 'lt_e_reason'],
    ['only the teacher or the counsellor', 'lt_e_rights'], ['only the counsellor', 'lt_e_rights'], ['Only the teacher can answer', 'lt_e_rights'],
    ['cannot change the student', 'lt_e_rights'], ['row-level security', 'lt_e_rights'], ['is withdrawn', 'lt_e_withdrawn'],
    ['cannot go back', 'lt_e_back'], ['withdraw it instead', 'lt_e_issued'], ['already reminded today', 'lt_e_today'],
    ['does not exist', 'lt_e_setup'], ['Could not find the function', 'lt_e_setup']];
  const hit = map.find(([k]) => m.includes(k));
  return hit ? t(hit[1]) : niceError(e);
}
function flushTelegram() {
  sb.auth.getSession().then(({ data }) => { const tok = data.session?.access_token; if (tok) fetch(SUPABASE_URL + '/functions/v1/notify', { method: 'POST', body: JSON.stringify({ action: 'flush' }), headers: { Authorization: 'Bearer ' + tok, apikey: SUPABASE_KEY, 'Content-Type': 'application/json' } }).catch(() => {}); });
}
function dlg(html, cls = '') {
  const d = document.createElement('dialog');
  d.className = 'lt-dlg ' + cls;
  d.innerHTML = html;
  document.body.appendChild(d);
  d.addEventListener('close', () => d.remove());
  let from = null;   // selecting text and letting go outside the window must not close it
  d.addEventListener('pointerdown', (e) => { from = e.target; });
  d.addEventListener('click', (e) => { if ((e.target === d && from === d) || e.target.closest('[data-close]')) d.close(); });
  d.showModal();
  return d;
}
function askText(label, { required = false, value = '' } = {}) {
  return new Promise((resolve) => {
    const d = document.createElement('dialog'); d.className = 'ask ask-form';
    d.innerHTML = `<form novalidate><label for="ltx">${esc(label)}</label><textarea id="ltx" rows="3" maxlength="300">${esc(value)}</textarea>
      <p class="err" hidden></p>
      <div class="ask-btns"><button type="button" class="btn ghost" value="0">${esc(t('cancel'))}</button><button type="submit" class="btn">${esc(t('save'))}</button></div></form>`;
    document.body.appendChild(d); d.showModal();
    const end = (v) => { d.close(); d.remove(); resolve(v); };
    d.querySelector('[value="0"]').onclick = () => end(null);
    d.addEventListener('cancel', (e) => { e.preventDefault(); end(null); });
    d.querySelector('form').onsubmit = (e) => {
      e.preventDefault();
      const v = d.querySelector('#ltx').value.trim();
      if (required && v.length < 3) { const er = d.querySelector('.err'); er.textContent = t('lt_e_reason'); er.hidden = false; return; }
      end(v);
    };
    d.querySelector('#ltx').focus();
  });
}
async function act(btn, fn, okMsg) {
  if (btn) btn.disabled = true;
  try { await fn(); if (okMsg) toast(okMsg); flushTelegram(); await reload(); return true; }
  catch (e) { toast(errText(e), 'err'); return false; }
  finally { if (btn) btn.disabled = false; }
}

/* ---------------- start ---------------- */
(async () => {
  ME = await getMe();
  if (!ME) return location.replace('index.html');
  if (!isMember(ME.profile) || !requireFeature('universities')) return location.replace('dashboard.html');
  fillUser(ME.profile, ME.user);
  $('nav').innerHTML = navHtml('lt_title', ME.profile);
  STAFF = isStaff(ME.profile); ADMIN = ME.profile.role === 'admin';
  if (STAFF) {
    COUNSEL = ADMIN || ((await sb.from('teacher_classes').select('class_id').eq('profile_id', ME.user.id).eq('role', 'head')).data || []).length > 0;
  } else {
    const { data } = await sb.rpc('my_student_id'); MY_SID = data || null;
  }
  await load();
  window.addEventListener('hashchange', route);
  route();
})();

async function load() {
  const [l, r] = await Promise.all([
    fetchAll(() => sb.from('uni_letters').select('*').order('created_at', { ascending: false }).order('id', { ascending: false })),
    RECS.length ? { data: RECS } : sb.rpc('uni_recommenders')
  ]);
  if (l.error) { $('view').innerHTML = `<div class="card">${emptyState('x', errText(l.error))}</div>`; LETTERS = []; return; }
  LETTERS = l.data || []; RECS = r.data || [];
  TEACH = Object.fromEntries(RECS.map(x => [x.id, x]));
  if (STAFF) {
    const [s, c] = await Promise.all([
      fetchAll(() => sb.from('students').select('id, full_name, current_class_id, status').order('full_name').order('id')),
      sb.from('classes').select('id, name, grade, year_id')
    ]);
    STUDENTS = Object.fromEntries((s.data || []).map(x => [x.id, x]));
    LCLS = Object.fromEntries((c.data || []).map(x => [x.id, x]));
  } else if (MY_SID) {
    STUDENTS[MY_SID] = { id: MY_SID, full_name: ME.profile.full_name };
    const [a, u] = await Promise.all([sb.from('uni_applications').select('*').eq('student_id', MY_SID).order('deadline', { ascending: true, nullsFirst: false }),
      sb.from('universities').select('id, name, country')]);
    MYAPPS = (a.data || []).filter(x => !['rejected', 'withdrawn'].includes(x.stage));
    UNIS = Object.fromEntries((u.data || []).map(x => [x.id, x]));
  }
}
async function reload() { await load(); route(); }

/* ---------------- routing ---------------- */
function tabsFor() {
  if (!STAFF) return ['mine', 'guide'];
  return COUNSEL ? ['board', 'inbox', 'report', 'guide'] : ['inbox', 'guide'];
}
function route() {
  const tabs = tabsFor();
  const h = location.hash.slice(1);
  const openId = /^l\d+$/.test(h) ? +h.slice(1) : null;
  const tab = tabs.includes(h) ? h : (openId && !STAFF ? 'mine' : openId && LETTERS.find(x => x.id === openId && mine(x)) ? 'inbox' : tabs[0]);
  const inboxWait = LETTERS.filter(x => mine(x) && x.status === 'requested' && !x.revoked_at).length;
  $('tabs').innerHTML = tabs.map(k => `<a href="#${k}" class="${k === tab ? 'on' : ''}"${k === tab ? ' aria-current="page"' : ''}>${esc(t('lt_tab_' + k))}${k === 'inbox' && inboxWait ? ` <b class="lt-count">${inboxWait}</b>` : ''}</a>`).join('');
  $('sub').textContent = t(!STAFF ? 'lt_sub_student' : COUNSEL ? 'lt_sub_counsel' : 'lt_sub_teacher');
  $('acts').innerHTML = '';
  ({ mine: viewMine, inbox: viewInbox, board: viewBoard, report: viewReport, guide: viewGuide })[tab]();
  if (openId) {
    if (STAFF && LETTERS.some(x => x.id === openId)) openLetter(openId);
    else { const el = document.querySelector(`[data-card="${openId}"]`); if (el) { el.classList.add('lt-flash'); el.scrollIntoView({ block: 'center', behavior: 'smooth' }); } }
    history.replaceState(null, '', '#' + tab);
  }
}

/* ---------------- small parts ---------------- */
function pill(x) { const s = st(x); return `<span class="lt-pill lt-p-${s}">${esc(t('lt_st_' + s))}</span>`; }
function dueChip(x) {
  if (!x.due_date) return '';
  const n = daysTo(x.due_date), open = OPEN_ST.includes(x.status) && !x.revoked_at;
  const cls = !open ? 'soft' : n < 0 || n <= 3 ? 'red' : n <= 7 ? 'gold' : 'soft';
  const txt = !open ? fmtDate(x.due_date) : n < 0 ? t('lt_late', { n: -n }) : n === 0 ? t('lt_today') : t('lt_days_left', { n });
  return `<span class="lt-due lt-due-${cls}" title="${esc(t('lt_due'))}: ${esc(fmtDate(x.due_date))}">${icon('clock', 13)} ${esc(txt)}</span>`;
}
function stepper(x) {
  const s = st(x);
  if (s === 'declined' || s === 'withdrawn') return `<div class="lt-stop lt-stop-${s}">${icon(s === 'declined' ? 'x' : 'alert', 16)} ${esc(t('lt_st_' + s))}${x.revoked_at ? ' · ' + esc(fmtDate(x.revoked_at)) : ''}</div>`;
  const at = STEPS.indexOf(x.status);
  return `<ol class="lt-steps" aria-label="${esc(t('lt_status'))}">${STEPS.map((k, i) => `<li class="${i < at ? 'done' : i === at ? 'now' : ''}">
    <span class="lt-dot">${i < at || (i === at && i === 3) ? icon('check', 12) : i + 1}</span><span class="lt-sl">${esc(t('lt_step_' + k))}</span></li>`).join('')}</ol>`;
}
function forText(x) {
  return x.universities ? `<p class="lt-for">${icon('globe', 14)} <span><small>${esc(t('lt_for'))}:</small> ${esc(x.universities)}</span></p>` : '';
}
function tiles(list) {
  const today = localDay();
  const k = {
    waiting: list.filter(x => x.status === 'requested' && !x.revoked_at).length,
    writing: list.filter(x => x.status === 'accepted' && !x.revoked_at).length,
    overdue: list.filter(x => OPEN_ST.includes(x.status) && !x.revoked_at && x.due_date && x.due_date < today).length,
    ready: list.filter(x => x.status === 'written' && !x.revoked_at).length,
    sent: list.filter(x => x.status === 'sent' && !x.revoked_at).length,
    checks: list.reduce((s, x) => s + (x.verify_count || 0), 0)
  };
  const T = [['waiting', 'send', ''], ['writing', 'edit', ''], ['overdue', 'alert', k.overdue ? 'red' : ''], ['ready', 'file', 'green'], ['sent', 'check', 'green'], ['checks', 'shield', '']];
  return `<div class="lt-tiles">${T.map(([key, ic, c]) => `<div class="lt-tile ${c}"><span class="lt-tile-ic">${icon(ic, 18)}</span><b>${k[key]}</b><small>${esc(t('lt_k_' + key))}</small></div>`).join('')}</div>`;
}

/* ---------------- student: my letters ---------------- */
function viewMine() {
  if (!MY_SID) { $('view').innerHTML = `<div class="card">${emptyState('lock', t('lt_not_linked'))}</div>`; return; }
  $('acts').innerHTML = `<button type="button" class="btn" id="aAsk">${icon('send', 16)} ${esc(t('lt_ask'))}</button>`;
  $('aAsk').onclick = () => askWizard(MY_SID);
  const list = LETTERS.filter(x => x.student_id === MY_SID);
  $('view').innerHTML = `<p class="lt-lock">${icon('lock', 15)} ${esc(t('lt_private_student'))}</p>` + checklist(list) +
    (list.length ? `<div class="lt-grid">${list.map(studentCard).join('')}</div>`
      : `<div class="card lt-empty">${emptyState('send', t('lt_none_mine'))}<button type="button" class="btn" id="aAsk2">${icon('send', 16)} ${esc(t('lt_ask'))}</button></div>`);
  if ($('aAsk2')) $('aAsk2').onclick = () => askWizard(MY_SID);
  $('view').querySelectorAll('[data-edit]').forEach(b => b.onclick = () => askWizard(MY_SID, LETTERS.find(x => x.id === +b.dataset.edit)));
  $('view').querySelectorAll('[data-cancel]').forEach(b => b.onclick = async () => {
    if (!(await ask(t('lt_cancel_q'), { danger: true }))) return;
    act(b, async () => { const { error } = await sb.from('uni_letters').delete().eq('id', +b.dataset.cancel); if (error) throw error; });
  });
}
// my universities: how many letters are linked to each, and how many are ready
function checklist(list) {
  if (!MYAPPS.length) return '';
  const ok = (x) => ['written', 'sent'].includes(x.status) && !x.revoked_at;
  return `<details class="card lt-ck" open><summary>${icon('globe', 16)} ${esc(t('lt_ck_h'))}</summary><ul>${MYAPPS.map(a => {
      const ls = list.filter(x => (x.application_ids || []).includes(a.id) && x.status !== 'declined' && !x.revoked_at);
      const r = ls.filter(ok).length, n = daysTo(a.deadline);
      return `<li class="${ls.length && r === ls.length ? 'done' : ''}"><span><b>${esc(UNIS[a.university_id]?.name || '—')}</b>${a.deadline ? `<small>${icon('clock', 11)} ${esc(fmtDate(a.deadline))}${n != null && n >= 0 && n <= 30 ? ' · ' + esc(t('lt_days_left', { n })) : ''}</small>` : ''}</span>
        <em>${ls.length ? esc(t('lt_ck_ready', { a: r, b: ls.length })) : esc(t('lt_ck_none'))}</em></li>`; }).join('')}</ul>
    <p class="muted small">${icon('star', 13)} ${esc(t('lt_ck_tip'))}</p></details>`;
}
function studentCard(x) {
  const s = st(x), job = tJob(x.teacher_id);
  const ready = ['written', 'sent'].includes(s);
  return `<article class="card lt-card lt-s-${s}" data-card="${x.id}">
    <header class="lt-card-h">${avatarHtml({ full_name: tName(x.teacher_id) }, 'lt-av')}
      <span class="lt-who"><b>${esc(tName(x.teacher_id))}</b>${job ? `<small>${esc(job)}</small>` : ''}</span>${pill(x)}</header>
    ${kindTag(x)}
    ${stepper(x)}
    <div class="lt-meta">${dueChip(x)}${x.letter_no ? `<span class="lt-no">${esc(x.letter_no)}</span>` : ''}</div>
    ${forText(x)}
    ${x.teacher_note ? `<p class="lt-note">${icon('chat', 14)} <span><small>${esc(t('lt_teacher_note'))}:</small> ${esc(x.teacher_note)}</span></p>` : ''}
    ${s === 'sent' ? `<p class="lt-thanks">💌 ${esc(t('lt_thanks'))}</p>` : ''}
    ${ready ? `<p class="lt-ready">${icon('shield', 15)} <span>${esc(t('lt_ready_student'))}${x.verify_count ? ` <small>· ${esc(t('lt_checked_n', { n: x.verify_count }))}</small>` : ''}</span></p>` : ''}
    ${x.status === 'requested' && !x.revoked_at ? `<footer class="lt-card-f"><button type="button" class="btn ghost sm" data-edit="${x.id}">${icon('edit', 14)} ${esc(t('lt_edit_req'))}</button>
      <button type="button" class="btn ghost sm lt-danger" data-cancel="${x.id}">${icon('x', 14)} ${esc(t('lt_cancel_req'))}</button></footer>` : ''}
  </article>`;
}

/* ---------------- the request form (student, or a counsellor for a student) ---------------- */
const BRAG = [['achievements', 4], ['strengths', 3], ['story', 3], ['goals', 3], ['extra', 2]];
function askWizard(sid, edit = null) {
  const forStudent = !sid;   // counsellor: choose the student first
  const S = { sid, kind: edit?.kind || 'teacher', teacher: edit?.teacher_id || '', apps: new Set(edit?.application_ids || []), step: 0 };
  if (!LOAD) sb.rpc('letter_teacher_load').then(({ data }) => { LOAD = Object.fromEntries((data || []).map(r => [r.teacher_id, r.open])); if (d.open) drawTeachers(); });
  const b = edit?.brag || {};
  const steps = ['lt_ask_s1', 'lt_ask_s2', 'lt_ask_s3', 'lt_ask_s4'];
  // editing: the saved text already holds the ticked universities, and unisText() adds them again: show only the others
  let others0 = `, ${edit?.universities || ''}, `;
  if (edit) MYAPPS.filter(a => S.apps.has(a.id)).map(a => UNIS[a.university_id]?.name).filter(Boolean).forEach(n => { while (others0.includes(`, ${n}, `)) others0 = others0.replace(`, ${n}, `, ', '); });
  others0 = others0.replace(/^[,\s]+|[,\s]+$/g, '');
  const d = dlg(`<form novalidate class="lt-wiz">
    <div class="lt-dlg-h"><h2>${icon('send', 18)} ${esc(t(edit ? 'lt_edit_req' : forStudent ? 'lt_new_for' : 'lt_ask_h'))}</h2><button type="button" class="iconbtn" data-close aria-label="${esc(t('cancel'))}">${icon('x', 18)}</button></div>
    <ol class="lt-wsteps">${steps.map((k, i) => `<li data-ws="${i}"><span>${i + 1}</span>${esc(t(k))}</li>`).join('')}</ol>
    <section data-pane="0">
      ${forStudent ? `<label class="lt-lbl" for="wSq">${esc(t('lt_student'))}</label><input type="search" id="wSq" placeholder="${esc(t('lt_find_student'))}" autocomplete="off"><div class="lt-pick" id="wSl"></div>` : ''}
      <label class="lt-lbl">${esc(t('lt_kind_q'))}</label>
      <div class="lt-kinds" id="wK">${LD.KINDS.map(k => `<button type="button" data-k="${k}" class="${S.kind === k ? 'on' : ''}" ${edit ? 'disabled' : ''}>${icon(KIND_IC[k], 16)} ${esc(t('lt_kind_' + k))}</button>`).join('')}</div>
      <p class="lt-tip" id="wKt">${icon('star', 15)} ${esc(t('lt_teacher_tip'))}</p>
      <input type="search" id="wTq" placeholder="${esc(t('lt_find_teacher'))}" autocomplete="off" ${edit ? 'disabled' : ''}>
      <div class="lt-teachers" id="wTl"></div>
    </section>
    <section data-pane="1" hidden>
      <p class="lt-tip">${icon('globe', 15)} ${esc(t('lt_apps_tip'))}</p>
      <div class="lt-apps" id="wApps"></div>
      <label class="lt-lbl" for="wU">${esc(t('lt_unis_text'))}</label><input id="wU" maxlength="600" value="${esc(others0)}">
      <label class="lt-lbl" for="wD">${esc(t('lt_due'))}</label>
      <div class="lt-due-row"><input id="wD" type="date" min="${localDay()}" value="${esc(edit?.due_date || '')}"><button type="button" class="btn ghost sm" id="wDs" hidden></button></div>
      <p class="muted small">${esc(t('lt_due_tip'))}</p>
    </section>
    <section data-pane="2" hidden>
      <label class="lt-lbl" for="wR">${esc(t('lt_rel'))}</label><input id="wR" maxlength="300" placeholder="${esc(t('lt_rel_ph'))}" value="${esc(edit?.relationship || '')}">
      ${BRAG.map(([k, rows]) => `<label class="lt-lbl" for="wb_${k}">${esc(t('lt_b_' + k))}</label><textarea id="wb_${k}" rows="${rows}" maxlength="1500" placeholder="${esc(TR['lt_b_' + k + '_ph'] ? t('lt_b_' + k + '_ph') : '')}">${esc(b[k] || '')}</textarea>`).join('')}
    </section>
    <section data-pane="3" hidden><div id="wSum"></div>
      <label class="lt-check"><input type="checkbox" id="wW" ${edit && edit.waived === false ? '' : 'checked'}> <span>${esc(t('lt_waive'))}</span></label></section>
    <p class="err" hidden></p>
    <div class="lt-dlg-f"><button type="button" class="btn ghost" id="wBack">${icon('arrowLeft', 15)} ${esc(t('lt_back'))}</button>
      <button type="button" class="btn" id="wNext">${esc(t('lt_next'))} ${icon('arrowRight', 15)}</button>
      <button type="submit" class="btn" id="wSend" hidden>${icon('send', 15)} ${esc(t(edit ? 'save' : 'lt_send_req'))}</button></div>
  </form>`, 'lt-wide');
  const q = (s) => d.querySelector(s), err = q('.err');
  const draft = edit ? null : keepDraft('letter-req-' + (sid || 'c'), ['wU', 'wR', ...BRAG.map(([k]) => 'wb_' + k)], q('[data-pane="2"]'));
  const showErr = (m) => { err.textContent = m; err.hidden = !m; };

  // students (counsellor)
  const drawStudents = () => {
    const box = q('#wSl'); if (!box) return;
    const nq = normName(q('#wSq').value);
    const list = Object.values(STUDENTS).filter(s => s.status === 'studying' && (!nq || normName(s.full_name).includes(nq)))
      .sort((a, b2) => (LCLS[b2.current_class_id]?.grade || 0) - (LCLS[a.current_class_id]?.grade || 0) || a.full_name.localeCompare(b2.full_name)).slice(0, 40);
    box.innerHTML = list.map(s => `<button type="button" class="lt-chip ${S.sid === s.id ? 'on' : ''}" data-sid="${s.id}">${esc(nameCase(s.full_name))} <small>${esc(sClass(s.id))}</small></button>`).join('');
    box.querySelectorAll('[data-sid]').forEach(x => x.onclick = () => { S.sid = x.dataset.sid; S.apps.clear(); S.teacher = ''; drawStudents(); drawTeachers(); });
  };
  // teachers
  const drawTeachers = () => {
    const nq = normName(q('#wTq').value);
    const taken = new Set(LETTERS.filter(x => x.student_id === S.sid && kindOf(x) === S.kind && OPEN_ST.includes(x.status) && x.id !== edit?.id).map(x => x.teacher_id));
    const list = RECS.filter(r => !nq || normName(r.full_name + ' ' + (r.subject || '') + ' ' + (r.job_title || '')).includes(nq));
    q('#wTl').innerHTML = list.map(r => `<button type="button" class="lt-tcard ${S.teacher === r.id ? 'on' : ''}" data-tid="${r.id}" ${taken.has(r.id) || edit ? 'disabled' : ''}>
      ${avatarHtml({ full_name: r.full_name }, 'lt-av sm')}<span><b>${esc(r.full_name)}</b><small>${esc(taken.has(r.id) ? t('lt_already_asked') : r.subject || r.job_title || '')}</small>${LOAD?.[r.id] ? `<small class="lt-load-n ${LOAD[r.id] >= 5 ? 'busy' : ''}">${esc(t('lt_open_n', { n: LOAD[r.id] }))}</small>` : ''}</span>
      ${S.teacher === r.id ? `<i>${icon('check', 16)}</i>` : ''}</button>`).join('') || `<p class="muted">—</p>`;
    q('#wTl').querySelectorAll('[data-tid]').forEach(x => x.onclick = () => { S.teacher = x.dataset.tid; drawTeachers(); if ((LOAD?.[S.teacher] || 0) >= 5) toast(t('lt_busy'), 'err'); });
  };
  // applications: the student's own list, or (counsellor) the chosen student's list
  const COUNSEL_APPS = [];
  const appsOf = () => (forStudent ? COUNSEL_APPS : MYAPPS);
  const drawApps = () => {
    const apps = appsOf();
    q('#wApps').innerHTML = apps.length ? apps.map(a => `<label class="lt-app ${S.apps.has(a.id) ? 'on' : ''}"><input type="checkbox" data-aid="${a.id}" ${S.apps.has(a.id) ? 'checked' : ''}>
        <span><b>${esc(UNIS[a.university_id]?.name || '—')}</b><small>${esc([a.program, UNIS[a.university_id]?.country].filter(Boolean).join(' · '))}</small></span>
        ${a.deadline ? `<span class="lt-due lt-due-soft">${icon('clock', 12)} ${esc(fmtDate(a.deadline))}</span>` : ''}</label>`).join('')
      : `<p class="muted">${esc(t('lt_no_apps'))}${forStudent ? '' : ` <a href="universities.html#mine">${esc(t('lt_open_unis'))}</a>`}</p>`;
    q('#wApps').querySelectorAll('[data-aid]').forEach(c => c.onchange = () => { const id = +c.dataset.aid; c.checked ? S.apps.add(id) : S.apps.delete(id); c.closest('.lt-app').classList.toggle('on', c.checked); suggest(); });
    suggest();
  };
  const suggest = () => {
    const first = appsOf().filter(a => S.apps.has(a.id) && a.deadline).map(a => a.deadline).sort()[0];
    const btn = q('#wDs');
    if (!first) { btn.hidden = true; return; }
    const dt = new Date(first + 'T00:00:00'); dt.setDate(dt.getDate() - 14);
    const sug = dt.getFullYear() + '-' + String(dt.getMonth() + 1).padStart(2, '0') + '-' + String(dt.getDate()).padStart(2, '0');
    const use = sug < localDay() ? localDay() : sug;
    btn.hidden = false; btn.innerHTML = `${icon('star', 13)} ${esc(t('lt_due_use'))}: ${esc(fmtDate(use))}`;
    btn.onclick = () => { q('#wD').value = use; };
  };
  const brag = () => Object.fromEntries(BRAG.map(([k]) => [k, q('#wb_' + k).value.trim()]).filter(([, v]) => v));
  const unisText = () => {
    const picked = appsOf().filter(a => S.apps.has(a.id)).map(a => UNIS[a.university_id]?.name).filter(Boolean);
    const extra = q('#wU').value.trim();
    return [...new Set([...picked, ...(extra ? [extra] : [])])].join(', ').slice(0, 600);
  };
  const summary = () => {
    const bg = brag();
    q('#wSum').innerHTML = `<dl class="lt-dl">
      ${forStudent ? `<dt>${esc(t('lt_student'))}</dt><dd>${esc(sName(S.sid))} ${sClass(S.sid) ? `<small>${esc(sClass(S.sid))}</small>` : ''}</dd>` : ''}
      <dt>${esc(t('lt_kind_q'))}</dt><dd>${esc(t('lt_kind_' + S.kind))}</dd>
      <dt>${esc(t('lt_teacher'))}</dt><dd>${esc(tName(S.teacher))}</dd>
      <dt>${esc(t('lt_for'))}</dt><dd>${esc(unisText() || '—')}</dd>
      <dt>${esc(t('lt_due'))}</dt><dd>${esc(q('#wD').value ? fmtDate(q('#wD').value) : '—')}</dd>
      <dt>${esc(t('lt_rel'))}</dt><dd>${esc(q('#wR').value.trim() || '—')}</dd>
      ${BRAG.filter(([k]) => bg[k]).map(([k]) => `<dt>${esc(t('lt_b_' + k))}</dt><dd class="lt-pre">${esc(bg[k])}</dd>`).join('')}</dl>`;
  };
  const check = (i) => {
    if (i === 0 && (!S.sid || !S.teacher)) return t(!S.sid ? 'lt_find_student' : 'lt_choose_teacher');
    if (i === 1 && !unisText()) return t('lt_need_unis');
    if (i === 1 && q('#wD').value && q('#wD').value < localDay()) return t('lt_e_past');
    if (i === 2 && !q('#wR').value.trim() && !Object.keys(brag()).length) return t('lt_need_more');
    return '';
  };
  const go = (i) => {
    S.step = i; showErr('');
    d.querySelectorAll('[data-pane]').forEach(p => { p.hidden = +p.dataset.pane !== i; });
    d.querySelectorAll('[data-ws]').forEach(li => { const k = +li.dataset.ws; li.className = k < i ? 'done' : k === i ? 'now' : ''; });
    q('#wBack').style.visibility = i ? 'visible' : 'hidden';
    q('#wNext').hidden = i === 3; q('#wSend').hidden = i !== 3;
    if (i === 1) { if (forStudent) MYAPPS_FOR(S.sid).then(drawApps); else drawApps(); }
    if (i === 3) summary();
    d.querySelector('.lt-dlg-h').scrollIntoView({ block: 'nearest' });
  };
  // a counsellor reads the chosen student's applications (RLS allows it)
  const MYAPPS_FOR = async (s) => {
    const [a, u] = await Promise.all([sb.from('uni_applications').select('*').eq('student_id', s).order('deadline', { ascending: true, nullsFirst: false }),
      Object.keys(UNIS).length ? { data: null } : sb.from('universities').select('id, name, country')]);
    if (u.data) UNIS = Object.fromEntries(u.data.map(x => [x.id, x]));
    COUNSEL_APPS.length = 0; COUNSEL_APPS.push(...(a.data || []).filter(x => !['rejected', 'withdrawn'].includes(x.stage)));
  };

  q('#wNext').onclick = () => { const m = check(S.step); if (m) return showErr(m); go(S.step + 1); };
  q('#wBack').onclick = () => go(Math.max(0, S.step - 1));
  q('#wTq').oninput = drawTeachers;
  if (q('#wSq')) q('#wSq').oninput = drawStudents;
  q('form').onsubmit = async (e) => {
    e.preventDefault();
    for (const i of [0, 1, 2]) { const m = check(i); if (m) { go(i); return showErr(m); } }
    const row = { universities: unisText() || null, due_date: q('#wD').value || null, relationship: q('#wR').value.trim() || null,
      brag: brag(), application_ids: [...S.apps], waived: q('#wW').checked };
    const btn = q('#wSend'); btn.disabled = true;
    const { error } = edit ? await sb.from('uni_letters').update(row).eq('id', edit.id)
      : await sb.from('uni_letters').insert({ ...row, student_id: S.sid, teacher_id: S.teacher, kind: S.kind });
    btn.disabled = false;
    if (error) return showErr(errText(error));
    if (draft) draft.clear();
    d.close(); toast(t(edit ? 'saved' : 'lt_sent_ok')); flushTelegram(); await reload();
  };
  d.querySelectorAll('[data-k]').forEach(b => b.onclick = () => {
    S.kind = b.dataset.k; S.teacher = '';
    d.querySelectorAll('[data-k]').forEach(x => x.classList.toggle('on', x === b));
    q('#wKt').innerHTML = `${icon('star', 15)} ${esc(t(S.kind === 'teacher' ? 'lt_teacher_tip' : 'lt_kind_tip'))}`;
    drawTeachers();
  });
  drawStudents(); drawTeachers(); go(0);
}

/* ---------------- teacher: requests sent to me ---------------- */
function viewInbox() {
  const list = LETTERS.filter(mine);
  const dueOpen = list.filter(x => OPEN_ST.includes(x.status) && !x.revoked_at && x.due_date);
  $('acts').innerHTML = dueOpen.length ? `<button type="button" class="btn ghost sm" id="aIcs">${icon('calendar', 16)} ${esc(t('lt_ics_btn'))}</button>` : '';
  if (dueOpen.length) $('aIcs').onclick = () => LB.ics(dueOpen);
  const groups = [
    ['lt_g_answer', list.filter(x => x.status === 'requested' && !x.revoked_at)],
    ['lt_g_writing', list.filter(x => x.status === 'accepted' && !x.revoked_at)],
    ['lt_g_done', list.filter(x => ['written', 'sent'].includes(x.status) && !x.revoked_at)],
    ['lt_g_other', list.filter(x => x.status === 'declined' || x.revoked_at)]
  ];
  $('view').innerHTML = (list.length ? tiles(list) : '') + (list.length
    ? groups.filter(([, g]) => g.length).map(([k, g]) => `<h3 class="lt-h3">${esc(t(k))} <span class="muted">${g.length}</span></h3>
        <div class="lt-rows">${g.sort((a, b) => (a.due_date || '9') < (b.due_date || '9') ? -1 : 1).map(rowHtml).join('')}</div>`).join('')
    : `<div class="card">${emptyState('send', t('lt_none_inbox'))}</div>`) +
    `<p class="muted small lt-foot">${icon('lock', 13)} ${esc(t('lt_privacy'))}</p>`;
  bindOpen($('view'));
}
function rowHtml(x) {
  return `<button type="button" class="lt-row lt-s-${st(x)}" data-open="${x.id}" data-card="${x.id}">
    ${avatarHtml({ full_name: sName(x.student_id) }, 'lt-av')}
    <span class="lt-who"><b>${esc(sName(x.student_id))}</b><small>${esc([sClass(x.student_id), x.universities].filter(Boolean).join(' · '))}</small></span>
    ${kindTag(x)}${dueChip(x)}${pill(x)}${icon('arrowRight', 16)}</button>`;
}
function bindOpen(root) { root.querySelectorAll('[data-open]').forEach(b => { b.onclick = () => openLetter(+b.dataset.open);
  if (b.tagName === 'TR') b.onkeydown = (e) => { if (e.key === 'Enter') openLetter(+b.dataset.open); }; }); }

/* ---------------- counsellor: every letter ---------------- */
function viewBoard() {
  $('acts').innerHTML = `<button type="button" class="btn ghost sm" id="aXl">${icon('download', 16)} ${esc(t('lt_excel'))}</button>
    <button type="button" class="btn ghost sm" id="aBx">${icon('upload', 16)} ${esc(t('lt_b_btn'))}</button>
    <button type="button" class="btn sm" id="aNew">${icon('plus', 16)} ${esc(t('lt_new_for'))}</button>`;
  $('aNew').onclick = () => askWizard(null);
  $('aBx').onclick = () => LB.fromExcel();
  $('aXl').onclick = exportXlsx;
  const all = LETTERS;
  if (!all.length) { $('view').innerHTML = `<div class="card">${emptyState('send', t('lt_none_board'))}</div>`; return; }
  const classIds = [...new Set(all.map(x => STUDENTS[x.student_id]?.current_class_id).filter(Boolean))]
    .sort((a, b) => (LCLS[b]?.grade || 0) - (LCLS[a]?.grade || 0) || String(LCLS[a]?.name).localeCompare(String(LCLS[b]?.name)));
  const teachers = [...new Set(all.map(x => x.teacher_id))].sort((a, b) => tName(a).localeCompare(tName(b)));
  const list = filtered();
  const load = Object.entries(all.filter(x => OPEN_ST.includes(x.status) && !x.revoked_at).reduce((m, x) => { m[x.teacher_id] = (m[x.teacher_id] || 0) + 1; return m; }, {}))
    .sort((a, b) => b[1] - a[1]).slice(0, 8);
  const cols = ['requested', 'accepted', 'written', 'sent'].concat(BF.closed ? ['closed'] : []);
  const inCol = (c) => list.filter(x => c === 'closed' ? (x.status === 'declined' || x.revoked_at) : x.status === c && !x.revoked_at)
    .sort((a, b) => (a.due_date || '9999') < (b.due_date || '9999') ? -1 : 1);
  $('view').innerHTML = tiles(all) +
    `<div class="lt-filters">
      <input type="search" id="fQ" class="lt-q" placeholder="${esc(t('lt_search'))}" value="${esc(BF.q || '')}">
      <select id="fC" aria-label="${esc(t('lt_class'))}"><option value="">${esc(t('lt_all_classes'))}</option>${classIds.map(c => `<option value="${c}" ${String(BF.c) === String(c) ? 'selected' : ''}>${esc(LCLS[c]?.name)}</option>`).join('')}</select>
      <select id="fT" aria-label="${esc(t('lt_teacher'))}"><option value="">${esc(t('lt_all_teachers'))}</option>${teachers.map(id => `<option value="${id}" ${BF.t === id ? 'selected' : ''}>${esc(tName(id))}</option>`).join('')}</select>
      <label class="lt-check sm"><input type="checkbox" id="fX" ${BF.closed ? 'checked' : ''}> <span>${esc(t('lt_show_closed'))}</span></label>
      <span class="lt-seg"><button type="button" data-v="cols" class="${BF.v !== 'table' ? 'on' : ''}">${esc(t('lt_view_cols'))}</button><button type="button" data-v="table" class="${BF.v === 'table' ? 'on' : ''}">${esc(t('lt_view_table'))}</button></span>
    </div>` +
    (load.length ? `<div class="lt-load"><small>${esc(t('lt_load'))}:</small>${load.map(([id, n]) => `<button type="button" class="lt-chip ${BF.t === id ? 'on' : ''}" data-lt="${id}">${esc(tName(id))} <b>${n}</b></button>`).join('')}</div>` : '') +
    (!list.length ? `<div class="card">${emptyState('filter', t('lt_none_filter'))}</div>`
      : BF.v === 'table' ? tableHtml(list)
      : `<div class="lt-board">${cols.map(c => { const g = inCol(c); return `<section class="lt-col lt-col-${c}"><h3><span>${esc(t(c === 'closed' ? 'lt_g_other' : 'lt_st_' + c))}</span><b>${g.length}</b></h3>
          ${g.map(miniCard).join('') || `<p class="lt-col-empty">—</p>`}</section>`; }).join('')}</div>`);
  const save = () => { sessionStorage.setItem('lt-board', JSON.stringify(BF)); viewBoard(); };
  let tm; $('fQ').oninput = () => { clearTimeout(tm); tm = setTimeout(() => { BF.q = $('fQ').value; save(); $('fQ').focus(); const v = $('fQ').value; $('fQ').setSelectionRange(v.length, v.length); }, 250); };
  $('fC').onchange = () => { BF.c = $('fC').value; save(); };
  $('fT').onchange = () => { BF.t = $('fT').value; save(); };
  $('fX').onchange = () => { BF.closed = $('fX').checked; save(); };
  $('view').querySelectorAll('[data-v]').forEach(b => b.onclick = () => { BF.v = b.dataset.v; save(); });
  $('view').querySelectorAll('[data-lt]').forEach(b => b.onclick = () => { BF.t = BF.t === b.dataset.lt ? '' : b.dataset.lt; save(); });
  bindOpen($('view'));
}
function filtered() {
  const nq = normName(BF.q || '');
  return LETTERS.filter(x => (!BF.c || String(STUDENTS[x.student_id]?.current_class_id) === String(BF.c)) && (!BF.t || x.teacher_id === BF.t)
    && (BF.closed || BF.v !== 'table' || !(x.status === 'declined' || x.revoked_at))
    && (!nq || normName(sName(x.student_id) + ' ' + tName(x.teacher_id) + ' ' + (x.universities || '') + ' ' + (x.letter_no || '')).includes(nq)));
}
function miniCard(x) {
  return `<button type="button" class="lt-mini lt-s-${st(x)}" data-open="${x.id}" data-card="${x.id}">
    <span class="lt-mini-t"><b>${esc(sName(x.student_id))}</b>${sClass(x.student_id) ? `<small>${esc(sClass(x.student_id))}</small>` : ''}</span>
    <span class="lt-mini-s">${icon('user', 13)} ${esc(tName(x.teacher_id))}</span>${kindTag(x)}
    ${x.universities ? `<span class="lt-mini-s">${icon('globe', 13)} ${esc(x.universities)}</span>` : ''}
    <span class="lt-mini-f">${dueChip(x)}${x.revoked_at ? pill(x) : ''}${x.verify_count ? `<span class="lt-qrn" title="${esc(t('lt_k_checks'))}">${icon('shield', 12)} ${x.verify_count}</span>` : ''}${x.status === 'sent' && x.sent_on ? `<span class="lt-due lt-due-soft">${icon('send', 12)} ${esc(fmtDate(x.sent_on))}</span>` : ''}</span>
  </button>`;
}
function tableHtml(list) {
  return `<div class="card lt-table-wrap"><table class="lt-table"><thead><tr><th>${esc(t('lt_student'))}</th><th>${esc(t('lt_class'))}</th><th>${esc(t('lt_teacher'))}</th>
    <th>${esc(t('lt_status'))}</th><th>${esc(t('lt_due'))}</th><th>${esc(t('lt_no'))}</th><th>${esc(t('lt_sent_on'))}</th><th>QR</th></tr></thead><tbody>
    ${list.map(x => `<tr data-open="${x.id}" tabindex="0"><td><b>${esc(sName(x.student_id))}</b></td><td>${esc(sClass(x.student_id))}</td><td>${esc(tName(x.teacher_id))}</td>
      <td>${pill(x)} ${kindTag(x)}</td><td>${dueChip(x)}</td><td class="lt-mono">${esc(x.letter_no || '')}</td><td>${esc(x.sent_on ? fmtDate(x.sent_on) : '')}</td><td>${x.verify_count || ''}</td></tr>`).join('')}
    </tbody></table></div>`;
}
function exportXlsx() {
  const rows = filtered().map(x => [sName(x.student_id), sClass(x.student_id), tName(x.teacher_id), t('lt_st_' + st(x)) + (kindOf(x) === 'teacher' ? '' : ' · ' + t('lt_kind_' + kindOf(x))), x.universities || '',
    x.due_date || '', x.letter_no || '', x.issued_at ? localDayOf(x.issued_at) : '', x.sent_on || '', x.sent_note || '', x.verify_count || 0]);
  downloadXlsx(`letters-${localDay()}.xlsx`, [{ name: t('lt_title').slice(0, 30), title: t('lt_title') + ' · ' + fmtDate(localDay()),
    rows: [[t('lt_student'), t('lt_class'), t('lt_teacher'), t('lt_status'), t('lt_for'), t('lt_due'), t('lt_no'), t('lt_issued'), t('lt_sent_on'), t('lt_sent_q').split('?')[0], t('lt_k_checks')], ...rows],
    widths: [30, 8, 28, 14, 40, 12, 18, 12, 12, 24, 10] }]);
}
const localDayOf = (iso) => { const d = new Date(iso); return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); };

/* ---------------- counsellor: yearly report ---------------- */
// school year = September … August, counted by the day the request was made
const schoolYear = (iso) => { const d = new Date(iso); return d.getMonth() >= 8 ? d.getFullYear() : d.getFullYear() - 1; };
const MONTHS_SY = [8, 9, 10, 11, 0, 1, 2, 3, 4, 5, 6, 7];
function reportData(y) {
  const list = LETTERS.filter(x => schoolYear(x.created_at) === y);
  const done = (x) => ['written', 'sent'].includes(x.status) && !x.revoked_at;
  const days = (x) => (x.issued_at ? Math.max(0, Math.round((new Date(x.issued_at) - new Date(x.created_at)) / 86400000)) : null);
  const avg = (a) => (a.length ? Math.round(a.reduce((p, q) => p + q, 0) / a.length) : null);
  const withDue = list.filter(x => done(x) && x.due_date && x.issued_at);
  const byT = {};
  list.forEach(x => { const r = byT[x.teacher_id] = byT[x.teacher_id] || { n: 0, done: 0, open: 0, declined: 0, d: [] };
    r.n++; if (done(x)) { r.done++; if (days(x) != null) r.d.push(days(x)); } if (OPEN_ST.includes(x.status) && !x.revoked_at) r.open++; if (x.status === 'declined') r.declined++; });
  const byU = {};
  list.filter(x => x.status !== 'declined').forEach(x => (x.universities || '').split(',').map(u => u.trim()).filter(Boolean).forEach(u => { byU[u] = (byU[u] || 0) + 1; }));
  const byM = MONTHS_SY.map(m => list.filter(x => new Date(x.created_at).getMonth() === m).length);
  const byK = Object.fromEntries(LD.KINDS.map(k => [k, list.filter(x => kindOf(x) === k).length]));
  return { list, done: list.filter(done), students: new Set(list.map(x => x.student_id)).size,
    avgDays: avg(list.map(days).filter(v => v != null)),
    onTime: withDue.length ? Math.round(100 * withDue.filter(x => localDayOf(x.issued_at) <= x.due_date).length / withDue.length) : null,
    checks: list.reduce((p, x) => p + (x.verify_count || 0), 0),
    byT: Object.entries(byT).map(([id, r]) => ({ id, ...r, avg: avg(r.d) })).sort((a, b) => b.n - a.n),
    byU: Object.entries(byU).sort((a, b) => b[1] - a[1]), byM, byK };
}
function viewReport() {
  const years = [...new Set(LETTERS.map(x => schoolYear(x.created_at)))].sort((a, b) => b - a);
  const now = schoolYear(new Date().toISOString());
  if (!years.includes(now)) years.unshift(now);
  const y = years.includes(+BF.ry) ? +BF.ry : years[0];
  const R = reportData(y), mon = (m) => (MONTHS?.[LANG]?.[m] || String(m + 1)).slice(0, 3);
  $('acts').innerHTML = `<select id="rY" class="lt-sel" aria-label="${esc(t('lt_r_year'))}">${years.map(v => `<option value="${v}" ${v === y ? 'selected' : ''}>${v}–${v + 1}</option>`).join('')}</select>
    <button type="button" class="btn ghost sm" id="rXl">${icon('download', 16)} ${esc(t('lt_excel'))}</button>`;
  $('rY').onchange = () => { BF.ry = $('rY').value; sessionStorage.setItem('lt-board', JSON.stringify(BF)); viewReport(); };
  $('rXl').onclick = () => reportXlsx(y, R);
  if (!R.list.length) { $('view').innerHTML = `<div class="card">${emptyState('chart', t('lt_r_none'))}</div>`; return; }
  const max = Math.max(1, ...R.byM);
  const T = [['file', R.list.length, 'lt_r_total', ''], ['users', R.students, 'lt_r_students', ''], ['check', R.done.length, 'lt_k_ready', 'green'],
    ['clock', R.avgDays != null ? R.avgDays : '—', 'lt_r_days', ''], ['star', R.onTime != null ? R.onTime + '%' : '—', 'lt_r_ontime', R.onTime != null && R.onTime < 80 ? 'red' : 'green'], ['shield', R.checks, 'lt_k_checks', '']];
  $('view').innerHTML = `<div class="lt-tiles">${T.map(([ic, v, k, c]) => `<div class="lt-tile ${c}"><span class="lt-tile-ic">${icon(ic, 18)}</span><b>${esc(v)}</b><small>${esc(t(k))}</small></div>`).join('')}</div>
    <div class="lt-rep">
      <section class="card"><h3 class="lt-h4">${icon('chart', 15)} ${esc(t('lt_r_by_month'))}</h3>
        <div class="lt-bars">${R.byM.map((n, i) => `<div title="${n}"><i style="height:${Math.round(100 * n / max)}%"></i><b>${n || ''}</b><small>${esc(mon(MONTHS_SY[i]))}</small></div>`).join('')}</div></section>
      <section class="card"><h3 class="lt-h4">${icon('file', 15)} ${esc(t('lt_r_by_kind'))}</h3>
        <ul class="lt-rlist">${LD.KINDS.map(k => `<li><span>${icon(KIND_IC[k], 14)} ${esc(t('lt_kind_' + k))}</span><b>${R.byK[k]}</b></li>`).join('')}</ul></section>
    </div>
    <section class="card lt-table-wrap"><h3 class="lt-h4" style="padding:12px 14px 0">${icon('users', 15)} ${esc(t('lt_r_by_teacher'))}</h3>
      <table class="lt-table"><thead><tr><th>${esc(t('lt_teacher'))}</th><th>${esc(t('lt_r_letters'))}</th><th>${esc(t('lt_k_ready'))}</th><th>${esc(t('lt_k_writing'))}</th><th>${esc(t('lt_st_declined'))}</th><th>${esc(t('lt_r_days'))}</th></tr></thead>
      <tbody>${R.byT.map(r => `<tr><td><b>${esc(tName(r.id))}</b></td><td>${r.n}</td><td>${r.done}</td><td>${r.open}</td><td>${r.declined}</td><td>${r.avg ?? '—'}</td></tr>`).join('')}</tbody></table></section>
    <section class="card"><h3 class="lt-h4">${icon('globe', 15)} ${esc(t('lt_r_by_uni'))}</h3>
      <ul class="lt-rlist cols">${R.byU.slice(0, 40).map(([u, n]) => `<li><span>${esc(u)}</span><b>${n}</b></li>`).join('') || '<li>—</li>'}</ul></section>`;
}
function reportXlsx(y, R) {
  const mon = (m) => MONTHS?.en?.[m] || String(m + 1);
  downloadXlsx(`letters-report-${y}-${y + 1}.xlsx`, [
    { name: 'Summary', title: `${t('lt_title')} · ${y}–${y + 1}`, widths: [40, 14],
      rows: [[t('lt_r_year'), `${y}–${y + 1}`], [t('lt_r_total'), R.list.length], [t('lt_r_students'), R.students], [t('lt_k_ready'), R.done.length],
        [t('lt_r_days'), R.avgDays ?? ''], [t('lt_r_ontime'), R.onTime != null ? R.onTime + '%' : ''], [t('lt_k_checks'), R.checks],
        ...LD.KINDS.map(k => [t('lt_kind_' + k), R.byK[k]])] },
    { name: 'Teachers', widths: [32, 10, 10, 12, 10, 14],
      rows: [[t('lt_teacher'), t('lt_r_letters'), t('lt_k_ready'), t('lt_k_writing'), t('lt_st_declined'), t('lt_r_days')], ...R.byT.map(r => [tName(r.id), r.n, r.done, r.open, r.declined, r.avg ?? ''])] },
    { name: 'Universities', widths: [44, 10], rows: [[t('lt_for'), t('lt_r_letters')], ...R.byU] },
    { name: 'Months', widths: [16, 10], rows: [[t('lt_r_by_month'), t('lt_r_letters')], ...MONTHS_SY.map((m, i) => [mon(m), R.byM[i]])] },
    { name: 'Letters', widths: [30, 8, 28, 22, 14, 40, 12, 18, 12, 12, 10],
      rows: [[t('lt_student'), t('lt_class'), t('lt_teacher'), t('lt_kind_q'), t('lt_status'), t('lt_for'), t('lt_due'), t('lt_no'), t('lt_issued'), t('lt_sent_on'), t('lt_k_checks')],
        ...R.list.map(x => [sName(x.student_id), sClass(x.student_id), tName(x.teacher_id), t('lt_kind_' + kindOf(x)), t('lt_st_' + st(x)), x.universities || '', x.due_date || '',
          x.letter_no || '', x.issued_at ? localDayOf(x.issued_at) : '', x.sent_on || '', x.verify_count || 0])] }
  ]);
}

/* ---------------- one letter (teacher / counsellor) ---------------- */
async function openLetter(id) {
  const x = LETTERS.find(l => l.id === id); if (!x) return;
  document.querySelectorAll('dialog.lt-onedlg').forEach(d => d.close());
  const s = st(x), isT = mine(x), counsel = COUNSEL;
  const d = dlg(`<div class="lt-dlg-h"><div class="lt-one-h">${avatarHtml({ full_name: sName(x.student_id) }, 'lt-av lg')}
      <span><h2>${esc(sName(x.student_id))}</h2><small>${esc([sClass(x.student_id), t('lt_teacher') + ': ' + tName(x.teacher_id)].filter(Boolean).join(' · '))}</small></span></div>
      <span class="lt-one-acts">${COUNSEL && LB.issued(x.student_id).length ? `<button type="button" class="btn ghost sm" id="oBundle">${icon('file', 14)} ${esc(t('lt_x_btn'))} <b class="lt-count">${LB.issued(x.student_id).length}</b></button>` : ''}
      <button type="button" class="iconbtn" data-close aria-label="${esc(t('cancel'))}">${icon('x', 18)}</button></span></div>
    ${stepper(x)}
    <div class="lt-one">
      <div class="lt-one-l">
        <div class="lt-meta">${pill(x)}${kindTag(x, true)}${dueChip(x)}${x.letter_no ? `<span class="lt-no">${esc(x.letter_no)}</span>` : ''}${x.waived === false ? `<span class="lt-pill lt-p-requested">${esc(t('lt_waive_no'))}</span>` : ''}</div>
        <h3 class="lt-h4">${icon('user', 15)} ${esc(t('lt_about'))}</h3>
        <dl class="lt-dl">${x.relationship ? `<dt>${esc(t('lt_rel'))}</dt><dd>${esc(x.relationship)}</dd>` : ''}
          ${BRAG.filter(([k]) => x.brag?.[k]).map(([k]) => `<dt>${esc(t('lt_b_' + k))}</dt><dd class="lt-pre">${esc(x.brag[k])}</dd>`).join('')}
          ${x.message ? `<dt>${esc(t('lt_b_extra'))}</dt><dd class="lt-pre">${esc(x.message)}</dd>` : ''}
          ${x.universities ? `<dt>${esc(t('lt_for'))}</dt><dd>${esc(x.universities)}</dd>` : ''}</dl>
        <h3 class="lt-h4">${icon('globe', 15)} ${esc(t('lt_apps'))}</h3><div id="oCtx" class="lt-ctx"><span class="lt-spin"></span></div>
        ${x.teacher_note ? `<p class="lt-note">${icon('chat', 14)} <span><small>${esc(t('lt_teacher_note'))}:</small> ${esc(x.teacher_note)}</span></p>` : ''}
        ${x.revoked_at ? `<p class="lt-stop lt-stop-withdrawn">${icon('alert', 16)} ${esc(t('lt_withdrawn_on', { d: fmtDate(x.revoked_at) }))}${x.revoke_note ? ' — ' + esc(x.revoke_note) : ''}</p>` : ''}
      </div>
      <div class="lt-one-r" id="oSide"></div>
    </div>`, 'lt-wide lt-onedlg');
  history.replaceState(null, '', '#l' + id);
  if (d.querySelector('#oBundle')) d.querySelector('#oBundle').onclick = () => LB.bundle(x.student_id);
  d.addEventListener('close', () => { if (location.hash === '#l' + id) history.replaceState(null, '', '#' + (tabsFor().includes(location.hash.slice(1)) ? location.hash.slice(1) : tabsFor()[0])); });
  rpc('letter_context', { p_id: id }).then(ctx => {
    const box = d.querySelector('#oCtx'); if (!box) return;
    box.innerHTML = (ctx.apps || []).length ? `<ul class="lt-ctx-l">${ctx.apps.map(a => `<li><b>${esc(a.uni)}</b><small>${esc([a.program, a.country].filter(Boolean).join(' · '))}</small>${a.deadline ? `<span class="lt-due lt-due-${daysTo(a.deadline) <= 14 ? 'gold' : 'soft'}">${icon('clock', 12)} ${esc(fmtDate(a.deadline))}</span>` : ''}</li>`).join('')}</ul>` : `<p class="muted small">—</p>`;
    if (ctx.others) box.insertAdjacentHTML('beforeend', `<p class="muted small">${icon('users', 13)} ${esc(t('lt_others', { n: ctx.others }))}</p>`);
    d._ctx = ctx;
  }).catch(() => { const box = d.querySelector('#oCtx'); if (box) box.innerHTML = '<p class="muted small">—</p>'; });
  sidePanel(d, x, isT || counsel);
}

function sidePanel(d, x, can) {
  const box = d.querySelector('#oSide'), s = st(x);
  const parts = [];
  if (can && x.status === 'requested' && !x.revoked_at) {
    parts.push(`<div class="lt-panel"><div class="lt-btns"><button type="button" class="btn" data-a="accept">${icon('check', 15)} ${esc(t('lt_accept'))}</button>
      <button type="button" class="btn ghost lt-danger" data-a="decline">${icon('x', 15)} ${esc(t('lt_decline'))}</button></div></div>`);
  }
  if (can && ['requested', 'accepted'].includes(x.status) && !x.revoked_at) parts.push(uploadPanel(x, false));
  if (x.letter_file && x.verify_code) parts.push(letterPanel(x, can));
  if (can && ['written', 'sent'].includes(x.status) && !x.revoked_at) parts.push(uploadPanel(x, true));
  if (can && ['requested', 'accepted'].includes(x.status) && !x.revoked_at && ['teacher', 'counselor'].includes(kindOf(x))) parts.push(outlinePanel(x));
  const extra = [];
  if (COUNSEL && OPEN_ST.includes(x.status) && !x.revoked_at && !mine(x)) extra.push(`<button type="button" class="btn ghost sm" data-a="remind"${x.reminded_on === localDay() ? ' disabled' : ''}>${icon('bell', 14)} ${esc(t('lt_remind'))}</button>`);
  if (COUNSEL && x.status === 'declined') extra.push(`<button type="button" class="btn ghost sm" data-a="reopen">${icon('reply', 14)} ${esc(t('lt_reopen'))}</button>`);
  if (COUNSEL && !(x.verify_code && x.letter_file)) extra.push(`<button type="button" class="btn ghost sm lt-danger" data-a="delete">${icon('trash', 14)} ${esc(t('lt_delete'))}</button>`);
  if (extra.length) parts.push(`<div class="lt-btns lt-btns-sm">${extra.join('')}</div>`);
  parts.push(`<details class="lt-tips"><summary>${icon('star', 14)} ${esc(t('lt_tips_h'))}</summary><ol>${[1, 2, 3, 4, 5].map(i => `<li>${esc(t('lt_tip' + i))}</li>`).join('')}</ol></details>`);
  box.innerHTML = parts.join('');
  bindSide(d, x);
}
function letterPanel(x, can) {
  const url = VERIFY_URL + x.verify_code;
  return `<div class="lt-panel lt-issued ${x.revoked_at ? 'off' : ''}">
    <div class="lt-issued-top"><div class="lt-qr">${QR.svg(url, { ecl: 'M', dark: x.revoked_at ? '#8a979c' : '#0b3a48', border: 1 })}</div>
      <dl class="lt-dl tight"><dt>${esc(t('lt_no'))}</dt><dd class="lt-mono">${esc(x.letter_no)}</dd>
        <dt>${esc(t('lt_code'))}</dt><dd class="lt-mono">${esc(fmtCode(x.verify_code))}</dd>
        <dt>${esc(t('lt_issued'))}</dt><dd>${esc(x.issued_at ? fmtDate(x.issued_at) : '—')}${x.file_pages ? ` · ${x.file_pages} ${esc(t('lt_pages').toLowerCase())}` : ''}</dd>
        ${x.sent_on ? `<dt>${esc(t('lt_sent_on'))}</dt><dd>${esc(fmtDate(x.sent_on))}${x.sent_note ? ' · ' + esc(x.sent_note) : ''}</dd>` : ''}
        <dt>${esc(t('lt_k_checks'))}</dt><dd>${x.verify_count || 0}</dd></dl></div>
    ${x.file_sha256 ? `<p class="lt-fp" title="${esc(x.file_sha256)}"><small>${esc(t('lt_fp'))}</small> <code>${esc(x.file_sha256.slice(0, 16).replace(/(.{4})(?=.)/g, '$1 '))}…</code></p>` : ''}
    <div class="lt-btns lt-btns-sm"><button type="button" class="btn ghost sm" data-a="view">${icon('eye', 14)} ${esc(t('lt_view'))}</button>
      <button type="button" class="btn ghost sm" data-a="download">${icon('download', 14)} ${esc(t('lt_download'))}</button>
      <a class="btn ghost sm" href="${esc(url)}" target="_blank" rel="noopener">${icon('shield', 14)} ${esc(t('lt_verify_link'))}</a>
      ${can && x.status === 'written' && !x.revoked_at ? `<button type="button" class="btn sm" data-a="sent">${icon('send', 14)} ${esc(t('lt_mark_sent'))}</button>` : ''}
      ${can && !x.revoked_at ? `<button type="button" class="btn ghost sm lt-danger" data-a="withdraw">${icon('x', 14)} ${esc(t('lt_withdraw'))}</button>` : ''}
      ${can && x.revoked_at ? `<button type="button" class="btn ghost sm" data-a="restore">${icon('reply', 14)} ${esc(t('lt_restore'))}</button>` : ''}</div>
  </div>`;
}
function uploadPanel(x, again) {
  const write = `<button type="button" class="btn lt-write" data-a="write">${icon('edit', 15)} ${esc(t('lt_w_write'))}</button>
    <p class="muted small lt-or">${esc(t('lt_w_write_tip'))} ${esc(t('lt_w_or'))}:</p>`;
  if (again) return `<details class="lt-panel lt-up-again"><summary>${icon('upload', 15)} ${esc(t('lt_upload_new'))}</summary>${write}${dropHtml()}</details>`;
  return `<div class="lt-panel"><h3 class="lt-h4">${icon('shield', 15)} ${esc(t('lt_qr_h'))}</h3><p class="muted small">${esc(t('lt_qr_p'))}</p>${write}${dropHtml()}</div>`;
}
// the paragraphs only (date, address, closing and signature are separate fields in the writer)
function outlineBody(x, ctx) {
  const full = sName(x.student_id), first = full.split(/\s+/)[1] || full.split(/\s+/)[0];
  const tr = TEACH[ME.user.id] || TEACH[x.teacher_id] || {}, b = x.brag || {};
  const grade = (ctx?.class || sClass(x.student_id) || '__').replace(/-.*/, '');
  const note = (k) => (b[k] ? ` [Student's notes: ${b[k].replace(/\s+/g, ' ').trim()}]` : '');
  if (kindOf(x) === 'counselor') return `As the college counsellor at ${SCHOOL_EN}, I am pleased to recommend ${first}, a student in grade ${grade}. [How long and in what way you know ${first}.]${x.relationship ? ` [${x.relationship}]` : ''}

[Academic profile in the context of our school: course load, results, how ${first} compares with classmates.]${note('achievements')}

[Character and contribution to the school community — one real example.]${note('strengths')}${note('story')}

[Goals and why ${first} is ready for university.]${note('goals')}

I recommend ${first} with enthusiasm. Please do not hesitate to contact me for any further information.`;
  return `It is my pleasure to recommend ${first}, a student in grade ${grade} at ${SCHOOL_EN}, Karakalpakstan, Uzbekistan. I have known ${first} for __ years as ${tr.subject ? `${first}'s ${tr.subject} teacher` : '__'}.${x.relationship ? ` [How we know each other: ${x.relationship}]` : ''}

[Academic ability — one concrete example; compare with peers: "one of the top __% of students I have taught in __ years".]${note('achievements')}

[Character — 2–3 qualities, each with a short real example.]${note('strengths')}${note('story')}

[Goals and fit — why ${first} will do well in this programme.]${note('goals')}

I recommend ${first} without reservation. Please contact me if you need any further information.`;
}
function dropHtml() {
  return `<label class="lt-drop" data-drop>${icon('upload', 26)}<b>${esc(t('lt_drop'))}</b><small>${esc(t('lt_pdf_only'))}</small>
    <input type="file" accept="application/pdf,.pdf" hidden data-file></label><div data-stage hidden></div>`;
}
function outlinePanel(x) {
  return `<details class="lt-panel lt-outline"><summary>${icon('file', 15)} ${esc(t('lt_outline'))}</summary>
    <p class="muted small">${esc(t('lt_outline_tip'))}</p><textarea readonly rows="12" data-outline></textarea>
    <button type="button" class="btn ghost sm" data-a="copy">${icon('paste', 14)} ${esc(t('lt_copy'))}</button></details>`;
}
function outlineText(x, ctx) {
  const full = sName(x.student_id), first = full.split(/\s+/)[1] || full.split(/\s+/)[0];
  const tr = TEACH[x.teacher_id] || {}, b = x.brag || {};
  const unis = (ctx?.apps || []).map(a => a.uni).join(', ') || x.universities || '';
  const note = (k) => (b[k] ? `\n[Student's notes: ${b[k].replace(/\s+/g, ' ').trim()}]` : '');
  return `${fmtDateEn(new Date())}

To the Admissions Committee${unis ? `\n${unis}` : ''}

Re: Letter of recommendation for ${full}

It is my pleasure to recommend ${first}, a student in grade ${(ctx?.class || sClass(x.student_id) || '__').replace(/-.*/, '')} at ${SCHOOL_EN}, Karakalpakstan, Uzbekistan. I have known ${first} for __ years as ${tr.subject ? `${first}'s ${tr.subject} teacher` : '__'}.${x.relationship ? `\n[How we know each other: ${x.relationship}]` : ''}

[Academic ability — one concrete example; compare with peers: "one of the top __% of students I have taught in __ years".]${note('achievements')}

[Character — 2–3 qualities, each with a short real example.]${note('strengths')}${note('story')}

[Goals and fit — why ${first} will do well in this programme.]${note('goals')}

I recommend ${first} without reservation. Please contact me if you need any further information.

Sincerely,

${tr.full_name || ''}
${tr.job_title || tr.subject || 'Teacher'}, ${SCHOOL_EN}
ixm013@piima.uz · +998 90 654 33 98`;
}
function fmtDateEn(d) { return d.toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric' }); }

function bindSide(d, x) {
  const box = d.querySelector('#oSide');
  const reopen = async () => { await reload(); openLetter(x.id); };
  const on = (a, fn) => box.querySelectorAll(`[data-a="${a}"]`).forEach(b => b.onclick = () => fn(b));
  on('accept', async (b) => { const note = await askText(t('lt_accept_q')); if (note === null) return;
    const patch = { status: 'accepted' }; if (note) patch.teacher_note = note;
    if (await act(b, async () => { const { error } = await sb.from('uni_letters').update(patch).eq('id', x.id); if (error) throw error; })) reopen(); });
  on('decline', async (b) => { const note = await askText(t('lt_decline_q'), { required: true }); if (note === null) return;
    if (await act(b, async () => { const { error } = await sb.from('uni_letters').update({ status: 'declined', teacher_note: note }).eq('id', x.id); if (error) throw error; })) d.close(); });
  on('sent', async (b) => { const note = await askText(t('lt_sent_q')); if (note === null) return;
    if (await act(b, async () => { const { error } = await sb.from('uni_letters').update({ status: 'sent', sent_note: note || null }).eq('id', x.id); if (error) throw error; })) reopen(); });
  on('withdraw', async (b) => { const note = await askText(t('lt_withdraw_q'), { required: true }); if (note === null) return;
    if (await act(b, () => rpc('letter_revoke', { p_id: x.id, p_note: note, p_undo: false }))) reopen(); });
  on('restore', async (b) => { if (await act(b, () => rpc('letter_revoke', { p_id: x.id, p_note: null, p_undo: true }))) reopen(); });
  on('remind', async (b) => { if (await act(b, () => rpc('letter_remind', { p_id: x.id }), t('lt_reminded'))) reopen(); });
  on('reopen', async (b) => { if (await act(b, async () => { const { error } = await sb.from('uni_letters').update({ status: 'requested' }).eq('id', x.id); if (error) throw error; })) reopen(); });
  on('delete', async (b) => { if (!(await ask(t('lt_delete_q'), { danger: true }))) return;
    if (await act(b, async () => { const { error } = await sb.from('uni_letters').delete().eq('id', x.id); if (error) throw error; })) d.close(); });
  on('view', async () => { const u = await signedUrl(x.letter_file); if (u) window.open(u, '_blank', 'noopener'); });
  on('download', async () => { const u = await signedUrl(x.letter_file, `${x.letter_no}.pdf`); if (u) location.href = u; });
  on('copy', async (b) => { const ta = box.querySelector('[data-outline]'); try { await navigator.clipboard.writeText(ta.value); } catch { ta.select(); document.execCommand('copy'); } b.innerHTML = `${icon('check', 14)} ${esc(t('lt_copied'))}`; });
  const ol = box.querySelector('.lt-outline');
  if (ol) ol.addEventListener('toggle', () => { const ta = ol.querySelector('[data-outline]'); if (ol.open && !ta.value) ta.value = outlineText(x, d._ctx); });
  box.querySelectorAll('[data-a="write"]').forEach(b => b.onclick = () => {
    const panel = b.closest('.lt-panel'), drop = panel.querySelector('[data-drop]'), stage = drop.nextElementSibling;
    const me = TEACH[ME.user.id] || {};
    LD.openWriter(x, { student: sName(x.student_id), cls: d._ctx?.class || sClass(x.student_id), apps: d._ctx?.apps,
      teacherName: me.full_name || ME.profile.full_name, teacherJob: me.job_title || (me.subject ? me.subject + ' teacher' : ''),
      outline: outlineBody(x, d._ctx),
      describe: (lid) => { const l = LETTERS.find(z => z.id === lid); return l && ['teacher', 'counselor'].includes(kindOf(l)) ? `${sName(l.student_id)} · ${l.universities || t('lt_kind_' + kindOf(l))}` : null; },
      check: checkCtx(x),
      onPdf: (file) => { if (panel.tagName === 'DETAILS') panel.open = true; startStamp(d, x, file, drop, stage, { checked: true }); } });
  });
  box.querySelectorAll('[data-drop]').forEach(drop => {
    const input = drop.querySelector('[data-file]'), stage = drop.nextElementSibling;
    input.onchange = () => { const f = input.files[0]; input.value = ''; if (f) startStamp(d, x, f, drop, stage); };
    drop.addEventListener('dragover', (e) => { e.preventDefault(); drop.classList.add('over'); });
    drop.addEventListener('dragleave', () => drop.classList.remove('over'));
    drop.addEventListener('drop', (e) => { e.preventDefault(); drop.classList.remove('over'); const f = e.dataTransfer.files[0]; if (f) startStamp(d, x, f, drop, stage); });
  });
}

// what the mistake check (letters-check.js) compares a letter with: students and universities of this person's OTHER
// letters (red when found in the text), the rest of the school list (amber), and teachers' names (never flagged)
function checkCtx(x) {
  const lets = LETTERS.filter(l => l.student_id !== x.student_id && l.status !== 'declined');
  const inLetters = new Set(lets.map(l => l.student_id));
  const others = [...inLetters].map(sid => ({ name: sName(sid), cls: sClass(sid), src: 'letter' }))
    .concat(Object.values(STUDENTS).filter(s => s.id !== x.student_id && !inLetters.has(s.id)).map(s => ({ name: nameCase(s.full_name), cls: sClass(s.id), src: 'school' })))
    .filter(p => p.name && p.name !== '—');
  const otherUnis = lets.flatMap(l => LMC.splitUnis(l.universities).map(name => ({ name, who: sName(l.student_id) })));
  const unis = LETTERS.filter(l => l.student_id === x.student_id).flatMap(l => LMC.splitUnis(l.universities));   // this student's, from every letter
  return { others, otherUnis, unis, teachers: Object.values(TEACH).map(tc => tc.full_name).filter(Boolean) };
}

/* ---------------- stamping the PDF ---------------- */
// opts.checked: the PDF was just made by the writer, whose text went through the mistake check already
async function startStamp(d, x, file, drop, stage, opts = {}) {
  if (!/\.pdf$/i.test(file.name) && file.type !== 'application/pdf') return toast(t('lt_pdf_only'), 'err');
  if (file.size > 20 * 1024 * 1024) return toast(t('file_too_big', { x: file.name }), 'err');
  drop.hidden = true; stage.hidden = false;
  stage.innerHTML = `<p class="lt-working"><span class="lt-spin"></span> ${esc(t('lt_stamping'))}</p>`;
  let info, src, out, url, note = '';
  const cleanup = () => { if (url) URL.revokeObjectURL(url); };
  const back = () => { cleanup(); stage.hidden = true; stage.innerHTML = ''; drop.hidden = false; };
  try { src = await file.arrayBuffer(); } catch (e) { toast(errText(e), 'err'); return back(); }
  // mistake check of an uploaded letter (letters-check.js), BEFORE a number is given to it
  if (!opts.checked && ['teacher', 'counselor'].includes(kindOf(x))) {
    let read = null;
    try { read = await LMC.pdfText(src); } catch (e) { console.warn('letter text', e); }
    if (!read) note = t('lt_mc_unread');   // a scan, or pdf.js could not be loaded: say so and go on
    else {
      const c = checkCtx(x), student = sName(x.student_id);
      const issues = LMC.check({ pdf: true, fields: [{ key: 'body', text: read.text }], student, signer: tName(x.teacher_id), lang: 'en', school: SCHOOL_EN,
        unis: [...(d._ctx?.apps || []).map(a => a.uni), ...c.unis], others: c.others, teachers: c.teachers, otherUnis: c.otherUnis });
      issues.forEach(i => { i.page = LMC.pageOf(read.pages, i.i); });
      if (issues.length && !(await LMC.review(issues, { student, pdf: true }))?.make) return back();
    }
  }
  try { info = await rpc('letter_issue', { p_id: x.id }); } catch (e) { toast(errText(e), 'err'); return back(); }
  const draw = async (place) => {
    try { out = await stampLetter(src, { ...info, kind: kindOf(x) }, place); }
    catch (e) { console.warn(e); toast(t('lt_pdf_bad'), 'err'); return back(); }
    cleanup(); url = URL.createObjectURL(new Blob([out.bytes], { type: 'application/pdf' }));
    stage.innerHTML = `${note ? `<p class="lt-tip lt-mc-unread">${icon('eye', 15)} <span>${esc(note)}</span></p>` : ''}<h3 class="lt-h4">${icon('eye', 15)} ${esc(t('lt_preview'))}</h3>
      <iframe class="lt-frame" src="${url}#view=FitH&page=${out.pages}" title="${esc(t('lt_preview'))}"></iframe>
      <div class="lt-stage-row"><label>${esc(t('lt_place'))} <select data-place>${['br', 'bl', 'tr'].map(p => `<option value="${p}" ${p === place ? 'selected' : ''}>${esc(t('lt_place_' + p))}</option>`).join('')}</select></label>
        <a href="${url}" target="_blank" rel="noopener" class="btn ghost sm">${icon('file', 14)} ${esc(t('lt_preview_open'))}</a></div>
      <p class="lt-fp"><small>${esc(info.no)} · ${esc(fmtCode(info.code))} · ${out.pages} ${esc(t('lt_pages').toLowerCase())}</small></p>
      <div class="lt-btns"><button type="button" class="btn" data-save>${icon('check', 15)} ${esc(t('lt_save_letter'))}</button>
        <button type="button" class="btn ghost" data-other>${esc(t('lt_other_file'))}</button></div>`;
    stage.querySelector('[data-place]').onchange = (e) => { try { localStorage.setItem('lt-place', e.target.value); } catch {} draw(e.target.value); };
    stage.querySelector('[data-other]').onclick = back;
    stage.querySelector('[data-save]').onclick = async (e) => {
      const b = e.currentTarget; b.disabled = true; b.innerHTML = `<span class="lt-spin"></span> ${esc(t('lt_saving'))}`;
      try {
        const f = new File([out.bytes], `${info.no}.pdf`, { type: 'application/pdf' });
        const up = await r2Upload(f, { purpose: 'uni-letter', name: f.name });
        const old = await rpc('letter_attach', { p_id: x.id, p_file: 'r2:' + up.id, p_sha: out.sha, p_pages: out.pages });
        if (old && isR2(old)) filesApi({ action: 'delete', id: old.slice(3) }).catch(() => {});
        cleanup(); toast(t('lt_saved')); flushTelegram(); await reload(); openLetter(x.id);
      } catch (er) { toast(errText(er), 'err'); b.disabled = false; b.innerHTML = `${icon('check', 15)} ${esc(t('lt_save_letter'))}`; }
    };
  };
  let place = 'br'; try { place = localStorage.getItem('lt-place') || 'br'; } catch {}
  await draw(place);
}

// Adds "letter number · verify at … · code · page i/n" to every page and a QR box to the last page.
// Returns { bytes, pages, sha } — sha is the SHA-256 of exactly the bytes that are uploaded.
let _pdflib = null;
async function stampLetter(srcBuf, info, place = 'br') {
  if (!_pdflib) _pdflib = await import(PDFLIB_URL);
  const { PDFDocument, StandardFonts, rgb } = _pdflib;
  const doc = await PDFDocument.load(srcBuf.slice(0), { updateMetadata: false });
  const f = await doc.embedFont(StandardFonts.Helvetica), fb = await doc.embedFont(StandardFonts.HelveticaBold);
  const teal = rgb(0.043, 0.373, 0.471), ink = rgb(0.075, 0.137, 0.169), grey = rgb(0.38, 0.42, 0.45);
  const code = fmtCode(info.code), url = VERIFY_URL + info.code;
  const pages = doc.getPages(), n = pages.length;
  pages.forEach((p, i) => {
    const { width: w } = p.getSize();
    const line = `${SCHOOL_EN}  ·  ${info.no}  ·  verify at kegeyliqm.uz/verify/letter  ·  code ${code}  ·  page ${i + 1}/${n}`;
    const size = w < 450 ? 5.5 : 6.5, tw = f.widthOfTextAtSize(line, size);
    p.drawText(line, { x: Math.max(10, (w - tw) / 2), y: 10, size, font: f, color: grey });
  });
  const p = pages[n - 1], { width: w, height: h } = p.getSize();
  const bw = 214, bh = 76, m = 26;
  const x0 = place === 'bl' ? m : w - bw - m, y0 = place === 'tr' ? h - bh - m : 22;
  p.drawRectangle({ x: x0, y: y0, width: bw, height: bh, color: rgb(1, 1, 1), borderColor: teal, borderWidth: 0.9, opacity: 1 });
  p.drawRectangle({ x: x0, y: y0, width: 3.2, height: bh, color: teal });
  const mx = QR.matrix(url, 'M'), N = mx.length, qs = 62, cell = qs / N, qx = x0 + 9, qy = y0 + (bh - qs) / 2;
  for (let r = 0; r < N; r++) {
    for (let c = 0; c < N; c++) {
      if (mx[r][c]) p.drawRectangle({ x: qx + c * cell, y: qy + (N - 1 - r) * cell, width: cell + 0.05, height: cell + 0.05, color: ink });
    }
  }
  const tx = qx + qs + 10;
  p.drawText(['teacher', 'counselor'].includes(info.kind || 'teacher') ? 'VERIFIED RECOMMENDATION' : 'VERIFIED SCHOOL DOCUMENT', { x: tx, y: y0 + bh - 15, size: 7.6, font: fb, color: teal });
  p.drawText(SCHOOL_EN, { x: tx, y: y0 + bh - 25, size: 6.2, font: f, color: ink });
  p.drawText('Scan the QR code or open', { x: tx, y: y0 + bh - 37, size: 6.2, font: f, color: grey });
  p.drawText('kegeyliqm.uz/verify/letter', { x: tx, y: y0 + bh - 46, size: 6.6, font: fb, color: ink });
  p.drawText('Code  ' + code, { x: tx, y: y0 + bh - 58, size: 7.4, font: fb, color: ink });
  p.drawText(info.no, { x: tx, y: y0 + bh - 68, size: 6, font: f, color: grey });
  doc.setTitle(`${{ transcript: 'Official transcript', school_report: 'School report' }[info.kind] || 'Recommendation letter'} ${info.no}`);
  doc.setSubject(`Verify: ${url}`);
  doc.setKeywords([info.no, code, 'Kegeyli QM']);
  doc.setProducer('Kegeyli QM portal'); doc.setCreator('Kegeyli QM portal');
  const bytes = await doc.save();
  const sha = [...new Uint8Array(await crypto.subtle.digest('SHA-256', bytes))].map(b => b.toString(16).padStart(2, '0')).join('');
  return { bytes, pages: n, sha };
}

/* ---------------- how it works ---------------- */
function viewGuide() {
  $('view').innerHTML = `<ol class="lt-guide">${[1, 2, 3, 4].map(i => `<li class="card"><span class="lt-gn">${i}</span><h3>${esc(t('lt_g' + i + '_h'))}</h3><p>${esc(t('lt_g' + i + '_p'))}</p></li>`).join('')}</ol>
    <div class="card lt-guide-demo"><div class="lt-qr">${QR.svg(VERIFY_URL.replace('?c=', ''), { ecl: 'M', dark: '#0b3a48', border: 1 })}</div>
      <div><h3>${esc(t('lt_verify_link'))}</h3><p class="muted">${esc(t('lt_g4_p'))}</p><a class="btn ghost sm" href="${VERIFY_URL.replace('?c=', '')}" target="_blank" rel="noopener">${icon('shield', 14)} kegeyliqm.uz/verify/letter</a></div></div>
    <p class="muted small lt-foot">${icon('lock', 13)} ${esc(t('lt_privacy'))}</p>`;
}
