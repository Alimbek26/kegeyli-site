// Lesson observations (observe.html, sql/53). Labels in observe-i18n.js (prefix ob_), styles in observe.css (prefix ob-).
// Observers (admin + obs_staff): overview, new observation, teachers, log, rubric; the admin also names observers.
// The observed teacher (teachers.profile_id): "My lessons" with every observation of their lessons and a reply box.
// Scores: { A1: 1..4 | 0 (not observed) }. The 13 ids must match obs_guard() in sql/53.
const $ = (id) => document.getElementById(id);
const RUBRIC = [['A', ['A1', 'A2', 'A3']], ['B', ['B1', 'B2', 'B3']], ['C', ['C1', 'C2', 'C3', 'C4']], ['D', ['D1', 'D2', 'D3']]];
const IDS = RUBRIC.flatMap(([, ids]) => ids);
const TYPES = ['formal', 'walk', 'peer'];
let ME = null, ADMIN = false, OBSERVER = false;
let TEACHERS = [], OBS = [], STAFF = [], MYSLUGS = [], NAMES = {};
let F = null;                                    // the form being filled (new or edit)
const FL = { t: '', o: '', type: '', q: '', p: 'all' };   // log + overview filters
let RO = null;                                   // trend chart observer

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
const tch = (slug) => TEACHERS.find(x => x.slug === slug);
const tName = (slug) => nameCase(tch(slug)?.full_name || slug);
const nameOf = (id) => NAMES[id]?.full_name || '—';
const canEdit = (o) => OBSERVER && (ADMIN || o.observer_id === ME.user.id);
const mine = (o) => MYSLUGS.includes(o.teacher_slug);
const byTeacher = (slug) => OBS.filter(o => o.teacher_slug === slug).sort((a, b) => (a.observed_on < b.observed_on ? -1 : 1));
const bar = (label, v) => `<div class="ob-bar"><span class="ob-bar-l">${label}</span><span class="ob-bar-t"><i class="${isNum(v) && v < 2.5 ? 'lo' : ''}" style="width:${isNum(v) ? (v / 4) * 100 : 0}%"></i></span><b>${f1(v)}</b></div>`;

function errText(e) {
  const m = String(e?.message || e || '');
  const map = [['row-level security', 'ob_e_rights'], ['only the observed teacher', 'ob_e_rights'], ['reply needs', 'ob_e_reply'], ['does not exist', 'ob_e_setup']];
  const hit = map.find(([k]) => m.includes(k));
  return hit ? t(hit[1]) : niceError(e);
}

(async () => {
  ME = await getMe();
  if (!ME) return location.replace('index.html');
  if (!isStaff(ME.profile) || !requireFeature('observe')) return location.replace('dashboard.html');
  fillUser(ME.profile, ME.user);
  $('nav').innerHTML = navHtml('ob_title', ME.profile);
  ADMIN = ME.profile.role === 'admin';
  const [o, s] = await Promise.all([sb.rpc('obs_is_observer'), sb.rpc('obs_my_slugs')]);
  if (o.error) { $('view').innerHTML = `<div class="card">${emptyState('eye', errText(o.error))}</div>`; return; }
  OBSERVER = !!o.data;
  MYSLUGS = (s.data || []).map(x => (typeof x === 'string' ? x : x.obs_my_slugs));
  await load();
  window.addEventListener('hashchange', () => { route(); window.scrollTo(0, 0); });
  route();
})();

async function load() {
  const [a, b, c] = await Promise.all([
    sb.from('teachers').select('slug, full_name, subject, kind, position, profile_id').order('full_name'),
    fetchAll(() => sb.from('lesson_observations').select('*').order('observed_on', { ascending: false }).order('id', { ascending: false })),
    OBSERVER ? sb.from('obs_staff').select('*').order('created_at') : Promise.resolve({ data: [] })
  ]);
  TEACHERS = a.data || []; OBS = b.data || []; STAFF = c.data || [];
  const need = [...new Set(OBS.map(x => x.observer_id).concat(STAFF.map(x => x.profile_id)))].filter(i => i && !NAMES[i]);
  if (need.length) { const { data } = await sb.rpc('member_cards', { ids: need }); (data || []).forEach(x => { NAMES[x.id] = x; }); }
}
async function reload() { await load(); route(); }

/* ---------------- routing ---------------- */
function tabsFor() {
  if (!OBSERVER) return ['my', 'rubric'];
  const tabs = ['overview', 'new', 'teachers', 'log', 'rubric'];
  if (MYSLUGS.length && OBS.some(mine)) tabs.splice(4, 0, 'my');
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
  else if (/^e\d+$/.test(h) && OBSERVER) { const o = OBS.find(x => String(x.id) === h.slice(1)); if (o && canEdit(o)) { if (!F || F.id !== o.id) F = fromRow(o); view = viewForm; tab = 'new'; } }
  else if (h.startsWith('t:') && OBSERVER) { const slug = h.slice(2); if (tch(slug)) { view = () => viewTeacher(slug); tab = 'teachers'; } }
  if (!view) view = { overview: viewOverview, new: () => { if (!F || F.id) F = draftOr(); viewForm(); }, teachers: viewTeachers, log: viewLog, rubric: viewRubric, my: viewMy, staff: viewStaff }[tab];
  const badge = { my: OBS.filter(o => mine(o) && !o.seen_at).length, overview: OBS.filter(o => !o.discussed && canEdit(o)).length };
  $('tabs').innerHTML = tabs.map(k => `<a href="#${k}" class="${k === tab ? 'on' : ''}"${k === tab ? ' aria-current="page"' : ''}>${esc(t('ob_tab_' + k))}${badge[k] ? ` <b class="ob-count">${badge[k]}</b>` : ''}</a>`).join('');
  $('sub').textContent = t(OBSERVER ? 'ob_sub_obs' : 'ob_sub_teacher');
  $('acts').innerHTML = OBSERVER && tab !== 'new' ? `<a class="btn sm" href="#new">${icon('plus', 16)} ${esc(t('ob_new'))}</a>` : '';
  view();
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
function viewOverview() {
  const O = OBS.filter(inPeriod);
  const head = `<div class="ob-filters">${periodSel()}<span class="ob-lock">${icon('lock', 14)} ${esc(t('ob_private'))}</span></div>`;
  if (!O.length) {
    $('view').innerHTML = head + `<div class="card">${emptyState('eye', t(OBS.length ? 'ob_empty_f' : 'ob_empty'))}<p class="ob-center"><a class="btn" href="#new">${esc(t('ob_new'))}</a></p></div>`;
    bindPeriod(); return;
  }
  const all = mean(O.map(avg).filter(isNum));
  const dom = RUBRIC.map(([d, ids]) => ({ d, v: mean(O.map(o => domAvg(o, ids)).filter(isNum)) }));
  const weak = dom.filter(x => isNum(x.v)).sort((a, b) => a.v - b.v)[0];
  const month = localDay().slice(0, 7);
  const tt = mean(O.map(totAvg).filter(isNum));
  const low = IDS.map(id => ({ id, v: indAvg(O, id) })).filter(x => isNum(x.v)).sort((a, b) => a.v - b.v).slice(0, 4);
  const seen = [...new Set(O.map(o => o.teacher_slug))].sort((a, b) => tName(a).localeCompare(tName(b)));
  const soon = localDay(14);
  const pend = OBS.filter(o => canEdit(o) && (!o.discussed || (o.follow_up && o.follow_up <= soon))).slice(0, 10);
  $('view').innerHTML = head + `<div class="card ob-card">
    <h2 class="ob-find">${esc(t('ob_finding', { a: f1(all), w: weak ? t('ob_d_' + weak.d) : '—' }))}</h2>
    <div class="ob-stats">
      <div><b>${O.length}</b><span>${esc(t('ob_n_obs'))} · ${esc(t('ob_this_month', { n: O.filter(o => o.observed_on.slice(0, 7) === month).length }))}</span></div>
      <div><b>${seen.length}/${TEACHERS.filter(x => x.kind !== 'leader').length}</b><span>${esc(t('ob_t_seen'))}</span></div>
      <div><b>${f1(all)}</b><span>${esc(t('ob_avg'))}</span></div>
      <div><b>${isNum(tt) ? Math.round(tt) + '%' : '—'}</b><span>${esc(t('ob_tot'))}</span></div>
    </div>
    <h3 class="ob-h3">${esc(t('ob_heat'))}</h3><p class="small muted">${esc(t('ob_heat_p'))}</p>
    <div class="ob-scroll"><table class="ob-heat"><thead><tr><th class="nm"></th>${IDS.map(id => `<th title="${esc(t('ob_i_' + id))}">${id}</th>`).join('')}<th>Σ</th></tr></thead>
    <tbody>${seen.map(slug => { const L2 = O.filter(o => o.teacher_slug === slug); return `<tr><td class="nm"><a href="#t:${encodeURIComponent(slug)}">${esc(tName(slug))}</a></td>${IDS.map(id => heatCell(indAvg(L2, id))).join('')}${heatCell(mean(L2.map(avg).filter(isNum)))}</tr>`; }).join('')}</tbody></table></div>
  </div>
  <div class="ob-two">
    <div class="card ob-card"><h3 class="ob-h3">${esc(t('ob_by_domain'))}</h3><div class="ob-bars">${dom.map(x => bar(esc(t('ob_d_' + x.d)), x.v)).join('')}</div>
      <h3 class="ob-h3 mt">${esc(t('ob_lowest'))}</h3><div class="ob-bars">${low.map(x => bar(`<b>${x.id}</b> ${esc(t('ob_i_' + x.id))}`, x.v)).join('')}</div></div>
    <div class="card ob-card"><h3 class="ob-h3">${esc(t('ob_pending'))}</h3>${pend.length ? `<ul class="ob-list">${pend.map(o => `<li><a href="#o${o.id}"><b>${esc(tName(o.teacher_slug))}</b><small class="muted">${esc(fmtD(o.observed_on))} · ${esc(o.class_name || '')} · ${esc(o.subject || '')}</small></a>
        <span class="ob-tags">${!o.discussed ? `<span class="badge in_progress">${esc(t('ob_not_disc'))}</span>` : ''}${o.follow_up ? `<span class="small muted">${esc(t('ob_due', { d: fmtD(o.follow_up) }))}</span>` : ''}</span></li>`).join('')}</ul>` : `<p class="muted">${esc(t('ob_nothing'))}</p>`}</div>
  </div>`;
  bindPeriod();
}
function bindPeriod() { const s = $('fP'); if (s) s.onchange = () => { FL.p = s.value; route(); }; }

/* ---------------- form ---------------- */
function blank(slug) { const x = slug && tch(slug); return { id: null, teacher_slug: slug || '', subject: x?.subject || '', class_name: '', observed_on: localDay(), visit_type: 'formal', scores: {}, on_task: [null, null, null], strengths: '', grow: '', next_step: '', follow_up: '', discussed: false }; }
function fromRow(o) { const ot = [0, 1, 2].map(i => (isNum(o.on_task?.[i]) ? o.on_task[i] : null)); return { ...blank(), ...JSON.parse(JSON.stringify(o)), on_task: ot, follow_up: o.follow_up || '', strengths: o.strengths || '', grow: o.grow || '', next_step: o.next_step || '' }; }
function draftOr(slug) {
  if (slug) return blank(slug);
  try { const d = JSON.parse(localStorage.getItem('ob-draft') || 'null'); if (d && !d.id && (d.teacher_slug || Object.keys(d.scores || {}).length)) { setTimeout(() => toast(t('ob_draft')), 300); return { ...blank(), ...d }; } } catch {}
  return blank();
}
const saveDraft = () => { try { if (F && !F.id) localStorage.setItem('ob-draft', JSON.stringify(F)); } catch {} };
function sumHtml() {
  const vs = Object.values(F.scores).filter(v => v > 0), a = mean(vs);
  return `<span class="ob-sum-v"><strong>${f1(a)}</strong><span class="muted">/ 4</span> ${isNum(a) ? chip(a) : ''}<small class="muted">${esc(t('ob_rated', { n: Object.keys(F.scores).length, m: IDS.length }))}</small></span>
    <span class="ob-acts"><a class="btn ghost" href="${F.id ? '#o' + F.id : '#overview'}" id="fCancel">${esc(t('cancel'))}</a><button type="button" class="btn" id="fSave">${esc(t('save'))}</button></span>`;
}
function viewForm() {
  const opts = TEACHERS.slice().sort((a, b) => (a.kind === b.kind ? nameCase(a.full_name).localeCompare(nameCase(b.full_name)) : a.kind === 'teacher' ? -1 : 1))
    .map(x => `<option value="${esc(x.slug)}" ${x.slug === F.teacher_slug ? 'selected' : ''}>${esc(nameCase(x.full_name))}${x.subject ? ' · ' + esc(x.subject) : ''}</option>`).join('');
  $('view').innerHTML = `<form class="card ob-card ob-form" id="oForm" novalidate>
    <h2 class="ob-h2">${esc(t(F.id ? 'ob_edit' : 'ob_new'))}</h2>
    <div class="ob-grid">
      <div><label for="fT">${esc(t('ob_f_teacher'))} *</label><select id="fT" data-f="teacher_slug"><option value="">${esc(t('ob_choose'))}</option>${opts}</select></div>
      <div><label for="fS">${esc(t('ob_f_subject'))}</label><input id="fS" data-f="subject" maxlength="80" value="${esc(F.subject)}"></div>
      <div><label for="fC">${esc(t('ob_f_class'))}</label><input id="fC" data-f="class_name" maxlength="20" list="obCl" value="${esc(F.class_name)}" placeholder="10-A"><datalist id="obCl">${CLASSES.map(c => `<option value="${esc(c)}">`).join('')}</datalist></div>
      <div><label for="fD">${esc(t('ob_f_date'))}</label><input id="fD" type="date" data-f="observed_on" max="${localDay()}" value="${esc(F.observed_on)}"></div>
      <div><label for="fY">${esc(t('ob_f_type'))}</label><select id="fY" data-f="visit_type">${TYPES.map(k => `<option value="${k}" ${F.visit_type === k ? 'selected' : ''}>${esc(t('ob_type_' + k))}</option>`).join('')}</select></div>
    </div>
    <h3 class="ob-h3 mt">${esc(t('ob_f_rate'))}</h3><p class="small muted">${esc(t('ob_f_rate_p'))}</p>
    ${RUBRIC.map(([d, ids]) => `<div class="ob-dom"><h4>${d}. ${esc(t('ob_d_' + d))}</h4>${ids.map(id => `<div class="ob-ind"><div><b><code>${id}</code>${esc(t('ob_i_' + id))}</b><p>${esc(t('ob_l_' + id))}</p></div>
      <div class="ob-sc" role="group" aria-label="${esc(t('ob_i_' + id))}"><button type="button" class="na" data-sc="${id}" data-v="0" title="${esc(t('ob_na_t'))}" aria-pressed="${F.scores[id] === 0}">${esc(t('ob_na'))}</button>${[1, 2, 3, 4].map(v => `<button type="button" data-sc="${id}" data-v="${v}" title="${esc(t('ob_lv' + v))}" aria-pressed="${F.scores[id] === v}">${v}</button>`).join('')}</div></div>`).join('')}</div>`).join('')}
    <div class="ob-legend">${[1, 2, 3, 4].map(v => `<span><i class="ob-c${v}"></i>${v} ${esc(t('ob_lv' + v))}</span>`).join('')}</div>
    <h3 class="ob-h3 mt">${esc(t('ob_f_tot'))}</h3><p class="small muted">${esc(t('ob_f_tot_p'))}</p>
    <div class="ob-tot">${[0, 1, 2].map(k => { const v = F.on_task[k]; return `<div class="${isNum(v) ? '' : 'off'}" id="tw${k}"><label for="fR${k}">${esc(t('ob_snap' + (k + 1)))}</label>
      <output id="to${k}">${isNum(v) ? v + '%' : esc(t('ob_not_rec'))}</output><input type="range" id="fR${k}" min="0" max="100" step="5" value="${isNum(v) ? v : 80}" data-tot="${k}">
      <button type="button" class="ob-link" data-totclear="${k}">${esc(t('ob_clear'))}</button></div>`; }).join('')}</div>
    <h3 class="ob-h3 mt">${esc(t('ob_fb'))}</h3>
    <div class="ob-grid ob-grid-fb">
      <div><label for="fG">${esc(t('ob_f_strengths'))}</label><textarea id="fG" data-f="strengths" rows="4" maxlength="2000">${esc(F.strengths)}</textarea></div>
      <div><label for="fW">${esc(t('ob_f_grow'))}</label><textarea id="fW" data-f="grow" rows="4" maxlength="2000">${esc(F.grow)}</textarea></div>
      <div><label for="fN">${esc(t('ob_f_next'))}</label><textarea id="fN" data-f="next_step" rows="4" maxlength="1000">${esc(F.next_step)}</textarea></div>
      <div><label for="fU">${esc(t('ob_f_follow'))}</label><input id="fU" type="date" data-f="follow_up" value="${esc(F.follow_up)}">
        <label class="ob-check"><input type="checkbox" id="fK" ${F.discussed ? 'checked' : ''}> ${esc(t('ob_f_disc'))}</label></div>
    </div>
    ${F.id ? '' : `<p class="small muted mt">${icon('bell', 13)} ${esc(t('ob_notify_p'))}</p>`}
    <p class="ask-err" id="fErr" hidden></p>
  </form><div class="ob-sum" id="sum">${sumHtml()}</div>`;
  const form = $('oForm');
  form.addEventListener('click', (e) => {
    const b = e.target.closest('[data-sc]');
    if (b) { F.scores[b.dataset.sc] = Number(b.dataset.v); b.parentElement.querySelectorAll('button').forEach(x => x.setAttribute('aria-pressed', String(x === b))); drawSum(); saveDraft(); return; }
    const c = e.target.closest('[data-totclear]');
    if (c) { const k = Number(c.dataset.totclear); F.on_task[k] = null; $('to' + k).textContent = t('ob_not_rec'); $('tw' + k).classList.add('off'); saveDraft(); }
  });
  form.addEventListener('input', (e) => {
    const el = e.target;
    if (el.dataset.tot !== undefined) { const k = Number(el.dataset.tot); F.on_task[k] = Number(el.value); $('to' + k).textContent = el.value + '%'; $('tw' + k).classList.remove('off'); }
    else if (el.dataset.f) F[el.dataset.f] = el.value;
    else if (el.id === 'fK') F.discussed = el.checked;
    saveDraft();
  });
  form.addEventListener('change', (e) => {
    if (e.target.id === 'fK') { F.discussed = e.target.checked; saveDraft(); }
    if (e.target.id === 'fT') { F.teacher_slug = e.target.value; const x = tch(F.teacher_slug); if (x?.subject && !F.subject) { F.subject = x.subject; $('fS').value = x.subject; } saveDraft(); }
  });
  drawSum();
}
function drawSum() {
  $('sum').innerHTML = sumHtml();
  $('fSave').onclick = saveForm;
  $('fCancel').onclick = () => { if (!F.id) try { localStorage.removeItem('ob-draft'); } catch {} F = null; };
}
async function saveForm() {
  const btn = $('fSave');
  if (!F.teacher_slug || !Object.values(F.scores).some(v => v > 0)) { $('fErr').textContent = t('ob_e_need'); $('fErr').hidden = false; $('fErr').scrollIntoView({ block: 'center' }); return; }
  const row = { teacher_slug: F.teacher_slug, subject: F.subject.trim() || null, class_name: F.class_name.trim() || null, observed_on: F.observed_on || localDay(),
    visit_type: F.visit_type, scores: F.scores, on_task: F.on_task.filter(isNum), strengths: F.strengths.trim() || null, grow: F.grow.trim() || null,
    next_step: F.next_step.trim() || null, follow_up: F.follow_up || null, discussed: !!F.discussed };
  btn.disabled = true;
  try {
    let id = F.id;
    if (id) { const { error } = await sb.from('lesson_observations').update(row).eq('id', id); if (error) throw error; }
    else { const { data, error } = await sb.from('lesson_observations').insert(row).select('id').single(); if (error) throw error; id = data.id; }
    try { localStorage.removeItem('ob-draft'); } catch {}
    F = null; toast(t('saved')); await load(); location.hash = 'o' + id;
  } catch (e) { $('fErr').textContent = errText(e); $('fErr').hidden = false; }
  finally { btn.disabled = false; }
}

/* ---------------- teachers ---------------- */
function viewTeachers() {
  $('view').innerHTML = `<div class="ob-filters"><input type="search" id="tQ" class="ob-q" placeholder="${esc(t('ob_search'))}" value="${esc(FL.tq || '')}"></div><div class="ob-cards" id="tList"></div>`;
  const draw = () => {
    const q = norm(FL.tq);
    const list = TEACHERS.filter(x => !q || norm(x.full_name + ' ' + (x.subject || '')).includes(q))
      .map(x => ({ x, L2: byTeacher(x.slug) })).sort((a, b) => (b.L2.length > 0) - (a.L2.length > 0) || (a.x.kind === b.x.kind ? 0 : a.x.kind === 'teacher' ? -1 : 1) || nameCase(a.x.full_name).localeCompare(nameCase(b.x.full_name)));
    $('tList').innerHTML = list.map(({ x, L2 }) => { const last = L2[L2.length - 1];
      return `<a class="card ob-tc" href="#t:${encodeURIComponent(x.slug)}"><b>${esc(nameCase(x.full_name))}</b><small class="muted">${esc(x.subject || x.position || '')} · ${esc(t('ob_n', { n: L2.length }))}</small>
        ${bar(`<small class="muted">${esc(last ? t('ob_last', { d: fmtD(last.observed_on) }) : t('ob_never'))}</small>`, mean(L2.map(avg).filter(isNum)))}</a>`; }).join('') || `<p class="muted">${esc(t('ob_empty_f'))}</p>`;
  };
  $('tQ').oninput = (e) => { FL.tq = e.target.value; draw(); };
  draw();
}

function trendFig(list) {
  return `<div class="ob-fig" id="trend" data-pts="${esc(JSON.stringify(list.map(o => [o.observed_on, avg(o)]).filter(p => isNum(p[1]))))}"><svg aria-label="${esc(t('ob_trend'))}"></svg></div>`;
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
    g += `<polyline fill="none" stroke="var(--teal)" stroke-width="3" stroke-linejoin="round" points="${pts.map((p, i) => x(i) + ',' + y(p[1])).join(' ')}"/>`;
    g += pts.map((p, i) => `<circle cx="${x(i)}" cy="${y(p[1])}" r="5" fill="var(--card)" stroke="var(--teal)" stroke-width="3"><title>${esc(fmtD(p[0]))}: ${p[1].toFixed(1)}</title></circle>`).join('');
    const step = W < 520 ? Math.ceil(pts.length / 3) : Math.ceil(pts.length / 8);
    g += pts.map((p, i) => (i % step === 0 || i === pts.length - 1 ? `<text x="${x(i)}" y="${H - 6}" text-anchor="middle">${esc(p[0].slice(8, 10) + '.' + p[0].slice(5, 7))}</text>` : '')).join('');
    s.innerHTML = g;
  };
  RO = new ResizeObserver(draw); RO.observe(s);
}
function profileBlock(L2) {
  return `<div class="ob-two">
    <div class="card ob-card"><h3 class="ob-h3">${esc(t('ob_trend'))}</h3>${trendFig(L2)}
      <h3 class="ob-h3 mt">${esc(t('ob_by_domain'))}</h3><div class="ob-bars">${RUBRIC.map(([d, ids]) => bar(esc(t('ob_d_' + d)), mean(L2.map(o => domAvg(o, ids)).filter(isNum)))).join('')}</div></div>
    <div class="card ob-card"><h3 class="ob-h3">${esc(t('ob_by_ind'))}</h3><div class="ob-bars">${IDS.map(id => bar(`<b>${id}</b> ${esc(t('ob_i_' + id))}`, indAvg(L2, id))).join('')}</div></div>
  </div>`;
}
function viewTeacher(slug) {
  const x = tch(slug), L2 = byTeacher(slug), a = mean(L2.map(avg).filter(isNum)), last = L2[L2.length - 1];
  $('view').innerHTML = `<div class="card ob-card ob-hd"><div><p class="muted small"><a href="#teachers">${esc(t('ob_tab_teachers'))}</a> · ${esc(x.subject || x.position || '')}</p>
      <h2 class="ob-h2">${esc(nameCase(x.full_name))}</h2><p class="muted">${esc(t('ob_n', { n: L2.length }))}</p>
      <button type="button" class="btn sm" id="tObs">${icon('plus', 15)} ${esc(t('ob_observe_this'))}</button></div>
      <div class="ob-big-w"><div class="ob-big">${f1(a)}</div>${chip(a)}</div></div>
    ${L2.length ? profileBlock(L2) + `<div class="card ob-card"><h3 class="ob-h3">${esc(t('ob_latest'))} · ${esc(fmtD(last.observed_on))}</h3>${fbBlocks(last)}</div>
      <div class="card ob-card"><h3 class="ob-h3">${esc(t('ob_tab_log'))}</h3>${logTable(L2.slice().reverse())}</div>` : ''}`;
  $('tObs').onclick = () => { F = blank(slug); location.hash = 'new'; };
  drawTrend();
}

/* ---------------- log ---------------- */
function logRows() {
  const q = norm(FL.q);
  return OBS.filter(o => (!FL.t || o.teacher_slug === FL.t) && (!FL.o || o.observer_id === FL.o) && (!FL.type || o.visit_type === FL.type)
    && (!q || norm([tName(o.teacher_slug), o.class_name, o.subject, o.strengths, o.grow, o.next_step, nameOf(o.observer_id)].join(' ')).includes(q)));
}
function logTable(list) {
  if (!list.length) return `<p class="muted">${esc(t('ob_empty_f'))}</p>`;
  return `<div class="ob-scroll"><table class="ob-table"><thead><tr><th>${esc(t('ob_f_date'))}</th><th>${esc(t('ob_f_teacher'))}</th><th>${esc(t('ob_f_class'))}</th><th>${esc(t('ob_observer'))}</th><th class="num">${esc(t('ob_avg'))}</th><th class="num">${esc(t('ob_tot'))}</th><th>${esc(t('ob_discussed'))}</th></tr></thead>
    <tbody>${list.map(o => { const ta = totAvg(o); return `<tr><td data-l="${esc(t('ob_f_date'))}"><a href="#o${o.id}">${esc(fmtD(o.observed_on))}</a></td><td data-l="${esc(t('ob_f_teacher'))}">${esc(tName(o.teacher_slug))}</td>
      <td data-l="${esc(t('ob_f_class'))}">${esc([o.class_name, o.subject].filter(Boolean).join(' · '))}<br><small class="muted">${esc(t('ob_type_' + o.visit_type))}</small></td><td data-l="${esc(t('ob_observer'))}">${esc(nameOf(o.observer_id))}</td>
      <td class="num" data-l="${esc(t('ob_avg'))}">${chip(avg(o))}</td><td class="num" data-l="${esc(t('ob_tot'))}">${isNum(ta) ? Math.round(ta) + '%' : '—'}</td>
      <td data-l="${esc(t('ob_discussed'))}">${o.discussed ? esc(t('yes')) : `<span class="ob-red">${esc(t('ob_no'))}</span>`}${o.teacher_reply ? ` ${icon('reply', 14)}` : ''}</td></tr>`; }).join('')}</tbody></table></div>`;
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
  const head = [t('ob_f_date'), t('ob_f_teacher'), t('ob_f_subject'), t('ob_f_class'), t('ob_f_type'), t('ob_observer'), ...IDS, t('ob_avg'), t('ob_tot') + ' %',
    t('ob_f_strengths'), t('ob_f_grow'), t('ob_f_next'), t('ob_f_follow'), t('ob_discussed'), t('ob_reply_t')];
  const rows = logRows().map(o => [o.observed_on, tName(o.teacher_slug), o.subject || '', o.class_name || '', t('ob_type_' + o.visit_type), nameOf(o.observer_id),
    ...IDS.map(i => (o.scores?.[i] > 0 ? o.scores[i] : '')), isNum(avg(o)) ? Number(avg(o).toFixed(2)) : '', isNum(totAvg(o)) ? Math.round(totAvg(o)) : '',
    o.strengths || '', o.grow || '', o.next_step || '', o.follow_up || '', o.discussed ? t('yes') : t('ob_no'), o.teacher_reply || '']);
  downloadXlsx(`observations-${localDay()}.xlsx`, [{ name: t('ob_tab_log').slice(0, 30), rows: [head, ...rows], widths: [11, 28, 14, 8, 18, 22].concat(IDS.map(() => 5)).concat([9, 9, 40, 40, 40, 11, 10, 40]), title: t('ob_title') }]);
}

/* ---------------- one observation ---------------- */
function fbBlocks(o) {
  return `<div class="ob-fb"><div><h4>${esc(t('ob_f_strengths'))}</h4><p>${esc(o.strengths || '—')}</p></div><div><h4>${esc(t('ob_f_grow'))}</h4><p>${esc(o.grow || '—')}</p></div>
    <div><h4>${esc(t('ob_f_next'))}</h4><p>${esc(o.next_step || '—')}</p>${o.follow_up ? `<p class="small muted">${esc(t('ob_due', { d: fmtD(o.follow_up) }))}</p>` : ''}</div></div>`;
}
function fbText(o) {
  const a = avg(o), ta = totAvg(o);
  return [`${t('ob_fb_head')} · ${fmtD(o.observed_on)}`, `${t('ob_f_teacher')}: ${tName(o.teacher_slug)} (${[o.subject, o.class_name].filter(Boolean).join(', ')})`,
    `${t('ob_avg')}: ${f1(a)} (${lvOf(a) ? t('ob_lv' + lvOf(a)) : '—'})`, isNum(ta) ? `${t('ob_tot')}: ${Math.round(ta)}%` : '',
    `${t('ob_f_strengths')}: ${o.strengths || '—'}`, `${t('ob_f_grow')}: ${o.grow || '—'}`, `${t('ob_f_next')}: ${o.next_step || '—'}`,
    o.follow_up ? t('ob_due', { d: fmtD(o.follow_up) }) : ''].filter(Boolean).join('\n');
}
function viewObs(o) {
  const a = avg(o), ta = totAvg(o), me = mine(o), edit = canEdit(o);
  if (me && !o.seen_at) sb.rpc('obs_seen', { p_id: o.id }).then(({ error }) => { if (!error) o.seen_at = new Date().toISOString(); });
  $('view').innerHTML = `<div class="card ob-card ob-hd"><div><p class="muted small"><a href="#${me && !OBSERVER ? 'my' : 'log'}">${esc(t(me && !OBSERVER ? 'ob_tab_my' : 'ob_tab_log'))}</a> · ${esc(fmtD(o.observed_on))} · ${esc(t('ob_type_' + o.visit_type))}</p>
      <h2 class="ob-h2">${OBSERVER ? `<a href="#t:${encodeURIComponent(o.teacher_slug)}">${esc(tName(o.teacher_slug))}</a>` : esc(tName(o.teacher_slug))}</h2>
      <p class="muted">${esc([o.subject, o.class_name].filter(Boolean).join(' · '))} · ${esc(t('ob_observer'))}: ${esc(nameOf(o.observer_id))}</p>
      <div class="ob-acts">${OBSERVER ? `<button type="button" class="btn sm" id="oCopy">${icon('paste', 15)} ${esc(t('ob_copy'))}</button>` : ''}
        ${edit ? `<a class="btn sm ghost" href="#e${o.id}">${icon('edit', 15)} ${esc(t('edit'))}</a>
        <label class="ob-check ob-pill"><input type="checkbox" id="oDisc" ${o.discussed ? 'checked' : ''}> ${esc(t('ob_discussed'))}</label>
        <button type="button" class="btn sm danger" id="oDel">${icon('trash', 15)} ${esc(t('delete'))}</button>` : ''}</div></div>
      <div class="ob-big-w"><div class="ob-big">${f1(a)}</div>${chip(a)}</div></div>
    <div class="card ob-card">${fbBlocks(o)}
      <div class="ob-reply"><h4>${icon('reply', 15)} ${esc(t('ob_reply_t'))}</h4>
        ${o.teacher_reply ? `<p class="ob-pre">${esc(o.teacher_reply)}</p><p class="small muted">${esc(fmtDateTime(o.replied_at))}</p>` : (me ? '' : `<p class="muted">${esc(t('ob_reply_none'))}</p>`)}
        ${me ? `<textarea id="rTx" rows="3" maxlength="2000" placeholder="${esc(t('ob_reply_ph'))}">${esc(o.teacher_reply || '')}</textarea><button type="button" class="btn sm mt-s" id="rGo">${icon('send', 15)} ${esc(t('ob_reply_send'))}</button>` : ''}
      </div></div>
    <div class="ob-two">
      <div class="card ob-card"><h3 class="ob-h3">${esc(t('ob_by_domain'))}</h3><div class="ob-bars">${RUBRIC.map(([d, ids]) => bar(esc(t('ob_d_' + d)), domAvg(o, ids))).join('')}</div>
        <h3 class="ob-h3 mt">${esc(t('ob_tot'))}: ${isNum(ta) ? Math.round(ta) + '%' : '—'}</h3><div class="ob-bars">${(o.on_task || []).map((v, k) => `<div class="ob-bar"><span class="ob-bar-l small muted">${esc(t('ob_snap' + (k + 1)))}</span><span class="ob-bar-t"><i style="width:${v || 0}%"></i></span><b>${isNum(v) ? v + '%' : '—'}</b></div>`).join('')}</div></div>
      <div class="card ob-card"><h3 class="ob-h3">${esc(t('ob_by_ind'))}</h3><table class="ob-itab"><tbody>${IDS.map(id => { const v = o.scores?.[id];
        return `<tr><td><b>${id}</b> ${esc(t('ob_i_' + id))}</td><td class="num">${v > 0 ? `<span class="ob-chip ob-c${v}">${v} · ${esc(t('ob_lv' + v))}</span>` : `<span class="ob-chip ob-c0">${v === 0 ? esc(t('ob_na')) : '—'}</span>`}</td></tr>`; }).join('')}</tbody></table></div>
    </div>`;
  if ($('oCopy')) $('oCopy').onclick = () => { const txt = fbText(o); navigator.clipboard.writeText(txt).then(() => toast(t('ob_copied')), () => toast(txt)); };
  if ($('oDisc')) $('oDisc').onchange = async (e) => { const { error } = await sb.from('lesson_observations').update({ discussed: e.target.checked }).eq('id', o.id); if (error) { toast(errText(error), 'err'); e.target.checked = !e.target.checked; } else { o.discussed = e.target.checked; toast(t('saved')); } };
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

/* ---------------- my lessons (the observed teacher) ---------------- */
function viewMy() {
  const L2 = OBS.filter(mine).sort((a, b) => (a.observed_on < b.observed_on ? -1 : 1));
  if (!L2.length) { $('view').innerHTML = `<div class="card">${emptyState('eye', t('ob_empty_my'))}<p class="small muted ob-center">${esc(t('ob_my_p'))}</p></div>`; return; }
  const a = mean(L2.map(avg).filter(isNum));
  $('view').innerHTML = `<div class="card ob-card ob-hd"><div><p class="muted">${esc(t('ob_my_p'))}</p><p class="muted small">${esc(t('ob_n', { n: L2.length }))}</p></div>
      <div class="ob-big-w"><div class="ob-big">${f1(a)}</div>${chip(a)}</div></div>
    <div class="ob-cards">${L2.slice().reverse().map(o => `<a class="card ob-tc" href="#o${o.id}"><span class="ob-tc-h"><b>${esc(fmtD(o.observed_on))}</b>${!o.seen_at ? `<span class="badge new">${esc(t('ob_new_badge'))}</span>` : ''}</span>
      <small class="muted">${esc([o.subject, o.class_name, t('ob_type_' + o.visit_type)].filter(Boolean).join(' · '))}</small>${chip(avg(o))}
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
