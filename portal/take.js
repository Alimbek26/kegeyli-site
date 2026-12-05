if (!FEATURES.quizzes) location.replace('dashboard.html');
const params = new URLSearchParams(location.search);
const QID = +params.get('id');
const LETTERS = 'ABCDEF';
const $ = (id) => document.getElementById(id);
let QUIZ = null, ANSWERS = {}, DEADLINE = null, OFFSET = 0, TIMER = null, SUBMITTING = false, DONE = false;

const store = {
  key: () => 'kq-answers-' + QID,
  load() { try { return JSON.parse(localStorage.getItem(this.key())) || {}; } catch { return {}; } },
  save() { try { localStorage.setItem(this.key(), JSON.stringify(ANSWERS)); } catch {} },
  clear() { try { localStorage.removeItem(this.key()); } catch {} }
};
const shuffle = (arr) => { for (let i = arr.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [arr[i], arr[j]] = [arr[j], arr[i]]; } return arr; };
const fail = (msg) => {
  $('qTitle').textContent = t('quizzes');
  $('main').innerHTML = `<div class="card">${emptyState('lock', msg)}<div style="text-align:center"><a class="btn" href="quizzes.html">${esc(t('back_quizzes'))}</a></div></div>`;
};

(async () => {
  const me = await getMe();
  if (!me) return location.replace('index.html');
  if (!QID) return fail(t('no_quiz'));
  if (params.get('review')) return review();

  const { data, error } = await sb.rpc('student_quizzes');
  if (error) return fail(niceError(error));
  const info = (data || []).find(q => q.id === QID);
  if (!info) return fail(t('not_available'));
  if (info.submitted_at) return fail(t('already_done'));
  $('qTitle').textContent = info.title;
  if (info.started_at) return start();          // resume after closing the tab
  intro(info);
})();

/* ---------- Intro screen ---------- */
function intro(q) {
  $('main').innerHTML = `<div class="card intro">
    <div class="big">${icon('quiz', 30)}</div>
    ${q.subject ? `<span class="badge submitted">${esc(q.subject)}</span>` : ''}
    <h2 style="margin-top:10px;font-size:22px">${esc(q.title)}</h2>
    ${q.description ? `<p class="muted" style="margin:10px auto 0;max-width:50ch">${esc(q.description)}</p>` : ''}
    <ul>
      <li>${icon('quiz', 18)} ${esc(t('n_questions', { n: q.question_count }))}</li>
      <li>${icon('clock', 18)} ${esc(q.time_limit_min ? t('timer_starts', { n: q.time_limit_min }) : t('no_limit'))}</li>
      ${q.closes_at ? `<li>${icon('calendar', 18)} ${esc(t('submit_by', { x: fmtDateTime(q.closes_at) }))}</li>` : ''}
      <li>${icon('lock', 18)} ${esc(t('one_attempt'))}</li>
    </ul>
    <button class="btn" id="go" style="padding:13px 28px;font-size:16px">${icon('play', 17)} ${esc(t('start_quiz'))}</button>
  </div>`;
  $('go').onclick = start;
}

/* ---------- Taking the quiz ---------- */
async function start() {
  $('main').innerHTML = '<div class="card skel" style="height:200px"></div>';
  const { data, error } = await sb.rpc('start_quiz', { qid: QID });
  if (error) return fail(niceError(error));
  QUIZ = data;
  OFFSET = new Date(data.now) - Date.now();
  DEADLINE = data.deadline ? new Date(data.deadline) : null;
  ANSWERS = store.load();
  $('qTitle').textContent = data.title;
  QUIZ.questions.forEach(q => { q.order = shuffle(q.options.map((_, i) => i)); });
  render();
  if (DEADLINE) { $('timer').hidden = false; tick(); TIMER = setInterval(tick, 1000); }
  window.addEventListener('beforeunload', (e) => { if (!DONE) { e.preventDefault(); e.returnValue = ''; } });
}

function render() {
  $('main').innerHTML = QUIZ.questions.map((q, n) => `
    <section class="card tq" data-q="${q.id}">
      <div class="qn"><span>${esc(t('q_of', { n: n + 1, t: QUIZ.questions.length }))}</span><span>${esc(t('pts', { n: q.points }))}</span></div>
      <h2>${esc(q.text)}</h2>
      ${q.order.map((oi, k) => `<button class="choice ${+ANSWERS[q.id] === oi ? 'on' : ''}" data-o="${oi}">
        <span class="l">${LETTERS[k]}</span><span>${esc(q.options[oi])}</span></button>`).join('')}
    </section>`).join('') +
    `<div class="card submit-row"><span class="muted" id="left"></span>
      <button class="btn" id="submit" style="padding:12px 26px">${icon('check', 17)} ${esc(t('submit_quiz'))}</button></div>`;
  $('submit').onclick = () => submit(false);
  progress();
}

$('main').addEventListener('click', (e) => {
  const btn = e.target.closest('.choice'); if (!btn || DONE || !QUIZ || btn.disabled) return;
  const sec = btn.closest('[data-q]');
  ANSWERS[sec.dataset.q] = +btn.dataset.o;
  sec.querySelectorAll('.choice').forEach(c => c.classList.toggle('on', c === btn));
  store.save(); progress();
});

function progress() {
  const total = QUIZ.questions.length, done = QUIZ.questions.filter(q => ANSWERS[q.id] != null).length;
  $('prog').style.width = (done / total * 100) + '%';
  $('answered').textContent = t('answered', { d: done, t: total });
  const left = $('left'); if (left) left.textContent = done === total ? t('all_answered') : t('n_unanswered', { n: total - done });
}

function tick() {
  const ms = DEADLINE - (Date.now() + OFFSET);
  const tm = $('timer');
  if (ms <= 0) { tm.innerHTML = icon('clock', 17) + ' 0:00'; clearInterval(TIMER); return submit(true); }
  const s = Math.ceil(ms / 1000), h = Math.floor(s / 3600), m = Math.floor(s % 3600 / 60), sec = s % 60;
  tm.innerHTML = icon('clock', 17) + ' ' + (h ? h + ':' + String(m).padStart(2, '0') : m) + ':' + String(sec).padStart(2, '0');
  tm.className = 'timer' + (s <= 60 ? ' danger' : s <= 300 ? ' warn' : '');
}

async function submit(auto) {
  if (SUBMITTING || DONE) return;
  const missing = QUIZ.questions.filter(q => ANSWERS[q.id] == null).length;
  if (!auto && !confirm(missing ? t('confirm_missing', { n: missing }) : t('confirm_submit'))) return;
  SUBMITTING = true;
  const btn = $('submit'); if (btn) { btn.disabled = true; btn.textContent = t('submitting'); }
  const { data, error } = await sb.rpc('submit_quiz', { qid: QID, ans: ANSWERS });
  SUBMITTING = false;
  if (error) {
    toast(niceError(error), 'err');
    if (btn) { btn.disabled = false; btn.innerHTML = icon('check', 17) + ' ' + esc(t('try_again')); }
    return;
  }
  DONE = true; clearInterval(TIMER); store.clear();
  $('timer').hidden = true; $('prog').style.width = '100%';
  showResult(data, auto);
}

function showResult(r, auto) {
  window.scrollTo({ top: 0 });
  if (r.score == null) {
    $('main').innerHTML = `<div class="card result"><div class="intro"><div class="big">${icon('check', 30)}</div>
      <h2 style="font-size:22px">${esc(t('submitted_h'))}</h2>
      <p class="muted">${auto ? esc(t('time_up_auto')) : ''}${esc(t('score_later'))}</p>
      <a class="btn" href="quizzes.html">${esc(t('back_quizzes'))}</a></div></div>`;
    return;
  }
  const p = r.max_score ? Math.round(r.score / r.max_score * 100) : 0;
  const color = p >= 70 ? 'var(--green)' : p >= 40 ? 'var(--gold)' : 'var(--red)';
  const msg = t(p >= 90 ? 'msg_90' : p >= 70 ? 'msg_70' : p >= 40 ? 'msg_40' : 'msg_low');
  $('main').innerHTML = `<div class="card result">
    <div class="ring" style="background:conic-gradient(${color} ${p * 3.6}deg, var(--line) 0)"><div><b>${p}%</b></div></div>
    <h2 style="font-size:22px">${esc(msg)}</h2>
    <p class="muted" style="margin:8px 0 20px">${t('you_scored', { s: r.score, m: r.max_score })}${auto ? esc(t('time_ran_out')) : ''}${r.late ? esc(t('marked_late')) : ''}</p>
    <a class="btn" href="quizzes.html">${esc(t('back_quizzes'))}</a></div>`;
}

/* ---------- Review after the quiz closes ---------- */
async function review() {
  const { data, error } = await sb.rpc('quiz_review', { qid: QID });
  if (error) return fail(niceError(error));
  $('qTitle').textContent = data.title + t('review_suffix');
  $('answered').textContent = t('n_points', { s: data.score, m: data.max_score });
  $('prog').style.width = '100%';
  $('main').innerHTML = data.questions.map((q, n) => {
    const chosen = q.chosen == null ? null : +q.chosen;
    const ok = chosen === q.correct;
    return `<section class="card tq">
      <div class="qn"><span>${esc(t('question'))} ${n + 1}</span><span class="${ok ? '' : 'due'}">${ok ? `✓ +${q.points}` : chosen == null ? esc(t('not_answered')) : '✗ 0'}</span></div>
      <h2>${esc(q.text)}</h2>
      ${q.options.map((o, i) => `<button class="choice ${i === q.correct ? 'right' : i === chosen ? 'wrong' : ''}" disabled>
        <span class="l">${LETTERS[i]}</span><span>${esc(o)}</span>
        ${i === chosen ? `<span class="muted small" style="margin-left:auto">${esc(t('your_answer'))}</span>` : ''}</button>`).join('')}
    </section>`;
  }).join('') + `<div style="text-align:center"><a class="btn" href="quizzes.html">${esc(t('back_quizzes'))}</a></div>`;
}
