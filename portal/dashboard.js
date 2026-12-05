const STEP_KEYS = ['st_planning', 'st_in_progress', 'st_submitted', 'step_decision'];
const STEP_INDEX = { planning: 0, in_progress: 1, submitted: 2, accepted: 3, rejected: 3, waitlisted: 3 };
const OPEN = (s) => !['submitted', 'accepted', 'rejected', 'waitlisted'].includes(s);
const $ = (id) => document.getElementById(id);

function stepper(status) {
  const at = STEP_INDEX[status] ?? 0;
  return '<div class="steps">' + STEP_KEYS.map((key, i) => {
    let cls = i <= at ? 'done' : '';
    if (i === 3 && at === 3) cls += ' ' + status;
    const text = i === 3 && at === 3 ? STATUS_LABELS[status] : t(key);
    return `<div class="${cls}">${esc(text)}</div>`;
  }).join('') + '</div>';
}

function statTile(iconName, color, label, value, extra = '', href = '') {
  const tag = href ? 'a' : 'div';
  return `<${tag} class="card stat" ${href ? `href="${href}" style="text-decoration:none;color:inherit"` : ''}><div class="ic ${color}">${icon(iconName, 22)}</div>
    <div style="flex:1"><div class="k">${esc(label)}</div><div class="v">${value}</div>${extra}</div></${tag}>`;
}
const meter = (p) => `<div class="meter"><i style="width:${Math.max(0, Math.min(100, p))}%"></i></div>`;

/* ---------- Not approved yet ---------- */
function waiting(me) {
  const blocked = me.profile.role === 'blocked';
  const box = $('waitView');
  box.hidden = false;
  box.innerHTML = `<div class="card wait">
    <div class="big">${icon(blocked ? 'lock' : 'clock', 34)}</div>
    <h1>${esc(t(blocked ? 'blocked_h' : 'wait_h'))}</h1>
    <p>${esc(blocked ? t('blocked_p') : t('wait_p', { n: me.profile.full_name || me.user.email }))}</p>
    ${blocked ? '' : `<p class="small">${esc(t('wait_tip'))}</p>
      <button class="btn" onclick="location.reload()" style="margin-top:8px">${icon('check', 17)} ${esc(t('check_again'))}</button>`}
  </div>`;
}

// "Coming up" row: date box + title + small line, links to the item
function upcomingRow(item) {
  const d = item.due ? new Date(item.due) : null;
  const left = d ? daysLeft(toLocalInput(item.due).slice(0, 10)) : null;
  return `<li><a href="${item.href}" class="up-row">
    <div class="dl-date">${d ? `<b>${d.getDate()}</b><small>${esc(monShort(d.getMonth()))}</small>` : icon(item.icon, 20)}</div>
    <div style="flex:1;min-width:0"><b>${esc(item.title)}</b><div class="muted small">${icon(item.icon, 13)} ${esc(item.kind)}${item.extra ? ' · ' + esc(item.extra) : ''}</div></div>
    ${left != null && left >= 0 ? `<span class="${left <= 2 ? 'due' : 'muted'} small">${esc(left === 0 ? t('today') : t('n_days', { n: left }))}</span>` : ''}
  </a></li>`;
}

(async () => {
  const me = await getMe();
  if (!me) return location.replace('index.html');
  const p = me.profile;
  fillUser(p, me.user);
  if (!isMember(p)) return waiting(me);

  $('nav').innerHTML = navHtml('dashboard', p);
  $('nav').hidden = false;
  $('mainView').hidden = false;
  $('greet').textContent = greeting() + ',';
  $('hello').textContent = p.full_name || me.user.email;
  $('sub').innerHTML =
    (p.class_name ? `<span>${icon('users', 16)} ${esc(t('class_n', { c: p.class_name }))}</span>` : '') +
    `<span>${icon('calendar', 16)} ${esc(fmtLongToday())}</span>`;

  const student = p.role === 'student';
  const now = Date.now();
  if (!LEARNING_ON()) return simpleDashboard(p);
  const [annRes, lessonRes, asgRes, subRes, quizRes, appRes, pendRes] = await Promise.all([
    sb.from('announcements').select('*').order('created_at', { ascending: false }).limit(10),
    sb.from('lessons').select('id', { count: 'exact', head: true }).eq('published', true),
    sb.from('assignments').select('id, title, subject, due_at, allow_late, published, created_by, max_points'),
    sb.from('submissions').select('assignment_id, points, graded_at'),
    student ? sb.rpc('student_quizzes') : sb.from('quizzes').select('id, published, created_by, closes_at'),
    FEATURES.applications ? sb.from('applications').select('*').eq('student_id', me.user.id).order('deadline', { ascending: true, nullsFirst: false }) : Promise.resolve({ data: [] }),
    p.role === 'admin' ? sb.from('profiles').select('id', { count: 'exact', head: true }).eq('role', 'pending') : Promise.resolve({ count: 0 })
  ]);
  const asg = asgRes.data || [], subs = subRes.data || [], quizzes = quizRes.data || [], ann = annRes.data || [];
  const upcoming = [];

  if (student) {
    // ---------- student ----------
    const handed = new Set(subs.map(x => x.assignment_id));
    const hwTodo = asg.filter(a => !handed.has(a.id) && (!a.due_at || a.allow_late || new Date(a.due_at) > now));
    const qTodo = quizzes.filter(q => !q.submitted_at && (!q.opens_at || new Date(q.opens_at) <= now) && (!q.closes_at || new Date(q.closes_at) > now));
    const graded = subs.filter(x => x.graded_at && x.points != null);
    const pctList = graded.map(x => { const a = asg.find(y => y.id === x.assignment_id); return a ? x.points / a.max_points * 100 : null; }).filter(v => v != null);
    const avg = pctList.length ? Math.round(pctList.reduce((s, v) => s + v, 0) / pctList.length) : null;

    let tiles = statTile('edit', hwTodo.length ? 'red' : 'green', t('homework'), hwTodo.length, `<div class="small muted">${esc(t('f_todo'))}</div>`, 'homework.html') +
      statTile('quiz', qTodo.length ? 'gold' : 'green', t('quizzes'), qTodo.length, `<div class="small muted">${esc(t('f_todo'))}</div>`, 'quizzes.html') +
      statTile('star', 'green', t('avg_grade'), avg == null ? '—' : avg + '%', avg == null ? '' : meter(avg), 'homework.html') +
      statTile('book', '', t('lessons'), lessonRes.count ?? 0, '', 'learn.html');
    if (FEATURES.scores) {
      tiles = statTile('award', 'gold', 'SAT', p.sat_score ? `${p.sat_score}<small> / 1600</small>` : '—', p.sat_score ? meter(p.sat_score / 16) : '') +
        statTile('globe', 'green', 'IELTS', p.ielts_score ? `${Number(p.ielts_score).toFixed(1)}<small> / 9.0</small>` : '—', p.ielts_score ? meter(p.ielts_score / 9 * 100) : '') + tiles;
    }
    $('stats').innerHTML = tiles;

    hwTodo.forEach(a => upcoming.push({ due: a.due_at, title: a.title, kind: t('homework'), extra: a.subject, icon: 'edit', href: 'homework.html#hw/' + a.id }));
    qTodo.forEach(q => upcoming.push({ due: q.closes_at, title: q.title, kind: t('quizzes'), extra: q.subject, icon: 'quiz', href: 'take.html?id=' + q.id }));
  } else {
    // ---------- teacher / admin ----------
    const mine = (x) => x.created_by === me.user.id || p.role === 'admin';
    const myHw = asg.filter(mine);
    const toGrade = subs.filter(x => !x.graded_at && myHw.some(a => a.id === x.assignment_id)).length;
    const activeHw = myHw.filter(a => a.published && (!a.due_at || new Date(a.due_at) > now)).length;
    const myQuiz = quizzes.filter(q => mine(q) && q.published && (!q.closes_at || new Date(q.closes_at) > now)).length;
    $('stats').innerHTML =
      statTile('check', toGrade ? 'red' : 'green', t('to_grade'), toGrade, '', 'homework.html') +
      statTile('edit', '', t('homework'), activeHw, `<div class="small muted">${esc(t('q_open'))}</div>`, 'homework.html') +
      statTile('quiz', 'gold', t('quizzes'), myQuiz, `<div class="small muted">${esc(t('q_open'))}</div>`, 'quizzes.html') +
      (p.role === 'admin'
        ? statTile('users', pendRes.count ? 'red' : '', t('pending_tile'), pendRes.count ?? 0, '', 'admin.html#students')
        : statTile('book', '', t('lessons'), lessonRes.count ?? 0, '', 'learn.html'));
    myHw.filter(a => a.published && a.due_at && new Date(a.due_at) > now).forEach(a => {
      const n = subs.filter(x => x.assignment_id === a.id).length;
      upcoming.push({ due: a.due_at, title: a.title, kind: t('homework'), extra: `${t('handed_in')}: ${n}`, icon: 'edit', href: 'homework.html#check/' + a.id });
    });
  }

  upcoming.sort((a, b) => (a.due ? new Date(a.due) : Infinity) - (b.due ? new Date(b.due) : Infinity));
  $('upcoming').innerHTML = upcoming.length ? upcoming.slice(0, 8).map(upcomingRow).join('')
    : '<li style="border:0;padding:0">' + emptyState('check', t('nothing_due')) + '</li>';

  // Hero box: the next thing due
  const next = upcoming.find(u => u.due && new Date(u.due) > now);
  if (next) {
    const d = daysLeft(toLocalInput(next.due).slice(0, 10));
    const box = $('nextDl');
    box.hidden = false;
    box.classList.toggle('urgent', d <= 2);
    box.innerHTML = `<div class="k">${esc(t('next_deadline'))}</div>
      <div class="n">${d <= 0 ? esc(t('Today')) : `${d} <small>${esc(t('n_days', { n: '' }).trim())}</small>`}</div>
      <div class="u">${esc(next.title)}</div><div class="small" style="color:#5a6c74">${esc(next.kind)} · ${fmtDateTime(next.due)}</div>`;
  }

  // Announcements
  $('announcements').innerHTML = ann.length
    ? ann.map(a => {
        const isNew = (Date.now() - new Date(a.created_at)) < 3 * 864e5;
        return `<li><h3>${esc(a.title)}${isNew ? `<span class="badge new">${esc(t('new'))}</span>` : ''}</h3>
          <div class="d">${fmtDate(a.created_at)}</div>${a.body ? `<p>${esc(a.body)}</p>` : ''}</li>`;
      }).join('')
    : '<li style="border:0;padding:0;margin:0">' + emptyState('megaphone', t('no_announcements')) + '</li>';

  // University applications (hidden while FEATURES.applications is false)
  if (FEATURES.applications && student) {
    const apps = appRes.data || [];
    $('appsCard').hidden = false;
    $('appCount').textContent = t('n_unis', { n: apps.length });
    $('apps').innerHTML = apps.length ? apps.map(a => {
      const d = daysLeft(a.deadline);
      const soon = d !== null && d >= 0 && d <= 14 && OPEN(a.status);
      return `<article class="app"><div class="app-top"><div><h3>${esc(a.university)}</h3>
        <div class="meta">${a.country ? `<span>${icon('pin', 14)} ${esc(a.country)}</span>` : ''}${a.program ? `<span>${icon('book', 14)} ${esc(a.program)}</span>` : ''}
        <span>${icon('calendar', 14)} ${fmtDate(a.deadline)}${soon ? ` <b class="due">· ${esc(daysText(d))}</b>` : ''}</span></div></div>
        <span class="badge ${esc(a.status)}">${esc(STATUS_LABELS[a.status] || a.status)}</span></div>
        ${stepper(a.status)}${a.notes ? `<div class="note">${esc(a.notes)}</div>` : ''}</article>`;
    }).join('') : emptyState('grad', t('no_apps_student'));
  }
})();

/* ---------- Only announcements (learning features switched off) ---------- */
async function simpleDashboard(p) {
  $('stats').hidden = true;
  $('upcoming').closest('section').hidden = true;
  const grid = $('announcements').closest('.grid');
  grid.classList.remove('cols-main');
  if (isStaff(p)) {
    // Shortcuts to the parts of the portal that are switched on
    const [stu, ev, pend, th] = await Promise.all([
      FEATURES.students ? sb.from('students').select('id', { count: 'exact', head: true }).eq('status', 'studying') : Promise.resolve({}),
      sb.from('events').select('id', { count: 'exact', head: true }).eq('status', 'open'),
      p.role === 'admin' ? sb.from('profiles').select('id', { count: 'exact', head: true }).eq('role', 'pending') : Promise.resolve({}),
      FEATURES.forum ? sb.from('forum_threads').select('id', { count: 'exact', head: true }).eq('hidden', false) : Promise.resolve({})
    ]);
    let tiles = '';
    if (FEATURES.students) tiles += statTile('users', '', t('students'), stu.count ?? '—', '', 'students.html');
    tiles += statTile('calendar', 'gold', t('events_open'), ev.count ?? '—', '', 'admin.html#events');
    if (p.role === 'admin') tiles += statTile('check', pend.count ? 'red' : 'green', t('pending_tile'), pend.count ?? 0, '', 'admin.html#students');
    if (FEATURES.forum) tiles += statTile('chat', '', t('forum'), th.count ?? '—', '', 'forum.html');
    $('stats').hidden = false;
    $('stats').innerHTML = tiles;
  }
  const { data } = await sb.from('announcements').select('*').order('created_at', { ascending: false }).limit(20);
  const ann = data || [];
  $('announcements').innerHTML = ann.length
    ? ann.map(a => {
        const isNew = (Date.now() - new Date(a.created_at)) < 3 * 864e5;
        return `<li><h3>${esc(a.title)}${isNew ? `<span class="badge new">${esc(t('new'))}</span>` : ''}</h3>
          <div class="d">${fmtDate(a.created_at)}</div>${a.body ? `<p>${esc(a.body)}</p>` : ''}</li>`;
      }).join('')
    : '<li style="border:0;padding:0;margin:0">' + emptyState('megaphone', t('no_announcements')) + '</li>';
}
