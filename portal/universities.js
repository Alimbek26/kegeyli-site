// University applications tracker (sql/27). Students: own list (letter requests: letters.html). Class teachers / admins: overview,
// each student's list (with "checked" mark), results report. Any staff member: letter requests addressed to them.
const $ = (id) => document.getElementById(id);
const isAdmin = () => ME?.profile?.role === 'admin';
function nameColor(n) { let h = 0; for (const ch of n || '') h = (h * 31 + ch.charCodeAt(0)) % 360; return `hsl(${h} 45% 40%)`; }
let ME = null, STAFF = false, COUNSEL = false, MY_SID = null;
let HEADS = [];   // class ids where I am the class teacher (an admin sees every class)
let APPS = [], PAST = [], UNIS = {}, LETTERS = [], STUDENTS = {}, UCLS = {}, NAMES = {}, RECS = null;
const STAGES = ['considering', 'preparing', 'submitted', 'interview', 'offer', 'conditional', 'waitlist', 'rejected', 'withdrawn', 'enrolled'];
const GROUPS = { plan: ['considering', 'preparing'], sent: ['submitted', 'interview'], result: ['offer', 'conditional', 'waitlist', 'rejected', 'withdrawn', 'enrolled'] };
const GOOD = ['offer', 'conditional', 'enrolled'];
// Uzbekistan admission result written in scholarship_note (Notion import, or typed by the counselor)
const payKind = (a) => { const n = (a.scholarship_note || '').toLowerCase(); return /grant|грант/.test(n) ? 'grant' : /kvota|quota|квот/.test(n) ? 'kvota' : /kontrakt|contract|контракт/.test(n) ? 'kontrakt' : null; };
const CHECK_DEFAULT = ['form', 'transcript', 'passport', 'tests', 'essay', 'letters', 'fee'];
// Universities in Uzbekistan: one online registration, no essay or letters. A university's own list (universities.docs, sql/96) comes first.
const CHECK_UZ = ['uzreg', 'passport', 'attestat', 'uzcert', 'uzpermit'];
const isUz = (country) => /^[ou]zbeki?st/.test(normName(country));
const checkTpl = (u) => (Array.isArray(u?.docs) && u.docs.length ? u.docs : (isUz(u?.country) ? CHECK_UZ : CHECK_DEFAULT).map(k => ({ k }))).map(x => (x.k ? { k: x.k, done: false } : { t: x.t, done: false }));
const hasInfo = () => Object.values(UNIS).some(u => 'info_checked_on' in u);   // false until sql/96 has been run
const hasFind = () => Object.values(UNIS).some(u => 'subjects' in u);           // false until sql/97 has been run
const httpUrl = (v) => (v && !/^https?:\/\//i.test(v) ? 'https://' + v : v);
const START_GRADE = 11;
const CURRENCIES = ['USD', 'EUR', 'GBP', 'KRW', 'UZS', 'TRY', 'RUB', 'KZT', 'CNY', 'JPY', 'HUF', 'MYR', 'HKD', 'AED', 'SAR'];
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
    const [st, cl] = await Promise.all([sb.from('students').select('id, full_name, current_class_id, status, student_code, left_reason, profile_id').range(0, 4999), sb.from('classes').select('id, name, year_id, grade')]);
    STUDENTS = Object.fromEntries((st.data || []).map(s => [s.id, s]));
    UCLS = Object.fromEntries((cl.data || []).map(c => [c.id, c]));
    // former pupils' results (e.g. graduates imported from Notion) are history: only the Report and the student's own list use them
    PAST = APPS.filter(a => STUDENTS[a.student_id] && STUDENTS[a.student_id].status !== 'studying');
    APPS = APPS.filter(a => !PAST.includes(a));
    // a student list is "mine to counsel" when I am an admin or I can see applications of that class
    // every staff member can read all pupils' names, but applications only of the own class: the "not started" list must use HEADS
    HEADS = isAdmin() ? [] : ((await sb.from('teacher_classes').select('class_id').eq('profile_id', ME.user.id).eq('role', 'head')).data || []).map(x => x.class_id);
    COUNSEL = isAdmin() || APPS.length > 0 || HEADS.length > 0;
    const ids = [...new Set(LETTERS.flatMap(x => [x.teacher_id]))].filter(i => !NAMES[i]);
    if (ids.length) { const { data } = await sb.rpc('task_names', { ids }); (data || []).forEach(p => { NAMES[p.id] = p.full_name; }); }
  } else if (MY_SID) {
    STUDENTS[MY_SID] = { id: MY_SID, full_name: ME.profile.full_name };
  }
}

/* ---------------- routing ---------------- */
function route() {
  const h = location.hash.slice(1);
  const find = hasFind() ? ['find'] : [];
  const tabs = STAFF ? (COUNSEL ? ['overview', ...(startPool().length ? ['start'] : []), 'students', ...find, 'unis', 'letters', 'report'] : ['letters']) : ['mine', ...find, 'letters'];
  const one = /^s[0-9a-f-]{36}$/i.test(h), app1 = /^a\d+$/.test(h);   // one student / one application (not the tabs "start", "students")
  let tab = one && STAFF && COUNSEL ? 'students' : app1 ? (STAFF ? 'students' : 'mine') : (tabs.includes(h) ? h : tabs[0]);
  $('sub').textContent = t(STAFF ? 'un_sub_staff' : 'un_sub_student');
  if (h === 'letters' || tab === 'letters') return location.replace('letters.html');   // old links, reminders, teachers with no other tab
  $('tabs').innerHTML = tabs.map(k => `<a href="${k === 'letters' ? 'letters.html' : '#' + k}" class="${k === tab ? 'on' : ''}">${esc(t('un_tab_' + k))}${k === 'start' && notStarted().length ? ` <b class="tk-count">${notStarted().length}</b>` : ''}${k === 'letters' && myLetterInbox().filter(x => x.status === 'requested').length ? ` <b class="tk-count">${myLetterInbox().filter(x => x.status === 'requested').length}</b>` : ''}</a>`).join('');
  { const on = $('tabs').querySelector('.on'); if (on) $('tabs').scrollLeft = on.offsetLeft - $('tabs').offsetLeft - 20; }   // phones: the open tab is in view
  $('acts').innerHTML = '';
  if (app1) {   // a reminder link: open that application
    const app = allApps().find(x => x.id === +h.slice(1));
    if (app) { STAFF ? viewStudent(app.student_id) : viewMine(); setTimeout(() => openApp(app.student_id, app), 50); return; }
  }
  if (tab === 'mine') return viewMine();
  if (tab === 'overview') return viewOverview();
  if (tab === 'students') return one ? viewStudent(h.slice(1)) : viewStudents();
  if (tab === 'start') return viewStart();
  if (tab === 'find') return viewFind();
  if (tab === 'unis') return viewUnis();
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
  if (!mine.length) return `<div class="card un-empty">${emptyState('globe', t(STAFF ? 'un_empty_staff' : 'un_empty_mine'))}${hasFind() ? `<p><a class="btn ghost" href="#find">${icon('search', 16)} ${esc(t('un_tab_find'))}</a></p>` : ''}<p class="muted small">${esc(t('un_cat_help'))}</p></div>`;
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
      ${a.fee_waiver && GROUPS.plan.includes(a.stage) ? `<span class="un-wv-${esc(a.fee_waiver)}">${esc(t('un_waiver'))}: ${esc(t('un_wv_' + a.fee_waiver))}</span>` : ''}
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
async function openApp(sid, app, uni) {   // uni = chosen in the finder, only for a new application
  const a = app || { stage: 'considering', round: 'regular', checklist: checkTpl(null), intake_year: new Date().getMonth() >= 8 ? new Date().getFullYear() + 1 : new Date().getFullYear() };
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
      <div class="un-wide un-info" id="fInfo" hidden></div>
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
      <label>${esc(t('un_waiver'))}<select id="fWaiv"><option value="">—</option>${opt(['requested', 'yes', 'no'], a.fee_waiver, 'un_wv_')}</select></label>
      <label>${esc(t('un_submitted_on'))}<input id="fSub" type="date" value="${esc(a.submitted_on || '')}"></label>
      <label>${esc(t('un_decision_on'))}<input id="fDec" type="date" value="${esc(a.decision_on || '')}"></label>
      <label class="un-wide">${esc(t('un_portal'))}<input id="fUrl" type="url" placeholder="https://" value="${esc(a.portal_url || '')}"></label>
      <fieldset class="un-wide un-ck"><legend>${esc(t('un_checklist'))}</legend><div id="fCk">${(a.checklist || []).map((x, i) => ckRow(x, i)).join('')}</div>
        <div class="un-tpl"><span>${esc(t('un_tpl'))}</span><button type="button" class="btn ghost sm" data-tpl="uz">${esc(t('un_tpl_uz'))}</button><button type="button" class="btn ghost sm" data-tpl="abroad">${esc(t('un_tpl_abroad'))}</button></div>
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
  // what the school knows about the chosen university; a NEW application takes the deadline, the link and the documents from it,
  // but never over something the person has already typed or ticked
  const auto = { fDl: '', fUrl: '', ck: JSON.stringify(a.checklist || []) };
  const fillUni = () => {
    const u = findUni(d.querySelector('#fUni').value), box = d.querySelector('#fInfo');
    box.innerHTML = u ? infoHtml(u) : ''; box.hidden = !box.innerHTML;
    if (app) return;
    const put = (id, v) => { const el = d.querySelector('#' + id); if (el.value === auto[id]) { el.value = v || ''; auto[id] = el.value; } };
    put('fDl', u?.deadline && daysTo(u.deadline) >= 0 ? u.deadline : ''); put('fUrl', u?.apply_url);
    setTpl(u || { country: d.querySelector('#nCountry').value });
  };
  const setTpl = (u) => {
    if (JSON.stringify(ck()) !== auto.ck) return;
    const list = checkTpl(u); d.querySelector('#fCk').innerHTML = list.map((x, i) => ckRow(x, i)).join(''); auto.ck = JSON.stringify(list);
  };
  d.querySelector('#fUni').addEventListener('change', fillUni);
  d.querySelector('#nCountry').addEventListener('change', () => { if (!app && !findUni(d.querySelector('#fUni').value)) fillUni(); });
  // the two ready-made lists: ticks and own documents stay
  d.querySelectorAll('[data-tpl]').forEach(b => b.onclick = () => {
    const now = ck(), done = new Set(now.filter(x => x.done && x.k).map(x => x.k)), keys = b.dataset.tpl === 'uz' ? CHECK_UZ : CHECK_DEFAULT;
    const list = [...keys.map(k => ({ k, done: done.has(k) })), ...now.filter(x => x.t || (x.done && !keys.includes(x.k)))];
    d.querySelector('#fCk').innerHTML = list.map((x, i) => ckRow(x, i)).join('');
  });
  // checklist
  const ck = () => [...d.querySelectorAll('#fCk .un-ck-row')].map(r => ({ ...(r.dataset.k ? { k: r.dataset.k } : { t: r.dataset.t }), done: r.querySelector('input').checked }));
  d.querySelector('#fCkAdd').onclick = () => {
    const v = d.querySelector('#fCkNew').value.trim(); if (!v) return;
    d.querySelector('#fCk').insertAdjacentHTML('beforeend', ckRow({ t: v, done: false }, Date.now())); d.querySelector('#fCkNew').value = '';
  };
  if (app) fillUni();
  else if (uni) { d.querySelector('#fUni').value = uniLabel(uni); d.querySelector('#fUni').dispatchEvent(new Event('change')); }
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
      category: d.querySelector('#fCat').value || null, round: d.querySelector('#fRound').value, deadline: val('#fDl'), fee_waiver: d.querySelector('#fWaiv').value || null, submitted_on: val('#fSub'), decision_on: val('#fDec'),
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
  $('addFor').onclick = () => addForStudent();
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
async function addForStudent(uni) {
  const d = document.createElement('dialog'); d.className = 'un-dlg';
  const opts = Object.values(STUDENTS).filter(s => s.status === 'studying').sort((a, b) => (UCLS[b.current_class_id]?.name || '').localeCompare(UCLS[a.current_class_id]?.name || '', undefined, { numeric: true }) || a.full_name.localeCompare(b.full_name));
  d.innerHTML = `<form><div class="un-dlg-h"><h2>${icon('user', 18)} ${esc(t('un_choose_student'))}</h2><button type="button" class="iconbtn" data-x>${icon('x', 18)}</button></div>
    <input id="sPick" list="sList" autocomplete="off" placeholder="${esc(t('gs_ph'))}"><datalist id="sList">${opts.map(s => `<option value="${esc(s.full_name + ' — ' + (UCLS[s.current_class_id]?.name || ''))}">`).join('')}</datalist>
    <div class="un-dlg-f"><span></span><div><button type="submit" class="btn">${esc(t(uni ? 'un_add' : 'un_open_list'))}</button></div></div></form>`;
  document.body.appendChild(d); d.showModal();
  const close = () => { d.close(); d.remove(); };
  d.querySelector('[data-x]').onclick = close; d.addEventListener('cancel', (e) => { e.preventDefault(); close(); });
  d.querySelector('form').onsubmit = (e) => { e.preventDefault(); const v = d.querySelector('#sPick').value; const s = opts.find(x => v === x.full_name + ' — ' + (UCLS[x.current_class_id]?.name || '')) || opts.find(x => normName(x.full_name) === normName(v.split(' — ')[0]));
    if (!s) return; close(); if (uni) return openApp(s.id, null, uni); location.hash = '#s' + s.id; setTimeout(() => openApp(s.id, null), 80); };
  d.querySelector('#sPick').focus();
}

/* ---------------- staff: final-year students without any application ---------------- */
// who should have a list: 11th grade, at school now; a class teacher only for the own class
const startPool = () => Object.values(STUDENTS).filter(s => s.status === 'studying' && UCLS[s.current_class_id]?.grade === START_GRADE && (isAdmin() || HEADS.includes(s.current_class_id)));
const notStarted = () => { const have = new Set(allApps().map(a => a.student_id)); return startPool().filter(s => !have.has(s.id)); };
let START_F = { c: '', acc: false };
function viewStart() {
  const pool = startPool(), none = notStarted(), done = pool.length - none.length;
  const noAcc = none.filter(s => !s.profile_id).length;
  const cls = [...new Set(pool.map(s => s.current_class_id))].map(id => UCLS[id]).sort((a, b) => a.name.localeCompare(b.name, undefined, { numeric: true }));
  const list = none.filter(s => (!START_F.c || String(s.current_class_id) === START_F.c) && (!START_F.acc || !s.profile_id))
    .sort((a, b) => stuClass(a.id).localeCompare(stuClass(b.id), undefined, { numeric: true }) || a.full_name.localeCompare(b.full_name));
  $('view').innerHTML = `<div class="card un-go"><div class="un-go-h"><b>${esc(t('un_go_done', { a: done, b: pool.length }))}</b><span class="muted">${esc(t('un_go_help'))}</span></div>
      <div class="un-prog"><i style="width:${pool.length ? Math.round(done / pool.length * 100) : 0}%"></i></div>
      ${noAcc ? `<p class="un-warn">${icon('user', 14)} ${esc(t('un_go_noacc_n', { n: noAcc }))}</p>` : ''}</div>
    <div class="un-filters"><select id="goC" aria-label="${esc(t('class'))}"><option value="">${esc(t('un_all_classes'))}</option>${cls.map(c => `<option value="${c.id}" ${String(c.id) === START_F.c ? 'selected' : ''}>${esc(c.name)}</option>`).join('')}</select>
      <label class="un-go-acc"><input type="checkbox" id="goAcc" ${START_F.acc ? 'checked' : ''}> ${esc(t('un_go_only'))}</label></div>
    ${list.length ? `<div class="card"><ul class="un-go-list">${list.map(s => `<li><span class="avatar" style="--c:${nameColor(s.full_name)}">${esc(initials(s.full_name))}</span>
      <div><a href="student.html?id=${esc(s.id)}"><b>${esc(s.full_name)}</b></a><small class="muted">${esc(stuClass(s.id))}${s.profile_id ? '' : ` · <span class="un-go-na">${esc(t('un_go_noacc'))}</span>`}</small></div>
      <button class="btn ghost sm" data-go="${esc(s.id)}" aria-label="${esc(t('un_add') + ': ' + s.full_name)}">${icon('plus', 15)} <span>${esc(t('un_university'))}</span></button></li>`).join('')}</ul></div>`
      : `<div class="card">${emptyState('check', t(none.length ? 'gs_none' : 'un_go_all'))}</div>`}`;
  $('goC').onchange = () => { START_F.c = $('goC').value; viewStart(); };
  $('goAcc').onchange = () => { START_F.acc = $('goAcc').checked; viewStart(); };
  $('view').querySelectorAll('[data-go]').forEach(b => b.onclick = () => openApp(b.dataset.go, null));
}

/* ---------------- everybody: find a university (sql/97) ---------------- */
const UNI_SUBJ = ['it', 'eng', 'sci', 'med', 'biz', 'law', 'hum', 'soc', 'art', 'agr', 'edu'];
const LANG_IDS = ['en', 'ru', 'uz', 'kaa', 'kk', 'tr', 'ko', 'zh', 'hu', 'de'];
const COSTS = [3000, 5000, 10000, 20000], IELTS_OPT = [5, 5.5, 6, 6.5, 7, 7.5], SAT_OPT = [1000, 1100, 1200, 1300, 1400, 1500];
// Rough US dollars for ONE unit, only to compare yearly costs in the filter and for the "about … USD" text. Look at them once a year.
const USD_RATE = { USD: 1, EUR: 1.1, GBP: 1.3, KRW: 0.0007, UZS: 0.00008, TRY: 0.024, RUB: 0.012, KZT: 0.0019, CNY: 0.14, JPY: 0.0065, HUF: 0.0028, MYR: 0.23, HKD: 0.128, AED: 0.272, SAR: 0.267 };
const costUsd = (u) => (u.cost_year == null ? null : USD_RATE[u.cost_currency] ? Number(u.cost_year) * USD_RATE[u.cost_currency] : null);
const COUNTRY_IDS = { 'south korea': 'kr', korea: 'kr', turkey: 'tr', 'türkiye': 'tr', kazakhstan: 'kz', china: 'cn', hungary: 'hu', india: 'in', japan: 'jp', germany: 'de', italy: 'it', bulgaria: 'bg', kyrgyzstan: 'kg', 'saudi arabia': 'sa', 'united arab emirates': 'ae', uae: 'ae', 'hong kong': 'hk', qatar: 'qa', lithuania: 'lt', estonia: 'ee', azerbaijan: 'az', 'united states': 'us', usa: 'us' };
const countryId = (c) => (isUz(c) ? 'uz' : COUNTRY_IDS[String(c || '').trim().toLowerCase()] || null);
const countryName = (c) => { const i = countryId(c); return i ? t('un_co_' + i) : c; };
const countryKey = (c) => countryId(c) || String(c || '').trim().toLowerCase();
const FIND0 = { q: '', c: '', s: '', cost: '', sch: '', ielts: '', sat: '' };
let FIND = (() => { try { return { ...FIND0, ...JSON.parse(sessionStorage.getItem('un-find') || '{}') }; } catch { return { ...FIND0 }; } })();
// 'yes' | 'no' | 'unknown': a university whose cost, scholarship or scores the school does not know is shown apart, never hidden as "no"
function findMatch(u, f) {
  if (f.q) {
    const hay = normName([u.name, u.city, u.country, countryName(u.country)].filter(Boolean).join(' '));
    if (!normName(f.q).split(' ').every(w => hay.includes(w))) return 'no';
  }
  if (f.c && countryKey(u.country) !== f.c) return 'no';
  const res = [];
  if (f.s) res.push(u.subjects?.length ? u.subjects.includes(f.s) : null);
  if (f.cost) res.push(costUsd(u) == null ? null : costUsd(u) <= +f.cost);
  if (f.sch) res.push(u.scholarship ? (f.sch === 'full' ? u.scholarship === 'full' : u.scholarship !== 'none') : null);
  if (f.ielts) res.push(u.ielts_min == null ? null : Number(u.ielts_min) <= +f.ielts);
  if (f.sat) res.push(u.sat_min == null ? null : u.sat_min <= +f.sat);
  return res.includes(false) ? 'no' : res.includes(null) ? 'unknown' : 'yes';
}
function findCard(u) {
  const mine = !STAFF && APPS.some(a => a.student_id === MY_SID && a.university_id === u.id);
  const open = u.deadline && daysTo(u.deadline) >= 0, usd = costUsd(u);
  const row = (k, v) => (v ? `<div><dt>${esc(k)}</dt><dd>${v}</dd></div>` : '');
  const more = [row(t('un_f_sch_about'), esc(u.scholarship_note || '')), row(t('un_i_tests'), esc(u.tests || '')), row(t('un_ck_fee'), esc(u.fee || '')), row(t('un_i_docs_short'), esc(docNames(u))), row(t('un_notes'), esc(u.info_note || ''))].join('');
  const link = u.website || u.apply_url;
  return `<article class="card un-fc"><div class="un-card-h"><b>${esc(u.name)}</b></div>
    <small class="muted">${esc([countryName(u.country), u.city].filter(Boolean).join(', '))}${u.study_langs?.length ? ' · ' + esc(u.study_langs.map(l => t('un_lg_' + l)).join(', ')) : ''}</small>
    <div class="un-tags">${open ? `<span class="un-dl ${dlClass(u.deadline)}">${icon('clock', 12)} ${esc(fmtDate(u.deadline))} · ${esc(dlText(u.deadline))}</span>` : ''}
      ${['full', 'partial'].includes(u.scholarship) ? `<span class="un-sch">${icon('award', 12)} ${esc(t('un_f_sch_' + u.scholarship))}</span>` : ''}</div>
    <dl>${row(t('un_f_cost'), u.cost_year == null ? '' : `${esc(t('un_f_from', { n: money(u.cost_year, u.cost_currency) }))}${u.cost_currency !== 'USD' && usd != null ? ` <span class="muted">≈ ${esc(money(Math.round(usd / 100) * 100, 'USD'))}</span>` : ''}`)}
      ${row(t('un_f_scores'), esc([u.ielts_min != null ? 'IELTS ' + Number(u.ielts_min).toFixed(1) : '', u.sat_min != null ? 'SAT ' + u.sat_min : ''].filter(Boolean).join(' · ')))}
      ${row(t('un_f_subj'), esc((u.subjects || []).map(s => t('un_sj_' + s)).join(', ')))}</dl>
    ${more ? `<details><summary>${esc(t('un_f_more'))}</summary><dl>${more}</dl></details>` : ''}
    <div class="un-fc-f"><div>${checkedHtml(u)}${link ? `<a href="${esc(link)}" target="_blank" rel="noopener">${esc(t('un_i_site'))}</a>` : ''}</div>
      ${mine ? `<span class="un-chk">${icon('check', 14)} ${esc(t('un_f_mine'))}</span>` : `<button class="btn sm" data-pick="${u.id}" aria-label="${esc(t(STAFF ? 'un_add_for' : 'un_f_add') + ': ' + u.name)}">${icon('plus', 15)} ${esc(t(STAFF ? 'un_add_for' : 'un_f_add'))}</button>`}</div></article>`;
}
function viewFind() {
  const all = Object.values(UNIS);
  const cn = {}; all.forEach(u => { cn[countryKey(u.country)] = countryName(u.country); });
  const sel = (id, label, opts) => `<label>${esc(t(label))}<select data-f="${id}"><option value="">${esc(t('un_f_any'))}</option>${opts.map(([v, n]) => `<option value="${esc(v)}" ${String(v) === FIND[id] ? 'selected' : ''}>${esc(n)}</option>`).join('')}</select></label>`;
  $('view').innerHTML = `<div class="card un-find"><label class="un-find-q">${esc(t('un_f_q'))}<input type="search" data-f="q" value="${esc(FIND.q)}" placeholder="${esc(t('un_f_q_ph'))}" autocomplete="off"></label>
      ${sel('c', 'un_country', Object.entries(cn).sort((a, b) => a[1].localeCompare(b[1])))}
      ${sel('s', 'un_f_subj', UNI_SUBJ.map(s => [s, t('un_sj_' + s)]))}
      ${sel('cost', 'un_f_cost', COSTS.map(c => [c, t('un_f_upto', { n: money(c, 'USD') })]))}
      ${sel('sch', 'un_scholarship', [['any', t('un_f_sch_any')], ['full', t('un_f_sch_full')]])}
      ${sel('ielts', 'un_f_ielts', IELTS_OPT.map(x => [x, x.toFixed(1)]))}
      ${sel('sat', 'un_f_sat', SAT_OPT.map(x => [x, x]))}</div>
    <div id="findRes"></div><p class="muted small un-find-tip">${esc(t('un_f_tip'))}</p>`;
  const draw = () => {
    const f = FIND, hit = { yes: [], no: [], unknown: [] };
    all.forEach(u => hit[findMatch(u, f)].push(u));
    // open deadlines first (the nearest on top), then universities we know more about, then by name
    const key = (u) => (u.deadline && daysTo(u.deadline) >= 0 ? u.deadline : u.info_checked_on ? '9998' : '9999');
    const sort = (l) => l.sort((a, b) => key(a).localeCompare(key(b)) || a.name.localeCompare(b.name));
    const any = Object.values(f).some(Boolean);
    $('findRes').innerHTML = `<div class="un-find-n"><b role="status">${esc(t('un_f_n', { n: hit.yes.length }))}</b>${any ? `<button class="btn ghost sm" id="findClr">${icon('x', 14)} ${esc(t('un_f_clear'))}</button>` : ''}</div>
      ${hit.yes.length ? `<div class="un-cards un-fcs">${sort(hit.yes).map(findCard).join('')}</div>` : `<div class="card">${emptyState('search', t('un_f_none'))}</div>`}
      ${hit.unknown.length ? `<section class="un-group un-unk"><h3>${esc(t('un_f_unknown'))} <span class="muted">${hit.unknown.length}</span></h3><p class="muted small">${esc(t('un_f_unknown_h'))}</p><div class="un-cards un-fcs">${sort(hit.unknown).map(findCard).join('')}</div></section>` : ''}`;
    if ($('findClr')) $('findClr').onclick = () => { FIND = { ...FIND0 }; sessionStorage.removeItem('un-find'); viewFind(); };
    $('findRes').querySelectorAll('[data-pick]').forEach(b => b.onclick = () => {
      const u = UNIS[b.dataset.pick];
      if (STAFF) return addForStudent(u);
      if (!MY_SID) return toast(t('un_not_linked'), 'err');
      openApp(MY_SID, null, u);
    });
  };
  $('view').querySelectorAll('[data-f]').forEach(el => el.addEventListener(el.tagName === 'SELECT' ? 'change' : 'input', () => {
    FIND[el.dataset.f] = el.value; try { sessionStorage.setItem('un-find', JSON.stringify(FIND)); } catch { /* private window */ } draw();
  }));
  draw();
}

/* ---------------- staff: universities and what we know about them (sql/96) ---------------- */
const infoOld = (u) => !u.info_checked_on || daysTo(u.info_checked_on) < -60;
const docNames = (u) => (Array.isArray(u.docs) ? u.docs : []).map(ckLabel).join(', ');
function checkedHtml(u) {
  return u.info_checked_on ? `<span class="un-chk ${infoOld(u) ? 'old' : ''}">${icon('check', 12)} ${esc(t('un_i_checked', { d: fmtDate(u.info_checked_on) }))}</span>`
    : `<span class="un-chk old">${esc(t('un_i_never'))}</span>`;
}
function infoHtml(u) {
  const rows = [[t('un_deadline'), u.deadline ? fmtDate(u.deadline) + (daysTo(u.deadline) < 0 ? ' — ' + t('un_i_past') : '') : ''], [t('un_i_tests'), u.tests], [t('un_ck_fee'), u.fee], [t('un_checklist'), docNames(u)], [t('un_notes'), u.info_note]].filter(x => x[1]);
  if (!rows.length) return '';
  const link = u.apply_url || u.website;
  return `<dl>${rows.map(([k, v]) => `<div><dt>${esc(k)}</dt><dd>${esc(v)}</dd></div>`).join('')}</dl>
    <p>${checkedHtml(u)}${link ? ` <a href="${esc(link)}" target="_blank" rel="noopener">${esc(t('un_i_site'))}</a>` : ''}</p>`;
}
function viewUnis() {
  const edit = isAdmin(), ready = hasInfo();
  if (edit) { $('acts').innerHTML = `<button class="btn" id="uniAdd">${icon('plus', 17)} ${esc(t('un_add'))}</button>`; $('uniAdd').onclick = () => openUni(null); }
  const n = {}; APPS.filter(a => GROUPS.plan.includes(a.stage)).forEach(a => { n[a.university_id] = (n[a.university_id] || 0) + 1; });
  // universities that students are planning now come first
  const list = Object.values(UNIS).sort((a, b) => (n[b.id] || 0) - (n[a.id] || 0) || a.name.localeCompare(b.name));
  $('view').innerHTML = `${edit && !ready ? `<p class="un-tip">${icon('flag', 15)} ${esc(t('un_i_nosql'))}</p>` : ''}
    ${list.length ? `<div class="un-cards un-unis">${list.map(u => `<article class="card un-uni"><div class="un-card-h"><b>${esc(u.name)}</b>${edit ? `<button class="iconbtn sm" data-uni="${u.id}" aria-label="${esc(t('edit') + ': ' + u.name)}">${icon('edit', 15)}</button>` : ''}</div>
      <small class="muted">${esc([u.country, u.city].filter(Boolean).join(', '))}${n[u.id] ? ' · ' + esc(t('un_i_planning', { n: n[u.id] })) : ''}</small>
      ${ready ? infoHtml(u) || `<p class="muted small">${esc(t('un_i_empty'))}</p>` : ''}</article>`).join('')}</div>` : `<div class="card">${emptyState('globe', t('un_i_empty'))}</div>`}`;
  $('view').querySelectorAll('[data-uni]').forEach(b => b.onclick = () => openUni(UNIS[b.dataset.uni]));
}
function openUni(u) {
  const ready = hasInfo(), x = u || {};
  const need = checkTpl(x), all = [...need.map(c => ({ ...c, done: true })), ...[...new Set([...CHECK_UZ, ...CHECK_DEFAULT, 'photo'])].filter(k => !need.some(c => c.k === k)).map(k => ({ k, done: false }))];
  const d = document.createElement('dialog'); d.className = 'un-dlg';
  const f = (id, label, v, attr = '') => `<label>${esc(t(label))}<input id="${id}" value="${esc(v || '')}" ${attr}></label>`;
  d.innerHTML = `<form novalidate><div class="un-dlg-h"><h2>${icon('globe', 18)} ${esc(u ? u.name : t('un_add'))}</h2><button type="button" class="iconbtn" data-x aria-label="${esc(t('cancel'))}">${icon('x', 18)}</button></div>
    <div class="un-f">${f('uName', 'un_uni_name', x.name, 'maxlength="200"')}${f('uCountry', 'un_country', x.country, 'maxlength="80"')}${f('uCity', 'un_city', x.city, 'maxlength="80"')}${f('uWeb', 'un_website', x.website, 'type="url" placeholder="https://"')}
    ${ready ? `${f('uDl', 'un_deadline', x.deadline, 'type="date"')}${f('uApply', 'un_portal', x.apply_url, 'type="url" placeholder="https://"')}
      ${f('uTests', 'un_i_tests', x.tests, `maxlength="400" placeholder="${esc(t('un_i_tests_ph'))}"`)}${f('uFee', 'un_ck_fee', x.fee, `maxlength="120" placeholder="${esc(t('un_i_fee_ph'))}"`)}
      <fieldset class="un-wide un-ck un-need"><legend>${esc(t('un_i_docs'))}</legend><div id="uCk">${all.map((c, i) => ckRow(c, i)).join('')}</div>
        <div class="un-ck-add"><input id="uCkNew" maxlength="80" placeholder="${esc(t('un_ck_add'))}"><button type="button" class="btn ghost sm" id="uCkAdd" aria-label="${esc(t('un_ck_add'))}">${icon('plus', 14)}</button></div></fieldset>
      ${hasFind() ? `<fieldset class="un-wide un-finder"><legend>${esc(t('un_f_legend'))}</legend>
        <div class="un-sjs">${UNI_SUBJ.map(s => `<label><input type="checkbox" data-sj="${s}" ${x.subjects?.includes(s) ? 'checked' : ''}> ${esc(t('un_sj_' + s))}</label>`).join('')}</div>
        <div class="un-f">${f('uCost', 'un_f_cost_in', x.cost_year, 'type="number" min="0" step="1"')}
          <label>${esc(t('un_currency'))}<select id="uCur">${CURRENCIES.map(c => `<option ${c === (x.cost_currency || 'USD') ? 'selected' : ''}>${c}</option>`).join('')}</select></label>
          <label>${esc(t('un_scholarship'))}<select id="uSch"><option value="">${esc(t('un_f_dk'))}</option>${['full', 'partial', 'none'].map(v => `<option value="${v}" ${v === x.scholarship ? 'selected' : ''}>${esc(t('un_f_sch_' + v))}</option>`).join('')}</select></label>
          ${f('uSchN', 'un_f_sch_about', x.scholarship_note, 'maxlength="400"')}
          ${f('uIelts', 'un_f_ielts_min', x.ielts_min, 'type="number" min="1" max="9" step="0.5"')}${f('uSat', 'un_f_sat_min', x.sat_min, 'type="number" min="400" max="1600" step="10"')}</div>
        <p class="muted small">${esc(t('un_f_langs'))}</p><div class="un-sjs">${LANG_IDS.map(l => `<label><input type="checkbox" data-lg="${l}" ${x.study_langs?.includes(l) ? 'checked' : ''}> ${esc(t('un_lg_' + l))}</label>`).join('')}</div></fieldset>` : ''}
      <label class="un-wide">${esc(t('un_notes'))}<textarea id="uNote" rows="2" maxlength="1000">${esc(x.info_note || '')}</textarea></label>
      <label class="un-wide un-checkbox"><input type="checkbox" id="uChecked"> ${esc(t('un_i_mark'))}</label>
      <p class="un-wide muted small">${checkedHtml(x)}</p>` : `<p class="un-wide un-tip">${esc(t('un_i_nosql'))}</p>`}</div>
    <p class="err" hidden></p><div class="un-dlg-f"><span></span><div><button type="button" class="btn ghost" data-x>${esc(t('cancel'))}</button> <button type="submit" class="btn">${icon('check', 16)} ${esc(t('save'))}</button></div></div></form>`;
  document.body.appendChild(d); d.showModal();
  const q = (id) => d.querySelector('#' + id), val = (id) => q(id).value.trim() || null;
  const close = () => { d.close(); d.remove(); };
  const err = (m) => { const e = d.querySelector('.err'); e.textContent = m; e.hidden = false; e.scrollIntoView({ block: 'nearest' }); };
  d.querySelectorAll('[data-x]').forEach(b => b.onclick = close); d.addEventListener('cancel', (e) => { e.preventDefault(); close(); });
  if (ready) {
    const add = () => { const v = q('uCkNew').value.trim(); if (!v) return; q('uCk').insertAdjacentHTML('beforeend', ckRow({ t: v, done: true }, 0)); q('uCkNew').value = ''; };
    q('uCkAdd').onclick = add; q('uCkNew').addEventListener('keydown', (e) => { if (e.key === 'Enter') { e.preventDefault(); add(); } });
    q('uCk').addEventListener('click', (e) => { const b = e.target.closest('[data-rm]'); if (b) b.closest('.un-ck-row').remove(); });
  }
  d.querySelector('form').onsubmit = async (e) => {
    e.preventDefault();
    const row = { name: val('uName'), country: val('uCountry'), city: val('uCity'), website: httpUrl(val('uWeb')) };
    if (!row.name) return err(t('un_uni_name') + '?');
    if (!row.country) return err(t('un_country') + '?');
    if (ready) {
      const docs = [...q('uCk').querySelectorAll('.un-ck-row')].filter(r => r.querySelector('input').checked).map(r => (r.dataset.k ? { k: r.dataset.k } : { t: r.dataset.t }));
      // the ready-made list is not saved as the university's own one, so a later change of it reaches this university too
      const same = JSON.stringify(docs) === JSON.stringify(checkTpl({ country: row.country }).map(({ k }) => ({ k })));
      Object.assign(row, { deadline: val('uDl'), apply_url: httpUrl(val('uApply')), tests: val('uTests'), fee: val('uFee'), info_note: val('uNote'), docs: same || !docs.length ? null : docs });
      if (hasFind()) {
        const pick = (a) => { const l = [...d.querySelectorAll(`[data-${a}]`)].filter(c => c.checked).map(c => c.dataset[a]); return l.length ? l : null; };
        const num = (id, min, max) => { const v = q(id).value; return v === '' ? null : Number(v) >= min && Number(v) <= max ? Number(v) : NaN; };
        Object.assign(row, { subjects: pick('sj'), study_langs: pick('lg'), cost_year: num('uCost', 0, 1e11), scholarship: val('uSch'), scholarship_note: val('uSchN'), ielts_min: num('uIelts', 1, 9), sat_min: num('uSat', 400, 1600) });
        row.cost_currency = row.cost_year == null ? null : q('uCur').value;
        if (Number.isNaN(row.cost_year)) return err(t('un_f_cost_in') + '?');
        if (Number.isNaN(row.ielts_min)) return err('IELTS: 1–9');
        if (Number.isNaN(row.sat_min)) return err('SAT: 400–1600');
      }
      if (q('uChecked').checked) row.info_checked_on = localDay();
    }
    const btn = d.querySelector('button[type=submit]'); btn.disabled = true;
    const { error } = u ? await sb.from('universities').update(row).eq('id', u.id) : await sb.from('universities').insert(row);
    btn.disabled = false;
    if (error) return err(niceError(error));
    close(); toast(t('un_saved'));
    // students who had the old deadline (or none) get the new one after a question; a deadline somebody set on purpose stays
    if (u && row.deadline && row.deadline !== (u.deadline || null) && daysTo(row.deadline) >= 0) {
      const ids = APPS.filter(a => a.university_id === u.id && GROUPS.plan.includes(a.stage) && (!a.deadline || a.deadline === u.deadline)).map(a => a.id);
      if (ids.length && await ask(t('un_i_sync', { n: ids.length, d: fmtDate(row.deadline) }), { danger: false })) {
        const r = await sb.from('uni_applications').update({ deadline: row.deadline }).in('id', ids);
        if (r.error) toast(niceError(r.error), 'err');
      }
    }
    await load(); route();
  };
}

/* ---------------- staff: students table ---------------- */
function viewStudents() {
  $('acts').innerHTML = `<button class="btn" id="addFor">${icon('plus', 17)} ${esc(t('un_add_for'))}</button>`;
  $('addFor').onclick = () => addForStudent();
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

/* ---------------- letters ----------------
   Recommendation letters moved to their own page, the letter desk (letters.html, sql/45): the tab links there. */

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
