// Question bank for the DTM paper tests (bank.html, sql/110). Labels bank-i18n.js (prefix qb_), styles bank.css (prefix qb-).
// Admins: every subject, the plan of a test and who may see a subject. Teachers: only their subjects. Students: no access.
// Never put real questions into this repository (it is public): they live only in the database.
const $ = (id) => document.getElementById(id);
const LET = 'ABCDEF', NEED = 5, HAS_M = ['ma', 'tar', 'ona'], ST = ['draft', 'fix', 'ok', 'out'];
let ME = null, ADMIN = false, MINE = [], PLAN = [], ROWS = [], PEOPLE = [], PASS = null;   // PASS = reading texts of the subject (null: sql/127 not run yet)
let F = { subject: '', level: 'm', lang: '', status: 'draft', topic: 0, q: '' }, SEQ = 0, NOKEY = null, CHECK = null;   // NOKEY: questions without an answer key (null = sql/139 not run)
// National certificate (sql/171): level 'c' places, kinds abcd | match (A–F) | write (key_text {a, b}) | essay. QB_NC = false while 171 has not run.
let QB_NC = false;
const kindOf = (q) => q.kind || 'abcd', hasKey = (q) => kindOf(q) === 'essay' || (kindOf(q) === 'write' ? !!q.key_text : q.answer != null);
const defKind = (pos, sj) => pos <= 32 ? 'abcd' : pos <= 35 ? 'match' : pos === 45 && ['ona', 'rus', 'uzb'].includes(sj) ? 'essay' : 'write';
const rpc = async (name, args) => { const { data, error } = await sb.rpc(name, args); if (error) throw error; return data ?? []; };   // ?? and not ||: a count of 0 must stay 0
const text = (s) => QM.html(s, { br: 1 });   // escapes, keeps line breaks, draws $formulas$
const sName = (s) => t('qb_s_' + s), lName = (l) => t('qb_l_' + l);
function errText(e) {
  const m = String(e?.message || e || ''), map = [['no such booklet', 'qb_fx_e_book'], ['booklet of another test', 'qb_fx_e_book'], ['no such question', 'qb_fx_e_book'], ['option not found', 'qb_fx_e_opt'], ['choose the right option', 'qb_e_opts'], ['no rights', 'qb_e_rights'], ['not allowed', 'qb_e_rights'], ['same model', 'qb_ai_e_same'], ['bad model name', 'qb_e_fields'], ['bad name', 'qb_ai_e_name'], ['only an admin', 'qb_e_rights'], ['permission denied', 'qb_e_rights'], ['4 options', 'qb_e_opts'], ['right option', 'qb_e_opts'], ['no answer key', 'qb_e_nokey'], ['already has a key', 'qb_e_haskey'], ['1 or 2 models', 'qb_sv_e2'], ['bad model name', 'qb_e_fields'], ['needs_key', 'qb_e_nokey'], ['are the same', 'qb_e_same'],
    ['all options', 'qb_e_opts'], ['part a', 'qb_k_e_key'], ['points must', 'qb_k_e_pts'], ['national certificate', 'qb_e_fields'], ['unknown kind', 'qb_e_fields'], ['already in the bank', 'qb_e_dup'], ['picture is too big', 'qb_e_pic'], ['text belongs', 'qb_e_px'], ['text has questions', 'qb_e_pxhas'], ['what to fix', 'qb_e_note'], ['has questions', 'qb_e_has'], ['duplicate key', 'qb_e_pos'], ['choose a topic', 'qb_e_fields'], ['wrong language', 'qb_e_fields'], ['bank is not ready', 'qb_x_e_bank'], ['another test', 'qb_r_b_other'], ['does not match', 'qb_r_b_other'], ['unknown sheet', 'qb_r_b_other'], ['check constraint', 'qb_e_fields'], ['null value', 'qb_e_fields'], ['does not exist', 'qb_e_setup'], ['Could not find the function', 'qb_e_setup']];
  const hit = map.find(([k]) => m.includes(k)); return hit ? t(hit[1]) : niceError(e);
}
function dlg(html, save) {
  const d = document.createElement('dialog'); d.className = 'qb-dlg';
  d.innerHTML = `<form method="dialog" novalidate>${html}<p class="ask-err" hidden></p><div class="dlg-actions"><button type="button" class="btn ghost" data-close>${esc(t('cancel'))}</button><button class="btn" data-ok>${esc(t('save'))}</button></div></form>`;
  document.body.appendChild(d); d.addEventListener('close', () => d.remove());
  d.addEventListener('click', (e) => { if (e.target.closest('[data-close]')) d.close(); });
  d.querySelector('form').onsubmit = async (e) => {
    e.preventDefault(); const b = d.querySelector('[data-ok]'), er = d.querySelector('.ask-err'); b.disabled = true; er.hidden = true;
    try { await save(d.querySelector('form').elements, d); d.close(); toast(t('saved')); await refresh(); } catch (x) { er.textContent = typeof x === 'string' ? x : errText(x); er.hidden = false; b.disabled = false; }
  };
  d.showModal(); hydrateIcons(d); return d;
}
const fail = (e) => { $('view').innerHTML = `<div class="card">${emptyState('quiz', errText(e))}</div>`; hydrateIcons($('view')); };
const keep = () => { try { sessionStorage.setItem('kq-qb-f', JSON.stringify({ ...F, q: '' })); } catch {} };

(async () => {
  ME = await getMe();
  if (!ME) return location.replace('index.html?next=' + encodeURIComponent(location.pathname));
  if (!isStaff(ME.profile) || !requireFeature('bank')) return location.replace('dashboard.html');
  fillUser(ME.profile, ME.user); $('nav').innerHTML = navHtml('qb_title', ME.profile); ADMIN = ME.profile.role === 'admin'; $('sub').textContent = t('qb_sub');
  try { MINE = await rpc('qb_access'); } catch (e) { return fail(e); }
  if (!MINE.length) return fail(t('qb_e_access'));
  try { await rpc('qb_kinds', { p_ids: [] }); QB_NC = true; } catch { QB_NC = false; }   // sql/171 run?
  try { Object.assign(F, JSON.parse(sessionStorage.getItem('kq-qb-f') || '{}')); } catch {}
  if (!subjects().includes(F.subject)) F = { ...F, subject: subjects()[0], topic: 0 };
  window.addEventListener('hashchange', route); route();
})();
const subjects = () => ['ma', 'fiz', 'kim', 'bio', 'en', 'tar', 'geo', 'ona', 'uzb', 'rus', 'huq'].filter(s => MINE.some(m => m.subject === s));
const langs = (s) => s === 'en' ? ['en'] : ['kaa', 'uz', 'ru'].filter(l => MINE.some(m => m.subject === s && (!m.lang || m.lang === l)));
async function route() {
  if (ADMIN && location.hash === '#guests') return location.replace('guests.html');   // moved to its own page (23 Dec 2026)
  const tab = location.hash === '#topics' ? 'topics' : location.hash === '#check' ? 'check' : location.hash === '#ai' ? 'ai' : ADMIN && location.hash === '#people' ? 'people' : ADMIN && /^#tests(\/\d+(\/scan)?)?$/.test(location.hash) ? 'tests' : 'questions';
  if (tab !== 'check') SP = null;
  VB++;   // a slow answer for the tab that was open before is not drawn over this one
  $('tabs').hidden = false; $('tabs').innerHTML = (ADMIN ? ['questions', 'topics', 'check', 'tests', 'ai', 'people'] : ['questions', 'topics', 'check', 'ai']).map(k => `<a href="#${k}" class="${k === tab ? 'on' : ''}"${k === tab ? ' aria-current="page"' : ''}>${esc(t('qb_tab_' + k))}</a>`).join('');
  $('acts').innerHTML = '';
  try { await (tab === 'topics' ? viewTopics() : tab === 'check' ? viewSpot() : tab === 'ai' ? viewAi() : tab === 'people' ? viewPeople() : tab === 'tests' ? viewTests() : viewBank()); } catch (e) { fail(e); }
}
const refresh = () => route();

/* ================= QUESTIONS ================= */
const plan = () => PLAN.filter(p => !F.lang || !p.plan_lang || p.plan_lang === F.lang);
// one row for a place: its numbers in the chosen language (or in all of them)
function places() {
  const by = new Map();
  plan().forEach(p => { const o = by.get(p.topic_id) || { ...p, draft: 0, fix: 0, ok: 0, out: 0 }; if (!F.lang || !p.lang || p.lang === F.lang) { o.draft += p.draft; o.fix += p.fix; o.ok += p.ok; o.out += p.gone; } by.set(p.topic_id, o); });
  return [...by.values()];
}
let VB = 0;
async function viewBank() {
  const my = ++VB;
  if (F.level === 'c' && !QB_NC) F.level = 'm';
  if (F.level !== 'c' && !HAS_M.includes(F.subject)) F.level = 'b';
  if (F.lang && !langs(F.subject).includes(F.lang)) F.lang = '';
  const pl = await rpc('qb_overview', { p_subject: F.subject, p_level: F.level }); if (my !== VB) return; PLAN = pl;
  try { PASS = await rpc('qb_passages_list', { p_subject: F.subject }); } catch { PASS = null; }
  try { NOKEY = await rpc('qb_nokey_count', { p_subject: F.subject, p_level: F.level, p_lang: F.lang || null }); } catch { NOKEY = null; }
  if (F.status === 'nokey' && NOKEY === null) F.status = 'draft';
  try { CHECK = await rpc('qb_check_count', { p_subject: F.subject, p_level: F.level, p_lang: F.lang || null }); } catch { CHECK = null; }   // null = sql/157 not run
  if (my !== VB) return;
  if (F.status === 'check' && CHECK === null) F.status = 'draft';
  const P = places(); if (!P.some(p => p.topic_id === F.topic)) F.topic = 0;
  keep();
  const sum = (k) => P.filter(p => !F.topic || p.topic_id === F.topic).reduce((s, p) => s + p[k], 0), ready = P.filter(p => p.ok >= NEED).length;
  const chip = (on, attr, label) => `<button type="button" class="chip${on ? ' on' : ''}" ${attr} aria-pressed="${on}">${label}</button>`;
  $('acts').innerHTML = '';
  if (P.length) { $('acts').innerHTML = `<button type="button" class="btn" id="qbNew">${icon('plus', 16)} ${esc(t('qb_new'))}</button>`; $('qbNew').onclick = () => editQ(null); }
  $('view').innerHTML = `<div class="qb-bar">
      ${subjects().length > 1 ? `<label><span>${esc(t('qb_subject'))}</span><select id="qbS">${subjects().map(s => `<option value="${s}"${s === F.subject ? ' selected' : ''}>${esc(sName(s))}</option>`).join('')}</select></label>` : `<b class="qb-one">${icon('book', 17)} ${esc(sName(F.subject))}</b>`}
      ${QB_NC ? `<div class="qb-chips qb-ex" role="group" aria-label="${esc(t('qb_exam'))}">${chip(F.level !== 'c', 'data-ex="dtm"', esc(t('qb_ex_dtm')))}${chip(F.level === 'c', 'data-ex="c"', esc(t('qb_ex_c')))}</div>` : ''}
      ${F.level !== 'c' && HAS_M.includes(F.subject) ? `<div class="qb-chips" role="group" aria-label="${esc(t('qb_level'))}">${['m', 'b'].map(l => chip(F.level === l, `data-lv="${l}"`, esc(t('qb_lv_' + l)))).join('')}</div>` : ''}
      ${langs(F.subject).length > 1 ? `<label><span>${esc(t('qb_lang'))}</span><select id="qbL"><option value="">${esc(t('qb_l_all'))}</option>${langs(F.subject).map(l => `<option value="${l}"${l === F.lang ? ' selected' : ''}>${esc(lName(l))}</option>`).join('')}</select></label>` : ''}
    </div>
    ${!P.length ? `<div class="card">${emptyState('quiz', t('qb_plan_none'))}<p class="qb-center muted">${esc(t('qb_plan_none_p'))}</p>${ADMIN ? `<p class="qb-center"><button type="button" class="btn" data-tnew>${icon('plus', 16)} ${esc(t('qb_t_new'))}</button></p>` : ''}</div>` : `
    <div class="qb-two">
      <details class="card qb-plan"${matchMedia('(min-width: 861px)').matches ? ' open' : ''}><summary><b>${esc(t('qb_plan'))}</b><span class="qb-ready">${esc(t('qb_ready', { a: ready, b: P.length }))}</span>${F.topic ? `<span class="qb-cur">${esc(P.find(p => p.topic_id === F.topic).name)}</span>` : ''}</summary><p class="muted small">${esc(t('qb_plan_p', { n: NEED }))}</p>${F.level === 'c' ? `<p class="qb-note small">${esc(t('qb_c_plan_p'))}</p>` : ''}
        <button type="button" class="qb-pl${F.topic ? '' : ' on'}" data-t="0" aria-pressed="${!F.topic}"><b></b><span>${esc(t('qb_all_topics'))}</span></button>
        ${P.map(p => `<div class="qb-plw"><button type="button" class="qb-pl${F.topic === p.topic_id ? ' on' : ''}${p.ok >= NEED ? ' full' : ''}" data-t="${p.topic_id}" aria-pressed="${F.topic === p.topic_id}"><b>${p.pos}</b>
          <span>${esc(p.name)}${p.plan_lang && !F.lang ? ` <small class="muted">· ${esc(lName(p.plan_lang))}</small>` : ''}<i class="qb-dots" aria-hidden="true">${Array.from({ length: NEED }, (_, i) => `<i class="${i < p.ok ? 'ok' : i < p.ok + p.draft + p.fix ? 'half' : ''}"></i>`).join('')}</i>
          <small class="muted">${esc(t('qb_ok_n', { n: p.ok }))}${p.draft + p.fix ? ' · ' + esc(t('qb_wait_n', { n: p.draft + p.fix })) : ''}</small></span></button>
          ${ADMIN ? `<button type="button" class="qb-pe" data-tedit="${p.topic_id}" aria-label="${esc(t('qb_t_edit'))}: ${esc(p.name)}">${icon('edit', 15)}</button>` : ''}</div>`).join('')}
        ${ADMIN ? `<button type="button" class="btn sm ghost" data-tnew>${icon('plus', 15)} ${esc(t('qb_t_new'))}</button>` : ''}</details>
      <div><div class="qb-tools"><div class="qb-chips" role="group">${ST.map(s => chip(F.status === s, `data-st="${s}"`, `${esc(t('qb_' + s))} <b>${sum(s)}</b>`)).join('')}${NOKEY || F.status === 'nokey' ? chip(F.status === 'nokey', 'data-st="nokey"', `${icon('alert', 14)} ${esc(t('qb_nokey_chip'))} <b>${NOKEY || 0}</b>`) : ''}${CHECK || F.status === 'check' ? chip(F.status === 'check', 'data-st="check"', `${icon('eye', 14)} ${esc(t('qb_ck_chip'))} <b>${CHECK || 0}</b>`) : ''}${chip(!F.status, 'data-st=""', esc(t('qb_all')))}</div>
         ${PASS ? `<button type="button" class="btn sm ghost" id="qbPx">${icon('book', 15)} ${esc(t('qb_px_btn'))} <b>${PASS.length}</b></button>` : ''}<input type="search" id="qbQ" value="${esc(F.q)}" placeholder="${esc(t('qb_search'))}" aria-label="${esc(t('qb_search'))}"></div><div id="qbList"><div class="card skel" style="height:180px"></div></div></div>
    </div>`}`;
  const v = $('view'), set = (o) => { Object.assign(F, o); viewBank().catch(fail); };
  if ($('qbS')) $('qbS').onchange = (e) => set({ subject: e.target.value, topic: 0, level: F.level === 'c' ? 'c' : 'm', lang: '', q: '' });
  v.querySelectorAll('[data-ex]').forEach(b => { b.onclick = () => set({ level: b.dataset.ex === 'c' ? 'c' : 'm', topic: 0, status: 'draft' }); });
  if ($('qbL')) $('qbL').onchange = (e) => set({ lang: e.target.value });
  v.querySelectorAll('[data-lv]').forEach(b => { b.onclick = () => set({ level: b.dataset.lv, topic: 0 }); });
  v.querySelectorAll('[data-st]').forEach(b => { b.onclick = () => set({ status: b.dataset.st }); });
  v.querySelectorAll('[data-t]').forEach(b => { b.onclick = () => set({ topic: +b.dataset.t }); });
  v.querySelectorAll('[data-tnew]').forEach(b => { b.onclick = () => editT(null); });
  v.querySelectorAll('[data-tedit]').forEach(b => { b.onclick = () => editT(P.find(p => p.topic_id === +b.dataset.tedit)); });
  if ($('qbPx')) $('qbPx').onclick = () => pxList();
  let tm; if ($('qbQ')) $('qbQ').oninput = (e) => { F.q = e.target.value; clearTimeout(tm); tm = setTimeout(() => list(0).catch(fail), 350); };
  hydrateIcons(v); if (P.length) await list(0);
}
async function list(from) {
  const my = ++SEQ, base = { p_subject: F.subject, p_level: F.level, p_lang: F.lang || null, p_topic: F.topic || null, p_search: F.q || null, p_from: from },
    r = F.status === 'check' ? await rpc('qb_check_list', base) : await rpc('qb_list', { ...base, p_status: F.status || null });
  if (my !== SEQ || !$('qbList')) return;
  ROWS = from ? ROWS.concat(r) : r; const total = ROWS[0]?.total || 0;
  $('qbList').innerHTML = (ROWS.some(q => q.source === 'ai' && q.status === 'draft') ? `<p class="qb-note">${icon('alert', 16)} ${esc(t('qb_ai_note'))}</p>` : '') + (ROWS.map(card).join('') || `<div class="card">${emptyState('quiz', t('qb_none'))}</div>`) +
    (ROWS.length < total ? `<p class="qb-center"><button type="button" class="btn ghost" id="qbMore">${esc(t('qb_more'))} (${total - ROWS.length})</button></p>` : '');
  const L = $('qbList'), one = (b, k) => ROWS.find(q => q.id === +b.dataset[k]);
  // the whole list was drawn again, so the first pages need their boxes again too (qb_ai_suggest takes 60 numbers at a time, qb_twins 200)
  if (F.status === 'nokey') { L.insertAdjacentHTML('afterbegin', '<div id="qbSolve"></div>'); solveBox().catch(() => {}); }
  const nk = ROWS.filter(q => kindOf(q) === 'abcd' && q.answer == null && q.status !== 'out');
  for (let i = 0; i < nk.length; i += 60) suggest(nk.slice(i, i + 60)).catch(() => {});
  for (let i = 0; i < ROWS.length; i += 200) twins(ROWS.slice(i, i + 200)).catch(() => {});
  L.querySelectorAll('[data-set]').forEach(b => { b.onclick = async () => {
    b.disabled = true; try { await rpc('qb_set', { p_ids: [+b.dataset.id], p_status: b.dataset.set }); toast(t('saved')); await refresh(); } catch (e) { toast(errText(e), 'err'); b.disabled = false; } }; });
  L.querySelectorAll('[data-fix]').forEach(b => { b.onclick = () => { const q = one(b, 'fix');
    dlg(`<h2>${esc(t('qb_fix_t'))}</h2><p class="muted small">${text(q.prompt)}</p><textarea name="note" rows="3" maxlength="500" aria-label="${esc(t('qb_fix_t'))}" placeholder="${esc(t('qb_fix_ph'))}">${esc(q.note || '')}</textarea>`,
      (f) => rpc('qb_set', { p_ids: [q.id], p_status: 'fix', p_note: f.note.value })); }; });
  L.querySelectorAll('[data-edit]').forEach(b => { b.onclick = () => editQ(one(b, 'edit')); });
  L.querySelectorAll('[data-ckd]').forEach(b => { b.onclick = async () => {
    b.disabled = true; try { await rpc('qb_check_done', { p_id: +b.dataset.ckd }); toast(t('saved')); await refresh(); } catch (e) { toast(errText(e), 'err'); b.disabled = false; } }; });
  if ($('qbMore')) $('qbMore').onclick = (e) => { e.target.disabled = true; list(ROWS.length).catch(x => toast(errText(x), 'err')); };
  hydrateIcons(L);
}
// ===== the same question in the other language (sql/168: qb_questions.twin_id) =====
async function twins(qs) {
  if (!qs.length) return;
  let r; try { r = await rpc('qb_twins', { p_ids: qs.map(q => q.id).slice(0, 200) }); } catch { return; }   // 168 not run: no buttons
  (r || []).forEach(x => {
    const box = document.querySelector(`[data-tw="${x.id}"]`); if (!box) return;
    box.innerHTML = `<button type="button" class="btn sm ghost qb-tw" data-twin="${x.twin}" title="${esc(t('qb_tw_t'))}">${icon('globe', 14)} ${esc(t('qb_tw_btn', { l: lName(x.lang), n: x.twin }))}</button>`;
    box.querySelector('button').onclick = () => {
      if (typeof ACH !== 'undefined' && ACH.showQ) return ACH.showQ(x.twin);
      Object.assign(F, { q: String(x.twin), lang: '', status: '' }); viewBank().catch(fail);
    };
    hydrateIcons(box);
  });
}
// ===== the local AI's proposals for questions without a key (sql/143) =====
async function suggest(qs) {
  if (!qs.length) return;
  let r; try { r = await rpc('qb_ai_suggest', { p_ids: qs.map(q => q.id) }); } catch { return; }   // 143 not run: nothing to show
  (r || []).forEach(x => {
    const box = document.querySelector(`[data-sg="${x.id}"]`); if (!box) return;
    const ms = (x.models || []).filter(m => m.a !== null && m.a !== undefined), none = (x.models || []).filter(m => m.a === null || m.a === undefined);
    const letters = [...new Set(ms.map(m => m.a))], agree = ms.length >= 2 && letters.length === 1;
    const use = (a, strong) => `<button type="button" class="btn sm${strong ? '' : ' ghost'}" data-usekey="${x.id}" data-a="${a}">${icon('check', 14)} ${esc(t('qb_sg_use', { l: LET[a] }))}</button>`;
    let head, cls;
    if (agree) { head = t('qb_sg_agree', { n: ms.length, l: LET[letters[0]] }); cls = 'ok'; }
    else if (ms.length >= 2) { head = t('qb_sg_differ'); cls = 'bad'; }
    else if (ms.length === 1) { head = t('qb_sg_one', { l: LET[ms[0].a] }); cls = 'mid'; }
    else if (x.waiting) { head = t('qb_sg_wait'); cls = 'wait'; }
    else if (none.length) { head = t('qb_sg_none'); cls = 'bad'; }
    else if (!x.can) { head = t('qb_sg_cannot'); cls = 'off'; }
    else { head = t('qb_sg_off'); cls = 'off'; }
    box.className = 'qb-sg ' + cls;
    box.innerHTML = `<p class="qb-sg-h">${icon(cls === 'ok' ? 'check' : cls === 'wait' ? 'clock' : 'alert', 15)} <b>${esc(head)}</b>${x.waiting && ms.length ? ` <small class="muted">${esc(t('qb_sg_more'))}</small>` : ''}</p>
      ${(x.models || []).map(m => `<details class="qb-sg-m"><summary><code>${esc(m.model)}</code> → <b>${m.a === null || m.a === undefined ? esc(t('qb_sg_noans')) : LET[m.a]}</b></summary><pre>${esc(m.reply || '')}</pre></details>`).join('')}
      ${letters.length ? `<div class="qb-sg-a">${letters.map(a => use(a, agree)).join('')}<small class="muted">${esc(t('qb_sg_then'))}</small></div>` : ''}`;
    box.querySelectorAll('[data-usekey]').forEach(b => { b.onclick = async () => {
      b.disabled = true;
      try { await rpc('qb_key_from_ai', { p_id: +b.dataset.usekey, p_answer: +b.dataset.a }); toast(t('saved')); await refresh(); }
      catch (e) { toast(errText(e), 'err'); b.disabled = false; } }; });
    hydrateIcons(box);
  });
}
async function solveBox() {
  const el = $('qbSolve'); if (!el) return;
  let x; try { x = await rpc('qb_ai_solve_info', { p_subject: F.subject }); } catch { el.remove(); return; }
  if (!x) { el.remove(); return; }
  const ms = x.models || [], on = ms.length > 0, used = [...new Set([...(x.used || []), ...ms])];
  el.className = 'card qb-sv';
  el.innerHTML = `<p class="qb-sv-h">${icon('tool', 16)} <b>${esc(t(on ? 'qb_sv_on' : 'qb_sv_offh', { m: ms.join(' + ') }))}</b></p>
    <p class="qb-sv-n"><span>${esc(t('qb_sv_nokey', { n: x.nokey }))}</span><span>${esc(t('qb_sv_ans', { n: x.answered }))}</span><span>${esc(t('qb_sv_wait', { n: x.waiting }))}</span>${x.cannot ? `<span>${esc(t('qb_sv_cannot', { n: x.cannot }))}</span>` : ''}</p>
    ${ADMIN ? `<details class="qb-sv-set"><summary>${esc(t('qb_sv_set'))}</summary><form class="qb-sv-f"><p class="muted small">${esc(t('qb_sv_p'))}</p>
      <datalist id="qbSvL">${used.map(m => `<option value="${esc(m)}">`).join('')}</datalist>
      <label>${esc(t('qb_sv_m1'))}<input name="m1" list="qbSvL" maxlength="80" value="${esc(ms[0] || '')}" placeholder="qwen3.5:9b"></label>
      <label>${esc(t('qb_sv_m2'))}<input name="m2" list="qbSvL" maxlength="80" value="${esc(ms[1] || '')}"></label>
      <label>${esc(t('qb_sv_tok'))}<input name="tok" type="number" min="1000" max="32000" step="1000" value="${x.tokens || 12000}"></label>
      <div class="qb-sv-b"><button class="btn sm">${esc(t('save'))}</button>${on ? `<button type="button" class="btn sm ghost" data-svoff>${esc(t('qb_sv_stop'))}</button>` : ''}</div></form></details>` : ''}`;
  const f = el.querySelector('form');
  if (f) {
    const send = async (models) => {
      try { const r = await rpc('qb_ai_solve_set', { p_models: models, p_tokens: +f.tok.value || 12000, p_backlog: true });
        toast(models.length ? t('qb_sv_saved', { n: r?.queued || 0 }) : t('saved')); await solveBox(); }
      catch (e) { toast(errText(e), 'err'); } };
    f.onsubmit = (e) => { e.preventDefault(); send([f.m1.value.trim(), f.m2.value.trim()].filter(Boolean)); };
    const off = el.querySelector('[data-svoff]'); if (off) off.onclick = () => send([]);
  }
  hydrateIcons(el);
}
function card(q) {
  const b = (s, cls, ic, key) => `<button type="button" class="btn sm ${cls}" data-set="${s}" data-id="${q.id}">${ic ? icon(ic, 14) + ' ' : ''}${esc(t(key))}</button>`;
  return `<article class="card qb-q ${q.status}"><p class="qb-meta"><b class="qb-id">№ ${q.id}</b><span class="qb-tag">${q.pos}. ${esc(q.topic)}</span><span class="muted small">${esc(lName(q.lang))} · ${esc(q.source === 'ai' ? t('qb_src_ai') : t('qb_src_by', { who: q.author || '—' }))}</span><span class="badge qb-st ${q.status}">${esc(t('qb_' + q.status))}</span>${!hasKey(q) ? `<span class="badge qb-nk">${esc(t('qb_nokey'))}</span>` : ''}${kindOf(q) !== 'abcd' ? `<span class="badge qb-kd">${esc(t('qb_k_' + kindOf(q)))}</span>` : ''}${q.points != null ? `<span class="badge qb-pts">${esc(t('qb_k_pts', { n: String(q.points).replace('.', ',') }))}</span>` : ''}<span class="qb-twb" data-tw="${q.id}"></span></p>
    ${q.passage_id ? `<details class="qb-px"><summary>${icon('book', 14)} ${esc(q.passage || '')}</summary><div>${text(q.passage_body)}</div></details>` : ''}
    <p class="qb-p">${text(q.prompt)}</p>${q.image ? `<img class="qb-img" src="${esc(q.image)}" alt="">` : ''}
    ${kindOf(q) === 'write' ? `<p class="qb-wk">${icon(q.key_text ? 'check' : 'alert', 15)} <b>${esc(t('qb_k_key'))}:</b> ${q.key_text ? `<span>a) ${QM.html(q.key_text.a)}</span>${q.key_text.b ? `<span>b) ${QM.html(q.key_text.b)}</span>` : ''}` : esc(t('qb_nokey'))}</p>` : ''}
    ${kindOf(q) === 'essay' ? `<p class="qb-wk">${icon('edit', 15)} ${esc(t('qb_k_essay_p'))}</p>` : ''}
    <ol class="qb-o${q.options.length > 4 ? ' six' : ''}"${q.options.length ? '' : ' hidden'}>${q.options.map((o, i) => `<li class="${i === q.answer ? 'ok' : ''}"><b>${LET[i]}</b><span>${QM.html(o)}</span>${i === q.answer ? `${icon('check', 15)}<span class="qb-sr">(${esc(t('qb_f_right'))})</span>` : ''}</li>`).join('')}</ol>
    ${q.solution ? `<p class="qb-sol"><b>${esc(t('qb_solution'))}:</b> ${text(q.solution)}</p>` : ''}
    ${kindOf(q) === 'abcd' && q.answer == null && q.status !== 'out' ? `<p class="qb-nkn">${icon('alert', 15)} ${esc(t('qb_nokey_p'))}</p><div class="qb-sg" data-sg="${q.id}"></div>` : ''}
    ${q.check_why ? `<div class="qb-ckw">${icon('eye', 15)}<p><b>${esc(t('qb_ck_why'))}</b> ${esc(q.check_why)}</p><button type="button" class="btn sm" data-ckd="${q.id}">${icon('check', 14)} ${esc(t('qb_ck_done'))}</button></div>` : ''}
    ${q.note ? `<p class="qb-fixn">${icon('alert', 15)} ${text(q.note)}</p>` : ''}
    <div class="qb-a">${q.status !== 'ok' && hasKey(q) ? b('ok', '', 'check', 'qb_approve') : ''}${q.status === 'draft' || q.status === 'ok' ? `<button type="button" class="btn sm ghost" data-fix="${q.id}">${esc(t('qb_tofix'))}</button>` : ''}
      <button type="button" class="btn sm ghost" data-edit="${q.id}">${icon('edit', 14)} ${esc(t('qb_edit'))}</button>${q.status === 'out' ? b('draft', 'ghost', '', 'qb_back') : b('out', 'danger', '', 'qb_reject')}
      ${q.checker ? `<small class="muted">${esc(t('qb_checked', { who: q.checker, d: fmtDate(q.checked_at) }))}</small>` : ''}</div></article>`;
}
function editQ(q) {
  if (F.level === 'c') return editC(q);
  let pic = null;   // null = leave the picture as it is
  const P = places(), ls = langs(F.subject), cur = q?.topic_id || F.topic || P[0].topic_id, lg = q?.lang || F.lang || (ls.includes('uz') ? 'uz' : ls[0]);
  const d = dlg(`<h2>${esc(t(q ? 'qb_edit' : 'qb_new'))}${q ? ` · № ${q.id}` : ''}</h2><div class="qb-f2"><label>${esc(t('qb_f_topic'))}<select name="topic">${P.map(p => `<option value="${p.topic_id}"${p.topic_id === cur ? ' selected' : ''}>${p.pos}. ${esc(p.name)}</option>`).join('')}</select></label>
      <label>${esc(t('qb_lang'))}<select name="lang">${ls.map(l => `<option value="${l}"${l === lg ? ' selected' : ''}>${esc(lName(l))}</option>`).join('')}</select></label></div>
    ${PASS ? `<label>${esc(t('qb_f_px'))}<select name="px"><option value="0">${esc(t('qb_px_none'))}</option>${PASS.map(p => `<option value="${p.id}" data-l="${p.lang}"${q?.passage_id === p.id ? ' selected' : ''}>${esc(p.title)} · ${esc(lName(p.lang))}</option>`).join('')}</select></label>` : ''}
    <label>${esc(t('qb_f_prompt'))}<textarea name="prompt" rows="4" maxlength="2000">${esc(q?.prompt || '')}</textarea></label>
    ${PASS ? `<div class="qb-pic"><label class="btn sm ghost">${icon('plus', 14)} ${esc(t('qb_f_pic'))}<input type="file" name="pic" accept="image/png,image/jpeg,image/webp" hidden></label><button type="button" class="btn sm ghost" data-picrm hidden>${esc(t('qb_f_pic_rm'))}</button><small class="muted">${esc(t('qb_f_pic_p'))}</small><img id="qbPic" alt="" hidden></div>` : ''}
    <fieldset><legend>${esc(t('qb_f_options'))}</legend>${[0, 1, 2, 3].map(i => `<div class="qb-fo"><input type="radio" name="answer" value="${i}" aria-label="${esc(t('qb_f_right'))}: ${LET[i]}"${q && q.answer === i ? ' checked' : ''}><b>${LET[i]}</b><input name="o${i}" maxlength="300" aria-label="${LET[i]}" value="${esc(q?.options[i] ?? '')}"></div>`).join('')}
      <label class="qb-nkc"><input type="checkbox" name="nokey"${q && q.answer == null ? ' checked' : ''}> ${esc(t('qb_f_nokey'))}</label><small class="muted">${esc(t('qb_f_nokey_p'))}</small></fieldset>
    <label>${esc(t('qb_f_solution'))}<textarea name="sol" rows="2" maxlength="2000">${esc(q?.solution || '')}</textarea></label><p class="muted small">${esc(t('qb_f_math'))} <code>$\\frac{1}{2}$</code> <code>$\\sqrt{x}$</code> <code>$x^2$</code> <code>$a_1$</code></p><div class="qb-prev" id="qbPrev" hidden></div>${q ? `<p class="muted small">${esc(t('qb_f_recheck'))}</p>` : ''}`,
  async (f) => {
    const opts = [0, 1, 2, 3].map(i => f['o' + i].value.trim());
    if (f.prompt.value.trim().length < 3) throw t('qb_e_fields');
    const nk = f.nokey.checked;
    if (opts.some(o => !o) || (!nk && !f.answer.value)) throw t('qb_e_opts');
    await rpc('qb_save', { p_id: q ? q.id : null, p_topic: +f.topic.value, p_lang: f.lang.value, p_prompt: f.prompt.value, p_options: opts, p_answer: nk ? null : +f.answer.value, p_solution: f.sol.value,
      ...(PASS ? { p_image: pic, p_passage: +f.px.value } : {}) });
    F.status = nk && NOKEY !== null ? 'nokey' : 'draft';
  });
  // preview: only when a formula is written
  const f = d.querySelector('form').elements, pv = d.querySelector('#qbPrev'), show = () => {
    const all = [f.prompt.value, ...[0, 1, 2, 3].map(i => f['o' + i].value), f.sol.value]; pv.hidden = !all.some(QM.has);
    if (!pv.hidden) pv.innerHTML = `<p>${text(all[0])}</p><ol>${all.slice(1, 5).map((o, i) => `<li><b>${LET[i]})</b> ${QM.html(o)}</li>`).join('')}</ol>${all[5].trim() ? `<p class="muted">${text(all[5])}</p>` : ''}`; };
  d.querySelector('form').addEventListener('input', show); show();
  f.nokey.onchange = () => { if (f.nokey.checked) [...d.querySelectorAll('input[name=answer]')].forEach(r => { r.checked = false; }); };
  d.querySelectorAll('input[name=answer]').forEach(r => { r.addEventListener('change', () => { f.nokey.checked = false; }); });
  if (PASS) {   // picture: '' = none; it is made small in the browser before it is sent
    const im = d.querySelector('#qbPic'), rm = d.querySelector('[data-picrm]'), view = (v) => { im.hidden = rm.hidden = !v; if (v) im.src = v; }, set = (v) => { pic = v; view(v); };
    view(q?.image || ''); rm.onclick = () => set('');
    f.pic.onchange = async () => { const er = d.querySelector('.ask-err'); er.hidden = true; try { if (f.pic.files[0]) set(await qbShrink(f.pic.files[0])); } catch { er.textContent = t('qb_e_pic'); er.hidden = false; } f.pic.value = ''; };
  }
}
// ===== editor for national certificate places (sql/171): the kind decides the answer part =====
function editC(q) {
  let pic = null;   // null = leave the picture as it is
  const P = places(), ls = langs(F.subject), cur = q?.topic_id || F.topic || P[0].topic_id, lg = q?.lang || F.lang || (ls.includes('uz') ? 'uz' : ls[0]);
  const posOf = (id) => (P.find(p => p.topic_id === id) || {}).pos || 1;
  let kind = q ? kindOf(q) : defKind(posOf(cur), F.subject), keep = { o: q?.options || [], a: q?.answer, k: q?.key_text || null, nk: q ? !hasKey(q) : false };
  const d = dlg(`<h2>${esc(t(q ? 'qb_edit' : 'qb_new'))}${q ? ` · № ${q.id}` : ''} <small class="muted">· ${esc(t('qb_ex_c'))}</small></h2><div class="qb-f2"><label>${esc(t('qb_f_topic'))}<select name="topic">${P.map(p => `<option value="${p.topic_id}"${p.topic_id === cur ? ' selected' : ''}>${p.pos}. ${esc(p.name)}</option>`).join('')}</select></label>
      <label>${esc(t('qb_lang'))}<select name="lang">${ls.map(l => `<option value="${l}"${l === lg ? ' selected' : ''}>${esc(lName(l))}</option>`).join('')}</select></label></div>
    <div class="qb-f2"><label>${esc(t('qb_k_kind'))}<select name="kind">${['abcd', 'match', 'write', 'essay'].map(k => `<option value="${k}"${k === kind ? ' selected' : ''}>${esc(t('qb_k_' + k))}</option>`).join('')}</select></label>
      <label>${esc(t('qb_k_points'))}<input name="pts" inputmode="decimal" maxlength="5" placeholder="1,3" value="${q?.points == null ? '' : String(q.points).replace('.', ',')}"></label></div>
    ${PASS ? `<label>${esc(t('qb_f_px'))}<select name="px"><option value="0">${esc(t('qb_px_none'))}</option>${PASS.map(p => `<option value="${p.id}" data-l="${p.lang}"${q?.passage_id === p.id ? ' selected' : ''}>${esc(p.title)} · ${esc(lName(p.lang))}</option>`).join('')}</select></label>` : ''}
    <label>${esc(t('qb_f_prompt'))}<textarea name="prompt" rows="4" maxlength="2000">${esc(q?.prompt || '')}</textarea></label>
    ${PASS ? `<div class="qb-pic"><label class="btn sm ghost">${icon('plus', 14)} ${esc(t('qb_f_pic'))}<input type="file" name="pic" accept="image/png,image/jpeg,image/webp" hidden></label><button type="button" class="btn sm ghost" data-picrm hidden>${esc(t('qb_f_pic_rm'))}</button><small class="muted">${esc(t('qb_f_pic_p'))}</small><img id="qbPic" alt="" hidden></div>` : ''}
    <div id="qbKind"></div>
    <label>${esc(t('qb_f_solution'))}<textarea name="sol" rows="2" maxlength="2000">${esc(q?.solution || '')}</textarea></label><p class="muted small">${esc(t('qb_f_math'))} <code>$\\frac{1}{2}$</code> <code>$\\sqrt{x}$</code> <code>$x^2$</code> <code>$a_1$</code></p><div class="qb-prev" id="qbPrev" hidden></div>${q ? `<p class="muted small">${esc(t('qb_f_recheck'))}</p>` : ''}`,
  async (f) => {
    if (f.prompt.value.trim().length < 3) throw t('qb_e_fields');
    const k = f.kind.value, n = k === 'abcd' ? 4 : k === 'match' ? 6 : 0, nk = !!(f.nokey && f.nokey.checked);
    const opts = Array.from({ length: n }, (_, i) => f['o' + i].value.trim());
    if (n && (opts.some(o => !o) || (!nk && !f.answer.value))) throw t('qb_e_opts');
    let key = null;
    if (k === 'write' && !nk) { key = { a: f.ka.value.trim(), b: f.kb.value.trim() }; if (!key.a) throw t('qb_k_e_key'); if (!key.b) delete key.b; }
    const pts = f.pts.value.trim() === '' ? null : Number(f.pts.value.replace(',', '.'));
    if (pts !== null && !(pts >= 0.1 && pts <= 30)) throw t('qb_k_e_pts');
    await rpc('qb_save_kind', { p_id: q ? q.id : null, p_topic: +f.topic.value, p_lang: f.lang.value, p_prompt: f.prompt.value, p_kind: k, p_options: opts,
      p_answer: n && !nk ? +f.answer.value : null, p_key: key, p_points: pts, p_solution: f.sol.value, ...(PASS ? { p_image: pic, p_passage: +f.px.value } : {}) });
    F.status = nk && NOKEY !== null ? 'nokey' : 'draft';
  });
  const f = d.querySelector('form').elements, box = d.querySelector('#qbKind');
  // the answer part of the chosen kind; typed options and keys are kept when the kind changes
  const save = () => {
    const n = box.querySelectorAll('[name^=o]').length;
    if (n) { keep.o = Array.from({ length: n }, (_, i) => f['o' + i].value); const r = box.querySelector('input[name=answer]:checked'); keep.a = r ? +r.value : null; }
    if (f.ka) keep.k = { a: f.ka.value, b: f.kb.value };
    if (f.nokey) keep.nk = f.nokey.checked;
  };
  const draw = () => {
    const n = kind === 'abcd' ? 4 : kind === 'match' ? 6 : 0;
    const nkBox = `<label class="qb-nkc"><input type="checkbox" name="nokey"${keep.nk ? ' checked' : ''}> ${esc(t('qb_f_nokey'))}</label><small class="muted">${esc(t('qb_f_nokey_p'))}</small>`;
    box.innerHTML = n ? `<fieldset><legend>${esc(t('qb_f_options'))}</legend>${Array.from({ length: n }, (_, i) => `<div class="qb-fo"><input type="radio" name="answer" value="${i}" aria-label="${esc(t('qb_f_right'))}: ${LET[i]}"${keep.a === i && !keep.nk ? ' checked' : ''}><b>${LET[i]}</b><input name="o${i}" maxlength="300" aria-label="${LET[i]}" value="${esc(keep.o[i] ?? '')}"></div>`).join('')}${nkBox}</fieldset>`
      : kind === 'write' ? `<fieldset><legend>${esc(t('qb_k_key'))}</legend><p class="muted small">${esc(t('qb_k_write_p'))}</p><div class="qb-f2"><label>${esc(t('qb_k_a'))}<input name="ka" maxlength="80" value="${esc(keep.k?.a || '')}"></label><label>${esc(t('qb_k_b'))}<input name="kb" maxlength="80" value="${esc(keep.k?.b || '')}"></label></div>${nkBox}</fieldset>`
      : `<p class="qb-note">${icon('edit', 15)} ${esc(t('qb_k_essay_p'))}</p>`;
    hydrateIcons(box);
    if (f.nokey) f.nokey.onchange = () => { if (f.nokey.checked) { box.querySelectorAll('input[name=answer]').forEach(r => { r.checked = false; }); if (f.ka) { f.ka.value = ''; f.kb.value = ''; } } };
    box.querySelectorAll('input[name=answer]').forEach(r => { r.addEventListener('change', () => { f.nokey.checked = false; }); });
    if (f.ka) f.ka.addEventListener('input', () => { if (f.ka.value.trim()) f.nokey.checked = false; });
  };
  draw();
  f.kind.onchange = () => { save(); kind = f.kind.value; draw(); show(); };
  // a new question takes the usual kind of its place (1–32 A–D, 33–35 matching, 36–45 written)
  f.topic.addEventListener('change', () => { if (!q && !f.prompt.value.trim()) { save(); kind = defKind(posOf(+f.topic.value), F.subject); f.kind.value = kind; draw(); show(); } });
  const pv = d.querySelector('#qbPrev'), show = () => {
    const os = [...box.querySelectorAll('[name^=o]')].map(x => x.value), ks = f.ka ? [f.ka.value, f.kb.value] : [], all = [f.prompt.value, ...os, ...ks, f.sol.value];
    pv.hidden = !all.some(QM.has);
    if (!pv.hidden) pv.innerHTML = `<p>${text(all[0])}</p>${os.length ? `<ol>${os.map((o, i) => `<li><b>${LET[i]})</b> ${QM.html(o)}</li>`).join('')}</ol>` : ''}${ks.filter(Boolean).map((k, i) => `<p>${'ab'[i]}) ${QM.html(k)}</p>`).join('')}${f.sol.value.trim() ? `<p class="muted">${text(f.sol.value)}</p>` : ''}`; };
  d.querySelector('form').addEventListener('input', show); show();
  if (PASS) {
    const im = d.querySelector('#qbPic'), rm = d.querySelector('[data-picrm]'), view = (v) => { im.hidden = rm.hidden = !v; if (v) im.src = v; }, set = (v) => { pic = v; view(v); };
    view(q?.image || ''); rm.onclick = () => set('');
    f.pic.onchange = async () => { const er = d.querySelector('.ask-err'); er.hidden = true; try { if (f.pic.files[0]) set(await qbShrink(f.pic.files[0])); } catch { er.textContent = t('qb_e_pic'); er.hidden = false; } f.pic.value = ''; };
  }
}
// a picture for a question: at most 800 px wide, on white, as small as it gets (PNG for drawings, JPEG for photos), under the limit of the database
async function qbShrink(file) {
  const img = await new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = URL.createObjectURL(file); });
  for (const w of [800, 640, 520, 420, 340]) {
    const k = Math.min(1, w / img.naturalWidth), c = document.createElement('canvas'); c.width = Math.max(1, Math.round(img.naturalWidth * k)); c.height = Math.max(1, Math.round(img.naturalHeight * k));
    const x = c.getContext('2d'); x.fillStyle = '#fff'; x.fillRect(0, 0, c.width, c.height); x.drawImage(img, 0, 0, c.width, c.height);
    const best = [c.toDataURL('image/png'), c.toDataURL('image/jpeg', 0.82)].sort((a, b) => a.length - b.length)[0];
    if (best.length <= 118000) return best;
  }
  throw new Error('picture is too big');
}
/* reading texts: one text, several questions (sql/127) */
function pxList() {
  const d = document.createElement('dialog'); d.className = 'qb-dlg';
  d.innerHTML = `<h2>${esc(t('qb_px_btn'))} · ${esc(sName(F.subject))}</h2><p class="muted small">${esc(t('qb_px_p'))}</p>${PASS.map(p => `<div class="qb-row"><span><b>${esc(p.title)}</b><small class="muted">${esc(lName(p.lang))} · ${esc(t('qb_px_n', { n: p.questions }))} · ${esc(p.body.slice(0, 90))}…</small></span><button type="button" class="btn sm ghost" data-pe="${p.id}">${icon('edit', 14)} ${esc(t('qb_edit'))}</button></div>`).join('') || `<p class="qb-note">${esc(t('qb_px_empty'))}</p>`}
    <div class="dlg-actions"><button type="button" class="btn ghost" data-close>${esc(t('qb_x_close'))}</button><button type="button" class="btn" data-pn>${icon('plus', 15)} ${esc(t('qb_px_new'))}</button></div>`;
  document.body.appendChild(d); d.addEventListener('close', () => d.remove()); d.querySelector('[data-close]').onclick = () => d.close();
  d.querySelector('[data-pn]').onclick = () => { d.close(); pxEdit(null); };
  d.querySelectorAll('[data-pe]').forEach(b => { b.onclick = () => { d.close(); pxEdit(PASS.find(p => p.id === +b.dataset.pe)); }; });
  d.showModal(); hydrateIcons(d);
}
function pxEdit(p) {
  const ls = langs(F.subject);
  const d = dlg(`<h2>${esc(t(p ? 'qb_px_edit' : 'qb_px_new'))}</h2><div class="qb-f2"><label>${esc(t('qb_px_title'))}<input name="ttl" maxlength="120" value="${esc(p?.title || '')}"></label>
      <label>${esc(t('qb_lang'))}<select name="lg"${p ? ' disabled' : ''}>${ls.map(l => `<option value="${l}"${l === (p?.lang || F.lang || (ls.includes('uz') ? 'uz' : ls[0])) ? ' selected' : ''}>${esc(lName(l))}</option>`).join('')}</select></label></div>
    <label>${esc(t('qb_px_body'))}<textarea name="body" rows="10" maxlength="6000">${esc(p?.body || '')}</textarea></label>${p && p.questions ? `<p class="muted small">${esc(t('qb_px_recheck'))}</p>` : ''}`,
  async (f) => { if (f.ttl.value.trim().length < 2 || f.body.value.trim().length < 20) throw t('qb_e_fields');
    await rpc('qb_passage_save', { p_id: p ? p.id : null, p_subject: F.subject, p_lang: p ? p.lang : f.lg.value, p_title: f.ttl.value, p_body: f.body.value }); });
  if (p && !p.questions) {
    d.querySelector('.dlg-actions').insertAdjacentHTML('afterbegin', `<button type="button" class="btn danger" data-del>${esc(t('qb_t_del'))}</button>`);
    d.querySelector('[data-del]').onclick = async () => { try { await rpc('qb_passage_delete', { p_id: p.id }); d.close(); toast(t('saved')); await refresh(); } catch (e) { toast(errText(e), 'err'); } };
  }
}
function editT(p) {
  const d = dlg(`<h2>${esc(t(p ? 'qb_t_edit' : 'qb_t_new'))}</h2><div class="qb-f2"><label>${esc(t('qb_t_name'))}<input name="nm" maxlength="120" value="${esc(p?.name || '')}"></label><label>${esc(t('qb_t_pos'))}<input name="pos" type="number" min="1" max="${F.level === 'c' ? 45 : 60}" value="${p?.pos || Math.max(0, ...places().map(x => x.pos)) + 1}"></label></div>
    ${F.subject === 'ona' && !p ? `<label>${esc(t('qb_lang'))}<select name="lg">${langs('ona').map(l => `<option value="${l}"${l === F.lang ? ' selected' : ''}>${esc(lName(l))}</option>`).join('')}</select></label>` : ''}`,
  (f) => rpc('qb_topic_save', { p_id: p ? p.topic_id : null, p_subject: F.subject, p_level: F.level, p_lang: f.lg ? f.lg.value : '', p_pos: +f.pos.value, p_name: f.nm.value }));
  if (p && !(p.draft + p.fix + p.ok + p.out)) {
    d.querySelector('.dlg-actions').insertAdjacentHTML('afterbegin', `<button type="button" class="btn danger" data-del>${esc(t('qb_t_del'))}</button>`);
    d.querySelector('[data-del]').onclick = async () => { try { await rpc('qb_topic_delete', { p_id: p.topic_id }); d.close(); toast(t('saved')); await refresh(); } catch (e) { toast(errText(e), 'err'); } };
  }
}

/* ================= TEACHERS (admins) ================= */
async function viewPeople() {
  const my = VB, R = await rpc('qb_people_list');
  if (!PEOPLE.length) { const { data, error } = await sb.from('profiles').select('id, full_name, role').in('role', ['teacher']).order('full_name'); if (error) throw error; PEOPLE = data || []; }
  if (my !== VB) return;
  $('view').innerHTML = `<div class="card"><p class="muted">${esc(t('qb_pp_p'))}</p>
    <form class="qb-ppf" id="ppF"><select name="who" aria-label="${esc(t('qb_pp_pick'))}"><option value="">${esc(t('qb_pp_pick'))}</option>${PEOPLE.map(p => `<option value="${esc(p.id)}">${esc(p.full_name || '—')}</option>`).join('')}</select>
      <select name="sj" aria-label="${esc(t('qb_subject'))}">${subjects().map(s => `<option value="${s}">${esc(sName(s))}</option>`).join('')}</select>
      <select name="lg" aria-label="${esc(t('qb_lang'))}"><option value="">${esc(t('qb_l_all'))}</option>${['kaa', 'uz', 'ru'].map(l => `<option value="${l}">${esc(lName(l))}</option>`).join('')}</select><button class="btn">${icon('plus', 15)} ${esc(t('qb_pp_add'))}</button></form>
    ${R.map((r, i) => `<div class="qb-row"><span><b>${esc(r.full_name || '—')}</b><small class="muted">${esc(sName(r.subject))} · ${esc(r.lang ? lName(r.lang) : t('qb_l_all'))}</small></span><button type="button" class="btn sm ghost" data-rm="${i}">${esc(t('qb_pp_rm'))}</button></div>`).join('') || `<p class="qb-note">${esc(t('qb_pp_none'))}</p>`}</div>`;
  $('ppF').elements.sj.onchange = (e) => { const l = $('ppF').elements.lg; l.hidden = e.target.value === 'en'; if (l.hidden) l.value = ''; };
  $('ppF').onsubmit = async (e) => { e.preventDefault(); const f = e.target.elements; if (!f.who.value) return f.who.focus();
    try { await rpc('qb_people_set', { p_profile: f.who.value, p_subject: f.sj.value, p_lang: f.lg.value, p_on: true }); toast(t('saved')); route(); } catch (x) { toast(errText(x), 'err'); } };
  $('view').querySelectorAll('[data-rm]').forEach(b => { b.onclick = async () => { const r = R[+b.dataset.rm]; if (!(await ask(t('qb_pp_rm_q'), { danger: true }))) return;
    try { await rpc('qb_people_set', { p_profile: r.profile_id, p_subject: r.subject, p_lang: r.lang, p_on: false }); toast(t('saved')); route(); } catch (x) { toast(errText(x), 'err'); } }; });
  hydrateIcons($('view'));
}
