// University applications tracker (sql/27). Students: own list + letter requests. Class teachers / admins: overview,
// each student's list (with "checked" mark), results report. Any staff member: letter requests addressed to them.
const $ = (id) => document.getElementById(id);
const isAdmin = () => ME?.profile?.role === 'admin';
function nameColor(n) { let h = 0; for (const ch of n || '') h = (h * 31 + ch.charCodeAt(0)) % 360; return `hsl(${h} 45% 40%)`; }
let ME = null, STAFF = false, COUNSEL = false, MY_SID = null;
let APPS = [], PAST = [], UNIS = {}, LETTERS = [], STUDENTS = {}, UCLS = {}, NAMES = {}, RECS = null;
const STAGES = ['considering', 'preparing', 'submitted', 'interview', 'offer', 'conditional', 'waitlist', 'rejected', 'withdrawn', 'enrolled'];
const GROUPS = { plan: ['considering', 'preparing'], sent: ['submitted', 'interview'], result: ['offer', 'conditional', 'waitlist', 'rejected', 'withdrawn', 'enrolled'] };
const GOOD = ['offer', 'conditional', 'enrolled'];
// Uzbekistan admission result written in scholarship_note (Notion import, or typed by the counselor)
const payKind = (a) => { const n = (a.scholarship_note || '').toLowerCase(); return /grant|грант/.test(n) ? 'grant' : /kvota|quota|квот/.test(n) ? 'kvota' : /kontrakt|contract|контракт/.test(n) ? 'kontrakt' : null; };
const CHECK_DEFAULT = ['form', 'transcript', 'passport', 'tests', 'essay', 'letters', 'fee'];
const CURRENCIES = ['USD', 'EUR', 'GBP', 'KRW', 'UZS', 'TRY', 'RUB', 'KZT', 'CNY', 'JPY', 'HUF', 'MYR'];
const daysTo = (d) => d ? Math.round((new Date(d + 'T00:00:00') - new Date(new Date().toDateString())) / 86400000) : null;
const uniName = (id) => UNIS[id]?.name || '—';
const stuName = (sid) => STUDENTS[sid]?.full_name || '—';
// a graduate has no class now: show the last class from "11A klass, 2025-jılı pitkergen; …" (graduates import)
const stuClass = (sid) => UCLS[STUDENTS[sid]?.current_class_id]?.name || ((STUDENTS[sid]?.left_reason || '').match(/^\s*(\d{1,2})\s*-?\s*([A-Za-zА-Яа-я])\s*klass/) || []).slice(1).join('-').toUpperCase();
const allApps = () => APPS.concat(PAST);
const money = (n, c) => (n == null ? '' : Number(n).toLocaleString('en-US', { maximumFractionDigits: 0 }) + ' ' + (c || ''));

(async () => {
  ME = await getMe();
  if (!ME) return location.replace('index.html');
  if (!isMember(ME.profile)) return location.replace('dashboard.html');
  fillUser(ME.profile, ME.user);
  STAFF = isStaff(ME.profile);
  $('nav').innerHTML = navHtml('un_title', ME.profile);
  if (!STAFF) { const { data } = await sb.rpc('my_student_id'); MY_SID = data || null; }
  window.addEventListener('hashchange', route);
  await load();
  route();
})();

async function load() {
  const [a, u, l] = await Promise.all([
    sb.from('uni_applications').select('*').order('deadline', { ascending: true, nullsFirst: false }),
    sb.from('universities').select('*').order('name'),
    sb.from('uni_letters').select('*').order('created_at', { ascending: false })
  ]);
  if (a.error) { $('view').innerHTML = `<div class="card">${emptyState('x', niceError(a.error))}</div>`; return; }
  APPS = a.data || []; LETTERS = l.data || [];
  UNIS = Object.fromEntries((u.data || []).map(x => [x.id, x]));
  if (STAFF) {
    const [st, cl] = await Promise.all([sb.from('students').select('id, full_name, current_class_id, status, student_code, left_reason').range(0, 4999), sb.from('classes').select('id, name, year_id')]);
    STUDENTS = Object.fromEntries((st.data || []).map(s => [s.id, s]));
    UCLS = Object.fromEntries((cl.data || []).map(c => [c.id, c]));
    // former pupils' results (e.g. graduates imported from Notion) are history: only the Report and the student's own list use them
    PAST = APPS.filter(a => STUDENTS[a.student_id] && STUDENTS[a.student_id].status !== 'studying');
    APPS = APPS.filter(a => !PAST.includes(a));
    // a student list is "mine to counsel" when I am an admin or I can see applications of that class
    COUNSEL = isAdmin() || APPS.length > 0 || (await sb.from('teacher_classes').select('class_id').eq('profile_id', ME.user.id).eq('role', 'head')).data?.length > 0;
    const ids = [...new Set(LETTERS.flatMap(x => [x.teacher_id]))].filter(i => !NAMES[i]);
    if (ids.length) { const { data } = await sb.rpc('task_names', { ids }); (data || []).forEach(p => { NAMES[p.id] = p.full_name; }); }
  } else if (MY_SID) {
    STUDENTS[MY_SID] = { id: MY_SID, full_name: ME.profile.full_name };
  }
}

/* ---------------- routing ---------------- */
function route() {
  const h = location.hash.slice(1);
  const tabs = STAFF ? (COUNSEL ? ['overview', 'students', 'letters', 'report'] : ['letters']) : ['mine', 'letters'];
  let tab = h.startsWith('s') && STAFF && COUNSEL ? 'students' : h.startsWith('a') ? (STAFF ? 'students' : 'mine') : (tabs.includes(h) ? h : tabs[0]);
  $('sub').textContent = t(STAFF ? 'un_sub_staff' : 'un_sub_student');
  $('tabs').innerHTML = tabs.map(k => `<a href="#${k}" class="${k === tab ? 'on' : ''}">${esc(t('un_tab_' + k))}${k === 'letters' && myLetterInbox().filter(x => x.status === 'requested').length ? ` <b class="tk-count">${myLetterInbox().filter(x => x.status === 'requested').length}</b>` : ''}</a>`).join('');
  $('acts').innerHTML = '';
  if (h.startsWith('a')) {   // a reminder link: open that application
    const app = allApps().find(x => x.id === +h.slice(1));
    if (app) { STAFF ? viewStudent(app.student_id) : viewMine(); setTimeout(() => openApp(app.student_id, app), 50); return; }
  }
  if (tab === 'mine') return viewMine();
  if (tab === 'overview') return viewOverview();
  if (tab === 'students') return h.startsWith('s') ? viewStudent(h.slice(1)) : viewStudents();
  if (tab === 'letters') return viewLetters();
  if (tab === 'report') return viewReport();
}
const myLetterInbox = () => LETTERS.filter(x => x.teacher_id === ME.user.id);

/* ---------------- one student's list (student's own page, or staff looking at a student) ---------------- */
function viewMine() {
  if (!MY_SID) { $('view').innerHTML = `<div class="card">${emptyState('lock', t('un_not_linked'))}</div>`; return; }
  $('acts').innerHTML = `<button class="btn ghost" id="icsBtn">${icon('calendar', 16)} ${esc(t('un_ics'))}</button><button class="btn" id="addBtn">${icon('plus', 17)} ${esc(t('un_add'))}</button>`;
  $('addBtn').onclick = () => openApp(MY_SID, null);
  $('icsBtn').onclick = () => icsDeadlines(APPS.filter(a => a.student_id === MY_SID), '');
  $('view').innerHTML = listHtml(MY_SID);
  bindList(MY_SID);
}
function viewStudent(sid) {
  if (!STUDENTS[sid]) { $('view').innerHTML = `<div class="card">${emptyState('search', t('gs_none'))}</div>`; return; }
  $('acts').innerHTML = `<a class="btn ghost" href="student.html?id=${esc(sid)}">${icon('user', 16)} ${esc(t('sp_title'))}</a>
    <button class="btn ghost" id="icsBtn">${icon('calendar', 16)} ${esc(t('un_ics'))}</button><button class="btn" id="addBtn">${icon('plus', 17)} ${esc(t('un_add'))}</button>`;
  $('addBtn').onclick = () => openApp(sid, null);
  $('icsBtn').onclick = () => icsDeadlines(allApps().filter(a => a.student_id === sid), stuName(sid));
  $('view').innerHTML = `<a class="un-back" href="#students">${icon('arrowLeft', 16)} ${esc(t('un_tab_students'))}</a>
    <div class="un-who"><span class="avatar" style="--c:${nameColor(stuName(sid))}">${esc(initials(stuName(sid)))}</span><div><h2>${esc(stuName(sid))}</h2><small class="muted">${esc(stuClass(sid))} · ${esc(STUDENTS[sid].student_code || '')}</small></div></div>` + listHtml(sid);
  bindList(sid);
}
function listHtml(sid) {
  const mine = allApps().filter(a => a.student_id === sid);
  if (!mine.length) return `<div class="card un-empty">${emptyState('globe', t(STAFF ? 'un_empty_staff' : 'un_empty_mine'))}<p class="muted small">${esc(t('un_cat_help'))}</p></div>`;
  const cat = { reach: 0, match: 0, safety: 0 };
  mine.filter(a => !['rejected', 'withdrawn'].includes(a.stage)).forEach(a => { if (a.category) cat[a.category]++; });
  const soon = mine.filter(a => GROUPS.plan.includes(a.stage) && a.deadline && daysTo(a.deadline) >= 0).sort((x, y) => x.deadline.localeCompare(y.deadline)).slice(0, 4);
  const group = (g) => {
    const items = mine.filter(a => GROUPS[g].includes(a.stage));
    return items.length ? `<section class="un-group"><h3>${esc(t('un_g_' + g))} <span class="muted">${items.length}</span></h3><div class="un-cards">${items.map(cardHtml).join('')}</div></section>` : '';
  };
  return `<div class="un-top">
      <div class="card un-balance"><h3>${icon('chart', 16)} ${esc(t('un_balance'))}</h3>
        <div class="un-bal">${['reach', 'match', 'safety'].map(c => `<div class="un-bal-${c}"><b>${cat[c]}</b><span>${esc(t('un_cat_' + c))}</span></div>`).join('')}</div>
        ${cat.safety ? '' : `<p class="un-warn">${icon('flag', 14)} ${esc(t('un_no_safety'))}</p>`}</div>
      <div class="card un-soon"><h3>${icon('calendar', 16)} ${esc(t('un_upcoming'))}</h3>
        ${soon.length ? soon.map(a => `<button class="un-soon-it" data-open="${a.id}"><span class="un-dl ${dlClass(a.deadline)}">${esc(dlText(a.deadline))}</span><span>${esc(uniName(a.university_id))}</span><small class="muted">${esc(fmtDate(a.deadline))}</small></button>`).join('') : `<p class="muted small">${esc(t('un_upcoming_none'))}</p>`}</div>
    </div>${group('plan')}${group('sent')}${group('result')}`;
}
const dlClass = (d) => { const n = daysTo(d); return n == null ? '' : n < 0 ? 'late' : n <= 7 ? 'hot' : n <= 21 ? 'warm' : ''; };
const dlText = (d) => { const n = daysTo(d); return n == null ? '' : n < 0 ? t('un_overdue') : n === 0 ? t('un_today') : t('un_days_left', { n }); };
function cardHtml(a) {
  const u = UNIS[a.university_id] || {};
  const ck = Array.isArray(a.checklist) ? a.checklist : [];
  const done = ck.filter(x => x.done).length;
  return `<button class="card un-card un-${esc(a.stage)}" data-open="${a.id}">
    <div class="un-card-h"><b>${esc(u.name || '—')}</b>${a.checked_at ? `<span class="un-ok" title="${esc(t('un_checked'))}">${icon('check', 13)}</span>` : (STAFF ? `<span class="un-nc" title="${esc(t('un_needs_check'))}"></span>` : '')}</div>
    <small class="muted">${esc([u.country, u.city].filter(Boolean).join(', '))}${a.program ? ' · ' + esc(a.program) : ''}${a.intake_year ? ' · ' + a.intake_year : ''}</small>
    <div class="un-tags"><span class="un-stage">${esc(t('un_st_' + a.stage))}</span>${a.category ? `<span class="un-cat un-cat-${a.category}">${esc(t('un_cat_' + a.category))}</span>` : ''}
      ${a.deadline && GROUPS.plan.includes(a.stage) ? `<span class="un-dl ${dlClass(a.deadline)}">${icon('clock', 12)} ${esc(dlText(a.deadline))}</span>` : ''}
      ${a.scholarship_amount ? `<span class="un-sch">${icon('award', 12)} ${esc(money(a.scholarship_amount, a.scholarship_currency))}</span>` : ''}</div>
    ${ck.length && !GROUPS.result.includes(a.stage) ? `<div class="un-prog"><i style="width:${Math.round(done / ck.length * 100)}%"></i></div><small class="muted">${done}/${ck.length} ${esc(t('un_docs'))}</small>` : ''}
  </button>`;
}
function bindList(sid) {
  $('view').querySelectorAll('[data-open]').forEach(b => b.onclick = () => openApp(sid, allApps().find(a => a.id === +b.dataset.open)));
}

/* ---------------- deadlines → phone calendar (.ics: Google Calendar, iPhone, Outlook) ---------------- */
function icsDeadlines(list, who) {
  const open = list.filter(a => GROUPS.plan.includes(a.stage) && a.deadline && daysTo(a.deadline) >= 0);
  if (!open.length) return toast(t('un_upcoming_none'), 'err');
  const esc2 = (v) => String(v || '').replace(/[\\,;]/g, (m) => '\\' + m).replace(/\n/g, '\\n');
  const d8 = (d) => d.replace(/-/g, '');
  const next = (d) => { const x = new Date(d + 'T00:00:00Z'); x.setUTCDate(x.getUTCDate() + 1); return x.toISOString().slice(0, 10).replace(/-/g, ''); };
  const stamp = new Date().toISOString().replace(/[-:]/g, '').replace(/\.\d+/, '');
  const ev = open.map(a => ['BEGIN:VEVENT', `UID:kqm-uni-${a.id}@kegeyliqm.uz`, `DTSTAMP:${stamp}`, `DTSTART;VALUE=DATE:${d8(a.deadline)}`, `DTEND;VALUE=DATE:${next(a.deadline)}`,
    `SUMMARY:${esc2('⏰ ' + uniName(a.university_id) + (STAFF ? ' — ' + stuName(a.student_id) : ''))}`,
    `DESCRIPTION:${esc2([a.program, t('un_st_' + a.stage), a.portal_url].filter(Boolean).join('\n'))}`, a.portal_url ? `URL:${a.portal_url}` : '',
    'BEGIN:VALARM', 'ACTION:DISPLAY', 'TRIGGER:-P7D', `DESCRIPTION:${esc2(uniName(a.university_id))}`, 'END:VALARM',
    'BEGIN:VALARM', 'ACTION:DISPLAY', 'TRIGGER:-P1D', `DESCRIPTION:${esc2(uniName(a.university_id))}`, 'END:VALARM', 'END:VEVENT'].filter(Boolean).join('\r\n'));
  const ics = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//Kegeyli QM//Portal//EN', 'CALSCALE:GREGORIAN', `X-WR-CALNAME:${esc2(t('un_title') + (who ? ' — ' + who : ''))}`, ...ev, 'END:VCALENDAR'].join('\r\n');
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([ics], { type: 'text/calendar;charset=utf-8' }));
  a.download = 'university-deadlines.ics'; document.body.appendChild(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 5000);
  toast(t('un_ics_done', { n: open.length }));
}

/* ---------------- add / edit an application ---------------- */
function ckLabel(x) { return x.k ? t('un_ck_' + x.k) : x.t; }
async function openApp(sid, app) {
  const a = app || { stage: 'considering', round: 'regular', checklist: CHECK_DEFAULT.map(k => ({ k, done: false })), intake_year: new Date().getMonth() >= 8 ? new Date().getFullYear() + 1 : new Date().getFullYear() };
  const d = document.createElement('dialog');
  d.className = 'un-dlg';
  const opt = (list, cur, key) => list.map(v => `<option value="${v}" ${v === cur ? 'selected' : ''}>${esc(t(key + v))}</option>`).join('');
  const counselHere = STAFF;
  d.innerHTML = `<form novalidate>
    <div class="un-dlg-h"><h2>${icon('globe', 18)} ${esc(app ? uniName(app.university_id) : t('un_add'))}</h2><button type="button" class="iconbtn" data-x aria-label="${esc(t('cancel'))}">${icon('x', 18)}</button></div>
    ${STAFF ? `<p class="muted small">${esc(stuName(sid))}${stuClass(sid) ? ' · ' + esc(stuClass(sid)) : ''}</p>` : ''}
    <div class="un-f">
      <label class="un-wide">${esc(t('un_university'))}
        <input type="text" id="fUni" list="uniList" autocomplete="off" placeholder="${esc(t('un_uni_search'))}" value="${esc(app ? uniLabel(UNIS[app.university_id]) : '')}">
        <datalist id="uniList">${Object.values(UNIS).map(u => `<option value="${esc(uniLabel(u))}">`).join('')}</datalist></label>
      <div class="un-wide un-hist" id="fHist" hidden></div>
      <details class="un-wide un-newuni" id="fNew"><summary>${icon('plus', 14)} ${esc(t('un_uni_new'))}</summary>
        <div class="un-f"><label>${esc(t('un_uni_name'))}<input id="nName" maxlength="200"></label><label>${esc(t('un_country'))}<input id="nCountry" maxlength="80" list="countryList"></label>
        <label>${esc(t('un_city'))}<input id="nCity" maxlength="80"></label><label>${esc(t('un_website'))}<input id="nWeb" type="url" placeholder="https://"></label>
        <datalist id="countryList">${[...new Set(['USA', 'UK', 'South Korea', 'Germany', 'Turkey', 'China', 'Japan', 'Hungary', 'Malaysia', 'Russia', 'Kazakhstan', 'Uzbekistan', 'Italy', 'Poland', 'Canada', 'Singapore', 'UAE', ...Object.values(UNIS).map(u => u.country)])].map(c => `<option value="${esc(c)}">`).join('')}</datalist></div></details>
      <label>${esc(t('un_program'))}<input id="fProg" maxlength="200" value="${esc(a.program || '')}"></label>
      <label>${esc(t('un_intake'))}<input id="fYear" type="number" min="2020" max="2100" value="${esc(a.intake_year || '')}"></label>
      <label>${esc(t('un_stage'))}<select id="fStage">${opt(STAGES, a.stage, 'un_st_')}</select></label>
      <label>${esc(t('un_cat'))}<select id="fCat"><option value="">—</option>${opt(['reach', 'match', 'safety'], a.category, 'un_cat_')}</select></label>
      <label>${esc(t('un_round'))}<select id="fRound">${opt(['early', 'regular', 'rolling', 'scholarship', 'other'], a.round, 'un_rd_')}</select></label>
      <label>${esc(t('un_deadline'))}<input id="fDl" type="date" value="${esc(a.deadline || '')}"></label>
      <label>${esc(t('un_submitted_on'))}<input id="fSub" type="date" value="${esc(a.submitted_on || '')}"></label>
      <label>${esc(t('un_decision_on'))}<input id="fDec" type="date" value="${esc(a.decision_on || '')}"></label>
      <label class="un-wide">${esc(t('un_portal'))}<input id="fUrl" type="url" placeholder="https://" value="${esc(a.portal_url || '')}"></label>
      <fieldset class="un-wide un-ck"><legend>${esc(t('un_checklist'))}</legend><div id="fCk">${(a.checklist || []).map((x, i) => ckRow(x, i)).join('')}</div>
        <div class="un-ck-add"><input id="fCkNew" maxlength="80" placeholder="${esc(t('un_ck_add'))}"><button type="button" class="btn ghost sm" id="fCkAdd">${icon('plus', 14)}</button></div></fieldset>
      <fieldset class="un-wide un-schf"><legend>${esc(t('un_scholarship'))}</legend><div class="un-f">
        <label>${esc(t('un_amount'))}<input id="fAmt" type="number" min="0" step="1" value="${esc(a.scholarship_amount ?? '')}"></label>
        <label>${esc(t('un_currency'))}<select id="fCur"><option value="">—</option>${CURRENCIES.map(c => `<option ${c === a.scholarship_currency ? 'selected' : ''}>${c}</option>`).join('')}</select></label>
        <label class="un-wide">${esc(t('un_sch_note'))}<input id="fSchN" maxlength="300" placeholder="${esc(t('un_sch_note_ph'))}" value="${esc(a.scholarship_note || '')}"></label></div></fieldset>
      <label class="un-wide">${esc(t('un_notes'))}<textarea id="fNotes" rows="3" maxlength="2000" placeholder="${esc(t('un_notes_ph'))}">${esc(a.notes || '')}</textarea></label>
      ${counselHere ? `<label class="un-wide un-checkbox"><input type="checkbox" id="fChecked" ${a.checked_at ? 'checked' : ''}> ${icon('check', 15)} ${esc(t('un_check_mark'))}</label>` : ''}
    </div>
    <p class="err" hidden></p>
    <div class="un-dlg-f">${app && (STAFF || GROUPS.plan.includes(app.stage)) ? `<button type="button" class="btn danger ghost" id="fDel">${icon('trash', 15)} ${esc(t('delete'))}</button>` : '<span></span>'}
      <div><button type="button" class="btn ghost" data-x>${esc(t('cancel'))}</button> <button type="submit" class="btn">${icon('check', 16)} ${esc(t('save'))}</button></div></div>
  </form>`;
  document.body.appendChild(d); d.showModal();
  const close = () => { d.close(); d.remove(); if (location.hash.startsWith('#a')) history.replaceState(null, '', STAFF ? '#s' + sid : '#mine'); };
  d.querySelectorAll('[data-x]').forEach(b => b.onclick = close);
  d.addEventListener('cancel', (e) => { e.preventDefault(); close(); });
  const err = (m) => { const e = d.querySelector('.err'); e.textContent = m; e.hidden = false; e.scrollIntoView({ block: 'nearest' }); };
  // school history for the chosen university
  const hist = async () => {
    const u = findUni(d.querySelector('#fUni').value); const box = d.querySelector('#fHist');
    if (!u) { box.hidden = true; return; }
    const { data } = await sb.rpc('uni_school_history', { p_university: u.id });
    const h = (data || [])[0];
    box.innerHTML = `${icon('star', 15)} <b>${esc(t('un_history'))}:</b> ${h && h.applied ? esc(t('un_history_v', { a: h.applied, o: h.offers, e: h.enrolled })) : esc(t('un_history_none'))}${u.website ? ` · <a href="${esc(u.website)}" target="_blank" rel="noopener">${esc(t('un_website'))}</a>` : ''}`;
    box.hidden = false;
  };
  d.querySelector('#fUni').addEventListener('change', hist); if (app) hist();
  // checklist
  const ck = () => [...d.querySelectorAll('#fCk .un-ck-row')].map(r => ({ ...(r.dataset.k ? { k: r.dataset.k } : { t: r.dataset.t }), done: r.querySelector('input').checked }));
  d.querySelector('#fCkAdd').onclick = () => {
    const v = d.querySelector('#fCkNew').value.trim(); if (!v) return;
    d.querySelector('#fCk').insertAdjacentHTML('beforeend', ckRow({ t: v, done: false }, Date.now())); d.querySelector('#fCkNew').value = '';
  };
  d.querySelector('#fCkNew').addEventListener('keydown', (e) => { if (e.key === 'Enter') { e.preventDefault(); d.querySelector('#fCkAdd').click(); } });
  d.querySelector('#fCk').addEventListener('click', (e) => { const b = e.target.closest('[data-rm]'); if (b) b.closest('.un-ck-row').remove(); });
  if (d.querySelector('#fDel')) d.querySelector('#fDel').onclick = async () => {
    if (!(await ask(t('un_del_q'), { danger: true }))) return;
    const { error } = await sb.from('uni_applications').delete().eq('id', app.id);
    if (error) return err(niceError(error));
    close(); await load(); route();
  };
  d.querySelector('form').onsubmit = async (e) => {
    e.preventDefault();
    let u = findUni(d.querySelector('#fUni').value);
    const nName = d.querySelector('#nName').value.trim(), nCountry = d.querySelector('#nCountry').value.trim();
    if (!u && nName) {
      if (!nCountry) return err(t('un_country') + '?');
      const web = d.querySelector('#nWeb').value.trim();
      const { data, error } = await sb.from('universities').insert({ name: nName, country: nCountry, city: d.querySelector('#nCity').value.trim() || null, website: web || null }).select().single();
      if (error) { const ex = Object.values(UNIS).find(x => normName(x.name) === normName(nName)); if (!ex) return err(niceError(error)); u = ex; }
      else { u = data; UNIS[u.id] = u; }
    }
    if (!u) return err(t('un_choose_uni'));
    const num = (id) => { const v = d.querySelector(id).value; return v === '' ? null : Number(v); };
    const val = (id) => d.querySelector(id).value.trim() || null;
    const row = { student_id: sid, university_id: u.id, program: val('#fProg'), intake_year: num('#fYear'), stage: d.querySelector('#fStage').value,
      category: d.querySelector('#fCat').value || null, round: d.querySelector('#fRound').value, deadline: val('#fDl'), submitted_on: val('#fSub'), decision_on: val('#fDec'),
      portal_url: val('#fUrl'), checklist: ck(), scholarship_amount: num('#fAmt'), scholarship_currency: d.querySelector('#fCur').value || null,
      scholarship_note: val('#fSchN'), notes: val('#fNotes') };
    if (row.portal_url && !/^https?:\/\//i.test(row.portal_url)) row.portal_url = 'https://' + row.portal_url;
    if (d.querySelector('#fChecked')) row.checked_at = d.querySelector('#fChecked').checked ? (app?.checked_at || new Date().toISOString()) : null;
    const btn = d.querySelector('button[type=submit]'); btn.disabled = true;
    const q = app ? sb.from('uni_applications').update(row).eq('id', app.id) : sb.from('uni_applications').insert(row);
    const { error } = await q;
    btn.disabled = false;
    if (error) return err(/enrolled/i.test(error.message || '') ? t('un_st_enrolled') + ': ' + error.message : niceError(error));
    close(); toast(t('un_saved')); await load(); route();
  };
}
const uniLabel = (u) => u ? `${u.name} — ${u.country}` : '';
function findUni(v) { v = String(v || '').trim(); if (!v) return null; return Object.values(UNIS).find(u => uniLabel(u) === v) || Object.values(UNIS).find(u => normName(u.name) === normName(v)) || null; }
function ckRow(x, i) {
  return `<label class="un-ck-row" ${x.k ? `data-k="${esc(x.k)}"` : `data-t="${esc(x.t)}"`}><input type="checkbox" ${x.done ? 'checked' : ''}><span>${esc(ckLabel(x))}</span><button type="button" class="iconbtn sm" data-rm aria-label="${esc(t('delete'))}">${icon('x', 13)}</button></label>`;
}

/* ---------------- staff: overview ---------------- */
function filters(withYear = true) {
  const years = [...new Set(APPS.map(a => a.intake_year).filter(Boolean))].sort().reverse();
  const cls = [...new Set(APPS.map(a => STUDENTS[a.student_id]?.current_class_id).filter(Boolean))].map(id => UCLS[id]).filter(Boolean).sort((a, b) => a.name.localeCompare(b.name, undefined, { numeric: true }));
  const f = JSON.parse(sessionStorage.getItem('un-f') || '{}');
  return { html: `<div class="un-filters">${withYear ? `<select id="fy"><option value="">${esc(t('un_all_years'))}</option>${years.map(y => `<option ${String(y) === f.y ? 'selected' : ''}>${y}</option>`).join('')}</select>` : ''}
      <select id="fc"><option value="">${esc(t('un_all_classes'))}</option>${cls.map(c => `<option value="${c.id}" ${String(c.id) === f.c ? 'selected' : ''}>${esc(c.name)}</option>`).join('')}</select></div>`,
    apply: (list) => list.filter(a => (!f.y || String(a.intake_year) === f.y) && (!f.c || String(STUDENTS[a.student_id]?.current_class_id) === f.c)),
    bind: (redraw) => { ['fy', 'fc'].forEach(id => { const el = $(id); if (el) el.onchange = () => { f[id.slice(1)] = el.value; sessionStorage.setItem('un-f', JSON.stringify(f)); redraw(); }; }); } };
}
function viewOverview() {
  $('acts').innerHTML = `<button class="btn ghost" id="icsBtn">${icon('calendar', 16)} ${esc(t('un_ics'))}</button><button class="btn" id="addFor">${icon('plus', 17)} ${esc(t('un_add_for'))}</button>`;
  $('addFor').onclick = addForStudent;
  const F = filters(); const list = F.apply(APPS);
  $('icsBtn').onclick = () => icsDeadlines(list, '');
  const students = new Set(list.map(a => a.student_id));
  const sch = {}; list.filter(a => a.scholarship_amount && GOOD.includes(a.stage)).forEach(a => { sch[a.scholarship_currency || ''] = (sch[a.scholarship_currency || ''] || 0) + Number(a.scholarship_amount); });
  const k = (ic, v, label, c = '') => `<div class="card stat"><div class="ic ${c}">${icon(ic, 22)}</div><div><div class="k">${esc(t(label))}</div><div class="v">${v}</div></div></div>`;
  const soon = list.filter(a => GROUPS.plan.includes(a.stage) && a.deadline && daysTo(a.deadline) >= -3 && daysTo(a.deadline) <= 30).sort((x, y) => x.deadline.localeCompare(y.deadline));
  const unchecked = list.filter(a => !a.checked_at).sort((x, y) => y.updated_at.localeCompare(x.updated_at)).slice(0, 12);
  const byC = {}; list.forEach(a => { const c = UNIS[a.university_id]?.country || '—'; byC[c] = byC[c] || { a: 0, o: 0, e: 0 }; byC[c].a++; if (GOOD.includes(a.stage)) byC[c].o++; if (a.stage === 'enrolled') byC[c].e++; });
  $('view').innerHTML = F.html + `<div class="stats un-stats">
      ${k('users', students.size, 'un_k_students')}${k('globe', list.length, 'un_k_apps')}${k('send', list.filter(a => !GROUPS.plan.includes(a.stage)).length, 'un_k_submitted')}
      ${k('check', list.filter(a => GOOD.includes(a.stage)).length, 'un_k_offers', 'green')}${k('grad', list.filter(a => a.stage === 'enrolled').length, 'un_k_enrolled', 'gold')}
      ${k('award', Object.entries(sch).map(([c, v]) => money(v, c)).join(' · ') || '0', 'un_k_sch', 'gold')}</div>
    <div class="un-cols">
      <div class="card"><div class="card-h"><h2><span class="ic">${icon('calendar', 18)}</span>${esc(t('un_upcoming'))}</h2></div>
        ${soon.length ? `<ul class="un-rows">${soon.map(a => `<li><button data-app="${a.id}"><span class="un-dl ${dlClass(a.deadline)}">${esc(dlText(a.deadline))}</span><b>${esc(stuName(a.student_id))}</b><span class="muted">${esc(stuClass(a.student_id))}</span><span>${esc(uniName(a.university_id))}</span></button></li>`).join('')}</ul>` : `<p class="muted">${esc(t('un_upcoming_none'))}</p>`}</div>
      <div class="card"><div class="card-h"><h2><span class="ic">${icon('eye', 18)}</span>${esc(t('un_needs_check'))}</h2><small class="muted">${list.filter(a => !a.checked_at).length || ''}</small></div>
        ${unchecked.length ? `<ul class="un-rows">${unchecked.map(a => `<li><button data-app="${a.id}"><span class="un-nc"></span><b>${esc(stuName(a.student_id))}</b><span>${esc(uniName(a.university_id))}</span><span class="muted">${esc(t('un_st_' + a.stage))} · ${esc(fmtDateTime(a.updated_at))}</span></button></li>`).join('')}</ul>` : `<p class="muted">✓</p>`}</div>
    </div>
    <div class="card"><div class="card-h"><h2><span class="ic">${icon('globe', 18)}</span>${esc(t('un_by_country'))}</h2></div>
      ${Object.keys(byC).length ? `<div class="un-bars">${Object.entries(byC).sort((x, y) => y[1].a - x[1].a).map(([c, v]) => { const max = Math.max(...Object.values(byC).map(x => x.a)); return `<div class="un-bar"><span>${esc(c)}</span><div><i style="width:${v.a / max * 100}%"></i><i class="o" style="width:${v.o / max * 100}%"></i></div><small>${v.a} · ${v.o} ✓${v.e ? ' · ' + v.e + ' 🎓' : ''}</small></div>`; }).join('')}</div>` : `<p class="muted">${esc(t('un_empty_staff'))}</p>`}</div>`;
  F.bind(viewOverview);
  $('view').querySelectorAll('[data-app]').forEach(b => b.onclick = () => { const a = APPS.find(x => x.id === +b.dataset.app); openApp(a.student_id, a); });
}
async function addForStudent() {
  const d = document.createElement('dialog'); d.className = 'un-dlg';
  const opts = Object.values(STUDENTS).filter(s => s.status === 'studying').sort((a, b) => (UCLS[b.current_class_id]?.name || '').localeCompare(UCLS[a.current_class_id]?.name || '', undefined, { numeric: true }) || a.full_name.localeCompare(b.full_name));
  d.innerHTML = `<form><div class="un-dlg-h"><h2>${icon('user', 18)} ${esc(t('un_choose_student'))}</h2><button type="button" class="iconbtn" data-x>${icon('x', 18)}</button></div>
    <input id="sPick" list="sList" autocomplete="off" placeholder="${esc(t('gs_ph'))}"><datalist id="sList">${opts.map(s => `<option value="${esc(s.full_name + ' — ' + (UCLS[s.current_class_id]?.name || ''))}">`).join('')}</datalist>
    <div class="un-dlg-f"><span></span><div><button type="submit" class="btn">${esc(t('un_open_list'))}</button></div></div></form>`;
  document.body.appendChild(d); d.showModal();
  const close = () => { d.close(); d.remove(); };
  d.querySelector('[data-x]').onclick = close; d.addEventListener('cancel', (e) => { e.preventDefault(); close(); });
  d.querySelector('form').onsubmit = (e) => { e.preventDefault(); const v = d.querySelector('#sPick').value; const s = opts.find(x => v === x.full_name + ' — ' + (UCLS[x.current_class_id]?.name || '')) || opts.find(x => normName(x.full_name) === normName(v.split(' — ')[0]));
    if (!s) return; close(); location.hash = '#s' + s.id; setTimeout(() => openApp(s.id, null), 80); };
  d.querySelector('#sPick').focus();
}

/* ---------------- staff: students table ---------------- */
function viewStudents() {
  $('acts').innerHTML = `<button class="btn" id="addFor">${icon('plus', 17)} ${esc(t('un_add_for'))}</button>`;
  $('addFor').onclick = addForStudent;
  const F = filters(); const list = F.apply(APPS);
  const by = {}; list.forEach(a => { (by[a.student_id] = by[a.student_id] || []).push(a); });
  const rows = Object.entries(by).sort((x, y) => stuName(x[0]).localeCompare(stuName(y[0])));
  $('view').innerHTML = F.html + (rows.length ? `<div class="card tk-table-wrap"><table class="tk-table un-table"><thead><tr><th>${esc(t('un_student'))}</th><th>${esc(t('class'))}</th><th>${esc(t('un_col_apps'))}</th><th>${esc(t('un_k_submitted'))}</th><th>${esc(t('un_col_offers'))}</th><th>${esc(t('un_col_enrolled'))}</th><th>${esc(t('un_col_last'))}</th></tr></thead><tbody>
    ${rows.map(([sid, as]) => { const enr = as.find(a => a.stage === 'enrolled'); const nc = as.filter(a => !a.checked_at).length;
      return `<tr data-sid="${esc(sid)}"><td><a href="#s${esc(sid)}"><b>${esc(stuName(sid))}</b></a>${nc ? ` <span class="un-nc" title="${esc(t('un_needs_check'))}"></span>` : ''}</td><td>${esc(stuClass(sid))}</td><td>${as.length}</td>
        <td>${as.filter(a => !GROUPS.plan.includes(a.stage)).length}</td><td>${as.filter(a => GOOD.includes(a.stage)).length}</td><td>${enr ? esc(uniName(enr.university_id)) : '—'}</td>
        <td class="muted">${esc(fmtDateTime(as.map(a => a.updated_at).sort().pop()))}</td></tr>`; }).join('')}
    </tbody></table></div>` : `<div class="card">${emptyState('globe', t('un_empty_staff'))}</div>`);
  F.bind(viewStudents);
}

/* ---------------- letters ---------------- */
async function viewLetters() {
  if (!STAFF) {
    if (!MY_SID) { $('view').innerHTML = `<div class="card">${emptyState('lock', t('un_not_linked'))}</div>`; return; }
    $('acts').innerHTML = `<button class="btn" id="askBtn">${icon('send', 16)} ${esc(t('un_l_request'))}</button>`;
    $('askBtn').onclick = requestLetter;
    if (!RECS) { const { data } = await sb.rpc('uni_recommenders'); RECS = data || []; RECS.forEach(r => { NAMES[r.id] = r.full_name; }); }
    const mine = LETTERS.filter(x => x.student_id === MY_SID);
    $('view').innerHTML = `<p class="un-tip">${icon('chat', 15)} ${esc(t('un_l_tip'))}</p>` + (mine.length ? `<div class="un-letters">${mine.map(x => letterCard(x, 'student')).join('')}</div>` : `<div class="card">${emptyState('send', t('un_l_none_mine'))}</div>`);
    bindLetters(); return;
  }
  const inbox = myLetterInbox();
  const others = COUNSEL ? LETTERS.filter(x => x.teacher_id !== ME.user.id) : [];
  $('view').innerHTML = `<h3 class="un-h3">${esc(t('un_l_to_me'))}</h3>` + (inbox.length ? `<div class="un-letters">${inbox.map(x => letterCard(x, 'teacher')).join('')}</div>` : `<div class="card">${emptyState('send', t('un_l_none_me'))}</div>`)
    + (others.length ? `<h3 class="un-h3">${esc(t('un_l_all'))}</h3><div class="un-letters">${others.map(x => letterCard(x, 'counsel')).join('')}</div>` : '')
    + `<p class="muted small">${icon('lock', 13)} ${esc(t('un_l_private'))}</p>`;
  bindLetters();
}
function letterCard(x, as) {
  const due = x.due_date ? `<span class="un-dl ${dlClass(x.due_date)}">${icon('clock', 12)} ${esc(fmtDate(x.due_date))}</span>` : '';
  const who = as === 'student' ? (NAMES[x.teacher_id] || '—') : `${stuName(x.student_id)}${stuClass(x.student_id) ? ' · ' + stuClass(x.student_id) : ''}`;
  const acts = [];
  if (as === 'teacher') {
    if (x.status === 'requested') acts.push(`<button class="btn sm" data-ls="accepted" data-id="${x.id}">${icon('check', 14)} ${esc(t('un_l_accept'))}</button>`, `<button class="btn ghost sm" data-ls="declined" data-id="${x.id}">${esc(t('un_l_decline'))}</button>`);
    if (['requested', 'accepted', 'written'].includes(x.status)) acts.push(`<label class="btn ghost sm">${icon('upload', 14)} ${esc(t('un_l_upload'))}<input type="file" accept="application/pdf" data-up="${x.id}" hidden></label>`);
    if (x.status === 'written') acts.push(`<button class="btn sm" data-ls="sent" data-id="${x.id}">${icon('send', 14)} ${esc(t('un_l_mark_sent'))}</button>`);
  }
  if (as !== 'student' && x.letter_file) acts.push(`<button class="btn ghost sm" data-view="${x.id}">${icon('file', 14)} ${esc(t('un_l_view'))}</button>`);
  if ((as === 'student' && ['requested', 'declined'].includes(x.status)) || as === 'counsel') acts.push(`<button class="iconbtn sm" data-ldel="${x.id}" aria-label="${esc(t('delete'))}">${icon('trash', 14)}</button>`);
  return `<div class="card un-letter un-l-${x.status}">
    <div class="un-letter-h"><span class="un-lst">${esc(t('un_ls_' + x.status))}</span><b>${esc(who)}</b>${due}</div>
    ${x.universities ? `<p><small class="muted">${esc(t('un_l_unis'))}:</small> ${esc(x.universities)}</p>` : ''}
    ${x.message && as !== 'student' ? `<details><summary>${esc(t('un_l_msg').split('(')[0])}</summary><p class="un-msg">${esc(x.message).replace(/\n/g, '<br>')}</p></details>` : ''}
    ${x.teacher_note ? `<p class="un-note">${icon('chat', 13)} ${esc(x.teacher_note)}</p>` : ''}
    ${acts.length ? `<div class="un-letter-a">${acts.join('')}</div>` : ''}</div>`;
}
function bindLetters() {
  const v = $('view');
  v.querySelectorAll('[data-ls]').forEach(b => b.onclick = async () => {
    const st = b.dataset.ls; let note;
    if (st === 'declined' || st === 'accepted') { note = await askText(t('un_l_note_q')); if (note === null) return; }
    const patch = { status: st }; if (note) patch.teacher_note = note;
    const { error } = await sb.from('uni_letters').update(patch).eq('id', +b.dataset.id);
    if (error) return toast(niceError(error), 'err');
    flushTelegram(); await load(); route();
  });
  v.querySelectorAll('[data-up]').forEach(inp => inp.onchange = async () => {
    const f = inp.files[0]; inp.value = ''; if (!f) return;
    if (f.type !== 'application/pdf') return toast(t('un_pdf_only'), 'err');
    try {
      const up = await r2Upload(f, { purpose: 'uni-letter', name: f.name });
      const { error } = await sb.from('uni_letters').update({ letter_file: 'r2:' + up.id, status: 'written' }).eq('id', +inp.dataset.up);
      if (error) throw error;
      toast(t('un_saved')); flushTelegram(); await load(); route();
    } catch (e) { toast(niceError(e), 'err'); }
  });
  v.querySelectorAll('[data-view]').forEach(b => b.onclick = async () => { const x = LETTERS.find(l => l.id === +b.dataset.view); const url = await signedUrl(x.letter_file); if (url) window.open(url, '_blank', 'noopener'); });
  v.querySelectorAll('[data-ldel]').forEach(b => b.onclick = async () => {
    if (!(await ask(t('un_l_cancel_q'), { danger: true }))) return;
    const { error } = await sb.from('uni_letters').delete().eq('id', +b.dataset.ldel);
    if (error) return toast(niceError(error), 'err');
    await load(); route();
  });
}
function askText(label) {
  return new Promise((resolve) => {
    const d = document.createElement('dialog'); d.className = 'ask ask-form';
    d.innerHTML = `<form><label for="atx">${esc(label)}</label><textarea id="atx" rows="3" maxlength="1000"></textarea>
      <div class="ask-btns"><button type="button" class="btn ghost" value="0">${esc(t('cancel'))}</button><button type="submit" class="btn">${esc(t('save'))}</button></div></form>`;
    document.body.appendChild(d); d.showModal();
    const end = (v) => { d.close(); d.remove(); resolve(v); };
    d.querySelector('[value="0"]').onclick = () => end(null);
    d.addEventListener('cancel', (e) => { e.preventDefault(); end(null); });
    d.querySelector('form').onsubmit = (e) => { e.preventDefault(); end(d.querySelector('#atx').value.trim()); };
    d.querySelector('#atx').focus();
  });
}
async function requestLetter() {
  const d = document.createElement('dialog'); d.className = 'un-dlg';
  const unis = [...new Set(APPS.filter(a => a.student_id === MY_SID && !['rejected', 'withdrawn'].includes(a.stage)).map(a => uniName(a.university_id)))].join(', ');
  d.innerHTML = `<form novalidate><div class="un-dlg-h"><h2>${icon('send', 18)} ${esc(t('un_l_request'))}</h2><button type="button" class="iconbtn" data-x>${icon('x', 18)}</button></div>
    <p class="un-tip">${icon('chat', 15)} ${esc(t('un_l_tip'))}</p>
    <div class="un-f"><label class="un-wide">${esc(t('un_l_teacher'))}<select id="lT"><option value="">—</option>${(RECS || []).map(r => `<option value="${r.id}">${esc(r.full_name)}${r.subject || r.job_title ? ' — ' + esc(r.subject || r.job_title) : ''}</option>`).join('')}</select></label>
      <label class="un-wide">${esc(t('un_l_unis'))}<input id="lU" maxlength="600" value="${esc(unis)}"></label>
      <label>${esc(t('un_l_due'))}<input id="lD" type="date"></label>
      <label class="un-wide">${esc(t('un_l_msg'))}<textarea id="lM" rows="5" maxlength="3000" placeholder="${esc(t('un_l_msg_ph'))}"></textarea></label></div>
    <p class="err" hidden></p>
    <div class="un-dlg-f"><span></span><div><button type="button" class="btn ghost" data-x>${esc(t('cancel'))}</button> <button type="submit" class="btn">${icon('send', 15)} ${esc(t('un_l_request'))}</button></div></div></form>`;
  document.body.appendChild(d); d.showModal();
  const ldraft = keepDraft('letter-' + MY_SID, ['lM', 'lU'], d.querySelector('.un-f'));
  const close = () => { d.close(); d.remove(); };
  d.querySelectorAll('[data-x]').forEach(b => b.onclick = close); d.addEventListener('cancel', (e) => { e.preventDefault(); close(); });
  d.querySelector('form').onsubmit = async (e) => {
    e.preventDefault();
    const teacher = d.querySelector('#lT').value;
    if (!teacher) { const er = d.querySelector('.err'); er.textContent = t('un_l_choose'); er.hidden = false; return; }
    const { error } = await sb.from('uni_letters').insert({ student_id: MY_SID, teacher_id: teacher, universities: d.querySelector('#lU').value.trim() || null,
      due_date: d.querySelector('#lD').value || null, message: d.querySelector('#lM').value.trim() || null });
    if (error) { const er = d.querySelector('.err'); er.textContent = niceError(error); er.hidden = false; return; }
    ldraft.clear(); close(); toast(t('un_l_sent_ok')); flushTelegram(); await load(); route();
  };
}
function flushTelegram() {
  sb.auth.getSession().then(({ data }) => { const tok = data.session?.access_token; if (tok) fetch(SUPABASE_URL + '/functions/v1/notify', { method: 'POST', body: JSON.stringify({ action: 'flush' }), headers: { Authorization: 'Bearer ' + tok, apikey: SUPABASE_KEY, 'Content-Type': 'application/json' } }).catch(() => {}); });
}

/* ---------------- staff: results report (CIS, website, leadership) ---------------- */
function viewReport() {
  const years = [...new Set(allApps().map(a => a.intake_year).filter(Boolean))].sort().reverse();
  const f = JSON.parse(sessionStorage.getItem('un-r') || '{}');
  const y = f.y && years.map(String).includes(f.y) ? f.y : String(years[0] || new Date().getFullYear());
  const list = allApps().filter(a => String(a.intake_year) === y);
  const byU = {}; list.forEach(a => { const k = a.university_id; byU[k] = byU[k] || { a: 0, o: 0, e: 0, s: [], pk: {} }; byU[k].a += GROUPS.plan.includes(a.stage) ? 0 : 1; if (GOOD.includes(a.stage)) byU[k].o++; if (a.stage === 'enrolled') byU[k].e++; if (a.scholarship_amount && GOOD.includes(a.stage)) byU[k].s.push(money(a.scholarship_amount, a.scholarship_currency));
    const pk = GOOD.includes(a.stage) && payKind(a); if (pk) byU[k].pk[pk] = (byU[k].pk[pk] || 0) + 1; });
  const pkN = (k) => list.filter(a => GOOD.includes(a.stage) && payKind(a) === k).length;
  const pkTxt = (pk) => ['grant', 'kontrakt', 'kvota'].filter(k => pk[k]).map(k => `${t('un_pk_' + k)} ${pk[k]}`).join(' · ');
  const urows = Object.entries(byU).filter(([, v]) => v.a).sort((p, q) => q[1].o - p[1].o || q[1].a - p[1].a);
  const enrolled = list.filter(a => a.stage === 'enrolled');
  const applicants = new Set(list.filter(a => !GROUPS.plan.includes(a.stage)).map(a => a.student_id)).size;
  $('acts').innerHTML = `<select id="ry" class="un-sel">${(years.length ? years : [y]).map(v => `<option ${String(v) === y ? 'selected' : ''}>${v}</option>`).join('')}</select>
    <button class="btn ghost" id="rCsv">${icon('download', 16)} ${esc(t('un_excel'))}</button><button class="btn" id="rPrint">${icon('file', 16)} ${esc(t('un_print'))}</button>`;
  const body = `<h2 class="un-rh">${esc(t('un_report_h', { y }))}</h2>
    <div class="stats un-stats">${[['users', applicants, 'un_k_submitted'], ['check', list.filter(a => GOOD.includes(a.stage)).length, 'un_k_offers'], ['grad', enrolled.length, 'un_k_enrolled'], ['globe', new Set(urows.map(([k]) => UNIS[k]?.country)).size, 'un_country']].concat(pkN('grant') + pkN('kontrakt') + pkN('kvota') ? [['star', pkN('grant'), 'un_pk_grant'], ['book', pkN('kontrakt'), 'un_pk_kontrakt'], ['flag', pkN('kvota'), 'un_pk_kvota']] : []).map(([ic, v, l]) => `<div class="card stat"><div class="ic">${icon(ic, 22)}</div><div><div class="k">${esc(t(l))}</div><div class="v">${v}</div></div></div>`).join('')}</div>
    <div class="card tk-table-wrap"><h3>${esc(t('un_by_uni'))}</h3><table class="tk-table"><thead><tr><th>${esc(t('un_university'))}</th><th>${esc(t('un_country'))}</th><th>${esc(t('un_col_apps'))}</th><th>${esc(t('un_col_offers'))}</th><th>${esc(t('un_col_enrolled'))}</th><th>${esc(t('un_k_sch'))}</th></tr></thead><tbody>
      ${urows.map(([k, v]) => `<tr><td><b>${esc(uniName(+k))}</b></td><td>${esc(UNIS[k]?.country || '')}</td><td>${v.a}</td><td>${v.o}</td><td>${v.e}</td><td>${esc([v.s.join(', '), pkTxt(v.pk)].filter(Boolean).join(' · '))}</td></tr>`).join('') || `<tr><td colspan="6" class="muted">—</td></tr>`}</tbody></table></div>
    <div class="card tk-table-wrap"><h3>${esc(t('un_report_enrolled'))}</h3><table class="tk-table"><thead><tr><th>${esc(t('un_student'))}</th><th>${esc(t('class'))}</th><th>${esc(t('un_university'))}</th><th>${esc(t('un_program'))}</th><th>${esc(t('un_scholarship'))}</th></tr></thead><tbody>
      ${enrolled.map(a => `<tr><td>${esc(stuName(a.student_id))}</td><td>${esc(stuClass(a.student_id))}</td><td>${esc(uniName(a.university_id))}</td><td>${esc(a.program || '')}</td><td>${esc(money(a.scholarship_amount, a.scholarship_currency) || (payKind(a) ? t('un_pk_' + payKind(a)) : a.scholarship_note || ''))}</td></tr>`).join('') || `<tr><td colspan="5" class="muted">—</td></tr>`}</tbody></table></div>`;
  $('view').innerHTML = body;
  $('ry').onchange = () => { sessionStorage.setItem('un-r', JSON.stringify({ y: $('ry').value })); viewReport(); };
  $('rCsv').onclick = () => downloadCsv(`universities-${y}.csv`, [[t('un_student'), t('class'), t('un_university'), t('un_country'), t('un_program'), t('un_stage'), t('un_cat'), t('un_deadline'), t('un_amount'), t('un_currency'), t('un_scholarship')],
    ...list.map(a => [stuName(a.student_id), stuClass(a.student_id), uniName(a.university_id), UNIS[a.university_id]?.country || '', a.program || '', t('un_st_' + a.stage), a.category ? t('un_cat_' + a.category) : '', a.deadline || '', a.scholarship_amount ?? '', a.scholarship_currency || '', payKind(a) ? t('un_pk_' + payKind(a)) : a.scholarship_note || ''])]);
  $('rPrint').onclick = () => { $('printArea').innerHTML = `<header class="un-ph"><img src="/logo-512.png" alt=""><div><b>${esc({ kaa: 'Kegeyli rayonı qánigelestirilgen mektebi', en: 'Kegeyli District Specialized School', uz: 'Kegeyli tumani ixtisoslashtirilgan maktabi', ru: 'Кегейлийская районная специализированная школа' }[LANG] || 'Kegeyli QM')}</b><small>kegeyliqm.uz</small></div></header>` + body; window.print(); };
}
