// Lesson observations (observe.html, sql/53 + 54). Labels in observe-i18n.js (prefix ob_), styles in observe.css (prefix ob-).
// Observers (admin + obs_staff): overview, new observation, plan, teachers, log, report, rubric; the admin also names observers.
// The observed teacher (teachers.profile_id): "My lessons" with every observation of their lessons, self-rating and a reply box.
// Scores: { A1: 1..4 | 0 (not observed) }. The 13 ids must match obs_guard() in sql/54.
// Part 2 lives in observe-plan.js (OP: plan, coverage, timetable, subject groups, calibration) and observe-report.js (OR: report).
const $ = (id) => document.getElementById(id);
const RUBRIC = [['A', ['A1', 'A2', 'A3']], ['B', ['B1', 'B2', 'B3']], ['C', ['C1', 'C2', 'C3', 'C4']], ['D', ['D1', 'D2', 'D3']]];
const IDS = RUBRIC.flatMap(([, ids]) => ids);
const TYPES = ['formal', 'walk', 'peer'];
const STEPS = ['done', 'partly', 'not_yet', 'open'];
const MAX_PHOTOS = 6;
let ME = null, ADMIN = false, OBSERVER = false;
let TEACHERS = [], OBS = [], STAFF = [], MYSLUGS = [], NAMES = {}, SELF = {}, PLAN = [];
let F = null;                                    // the form being filled (new or edit)
const FL = { t: '', o: '', type: '', q: '', p: 'all', g: '' };   // log + overview filters
let RO = null;                                   // trend chart observer
// Opening without internet (the installed app): who I am and the lists a new observation needs are kept from the last
// online visit. No observation, score or feedback is kept here: those show again when the internet is back.
let OFFSTART = false;
const BOOT = { read() { try { return JSON.parse(localStorage.getItem('ob-boot') || 'null'); } catch { return null; } },
  write(v) { try { localStorage.setItem('ob-boot', JSON.stringify(v)); } catch {} } };

const isNum = (v) => typeof v === 'number' && !isNaN(v);
const mean = (a) => (a.length ? a.reduce((x, y) => x + y, 0) / a.length : null);
const f1 = (v) => (isNum(v) ? v.toFixed(1) : '—');
const fmtD = (d) => (d ? fmtDate(d + 'T00:00:00') : '—');
const norm = (s) => String(s || '').normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[‘’ʻʼ'`]/g, '').replace(/ı/g, 'i').toLowerCase().trim();
const avg = (o) => mean(Object.values(o.scores || {}).filter(v => v > 0));
const totAvg = (o) => mean((o.on_task || []).filter(isNum));
const domAvg = (o, ids) => mean(ids.map(i => o.scores?.[i]).filter(v => v > 0));
const indAvg = (list, id) => mean(list.map(o => o.scores?.[id]).filter(v => v > 0));
const lvOf = (v) => (!isNum(v) ? 0 : v < 1.75 ? 1 : v < 2.5 ? 2 : v < 3.25 ? 3 : 4);
const chip = (v) => { const l = lvOf(v); return l ? `<span class="ob-chip ob-c${l}">${f1(v)} · ${esc(t('ob_lv' + l))}</span>` : '<span class="ob-chip ob-c0">—</span>'; };
const stepChip = (s) => `<span class="ob-step ob-step-${esc(s || 'open')}">${esc(t('ob_st_' + (s || 'open')))}</span>`;
const tch = (slug) => TEACHERS.find(x => x.slug === slug);
const tName = (slug) => nameCase(tch(slug)?.full_name || slug);
const nameOf = (id) => NAMES[id]?.full_name || '—';
const canEdit = (o) => OBSERVER && !o._queued && (ADMIN || o.observer_id === ME.user.id);
const mine = (o) => MYSLUGS.includes(o.teacher_slug);
const byTeacher = (slug) => OBS.filter(o => o.teacher_slug === slug).sort((a, b) => (a.observed_on < b.observed_on ? -1 : 1));
const bar = (label, v) => `<div class="ob-bar"><span class="ob-bar-l">${label}</span><span class="ob-bar-t"><i class="${isNum(v) && v < 2.5 ? 'lo' : ''}" style="width:${isNum(v) ? (v / 4) * 100 : 0}%"></i></span><b>${f1(v)}</b></div>`;
const daysAgo = (d) => Math.round((new Date(localDay() + 'T00:00:00') - new Date(d + 'T00:00:00')) / 86400000);
const selfAvg = (id) => (SELF[id] ? mean(Object.values(SELF[id].scores || {}).filter(v => v > 0)) : null);

function errText(e) {
  const m = String(e?.message || e || '');
  const map = [['row-level security', 'ob_e_rights'], ['only the observed teacher', 'ob_e_rights'], ['only observers', 'ob_e_rights'],
    ['reply needs', 'ob_e_reply'], ['does not exist', 'ob_e_setup'], ['at most 6 photos', 'ob_e_photos'], ['private pictures only', 'ob_e_pic']];
  const hit = map.find(([k]) => m.includes(k));
  return hit ? t(hit[1]) : niceError(e);
}
const netFail = (e) => !navigator.onLine || /Failed to fetch|NetworkError|Load failed|network/i.test(String(e?.message || e || ''));

(async () => {
  const boot = BOOT.read();
  // without internet an old sign-in can take very long to give up: with a saved start, wait 2.5 s at most
  try { ME = await Promise.race([getMe(), new Promise(ok => setTimeout(ok, !navigator.onLine && boot ? 2500 : 120000, null))]); } catch { ME = null; }
  if (!ME && boot && !navigator.onLine) { ME = { user: { id: boot.uid, email: '' }, profile: boot.profile }; OFFSTART = true; }   // sign-in ran out while offline
  if (!ME) return location.replace('index.html');
  let o = { data: null }, s = { data: null };
  if (!OFFSTART) {
    [o, s] = await Promise.all([sb.rpc('obs_is_observer'), sb.rpc('obs_my_slugs')]);
    if (o.error && netFail(o.error) && boot && boot.uid === ME.user.id) { ME.profile = boot.profile; OFFSTART = true; }
  }
  if (!isStaff(ME.profile) || !requireFeature('observe')) return location.replace('dashboard.html');
  fillUser(ME.profile, ME.user);
  $('nav').innerHTML = navHtml('ob_title', ME.profile);
  ADMIN = ME.profile.role === 'admin';
  if (OFFSTART) { OBSERVER = !!boot.observer; MYSLUGS = boot.slugs || []; }
  else {
    if (o.error) { $('view').innerHTML = `<div class="card">${emptyState('eye', errText(o.error))}</div>`; return; }
    OBSERVER = !!o.data;
    MYSLUGS = (s.data || []).map(x => (typeof x === 'string' ? x : x.obs_my_slugs));
  }
  await load();
  if (typeof OA !== 'undefined') OA.promo();
  window.addEventListener('hashchange', () => { route(); window.scrollTo(0, 0); });
  window.addEventListener('online', () => { if (OFFSTART) location.reload(); else Q.flush(); });
  window.addEventListener('offline', () => Q.banner());
  route();
  Q.flush();
})();

async function load() {
  if (OFFSTART) {   // no internet at the start: the saved teacher list and plan, plus what waits on this phone
    const boot = BOOT.read() || {};
    TEACHERS = boot.teachers || []; PLAN = boot.plan || []; STAFF = []; SELF = {}; OBS = await Q.pending();
    return;
  }
  const [a, b, c, d, e] = await Promise.all([
    sb.from('teachers').select('slug, full_name, subject, kind, position, profile_id').order('full_name'),
    fetchAll(() => sb.from('lesson_observations').select('*').order('observed_on', { ascending: false }).order('id', { ascending: false })),
    OBSERVER ? sb.from('obs_staff').select('*').order('created_at') : Promise.resolve({ data: [] }),
    fetchAll(() => sb.from('obs_self').select('*')),
    OBSERVER ? fetchAll(() => sb.from('obs_plan').select('*').order('planned_on')) : Promise.resolve({ data: [] })
  ]);
  TEACHERS = a.data || []; OBS = b.data || []; STAFF = c.data || []; PLAN = e.data || [];
  SELF = {}; (d.data || []).forEach(x => { SELF[x.observation_id] = x; });
  OBS = OBS.concat(await Q.pending());   // observations saved offline show at once, marked "waiting to send"
  const need = [...new Set(OBS.map(x => x.observer_id).concat(STAFF.map(x => x.profile_id), PLAN.map(x => x.observer_id)))].filter(i => i && !NAMES[i]);
  if (need.length) { const { data } = await sb.rpc('member_cards', { ids: need }); (data || []).forEach(x => { NAMES[x.id] = x; }); }
  if (a.data && ME.profile.role) BOOT.write({ uid: ME.user.id, profile: ME.profile, observer: OBSERVER, slugs: MYSLUGS, teachers: TEACHERS,
    plan: PLAN.filter(p => !p.done_obs && p.observer_id === ME.user.id && p.planned_on >= localDay(-7)) });
}
async function reload() { await load(); route(); }

/* ---------------- offline queue (IndexedDB; photos kept as blobs) ---------------- */
const Q = (() => {
  let db = null, busy = false;
  const open = () => db || (db = new Promise((ok, bad) => {
    try { const r = indexedDB.open('ob-queue', 1); r.onupgradeneeded = () => r.result.createObjectStore('q', { keyPath: 'key' }); r.onsuccess = () => ok(r.result); r.onerror = () => bad(r.error); }
    catch (e) { bad(e); }
  }));
  const tx = async (mode, fn) => { const d = await open(); return new Promise((ok, bad) => { const s = d.transaction('q', mode).objectStore('q'); const r = fn(s); r.onsuccess = () => ok(r.result); r.onerror = () => bad(r.error); }); };
  // only this person's rows: on a shared device another observer's row would be saved under the wrong name
  const own = (it) => String(it.row?.client_key || '').startsWith('k' + ME.user.id.slice(0, 8) + '-');
  const all = () => tx('readonly', s => s.getAll()).then(l => l.filter(own)).catch(() => []);
  async function put(item) { await tx('readwrite', s => s.put(item)); banner(); }
  async function del(key) { await tx('readwrite', s => s.delete(key)).catch(() => {}); }
  async function pending() {
    const items = await all();
    return items.map(it => ({ ...it.row, id: 'q' + it.key, observer_id: ME.user.id, _queued: true, created_at: new Date(it.at).toISOString(), teacher_reply: null, seen_at: null }));
  }
  async function banner() {
    const n = (await all()).length, el = $('obQueue');
    if (!el) return;
    const off = !navigator.onLine || OFFSTART;
    el.hidden = !n && !off;
    el.className = 'ob-queue' + (off ? ' off' : '');
    el.innerHTML = n || off ? `${icon(off ? 'alert' : 'upload', 16)}<span>${esc(n ? t('ob_q_wait', { n }) : t(OFFSTART ? 'ob_off_start' : 'ob_offline_p'))}</span>${n && !off ? `<button type="button" class="btn sm ghost" id="obQGo">${esc(t('ob_q_send'))}</button>` : ''}` : '';
    if ($('obQGo')) $('obQGo').onclick = () => flush(true);
  }
  async function flush(manual) {
    if (busy) return; busy = true;
    let sent = 0;
    try {
      for (const it of await all()) {
        if (!navigator.onLine && !manual) break;
        try { await send(it); await del(it.key); sent++; }
        catch (e) { if (netFail(e)) break; toast(errText(e), 'err'); }   // one refused row must not hold back the others
      }
    } finally { busy = false; }
    await banner();
    if (sent) { toast(t('ob_q_sent', { n: sent })); await reload(); }
  }
  return { put, pending, flush, banner, count: async () => (await all()).length };
})();

// one save: photos first (R2), then the row (client_key makes a repeated send harmless), then the follow-ups
async function send(it) {
  const row = { ...it.row };
  if (it.files?.length) {
    const ids = [];
    for (const f of it.files) { const up = await r2Upload(f, { visibility: 'private', purpose: 'observe' }); ids.push(up.id); }
    row.photos = (row.photos || []).concat(ids).slice(0, MAX_PHOTOS);
    it.files = []; it.row.photos = row.photos;   // uploaded: a retry must not upload them twice
    if (it.queued) await Q.put(it).catch(() => {});
  }
  let id = it.editId;
  if (id) { const { error } = await sb.from('lesson_observations').update(row).eq('id', id); if (error) throw error; }
  else {
    const { data, error } = await sb.from('lesson_observations').insert(row).select('id').single();
    if (error && error.code === '23505') { const r = await sb.from('lesson_observations').select('id').eq('client_key', row.client_key).maybeSingle(); if (!r.data) throw r.error || error; id = r.data.id; }
    else if (error) throw error; else id = data.id;
    it.sentId = id;   // saved: a second try from the form must change this row, not add another
  }
  for (const [oid, st] of Object.entries(it.checks || {})) { const { error } = await sb.rpc('obs_check_step', { p_id: Number(oid), p_status: st, p_in: id || null }); if (error) throw error; }
  if (it.planId && id) { const { error } = await sb.from('obs_plan').update({ done_obs: id }).eq('id', it.planId); if (error) throw error; }
  return id;
}

/* ---------------- routing ---------------- */
function tabsFor() {
  if (!OBSERVER) return ['my', 'rubric'];
  const tabs = ['overview', 'new', 'plan', 'teachers', 'log', 'report', 'rubric'];
  if (MYSLUGS.length && OBS.some(mine)) tabs.splice(6, 0, 'my');
  if (ADMIN) tabs.push('staff');
  return tabs;
}
function route() {
  if (RO) { RO.disconnect(); RO = null; }
  const tabs = tabsFor();
  const h = decodeURIComponent(location.hash.slice(1));
  let tab = tabs.includes(h) ? h : tabs[0];
  let view = null;
  if (/^o\d+$/.test(h)) { const o = OBS.find(x => String(x.id) === h.slice(1)); if (o) { view = () => viewObs(o); tab = OBSERVER && !mine(o) ? 'log' : 'my'; } }
  else if (/^e\d+$/.test(h) && OBSERVER) { const o = OBS.find(x => String(x.id) === h.slice(1)); if (o && canEdit(o)) { if (!F || F.id !== o.id) { F = fromRow(o); NEWFILES = []; } view = viewForm; tab = 'new'; } }
  else if (h.startsWith('t:') && OBSERVER) { const slug = h.slice(2); if (tch(slug)) { view = () => viewTeacher(slug); tab = 'teachers'; } }
  if (!view) view = { overview: viewOverview, new: () => { if (!F || F.id) F = draftOr(); viewForm(); }, plan: () => OP.viewPlan(), teachers: viewTeachers,
    log: viewLog, report: () => OR.viewReport(), rubric: viewRubric, my: viewMy, staff: viewStaff }[tab];
  const today = localDay();
  const badge = { my: OBS.filter(o => mine(o) && !o.seen_at).length, overview: OBS.filter(o => !o.discussed && canEdit(o)).length,
    plan: PLAN.filter(p => !p.done_obs && p.planned_on === today && p.observer_id === ME.user.id).length + OBS.filter(o => o.follow_up === today && o.observer_id === ME.user.id).length };
  $('tabs').innerHTML = tabs.map(k => `<a href="#${k}" class="${k === tab ? 'on' : ''}"${k === tab ? ' aria-current="page"' : ''}>${esc(t('ob_tab_' + k))}${badge[k] ? ` <b class="ob-count">${badge[k]}</b>` : ''}</a>`).join('');
  $('sub').textContent = t(OBSERVER ? 'ob_sub_obs' : 'ob_sub_teacher');
  $('acts').innerHTML = (typeof OA !== 'undefined' ? OA.button() : '') + (OBSERVER && tab !== 'new' ? `<a class="btn sm" href="#new">${icon('plus', 16)} ${esc(t('ob_new'))}</a>` : '');
  if (typeof OA !== 'undefined') Q.count().then(n => OA.badge((badge.plan || 0) + n));
  view();
  Q.banner();
}

/* ---------------- overview ---------------- */
function inPeriod(o) {
  if (FL.p === 'all') return true;
  if (FL.p === 'year') { const d = new Date(); const y = d.getMonth() >= 8 ? d.getFullYear() : d.getFullYear() - 1; return o.observed_on >= `${y}-09-01`; }
  return o.observed_on >= localDay(-Number(FL.p));
}
function periodSel() {
  return `<select id="fP" class="ob-sel" aria-label="${esc(t('ob_p_all'))}">${[['all', 'ob_p_all'], ['30', 'ob_p_30'], ['90', 'ob_p_90'], ['year', 'ob_p_year']].map(([v, k]) => `<option value="${v}" ${FL.p === v ? 'selected' : ''}>${esc(t(k))}</option>`).join('')}</select>`;
}
function heatCell(v) {
  if (!isNum(v)) return '<td class="ob-hc ob-hc0">—</td>';
  const p = Math.round(((v - 1) / 3) * 80 + 8);
  return `<td class="ob-hc${v < 2 ? ' low' : ''}" style="background:color-mix(in srgb,var(--teal) ${p}%,var(--card));color:${p > 48 ? '#fff' : 'var(--ink)'}">${v.toFixed(1)}</td>`;
}
const stepStats = (list) => { const w = list.filter(o => o.next_step); const c = (s) => w.filter(o => (o.next_status || 'open') === s).length;
  const checked = w.length - c('open');
  return { n: w.length, done: c('done'), partly: c('partly'), not_yet: c('not_yet'), open: c('open'), pct: checked ? Math.round(((c('done') + c('partly') / 2) / checked) * 100) : null }; };
function viewOverview() {
  const O = OBS.filter(o => !o._queued && inPeriod(o) && (!FL.g || OP.groupOf(o.subject || tch(o.teacher_slug)?.subject) === FL.g));
  const head = `<div class="ob-filters">${periodSel()}${OP.groupSel('fG2')}<span class="ob-lock">${icon('lock', 14)} ${esc(t('ob_private'))}</span></div>`;
  if (!O.length) {
    $('view').innerHTML = head + `<div class="card">${emptyState('eye', t(OBS.length ? 'ob_empty_f' : 'ob_empty'))}<p class="ob-center"><a class="btn" href="#new">${esc(t('ob_new'))}</a></p></div>`;
    bindFilters(); return;
  }
  const all = mean(O.map(avg).filter(isNum));
  const dom = RUBRIC.map(([d, ids]) => ({ d, v: mean(O.map(o => domAvg(o, ids)).filter(isNum)) }));
  const weak = dom.filter(x => isNum(x.v)).sort((a, b) => a.v - b.v)[0];
  const month = localDay().slice(0, 7);
  const tt = mean(O.map(totAvg).filter(isNum));
  const low = IDS.map(id => ({ id, v: indAvg(O, id) })).filter(x => isNum(x.v)).sort((a, b) => a.v - b.v).slice(0, 4);
  const seen = [...new Set(O.map(o => o.teacher_slug))].sort((a, b) => tName(a).localeCompare(tName(b)));
  const soon = localDay(14), st = stepStats(O);
  const pend = OBS.filter(o => canEdit(o) && (!o.discussed || (o.follow_up && o.follow_up <= soon))).slice(0, 10);
  $('view').innerHTML = head + `<div class="card ob-card">
    <h2 class="ob-find">${esc(t('ob_finding', { a: f1(all), w: weak ? t('ob_d_' + weak.d) : '—' }))}</h2>
    <div class="ob-stats">
      <div><b>${O.length}</b><span>${esc(t('ob_n_obs'))} · ${esc(t('ob_this_month', { n: O.filter(o => o.observed_on.slice(0, 7) === month).length }))}</span></div>
      <div><b>${seen.length}/${TEACHERS.filter(x => x.kind !== 'leader').length}</b><span>${esc(t('ob_t_seen'))}</span></div>
      <div><b>${f1(all)}</b><span>${esc(t('ob_avg'))}</span></div>
      <div><b>${isNum(tt) ? Math.round(tt) + '%' : '—'}</b><span>${esc(t('ob_tot'))}</span></div>
      <div><b>${st.pct == null ? '—' : st.pct + '%'}</b><span>${esc(t('ob_steps_done'))}</span></div>
    </div>
    <h3 class="ob-h3">${esc(t('ob_heat'))}</h3><p class="small muted">${esc(t('ob_heat_p'))}</p>
    <div class="ob-scroll"><table class="ob-heat"><thead><tr><th class="nm"></th>${IDS.map(id => `<th title="${esc(t('ob_i_' + id))}">${id}</th>`).join('')}<th>Σ</th></tr></thead>
    <tbody>${seen.map(slug => { const L2 = O.filter(o => o.teacher_slug === slug); return `<tr><td class="nm"><a href="#t:${encodeURIComponent(slug)}">${esc(tName(slug))}</a></td>${IDS.map(id => heatCell(indAvg(L2, id))).join('')}${heatCell(mean(L2.map(avg).filter(isNum)))}</tr>`; }).join('')}</tbody></table></div>
  </div>
  <div class="ob-two">
    <div class="card ob-card"><h3 class="ob-h3">${esc(t('ob_by_domain'))}</h3><div class="ob-bars">${dom.map(x => bar(esc(t('ob_d_' + x.d)), x.v)).join('')}</div>
      <h3 class="ob-h3 mt">${esc(t('ob_lowest'))}</h3><div class="ob-bars">${low.map(x => bar(`<b>${x.id}</b> ${esc(t('ob_i_' + x.id))}`, x.v)).join('')}</div></div>
    <div class="card ob-card"><h3 class="ob-h3">${esc(t('ob_pending'))}</h3>${pend.length ? `<ul class="ob-list">${pend.map(o => `<li><a href="#o${o.id}"><b>${esc(tName(o.teacher_slug))}</b><small class="muted">${esc(fmtD(o.observed_on))} · ${esc(o.class_name || '')} · ${esc(o.subject || '')}</small></a>
        <span class="ob-tags">${!o.discussed ? `<span class="badge in_progress">${esc(t('ob_not_disc'))}</span>` : ''}${o.follow_up ? `<span class="small muted">${esc(t('ob_due', { d: fmtD(o.follow_up) }))}</span>` : ''}</span></li>`).join('')}</ul>` : `<p class="muted">${esc(t('ob_nothing'))}</p>`}
      <h3 class="ob-h3 mt">${esc(t('ob_steps_t'))}</h3>${st.n ? `<div class="ob-stack">${['done', 'partly', 'not_yet', 'open'].map(s => st[s] ? `<i class="ob-step-${s}" style="flex:${st[s]}"></i>` : '').join('')}</div>
        <div class="ob-legend">${['done', 'partly', 'not_yet', 'open'].map(s => `<span><i class="ob-step-${s}"></i>${esc(t('ob_st_' + s))} ${st[s]}</span>`).join('')}</div>` : `<p class="muted small">${esc(t('ob_steps_none'))}</p>`}</div>
  </div>
  ${OP.subjectCard(O)}${OP.calibrationCard(O)}`;
  bindFilters();
}
function bindFilters() {
  const s = $('fP'); if (s) s.onchange = () => { FL.p = s.value; route(); };
  const g = $('fG2'); if (g) g.onchange = () => { FL.g = g.value; route(); };
}

/* ---------------- form ---------------- */
function blank(slug) { const x = slug && tch(slug); return { id: null, teacher_slug: slug || '', subject: x?.subject || '', class_name: '', observed_on: localDay(), lesson_no: null, visit_type: 'formal', scores: {}, notes: {}, photos: [], on_task: [null, null, null], strengths: '', grow: '', next_step: '', follow_up: '', discussed: false, pair_of: null, checks: {}, plan_id: null, open_notes: {} }; }
function fromRow(o) { const ot = [0, 1, 2].map(i => (isNum(o.on_task?.[i]) ? o.on_task[i] : null)); return { ...blank(), ...JSON.parse(JSON.stringify(o)), on_task: ot, follow_up: o.follow_up || '', strengths: o.strengths || '', grow: o.grow || '', next_step: o.next_step || '', subject: o.subject || '', class_name: o.class_name || '', notes: o.notes || {}, photos: o.photos || [], checks: {}, open_notes: {} }; }
let NEWFILES = [];   // photos picked in this form, not saved yet (kept out of the draft)
function draftOr(slug) {
  NEWFILES = [];
  if (slug) return blank(slug);
  try { const d = JSON.parse(localStorage.getItem('ob-draft') || 'null'); if (d && !d.id && (d.teacher_slug || Object.keys(d.scores || {}).length)) { setTimeout(() => toast(t('ob_draft')), 300); return { ...blank(), ...d }; } } catch {}
  return blank();
}
const saveDraft = () => { try { if (F && !F.id) localStorage.setItem('ob-draft', JSON.stringify(F)); } catch {} };
function sumHtml() {
  const vs = Object.values(F.scores).filter(v => v > 0), a = mean(vs);
  return `<span class="ob-sum-v"><strong>${f1(a)}</strong><span class="muted">/ 4</span> ${isNum(a) ? chip(a) : ''}<small class="muted">${esc(t('ob_rated', { n: Object.keys(F.scores).length, m: IDS.length }))}${navigator.onLine ? '' : ' · ' + esc(t('ob_offline'))}</small></span>
    <span class="ob-acts"><a class="btn ghost" href="${F.id ? '#o' + F.id : '#overview'}" id="fCancel">${esc(t('cancel'))}</a><button type="button" class="btn" id="fSave">${esc(t('save'))}</button></span>`;
}
function stepsHtml() {
  if (!F.teacher_slug) return '';
  const open = byTeacher(F.teacher_slug).filter(o => o.next_step && o.id !== F.id && !o._queued && (o.next_status || 'open') !== 'done').slice(-3).reverse();
  if (!open.length) return '';
  return `<div class="ob-prev"><h3 class="ob-h3">${icon('flag', 16)} ${esc(t('ob_prev_steps'))}</h3><p class="small muted">${esc(t('ob_prev_steps_p'))}</p>
    ${open.map(o => { const cur = F.checks[o.id] || ''; return `<div class="ob-prev-r"><div><small class="muted">${esc(fmtD(o.observed_on))} · ${stepChip(o.next_status)}</small><p>${esc(o.next_step)}</p></div>
      <div class="ob-seg" role="group">${['done', 'partly', 'not_yet'].map(s => `<button type="button" data-chk="${o.id}" data-v="${s}" class="ob-step-b-${s}" aria-pressed="${cur === s}">${esc(t('ob_st_' + s))}</button>`).join('')}</div></div>`; }).join('')}</div>`;
}
function photosHtml() {
  const old = F.photos.map((id, i) => `<span class="ob-ph"><img data-r2="${esc(id)}" alt=""><button type="button" data-delph="o${i}" aria-label="${esc(t('delete'))}">${icon('x', 14)}</button></span>`).join('');
  const neu = NEWFILES.map((f, i) => `<span class="ob-ph"><img data-blob="${i}" alt=""><button type="button" data-delph="n${i}" aria-label="${esc(t('delete'))}">${icon('x', 14)}</button></span>`).join('');
  const full = F.photos.length + NEWFILES.length >= MAX_PHOTOS;
  return `${old}${neu}${full ? '' : `<label class="ob-ph ob-ph-add">${icon('camera', 22)}<span>${esc(t('ob_ph_add'))}</span><input type="file" id="fPh" accept="image/*" capture="environment" multiple hidden></label>`}`;
}
function viewForm() {
  const opts = TEACHERS.slice().sort((a, b) => (a.kind === b.kind ? nameCase(a.full_name).localeCompare(nameCase(b.full_name)) : a.kind === 'teacher' ? -1 : 1))
    .map(x => `<option value="${esc(x.slug)}" ${x.slug === F.teacher_slug ? 'selected' : ''}>${esc(nameCase(x.full_name))}${x.subject ? ' · ' + esc(x.subject) : ''}</option>`).join('');
  const pair = F.pair_of && OBS.find(o => o.id === F.pair_of);
  $('view').innerHTML = `<form class="card ob-card ob-form" id="oForm" novalidate>
    <h2 class="ob-h2">${esc(t(F.id ? 'ob_edit' : 'ob_new'))}</h2>
    ${pair ? `<p class="ob-note-b">${icon('users', 16)} ${esc(t('ob_pair_form', { x: nameOf(pair.observer_id) }))}</p>` : ''}
    ${F.id || pair ? '' : `<div id="ttBox">${OP.timetableHtml()}</div>`}
    <div class="ob-grid">
      <div><label for="fT">${esc(t('ob_f_teacher'))} *</label><select id="fT" data-f="teacher_slug"><option value="">${esc(t('ob_choose'))}</option>${opts}</select></div>
      <div><label for="fS">${esc(t('ob_f_subject'))}</label><input id="fS" data-f="subject" maxlength="80" value="${esc(F.subject)}"></div>
      <div><label for="fC">${esc(t('ob_f_class'))}</label><input id="fC" data-f="class_name" maxlength="20" list="obCl" value="${esc(F.class_name)}" placeholder="10-A"><datalist id="obCl">${CLASSES.map(c => `<option value="${esc(c)}">`).join('')}</datalist></div>
      <div><label for="fD">${esc(t('ob_f_date'))}</label><input id="fD" type="date" data-f="observed_on" max="${localDay()}" value="${esc(F.observed_on)}"></div>
      <div><label for="fL">${esc(t('ob_f_lesson'))}</label><select id="fL" data-f="lesson_no"><option value="">—</option>${OP.BELLS.map((b, i) => `<option value="${i + 1}" ${Number(F.lesson_no) === i + 1 ? 'selected' : ''}>${i + 1} · ${b.join('–')}</option>`).join('')}</select></div>
      <div><label for="fY">${esc(t('ob_f_type'))}</label><select id="fY" data-f="visit_type">${TYPES.map(k => `<option value="${k}" ${F.visit_type === k ? 'selected' : ''}>${esc(t('ob_type_' + k))}</option>`).join('')}</select></div>
    </div>
    <div id="stepsBox">${stepsHtml()}</div>
    <h3 class="ob-h3 mt">${esc(t('ob_f_rate'))}</h3><p class="small muted">${esc(t('ob_f_rate_p'))}</p>
    ${RUBRIC.map(([d, ids]) => `<div class="ob-dom"><h4>${d}. ${esc(t('ob_d_' + d))}</h4>${ids.map(id => `<div class="ob-ind"><div><b><code>${id}</code>${esc(t('ob_i_' + id))}</b><p>${esc(t('ob_l_' + id))}</p></div>
      <div class="ob-sc" role="group" aria-label="${esc(t('ob_i_' + id))}"><button type="button" class="na" data-sc="${id}" data-v="0" title="${esc(t('ob_na_t'))}" aria-pressed="${F.scores[id] === 0}">${esc(t('ob_na'))}</button>${[1, 2, 3, 4].map(v => `<button type="button" data-sc="${id}" data-v="${v}" title="${esc(t('ob_lv' + v))}" aria-pressed="${F.scores[id] === v}">${v}</button>`).join('')}
        <button type="button" class="ob-nb${F.notes[id] ? ' on' : ''}" data-nt="${id}" title="${esc(t('ob_note_add'))}" aria-label="${esc(t('ob_note_add'))}">${icon('edit', 16)}</button></div>
      <div class="ob-nrow" id="nr${id}" ${F.notes[id] || F.open_notes[id] ? '' : 'hidden'}><input data-note="${id}" maxlength="500" value="${esc(F.notes[id] || '')}" placeholder="${esc(t('ob_note_ph'))}" aria-label="${esc(t('ob_note_add'))}"></div></div>`).join('')}</div>`).join('')}
    <div class="ob-legend">${[1, 2, 3, 4].map(v => `<span><i class="ob-c${v}"></i>${v} ${esc(t('ob_lv' + v))}</span>`).join('')}</div>
    <h3 class="ob-h3 mt">${esc(t('ob_f_tot'))}</h3><p class="small muted">${esc(t('ob_f_tot_p'))}</p>
    <div class="ob-tot">${[0, 1, 2].map(k => { const v = F.on_task[k]; return `<div class="${isNum(v) ? '' : 'off'}" id="tw${k}"><label for="fR${k}">${esc(t('ob_snap' + (k + 1)))}</label>
      <output id="to${k}">${isNum(v) ? v + '%' : esc(t('ob_not_rec'))}</output><input type="range" id="fR${k}" min="0" max="100" step="5" value="${isNum(v) ? v : 80}" data-tot="${k}">
      <button type="button" class="ob-link" data-totclear="${k}">${esc(t('ob_clear'))}</button></div>`; }).join('')}</div>
    <h3 class="ob-h3 mt">${icon('camera', 16)} ${esc(t('ob_ph_t'))}</h3><p class="small muted">${esc(t('ob_ph_p'))}</p>
    <div class="ob-phs" id="phBox">${photosHtml()}</div>
    <h3 class="ob-h3 mt">${esc(t('ob_fb'))}</h3>
    <div class="ob-grid ob-grid-fb">
      <div><label for="fGl">${esc(t('ob_f_strengths'))}</label><textarea id="fGl" data-f="strengths" rows="4" maxlength="2000">${esc(F.strengths)}</textarea></div>
      <div><label for="fW">${esc(t('ob_f_grow'))}</label><textarea id="fW" data-f="grow" rows="4" maxlength="2000">${esc(F.grow)}</textarea></div>
      <div><label for="fN">${esc(t('ob_f_next'))}</label><textarea id="fN" data-f="next_step" rows="4" maxlength="1000">${esc(F.next_step)}</textarea></div>
      <div><label for="fU">${esc(t('ob_f_follow'))}</label><input id="fU" type="date" data-f="follow_up" value="${esc(F.follow_up)}">
        <label class="ob-check"><input type="checkbox" id="fK" ${F.discussed ? 'checked' : ''}> ${esc(t('ob_f_disc'))}</label></div>
    </div>
    ${F.id ? '' : `<p class="small muted mt">${icon('bell', 13)} ${esc(t('ob_notify_p'))}</p>`}
    <p class="ask-err" id="fErr" hidden></p>
  </form><div class="ob-sum" id="sum">${sumHtml()}</div>`;
  drawThumbs();
  const form = $('oForm');
  form.addEventListener('click', (e) => {
    const b = e.target.closest('[data-sc]');
    if (b) { F.scores[b.dataset.sc] = Number(b.dataset.v); b.parentElement.querySelectorAll('[data-sc]').forEach(x => x.setAttribute('aria-pressed', String(x === b))); drawSum(); saveDraft(); return; }
    const n = e.target.closest('[data-nt]');
    if (n) { const id = n.dataset.nt, r = $('nr' + id); r.hidden = !r.hidden; F.open_notes[id] = !r.hidden; if (!r.hidden) r.querySelector('input').focus(); return; }
    const c = e.target.closest('[data-totclear]');
    if (c) { const k = Number(c.dataset.totclear); F.on_task[k] = null; $('to' + k).textContent = t('ob_not_rec'); $('tw' + k).classList.add('off'); saveDraft(); return; }
    const k = e.target.closest('[data-chk]');
    if (k) { const id = k.dataset.chk; if (F.checks[id] === k.dataset.v) delete F.checks[id]; else F.checks[id] = k.dataset.v; $('stepsBox').innerHTML = stepsHtml(); saveDraft(); return; }
    const p = e.target.closest('[data-delph]');
    if (p) { e.preventDefault(); const v = p.dataset.delph; if (v[0] === 'o') F.photos.splice(Number(v.slice(1)), 1); else NEWFILES.splice(Number(v.slice(1)), 1); drawPhotos(); saveDraft(); return; }
    const tt = e.target.closest('[data-tt]');
    if (tt) { OP.applyTimetable(tt.dataset.tt); return; }
  });
  form.addEventListener('input', (e) => {
    const el = e.target;
    if (el.dataset.tot !== undefined) { const k = Number(el.dataset.tot); F.on_task[k] = Number(el.value); $('to' + k).textContent = el.value + '%'; $('tw' + k).classList.remove('off'); }
    else if (el.dataset.note) { const v = el.value; if (v.trim()) F.notes[el.dataset.note] = v; else delete F.notes[el.dataset.note]; form.querySelector(`[data-nt="${el.dataset.note}"]`).classList.toggle('on', !!v.trim()); }
    else if (el.dataset.f && el.type !== 'checkbox' && el.tagName !== 'SELECT') F[el.dataset.f] = el.value;
    saveDraft();
  });
  form.addEventListener('change', (e) => {
    const el = e.target;
    if (el.id === 'fK') F.discussed = el.checked;
    else if (el.id === 'fPh') { addPhotos([...el.files]); return; }
    else if (el.id === 'ttDay' || el.id === 'ttNo') { OP.timetableChange(); return; }
    else if (el.tagName === 'SELECT' && el.dataset.f) {
      F[el.dataset.f] = el.dataset.f === 'lesson_no' ? (el.value ? Number(el.value) : null) : el.value;
      if (el.id === 'fT') { const x = tch(F.teacher_slug); if (x?.subject && !F.subject) { F.subject = x.subject; $('fS').value = x.subject; } $('stepsBox').innerHTML = stepsHtml(); }
    }
    saveDraft();
  });
  drawSum();
}
async function addPhotos(files) {
  for (const f of files) {
    if (F.photos.length + NEWFILES.length >= MAX_PHOTOS) { toast(t('ob_e_photos'), 'err'); break; }
    if (!/^image\//.test(f.type)) continue;
    NEWFILES.push(await compressImage(f, 1600, 0.8));
  }
  drawPhotos();
}
function drawPhotos() { $('phBox').innerHTML = photosHtml(); drawThumbs(); }
function drawThumbs(root = document) {
  root.querySelectorAll('img[data-blob]').forEach(img => { const f = NEWFILES[Number(img.dataset.blob)]; if (f) img.src = URL.createObjectURL(f); });
  loadR2(root);
}
async function loadR2(root = document) {
  for (const img of root.querySelectorAll('img[data-r2]')) {
    if (img.getAttribute('src')) continue;
    const url = await signedUrl('r2:' + img.dataset.r2).catch(() => null);
    if (url) img.src = url;
  }
}
function drawSum() {
  $('sum').innerHTML = sumHtml();
  $('fSave').onclick = saveForm;
  $('fCancel').onclick = () => { if (!F.id) try { localStorage.removeItem('ob-draft'); } catch {} F = null; NEWFILES = []; };
}
async function saveForm() {
  const btn = $('fSave');
  if (!F.teacher_slug || !Object.values(F.scores).some(v => v > 0)) { $('fErr').textContent = t('ob_e_need'); $('fErr').hidden = false; $('fErr').scrollIntoView({ block: 'center' }); return; }
  const notes = {}; Object.entries(F.notes).forEach(([k, v]) => { if (String(v).trim()) notes[k] = String(v).trim().slice(0, 500); });
  const row = { teacher_slug: F.teacher_slug, subject: F.subject.trim() || null, class_name: F.class_name.trim() || null, observed_on: F.observed_on || localDay(),
    lesson_no: F.lesson_no ? Number(F.lesson_no) : null, visit_type: F.visit_type, scores: F.scores, notes, photos: F.photos.slice(0, MAX_PHOTOS), on_task: F.on_task.filter(isNum),
    strengths: F.strengths.trim() || null, grow: F.grow.trim() || null, next_step: F.next_step.trim() || null, follow_up: F.follow_up || null, discussed: !!F.discussed,
    pair_of: F.pair_of || null };
  const key = Date.now().toString(36) + Math.random().toString(36).slice(2, 8);
  const it = { key, at: Date.now(), row, files: NEWFILES.slice(), checks: { ...F.checks }, planId: F.plan_id, editId: F.id || F.sent_id || null };
  if (!it.editId) row.client_key = 'k' + ME.user.id.slice(0, 8) + '-' + key;
  btn.disabled = true;
  const done = () => { try { localStorage.removeItem('ob-draft'); } catch {} F = null; NEWFILES = []; };
  try {
    if ((!navigator.onLine || OFFSTART) && !it.editId) throw new Error('Failed to fetch');
    const id = await send(it);
    done(); toast(t('saved')); await load(); location.hash = 'o' + id;
  } catch (e) {
    if (F && it.sentId) F.sent_id = it.sentId;
    if (netFail(e) && !it.editId) {   // no internet: keep it on this phone and send it later
      try { it.queued = true; await Q.put(it); done(); toast(t('ob_q_kept')); await load(); location.hash = 'log'; route(); return; }
      catch (e2) { $('fErr').textContent = errText(e2); $('fErr').hidden = false; }
    } else {   // what already went out (photos, the row itself) is not sent again on the next try
      if (F && NEWFILES.length && !it.files.length) { F.photos = it.row.photos; NEWFILES = []; if ($('phBox')) drawPhotos(); }
      saveDraft(); $('fErr').textContent = errText(e); $('fErr').hidden = false;
    }
  } finally { if (btn.isConnected) btn.disabled = false; }
}

/* ---------------- teachers ---------------- */
function viewTeachers() {
  $('view').innerHTML = `<div class="ob-filters"><input type="search" id="tQ" class="ob-q" placeholder="${esc(t('ob_search'))}" value="${esc(FL.tq || '')}">${OP.groupSel('fG3')}</div><div class="ob-cards" id="tList"></div>`;
  const draw = () => {
    const q = norm(FL.tq);
    const list = TEACHERS.filter(x => (!q || norm(x.full_name + ' ' + (x.subject || '')).includes(q)) && (!FL.g || OP.groupOf(x.subject) === FL.g))
      .map(x => ({ x, L2: byTeacher(x.slug) })).sort((a, b) => (b.L2.length > 0) - (a.L2.length > 0) || (a.x.kind === b.x.kind ? 0 : a.x.kind === 'teacher' ? -1 : 1) || nameCase(a.x.full_name).localeCompare(nameCase(b.x.full_name)));
    $('tList').innerHTML = list.map(({ x, L2 }) => { const last = L2[L2.length - 1];
      return `<a class="card ob-tc" href="#t:${encodeURIComponent(x.slug)}"><b>${esc(nameCase(x.full_name))}</b><small class="muted">${esc(x.subject || x.position || '')} · ${esc(t('ob_n', { n: L2.length }))}</small>
        ${bar(`<small class="muted">${esc(last ? t('ob_last', { d: fmtD(last.observed_on) }) : t('ob_never'))}</small>`, mean(L2.map(avg).filter(isNum)))}</a>`; }).join('') || `<p class="muted">${esc(t('ob_empty_f'))}</p>`;
  };
  $('tQ').oninput = (e) => { FL.tq = e.target.value; draw(); };
  $('fG3').onchange = (e) => { FL.g = e.target.value; draw(); };
  draw();
}

function trendFig(list) {
  const pts = list.filter(o => !o._queued).map(o => [o.observed_on, avg(o), selfAvg(o.id)]).filter(p => isNum(p[1]));
  return `<div class="ob-fig" id="trend" data-pts="${esc(JSON.stringify(pts))}"><svg aria-label="${esc(t('ob_trend'))}"></svg></div>
    ${pts.some(p => isNum(p[2])) ? `<div class="ob-legend"><span><i style="background:var(--teal)"></i>${esc(t('ob_observer'))}</span><span><i style="background:var(--gold)"></i>${esc(t('ob_self_short'))}</span></div>` : ''}`;
}
function drawTrend() {
  const box = $('trend'); if (!box) return;
  const s = box.querySelector('svg'); const pts = JSON.parse(box.dataset.pts || '[]');
  const draw = () => {
    const W = s.clientWidth, H = s.clientHeight; if (!W) return;
    const ml = 26, mr = 14, mt = 12, mb = 26;
    const x = (i) => (pts.length < 2 ? ml + (W - ml - mr) / 2 : ml + (i * (W - ml - mr)) / (pts.length - 1));
    const y = (v) => mt + ((4 - v) / 3) * (H - mt - mb);
    let g = [1, 2, 3, 4].map(v => `<line x1="${ml}" x2="${W - mr}" y1="${y(v)}" y2="${y(v)}" stroke="var(--line)"/><text x="${ml - 8}" y="${y(v) + 4}" text-anchor="end">${v}</text>`).join('');
    const self = pts.map((p, i) => [i, p[2]]).filter(p => isNum(p[1]));
    if (self.length) g += `<polyline fill="none" stroke="var(--gold)" stroke-width="2" stroke-dasharray="5 4" points="${self.map(([i, v]) => x(i) + ',' + y(v)).join(' ')}"/>` + self.map(([i, v]) => `<circle cx="${x(i)}" cy="${y(v)}" r="3.5" fill="var(--gold)"/>`).join('');
    g += `<polyline fill="none" stroke="var(--teal)" stroke-width="3" stroke-linejoin="round" points="${pts.map((p, i) => x(i) + ',' + y(p[1])).join(' ')}"/>`;
    g += pts.map((p, i) => `<circle cx="${x(i)}" cy="${y(p[1])}" r="5" fill="var(--card)" stroke="var(--teal)" stroke-width="3"><title>${esc(fmtD(p[0]))}: ${p[1].toFixed(1)}</title></circle>`).join('');
    const step = W < 520 ? Math.ceil(pts.length / 3) : Math.ceil(pts.length / 8);
    g += pts.map((p, i) => (i % step === 0 || i === pts.length - 1 ? `<text x="${x(i)}" y="${H - 6}" text-anchor="middle">${esc(p[0].slice(8, 10) + '.' + p[0].slice(5, 7))}</text>` : '')).join('');
    s.innerHTML = g;
  };
  RO = new ResizeObserver(draw); RO.observe(s);
}
function goalsHtml(L2) {
  const w = L2.filter(o => o.next_step && !o._queued).slice().reverse();
  if (!w.length) return '';
  return `<div class="card ob-card"><h3 class="ob-h3">${icon('flag', 16)} ${esc(t('ob_goals'))}</h3><ol class="ob-goals">${w.map(o => `<li class="ob-goal-${esc(o.next_status || 'open')}"><span class="ob-goal-dot"></span>
    <div><small class="muted">${esc(fmtD(o.observed_on))}${o.next_checked_on ? ' → ' + esc(fmtD(o.next_checked_on)) : ''}</small><p>${esc(o.next_step)}</p></div>${stepChip(o.next_status)}</li>`).join('')}</ol></div>`;
}
function profileBlock(L2) {
  const real = L2.filter(o => !o._queued);
  return `<div class="ob-two">
    <div class="card ob-card"><h3 class="ob-h3">${esc(t('ob_trend'))}</h3>${trendFig(real)}
      <h3 class="ob-h3 mt">${esc(t('ob_by_domain'))}</h3><div class="ob-bars">${RUBRIC.map(([d, ids]) => bar(esc(t('ob_d_' + d)), mean(real.map(o => domAvg(o, ids)).filter(isNum)))).join('')}</div></div>
    <div class="card ob-card"><h3 class="ob-h3">${esc(t('ob_by_ind'))}</h3><div class="ob-bars">${IDS.map(id => bar(`<b>${id}</b> ${esc(t('ob_i_' + id))}`, indAvg(real, id))).join('')}</div></div>
  </div>${goalsHtml(L2)}`;
}
function viewTeacher(slug) {
  const x = tch(slug), L2 = byTeacher(slug), a = mean(L2.map(avg).filter(isNum)), last = L2[L2.length - 1];
  $('view').innerHTML = `<div class="card ob-card ob-hd"><div><p class="muted small"><a href="#teachers">${esc(t('ob_tab_teachers'))}</a> · ${esc(x.subject || x.position || '')}</p>
      <h2 class="ob-h2">${esc(nameCase(x.full_name))}</h2><p class="muted">${esc(t('ob_n', { n: L2.length }))}${last ? ' · ' + esc(t('ob_days_ago', { n: daysAgo(last.observed_on) })) : ''}</p>
      <div class="ob-acts"><button type="button" class="btn sm" id="tObs">${icon('plus', 15)} ${esc(t('ob_observe_this'))}</button><button type="button" class="btn sm ghost" id="tPlan">${icon('calendar', 15)} ${esc(t('ob_plan_add'))}</button></div></div>
      <div class="ob-big-w"><div class="ob-big">${f1(a)}</div>${chip(a)}</div></div>
    ${L2.length ? profileBlock(L2) + `<div class="card ob-card"><h3 class="ob-h3">${esc(t('ob_latest'))} · ${esc(fmtD(last.observed_on))}</h3>${fbBlocks(last)}</div>
      <div class="card ob-card"><h3 class="ob-h3">${esc(t('ob_tab_log'))}</h3>${logTable(L2.slice().reverse())}</div>` : ''}`;
  $('tObs').onclick = () => { F = draftOr(slug); location.hash = 'new'; };
  $('tPlan').onclick = () => OP.planDlg({ teacher_slug: slug });
  drawTrend();
}

/* ---------------- log ---------------- */
function logRows() {
  const q = norm(FL.q);
  return OBS.filter(o => (!FL.t || o.teacher_slug === FL.t) && (!FL.o || o.observer_id === FL.o) && (!FL.type || o.visit_type === FL.type)
    && (!q || norm([tName(o.teacher_slug), o.class_name, o.subject, o.strengths, o.grow, o.next_step, nameOf(o.observer_id), ...Object.values(o.notes || {})].join(' ')).includes(q)));
}
function logTable(list) {
  if (!list.length) return `<p class="muted">${esc(t('ob_empty_f'))}</p>`;
  return `<div class="ob-scroll"><table class="ob-table"><thead><tr><th>${esc(t('ob_f_date'))}</th><th>${esc(t('ob_f_teacher'))}</th><th>${esc(t('ob_f_class'))}</th><th>${esc(t('ob_observer'))}</th><th class="num">${esc(t('ob_avg'))}</th><th class="num">${esc(t('ob_tot'))}</th><th>${esc(t('ob_next_short'))}</th><th>${esc(t('ob_discussed'))}</th></tr></thead>
    <tbody>${list.map(o => { const ta = totAvg(o); return `<tr><td data-l="${esc(t('ob_f_date'))}">${o._queued ? `<span>${esc(fmtD(o.observed_on))} <span class="badge in_progress">${esc(t('ob_q_badge'))}</span></span>` : `<a href="#o${o.id}">${esc(fmtD(o.observed_on))}</a>`}${o.pair_of ? ' ' + icon('users', 13) : ''}</td><td data-l="${esc(t('ob_f_teacher'))}">${esc(tName(o.teacher_slug))}</td>
      <td data-l="${esc(t('ob_f_class'))}"><span>${esc([o.class_name, o.subject].filter(Boolean).join(' · '))}<br><small class="muted">${esc(t('ob_type_' + o.visit_type))}${o.lesson_no ? ' · ' + esc(t('ob_lesson_n', { n: o.lesson_no })) : ''}</small></span></td><td data-l="${esc(t('ob_observer'))}">${esc(nameOf(o.observer_id))}</td>
      <td class="num" data-l="${esc(t('ob_avg'))}">${chip(avg(o))}</td><td class="num" data-l="${esc(t('ob_tot'))}">${isNum(ta) ? Math.round(ta) + '%' : '—'}</td>
      <td data-l="${esc(t('ob_next_short'))}">${o.next_step ? stepChip(o.next_status) : '—'}</td>
      <td data-l="${esc(t('ob_discussed'))}"><span>${o.discussed ? esc(t('yes')) : `<span class="ob-red">${esc(t('ob_no'))}</span>`}${o.teacher_reply ? ` ${icon('reply', 14)}` : ''}${SELF[o.id] ? ` <span title="${esc(t('ob_self_short'))}">🪞</span>` : ''}</span></td></tr>`; }).join('')}</tbody></table></div>`;
}
function viewLog() {
  const obsIds = [...new Set(OBS.map(o => o.observer_id).filter(Boolean))];
  const slugs = [...new Set(OBS.map(o => o.teacher_slug))].sort((a, b) => tName(a).localeCompare(tName(b)));
  $('view').innerHTML = `<div class="ob-filters">
      <select id="lT" class="ob-sel"><option value="">${esc(t('ob_all_teachers'))}</option>${slugs.map(s => `<option value="${esc(s)}" ${FL.t === s ? 'selected' : ''}>${esc(tName(s))}</option>`).join('')}</select>
      <select id="lO" class="ob-sel"><option value="">${esc(t('ob_all_observers'))}</option>${obsIds.map(i => `<option value="${esc(i)}" ${FL.o === i ? 'selected' : ''}>${esc(nameOf(i))}</option>`).join('')}</select>
      <select id="lY" class="ob-sel"><option value="">${esc(t('ob_all_types'))}</option>${TYPES.map(k => `<option value="${k}" ${FL.type === k ? 'selected' : ''}>${esc(t('ob_type_' + k))}</option>`).join('')}</select>
      <input type="search" id="lQ" class="ob-q" placeholder="${esc(t('ob_search'))}" value="${esc(FL.q)}">
      <button type="button" class="btn sm ghost" id="lX">${icon('download', 15)} ${esc(t('ob_excel'))}</button></div>
    <div class="card ob-card" id="lBody">${logTable(logRows())}</div>`;
  const redraw = () => { $('lBody').innerHTML = logTable(logRows()); };
  $('lT').onchange = (e) => { FL.t = e.target.value; redraw(); };
  $('lO').onchange = (e) => { FL.o = e.target.value; redraw(); };
  $('lY').onchange = (e) => { FL.type = e.target.value; redraw(); };
  $('lQ').oninput = (e) => { FL.q = e.target.value; redraw(); };
  $('lX').onclick = excel;
}
function excel() {
  const head = [t('ob_f_date'), t('ob_f_lesson'), t('ob_f_teacher'), t('ob_f_subject'), t('ob_f_class'), t('ob_f_type'), t('ob_observer'), ...IDS, t('ob_avg'), t('ob_tot') + ' %',
    t('ob_f_strengths'), t('ob_f_grow'), t('ob_f_next'), t('ob_next_short'), t('ob_f_follow'), t('ob_discussed'), t('ob_self_short'), t('ob_reply_t'), t('ob_notes_t')];
  const rows = logRows().filter(o => !o._queued).map(o => [o.observed_on, o.lesson_no || '', tName(o.teacher_slug), o.subject || '', o.class_name || '', t('ob_type_' + o.visit_type), nameOf(o.observer_id),
    ...IDS.map(i => (o.scores?.[i] > 0 ? o.scores[i] : '')), isNum(avg(o)) ? Number(avg(o).toFixed(2)) : '', isNum(totAvg(o)) ? Math.round(totAvg(o)) : '',
    o.strengths || '', o.grow || '', o.next_step || '', o.next_step ? t('ob_st_' + (o.next_status || 'open')) : '', o.follow_up || '', o.discussed ? t('yes') : t('ob_no'),
    isNum(selfAvg(o.id)) ? Number(selfAvg(o.id).toFixed(2)) : '', o.teacher_reply || '', Object.entries(o.notes || {}).map(([k, v]) => k + ': ' + v).join('; ')]);
  downloadXlsx(`observations-${localDay()}.xlsx`, [{ name: t('ob_tab_log').slice(0, 30), rows: [head, ...rows], widths: [11, 6, 28, 14, 8, 18, 22].concat(IDS.map(() => 5)).concat([9, 9, 40, 40, 40, 12, 11, 10, 8, 40, 50]), title: t('ob_title') }]);
}

/* ---------------- one observation ---------------- */
function fbBlocks(o) {
  return `<div class="ob-fb"><div><h4>${esc(t('ob_f_strengths'))}</h4><p>${esc(o.strengths || '—')}</p></div><div><h4>${esc(t('ob_f_grow'))}</h4><p>${esc(o.grow || '—')}</p></div>
    <div><h4>${esc(t('ob_f_next'))}</h4><p>${esc(o.next_step || '—')}</p>${o.next_step ? `<p class="mt-s">${stepChip(o.next_status)}${o.next_checked_on ? ` <small class="muted">${esc(fmtD(o.next_checked_on))}</small>` : ''}</p>` : ''}${o.follow_up ? `<p class="small muted">${esc(t('ob_due', { d: fmtD(o.follow_up) }))}</p>` : ''}</div></div>`;
}
function fbText(o) {
  const a = avg(o), ta = totAvg(o);
  return [`${t('ob_fb_head')} · ${fmtD(o.observed_on)}`, `${t('ob_f_teacher')}: ${tName(o.teacher_slug)} (${[o.subject, o.class_name].filter(Boolean).join(', ')})`,
    `${t('ob_avg')}: ${f1(a)} (${lvOf(a) ? t('ob_lv' + lvOf(a)) : '—'})`, isNum(ta) ? `${t('ob_tot')}: ${Math.round(ta)}%` : '',
    `${t('ob_f_strengths')}: ${o.strengths || '—'}`, `${t('ob_f_grow')}: ${o.grow || '—'}`, `${t('ob_f_next')}: ${o.next_step || '—'}`,
    o.follow_up ? t('ob_due', { d: fmtD(o.follow_up) }) : ''].filter(Boolean).join('\n');
}
// two sets of scores side by side (observer vs teacher, or two observers), difference coloured
function compareTable(a, b, la, lb) {
  const rows = IDS.map(id => { const x = a?.[id], y = b?.[id]; const d = x > 0 && y > 0 ? y - x : null;
    return `<tr><td><b>${id}</b> ${esc(t('ob_i_' + id))}</td><td class="num">${x > 0 ? `<span class="ob-chip ob-c${x}">${x}</span>` : '—'}</td><td class="num">${y > 0 ? `<span class="ob-chip ob-c${y}">${y}</span>` : '—'}</td>
      <td class="num"><span class="ob-diff ob-diff${d == null ? 'n' : Math.min(2, Math.abs(d))}">${d == null ? '—' : (d > 0 ? '+' : '') + d}</span></td></tr>`; }).join('');
  return `<div class="ob-scroll"><table class="ob-itab ob-cmp"><thead><tr><th></th><th class="num">${esc(la)}</th><th class="num">${esc(lb)}</th><th class="num">Δ</th></tr></thead><tbody>${rows}</tbody></table></div>`;
}
const agreement = (a, b) => { const both = IDS.filter(i => a?.[i] > 0 && b?.[i] > 0); if (!both.length) return null;
  return { n: both.length, exact: Math.round((both.filter(i => a[i] === b[i]).length / both.length) * 100), near: Math.round((both.filter(i => Math.abs(a[i] - b[i]) <= 1).length / both.length) * 100) }; };
function selfForm(o) {
  const s = SELF[o.id], sc = s ? s.scores : {};
  return `<div class="ob-self" id="selfBox"><p class="small muted">${esc(t('ob_self_p'))}</p>
    ${IDS.map(id => `<div class="ob-ind ob-ind-s"><div><b><code>${id}</code>${esc(t('ob_i_' + id))}</b></div><div class="ob-sc" role="group" aria-label="${esc(t('ob_i_' + id))}">${[1, 2, 3, 4].map(v => `<button type="button" data-ss="${id}" data-v="${v}" title="${esc(t('ob_lv' + v))}" aria-pressed="${sc[id] === v}">${v}</button>`).join('')}</div></div>`).join('')}
    <label for="sR" class="mt">${esc(t('ob_self_refl'))}</label><textarea id="sR" rows="3" maxlength="2000" placeholder="${esc(t('ob_self_refl_ph'))}">${esc(s?.reflection || '')}</textarea>
    <button type="button" class="btn sm mt-s" id="sGo">${icon('check', 15)} ${esc(t('ob_self_save'))}</button></div>`;
}
function selfBlock(o, me) {
  const s = SELF[o.id];
  if (me) return `<div class="card ob-card"><h3 class="ob-h3">🪞 ${esc(t('ob_self_t'))}</h3>${s ? `${compareTable(o.scores, s.scores, t('ob_observer'), t('ob_self_you'))}${s.reflection ? `<p class="ob-pre mt-s">${esc(s.reflection)}</p>` : ''}<details class="mt-s"><summary>${esc(t('ob_self_edit'))}</summary>${selfForm(o)}</details>` : selfForm(o)}</div>`;
  if (!s) return `<div class="card ob-card"><h3 class="ob-h3">🪞 ${esc(t('ob_self_t'))}</h3><p class="muted">${esc(t('ob_self_none'))}</p></div>`;
  const ag = agreement(o.scores, s.scores);
  return `<div class="card ob-card"><h3 class="ob-h3">🪞 ${esc(t('ob_self_t'))}${ag ? ` <span class="ob-chip ob-c0">${esc(t('ob_agree', { n: ag.near }))}</span>` : ''}</h3>${compareTable(o.scores, s.scores, t('ob_observer'), t('ob_f_teacher'))}${s.reflection ? `<p class="ob-pre mt-s"><b>${esc(t('ob_self_refl'))}:</b> ${esc(s.reflection)}</p>` : ''}</div>`;
}
function pairBlock(o) {
  const other = OBS.filter(x => !x._queued && x.id !== o.id && (x.pair_of === o.id || o.pair_of === x.id));
  return other.map(p => { const ag = agreement(o.scores, p.scores);
    return `<div class="card ob-card"><h3 class="ob-h3">${icon('users', 16)} ${esc(t('ob_pair_t'))}: <a href="#o${p.id}">${esc(nameOf(p.observer_id))}</a></h3>
      ${ag ? `<p class="ob-agree"><b>${ag.exact}%</b> ${esc(t('ob_agree_exact'))} · <b>${ag.near}%</b> ${esc(t('ob_agree_near'))}</p>` : ''}${compareTable(o.scores, p.scores, nameOf(o.observer_id), nameOf(p.observer_id))}</div>`; }).join('');
}
function viewObs(o) {
  const a = avg(o), ta = totAvg(o), me = mine(o), edit = canEdit(o);
  if (me && !o.seen_at) sb.rpc('obs_seen', { p_id: o.id }).then(({ error }) => { if (!error) o.seen_at = new Date().toISOString(); });
  // the teacher first rates their own lesson, then sees the observer's scores (they may skip this)
  const hideScores = me && !OBSERVER && !SELF[o.id] && !sessionStorage.getItem('ob-show-' + o.id);
  const paired = OBS.some(x => x.pair_of === o.id && x.observer_id === ME.user.id);
  $('view').innerHTML = `<div class="card ob-card ob-hd"><div><p class="muted small"><a href="#${me && !OBSERVER ? 'my' : 'log'}">${esc(t(me && !OBSERVER ? 'ob_tab_my' : 'ob_tab_log'))}</a> · ${esc(fmtD(o.observed_on))}${o.lesson_no ? ' · ' + esc(t('ob_lesson_n', { n: o.lesson_no })) : ''} · ${esc(t('ob_type_' + o.visit_type))}</p>
      <h2 class="ob-h2">${OBSERVER ? `<a href="#t:${encodeURIComponent(o.teacher_slug)}">${esc(tName(o.teacher_slug))}</a>` : esc(tName(o.teacher_slug))}</h2>
      <p class="muted">${esc([o.subject, o.class_name].filter(Boolean).join(' · '))} · ${esc(t('ob_observer'))}: ${esc(nameOf(o.observer_id))}</p>
      <div class="ob-acts">${OBSERVER ? `<button type="button" class="btn sm" id="oCopy">${icon('paste', 15)} ${esc(t('ob_copy'))}</button>` : ''}
        ${edit ? `<a class="btn sm ghost" href="#e${o.id}">${icon('edit', 15)} ${esc(t('edit'))}</a>
        <label class="ob-check ob-pill"><input type="checkbox" id="oDisc" ${o.discussed ? 'checked' : ''}> ${esc(t('ob_discussed'))}</label>` : ''}
        ${OBSERVER && o.observer_id !== ME.user.id && !o.pair_of && !paired ? `<button type="button" class="btn sm ghost" id="oPair">${icon('users', 15)} ${esc(t('ob_pair_add'))}</button>` : ''}
        ${edit ? `<button type="button" class="btn sm danger" id="oDel">${icon('trash', 15)} ${esc(t('delete'))}</button>` : ''}</div></div>
      <div class="ob-big-w">${hideScores ? '<div class="ob-big ob-hidden">?</div>' : `<div class="ob-big">${f1(a)}</div>${chip(a)}`}</div></div>
    ${hideScores ? `<div class="card ob-card ob-first"><h3 class="ob-h3">🪞 ${esc(t('ob_self_first'))}</h3><p class="muted">${esc(t('ob_self_first_p'))}</p>${selfForm(o)}
      <button type="button" class="ob-link mt-s" id="sSkip">${esc(t('ob_self_skip'))}</button></div>` : `
    <div class="card ob-card">${fbBlocks(o)}
      ${OBSERVER && o.next_step ? `<div class="ob-stepset"><span class="small muted">${esc(t('ob_step_mark'))}</span><div class="ob-seg" role="group">${STEPS.map(s => `<button type="button" data-step="${s}" class="ob-step-b-${s}" aria-pressed="${(o.next_status || 'open') === s}">${esc(t('ob_st_' + s))}</button>`).join('')}</div></div>` : ''}
      <div class="ob-reply"><h4>${icon('reply', 15)} ${esc(t('ob_reply_t'))}</h4>
        ${o.teacher_reply ? `<p class="ob-pre">${esc(o.teacher_reply)}</p><p class="small muted">${esc(fmtDateTime(o.replied_at))}</p>` : (me ? '' : `<p class="muted">${esc(t('ob_reply_none'))}</p>`)}
        ${me ? `<textarea id="rTx" rows="3" maxlength="2000" placeholder="${esc(t('ob_reply_ph'))}">${esc(o.teacher_reply || '')}</textarea><button type="button" class="btn sm mt-s" id="rGo">${icon('send', 15)} ${esc(t('ob_reply_send'))}</button>` : ''}
      </div></div>
    ${o.photos?.length ? `<div class="card ob-card"><h3 class="ob-h3">${icon('camera', 16)} ${esc(t('ob_ph_t'))}</h3><div class="ob-phs ob-phs-v">${o.photos.map(id => `<a class="ob-ph" href="#" data-open-ph="${esc(id)}"><img data-r2="${esc(id)}" alt=""></a>`).join('')}</div></div>` : ''}
    ${selfBlock(o, me && !OBSERVER)}
    ${pairBlock(o)}
    <div class="ob-two">
      <div class="card ob-card"><h3 class="ob-h3">${esc(t('ob_by_domain'))}</h3><div class="ob-bars">${RUBRIC.map(([d, ids]) => bar(esc(t('ob_d_' + d)), domAvg(o, ids))).join('')}</div>
        <h3 class="ob-h3 mt">${esc(t('ob_tot'))}: ${isNum(ta) ? Math.round(ta) + '%' : '—'}</h3><div class="ob-bars">${(o.on_task || []).map((v, k) => `<div class="ob-bar"><span class="ob-bar-l small muted">${esc(t('ob_snap' + (k + 1)))}</span><span class="ob-bar-t"><i style="width:${v || 0}%"></i></span><b>${isNum(v) ? v + '%' : '—'}</b></div>`).join('')}</div></div>
      <div class="card ob-card"><h3 class="ob-h3">${esc(t('ob_by_ind'))}</h3><table class="ob-itab"><tbody>${IDS.map(id => { const v = o.scores?.[id];
        return `<tr><td><b>${id}</b> ${esc(t('ob_i_' + id))}${o.notes?.[id] ? `<small class="ob-evi">${icon('edit', 12)} ${esc(o.notes[id])}</small>` : ''}</td><td class="num">${v > 0 ? `<span class="ob-chip ob-c${v}">${v} · ${esc(t('ob_lv' + v))}</span>` : `<span class="ob-chip ob-c0">${v === 0 ? esc(t('ob_na')) : '—'}</span>`}</td></tr>`; }).join('')}</tbody></table></div>
    </div>`}`;
  loadR2($('view'));
  bindSelf(o);
  if ($('sSkip')) $('sSkip').onclick = () => { sessionStorage.setItem('ob-show-' + o.id, '1'); route(); };
  $('view').querySelectorAll('[data-open-ph]').forEach(x => { x.onclick = async (e) => { e.preventDefault(); const u = await signedUrl('r2:' + x.dataset.openPh); if (u) window.open(u, '_blank', 'noopener'); }; });
  if ($('oCopy')) $('oCopy').onclick = () => { const txt = fbText(o); navigator.clipboard.writeText(txt).then(() => toast(t('ob_copied')), () => toast(txt)); };
  if ($('oPair')) $('oPair').onclick = () => { F = { ...blank(o.teacher_slug), subject: o.subject || '', class_name: o.class_name || '', observed_on: o.observed_on, lesson_no: o.lesson_no, visit_type: o.visit_type, pair_of: o.id }; NEWFILES = []; location.hash = 'new'; };
  if ($('oDisc')) $('oDisc').onchange = async (e) => { const { error } = await sb.from('lesson_observations').update({ discussed: e.target.checked }).eq('id', o.id); if (error) { toast(errText(error), 'err'); e.target.checked = !e.target.checked; } else { o.discussed = e.target.checked; toast(t('saved')); } };
  $('view').querySelectorAll('[data-step]').forEach(b => { b.onclick = async () => {
    const { error } = await sb.rpc('obs_check_step', { p_id: o.id, p_status: b.dataset.step, p_in: null });
    if (error) return toast(errText(error), 'err');
    o.next_status = b.dataset.step; o.next_checked_on = b.dataset.step === 'open' ? null : localDay(); toast(t('saved')); route();
  }; });
  if ($('oDel')) $('oDel').onclick = async () => {
    if (!(await ask(t('ob_del_q'), { danger: true }))) return;
    const { error } = await sb.from('lesson_observations').delete().eq('id', o.id);
    if (error) return toast(errText(error), 'err');
    toast(t('saved')); await load(); location.hash = 'log';
  };
  if ($('rGo')) $('rGo').onclick = async () => {
    const b = $('rGo'); b.disabled = true;
    const { error } = await sb.rpc('obs_reply', { p_id: o.id, p_text: $('rTx').value });
    b.disabled = false;
    if (error) return toast(errText(error), 'err');
    toast(t('ob_reply_sent')); await reload();
  };
}
function bindSelf(o) {
  const box = $('selfBox'); if (!box) return;
  const sc = SELF[o.id] ? { ...SELF[o.id].scores } : {};
  box.addEventListener('click', (e) => { const b = e.target.closest('[data-ss]'); if (!b) return; sc[b.dataset.ss] = Number(b.dataset.v); b.parentElement.querySelectorAll('button').forEach(x => x.setAttribute('aria-pressed', String(x === b))); });
  $('sGo').onclick = async () => {
    if (!Object.keys(sc).length) return toast(t('ob_self_need'), 'err');
    $('sGo').disabled = true;
    const { error } = await sb.rpc('obs_self_save', { p_id: o.id, p_scores: sc, p_reflection: $('sR').value });
    $('sGo').disabled = false;
    if (error) return toast(errText(error), 'err');
    toast(t('saved')); await reload();
  };
}

/* ---------------- my lessons (the observed teacher) ---------------- */
function viewMy() {
  const L2 = OBS.filter(mine).sort((a, b) => (a.observed_on < b.observed_on ? -1 : 1));
  if (!L2.length) { $('view').innerHTML = `<div class="card">${emptyState('eye', t('ob_empty_my'))}<p class="small muted ob-center">${esc(t('ob_my_p'))}</p></div>`; return; }
  const a = mean(L2.map(avg).filter(isNum)), open = L2.filter(o => o.next_step && (o.next_status || 'open') !== 'done');
  const goal = open[open.length - 1];
  $('view').innerHTML = `<div class="card ob-card ob-hd"><div><p class="muted">${esc(t('ob_my_p'))}</p><p class="muted small">${esc(t('ob_n', { n: L2.length }))}</p></div>
      <div class="ob-big-w"><div class="ob-big">${f1(a)}</div>${chip(a)}</div></div>
    ${goal ? `<div class="card ob-card ob-mygoal"><h3 class="ob-h3">${icon('flag', 16)} ${esc(t('ob_my_goal'))}</h3><p class="ob-goal-big">${esc(goal.next_step)}</p><small class="muted">${esc(fmtD(goal.observed_on))} · ${stepChip(goal.next_status)}</small></div>` : ''}
    <div class="ob-cards">${L2.slice().reverse().map(o => `<a class="card ob-tc" href="#o${o.id}"><span class="ob-tc-h"><b>${esc(fmtD(o.observed_on))}</b>${!o.seen_at ? `<span class="badge new">${esc(t('ob_new_badge'))}</span>` : ''}</span>
      <small class="muted">${esc([o.subject, o.class_name, t('ob_type_' + o.visit_type)].filter(Boolean).join(' · '))}</small>${OBSERVER || SELF[o.id] || sessionStorage.getItem('ob-show-' + o.id) ? chip(avg(o)) : `<span class="ob-chip ob-c0">🪞 ${esc(t('ob_self_go'))}</span>`}
      ${o.next_step ? `<small><b>${esc(t('ob_f_next'))}:</b> ${esc(o.next_step)}</small>` : ''}</a>`).join('')}</div>
    ${profileBlock(L2)}`;
  drawTrend();
}

/* ---------------- rubric ---------------- */
function viewRubric() {
  $('view').innerHTML = `<div class="card ob-card"><p class="ob-lead">${esc(t('ob_rub_p'))}</p>
    <h3 class="ob-h3 mt">${esc(t('ob_levels'))}</h3><div class="ob-lv">${[1, 2, 3, 4].map(v => `<div><span class="ob-chip ob-c${v}">${v} · ${esc(t('ob_lv' + v))}</span><p>${esc(t('ob_lvd' + v))}</p></div>`).join('')}</div>
    ${RUBRIC.map(([d, ids]) => `<div class="ob-dom"><h4>${d}. ${esc(t('ob_d_' + d))}</h4>${ids.map(id => `<div class="ob-ind ob-ind-r"><div><b><code>${id}</code>${esc(t('ob_i_' + id))}</b><p>${esc(t('ob_look'))}: ${esc(t('ob_l_' + id))}</p></div></div>`).join('')}</div>`).join('')}
    <h3 class="ob-h3 mt">${esc(t('ob_sources'))}</h3><ul class="small"><li><a href="https://www.cognia.org/research/eleot/" target="_blank" rel="noopener">Cognia eleot</a></li>
      <li><a href="https://www.worldbank.org/en/topic/education/brief/teach-secondary-helping-countries-track-and-improve-teaching-quality" target="_blank" rel="noopener">World Bank · Teach Secondary</a></li>
      <li><a href="https://danielsongroup.org/the-framework-for-teaching/" target="_blank" rel="noopener">Danielson Framework for Teaching</a></li></ul></div>`;
}

/* ---------------- observers (admin) ---------------- */
function viewStaff() {
  $('view').innerHTML = `<div class="card ob-card"><h3 class="ob-h3">${icon('shield', 17)} ${esc(t('ob_staff_t'))}</h3><p class="small muted">${esc(t('ob_staff_p'))}</p>
    ${STAFF.length ? STAFF.map(s => `<div class="ob-row">${icon('user', 18)}<b>${esc(nameOf(s.profile_id))}</b><button type="button" class="btn sm danger" data-rm="${esc(s.profile_id)}">${esc(t('ob_staff_rm'))}</button></div>`).join('') : `<p class="muted">${esc(t('ob_staff_none'))}</p>`}
    <label class="mt" for="sQ">${esc(t('ob_staff_add'))}</label><input id="sQ" type="search" placeholder="${esc(t('ob_staff_ph'))}" autocomplete="off"><div class="ob-res" id="sRes"></div></div>`;
  $('view').querySelectorAll('[data-rm]').forEach(x => { x.onclick = async () => {
    if (!(await ask(t('ob_staff_rm_q', { x: nameOf(x.dataset.rm) }), { danger: true }))) return;
    const { error } = await sb.from('obs_staff').delete().eq('profile_id', x.dataset.rm);
    if (error) return toast(errText(error), 'err');
    toast(t('saved')); reload();
  }; });
  let people = null;
  $('sQ').oninput = async (e) => {
    const q = norm(e.target.value);
    if (q.length < 2) { $('sRes').innerHTML = ''; return; }
    if (!people) { const { data } = await sb.rpc('people').select('id, full_name, role').order('full_name'); people = (data || []).filter(x => x.role === 'teacher' || x.role === 'admin'); }
    const list = people.filter(x => norm(x.full_name).includes(q) && !STAFF.some(s => s.profile_id === x.id)).slice(0, 10);
    $('sRes').innerHTML = list.map(x => `<button type="button" data-add="${esc(x.id)}"><b>${esc(x.full_name)}</b></button>`).join('') || `<p class="small muted">${esc(t('ob_nobody'))}</p>`;
    $('sRes').querySelectorAll('[data-add]').forEach(b => { b.onclick = async () => {
      b.disabled = true;
      const { error } = await sb.from('obs_staff').insert({ profile_id: b.dataset.add, added_by: ME.user.id });
      if (error) { b.disabled = false; return toast(errText(error), 'err'); }
      NAMES[b.dataset.add] = { full_name: b.textContent };
      toast(t('ob_added')); reload();
    }; });
  };
}
