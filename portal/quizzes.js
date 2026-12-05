if (!FEATURES.quizzes) location.replace('dashboard.html');
let ME = null, PROFILES = [], QUIZZES = [], ATTEMPTS = [];
let ED = null;            // editor state: { id, published, questions: [{id, text, options[], correct, points}], dbIds: [] }
let RES = null;           // results state
let stuFilter = 'todo';
const $ = (id) => document.getElementById(id);
const LETTERS = 'ABCDEF';
const pct = (s, m) => (m ? Math.round(s / m * 100) : 0);


function quizState(q) {
  const now = Date.now();
  if (!q.published) return ['draft', t('q_draft')];
  if (q.opens_at && new Date(q.opens_at) > now) return ['scheduled', t('opens_x', { x: fmtDateTime(q.opens_at) })];
  if (q.closes_at && new Date(q.closes_at) < now) return ['closed', t('q_closed')];
  return ['open', t('q_open')];
}

/* =====================================================================
   START
   ===================================================================== */
(async () => {
  ME = await getMe();
  if (!ME) return location.replace('index.html');
  fillUser(ME.profile, ME.user);
  if (!isMember(ME.profile)) return location.replace('dashboard.html');
  $('nav').innerHTML = navHtml('quizzes', ME.profile);
  if (isStaff(ME.profile)) {
    const { data } = await sb.rpc('people').select('id, full_name, class_name, role').order('full_name');
    PROFILES = data || [];
    window.addEventListener('hashchange', route);
    route();
  } else {
    $('studentView').hidden = false;
    loadStudent();
  }
})();

/* =====================================================================
   STUDENT VIEW
   ===================================================================== */
async function loadStudent() {
  const { data, error } = await sb.rpc('student_quizzes');
  if (error) return toast(niceError(error), 'err');
  QUIZZES = data || [];
  renderStudent();
}

function stuStatus(q) {
  const now = Date.now();
  if (q.submitted_at) return 'done';
  if (q.opens_at && new Date(q.opens_at) > now) return 'soon';
  if (q.closes_at && new Date(q.closes_at) < now) return 'missed';
  return 'todo';
}

function renderStudent() {
  const groups = { todo: t('f_todo'), soon: t('f_soon'), done: t('f_done'), missed: t('f_missed') };
  const counts = {};
  QUIZZES.forEach(q => { const s = stuStatus(q); counts[s] = (counts[s] || 0) + 1; });
  $('stuChips').innerHTML = Object.entries(groups)
    .map(([k, l]) => `<button class="chip ${stuFilter === k ? 'on' : ''}" data-f="${k}">${esc(l)} ${counts[k] || 0}</button>`).join('');
  const list = QUIZZES.filter(q => stuStatus(q) === stuFilter);
  $('stuList').innerHTML = list.length ? list.map(q => {
    const st = stuStatus(q);
    let action = '';
    if (st === 'todo') action = `<a class="btn" href="take.html?id=${q.id}">${icon('play', 16)} ${esc(t(q.started_at ? 'continue' : 'start_quiz'))}</a>`;
    if (st === 'soon') action = `<span class="muted small">${icon('lock', 15)} ${esc(t('opens_x', { x: fmtDateTime(q.opens_at) }))}</span>`;
    if (st === 'missed') action = `<span class="muted small">${esc(t('closed_x', { x: fmtDateTime(q.closes_at) }))}</span>`;
    if (st === 'done') {
      action = q.score != null
        ? `<div class="score-pill ${pct(q.score, q.max_score) >= 70 ? 'good' : pct(q.score, q.max_score) >= 40 ? 'mid' : 'low'}">${q.score} / ${q.max_score} · ${pct(q.score, q.max_score)}%</div>`
        : `<span class="muted small">${icon('check', 15)} ${esc(t('score_after', { x: fmtDateTime(q.closes_at) }))}</span>`;
      if (q.can_review) action += ` <a class="btn ghost sm" href="take.html?id=${q.id}&review=1">${esc(t('review_answers'))}</a>`;
    }
    return `<article class="card quiz-card">
      <div class="qc-top">${q.subject ? `<span class="badge submitted">${esc(q.subject)}</span>` : '<span></span>'}
        ${q.closes_at && st === 'todo' ? `<span class="small ${new Date(q.closes_at) - Date.now() < 864e5 ? 'due' : 'muted'}">${esc(t('due_x', { x: fmtDateTime(q.closes_at) }))}</span>` : ''}</div>
      <h3>${esc(q.title)}</h3>
      ${q.description ? `<p class="muted small">${esc(q.description)}</p>` : ''}
      <div class="qc-meta"><span>${icon('quiz', 15)} ${esc(t('n_questions', { n: q.question_count }))}</span>
        <span>${icon('clock', 15)} ${esc(q.time_limit_min ? t('n_min', { n: q.time_limit_min }) : t('no_limit'))}</span></div>
      <div class="qc-act">${action}</div>
    </article>`;
  }).join('') : `<div class="card" style="grid-column:1/-1">${emptyState('quiz',
    stuFilter === 'todo' ? t('no_quizzes_todo') : t('nothing_yet'))}</div>`;
}
$('stuChips').addEventListener('click', (e) => {
  const f = e.target.closest('[data-f]')?.dataset.f;
  if (f) { stuFilter = f; renderStudent(); }
});

/* =====================================================================
   TEACHER ROUTER
   ===================================================================== */
function show(id) {
  ['tList', 'tEdit', 'tResults'].forEach(s => $(s).hidden = s !== id);
  window.scrollTo({ top: 0 });
}
function route() {
  const h = location.hash;
  if (h === '#new') return openEditor(null);
  if (h.startsWith('#edit/')) return openEditor(+h.split('/')[1]);
  if (h.startsWith('#results/')) return openResults(+h.split('/')[1]);
  show('tList'); loadTeacherList();
}
const nameOf = (id) => PROFILES.find(p => p.id === id)?.full_name || '—';

/* ---------- Teacher: list ---------- */
async function loadTeacherList() {
  const [qr, ar] = await Promise.all([
    sb.from('quizzes').select('*, quiz_questions(count)').order('created_at', { ascending: false }),
    sb.from('quiz_attempts').select('quiz_id, score, max_score, submitted_at')
  ]);
  if (qr.error) return toast(niceError(qr.error), 'err');
  const isAdmin = ME.profile.role === 'admin';
  QUIZZES = qr.data.filter(q => isAdmin || q.created_by === ME.user.id);
  ATTEMPTS = ar.data || [];
  $('tQuizList').innerHTML = QUIZZES.length ? QUIZZES.map(q => {
    const [st, label] = quizState(q);
    const subs = ATTEMPTS.filter(a => a.quiz_id === q.id && a.submitted_at);
    const avg = subs.length ? Math.round(subs.reduce((t, a) => t + pct(a.score, a.max_score), 0) / subs.length) : null;
    const nq = q.quiz_questions?.[0]?.count ?? 0;
    return `<article class="card quiz-card">
      <div class="qc-top"><span class="state ${st}">${esc(label)}</span>
        ${q.subject ? `<span class="badge submitted">${esc(q.subject)}</span>` : ''}</div>
      <h3>${esc(q.title)}</h3>
      <div class="qc-meta"><span>${icon('users', 15)} ${esc(q.class_name || t('all_students'))}</span>
        <span>${icon('quiz', 15)} ${esc(t('n_questions', { n: nq }))}</span>
        ${q.time_limit_min ? `<span>${icon('clock', 15)} ${esc(t('n_min', { n: q.time_limit_min }))}</span>` : ''}
        ${isAdmin && q.created_by !== ME.user.id ? `<span>${icon('edit', 15)} ${esc(nameOf(q.created_by))}</span>` : ''}</div>
      <div class="qc-stats"><div><b>${subs.length}</b><small>${esc(t('submitted_n'))}</small></div>
        <div><b>${avg == null ? '—' : avg + '%'}</b><small>${esc(t('average'))}</small></div></div>
      <div class="qc-act"><a class="btn sm" href="#results/${q.id}">${icon('chart', 15)} ${esc(t('results'))}</a>
        <a class="btn ghost sm" href="#edit/${q.id}">${icon('edit', 15)} ${esc(t('edit'))}</a></div>
    </article>`;
  }).join('') : `<div class="card" style="grid-column:1/-1">${emptyState('quiz', t('no_quizzes_teacher'))}</div>`;
}

/* =====================================================================
   TEACHER: EDITOR
   ===================================================================== */
const blankQ = () => ({ id: null, text: '', options: ['', '', '', ''], correct: 0, points: 1 });

async function openEditor(id) {
  show('tEdit');
  const classes = [...new Set(PROFILES.map(p => p.class_name).filter(Boolean))].sort();
  $('qClass').innerHTML = `<option value="">${esc(t('all_students'))}</option>` + classes.map(c => `<option>${esc(c)}</option>`).join('');
  $('attemptWarn').hidden = true;
  $('deleteQuizBtn').hidden = !id;

  if (!id) {
    ED = { id: null, published: false, questions: [blankQ()], dbIds: [] };
    $('editTitle').textContent = t('new_quiz');
    ['qTitle', 'qSubject', 'qLimit', 'qOpens', 'qCloses', 'qDesc'].forEach(f => $(f).value = '');
    $('qClass').value = ''; $('qShow').checked = true;
  } else {
    const [qr, qq, at] = await Promise.all([
      sb.from('quizzes').select('*').eq('id', id).single(),
      sb.from('quiz_questions').select('*').eq('quiz_id', id).order('position'),
      sb.from('quiz_attempts').select('id', { count: 'exact', head: true }).eq('quiz_id', id)
    ]);
    if (qr.error) { toast(niceError(qr.error), 'err'); location.hash = ''; return; }
    const q = qr.data;
    ED = {
      id, published: q.published, dbIds: qq.data.map(x => x.id),
      questions: qq.data.map(x => ({ id: x.id, text: x.text, options: x.options, correct: x.correct_index, points: x.points }))
    };
    if (!ED.questions.length) ED.questions.push(blankQ());
    $('editTitle').textContent = q.title;
    $('qTitle').value = q.title; $('qSubject').value = q.subject || ''; $('qClass').value = q.class_name || '';
    $('qLimit').value = q.time_limit_min || ''; $('qOpens').value = toLocalInput(q.opens_at);
    $('qCloses').value = toLocalInput(q.closes_at); $('qDesc').value = q.description || ''; $('qShow').checked = q.show_score;
    if (at.count) {
      $('attemptWarn').hidden = false;
      $('attemptWarn').innerHTML = `${icon('shield', 17)} <span>${t('started_warn', { n: at.count })}</span>`;
    }
  }
  updateButtons();
  renderQuestions();
}

function updateButtons() {
  $('publishBtn').innerHTML = icon('megaphone', 17) + ' ' + esc(t(ED.published ? 'save_keep_pub' : 'publish'));
  $('saveDraftBtn').textContent = t(ED.published ? 'unpublish' : 'save_draft');
}

function renderQuestions() {
  $('questions').innerHTML = ED.questions.map((q, i) => `
    <div class="card q-card" data-q="${i}">
      <div class="q-head">
        <span class="q-num">${i + 1}</span>
        <span class="muted small" style="margin-right:auto">${esc(t('question_n', { n: i + 1 }))}</span>
        <label class="pts">${esc(t('points'))} <input type="number" min="0" max="100" value="${q.points}" data-f="points"></label>
        <button class="iconbtn sm" data-act="up" title="${esc(t('move_up'))}" ${i === 0 ? 'disabled' : ''}>${icon('up', 16)}</button>
        <button class="iconbtn sm" data-act="down" title="${esc(t('move_down'))}" ${i === ED.questions.length - 1 ? 'disabled' : ''}>${icon('down', 16)}</button>
        <button class="iconbtn sm del" data-act="del" title="${esc(t('delete_q'))}">${icon('trash', 16)}</button>
      </div>
      <textarea data-f="text" rows="2" placeholder="${esc(t('type_question'))}">${esc(q.text)}</textarea>
      <div class="opts">
        ${q.options.map((o, j) => `
          <div class="opt ${q.correct === j ? 'correct' : ''}">
            <label class="radio" title="${esc(t('mark_correct'))}"><input type="radio" name="c${i}" ${q.correct === j ? 'checked' : ''} data-correct="${j}"><span>${LETTERS[j]}</span></label>
            <input data-opt="${j}" value="${esc(o)}" placeholder="${esc(t('answer_x', { x: LETTERS[j] }))}">
            ${q.options.length > 2 ? `<button class="iconbtn sm" data-act="rmopt" data-j="${j}" title="${esc(t('remove_answer'))}">${icon('x', 15)}</button>` : ''}
          </div>`).join('')}
      </div>
      <div class="q-foot">
        ${q.options.length < 6 ? `<button class="link-btn" data-act="addopt">${icon('plus', 15)} ${esc(t('add_answer'))}</button>` : '<span></span>'}
        <span class="muted small">${esc(t('click_letter'))}</span>
      </div>
    </div>`).join('');
  renderSummary();
}

function renderSummary() {
  const pts = ED.questions.reduce((t, q) => t + (+q.points || 0), 0);
  $('summary').innerHTML = `<div><b>${ED.questions.length}</b><small>${esc(t('questions_lbl'))}</small></div><div><b>${pts}</b><small>${esc(t('total_points'))}</small></div>`;
}

// typing: update state without re-rendering
$('questions').addEventListener('input', (e) => {
  const card = e.target.closest('[data-q]'); if (!card) return;
  const q = ED.questions[+card.dataset.q];
  if (e.target.dataset.f === 'text') q.text = e.target.value;
  if (e.target.dataset.f === 'points') { q.points = Math.max(0, Math.min(100, +e.target.value || 0)); renderSummary(); }
  if (e.target.dataset.opt != null) q.options[+e.target.dataset.opt] = e.target.value;
});
$('questions').addEventListener('change', (e) => {
  const card = e.target.closest('[data-q]'); if (!card || e.target.dataset.correct == null) return;
  ED.questions[+card.dataset.q].correct = +e.target.dataset.correct;
  card.querySelectorAll('.opt').forEach((el, j) => el.classList.toggle('correct', j === +e.target.dataset.correct));
});
$('questions').addEventListener('click', (e) => {
  const btn = e.target.closest('[data-act]'); if (!btn) return;
  e.preventDefault();
  const i = +btn.closest('[data-q]').dataset.q, qs = ED.questions, q = qs[i];
  switch (btn.dataset.act) {
    case 'up': [qs[i - 1], qs[i]] = [qs[i], qs[i - 1]]; break;
    case 'down': [qs[i + 1], qs[i]] = [qs[i], qs[i + 1]]; break;
    case 'del':
      if ((q.text || q.options.some(Boolean)) && !confirm(t('confirm_del_q', { n: i + 1 }))) return;
      qs.splice(i, 1); if (!qs.length) qs.push(blankQ()); break;
    case 'addopt': q.options.push(''); break;
    case 'rmopt': {
      const j = +btn.dataset.j; q.options.splice(j, 1);
      if (q.correct === j) q.correct = 0; else if (q.correct > j) q.correct--; break;
    }
  }
  renderQuestions();
});
$('addQ').addEventListener('click', () => {
  ED.questions.push(blankQ()); renderQuestions();
  const cards = document.querySelectorAll('.q-card');
  cards[cards.length - 1].scrollIntoView({ behavior: 'smooth', block: 'center' });
  cards[cards.length - 1].querySelector('textarea').focus({ preventScroll: true });
});

// ---- Paste questions ----
function parsePasted(text) {
  const out = []; let cur = null;
  for (let raw of text.split(/\r?\n/)) {
    const line = raw.trim(); if (!line) continue;
    const opt = line.match(/^(\*?)\s*([A-Fa-f])[\)\.:]\s*(\*?)\s*(.+)$/);
    const qm = line.match(/^\d+\s*[\.\)]\s*(.+)$/);
    if (opt && cur) {
      if (opt[1] || opt[3] || /\*\s*$/.test(opt[4])) cur.correct = cur.options.length;
      cur.options.push(opt[4].replace(/\s*\*\s*$/, '').trim());
    } else if (qm) {
      cur = { id: null, text: qm[1], options: [], correct: 0, points: 1 }; out.push(cur);
    } else if (cur && !cur.options.length) {
      cur.text += '\n' + line;                    // question text over several lines
    }
  }
  return out.filter(q => q.options.length >= 2).map(q => ({ ...q, options: q.options.slice(0, 6) }));
}
$('pasteBtn').addEventListener('click', () => { $('pasteText').value = ''; $('pastePreview').textContent = ''; $('pasteDlg').showModal(); });
$('pasteText').addEventListener('input', () => {
  const qs = parsePasted($('pasteText').value);
  $('pastePreview').textContent = qs.length ? t('n_found', { n: qs.length }) : '';
});
$('pasteForm').addEventListener('submit', (e) => {
  if (e.submitter?.value !== 'save') return;
  const qs = parsePasted($('pasteText').value);
  if (!qs.length) { e.preventDefault(); return toast(t('none_found'), 'err'); }
  // replace a single empty starter question
  if (ED.questions.length === 1 && !ED.questions[0].text && !ED.questions[0].options.some(Boolean)) ED.questions = [];
  ED.questions.push(...qs);
  renderQuestions();
  toast(t('n_added', { n: qs.length }));
});

// ---- Save ----
function validate() {
  if (!$('qTitle').value.trim()) { $('qTitle').focus(); return t('v_title'); }
  const o = $('qOpens').value, c = $('qCloses').value;
  if (o && c && new Date(c) <= new Date(o)) return t('v_dates');
  for (let i = 0; i < ED.questions.length; i++) {
    const q = ED.questions[i];
    if (!q.text.trim()) return t('v_qtext', { n: i + 1 });
    const filled = q.options.filter(x => x.trim()).length;
    if (filled < 2) return t('v_2ans', { n: i + 1 });
    if (!q.options[q.correct]?.trim()) return t('v_correct', { n: i + 1 });
  }
  return null;
}

async function save(publish) {
  const problem = validate();
  if (problem) return toast(problem, 'err');
  const btns = [$('publishBtn'), $('saveDraftBtn')]; btns.forEach(b => b.disabled = true);
  try {
    const row = {
      title: $('qTitle').value.trim(), subject: $('qSubject').value.trim() || null,
      class_name: $('qClass').value || null, time_limit_min: +$('qLimit').value || null,
      opens_at: fromLocalInput($('qOpens').value), closes_at: fromLocalInput($('qCloses').value),
      description: $('qDesc').value.trim() || null, show_score: $('qShow').checked, published: publish
    };
    if (ED.id) {
      const { error } = await sb.from('quizzes').update(row).eq('id', ED.id);
      if (error) throw error;
    } else {
      const { data, error } = await sb.from('quizzes').insert(row).select('id').single();
      if (error) throw error;
      ED.id = data.id;
    }
    // questions: update existing, insert new, delete removed (keeps ids stable for submitted answers)
    const keep = [];
    for (let i = 0; i < ED.questions.length; i++) {
      const q = ED.questions[i];
      // drop empty answers, keep the correct one pointing at the same text
      const correctText = q.options[q.correct];
      const options = q.options.map(x => x.trim()).filter(Boolean);
      const qrow = { quiz_id: ED.id, position: i, text: q.text.trim(), options,
        correct_index: Math.max(0, options.indexOf(correctText.trim())), points: +q.points || 0 };
      if (q.id) {
        const { error } = await sb.from('quiz_questions').update(qrow).eq('id', q.id);
        if (error) throw error;
        keep.push(q.id);
      } else {
        const { data, error } = await sb.from('quiz_questions').insert(qrow).select('id').single();
        if (error) throw error;
        q.id = data.id; keep.push(data.id);
      }
      q.options = options; q.correct = qrow.correct_index;
    }
    const removed = ED.dbIds.filter(id => !keep.includes(id));
    if (removed.length) {
      const { error } = await sb.from('quiz_questions').delete().in('id', removed);
      if (error) throw error;
    }
    ED.dbIds = keep; ED.published = publish;
    $('editTitle').textContent = row.title;
    $('deleteQuizBtn').hidden = false;
    if (location.hash !== '#edit/' + ED.id) history.replaceState(null, '', '#edit/' + ED.id);
    updateButtons(); renderQuestions();
    toast(t(publish ? 'pub_ok' : 'draft_ok'));
  } catch (err) {
    toast(niceError(err), 'err');
  } finally {
    btns.forEach(b => b.disabled = false);
  }
}
$('publishBtn').addEventListener('click', () => save(true));
$('saveDraftBtn').addEventListener('click', () => save(false));
$('deleteQuizBtn').addEventListener('click', async () => {
  if (!confirm(t('confirm_del_quiz'))) return;
  const { error } = await sb.from('quizzes').delete().eq('id', ED.id);
  if (error) return toast(niceError(error), 'err');
  toast(t('quiz_deleted')); location.hash = '';
});

/* =====================================================================
   TEACHER: RESULTS
   ===================================================================== */
async function openResults(id) {
  show('tResults');
  $('resStats').innerHTML = '<div class="card skel"></div><div class="card skel"></div><div class="card skel"></div><div class="card skel"></div>';
  const [qr, qq, at] = await Promise.all([
    sb.from('quizzes').select('*').eq('id', id).single(),
    sb.from('quiz_questions').select('*').eq('quiz_id', id).order('position'),
    sb.from('quiz_attempts').select('*').eq('quiz_id', id)
  ]);
  if (qr.error) { toast(niceError(qr.error), 'err'); location.hash = ''; return; }
  RES = { quiz: qr.data, questions: qq.data || [], attempts: at.data || [] };
  renderResults();
}

function renderResults() {
  const { quiz, questions, attempts } = RES;
  const subs = attempts.filter(a => a.submitted_at);
  const going = attempts.filter(a => !a.submitted_at);
  const [, label] = quizState(quiz);
  $('resTitle').textContent = quiz.title;
  $('resSub').textContent = [quiz.subject, quiz.class_name || t('all_students'), label].filter(Boolean).join(' · ');
  $('editFromRes').onclick = () => location.hash = '#edit/' + quiz.id;

  const ps = subs.map(a => pct(a.score, a.max_score));
  const avg = ps.length ? Math.round(ps.reduce((a, b) => a + b, 0) / ps.length) : null;
  const classStudents = PROFILES.filter(p => p.role === 'student' && (!quiz.class_name || p.class_name === quiz.class_name));
  const notTaken = classStudents.filter(p => !attempts.some(a => a.student_id === p.id));
  const tile = (ic, color, k, v) => `<div class="card stat"><div class="ic ${color}">${icon(ic, 22)}</div><div><div class="k">${esc(k)}</div><div class="v">${v}</div></div></div>`;
  $('resStats').innerHTML =
    tile('check', 'green', t('submitted'), `${subs.length}<small> / ${classStudents.length}</small>`) +
    tile('chart', '', t('Average'), avg == null ? '—' : avg + '%') +
    tile('award', 'gold', t('highest'), ps.length ? Math.max(...ps) + '%' : '—') +
    tile('clock', going.length ? 'red' : '', t('in_progress'), going.length);

  const rows = [...attempts].sort((a, b) => (b.score ?? -1) - (a.score ?? -1));
  $('resRows').innerHTML = rows.length ? rows.map(a => {
    const p = profileOf(a.student_id);
    const mins = a.submitted_at ? Math.round((new Date(a.submitted_at) - new Date(a.started_at)) / 1000) : null;
    const pc = pct(a.score, a.max_score);
    return `<tr>
      <td><div class="person"><span class="avatar sm">${esc(initials(p.full_name))}</span><div><b>${esc(p.full_name || '—')}</b><small>${esc(p.class_name || '')}</small></div></div></td>
      <td>${a.submitted_at ? `<b>${a.score}/${a.max_score}</b> <span class="muted small">${pc}%</span>
        <div class="meter" style="width:90px"><i style="width:${pc}%;background:${pc >= 70 ? 'var(--green)' : pc >= 40 ? 'var(--gold)' : 'var(--red)'}"></i></div>` : `<span class="badge in_progress">${esc(t('in_progress'))}</span>`}</td>
      <td class="small">${mins == null ? '—' : Math.floor(mins / 60) + ':' + String(mins % 60).padStart(2, '0')}</td>
      <td class="small">${a.submitted_at ? fmtDateTime(a.submitted_at) : esc(t('started_x', { x: fmtDateTime(a.started_at) }))}${a.late ? ` <span class="badge rejected">${esc(t('late'))}</span>` : ''}</td>
      <td style="text-align:right"><button class="btn sm danger" data-reset="${a.id}" title="${esc(t('reset_title'))}">${esc(t('reset'))}</button></td>
    </tr>`;
  }).join('') : `<tr><td colspan="5">${emptyState('users', t('nobody_yet'))}</td></tr>`;

  $('notTaken').innerHTML = notTaken.length
    ? `<div class="not-taken"><b>${esc(t('not_started', { n: notTaken.length }))}</b> ${notTaken.map(p => esc(p.full_name)).join(', ')}</div>` : '';

  // question analysis
  const stats = questions.map((q, i) => {
    const answered = subs.filter(a => a.answers && a.answers[q.id] != null);
    const right = subs.filter(a => a.answers && +a.answers[q.id] === q.correct_index).length;
    const wrongCounts = {};
    answered.forEach(a => { const c = +a.answers[q.id]; if (c !== q.correct_index) wrongCounts[c] = (wrongCounts[c] || 0) + 1; });
    const common = Object.entries(wrongCounts).sort((a, b) => b[1] - a[1])[0];
    return { i, q, rate: subs.length ? Math.round(right / subs.length * 100) : null, common };
  }).sort((a, b) => (a.rate ?? 101) - (b.rate ?? 101));
  $('qStats').innerHTML = questions.length ? stats.map(s => `
    <div class="qstat">
      <div class="row-between"><span><b>Q${s.i + 1}.</b> ${esc(s.q.text.length > 90 ? s.q.text.slice(0, 90) + '…' : s.q.text)}</span>
        <b class="${s.rate != null && s.rate < 50 ? 'due' : ''}">${s.rate == null ? '—' : s.rate + '%'}</b></div>
      <div class="meter"><i style="width:${s.rate || 0}%;background:${s.rate >= 70 ? 'var(--green)' : s.rate >= 40 ? 'var(--gold)' : 'var(--red)'}"></i></div>
      <div class="muted small">${esc(t('correct_lbl'))}: ${LETTERS[s.q.correct_index]}) ${esc(s.q.options[s.q.correct_index])}${s.common ? ` · ${esc(t('common_mistake'))}: ${LETTERS[s.common[0]]}) ${esc(s.q.options[s.common[0]] ?? '')} (${s.common[1]})` : ''}</div>
    </div>`).join('') : emptyState('quiz', t('no_questions'));
}
const profileOf = (id) => PROFILES.find(p => p.id === id) || {};

$('resRows').addEventListener('click', async (e) => {
  const id = e.target.closest('[data-reset]')?.dataset.reset; if (!id) return;
  if (!confirm(t('confirm_reset'))) return;
  const { error } = await sb.from('quiz_attempts').delete().eq('id', id);
  if (error) return toast(niceError(error), 'err');
  toast(t('reset_ok')); openResults(RES.quiz.id);
});

$('csvBtn').addEventListener('click', () => {
  const { quiz, questions, attempts } = RES;
  const cell = (v) => '"' + String(v ?? '').replace(/"/g, '""') + '"';
  const head = [t('student'), t('class'), t('score'), 'Max', '%', t('submitted'), t('late'), ...questions.map((q, i) => 'Q' + (i + 1))];
  const lines = [head.map(cell).join(',')];
  attempts.filter(a => a.submitted_at).forEach(a => {
    const p = profileOf(a.student_id);
    lines.push([p.full_name, p.class_name, a.score, a.max_score, pct(a.score, a.max_score), fmtDateTime(a.submitted_at), a.late ? '✓' : '',
      ...questions.map(q => { const c = a.answers?.[q.id]; return c == null ? '' : LETTERS[c] + (+c === q.correct_index ? ' ✓' : ''); })].map(cell).join(','));
  });
  const blob = new Blob(['﻿' + lines.join('\n')], { type: 'text/csv;charset=utf-8' });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = quiz.title.replace(/[^\w\- ]+/g, '').trim() + ' — ' + t('results') + '.csv';
  a.click();
});
