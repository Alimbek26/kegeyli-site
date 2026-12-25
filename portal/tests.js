// Test practice, stage 1 (tests.html, sql/79). Labels in tests-i18n.js (prefix tp_), styles in tests.css (prefix tp-).
// Students: pick a grade, term and topic → a round of up to 10 questions, one at a time, with the explanation after each answer.
// The right answers stay in the database: tp_start() sends questions without them, tp_answer() checks one pick and explains.
// Reviewers (tp_reviewers, named by an admin) and admins: approve drafts, correct, retire, write new questions, read reports.
const $ = (id) => document.getElementById(id);
const SUBJECT = 'english', ROUND_N = 10, LETTERS = 'ABCDE';
let ME = null, ADMIN = false, REV = false, PUPIL = null;
let OV = [], GRADE = null, TERM = null, TOPICS = [];
let RUN = null;                                  // the round being played
let RV = { status: 'draft', grade: '', rows: [], counts: null, reports: [] };
let PEOPLE = [], REVIEWERS = [], NAMES = {};

const rpc = async (name, args) => { const { data, error } = await sb.rpc(name, args); if (error) throw error; return data; };
const pct = (a, b) => (b ? Math.round(a * 100 / b) : 0);
const gradeName = (n) => t('tp_grade_n', { n });
const termName = (n) => t('tp_term_n', { n });
const text = (s) => esc(s).replace(/\n/g, '<br>');
function errText(e) {
  const m = String(e?.message || e || '');
  const map = [['no questions here yet', 'tp_e_none'], ['too many rounds', 'tp_e_many'], ['only reviewers', 'tp_e_rights'], ['row-level security', 'tp_e_rights'],
    ['permission denied', 'tp_e_rights'], ['fill in every option', 'tp_e_options'], ['mark the right option', 'tp_e_options'], ['two options are the same', 'tp_e_same'],
    ['violates check constraint', 'tp_e_fields'], ['null value', 'tp_e_fields'], ['does not exist', 'tp_e_setup'], ['Could not find the function', 'tp_e_setup']];
  const hit = map.find(([k]) => m.includes(k));
  return hit ? t(hit[1]) : niceError(e);
}
function dlg(html) {
  const d = document.createElement('dialog');
  d.className = 'tp-dlg';
  d.innerHTML = html;
  document.body.appendChild(d);
  d.addEventListener('close', () => d.remove());
  d.addEventListener('click', (e) => { if (e.target === d || e.target.closest('[data-close]')) d.close(); });
  d.showModal();
  hydrateIcons(d);
  return d;
}
const formErr = (el, e) => { el.textContent = typeof e === 'string' ? e : errText(e); el.hidden = false; };
const go = (hash) => { if (location.hash === hash) route(); else location.hash = hash; };

(async () => {
  ME = await getMe();
  if (!ME) return location.replace('index.html?next=' + encodeURIComponent(location.pathname + location.hash));
  if (!isMember(ME.profile) || !requireFeature('tests')) return location.replace('dashboard.html');
  fillUser(ME.profile, ME.user);
  $('nav').innerHTML = navHtml('tp_title', ME.profile);
  ADMIN = ME.profile.role === 'admin';
  const [c, me, ov] = await Promise.all([sb.rpc('tp_can_review', { p_subject: SUBJECT }), sb.rpc('tp_me'), sb.rpc('tp_overview', { p_subject: SUBJECT })]);
  if (c.error || ov.error) { $('view').innerHTML = `<div class="card">${emptyState('quiz', errText(c.error || ov.error))}</div>`; hydrateIcons($('view')); return; }
  REV = !!c.data; PUPIL = (me.data || [])[0] || null; OV = ov.data || [];
  pickDefault();
  window.addEventListener('hashchange', route);
  document.addEventListener('keydown', onKey);
  route();
})();

/* ---------------- routing ---------------- */
function tabsFor() {
  const tabs = ['practice', 'results'];
  if (REV) tabs.push('review');
  if (ADMIN) tabs.push('people');
  return tabs;
}
function chrome(on) { $('head').hidden = !on; $('tabs').hidden = !on; document.body.classList.toggle('tp-playing', !on); }
async function route() {
  const h = location.hash.slice(1), tabs = tabsFor();
  if (h === 'round' && RUN) { chrome(false); return RUN.done ? viewResult() : viewRound(); }
  if (h.startsWith('r/')) { chrome(true); drawTabs('results'); return viewPast(+h.slice(2)); }
  RUN = RUN && !RUN.done ? RUN : null;
  const tab = tabs.includes(h) ? h : tabs[0];
  chrome(true); drawTabs(tab);
  $('sub').textContent = t(tab === 'review' || tab === 'people' ? 'tp_sub_review' : 'tp_sub');
  $('acts').innerHTML = '';
  try { await ({ practice: viewPractice, results: viewResults, review: viewReview, people: viewPeople })[tab](); }
  catch (e) { $('view').innerHTML = `<div class="card">${emptyState('quiz', errText(e))}</div>`; }
  hydrateIcons($('view'));
}
function drawTabs(tab) {
  const n = RV.counts ? RV.counts.drafts + RV.counts.reports : 0;
  $('tabs').innerHTML = tabsFor().map(k => `<a href="#${k}" class="${k === tab ? 'on' : ''}"${k === tab ? ' aria-current="page"' : ''}>${esc(t('tp_tab_' + k))}${k === 'review' && n ? ` <b class="tp-count">${n}</b>` : ''}</a>`).join('');
}

/* ================= PRACTICE: grade, term, topics ================= */
function pickDefault() {
  const grades = [...new Set(OV.map(o => o.grade))];
  GRADE = grades.includes(GRADE) ? GRADE : grades.includes(PUPIL?.grade) ? PUPIL.grade : (grades[0] ?? null);
  const terms = OV.filter(o => o.grade === GRADE).map(o => o.term);
  TERM = terms.includes(TERM) ? TERM : (terms[terms.length - 1] ?? null);
}
async function viewPractice() {
  if (REV && !RV.counts) { try { RV.counts = (await rpc('tp_review_counts', { p_subject: SUBJECT }))[0] || null; drawTabs('practice'); } catch {} }
  if (!OV.length) {
    $('view').innerHTML = `<div class="card">${emptyState('quiz', t('tp_none_all'))}
      ${REV && RV.counts?.drafts ? `<p class="tp-center"><a class="btn" href="#review">${icon('check', 16)} ${esc(t('tp_rv_draft'))}: ${RV.counts.drafts}</a></p>` : ''}</div>`;
    return;
  }
  pickDefault();
  TOPICS = await rpc('tp_topics', { p_grade: GRADE, p_term: TERM, p_subject: SUBJECT }) || [];
  const grades = [...new Set(OV.map(o => o.grade))], terms = OV.filter(o => o.grade === GRADE).map(o => o.term);
  const total = TOPICS.reduce((s, x) => s + x.questions, 0), right = TOPICS.reduce((s, x) => s + x.right_n, 0);
  $('view').innerHTML = `
    <div class="tp-pick">
      <div class="tp-chips" role="group" aria-label="${esc(t('tp_grade'))}">
        ${grades.map(g => `<button type="button" class="chip${g === GRADE ? ' on' : ''}" data-grade="${g}" aria-pressed="${g === GRADE}">${esc(gradeName(g))}${g === PUPIL?.grade ? ` <small>· ${esc(t('tp_your_grade'))}</small>` : ''}</button>`).join('')}
      </div>
      <div class="tp-chips" role="group" aria-label="${esc(t('tp_term'))}">
        <span class="tp-subj">${icon('book', 15)} ${esc(t('tp_subject_' + SUBJECT))}</span>
        ${terms.map(n => `<button type="button" class="chip${n === TERM ? ' on' : ''}" data-term="${n}" aria-pressed="${n === TERM}">${esc(termName(n))}</button>`).join('')}
      </div>
    </div>
    ${PUPIL && !grades.includes(PUPIL.grade) ? `<p class="tp-note">${esc(t('tp_none'))}</p>` : ''}
    ${!PUPIL && isStaff(ME.profile) ? `<p class="tp-note">${esc(t('tp_staff_try'))}</p>` : ''}
    <div class="card tp-mix">
      <div class="tp-mix-t"><h2>${icon('play', 18)} ${esc(t('tp_mixed'))}</h2><p class="muted">${esc(t('tp_mixed_p'))}</p>
        <p class="small tp-mix-n">${esc(t('tp_done_of', { a: right, b: total }))}</p></div>
      ${ring(pct(right, total))}
      <button type="button" class="btn tp-go" data-start="">${esc(t('tp_start'))} ${icon('arrowRight', 16)}</button>
    </div>
    <div class="tp-grid">${TOPICS.map(topicCard).join('')}</div>`;
  const v = $('view');
  v.querySelectorAll('[data-grade]').forEach(b => { b.onclick = () => { GRADE = +b.dataset.grade; TERM = null; route(); }; });
  v.querySelectorAll('[data-term]').forEach(b => { b.onclick = () => { TERM = +b.dataset.term; route(); }; });
  v.querySelectorAll('[data-start]').forEach(b => { b.onclick = () => startRound(b, GRADE, TERM, b.dataset.start || null); });
}
function topicCard(x) {
  const p = pct(x.right_n, x.questions);
  return `<article class="card tp-topic${x.rounds ? ' tried' : ''}">
    <h3>${esc(x.topic)}</h3>
    <p class="small muted">${esc(t('tp_q_n', { n: x.questions }))} · ${esc(x.best != null ? t('tp_best', { n: x.best }) : t('tp_not_tried'))}</p>
    <div class="tp-bar" role="img" aria-label="${esc(t('tp_done_of', { a: x.right_n, b: x.questions }))}"><i style="width:${p}%"></i></div>
    <p class="small tp-topic-n">${esc(t('tp_done_of', { a: x.right_n, b: x.questions }))}</p>
    <button type="button" class="btn ${x.rounds ? 'ghost' : ''} sm" data-start="${esc(x.topic)}">${esc(t(x.rounds ? 'tp_again' : 'tp_start'))} ${icon('arrowRight', 14)}</button>
  </article>`;
}
function ring(p, big) {
  const r = big ? 52 : 26, w = big ? 10 : 6, s = (r + w) * 2, c = 2 * Math.PI * r;
  return `<div class="tp-ring${big ? ' big' : ''}" role="img" aria-label="${p}%"><svg width="${s}" height="${s}" viewBox="0 0 ${s} ${s}">
    <circle cx="${s / 2}" cy="${s / 2}" r="${r}" fill="none" stroke="var(--line)" stroke-width="${w}"/>
    <circle cx="${s / 2}" cy="${s / 2}" r="${r}" fill="none" stroke="${p >= 80 ? 'var(--green)' : p >= 50 ? 'var(--gold)' : 'var(--teal)'}" stroke-width="${w}" stroke-linecap="round"
      stroke-dasharray="${(c * p / 100).toFixed(1)} ${c.toFixed(1)}" transform="rotate(-90 ${s / 2} ${s / 2})"/></svg><b>${p}%</b></div>`;
}

/* ================= THE ROUND ================= */
// Options are shown in a mixed order (the stored order may lean on one letter); the pick is sent by its stored place.
// Options that point at other options ("both", "all of the above") keep the stored order.
function mixOrder(opts) {
  const order = opts.map((_, i) => i);
  if (opts.some(o => /\b(above|both|neither|all of|none of)\b/i.test(o))) return order;
  for (let i = order.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [order[i], order[j]] = [order[j], order[i]]; }
  return order;
}
async function startRound(btn, grade, term, topic) {
  if (btn) btn.disabled = true;
  try {
    const r = await rpc('tp_start', { p_grade: grade, p_term: term, p_topic: topic, p_n: ROUND_N, p_subject: SUBJECT });
    RUN = { session: r.session, grade, term, topic, at: 0, score: 0, done: false,
      qs: (r.questions || []).map(q => ({ ...q, order: mixOrder(q.options), res: null, pick: null })) };
    go('#round');
  } catch (e) { toast(errText(e), 'err'); if (btn) btn.disabled = false; }
}
function viewRound() {
  const q = RUN.qs[RUN.at], n = RUN.qs.length, last = RUN.at === n - 1, res = q.res;
  $('view').innerHTML = `
    <div class="tp-top">
      <button type="button" class="btn ghost sm" id="tpQuit">${icon('x', 15)} ${esc(t('tp_quit'))}</button>
      <span class="tp-where">${esc(t('tp_q_of', { a: RUN.at + 1, b: n }))}</span>
      <span class="tp-now">${esc(t('tp_score_now', { n: RUN.score }))}</span>
    </div>
    <div class="tp-steps" aria-hidden="true">${RUN.qs.map((x, i) => `<i class="${x.res ? (x.res.correct ? 'ok' : 'no') : i === RUN.at ? 'at' : ''}"></i>`).join('')}</div>
    <article class="card tp-q">
      <p class="tp-qmeta"><span class="tp-tag">${esc(q.topic)}</span><span class="muted small">${esc(gradeName(RUN.grade))} · ${esc(termName(RUN.term))}</span></p>
      <h2 class="tp-prompt" id="tpPrompt" tabindex="-1">${text(q.prompt)}</h2>
      <div class="tp-opts" role="group" aria-labelledby="tpPrompt">
        ${q.order.map((oi, k) => {
          const cls = !res ? '' : oi === res.answer ? ' ok' : oi === q.pick ? ' no' : ' dim';
          return `<button type="button" class="tp-opt${cls}" data-pick="${oi}"${res ? ' disabled' : ''}><b>${LETTERS[k]}</b><span>${esc(q.options[oi])}</span>${res && oi === res.answer ? icon('check', 18) : res && oi === q.pick ? icon('x', 18) : ''}</button>`;
        }).join('')}
      </div>
      ${res ? `<div class="tp-fb ${res.correct ? 'ok' : 'no'}" role="status">
          <b>${icon(res.correct ? 'check' : 'alert', 18)} ${esc(t(res.correct ? 'tp_right' : 'tp_wrong'))}</b>
          ${res.correct ? '' : `<p>${esc(t('tp_right_is', { a: q.options[res.answer] }))}</p>`}
          ${res.explanation ? `<p><span class="tp-why">${esc(t('tp_why'))}:</span> ${text(res.explanation)}</p>` : ''}
        </div>
        <div class="tp-after">
          <button type="button" class="tp-rep" id="tpRep"${q.reported ? ' disabled' : ''}>${icon('flag', 14)} ${esc(t(q.reported ? 'tp_reported' : 'tp_report'))}</button>
          <button type="button" class="btn" id="tpNext">${esc(t(last ? 'tp_finish' : 'tp_next'))} ${icon('arrowRight', 16)}</button>
        </div>` : `<p class="tp-keys small muted">${esc(t('tp_keys'))}</p>`}
    </article>`;
  const v = $('view');
  v.querySelectorAll('[data-pick]').forEach(b => { b.onclick = () => answer(+b.dataset.pick, b); });
  $('tpQuit').onclick = quitRound;
  if (res) {
    $('tpNext').onclick = nextQ; $('tpNext').focus({ preventScroll: true });
    $('tpRep').onclick = () => reportDlg(q, () => viewRound());
  }
  hydrateIcons(v);
}
async function answer(pick, btn) {
  const run = RUN, q = run.qs[run.at];   // the round may be left (RUN = null) or a new one begun while the answer is on its way
  if (q.res || q.busy) return;
  q.busy = true; if (btn) btn.classList.add('wait');
  try {
    const r = await rpc('tp_answer', { p_session: run.session, p_question: q.id, p_pick: pick });
    q.res = r; q.pick = pick; run.score = r.score; run.finished = r.done;
  } catch (e) { toast(errText(e), 'err'); }
  q.busy = false;
  if (location.hash === '#round' && RUN === run) viewRound();
}
function nextQ() {
  if (RUN.at < RUN.qs.length - 1) { RUN.at++; viewRound(); window.scrollTo({ top: 0 }); const p = $('tpPrompt'); if (p) p.focus({ preventScroll: true }); }
  else { RUN.done = true; viewResult(); window.scrollTo({ top: 0 }); }
}
async function quitRound() {
  const any = RUN.qs.some(q => q.res);
  if (any && !(await ask(t('tp_quit_q'), { danger: false }))) return;
  RUN = null; go('#practice');
}
function onKey(e) {
  if (location.hash !== '#round' || !RUN || RUN.done || document.querySelector('dialog[open]') || e.ctrlKey || e.metaKey || e.altKey) return;
  const q = RUN.qs[RUN.at], on = e.key === 'Enter' && e.target.closest?.('a, button');
  if (on && on.id !== 'tpNext') return;   // Enter on "Report", "Leave" or the menu does what that button says
  if (q.res) { if (e.key === 'Enter' || e.key === 'ArrowRight') { e.preventDefault(); nextQ(); } return; }
  const k = /^[1-5]$/.test(e.key) ? +e.key - 1 : LETTERS.indexOf(e.key.toUpperCase());
  if (e.key.length === 1 && k >= 0 && k < q.order.length) { e.preventDefault(); answer(q.order[k], document.querySelectorAll('.tp-opt')[k]); }
}
function reportDlg(q, after) {
  const d = dlg(`<form method="dialog" class="tp-form" novalidate>
    <h2>${esc(t('tp_report_t'))}</h2>
    <p class="muted small">${text(q.prompt)}</p>
    <textarea name="note" rows="3" maxlength="300" aria-label="${esc(t('tp_report_ph'))}" placeholder="${esc(t('tp_report_ph'))}"></textarea>
    <p class="ask-err" id="rpErr" hidden></p>
    <div class="dlg-actions"><button type="button" class="btn ghost" data-close>${esc(t('cancel'))}</button><button class="btn" id="rpOk">${esc(t('tp_report_send'))}</button></div>
  </form>`);
  d.querySelector('form').onsubmit = async (e) => {
    e.preventDefault(); $('rpOk').disabled = true;
    try { await rpc('tp_report', { p_question: q.id, p_note: d.querySelector('[name=note]').value }); q.reported = true; d.close(); toast(t('tp_reported')); after && after(); }
    catch (err) { formErr($('rpErr'), err); $('rpOk').disabled = false; }
  };
}

/* ---------------- the result of a round (also used for a past round) ---------------- */
function itemHtml(x, n) {
  return `<li class="tp-item ${x.correct ? 'ok' : 'no'}">
    <p class="tp-item-q"><b>${n}.</b> ${text(x.prompt)}</p>
    ${x.correct ? `<p class="tp-item-a ok">${icon('check', 15)} ${esc(x.options[x.answer])}</p>`
      : `<p class="tp-item-a no">${icon('x', 15)} <span class="muted">${esc(t('tp_your_pick'))}:</span> ${esc(x.options[x.pick] ?? '—')}</p>
         <p class="tp-item-a ok">${icon('check', 15)} ${esc(x.options[x.answer])}</p>`}
    ${x.explanation ? `<p class="tp-item-e small">${text(x.explanation)}</p>` : ''}</li>`;
}
function resultHtml(items, score, total, where) {
  const p = pct(score, total), wrong = items.filter(x => !x.correct);
  return `<div class="card tp-res">
      ${ring(p, true)}
      <div><p class="tp-res-w muted small">${esc(where)}</p>
        <h2>${esc(t('tp_res_of', { a: score, b: total }))}</h2>
        <p>${esc(t(p >= 80 ? 'tp_res_great' : p >= 50 ? 'tp_res_good' : 'tp_res_more'))}</p>
        <div class="tp-res-acts" id="resActs"></div></div>
    </div>
    <div class="card mt tp-list"><div class="card-h"><h2>${icon(wrong.length ? 'alert' : 'check', 18)} ${esc(t('tp_mistakes'))}${wrong.length ? ` (${wrong.length})` : ''}</h2></div>
      ${wrong.length ? `<ol>${wrong.map(x => itemHtml(x, items.indexOf(x) + 1)).join('')}</ol>` : `<p class="tp-allok">${icon('star', 18)} ${esc(t('tp_no_mistakes'))}</p>`}
    </div>
    ${items.length > wrong.length ? `<details class="card mt tp-list"><summary>${esc(t('tp_all_answers'))} (${items.length})</summary><ol>${items.map((x, i) => itemHtml(x, i + 1)).join('')}</ol></details>` : ''}`;
}
function whereText(r) { return `${t('tp_subject_' + SUBJECT)} · ${gradeName(r.grade)} · ${termName(r.term)} · ${r.topic || t('tp_mixed')}`; }
function viewResult() {
  const items = RUN.qs.filter(q => q.res).map(q => ({ prompt: q.prompt, options: q.options, pick: q.pick, correct: q.res.correct, answer: q.res.answer, explanation: q.res.explanation }));
  $('view').innerHTML = resultHtml(items, RUN.score, RUN.qs.length, whereText(RUN));
  const run = RUN;
  $('resActs').innerHTML = `<button type="button" class="btn" id="resAgain">${icon('play', 16)} ${esc(t('tp_again'))}</button>
    <a class="btn ghost" href="#practice">${esc(t('tp_to_topics'))}</a>`;
  $('resAgain').onclick = () => startRound($('resAgain'), run.grade, run.term, run.topic);
  hydrateIcons($('view'));
}
async function viewPast(id) {
  $('sub').textContent = t('tp_sub'); $('acts').innerHTML = '';
  let r = null;
  try { r = await rpc('tp_session', { p_session: id }); } catch (e) { $('view').innerHTML = `<div class="card">${emptyState('quiz', errText(e))}</div>`; hydrateIcons($('view')); return; }
  if (!r) return go('#results');
  $('view').innerHTML = `<a class="tp-backl" href="#results">${icon('arrowLeft', 15)} ${esc(t('tp_tab_results'))}</a>` +
    resultHtml(r.items || [], r.correct, r.total, `${whereText(r)} · ${fmtDate(r.started_at)}`);
  $('resActs').innerHTML = `<button type="button" class="btn" id="resAgain">${icon('play', 16)} ${esc(t('tp_practise'))}</button>`;
  $('resAgain').onclick = () => startRound($('resAgain'), r.grade, r.term, r.topic);
  hydrateIcons($('view'));
}

/* ================= MY RESULTS ================= */
async function viewResults() {
  const [rounds, topics] = await Promise.all([rpc('tp_my_sessions'), rpc('tp_my_topics')]);
  const R = rounds || [], T = topics || [];
  const ans = T.reduce((s, x) => s + x.answered, 0), right = T.reduce((s, x) => s + x.right_n, 0);
  const weak = T.filter(x => x.answered >= 3 && pct(x.right_n, x.answered) < 70).sort((a, b) => pct(a.right_n, a.answered) - pct(b.right_n, b.answered)).slice(0, 6);
  if (!R.length) { $('view').innerHTML = `<div class="card">${emptyState('chart', t('tp_hist_none'))}<p class="tp-center"><a class="btn" href="#practice">${esc(t('tp_tab_practice'))}</a></p></div>`; return; }
  $('view').innerHTML = `
    <div class="tp-tiles">
      <div class="card tp-tile"><b>${R.filter(r => r.finished_at).length}</b><small>${esc(t('tp_tot_rounds'))}</small></div>
      <div class="card tp-tile"><b>${ans}</b><small>${esc(t('tp_tot_answers'))}</small></div>
      <div class="card tp-tile"><b>${pct(right, ans)}%</b><small>${esc(t('tp_tot_right'))}</small></div>
    </div>
    <div class="card mt"><div class="card-h"><h2>${icon('alert', 18)} ${esc(t('tp_weak_t'))}</h2></div>
      ${weak.length ? weak.map(x => `<div class="tp-row"><span><b>${esc(x.topic)}</b><small class="muted">${esc(gradeName(x.grade))} · ${esc(termName(x.term))} · ${esc(t('tp_pct_right', { n: pct(x.right_n, x.answered) }))}</small>
          <div class="tp-bar low"><i style="width:${pct(x.right_n, x.answered)}%"></i></div></span>
          <button type="button" class="btn sm" data-weak="${x.grade}|${x.term}|${esc(x.topic)}">${esc(t('tp_practise'))}</button></div>`).join('')
        : `<p class="tp-allok">${icon('star', 18)} ${esc(t('tp_weak_none'))}</p>`}
    </div>
    <div class="card mt"><div class="card-h"><h2>${icon('clock', 18)} ${esc(t('tp_hist_t'))}</h2></div>
      ${R.map(r => `<a class="tp-row tp-hist" href="#r/${r.id}"><span><b>${esc(r.topic || t('tp_mixed'))}</b>
          <small class="muted">${esc(gradeName(r.grade))} · ${esc(termName(r.term))} · ${esc(fmtDate(r.started_at))}${r.finished_at ? '' : ' · ' + esc(t('tp_unfinished'))}</small></span>
          <span class="tp-sc ${pct(r.correct, r.total) >= 80 ? 'ok' : pct(r.correct, r.total) >= 50 ? 'mid' : 'low'}">${r.correct}/${r.total}</span></a>`).join('')}
    </div>`;
  $('view').querySelectorAll('[data-weak]').forEach(b => { b.onclick = () => { const [g, tm, ...tp] = b.dataset.weak.split('|'); startRound(b, +g, +tm, tp.join('|')); }; });
}

/* ================= REVIEW (reviewers, admins) ================= */
async function loadReview() {
  const [c, rows, reps] = await Promise.all([rpc('tp_review_counts', { p_subject: SUBJECT }),
    rpc('tp_review_list', { p_status: RV.status === 'reports' ? null : RV.status, p_grade: RV.grade ? +RV.grade : null, p_term: null, p_subject: SUBJECT }),
    rpc('tp_reports_list', { p_subject: SUBJECT })]);
  RV.counts = (c || [])[0] || { drafts: 0, live: 0, retired: 0, reports: 0 }; RV.rows = rows || []; RV.reports = reps || [];
}
function qCard(q, reports) {
  const acts = q.status === 'draft' ? `<button type="button" class="btn sm" data-set="approve" data-id="${q.id}">${icon('check', 14)} ${esc(t('tp_rv_approve'))}</button>
      <button type="button" class="btn sm ghost" data-edit="${q.id}">${icon('edit', 14)} ${esc(t('tp_rv_edit'))}</button>
      <button type="button" class="btn sm danger" data-set="retire" data-id="${q.id}">${esc(t('tp_rv_retire'))}</button>`
    : q.status === 'live' ? `<button type="button" class="btn sm ghost" data-edit="${q.id}">${icon('edit', 14)} ${esc(t('tp_rv_edit'))}</button>
      <button type="button" class="btn sm ghost" data-set="draft" data-id="${q.id}">${esc(t('tp_rv_back'))}</button>
      <button type="button" class="btn sm danger" data-set="retire" data-id="${q.id}">${esc(t('tp_rv_retire'))}</button>`
    : `<button type="button" class="btn sm ghost" data-set="draft" data-id="${q.id}">${esc(t('tp_rv_back'))}</button>`;
  return `<article class="tp-rq ${q.status}">
    <p class="tp-qmeta"><span class="tp-tag">${esc(q.topic)}</span><span class="muted small">${esc(gradeName(q.grade))} · ${esc(termName(q.term))} · ${esc(t('tp_rv_src_' + q.source))}</span>
      <span class="badge tp-st-${q.status}">${esc(t('tp_rv_' + q.status))}</span></p>
    <p class="tp-rq-p">${text(q.prompt)}</p>
    <ol class="tp-rq-o" type="A">${q.options.map((o, i) => `<li class="${i === q.answer ? 'ok' : ''}">${esc(o)}${i === q.answer ? ` ${icon('check', 14)}<span class="tp-sr"> (${esc(t('tp_f_right'))})</span>` : ''}</li>`).join('')}</ol>
    ${q.explanation ? `<p class="tp-rq-e small"><span class="tp-why">${esc(t('tp_why'))}:</span> ${text(q.explanation)}</p>` : ''}
    ${q.times ? `<p class="small muted">${esc(t('tp_rv_stat', { a: q.times, b: pct(q.right_n, q.times) }))}</p>` : ''}
    ${(reports || []).map(r => `<p class="tp-rep-n small">${icon('flag', 13)} <b>${esc(t('tp_rv_rep_from', { who: r.reporter || '—' }))}</b>${r.note ? ': «' + esc(r.note) + '»' : ''}</p>`).join('')}
    <div class="tp-rq-a">${acts}${(reports || []).length ? `<button type="button" class="btn sm ghost" data-close-rep="${q.id}">${esc(t('tp_rv_rep_close'))}</button>` : ''}</div>
  </article>`;
}
async function viewReview() {
  await loadReview();
  drawTabs('review');
  const C = RV.counts, isRep = RV.status === 'reports';
  const grades = [5, 6, 7, 8, 9, 10, 11];
  let rows = RV.rows;
  if (isRep) { const ids = new Set(RV.reports.map(r => r.question_id)); rows = RV.rows.filter(q => ids.has(q.id)); }
  const byTopic = {};
  rows.forEach(q => { (byTopic[`${q.grade}|${q.term}|${q.topic}`] ||= []).push(q); });
  const ai = rows.some(q => q.source === 'ai' && q.status === 'draft');
  $('acts').innerHTML = `<button type="button" class="btn sm" id="rvNew">${icon('plus', 16)} ${esc(t('tp_rv_new'))}</button>`;
  $('rvNew').onclick = () => editDlg(null);
  $('view').innerHTML = `
    <div class="tp-rvbar">
      <div class="tp-chips" role="group">${[['draft', C.drafts], ['live', C.live], ['retired', C.retired], ['reports', C.reports]].map(([k, n]) =>
        `<button type="button" class="chip${RV.status === k ? ' on' : ''}" data-st="${k}" aria-pressed="${RV.status === k}">${esc(t('tp_rv_' + k))} <b>${n}</b></button>`).join('')}</div>
      <select id="rvGrade" aria-label="${esc(t('tp_grade'))}"><option value="">${esc(t('tp_rv_all_grades'))}</option>${grades.map(g => `<option value="${g}"${String(g) === String(RV.grade) ? ' selected' : ''}>${esc(gradeName(g))}</option>`).join('')}</select>
    </div>
    ${ai ? `<p class="tp-note warn">${icon('alert', 16)} ${esc(t('tp_rv_ai_note'))}</p>` : ''}
    ${rows.length ? Object.keys(byTopic).map(k => { const list = byTopic[k], f = list[0], drafts = list.filter(q => q.status === 'draft');
        return `<section class="card tp-rvg mt"><div class="card-h"><h2>${esc(f.topic)} <small class="muted">${esc(gradeName(f.grade))} · ${esc(termName(f.term))} · ${list.length}</small></h2>
          ${drafts.length > 1 && !isRep ? `<button type="button" class="btn sm ghost" data-all="${esc(k)}">${icon('check', 14)} ${esc(t('tp_rv_approve_all', { n: drafts.length }))}</button>` : ''}</div>
          ${list.map(q => qCard(q, isRep ? RV.reports.filter(r => r.question_id === q.id) : null)).join('')}</section>`; }).join('')
      : `<div class="card mt">${emptyState('quiz', t(isRep ? 'tp_rv_rep_none' : 'tp_rv_none'))}</div>`}`;
  const v = $('view');
  v.querySelectorAll('[data-st]').forEach(b => { b.onclick = () => { RV.status = b.dataset.st; route(); }; });
  $('rvGrade').onchange = (e) => { RV.grade = e.target.value; route(); };
  const setMany = async (btn, ids, action) => {
    btn.disabled = true;
    try { const n = await rpc('tp_review_set', { p_ids: ids, p_action: action }); toast(t('tp_rv_done_n', { n })); await refreshOverview(); route(); }
    catch (e) { toast(errText(e), 'err'); btn.disabled = false; }
  };
  v.querySelectorAll('[data-set]').forEach(b => { b.onclick = () => setMany(b, [+b.dataset.id], b.dataset.set); });
  v.querySelectorAll('[data-all]').forEach(b => { b.onclick = async () => {
    const ids = byTopic[b.dataset.all].filter(q => q.status === 'draft').map(q => q.id);
    if (await ask(t('tp_rv_approve_q', { n: ids.length }), { danger: false })) setMany(b, ids, 'approve');
  }; });
  v.querySelectorAll('[data-edit]').forEach(b => { b.onclick = () => editDlg(RV.rows.find(q => q.id === +b.dataset.edit)); });
  v.querySelectorAll('[data-close-rep]').forEach(b => { b.onclick = async () => {
    b.disabled = true;
    try { await rpc('tp_reports_close', { p_question: +b.dataset.closeRep }); toast(t('saved')); route(); } catch (e) { toast(errText(e), 'err'); b.disabled = false; }
  }; });
}
async function refreshOverview() { try { OV = await rpc('tp_overview', { p_subject: SUBJECT }) || []; } catch {} }
function editDlg(q) {
  const o = q ? q.options : ['', '', '', ''], IX = [0, 1, 2, 3, ...(o.length > 4 ? [4] : [])];   // the database allows 5 options: keep the fifth
  const topics = [...new Set(RV.rows.map(x => x.topic))].sort();
  const d = dlg(`<form method="dialog" class="tp-form" novalidate>
    <h2>${esc(t(q ? 'tp_rv_edit' : 'tp_rv_new'))}</h2>
    <div class="tp-three">
      <div><label for="eGrade">${esc(t('tp_grade'))}</label><select id="eGrade" name="grade">${[5, 6, 7, 8, 9, 10, 11].map(g => `<option value="${g}"${g === (q?.grade ?? +RV.grade) ? ' selected' : ''}>${g}</option>`).join('')}</select></div>
      <div><label for="eTerm">${esc(t('tp_term'))}</label><select id="eTerm" name="term">${[1, 2, 3, 4].map(n => `<option value="${n}"${n === (q?.term ?? 2) ? ' selected' : ''}>${n}</option>`).join('')}</select></div>
      <div><label for="eTopic">${esc(t('tp_topic'))}</label><input id="eTopic" name="topic" maxlength="80" list="eTopics" value="${esc(q?.topic || '')}" required><datalist id="eTopics">${topics.map(x => `<option value="${esc(x)}">`).join('')}</datalist></div>
    </div>
    <label for="ePrompt">${esc(t('tp_f_prompt'))}</label><textarea id="ePrompt" name="prompt" rows="3" maxlength="600" required>${esc(q?.prompt || '')}</textarea>
    <fieldset class="tp-fopts"><legend>${esc(t('tp_f_options'))}</legend>
      ${IX.map(i => `<div class="tp-fopt"><input type="radio" name="answer" value="${i}" id="eA${i}" aria-label="${esc(t('tp_f_right'))}: ${LETTERS[i]}"${(q ? q.answer : -1) === i ? ' checked' : ''}>
        <label for="eA${i}" class="tp-fl">${LETTERS[i]}</label><input name="opt${i}" maxlength="200" value="${esc(o[i] ?? '')}" aria-label="${esc(t('tp_f_option_n', { n: i + 1 }))}"></div>`).join('')}
    </fieldset>
    <label for="eExpl">${esc(t('tp_f_expl'))}</label><textarea id="eExpl" name="expl" rows="3" maxlength="800">${esc(q?.explanation || '')}</textarea>
    <p class="ask-err" id="eErr" hidden></p>
    <div class="dlg-actions"><button type="button" class="btn ghost" data-close>${esc(t('cancel'))}</button><button class="btn" id="eOk">${esc(t('save'))}</button></div>
  </form>`);
  const f = d.querySelector('form'), F = f.elements;
  f.onsubmit = async (e) => {
    e.preventDefault();
    const raw = IX.map(i => F['opt' + i].value.trim()), pick = f.querySelector('[name=answer]:checked');
    const filled = raw.filter(Boolean);
    if (!F.topic.value.trim() || !F.prompt.value.trim()) return formErr($('eErr'), t('tp_e_fields'));
    if (filled.length < 2 || !pick || !raw[+pick.value] || raw.slice(0, filled.length).some(x => !x)) return formErr($('eErr'), t('tp_e_options'));
    $('eOk').disabled = true;
    try {
      await rpc('tp_review_save', { p_id: q ? q.id : null, p_grade: +F.grade.value, p_term: +F.term.value, p_topic: F.topic.value, p_prompt: F.prompt.value,
        p_options: filled, p_answer: +pick.value, p_explanation: F.expl.value, p_subject: SUBJECT });
      d.close(); toast(t('saved')); if (!q) RV.status = 'draft'; route();
    } catch (err) { formErr($('eErr'), err); $('eOk').disabled = false; }
  };
}

/* ================= REVIEWERS (admin names them) ================= */
async function viewPeople() {
  const r = await sb.from('tp_reviewers').select('*').eq('subject', SUBJECT).order('created_at');
  if (r.error) throw r.error;
  REVIEWERS = r.data || [];
  if (!PEOPLE.length) { const { data } = await sb.from('profiles').select('id, full_name, role').in('role', ['teacher', 'admin']).order('full_name'); PEOPLE = data || []; }
  PEOPLE.forEach(p => { NAMES[p.id] = p; });
  const free = PEOPLE.filter(p => p.role === 'teacher' && !REVIEWERS.some(s => s.profile_id === p.id));
  $('view').innerHTML = `<div class="card"><div class="card-h"><h2>${icon('users', 18)} ${esc(t('tp_tab_people'))} · ${esc(t('tp_subject_' + SUBJECT))}</h2></div>
    <p class="muted small">${esc(t('tp_pp_p'))}</p>
    ${REVIEWERS.length ? REVIEWERS.map(s => `<div class="tp-row"><span><b>${esc(NAMES[s.profile_id]?.full_name || '—')}</b><small class="muted">${esc(fmtDate(s.created_at))}</small></span>
        <button type="button" class="btn sm ghost" data-rm="${esc(s.profile_id)}">${esc(t('tp_pp_remove'))}</button></div>`).join('') : `<p class="tp-note">${esc(t('tp_pp_none'))}</p>`}
    ${free.length ? `<div class="tp-add"><select id="ppPick" aria-label="${esc(t('tp_pp_pick'))}"><option value="">${esc(t('tp_pp_pick'))}</option>${free.map(p => `<option value="${esc(p.id)}">${esc(p.full_name || '—')}</option>`).join('')}</select>
      <button type="button" class="btn sm" id="ppAdd">${icon('plus', 15)} ${esc(t('tp_pp_add'))}</button></div>` : ''}</div>`;
  if ($('ppAdd')) $('ppAdd').onclick = async () => {
    const v = $('ppPick').value; if (!v) return;
    $('ppAdd').disabled = true;
    const { error } = await sb.from('tp_reviewers').insert({ profile_id: v, subject: SUBJECT, added_by: ME.user.id });
    if (error) { toast(errText(error), 'err'); $('ppAdd').disabled = false; return; }
    toast(t('saved')); route();
  };
  $('view').querySelectorAll('[data-rm]').forEach(b => { b.onclick = async () => {
    if (!(await ask(t('tp_pp_remove_q'), { danger: true }))) return;
    const { error } = await sb.from('tp_reviewers').delete().eq('profile_id', b.dataset.rm).eq('subject', SUBJECT);
    if (error) return toast(errText(error), 'err');
    toast(t('saved')); route();
  }; });
}
