// PIIMA journal copy (journal.html, sql/86). Labels in journal-i18n.js (prefix jr_), styles in journal.css (prefix jr-).
// The PIIMA bot server copies the journal twice a day through pj_ingest_* (sql/86). This page only READS:
// who sees what is decided by the database rules (RLS) — students: own grades; class teachers: own class;
// subject teachers: own journals; admins: everything (+ the Sync tab to fix name matches).
const $ = (id) => document.getElementById(id);
let ME = null, ADMIN = false, STUDENT = false;
let JOURNALS = [], MY = [], TERM = 0, SYNC = null;
const cache = {};

const rpc = async (name, args) => { const { data, error } = await sb.rpc(name, args); if (error) throw error; return data; };
const num = (g) => { const v = parseFloat(String(g ?? '').replace(',', '.')); return Number.isFinite(v) ? v : null; };
// PIIMA grades are out of the lesson's max_score (10 at this school). Averages are shown on a 10-point scale.
let MAXOF = {};   // lesson id -> max score
const scale = (m) => { const v = num(m.grade); if (v === null) return null; const mx = MAXOF[m.lesson_id] || 10; return v * 10 / mx; };
const avgOf = (ms) => { const v = ms.map(scale).filter(x => x !== null); return v.length ? v.reduce((a, b) => a + b, 0) / v.length : null; };
const band = (x10) => x10 === null ? '' : x10 >= 8.5 ? 'g5' : x10 >= 7 ? 'g4' : x10 >= 5 ? 'g3' : 'g2';
const avgCls = (a) => a === null ? '' : a < 5 ? ' lo' : a < 7 ? ' mid' : '';
const fmtAvg = (a) => a === null ? '—' : a.toFixed(1);
const dShort = (d) => d ? new Date(d + 'T00:00:00').toLocaleDateString(LANG === 'en' ? 'en-GB' : 'ru-RU', { day: '2-digit', month: '2-digit' }) : '';
const termOk = (l) => !TERM || l.term === TERM;
function chip(m) {
  if (!m) return '';
  if (m.absent) return `<span class="jr-g nb${m.excused ? ' ex' : ''}" title="${esc(m.excused ? t('jr_excused') : t('jr_nb_long'))}">${esc(t('jr_nb'))}</span>`;
  return `<span class="jr-g ${band(scale(m))}">${esc(m.grade || '')}</span>`;
}
// Errors: never the raw English database text for a timeout or a lost connection; always a Retry button.
// Retry runs RETRY (the page start when the first load failed, else route() = the current view again).
let RETRY = null;
const isBusy = (e) => e?.code === '57014' || /timeout|failed to fetch|networkerror|load failed|network request failed|\b50[234]\b/i.test(String(e?.message || e || ''));
function errBox(e, retry) {
  RETRY = retry || route;
  const busy = isBusy(e);
  return `<div class="card jr-err">${emptyState('book', t(busy ? 'jr_err_busy' : 'jr_err_other'))}
    ${busy ? '' : `<small class="muted jr-err-d">${esc(niceError(e))}</small>`}
    <button type="button" class="btn sm jr-retry">${esc(t('jr_retry'))}</button></div>`;
}
document.addEventListener('click', (ev) => {
  if (!ev.target.closest('.jr-retry')) return;
  const fn = RETRY || route; RETRY = null;
  $('view').innerHTML = `<div class="card skel" style="height:160px"></div>`;
  fn();
});
const byName = (a, b) => String(a).localeCompare(String(b));

(async () => {
  ME = await getMe();
  if (!ME) return location.replace('index.html?next=' + encodeURIComponent(location.pathname + location.hash));
  if (!isMember(ME.profile) || !requireFeature('journal')) return location.replace('dashboard.html');
  fillUser(ME.profile, ME.user);
  $('nav').innerHTML = navHtml('jr_title', ME.profile);
  ADMIN = ME.profile.role === 'admin';
  STUDENT = ME.profile.role === 'student';
  $('sub').textContent = t(STUDENT ? 'jr_sub_student' : 'jr_sub_staff');
  start();
})();

// First load (journal list, own PIIMA rows, sync log). On failure the Retry button runs this again.
async function start() {
  try { await loadBase(); } catch (e) { $('view').innerHTML = errBox(e, start); return; }
  termPicker();
  window.addEventListener('hashchange', route);
  route();
  const pending = Number(sessionStorage.getItem('jr-req') || 0);
  if (!STUDENT && pending) followSync(pending);
}
async function loadBase() {
  if (STUDENT) {
    const s = await sb.from('pj_students').select('*');
    if (s.error) throw s.error;
    MY = s.data || [];
  }
  const j = await fetchAll(() => sb.from('pj_journals').select('*').order('class_name').order('subject'));
  if (j.error) throw j.error;
  JOURNALS = j.data || [];
  if (ADMIN) { const r = await sb.from('pj_sync').select('*').order('id', { ascending: false }).limit(10); SYNC = r.data || []; }
}

/* ---------- "Refresh now": leave a request (pj_request_sync, sql/88); the PIIMA bot server picks it up
   within ~20 s and reports progress per class (pj_sync_status). Admins on the list/gaps/sync tabs refresh
   the whole school; on a class or journal page (and for teachers) only that class. ---------- */
let SYNC_TIMER = null;
const REFRESH_SVG = '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12a9 9 0 0 1-15.5 6.3L3 16M3 12a9 9 0 0 1 15.5-6.3L21 8"/><path d="M21 3v5h-5M3 21v-5h5"/></svg>';
function syncScope() {
  const [k, id] = location.hash.slice(1).split('/');
  let cls = null;
  if (k === 'class') cls = (JOURNALS.find(j => j.class_id === Number(id)) || {}).class_name;
  if (k === 'j') cls = (JOURNALS.find(j => j.id === Number(id)) || {}).class_name;
  if (!cls && !ADMIN) { const names = [...new Set(JOURNALS.map(j => j.class_name))]; if (names.length === 1) cls = names[0]; }
  return cls || (ADMIN ? null : undefined);   // undefined = no button here
}
function syncButton() {
  const b = $('jrRefresh');
  if (!b) return;
  const sc = syncScope();
  b.hidden = sc === undefined;
  b.title = sc ? t('jr_refresh_cls', { c: sc }) : t('jr_refresh_all');
  b.querySelector('span').textContent = sc ? t('jr_refresh_c', { c: sc }) : t('jr_refresh');
  b.disabled = !!SYNC_TIMER;
}
async function askSync() {
  const sc = syncScope();
  if (sc === undefined) return;
  $('jrRefresh').disabled = true;
  try {
    const r = await rpc('pj_request_sync', { p_class: sc });
    if (r.recent) { toast(t('jr_sync_recent')); $('jrRefresh').disabled = false; return; }
    sessionStorage.setItem('jr-req', String(r.id));
    followSync(r.id);
  } catch (e) { toast(niceError(e), 'err'); $('jrRefresh').disabled = false; }
}
function drawProg(s) {
  const box = $('jrSync');
  box.hidden = false;
  const total = s.total_n || 0, done = s.done_n || 0;
  let pct, txt, cls = '';
  if (s.state === 'waiting') {
    const sec = Math.max(0, Math.round((Date.now() - new Date(s.created_at)) / 1000));
    pct = 3; txt = t('jr_prog_wait', { s: sec }) + (s.ahead ? ' · ' + t('jr_prog_ahead', { n: s.ahead }) : '');
  } else if (s.state === 'running') {
    pct = total ? Math.max(5, Math.round(done * 100 / total)) : 5;
    txt = total ? t('jr_prog_run', { d: done, n: total }) + (s.current ? ' · ' + s.current : '') : t('jr_prog_start');
  } else if (s.state === 'done') { pct = 100; txt = t('jr_prog_done'); cls = ' ok'; }
  else { pct = 100; txt = t('jr_prog_fail') + (s.note ? ': ' + s.note : ''); cls = ' bad'; }
  box.className = 'jr-prog' + cls;
  box.innerHTML = `<div class="jr-prog-t"><span>${esc(s.class ? t('jr_refresh_cls', { c: s.class }) : t('jr_refresh_all'))}</span><b>${esc(txt)}</b></div>
    <div class="jr-prog-bar${s.state === 'waiting' ? ' wait' : ''}"><i style="width:${pct}%"></i></div>`;
}
function followSync(id) {
  clearTimeout(SYNC_TIMER);
  const tick = async () => {
    let s = null;
    try { s = await rpc('pj_sync_status', { p_id: id }); } catch (e) { /* network hiccup: try again */ }
    if (!s) { SYNC_TIMER = setTimeout(tick, 4000); return; }
    drawProg(s);
    if (s.state === 'done' || s.state === 'failed') {
      SYNC_TIMER = null; sessionStorage.removeItem('jr-req'); syncButton();
      if (s.state === 'done') {
        try { await loadBase(); Object.keys(cache).forEach(k => delete cache[k]); MAXOF = {}; route(); toast(t('jr_prog_done')); } catch (e) { /* keep old view */ }
      }
      setTimeout(() => { if (!SYNC_TIMER) $('jrSync').hidden = true; }, s.state === 'done' ? 6000 : 15000);
      return;
    }
    SYNC_TIMER = setTimeout(tick, 2500);
  };
  SYNC_TIMER = setTimeout(tick, 0);
  syncButton();
}

/* ---------- term picker ---------- */
function curTerm() {
  const m = new Date().getMonth() + 1, d = new Date().getDate();
  if (m >= 8 && (m < 11 || (m === 11 && d < 4))) return 1;
  if (m === 11 || m === 12 || (m === 1 && d < 18)) return 2;
  if (m <= 2 || (m === 3 && d < 21)) return 3;
  return 4;
}
function termPicker() {
  TERM = Number(sessionStorage.getItem('jr-term') ?? curTerm());
  $('acts').innerHTML = `<select id="term" aria-label="${esc(t('jr_all_terms'))}"><option value="0">${esc(t('jr_all_terms'))}</option>${[1, 2, 3, 4].map(n => `<option value="${n}">${esc(t('jr_term', { n }))}</option>`).join('')}</select>`;
  $('term').value = String(TERM);
  $('term').onchange = () => { TERM = Number($('term').value); sessionStorage.setItem('jr-term', String(TERM)); route(); };
  if (!STUDENT) {
    $('acts').insertAdjacentHTML('beforeend', `<button class="btn sm" id="jrRefresh" type="button">${REFRESH_SVG} <span></span></button>`);
    $('jrRefresh').onclick = askSync;
  }
}

/* ---------- routing: #subj/<jid> (student), #class/<cid>, #j/<jid>, #gaps, #sync ---------- */
function tabsFor() {
  if (STUDENT) return [];
  const tabs = [['', 'jr_tab_classes'], ['gaps', 'jr_tab_gaps'], ['abs', 'jr_tab_abs']];
  if (ADMIN) tabs.push(['overview', 'jr_tab_over'], ['sync', 'jr_tab_sync']);
  return tabs;
}
let VIEW_N = 0;   // number of the view on screen: an answer that comes after the person moved on is dropped
function route() {
  VIEW_N++;
  const h =location.hash.slice(1), [k, id] = h.split('/');
  const tabs = tabsFor();
  $('tabs').innerHTML = tabs.map(([key, lab]) => `<a href="#${key}" class="${(key === k || (!key && ['class', 'j', ''].includes(k))) ? 'on' : ''}">${esc(t(lab))}</a>`).join('');
  const last = (SYNC || [])[0];
  $('foot').textContent = (last?.finished_at ? t('jr_updated', { t: fmtDateTime(last.finished_at) }) + ' · ' : '') + t('jr_privacy');
  syncButton();
  if (STUDENT) return k === 'subj' ? viewStudentSubject(Number(id)) : viewStudent();
  if (k === 'gaps') return viewGaps();
  if (k === 'abs') return viewAbs();
  if (k === 'overview' && ADMIN && typeof JOV !== 'undefined') return JOV.view($('view'));
  if (k === 'sync' && ADMIN) return viewSync();
  if (k === 'class') return viewClass(Number(id));
  if (k === 'j') return viewJournal(Number(id));
  return viewClasses();
}

/* ---------- student ---------- */
async function studentData() {
  if (cache.st) return cache.st;
  const me = MY[0];
  const js = JOURNALS.filter(j => j.class_id === me.class_id && (!j.group_no || !me.group_no || j.group_no === me.group_no));
  const ids = js.map(j => j.id);
  const [l, m] = await Promise.all([
    ids.length ? fetchAll(() => sb.from('pj_lessons').select('*').in('journal_id', ids).order('date').order('id')) : { data: [] },   // id: pages of 1000 need one fixed order
    fetchAll(() => sb.from('pj_marks').select('*').in('piima_student_id', MY.map(x => x.piima_id)).order('lesson_id').order('piima_student_id'))]);
  if (l.error) throw l.error;
  if (m.error) throw m.error;
  const marks = {}; (m.data || []).forEach(x => { marks[x.lesson_id] = x; });
  (l.data || []).forEach(x => { if (x.max_score) MAXOF[x.id] = x.max_score; });
  cache.st = { js, lessons: l.data || [], marks };
  return cache.st;
}
async function viewStudent() {
  if (!MY.length) { $('view').innerHTML = `<div class="card">${emptyState('idcard', t(JOURNALS.length ? 'jr_not_linked' : 'jr_never'))}</div>`; return; }
  try {
    const { js, lessons, marks } = await studentData();
    if (!js.length) { $('view').innerHTML = `<div class="card">${emptyState('book', t('jr_never'))}</div>`; return; }
    const cards = js.map(j => {
      const ls = lessons.filter(l => l.journal_id === j.id && termOk(l));
      const ms = ls.map(l => marks[l.id]).filter(Boolean);
      const a = avgOf(ms.filter(x => !x.absent)), nb = ms.filter(x => x.absent).length;
      const lastG = ms.slice(-8);
      return { j, a, nb, n: ls.length, html: `<button type="button" class="card jr-subj" data-j="${j.id}">
        <span class="jr-subj-h"><b>${esc(j.subject)}</b><span class="jr-avg${avgCls(a)}">${fmtAvg(a)}</span></span>
        <span class="jr-meta"><span>${esc(nameCase(j.teacher_name || ''))}</span><span>${ls.length} ${esc(t('jr_lessons'))}</span>${nb ? `<span class="jr-bad">${esc(t('jr_nb'))}: ${nb}</span>` : ''}</span>
        <span class="jr-chips">${lastG.length ? lastG.map(chip).join('') : `<span class="muted">${esc(t('jr_no_grades'))}</span>`}</span></button>` };
    }).sort((x, y) => byName(x.j.subject, y.j.subject));
    $('view').innerHTML = `<div class="jr-grid">${cards.map(c => c.html).join('')}</div>`;
    $('view').querySelectorAll('[data-j]').forEach(b => { b.onclick = () => { location.hash = 'subj/' + b.dataset.j; }; });
  } catch (e) { $('view').innerHTML = errBox(e); }
}
async function viewStudentSubject(jid) {
  try {
    const { js, lessons, marks } = await studentData();
    const j = js.find(x => x.id === jid);
    if (!j) { location.hash = ''; return; }
    const ls = lessons.filter(l => l.journal_id === jid && termOk(l)).sort((a, b) => (b.date || '').localeCompare(a.date || ''));
    const ms = ls.map(l => marks[l.id]).filter(Boolean);
    const a = avgOf(ms.filter(x => !x.absent));
    $('view').innerHTML = `<a class="btn ghost sm jr-back" href="#">${icon('arrowLeft', 15)} ${esc(t('jr_back'))}</a>
      <div class="jr-head"><h2>${esc(j.subject)}</h2><span class="jr-avg${avgCls(a)}">${esc(t('jr_avg'))}: ${fmtAvg(a)}</span></div>
      <div class="card jr-list">${ls.map(l => `<div class="jr-row"><span class="jr-when">${esc(fmtDate(new Date(l.date + 'T00:00:00')))}<br><span class="jr-type">${esc(l.type_name || '')}</span></span>
        <span><b>${l.topic ? esc(l.topic) : `<span class="muted">${esc(t('jr_no_topic'))}</span>`}</b>${l.homework ? `<small class="muted">${esc(t('jr_hw'))}: ${esc(l.homework)}</small>` : ''}</span>
        <span>${chip(marks[l.id])}</span></div>`).join('') || emptyState('book', t('jr_no_grades'))}</div>`;
  } catch (e) { $('view').innerHTML = errBox(e); }
}

/* ---------- staff: classes ---------- */
function viewClasses() {
  if (!JOURNALS.length) { $('view').innerHTML = `<div class="card">${emptyState('book', t(ADMIN && !(SYNC || []).length ? 'jr_never' : 'jr_no_access'))}</div>`; return; }
  const cls = {};
  JOURNALS.forEach(j => { (cls[j.class_id] ||= { id: j.class_id, name: j.class_name, n: 0 }).n++; });
  const list = Object.values(cls).sort((a, b) => (parseInt(a.name) - parseInt(b.name)) || byName(a.name, b.name));
  if (list.length === 1 && !ADMIN) { viewClass(list[0].id); return; }
  $('view').innerHTML = `<div class="jr-grid">${list.map(c => `<a class="card jr-subj" href="#class/${c.id}" style="text-decoration:none">
    <span class="jr-subj-h"><b>${esc(c.name)}</b><span class="jr-avg">${c.n}</span></span><span class="jr-meta">${esc(t('jr_subject'))}</span></a>`).join('')}</div>`;
}
function viewClass(cid) {
  const js = JOURNALS.filter(j => j.class_id === cid).sort((a, b) => byName(a.subject, b.subject) || a.group_no - b.group_no);
  if (!js.length) { location.hash = ''; return; }
  const many = new Set(JOURNALS.map(j => j.class_id)).size > 1;
  $('view').innerHTML = `${many ? `<a class="btn ghost sm jr-back" href="#">${icon('arrowLeft', 15)} ${esc(t('jr_back'))}</a>` : ''}
    <div class="jr-head"><h2>${esc(js[0].class_name)}</h2></div>
    <div class="jr-grid">${js.map(j => `<a class="card jr-subj" href="#j/${j.id}" style="text-decoration:none">
      <span class="jr-subj-h"><b>${esc(j.subject)}${j.group_no ? ' · ' + esc(t('jr_group', { n: j.group_no })) : ''}</b></span>
      <span class="jr-meta"><span>${icon('user', 13)} ${esc(nameCase(j.teacher_name || '—'))}</span></span></a>`).join('')}</div>`;
}
async function viewJournal(jid) {
  const j = JOURNALS.find(x => x.id === jid);
  if (!j) { location.hash = ''; return; }
  const n = ++VIEW_N;
  $('view').innerHTML = `<div class="card skel" style="height:220px"></div>`;
  try {
    const [l, m, s] = await Promise.all([
      fetchAll(() => sb.from('pj_lessons').select('*').eq('journal_id', jid).order('date').order('lesson_no')),
      fetchAll(() => sb.from('pj_marks').select('lesson_id,piima_student_id,grade,absent,excused,pj_lessons!inner(journal_id)').eq('pj_lessons.journal_id', jid).order('lesson_id').order('piima_student_id')),
      fetchAll(() => sb.from('pj_students').select('*').eq('class_id', j.class_id).order('full_name'))]);
    if (n !== VIEW_N) return;
    for (const r of [l, m, s]) if (r.error) throw r.error;
    (l.data || []).forEach(x => { if (x.max_score) MAXOF[x.id] = x.max_score; });
    const ls = (l.data || []).filter(termOk);
    const studs = (s.data || []).filter(x => !j.group_no || !x.group_no || x.group_no === j.group_no);
    const mk = {}; (m.data || []).forEach(x => { mk[x.lesson_id + ':' + x.piima_student_id] = x; });
    const head = ls.map(x => `<th class="jr-d k${esc(x.type_code || '')}" title="${esc([fmtDate(new Date(x.date + 'T00:00:00')), x.type_name, x.topic].filter(Boolean).join(' · '))}">${esc(dShort(x.date))}</th>`).join('');
    const rows = studs.map(st => {
      const cells = ls.map(x => mk[x.id + ':' + st.piima_id]);
      const a = avgOf(cells.filter(c => c && !c.absent)), nb = cells.filter(c => c && c.absent).length;
      return `<tr><td class="jr-name" title="${esc(st.full_name)}">${esc(nameCase(st.full_name))}</td>${cells.map(c => `<td>${chip(c)}</td>`).join('')}
        <td class="jr-avgc"><span class="jr-avg${avgCls(a)}" style="font-size:14px">${fmtAvg(a)}</span></td><td>${nb ? `<span class="jr-bad">${nb}</span>` : ''}</td></tr>`;
    }).join('');
    const topics = ls.slice().reverse().map(x => `<div class="jr-row"><span class="jr-when">${esc(fmtDate(new Date(x.date + 'T00:00:00')))}<br><span class="jr-type">${esc(x.type_name || '')}</span></span>
      <span><b>${x.topic ? esc(x.topic) : `<span class="muted">${esc(t('jr_no_topic'))}</span>`}</b>${x.homework ? `<small class="muted">${esc(t('jr_hw'))}: ${esc(x.homework)}</small>` : ''}</span></div>`).join('');
    $('view').innerHTML = `<a class="btn ghost sm jr-back" href="#class/${j.class_id}">${icon('arrowLeft', 15)} ${esc(j.class_name)}</a>
      <div class="jr-head"><h2>${esc(j.subject)}${j.group_no ? ' · ' + esc(t('jr_group', { n: j.group_no })) : ''}</h2><span class="muted">${esc(nameCase(j.teacher_name || ''))} · ${ls.length} ${esc(t('jr_lessons'))}</span></div>
      ${ls.length ? `<div class="jr-tbl-wrap"><table class="jr-tbl"><thead><tr><th class="jr-name">${esc(t('jr_student'))}</th>${head}<th>${esc(t('jr_avg'))}</th><th>${esc(t('jr_nb'))}</th></tr></thead><tbody>${rows}</tbody></table></div>
      <h3 style="margin:22px 0 10px;font-size:16px">${esc(t('jr_topic'))}</h3><div class="card jr-list">${topics}</div>` : `<div class="card">${emptyState('book', t('jr_no_grades'))}</div>`}`;
  } catch (e) { if (n === VIEW_N) $('view').innerHTML = errBox(e); }
}

/* ---------- staff: gaps ---------- */
async function viewGaps() {
  const n = ++VIEW_N;
  $('view').innerHTML = `<div class="card skel" style="height:160px"></div>`;
  const r = await fetchAll(() => sb.from('pj_gaps').select('*').order('date', { ascending: false }).order('id'));
  if (n !== VIEW_N) return;
  if (r.error) { $('view').innerHTML = errBox(r.error); return; }
  const jmap = {}; JOURNALS.forEach(j => { jmap[j.id] = j; });
  const gaps = (r.data || []).filter(g => !TERM || !g.date || Number(curTermOf(g.date)) === TERM);
  if (!gaps.length) { $('view').innerHTML = `<div class="card">${emptyState('check', t('jr_no_gaps'))}</div>`; return; }
  const grp = {};
  gaps.forEach(g => { const j = jmap[g.journal_id] || {}; const key = nameCase(j.teacher_name || '—'); (grp[key] ||= []).push({ g, j }); });
  const keys = Object.keys(grp).sort((a, b) => grp[b].length - grp[a].length || byName(a, b));
  $('view').innerHTML = keys.map((k, i) => `<details class="card jr-gapgrp"${i < 3 ? ' open' : ''}><summary><span>${esc(k)}</span><span class="badge rejected">${esc(t('jr_gaps_n', { n: grp[k].length }))}</span></summary>
    ${grp[k].map(({ g, j }) => `<div class="jr-gap"><span class="jr-when">${esc(g.date ? fmtDate(new Date(g.date + 'T00:00:00')) : '')}</span>
      <span style="flex:1"><b>${esc(j.class_name || '')} · ${esc(j.subject || '')}</b><br><small>${esc(t('jr_gap' + g.kind))}${g.lesson_type ? ' · ' + esc(g.lesson_type) : ''}</small>${g.kind === 3 ? `<br><small class="muted">${esc(g.note || '')}</small>` : ''}</span></div>`).join('')}</details>`).join('');
}
/* ---------- absences: parents' reports vs the journal (pj_abs_view, sql/90) ----------
   Everyone on staff sees the reports for the classes they teach (no parent name, phone or reason), with a warning when
   the pupil got a grade on a reported day. Class teachers (own class) and admins also see NB with no parent report. */
let ABS_DAYS = Number(sessionStorage.getItem('jr-absdays') || 14);
async function viewAbs() {
  const n = ++VIEW_N;
  $('view').innerHTML = `<div class="card skel" style="height:160px"></div>`;
  let d;
  try { d = await rpc('pj_abs_view', { p_days: ABS_DAYS }); } catch (e) { if (n === VIEW_N) $('view').innerHTML = errBox(e, viewAbs); return; }
  if (n !== VIEW_N) return;
  const range = (a, b) => a === b ? fmtDate(new Date(a + 'T00:00:00')) : dShort(a) + '–' + fmtDate(new Date(b + 'T00:00:00'));
  const today = d.today, rep = d.reported || [], unr = d.unreported || [];
  const pick = `<label class="jr-absdays">${esc(t('jr_abs_period'))} <select id="absDays">${[7, 14, 30].map(n => `<option value="${n}"${n === ABS_DAYS ? ' selected' : ''}>${esc(t('jr_abs_days', { n }))}</option>`).join('')}</select></label>`;
  const repRow = (r) => {
    const now = r.from <= today && r.to >= today, soon = r.from > today;
    const warn = r.graded > 0 ? `<div class="jr-absw">⚠️ ${esc(t('jr_abs_graded', { n: r.graded }))}: ${esc((r.graded_subj || []).map(x => x.subject + ' ' + dShort(x.date)).join(', '))}</div>` : '';
    return `<div class="jr-absr${r.graded > 0 ? ' warn' : ''}"><span class="jr-when">${esc(range(r.from, r.to))}${r.time ? `<br><small>${esc(r.time)}</small>` : ''}</span>
      <span style="flex:1"><b>${esc(r.cls)} · ${esc(nameCase(r.student))}</b>
        ${now ? `<span class="badge pending">${esc(t('jr_abs_now'))}</span>` : soon ? `<span class="badge">${esc(t('jr_abs_soon'))}</span>` : ''}
        <br><small class="muted">${esc(t('jr_abs_t_' + r.type))} · ${esc(t(r.status === 'Approved' ? 'jr_abs_ok' : 'jr_abs_new'))}${r.source === 'Teacher' ? ' · ' + esc(t('jr_abs_src_t')) : ''}</small>${warn}</span></div>`;
  };
  const unrRow = (u) => `<div class="jr-absr"><span class="jr-when">${esc(fmtDate(new Date(u.date + 'T00:00:00')))}</span>
      <span style="flex:1"><b>${esc(u.cls)} · ${esc(nameCase(u.student))}</b><br>
      <small class="muted">${esc(t('jr_abs_nb', { n: u.nb, m: u.lessons || u.nb }))}${u.excused ? ' · ' + esc(t('jr_abs_exc', { n: u.excused })) : ''}</small></span></div>`;
  const nWarn = rep.filter(r => r.graded > 0).length;
  $('view').innerHTML = `<div class="jr-abs">
    <div class="jr-abs-top"><p class="muted small" style="margin:0">${esc(t('jr_abs_intro'))}</p>${pick}</div>
    <section class="card"><h3>${esc(t('jr_abs_rep'))} <span class="muted small">· ${rep.length}</span>${nWarn ? ` <span class="badge rejected">⚠️ ${nWarn}</span>` : ''}</h3>
      ${rep.length ? rep.map(repRow).join('') : `<p class="muted">${esc(t('jr_abs_rep_none'))}</p>`}</section>
    ${(d.heads || []).length ? `<section class="card"><h3>${esc(t('jr_abs_unr'))} <span class="muted small">· ${unr.length}</span></h3>
      <p class="muted small">${esc(t('jr_abs_unr_hint'))}</p>
      ${unr.length ? unr.map(unrRow).join('') : `<p class="muted">${esc(t('jr_abs_unr_none'))}</p>`}</section>` : ''}</div>`;
  $('absDays').onchange = () => { ABS_DAYS = Number($('absDays').value); sessionStorage.setItem('jr-absdays', String(ABS_DAYS)); viewAbs(); };
}

function curTermOf(day) {
  const d = new Date(day + 'T00:00:00'), m = d.getMonth() + 1, dd = d.getDate();
  if (m >= 8 && (m < 11 || (m === 11 && dd < 4))) return 1;
  if (m === 11 || m === 12 || (m === 1 && dd < 18)) return 2;
  if (m <= 2 || (m === 3 && dd < 21)) return 3;
  return 4;
}

/* ---------- admin: sync status + fixing name matches ---------- */
async function viewSync() {
  const n = ++VIEW_N;
  $('view').innerHTML = `<div class="card skel" style="height:160px"></div>`;
  const last = (SYNC || [])[0];
  const [us, tm, te, st] = await Promise.all([
    fetchAll(() => sb.from('pj_students').select('*').is('student_id', null).order('full_name')),
    sb.from('pj_teacher_map').select('*'),
    sb.from('teachers').select('slug,full_name').order('full_name'),
    fetchAll(() => sb.from('students').select('id,full_name,current_class_id').eq('status', 'studying').order('full_name'))]);
  if (n !== VIEW_N) return;
  const bad = [us, tm, te, st].find(r => r.error);   // a failed read must not look like "everything is matched"
  if (bad) { $('view').innerHTML = errBox(bad.error, viewSync); return; }
  const unT = [...new Set(JOURNALS.filter(j => !j.teacher_slug && j.teacher_name).map(j => j.teacher_name))].sort(byName);
  const clsName = {}; JOURNALS.forEach(j => { clsName[j.class_id] = j.class_name; });
  const stByClass = {}; (st.data || []).forEach(s => { (stByClass[s.current_class_id] ||= []).push(s); });
  const tOpts = (te.data || []).map(x => `<option value="${esc(x.slug)}">${esc(x.full_name)}</option>`).join('');
  $('view').innerHTML = `<div class="jr-sync">
    <div class="card">${last ? `<p class="${last.ok ? 'jr-ok' : 'jr-bad'}">${esc(t(last.ok ? 'jr_sync_ok' : 'jr_sync_bad'))} · ${esc(fmtDateTime(last.finished_at || last.started_at))}</p>
      <p>${esc(t('jr_sync_counts', { c: last.classes ?? 0, j: last.journals ?? 0, l: last.lessons ?? 0, m: last.marks ?? 0 }))}</p>
      ${last.note ? `<p class="jr-bad" style="font-weight:400;font-size:13px">${esc(last.note)}</p>` : ''}` : `<p>${esc(t('jr_never'))}</p>`}</div>
    <div class="card"><h3 style="font-size:15px;margin-bottom:8px">${esc(t('jr_unmatched_t'))} (${unT.length})</h3>
      ${unT.length ? unT.map((n, i) => `<div class="jr-match"><span>${esc(nameCase(n))}</span><select data-tn="${i}"><option value="">${esc(t('jr_teacher_pick'))}</option>${tOpts}</select>
        <button class="btn sm" data-tsave="${i}">${esc(t('jr_match'))}</button></div>`).join('') : `<p class="jr-ok">${esc(t('jr_all_ok'))}</p>`}</div>
    <div class="card"><h3 style="font-size:15px;margin-bottom:8px">${esc(t('jr_unmatched_s'))} (${(us.data || []).length})</h3>
      ${(us.data || []).length ? (us.data || []).map(p => `<div class="jr-match"><span>${esc(nameCase(p.full_name))} <small class="muted">${esc(clsName[p.class_id] || '')}</small></span>
        <select data-sp="${p.piima_id}"><option value="">${esc(t('jr_match_pick'))}</option>${(stByClass[p.class_id] || []).map(s => `<option value="${s.id}">${esc(nameCase(s.full_name))}</option>`).join('')}</select>
        <button class="btn sm" data-ssave="${p.piima_id}">${esc(t('jr_match'))}</button></div>`).join('') : `<p class="jr-ok">${esc(t('jr_all_ok'))}</p>`}</div></div>`;
  $('view').querySelectorAll('[data-tsave]').forEach(b => {
    b.onclick = async () => {
      const i = b.dataset.tsave, slug = $('view').querySelector(`[data-tn="${i}"]`).value;
      if (!slug) return;
      b.disabled = true;
      const { error } = await sb.from('pj_teacher_map').upsert({ piima_name: unT[i], teacher_slug: slug });
      b.disabled = false;
      toast(error ? niceError(error) : t('jr_saved'), error ? 'err' : 'ok');
    };
  });
  $('view').querySelectorAll('[data-ssave]').forEach(b => {
    b.onclick = async () => {
      const pid = Number(b.dataset.ssave), sid = $('view').querySelector(`[data-sp="${pid}"]`).value;
      if (!sid) return;
      b.disabled = true;
      try { await rpc('pj_set_student_match', { p_piima: pid, p_student: sid }); toast(t('jr_saved')); b.closest('.jr-match').remove(); }
      catch (e) { toast(niceError(e), 'err'); }
      finally { b.disabled = false; }
    };
  });
}
