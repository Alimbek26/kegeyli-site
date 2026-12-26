// Milliy dástúr (milliy.html, admins only; sql/192): students of the programme "Prezident iqtidorli farzandlari", who come from other schools.
// Tabs: dashboard | progress (rings) | students (#s<id> = one student) | rating (milliy-rating.js, MRAT) | apps (milliy-apps.js, MAPP) | meetings | tasks | news | report (milliy-report.js, MRP). Rules in milliy-core.js (MDC), labels mq_*, styles mq- (dialogs: un-dlg / un-f of universities.css).
const $ = (id) => document.getElementById(id);
const TABS = ['home', 'progress', 'students', 'rating', 'apps', 'meetings', 'tasks', 'news', 'report'], OFF = { report: () => !MRP.notes, apps: () => !MAPP.rows, rating: () => !MRAT.rows }, KEYS = { home: 'mq_title', progress: 'mq_nav_progress', students: 'mq_nav_students', rating: 'mq_nav_rating', apps: 'mq_nav_apps', meetings: 'mq_nav_meetings', tasks: 'mq_nav_tasks', news: 'mq_nav_news', report: 'mq_nav_report' };
let ME = null, STU = [], SCORES = [], MEETS = [], ATT = [], TASKS = [], PROG = [], NEWS = [], SHOW = 'open', PV = 'cards';
const stu = (id) => STU.find(s => s.id === id);
const today = () => localDay();
const active = () => STU.filter(s => s.status === 'active');
const dayN = (d) => { const n = daysLeft(d); return n < 0 ? t('mq_overdue') : daysText(n); };
const num = (v) => (v == null ? null : +v);
const meetsOf = (sid) => ATT.filter(a => a.student_id === sid).map(a => ({ ...a, m: MEETS.find(m => m.id === a.meeting_id) })).filter(a => a.m).sort((x, y) => y.m.held_on.localeCompare(x.m.held_on) || y.m.id - x.m.id);
const held = (sid) => meetsOf(sid).filter(a => a.m.status === 'held').map(a => ({ mark: a.mark, day: a.m.held_on }));
const progOf = (sid) => PROG.filter(p => p.student_id === sid).sort((a, b) => b.taken_on.localeCompare(a.taken_on));
const lessons = (p) => (p?.courses || []).reduce((n, c) => n + (c.d || 0), 0);
const chip = (sid, cls = '', inner = '') => `<a class="mq-chip ${cls}" href="#s${sid}">${esc(stu(sid)?.full_name || '—')}${inner}</a>`;
// photo of a student (sql/194) or the initials; only a picture made by shrinkPhoto() is ever drawn
const okPhoto = (p) => /^data:image\/jpeg;base64,[A-Za-z0-9+/]+=*$/.test(p || '');
const av = (s, cls = '') => (okPhoto(s.photo) ? `<img class="mq-av ${cls}" src="${s.photo}" alt="">` : `<span class="mq-av ${cls}">${esc(initials(s.full_name))}</span>`);
// any picture → a square JPEG of 240 px; a tall portrait is cut nearer the top, where the face is
async function shrinkPhoto(file) {
  if (!file || !/^image\//.test(file.type) || file.size > 20e6) throw t('mq_ph_bad');
  const url = URL.createObjectURL(file), img = new Image();
  try { img.src = url; await img.decode(); } catch { throw t('mq_ph_bad'); } finally { URL.revokeObjectURL(url); }
  const w = img.naturalWidth, h = img.naturalHeight, d = Math.min(w, h), c = document.createElement('canvas'); c.width = c.height = 240;
  const g = c.getContext('2d'); g.fillStyle = '#fff'; g.fillRect(0, 0, 240, 240); g.imageSmoothingQuality = 'high'; g.drawImage(img, (w - d) / 2, (h - d) * (h > w ? .15 : .5), d, d, 0, 0, 240, 240);
  for (const q of [.85, .7, .5]) { const out = c.toDataURL('image/jpeg', q); if (out.length <= 60000) return out; }
  throw t('mq_ph_bad');
}
const empty = (ic, key) => `<div class="card">${emptyState(ic, t(key))}</div>`;

(async () => {
  ME = await getMe();
  if (!ME) return location.replace('index.html?next=' + encodeURIComponent(location.pathname));
  if (ME.profile?.role !== 'admin' || !requireFeature('milliy')) return location.replace('dashboard.html');
  fillUser(ME.profile, ME.user); $('sub').textContent = t('mq_sub');
  window.addEventListener('hashchange', route);
  if (await load()) route();
})();
async function load() {
  const all = async (name) => { const { data, error } = await fetchAll(() => sb.from(name).select('*').order(name === 'md_attend' ? 'meeting_id' : name === 'md_progress' ? 'taken_on' : 'id').order(name === 'md_attend' || name === 'md_progress' ? 'student_id' : 'created_at')); if (error) throw error; return data || []; };
  try { [STU, SCORES, MEETS, ATT, TASKS, PROG, NEWS] = await Promise.all(['md_students', 'md_scores', 'md_meetings', 'md_attend', 'md_tasks', 'md_progress', 'md_news'].map(all)); await Promise.all([MAPP.load(), MRAT.load(), MRP.load(), MACC.load(), MDOC.load()]); } catch (e) {
    $('nav').innerHTML = navHtml('mq_title', ME.profile);
    $('view').innerHTML = `<div class="card">${emptyState('x', /PGRST205|42P01|does not exist|not found/.test((e.code || '') + e.message) ? t('mq_setup') : niceError(e))}</div>`; return false;
  }
  STU.sort((a, b) => (a.status !== 'active') - (b.status !== 'active') || a.full_name.localeCompare(b.full_name));
  MEETS.sort((a, b) => b.held_on.localeCompare(a.held_on) || b.id - a.id);
  NEWS.sort((a, b) => b.pinned - a.pinned || String(b.created_at).localeCompare(String(a.created_at)));
  return true;
}
const reload = async () => { if (await load()) route(); };
function route() {
  const h = location.hash.slice(1), one = /^s(\d+)$/.exec(h), tab = one ? 'students' : TABS.includes(h) && !OFF[h]?.() ? h : 'home', key = KEYS[tab];
  if ($('nav').dataset.k !== key) { $('nav').dataset.k = key; $('nav').innerHTML = navHtml(key, ME.profile); fitNav(); }
  $('tabs').innerHTML = TABS.filter(k => !OFF[k]?.()).map(k => `<a href="#${k}" class="${k === tab ? 'on' : ''}"${k === tab ? ' aria-current="page"' : ''}>${esc(t('mq_tab_' + k))}</a>`).join('');
  { const on = $('tabs').querySelector('.on'); $('tabs').scrollLeft = on.offsetLeft - $('tabs').offsetLeft - 20; }
  $('acts').innerHTML = '';
  if (one) return viewOne(+one[1]);
  ({ home: viewHome, progress: viewProgress, students: viewStudents, rating: () => MRAT.view(), apps: () => MAPP.view(), meetings: viewMeetings, tasks: viewTasks, news: viewNews, report: () => MRP.view() })[tab]();
}
const act = (html) => { $('acts').innerHTML = html; };
const on = (sel, fn) => $('view').querySelectorAll(sel).forEach(b => { b.onclick = () => fn(b); });

/* ---------------- dashboard ---------------- */
function viewHome() {
  act(`<button class="btn ghost" id="aPl">${icon('download', 16)} ${esc(t('mq_pl_btn'))}</button><button class="btn" id="aMeet">${icon('plus', 17)} ${esc(t('mq_add_meet'))}</button>`);
  $('aPl').onclick = openPlatform; $('aMeet').onclick = () => openMeet();
  const mon = today().slice(0, 7), heldAll = MEETS.filter(m => m.status === 'held'), ids = new Set(heldAll.map(m => m.id));
  const att = MDC.attendance(ATT.filter(a => ids.has(a.meeting_id)).map(a => a.mark)), open = TASKS.filter(x => !x.done_on && stu(x.student_id)?.status === 'active');
  const tile = (ic, v, k, cls = '') => `<div class="card stat"><div class="ic ${cls}">${icon(ic, 20)}</div><div><div class="v">${v}</div><div class="k">${esc(t(k))}</div></div></div>`;
  const al = MDC.alerts({ students: STU, held, tasks: TASKS, progress: (id) => progOf(id)[0], today: today() });
  { const ids = [...new Set(MAPP.near(14).map(a => a.student_id))]; if (ids.length) al.unshift({ k: 'deadline', ids }); const rt = MRAT.urgent(); if (rt.length) al.push({ k: 'rating', ids: rt }); const sd = [...new Set(open.filter(x => x.said_on).map(x => x.student_id))]; if (sd.length) al.unshift({ k: 'said', ids: sd }); const sn = MDOC.waiting(); if (sn.length) al.unshift({ k: 'sent', ids: sn }); }
  const next = MEETS.filter(m => m.status === 'planned' && m.held_on >= today()).reverse().slice(0, 4);
  const pl = active().map(s => ({ s, p: progOf(s.id)[0] })).filter(x => x.p), at = pl.map(x => x.p.taken_on).sort().pop();
  $('view').innerHTML = `<div class="mq-tiles">${tile('users', active().length, 'mq_t_students')}${tile('calendar', heldAll.filter(m => m.held_on.startsWith(mon)).length, 'mq_t_meet', 'gold')}${tile('check', att == null ? '—' : att + '%', 'mq_t_att', 'green')}${tile('flag', open.length, 'mq_t_open', open.some(x => x.due_on && x.due_on < today()) ? 'red' : '')}</div>
    <div class="mq-two"><div class="card"><div class="card-h"><h2>${icon('bell', 18)} ${esc(t('mq_att_need'))}</h2></div>
      ${al.length ? al.map(a => `<div class="mq-al mq-al-${a.k}"><b>${esc(t('mq_a_' + a.k))}</b><div>${a.ids.length === active().length && a.ids.length > 3 ? `<span class="mq-chip">${esc(t('mq_all'))}: ${a.ids.length}</span>` : a.ids.map(i => chip(i)).join('')}</div></div>`).join('') : `<p class="muted">${esc(t(STU.length ? 'mq_att_none' : 'mq_no_students'))}</p>`}</div>
    <div class="card"><div class="card-h"><h2>${icon('calendar', 18)} ${esc(t('mq_next'))}</h2></div>${next.length ? next.map(meetRow).join('') : `<p class="muted">${esc(t('mq_next_none'))}</p>`}
      ${NEWS.length ? `<div class="mq-newsline"><a href="#news">${icon('megaphone', 16)} <b>${esc(NEWS[0].title)}</b></a></div>` : ''}</div></div>
    ${MAPP.home()}<div class="card"><div class="card-h"><h2>${icon('book', 18)} ${esc(t('mq_pl'))}</h2>${at ? `<span class="muted">${esc(t('mq_pl_at', { d: fmtDate(at) }))}</span>` : ''}</div>${pl.length ? `<div class="mq-group in">${groupRings(pl.map(x => x.p), 30, 7)}<a class="btn ghost" href="#progress">${icon('chart', 16)} ${esc(t('mq_see_all'))}</a></div>` : `<p class="muted">${esc(t('mq_pl_none'))}</p>`}</div>${MRP.home()}`;
  on('[data-meet]', (b) => openMeet(MEETS.find(m => m.id === +b.dataset.meet))); MAPP.wire(); MRP.wire();
}
const old = (d) => d && d < MDC.addDays(today(), -30);

/* ---------------- lessons on the platform: rings (tab #progress, the dashboard and the student page) ---------------- */
const RING = { ielts: 'IELTS', math: 'SAT Math', eng: 'SAT English' };
const arc = (pct, r, w) => { const c = 2 * Math.PI * r, s = 2 * (r + w); return `<svg viewBox="0 0 ${s} ${s}" aria-hidden="true"><circle class="tr" cx="${s / 2}" cy="${s / 2}" r="${r}" stroke-width="${w}"/>${pct ? `<circle class="fl" cx="${s / 2}" cy="${s / 2}" r="${r}" stroke-width="${w}" stroke-dasharray="${(c * pct / 100).toFixed(1)} ${c.toFixed(1)}" transform="rotate(-90 ${s / 2} ${s / 2})"/>` : ''}</svg>`; };
const ringTxt = (c) => (!c ? t('mq_r_none') : c.all ? t('mq_done_all') : c.d + ' / ' + c.t);
function ring(p, k) {
  const c = MDC.course(p, k), v = MDC.share(c), lab = `${RING[k]}: ${c ? v + '%, ' : ''}${ringTxt(c)}`;
  return `<div class="mq-ring ${k}${c ? '' : ' no'}" role="img" aria-label="${esc(lab)}" title="${esc(lab)}"><span class="mq-ring-g">${arc(v, 30, 7)}<b>${!c ? '—' : v === 100 ? icon('check', 22) : v + '<i>%</i>'}</b></span><small>${RING[k]}</small><em>${esc(ringTxt(c))}</em></div>`;
}
const rings = (p) => `<div class="mq-rings">${MDC.KINDS.map(k => ring(p, k)).join('')}</div>`;
const snapsOf = progOf;
// facts of one student for the cards: why the student needs help (never a mark, only reasons that can be checked)
function facts(s) {
  const sn = snapsOf(s.id), p = sn[0], ch = MDC.change(sn), st = MDC.still(sn), h = held(s.id).filter(x => x.mark), why = [];
  if (old(p?.last_on)) why.push(t('mq_w_off', { d: fmtDate(p.last_on) }));
  if (st && st <= MDC.addDays(today(), -14)) why.push(t('mq_w_still', { d: fmtDate(st) }));
  if (TASKS.some(x => x.student_id === s.id && !x.done_on && x.due_on && x.due_on < today())) why.push(t('mq_a_overdue'));
  if (h[0]?.mark === 'absent' && h[1]?.mark === 'absent') why.push(t('mq_a_missed2'));
  const v = MDC.KINDS.map(k => MDC.share(MDC.course(p, k))).filter(x => x != null);
  return { s, p, ch, why, avg: v.length ? v.reduce((a, b) => a + b, 0) / v.length : 0 };
}
const allFacts = () => active().map(facts).sort((a, b) => b.why.length - a.why.length || (a.p?.last_on || '0').localeCompare(b.p?.last_on || '0') || a.avg - b.avg);
const chg = (ch) => (!ch ? '' : ch.n ? `<span class="mq-chg up">${icon('chart', 14)} ${esc(t('mq_growth', { n: ch.n, d: fmtDate(ch.from) }))}</span>` : `<span class="mq-chg">${esc(t('mq_same', { d: fmtDate(ch.from) }))}</span>`);
// score → target, and how many lessons a week are left until the exam
function goalLine(s, p, exam) {
  const now = num(MDC.latest(SCORES.filter(c => c.student_id === s.id), exam)?.score), goal = num(s[exam + '_target']), pc = MDC.pace(p, exam, s[exam + '_on'], today());
  if (now == null && !goal && !pc) return '';
  const [lo, hi] = exam === 'ielts' ? [0, 9] : [400, 1600], at = (v) => Math.max(0, Math.min(100, (v - lo) / (hi - lo) * 100));
  return `<div class="mq-goal"><div><b>${exam.toUpperCase()}</b> ${now ?? '—'}${goal ? ` → <b>${goal}</b>${now != null && now >= goal ? ` <span class="mq-ok">${icon('check', 13)} ${esc(t('mq_g_ok'))}</span>` : ''}` : ''}</div>${goal ? `<div class="mq-line ${exam}" aria-hidden="true"><i style="width:${at(now ?? lo)}%"></i><s style="left:${at(goal)}%"></s></div>` : ''}
    ${pc && !(goal && now >= goal) ? `<small>${esc(pc.left ? t('mq_pace', { n: pc.per, d: fmtDate(s[exam + '_on']) }) : t('mq_pace_0'))}</small>` : ''}</div>`;
}
const needGoal = (s) => !s.ielts_target && !s.sat_target;
function viewProgress() {
  act(`<button class="btn ghost" id="aPl">${icon('download', 16)} ${esc(t('mq_pl_btn'))}</button><button class="btn" id="aBig">${icon('eye', 16)} ${esc(t('mq_big'))}</button>`);
  $('aPl').onclick = openPlatform; $('aBig').onclick = openBig;
  const all = allFacts(), has = all.filter(x => x.p); if (!has.length) { $('view').innerHTML = empty('book', 'mq_pl_none'); $('aBig').disabled = true; return; }
  const at = has.map(x => x.p.taken_on).sort().pop(), up = has.filter(x => x.ch?.n > 0).sort((a, b) => b.ch.n - a.ch.n).slice(0, 3), help = all.filter(x => x.why.length), good = all.filter(x => !x.why.length && x.p), none = all.filter(x => !x.why.length && !x.p);
  const card = ({ s, p, ch, why }) => `<article class="card mq-pc${why.length ? ' help' : ''}"><a class="mq-card-h" href="#s${s.id}">${av(s)}<div><b>${esc(s.full_name)}</b><small>${p ? esc(t('mq_last_on') + ': ' + fmtDate(p.last_on)) : ''}</small></div></a>
    ${rings(p)}${chg(ch)}${why.length ? `<ul class="mq-why">${why.map(w => `<li>${esc(w)}</li>`).join('')}</ul>` : ''}${goalLine(s, p, 'ielts')}${goalLine(s, p, 'sat')}${needGoal(s) ? `<button type="button" class="mq-set" data-goal="${s.id}">${icon('flag', 14)} ${esc(t('mq_set_goal'))}</button>` : ''}<a class="mq-open" href="#s${s.id}" aria-label="${esc(t('mq_open') + ': ' + s.full_name)}">${esc(t('mq_open'))} <span aria-hidden="true">→</span></a></article>`;
  const cell = (p, k) => { const c = MDC.course(p, k), v = MDC.share(c); return `<td class="mq-cell ${k}">${c ? `<span class="mq-bar" title="${esc(RING[k] + ': ' + ringTxt(c))}"><i style="width:${v}%"></i></span><b>${v}%</b>` : '<span class="muted">—</span>'}</td>`; };
  const section = (key, list) => (list.length ? `<h2 class="mq-sec">${esc(t(key))} <span>${list.length}</span></h2><div class="mq-pgrid">${list.map(card).join('')}</div>` : '');
  $('view').innerHTML = `<div class="card mq-group"><div><h2>${esc(t('mq_grp'))}</h2><p class="muted">${esc(t('mq_pl_at', { d: fmtDate(at) }))}</p></div>${groupRings(has.map(x => x.p), 30, 7)}
      <div class="mq-best"><b>${esc(t('mq_best'))}</b>${up.length ? up.map(x => chip(x.s.id, 'done', ` <b>+${x.ch.n}</b>`)).join('') : `<p class="muted">${esc(t(has.some(x => x.ch) ? 'mq_best_no' : 'mq_best_wait'))}</p>`}</div></div>
    <div class="mq-seg">${['cards', 'table'].map(k => `<button type="button" class="${PV === k ? 'on' : ''}" aria-pressed="${PV === k}" data-pv="${k}">${esc(t('mq_pv_' + k))}</button>`).join('')}</div>
    ${PV === 'cards' ? section('mq_sec_help', help) + section('mq_sec_good', good) + section('mq_sec_none', none) : `<div class="card"><div class="tbl-wrap"><table class="mq-tb mq-cmp"><thead><tr><th>${esc(t('mq_name'))}</th>${MDC.KINDS.map(k => `<th>${RING[k]}</th>`).join('')}<th>${esc(t('mq_tests'))}</th><th>${esc(t('mq_avg'))}</th><th>${esc(t('mq_chg'))}</th><th>${esc(t('mq_last_on'))}</th></tr></thead><tbody>${all.map(({ s, p, ch }) =>
      `<tr><td><a href="#s${s.id}"><b>${esc(s.full_name)}</b></a></td>${MDC.KINDS.map(k => cell(p, k)).join('')}<td>${p?.tests ?? '—'}</td><td>${p?.avg_score == null ? '—' : +p.avg_score + '%'}</td><td>${ch ? (ch.n ? `<b class="mq-ok">+${ch.n}</b>` : '0') : '—'}</td><td class="${old(p?.last_on) ? 'mq-bad' : ''}">${fmtDate(p?.last_on)}</td></tr>`).join('')}</tbody></table></div></div>`}`;
  on('[data-pv]', (b) => { PV = b.dataset.pv; viewProgress(); $('view').querySelector(`[data-pv=${PV}]`).focus(); }); on('[data-goal]', (b) => openStudent(stu(+b.dataset.goal)));
}
const groupRings = (ps, r, w) => `<div class="mq-rings">${MDC.KINDS.map(k => { const g = MDC.groupShare(ps, k), sub = t('mq_takes', { n: g.n, all: active().length }); return `<div class="mq-ring ${k}${g.n ? '' : ' no'}" role="img" aria-label="${esc(RING[k] + ': ' + (g.pct ?? 0) + '%, ' + sub)}"><span class="mq-ring-g">${arc(g.pct, r, w)}<b>${g.pct == null ? '—' : g.pct + '<i>%</i>'}</b></span><small>${RING[k]}</small><em>${esc(sub)}</em></div>`; }).join('')}</div>`;
// large screen for meetings: totals of the group only, never a name or one student's number
function openBig() {
  const fs = active().map(facts).filter(x => x.p), ps = fs.map(x => x.p), sum = (f) => ps.reduce((n, p) => n + f(p), 0), ch = fs.filter(x => x.ch), av = ps.filter(p => p.avg_score != null);
  const box = (v, k) => `<div><b>${v}</b><span>${esc(t(k))}</span></div>`, d = document.createElement('dialog'); d.className = 'mq-bigd'; d.setAttribute('aria-label', t('mq_big'));
  d.innerHTML = `<button type="button" class="iconbtn" data-x aria-label="${esc(t('mq_leave_ok'))}">${icon('x', 22)}</button><h2>${esc(t('mq_title'))}</h2><p>${esc(t('mq_big_sub', { n: active().length }))}</p>${groupRings(ps, 56, 12)}
    <div class="mq-bign">${box(sum(lessons), 'mq_b_lessons')}${box(sum(p => p.tests || 0), 'mq_b_tests')}${box(av.length ? Math.round(av.reduce((n, p) => n + +p.avg_score, 0) / av.length) + '%' : '—', 'mq_avg')}${ch.length ? box('+' + ch.reduce((n, x) => n + x.ch.n, 0), 'mq_b_week') : ''}</div>`;
  document.body.appendChild(d); d.showModal();
  const close = () => { if (document.fullscreenElement) document.exitFullscreen().catch(() => {}); d.close(); d.remove(); };
  d.querySelector('[data-x]').onclick = close; d.addEventListener('cancel', (e) => { e.preventDefault(); close(); }); d.requestFullscreen?.().catch(() => {});
}

/* ---------------- students ---------------- */
const scoreBox = (s, kind) => {
  const x = MDC.latest(SCORES.filter(c => c.student_id === s.id), kind), v = num(x?.score), goal = kind === 'gpa' ? null : num(s[kind + '_target']);
  return `<div class="mq-sc"><small>${esc(kind === 'gpa' ? t('mq_gpa') : kind.toUpperCase())}</small><b class="${goal && v >= goal ? 'mq-ok' : ''}">${v ?? '—'}</b>${goal ? `<i>${esc(t('mq_target'))} ${goal}</i>` : ''}</div>`;
};
const metaOf = (s) => [s.grade && t('mq_grade_n', { n: s.grade }), s.home_school, s.district, s.status !== 'active' && t('mq_st_' + s.status)].filter(Boolean).join(' · ');
// next open task and the last meeting the student came to: who have I lost touch with?
function touch(s) {
  const nx = TASKS.filter(x => x.student_id === s.id && !x.done_on).sort((a, b) => (a.due_on || '9').localeCompare(b.due_on || '9'))[0], lm = held(s.id).find(x => MDC.LV(x.mark)), far = !lm || lm.day < MDC.addDays(today(), -21), late = nx?.due_on && nx.due_on < today();
  return `<dl class="mq-facts"><div>${icon('flag', 15)}<dt>${esc(t('mq_nx'))}</dt><dd>${nx ? `${esc(nx.title)}${nx.due_on ? ` <span class="${late ? 'mq-bad' : 'muted'}">· ${fmtDate(nx.due_on)}${late ? ' · ' + esc(t('mq_overdue')) : ''}</span>` : ''}` : esc(t('mq_nx_no'))}</dd></div>
    <div>${icon('calendar', 15)}<dt>${esc(t('mq_lm'))}</dt><dd class="${lm && far ? 'mq-bad' : ''}">${lm ? fmtDate(lm.day) + (far ? ' · ' + esc(t('mq_lm_ago', { n: -daysLeft(lm.day) })) : '') : esc(t('mq_lm_no'))}</dd></div></dl>`;
}
function viewStudents() {
  act(`${MACC.button()}${MDOC.button()}<button class="btn" id="aStu">${icon('plus', 17)} ${esc(t('mq_add_student'))}</button>`); MACC.mount(); MDOC.mount(); $('aStu').onclick = () => openStudent();
  const card = (s) => {
    const a = MDC.attendance(held(s.id).map(x => x.mark));
    return `<a class="card mq-card${s.status !== 'active' ? ' off' : ''}" href="#s${s.id}"><div class="mq-card-h">${av(s)}<div><b>${esc(s.full_name)}</b><small>${esc(metaOf(s))}</small></div></div>
      <div class="mq-scs">${scoreBox(s, 'ielts')}${scoreBox(s, 'sat')}${scoreBox(s, 'gpa')}</div>${touch(s)}<div class="mq-foot"><span>${icon('check', 14)} ${esc(t('mq_t_att'))}: ${a == null ? '—' : a + '%'}</span></div><span class="mq-open">${esc(t('mq_open'))} <span aria-hidden="true">→</span></span></a>`;
  }, now = active(), old = STU.filter(s => s.status !== 'active'), grid = (l) => `<div class="mq-grid">${l.map(card).join('')}</div>`;
  // the archive: everybody who is not active (paused, finished, left); closed, nothing is deleted
  $('view').innerHTML = STU.length ? `${now.length ? grid(now) : ''}${old.length ? `<details class="mq-arch"><summary>${icon('inbox', 17)} ${esc(t('mq_arch'))} <small>${old.length}</small></summary><p class="muted">${esc(t('mq_arch_p'))}</p>${grid(old)}</details>` : ''}` : empty('users', 'mq_no_students');
}
function viewOne(id) {
  const s = stu(id); if (!s) { $('view').innerHTML = empty('search', 'mq_no_students'); return; }
  act(`<button class="btn ghost" id="aEd">${icon('edit', 16)} ${esc(t('mq_edit'))}</button><button class="btn ghost" id="aSc">${icon('plus', 16)} ${esc(t('mq_add_score'))}</button><button class="btn ghost" id="aTk">${icon('flag', 16)} ${esc(t('mq_add_task'))}</button><button class="btn" id="aMt">${icon('calendar', 16)} ${esc(t('mq_add_meet'))}</button>`);
  $('aEd').onclick = () => openStudent(s); $('aSc').onclick = () => openScore(s); $('aTk').onclick = () => openTask(null, [id]); $('aMt').onclick = () => openMeet(null, [id]);
  const sc = SCORES.filter(x => x.student_id === id).sort((a, b) => (b.on_date || '').localeCompare(a.on_date || '') || b.id - a.id), mt = meetsOf(id), tk = TASKS.filter(x => x.student_id === id).sort((a, b) => !!a.done_on - !!b.done_on || (a.due_on || '9').localeCompare(b.due_on || '9'));
  const pr = progOf(id), p = pr[0], ch = MDC.change(pr);
  const exams = ['ielts', 'sat'].filter(k => s[k + '_on']).map(k => `<span class="mq-chip">${k.toUpperCase()}: ${fmtDate(s[k + '_on'])}${daysLeft(s[k + '_on']) >= 0 ? ' · ' + esc(daysText(daysLeft(s[k + '_on']))) : ''}</span>`).join('');
  $('view').innerHTML = `<div class="card mq-hero">${av(s, 'big')}<div class="mq-hero-t"><h2>${esc(s.full_name)}</h2><p class="muted">${esc([metaOf(s), s.joined_year].filter(Boolean).join(' · '))}</p>${s.goal ? `<p><b>${esc(t('mq_target'))}:</b> ${esc(s.goal)}</p>` : ''}${exams}</div><div class="mq-scs">${scoreBox(s, 'ielts')}${scoreBox(s, 'sat')}${scoreBox(s, 'gpa')}</div>${s.note ? `<p class="mq-pre mq-hero-n">${esc(s.note)}</p>` : ''}</div>
    <div class="mq-two"><div class="card"><div class="card-h"><h2>${icon('flag', 18)} ${esc(t('mq_tab_tasks'))}</h2></div>${tk.length ? tk.map(x => `<div class="mq-row"><button type="button" class="mq-tick${x.done_on ? ' on' : ''}" data-tick="${x.id}" aria-pressed="${!!x.done_on}" aria-label="${esc(x.title)}">${icon('check', 14)}</button><div><b>${esc(x.title)}</b>${x.details ? `<p class="mq-pre">${esc(x.details)}</p>` : ''}<small class="${!x.done_on && x.due_on && x.due_on < today() ? 'mq-bad' : 'muted'}">${x.done_on ? '✓ ' + fmtDate(x.done_on) : x.due_on ? fmtDate(x.due_on) + ' · ' + esc(dayN(x.due_on)) : ''}${!x.done_on && x.said_on ? ` <span class="mq-ok">✓ ${esc(t('mq_ac_said'))}</span>` : ''}</small></div></div>`).join('') : `<p class="muted">${esc(t('mq_no_tasks'))}</p>`}</div>
    <div class="card"><div class="card-h"><h2>${icon('chart', 18)} ${esc(t('mq_scores'))}</h2></div>${sc.length ? sc.map(x => `<div class="mq-row"><div><b>${esc(x.kind === 'gpa' ? t('mq_gpa') : x.kind.toUpperCase())} ${+x.score}</b>${x.mock ? ` <span class="mq-chip">${esc(t('mq_mock_s'))}</span>` : ''}<small class="muted">${x.on_date ? fmtDate(x.on_date) : esc(t('mq_day_unk'))}${x.note ? ' · ' + esc(x.note) : ''}</small></div><button type="button" class="iconbtn sm" data-dsc="${x.id}" title="${esc(t('delete'))}" aria-label="${esc(t('delete'))}">${icon('trash', 15)}</button></div>`).join('') : `<p class="muted">${esc(t('mq_no_scores'))}</p>`}</div></div>
    ${MDOC.card(s)}${MRAT.card(s)}${MAPP.card(s)}<div class="card"><div class="card-h"><h2>${icon('book', 18)} ${esc(t('mq_pl'))}</h2>${p ? `<span class="muted">${esc(t('mq_pl_at', { d: fmtDate(p.taken_on) }))}</span>` : ''}</div>${p ? `<div class="mq-group in">${rings(p)}<div class="mq-goals">${goalLine(s, p, 'ielts')}${goalLine(s, p, 'sat')}${needGoal(s) ? `<button type="button" class="mq-set" data-goal="${s.id}">${icon('flag', 14)} ${esc(t('mq_set_goal'))}</button>` : ''}</div></div><div class="mq-foot"><span>${esc(t('mq_tests'))}: <b>${p.tests ?? '—'}</b></span><span>${esc(t('mq_acc'))}: <b>${p.accuracy == null ? '—' : +p.accuracy + '%'}</b></span><span>${esc(t('mq_avg'))}: <b>${p.avg_score == null ? '—' : +p.avg_score + '%'}</b></span><span class="${old(p.last_on) ? 'mq-bad' : ''}">${esc(t('mq_last_on'))}: <b>${fmtDate(p.last_on)}</b></span>${chg(ch)}</div>` : `<p class="muted">${esc(t('mq_pl_none'))}</p>`}</div>
    <div class="card"><div class="card-h"><h2>${icon('calendar', 18)} ${esc(t('mq_tab_meetings'))}</h2></div>${mt.length ? mt.map(a => meetRow(a.m, a)).join('') : `<p class="muted">${esc(t('mq_no_meet'))}</p>`}</div>${MACC.card(s)}`;
  MAPP.wire(); MAPP.wireNew(); MRAT.wire(); MACC.wire(); MDOC.wire(s); on('[data-goal]', () => openStudent(s)); on('[data-tick]', (b) => tick(+b.dataset.tick)); on('[data-meet]', (b) => openMeet(MEETS.find(m => m.id === +b.dataset.meet)));
  on('[data-dsc]', async (b) => { if (await ask(t('mq_del_score'), { danger: true })) run(sb.from('md_scores').delete().eq('id', +b.dataset.dsc)); });
}
async function run(q) { const { error } = await q; if (error) { toast(errText(error), 'err'); return false; } toast(t('saved')); await reload(); return true; }
async function tick(id) { const x = TASKS.find(y => y.id === id); await run(sb.from('md_tasks').update({ done_on: x.done_on ? null : today() }).eq('id', id)); }
function errText(e) {
  const m = String(e?.message || e || '');
  return /md_students_gmail_uq/.test(m) ? t('mq_ac_mdup') : /md_students_name_uq/.test(m) ? t('mq_dup') : /md_scores_range|_target_check/.test(m) ? t('mq_bad_score') : /choose a student/.test(m) ? t('mq_e_who') : niceError(e);
}

/* ---------------- dialogs ---------------- */
function dlg(ic, title, body, save, del) {
  const d = document.createElement('dialog'); d.className = 'un-dlg mq-dlg';
  d.innerHTML = `<form novalidate><div class="un-dlg-h"><h2>${icon(ic, 18)} ${esc(title)}</h2><button type="button" class="iconbtn" data-x aria-label="${esc(t('cancel'))}">${icon('x', 18)}</button></div>${body}<p class="err" role="alert" hidden></p>
    <div class="un-dlg-f">${del ? `<button type="button" class="btn danger ghost" data-del>${icon('trash', 15)} ${esc(t('delete'))}</button>` : '<span></span>'}<div><button type="button" class="btn ghost" data-x>${esc(t('cancel'))}</button> <button type="submit" class="btn">${icon('check', 16)} ${esc(t('save'))}</button></div></div></form>`;
  document.body.appendChild(d); d.showModal();
  const first = JSON.stringify([...new FormData(d.querySelector('form'))]), close = () => { d.close(); d.remove(); };
  // typed text is not lost by a wrong tap: closing a changed form asks first
  const leave = async () => { if (JSON.stringify([...new FormData(d.querySelector('form'))]) === first || await ask(t('mq_leave'), { danger: true, ok: t('mq_leave_ok') })) close(); };
  d.querySelectorAll('[data-x]').forEach(b => { b.onclick = leave; }); d.addEventListener('cancel', (e) => { e.preventDefault(); leave(); });
  const err = (m) => { const e = d.querySelector('.err'); e.textContent = m; e.hidden = false; e.scrollIntoView({ block: 'nearest' }); }, btn = d.querySelector('[type=submit]');
  d.querySelector('form').onsubmit = async (e) => {
    e.preventDefault(); d.querySelector('.err').hidden = true;
    const bad = [...d.querySelectorAll('[required]')].find(x => !x.value.trim()); if (bad) { bad.focus(); return err(t('mq_e_fill')); }
    if ([...d.querySelectorAll('input')].some(x => x.validity.badInput)) return err(t('mq_bad_score'));
    btn.disabled = true;
    try { const { error } = await save(d.querySelector('form').elements, d); if (error) throw error; close(); toast(t('saved')); await reload(); } catch (x) { err(typeof x === 'string' ? x : errText(x)); btn.disabled = false; }
  };
  if (del) d.querySelector('[data-del]').onclick = async () => { if (!await ask(del.q, { danger: true })) return; const { error } = await del.run(); if (error) return err(errText(error)); close(); toast(t('saved')); if (del.then) location.hash = del.then; await reload(); };
  return d;
}
const inp = (name, key, v, attrs = '', wide = false) => `<label class="${wide ? 'un-wide' : ''}">${esc(t(key))}${/required/.test(attrs) ? ' *' : ''}<input name="${name}" value="${esc(v ?? '')}" ${attrs}></label>`;
const area = (name, key, v, max, rows = 3) => `<label class="un-wide">${esc(t(key))}<textarea name="${name}" maxlength="${max}" rows="${rows}">${esc(v ?? '')}</textarea></label>`;
const pick = (name, key, list, cur, label) => `<label>${esc(t(key))}<select name="${name}">${list.map(v => `<option value="${v}"${String(v) === String(cur ?? '') ? ' selected' : ''}>${esc(v === '' ? '—' : label(v))}</option>`).join('')}</select></label>`;
const val = (f, k) => { const v = f[k].value.trim(); return v === '' ? null : v; };

function openStudent(s) {
  const x = s || { status: 'active', full_name: '' }, canPh = STU.some(y => 'photo' in y); let ph = okPhoto(x.photo) ? x.photo : null;   // no box before sql/194
  const d = dlg('user', s ? s.full_name : t('mq_add_student'), `<div class="un-f">${canPh ? `<div class="un-wide mq-ph"><span data-ph></span><div><label class="btn ghost sm">${icon('upload', 14)} ${esc(t('mq_ph_add'))}<input type="file" accept="image/*" data-phf></label> <button type="button" class="btn ghost sm" data-phx>${icon('trash', 14)} ${esc(t('mq_ph_del'))}</button><p class="muted">${esc(t('mq_ph_note'))}</p><input type="hidden" name="phs" value=""></div></div>` : ''}${inp('full_name', 'mq_name', x.full_name, 'required maxlength="120" autocomplete="off"', true)}
    ${pick('grade', 'mq_grade', ['', 9, 10, 11], x.grade, v => t('mq_grade_n', { n: v }))}${pick('status', 'mq_status', ['active', 'paused', 'finished', 'left'], x.status, v => t('mq_st_' + v))}
    ${inp('home_school', 'mq_school', x.home_school, 'maxlength="160"')}${inp('district', 'mq_district', x.district, 'maxlength="80"')}${inp('ielts_target', 'mq_ielts_t', x.ielts_target, 'type="number" min="1" max="9" step="0.5"')}${inp('sat_target', 'mq_sat_t', x.sat_target, 'type="number" min="400" max="1600" step="10"')}
    ${inp('ielts_on', 'mq_ielts_on', x.ielts_on, 'type="date"')}${inp('sat_on', 'mq_sat_on', x.sat_on, 'type="date"')}${inp('joined_year', 'mq_joined', x.joined_year, 'type="number" min="2025" max="2060"')}${inp('platform_name', 'mq_pl_name', x.platform_name, 'maxlength="120" autocomplete="off"')}
    ${STU.some(y => 'gmail' in y) ? inp('gmail', 'mq_ac_mail', x.gmail, 'type="email" maxlength="120" autocomplete="off" placeholder="name@gmail.com"', true) : ''}${inp('goal', 'mq_goal', x.goal, 'maxlength="500"', true)}${area('note', 'mq_note', x.note, 2000)}<p class="muted un-wide">${esc(t('mq_priv'))}</p></div>`,
  async (f) => {
    const v = {}; ['full_name', 'home_school', 'district', 'goal', 'note', 'platform_name', 'ielts_on', 'sat_on', 'status'].forEach(k => { v[k] = val(f, k); });
    ['grade', 'ielts_target', 'sat_target', 'joined_year'].forEach(k => { v[k] = num(val(f, k)); });
    if (canPh) v.photo = ph;
    if (f.gmail) { v.gmail = val(f, 'gmail'); if (v.gmail && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v.gmail)) throw t('mq_ac_mail') + '?'; }
    if ((v.ielts_target != null && !okScore('ielts', v.ielts_target)) || (v.sat_target != null && !okScore('sat', v.sat_target))) throw t('mq_bad_score');
    return s ? sb.from('md_students').update(v).eq('id', s.id) : sb.from('md_students').insert(v);
  }, s && { q: t('mq_del_student', { n: s.full_name }), run: async () => { const r = await MDOC.clear(s.id); return r.error ? r : sb.from('md_students').delete().eq('id', s.id); }, then: '#students' });
  if (!canPh) return;
  const f = d.querySelector('[data-phf]'), draw = () => { d.querySelector('[data-ph]').innerHTML = av({ full_name: d.querySelector('[name=full_name]').value || '?', photo: ph }, 'big'); d.querySelector('[data-phx]').hidden = !ph; };
  const set = (v) => { ph = v; d.querySelector('[name=phs]').value = Date.now(); draw(); };   // phs changes, so closing asks first
  f.onchange = async () => { const e = d.querySelector('.err'); e.hidden = true; try { set(await shrinkPhoto(f.files[0])); } catch (x2) { e.textContent = typeof x2 === 'string' ? x2 : t('mq_ph_bad'); e.hidden = false; } f.value = ''; };
  d.querySelector('[data-phx]').onclick = () => set(null); draw();
}
const okScore = (k, v) => Number.isFinite(v) && (k === 'ielts' ? v >= 0 && v <= 9 && Number.isInteger(v * 2) : k === 'sat' ? v >= 400 && v <= 1600 && v % 10 === 0 : v >= 1 && v <= 5);
function openScore(s) {
  dlg('chart', t('mq_add_score') + ' · ' + s.full_name, `<div class="un-f">${pick('kind', 'mq_kind', ['ielts', 'sat', 'gpa'], 'ielts', v => (v === 'gpa' ? t('mq_gpa') : v.toUpperCase()))}${inp('score', 'mq_score', '', 'required type="number" step="any" inputmode="decimal"')}${inp('on_date', 'mq_day', today(), `type="date" max="${today()}"`)}${inp('note', 'mq_note', '', 'maxlength="200"')}
    <label class="mq-ck un-wide"><input type="checkbox" name="mock"> ${esc(t('mq_mock'))}</label></div>`, async (f) => {
    const kind = f.kind.value, score = num(val(f, 'score')); if (!okScore(kind, score)) throw t('mq_bad_score');
    return sb.from('md_scores').insert({ student_id: s.id, kind, score, on_date: val(f, 'on_date'), note: val(f, 'note'), mock: kind !== 'gpa' && f.mock.checked });
  });
}

/* ---------------- meetings ---------------- */
function meetRow(m, a) {
  const list = ATT.filter(x => x.meeting_id === m.id), came = list.filter(x => MDC.LV(x.mark)).length;
  return `<button type="button" class="mq-meet" data-meet="${m.id}"><span class="mq-day"><b>${+m.held_on.slice(8)}</b><small>${esc(monShort(+m.held_on.slice(5, 7) - 1))}</small></span><span class="mq-meet-t"><b>${esc(m.topic)}</b><small>${[m.starts_at && m.starts_at.slice(0, 5), t('mq_f_' + m.form), m.status === 'held' && !a && t('mq_came_n', { a: came, n: list.length })].filter(Boolean).map(esc).join(' · ')}</small>${a?.note ? `<small class="mq-pre">${esc(a.note)}</small>` : ''}</span>
    ${a && m.status === 'held' ? `<span class="mq-st ${a.mark || 'none'}">${esc(t('mq_m_' + (a.mark || 'none')))}</span>` : `<span class="mq-st ${m.status}">${esc(t('mq_ms_' + m.status))}</span>`}</button>`;
}
function viewMeetings() {
  act(`<button class="btn" id="aMeet">${icon('plus', 17)} ${esc(t('mq_add_meet'))}</button>`); $('aMeet').onclick = () => openMeet();
  $('view').innerHTML = MEETS.length ? `<div class="card">${MEETS.map(m => meetRow(m)).join('')}</div>` : empty('calendar', 'mq_no_meet');
  on('[data-meet]', (b) => openMeet(MEETS.find(m => m.id === +b.dataset.meet)));
}
function openMeet(m, ids) {
  const x = m || { held_on: today(), form: ids ? 'one' : 'group', status: 'held' }, list = m ? ATT.filter(a => a.meeting_id === m.id) : [];
  const people = STU.filter(s => s.status === 'active' || list.some(a => a.student_id === s.id)), MARKS = ['came', 'late', 'excused', 'absent'];
  const d = dlg('calendar', m ? m.topic : t('mq_add_meet'), `<div class="un-f">${inp('topic', 'mq_topic', x.topic, 'required maxlength="200" autocomplete="off"', true)}${inp('held_on', 'mq_day', x.held_on, 'required type="date"')}${inp('starts_at', 'mq_time', (x.starts_at || '').slice(0, 5), 'type="time"')}
    ${pick('form', 'mq_form', ['group', 'one', 'online', 'parents'], x.form, v => t('mq_f_' + v))}${pick('status', 'mq_status', ['planned', 'held', 'cancelled'], x.status, v => t('mq_ms_' + v))}${area('notes', 'mq_talk', x.notes, 4000)}
    <fieldset class="un-wide mq-ppl"><legend>${esc(t('mq_who'))}</legend><button type="button" class="btn ghost sm" data-all>${icon('check', 14)} ${esc(t('mq_all_came'))}</button>${people.map(s => {
      const a = list.find(y => y.student_id === s.id), inIt = m ? !!a : ids ? ids.includes(s.id) : true;
      return `<div class="mq-p" data-p="${s.id}"><label class="mq-ck"><input type="checkbox" name="in${s.id}"${inIt ? ' checked' : ''}> <b>${esc(s.full_name)}</b></label>
        <span class="mq-marks" role="radiogroup" aria-label="${esc(s.full_name)}">${MARKS.map(k => `<label class="${k}"><input type="radio" name="mk${s.id}" value="${k}"${a?.mark === k ? ' checked' : ''}><span>${esc(t('mq_m_' + k))}</span></label>`).join('')}</span>
        <details${a?.note ? ' open' : ''}><summary>${esc(t('mq_more'))}</summary><div class="un-f"><label class="un-wide">${esc(t('mq_note'))}<textarea name="nt${s.id}" rows="2" maxlength="1000">${esc(a?.note || '')}</textarea></label><label>${esc(t('mq_step'))}<input name="nx${s.id}" maxlength="200" autocomplete="off"></label><label>${esc(t('mq_due'))}<input type="date" name="du${s.id}"></label></div></details></div>`;
    }).join('') || `<p class="muted">${esc(t('mq_no_students'))}</p>`}</fieldset></div>`,
  async (f) => {
    const st = f.status.value, rows = people.filter(s => f['in' + s.id].checked).map(s => ({ id: s.id, mark: st === 'planned' ? '' : f['mk' + s.id].value, note: f['nt' + s.id].value, next: f['nx' + s.id].value, due: f['du' + s.id].value }));
    if (!rows.length) throw t('mq_e_who');
    if (st === 'held' && f.held_on.value > today()) throw t('mq_e_future');
    if (st === 'held' && rows.some(r => !r.mark)) throw t('mq_e_mark');
    if (rows.some(r => r.next.trim().length === 1)) throw t('mq_e_fill');
    return sb.rpc('md_meeting_save', { p_id: m?.id ?? null, p: { topic: f.topic.value, held_on: f.held_on.value, starts_at: f.starts_at.value, form: f.form.value, status: st, notes: f.notes.value, people: rows } });
  }, m && { q: t('mq_del_meet'), run: () => sb.from('md_meetings').delete().eq('id', m.id) });
  const f = d.querySelector('form').elements, sync = () => {
    d.querySelectorAll('.mq-p').forEach(p => p.classList.toggle('out', !f['in' + p.dataset.p].checked)); d.querySelector('.mq-ppl').classList.toggle('plan', f.status.value === 'planned');
  };
  d.querySelector('[data-all]').onclick = () => people.forEach(s => { if (f['in' + s.id].checked) d.querySelector(`[name=mk${s.id}][value=came]`).checked = true; });
  f.held_on.addEventListener('change', () => { if (f.held_on.value > today() && f.status.value === 'held') f.status.value = 'planned'; sync(); });   // a future day is a plan
  d.addEventListener('change', sync); sync();
}

/* ---------------- tasks ---------------- */
const batches = () => Object.values(TASKS.reduce((o, x) => { (o[x.batch] ||= []).push(x); return o; }, {})).sort((a, b) => (a[0].due_on || '9').localeCompare(b[0].due_on || '9'));
function viewTasks() {
  act(`<button class="btn" id="aTask">${icon('plus', 17)} ${esc(t('mq_add_task'))}</button>`); $('aTask').onclick = () => openTask();
  const all = batches(), isOpen = (b) => b.some(x => !x.done_on), rows = all.filter(b => (SHOW === 'open') === isOpen(b));
  $('view').innerHTML = !all.length ? empty('flag', 'mq_no_tasks') : `<div class="mq-seg">${['open', 'done'].map(k => `<button type="button" class="${SHOW === k ? 'on' : ''}" aria-pressed="${SHOW === k}" data-show="${k}">${esc(t('mq_f_' + k))} ${all.filter(b => (k === 'open') === isOpen(b)).length}</button>`).join('')}</div><p class="muted">${esc(t('mq_tap'))}</p>` + rows.map(b => {
    const x = b[0], late = isOpen(b) && x.due_on && x.due_on < today(), n = b.filter(y => y.done_on).length;
    return `<div class="card mq-task"><div class="card-h"><div><h3>${esc(x.title)}</h3><small class="${late ? 'mq-bad' : 'muted'}">${[x.due_on && fmtDate(x.due_on) + (isOpen(b) ? ' · ' + dayN(x.due_on) : ''), t('mq_done_n', { a: n, n: b.length })].filter(Boolean).map(esc).join(' · ')}</small></div><button type="button" class="btn ghost sm" data-ed="${x.batch}">${icon('edit', 14)} ${esc(t('mq_edit'))}</button></div>${x.details ? `<p class="mq-pre">${esc(x.details)}</p>` : ''}
      <div>${b.slice().sort((p, q) => (stu(p.student_id)?.full_name || '').localeCompare(stu(q.student_id)?.full_name || '')).map(y => `<button type="button" class="mq-chip${y.done_on ? ' done' : ''}" data-tick="${y.id}" aria-pressed="${!!y.done_on}">${y.done_on ? icon('check', 13) : ''} ${esc(stu(y.student_id)?.full_name || '—')}${!y.done_on && y.said_on ? ` <b class="mq-ok">✓ ${esc(t('mq_ac_said'))}</b>` : ''}</button>`).join('')}</div></div>`;
  }).join('');
  on('[data-show]', (b) => { SHOW = b.dataset.show; viewTasks(); }); on('[data-tick]', (b) => tick(+b.dataset.tick)); on('[data-ed]', (b) => openTask(TASKS.filter(x => x.batch === b.dataset.ed)));
}
function openTask(b, ids) {
  const x = b?.[0] || {}, has = b ? b.map(y => y.student_id) : ids || active().map(s => s.id), people = STU.filter(s => s.status === 'active' || has.includes(s.id));
  dlg('flag', b ? x.title : t('mq_add_task'), `<div class="un-f">${inp('title', 'mq_task', x.title, 'required minlength="2" maxlength="200" autocomplete="off"', true)}${area('details', 'mq_details', x.details, 2000)}${inp('due_on', 'mq_due', x.due_on, 'type="date"')}
    <fieldset class="un-wide mq-pick"><legend>${esc(t('mq_who'))}</legend>${people.map(s => `<label class="mq-ck"><input type="checkbox" name="who" value="${s.id}"${has.includes(s.id) ? ' checked' : ''}> ${esc(s.full_name)}</label>`).join('')}</fieldset></div>`,
  async (f, d) => {
    const who = [...d.querySelectorAll('[name=who]:checked')].map(c => +c.value); if (!who.length) throw t('mq_e_who');
    return sb.rpc('md_task_save', { p_batch: b ? x.batch : null, p: { title: f.title.value, details: f.details.value, due_on: f.due_on.value, ids: who } });
  }, b && { q: t('mq_del_task'), run: () => sb.from('md_tasks').delete().eq('batch', x.batch) });
}

/* ---------------- announcements ---------------- */
function viewNews() {
  act(`<button class="btn" id="aNews">${icon('plus', 17)} ${esc(t('mq_add_news'))}</button>`); $('aNews').onclick = () => openNews();
  $('view').innerHTML = `<p class="muted">${esc(t('mq_news_how'))}</p>` + (NEWS.length ? NEWS.map(n => `<div class="card mq-task"><div class="card-h"><div><h3>${n.pinned ? icon('pin', 15) + ' ' : ''}${esc(n.title)}</h3><small class="muted">${fmtDate(n.created_at)}</small></div><div class="mq-btns"><button type="button" class="btn ghost sm" data-cp="${n.id}">${icon('send', 14)} ${esc(t('mq_copy'))}</button><button type="button" class="btn ghost sm" data-ed="${n.id}">${icon('edit', 14)} ${esc(t('mq_edit'))}</button></div></div>${n.body ? `<p class="mq-pre">${esc(n.body)}</p>` : ''}</div>`).join('') : empty('megaphone', 'mq_no_news'));
  const get = (id) => NEWS.find(n => n.id === +id);
  on('[data-ed]', (b) => openNews(get(b.dataset.ed)));
  on('[data-cp]', async (b) => { const n = get(b.dataset.cp); try { await navigator.clipboard.writeText([n.title, n.body].filter(Boolean).join('\n\n')); toast(t('mq_copied')); } catch (e) { toast(niceError(e), 'err'); } });
}
function openNews(n) {
  dlg('megaphone', n ? n.title : t('mq_add_news'), `<div class="un-f">${inp('title', 'mq_n_title', n?.title, 'required maxlength="200" autocomplete="off"', true)}${area('body', 'mq_n_body', n?.body, 4000, 7)}<label class="mq-ck un-wide"><input type="checkbox" name="pinned"${n?.pinned ? ' checked' : ''}> ${esc(t('mq_pin'))}</label></div>`,
    async (f) => { const v = { title: val(f, 'title'), body: val(f, 'body'), pinned: f.pinned.checked }; return n ? sb.from('md_news').update(v).eq('id', n.id) : sb.from('md_news').insert(v); }, n && { q: t('mq_del_news'), run: () => sb.from('md_news').delete().eq('id', n.id) });
}

/* ---------------- copy of the platform's dashboard: no password, no connection; the person (or a helper) pastes the text ---------------- */
function openPlatform() {
  let rows = [];
  const d = dlg('download', t('mq_pl_btn'), `<ol class="mq-how">${t('mq_pl_how').split('\n').map(x => `<li>${esc(x.replace(/^\d\.\s*/, ''))}</li>`).join('')}</ol><div class="un-f"><label class="un-wide">${esc(t('mq_pl_paste'))}<textarea id="plText" rows="5"></textarea></label></div><div id="plRes" aria-live="polite"></div>`,
    async () => {
      if (!rows.length) throw t('mq_pl_bad');
      const sel = rows.map((r, i) => ({ r, id: +d.querySelector(`[data-pl="${i}"]`).value })).filter(x => x.id);
      if (!sel.length || new Set(sel.map(x => x.id)).size !== sel.length) throw t('mq_e_who');
      // a name spelled differently is remembered, so the next copy finds the student at once
      for (const { r, id } of sel) if (![stu(id).full_name, stu(id).platform_name].some(n => MDC.key(n) === MDC.key(r.name))) { const { error } = await sb.from('md_students').update({ platform_name: r.name.slice(0, 120) }).eq('id', id); if (error) throw error; }
      return sb.from('md_progress').upsert(sel.map(({ r, id }) => ({ student_id: id, taken_on: today(), last_on: r.last_on, tests: r.tests, accuracy: r.accuracy, avg_score: r.avg_score, courses: r.courses })), { onConflict: 'student_id,taken_on' });
    });
  d.querySelector('#plText').oninput = (e) => {
    rows = MDC.readPlatform(e.target.value); const box = d.querySelector('#plRes');
    if (!rows.length) { box.innerHTML = e.target.value.trim() ? `<p class="mq-bad">${esc(t('mq_pl_bad'))}</p>` : ''; return; }
    box.innerHTML = `<p><b>${esc(t('mq_pl_found', { n: rows.length }))}</b></p>` + rows.map((r, i) => {
      const hit = STU.find(s => [s.full_name, s.platform_name].some(n => n && MDC.key(n) === MDC.key(r.name)));
      return `<div class="mq-pl${hit ? '' : ' new'}"><span><b>${esc(r.name)}</b><small>${esc(r.courses.map(c => c.n + ' ' + (c.all ? c.r || '✓' : c.d + '/' + c.t)).join(' · '))}</small></span><select data-pl="${i}" aria-label="${esc(r.name)}"><option value="">${esc(t('mq_pl_skip'))}</option>${STU.map(s => `<option value="${s.id}"${hit === s ? ' selected' : ''}>${esc(s.full_name)}</option>`).join('')}</select></div>`;
    }).join('');
  };
}
