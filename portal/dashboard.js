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
  // signed in with Google: no role/class asked yet → finish registration once (sql/56 reg_complete)
  if (!blocked && !me.profile.requested_role && typeof prNamePicker === 'function') return finishReg(me);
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

// >>> greetName (tested in tests/unit/greet_test.js)
// The name to greet somebody by. Names are written in both orders in the portal ("Given Surname" and "Surname Given"),
// so the place of a word says nothing: the surname and the father's name are found by their endings and left out.
// Exactly one word left = the given name; otherwise the full name (polite in every case).
function greetName(full) {
  const words = String(full || '').trim().split(/\s+/).filter(Boolean);
  if (words.length < 2) return words[0] || '';
  const SON = /^(uli|ulı|ulu|ogli|o['‘’ʻ`]?g['‘’ʻ`]?li|qizi|qızı|kizi|kyzy|улы|ұлы|углы|угли|ўғли|оглы|кызы|қызы|қизи|кизи)$/i;
  const FATHER = /(vich|vna|вич|вна)$/i;
  const SURNAME = /(ov|ova|ev|eva|ов|ова|ев|ева)$/i;
  const keep = [];
  words.forEach(w => {
    if (SON.test(w)) { keep.pop(); return; }          // "Bahadir uli": the word before it is the father's name
    if (FATHER.test(w) || SURNAME.test(w)) return;
    keep.push(w);
  });
  return keep.length === 1 ? keep[0] : words.join(' ');
}
// <<< greetName

/* ---------- First weeks: three quick steps, hidden for good when closed (per account, this browser) ---------- */
function welcomeCard(p, user) {
  const key = 'kq-welcome-' + user.id;
  try { if (localStorage.getItem(key)) return; } catch { return; }
  if (Date.now() - new Date(user.created_at || 0) > 30 * 86400000) return;   // only for new accounts
  const steps = p.role === 'student'
    ? [['profile.html', 'pr_wel_photo'], ['student.html', 'pr_wel_record'], FEATURES.counsel ? ['counsel.html', 'pr_wel_counsel'] : ['library.html', 'pr_wel_library']]
    : [['profile.html', 'pr_wel_photo'], ['profile.html#notify', 'pr_wel_tg'], ['students.html', 'pr_wel_class']];
  // each step that was opened gets a tick; when all are done the card folds away by itself
  const seenKey = key + '-steps';
  let seen = []; try { seen = JSON.parse(localStorage.getItem(seenKey) || '[]') || []; } catch {}
  if (steps.every(([, k]) => seen.includes(k))) { try { localStorage.setItem(key, '1'); } catch {} return; }
  const box = document.createElement('div');
  box.className = 'card pr-wel';
  box.innerHTML = `<h2 style="font-size:19px;margin:0">${esc(t('pr_wel_h', { n: greetName(p.full_name) }))}</h2>
    <p class="muted" style="margin:6px 0 0">${esc(t('pr_wel_p'))}</p>
    <ol>${steps.map(([href, k], i) => `<li${seen.includes(k) ? ' class="done"' : ''}><a href="${href}" data-k="${k}"><b>${seen.includes(k) ? icon('check', 14) : i + 1}</b><span>${esc(t(k))}</span>${icon('arrowRight', 16)}</a></li>`).join('')}</ol>
    <button type="button" class="btn sm ghost" id="welClose">${icon('check', 15)} ${esc(t('pr_wel_close'))}</button>`;
  box.querySelectorAll('a[data-k]').forEach(a => a.addEventListener('click', () => {
    if (!seen.includes(a.dataset.k)) seen.push(a.dataset.k);
    try { localStorage.setItem(seenKey, JSON.stringify(seen)); } catch {}
  }));
  // inside the lifted column, after the "today" cards (waiting work, new grades, lessons, homework come first)
  const stats = $('stats');
  if (stats) { box.classList.add('mt'); stats.before(box); } else $('mainView').prepend(box);
  $('welClose').onclick = () => { try { localStorage.setItem(key, '1'); } catch {} box.remove(); };
}

function finishReg(me) {
  const box = $('waitView');
  box.hidden = false;
  box.innerHTML = `<div class="card pr-fin"><h1 style="font-size:22px">${esc(t('pr_fin_h'))}</h1>
    <p class="muted">${esc(t('pr_fin_p'))}</p>
    <p class="pr-other"><a href="dtm.html">${esc(t('pr_fin_other'))}</a></p>
    <form id="finForm" novalidate>
      <div><label for="fCode">${esc(t('pr_code'))}</label>
        <input id="fCode" autocomplete="off" autocapitalize="off" spellcheck="false" maxlength="40">
        <div class="hint">${esc(t('pr_code_hint'))}</div><div class="err" id="fCodeBad" hidden>${esc(t('pr_code_bad'))}</div></div>
      <div class="seg">
        <label><input type="radio" name="frole" value="student" checked><span class="pill">${icon('grad', 18)}<span>${esc(t('student'))}</span></span></label>
        <label><input type="radio" name="frole" value="teacher"><span class="pill">${icon('book', 18)}<span>${esc(t('teacher'))}</span></span></label>
      </div>
      <div id="fClassBox"><label for="fCls">${esc(t('class'))}</label>
        <select id="fCls"><option value="">${esc(t('choose_class'))}</option>${CLASSES.map(c => `<option>${c}</option>`).join('')}</select></div>
      <div data-pr-pickbox hidden><label for="fPick">${esc(t('pr_pick_name'))}</label><select id="fPick"></select>
        <div class="hint" id="fHint" hidden>${esc(t('pr_pick_hint'))}</div><div class="pr-taken" hidden>${esc(t('pr_taken_hint'))}</div></div>
      <div id="fNameBox"><label for="fName">${esc(t('full_name'))}</label>
        <input id="fName" maxlength="100" value="${esc(me.profile.full_name && !me.profile.full_name.includes('@') ? me.profile.full_name : '')}" placeholder="${esc(t('full_name_ph'))}"></div>
      <div class="err" id="fErr" hidden></div>
      <button class="btn" id="fBtn" style="padding:13px;font-size:16px">${esc(t('pr_fin_btn'))}</button>
    </form></div>`;
  const role = () => box.querySelector('input[name=frole]:checked').value;
  prAddGradYears($('fCls'));
  const codeBox = prMountCode($('fCode'), $('fCodeBad'));
  const picker = prNamePicker({ cls: $('fCls'), pick: $('fPick'), typedBox: $('fNameBox'), typed: $('fName'),
    hint: $('fHint'), isStudent: () => role() === 'student', code: () => $('fCode').value.trim(), ready: () => codeBox.check() });
  $('fCode').addEventListener('change', async () => { if (await codeBox.check()) picker.reload(); });
  box.querySelectorAll('input[name=frole]').forEach(r => r.addEventListener('change', () => {
    $('fClassBox').hidden = role() === 'teacher'; picker.show();
  }));
  $('finForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    const err = $('fErr'); showError(err, '');
    if (!(await codeBox.check())) { $('fCode').focus(); return showError(err, $('fCodeBad').textContent); }
    if (role() === 'student' && !$('fCls').value) return showError(err, t('need_class'));
    const who = picker.pick();
    if (who.missing) return showError(err, t('pr_need_name'));
    if ((who.name || '').length < 3) { $('fName').focus(); return showError(err, t('full_name') + '?'); }
    const btn = $('fBtn'); btn.disabled = true;
    const { error } = await sb.rpc('reg_complete', { p_role: role(), p_class: role() === 'student' ? $('fCls').value : null,
      p_student: who.id || null, p_name: who.name, p_phone: null, p_code: $('fCode').value.trim() });
    btn.disabled = false;
    if (error) return showError(err, niceError(error));
    location.reload();
  });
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
  if (me.user.user_metadata?.pw_temp) return location.replace('reset.html');   // admin's temporary password
  const p = me.profile;
  fillUser(p, me.user);
  if (p.role === 'guest' || (p.role === 'pending' && me.user.user_metadata?.gx_school)) { location.replace('dtm.html'); return; }   // a teacher of another school: DTM tests only (sql/116)
  if (p.role === 'parent' || (p.role === 'pending' && me.user.user_metadata?.kq_parent)) { location.replace('parent.html'); return; }   // parents: own children only (sql/147)
  if (!isMember(p)) return waiting(me);

  $('nav').innerHTML = navHtml('dashboard', p);
  if (p.role === 'admin') $('newAnn').hidden = false;
  $('nav').hidden = false;
  $('mainView').hidden = false;
  welcomeCard(p, me.user);
  $('greet').textContent = greeting() + ',';
  $('hello').textContent = p.full_name || me.user.email;
  $('sub').innerHTML =
    (p.class_name ? `<span>${icon('users', 16)} ${esc(t('class_n', { c: p.class_name }))}</span>` : '') +
    `<span>${icon('calendar', 16)} ${esc(fmtLongToday())}</span>`;

  const student = p.role === 'student';
  const now = Date.now();
  if (isStaff(p)) tasksCard(p).catch(e => console.warn('tasks card', e));
  if (isStaff(p) && FEATURES.universities) uniCard().catch(e => console.warn('universities card', e));
  if (isStaff(p)) quickActions(p).catch(e => console.warn('quick actions', e));
  try { waitCard(p); } catch (e) { console.warn('waiting card', e); }
  if (!LEARNING_ON()) return simpleDashboard(p);
  const [annRes, lessonRes, appRes, pendRes] = await Promise.all([
    sb.from('announcements').select('*').order('created_at', { ascending: false }).limit(10),
    sb.from('lessons').select('id', { count: 'exact', head: true }).eq('published', true),
    FEATURES.applications ? sb.from('applications').select('*').eq('student_id', me.user.id).order('deadline', { ascending: true, nullsFirst: false }) : Promise.resolve({ data: [] }),
    p.role === 'admin' ? sb.from('profiles').select('id', { count: 'exact', head: true }).eq('role', 'pending') : Promise.resolve({ count: 0 })
  ]);
  const ann = annRes.data || [];
  const upcoming = [];

  let tiles = statTile('book', '', t('lessons'), lessonRes.count ?? 0, '', 'learn.html');
  if (student && FEATURES.scores) {
    tiles = statTile('award', 'gold', 'SAT', p.sat_score ? `${p.sat_score}<small> / 1600</small>` : '—', p.sat_score ? meter(p.sat_score / 16) : '') +
      statTile('globe', 'green', 'IELTS', p.ielts_score ? `${Number(p.ielts_score).toFixed(1)}<small> / 9.0</small>` : '—', p.ielts_score ? meter(p.ielts_score / 9 * 100) : '') + tiles;
  }
  if (p.role === 'admin') tiles += statTile('users', pendRes.count ? 'red' : '', t('pending_tile'), pendRes.count ?? 0, '', 'admin.html#students');
  $('stats').innerHTML = tiles;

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

/* ---------- "Waiting for you": the menu numbers (sql/95 menu_counts) as one list at the top (staff only) ---------- */
// Reads MENU_N from config.js; drawn again whenever menuCounts() has read the numbers (event kq-menu-n).
function waitCard(p) {
  const box = $('waitCard');
  if (!box || !isStaff(p)) return;
  const draw = () => {
    const rows = Object.entries(MENU_AT).map(([href, key]) => {
      const n = +(MENU_N[key] || 0);
      const a = document.querySelector(`#nav a[href="${href}"]`);
      return n > 0 && a ? { href, n, key, label: a.querySelector('span')?.textContent.trim() || href, svg: a.querySelector('svg')?.outerHTML || '' } : null;
    }).filter(Boolean).sort((a, b) => (a.key === 'tests') - (b.key === 'tests') || b.n - a.n);   // the long pile of test questions last
    const total = rows.reduce((s, r) => s + r.n, 0);
    box.classList.toggle('dwt-none', !rows.length);
    box.innerHTML = `<div class="card-h"><h2><span class="ic">${icon(rows.length ? 'bell' : 'check', 18)}</span> ${esc(t('dwt_h'))}</h2>${rows.length ? `<span class="badge">${total > 999 ? '999+' : total}</span>` : ''}</div>` +
      (rows.length ? `<ul class="dwt-list">${rows.map(r => `<li><a href="${r.href}"><span class="dwt-ic">${r.svg}</span><span class="dwt-t">${esc(r.label)}</span><b class="dwt-n">${r.n > 99 ? '99+' : r.n}</b>${icon('arrowRight', 15)}</a></li>`).join('')}</ul>`
        : `<p class="muted dwt-ok">${esc(t('dwt_none'))}</p>`);
    box.hidden = false;
  };
  draw();
  document.addEventListener('kq-menu-n', draw);
}

/* ---------- Only announcements (learning features switched off) ---------- */
async function simpleDashboard(p) {
  $('stats').hidden = true;
  $('upcoming').closest('section').hidden = true;
  const grid = $('announcements').closest('.grid');
  grid.classList.remove('cols-main');
  // Certificates + accounts (staff) or "My school" (student); the grid gets two columns once the card is filled
  (isStaff(p) ? staffSchoolCard(p) : p.role === 'student' ? studentSchoolCard() : Promise.resolve(false))
    .then(shown => { if (shown) { $('schoolCard').hidden = false; grid.classList.add('cols-main'); hydrateIcons(); } })
    .catch(e => console.warn('school card', e));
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
    tiles += statTile('calendar', 'gold', t('events_open'), ev.count ?? '—', '', p.role === 'admin' ? 'admin.html#events' : '');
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

/* ---------- Dashboard card: exam certificates + linked accounts (teachers, admin) ---------- */
const certKind = (ty) => /SAT/.test(ty || '') ? 'SAT' : /IELTS/.test(ty || '') ? 'IELTS' : /Chet tili/i.test(ty || '') ? t('sp_cert_lang') : t('sp_cert_nat');
async function staffSchoolCard(p) {
  if (!FEATURES.students) return false;
  const today = localDay();
  const soon = localDay(90);
  const [certs, exp, studying, linked] = await Promise.all([
    sb.from('student_exam_certificates').select('student_id').order('id').range(0, 4999),   // one small column: counted here
    sb.from('student_exam_certificates').select('id, subject, cert_type, valid_to, student_id, students(id, full_name, status)')
      .gte('valid_to', today).lte('valid_to', soon).order('valid_to').limit(40),
    sb.from('students').select('id', { count: 'exact', head: true }).eq('status', 'studying'),
    sb.from('students').select('id', { count: 'exact', head: true }).eq('status', 'studying').not('profile_id', 'is', null)
  ]);
  if (certs.error) return false;
  const all = certs.data || [];
  const nStu = new Set(all.map(c => c.student_id)).size;
  // only students still at school; one line per certificate
  const rows = (exp.data || []).filter(c => { const s = Array.isArray(c.students) ? c.students[0] : c.students; return s && s.status === 'studying'; });
  const list = rows.slice(0, 8).map(c => {
    const s = Array.isArray(c.students) ? c.students[0] : c.students;
    const d = daysLeft(c.valid_to);
    return `<li><a class="db-exp" href="student.html?id=${encodeURIComponent(s.id)}#ach">
      <span class="db-exp-d ${d <= 30 ? 'due' : ''}"><b>${new Date(c.valid_to).getDate()}</b><small>${esc(monShort(new Date(c.valid_to).getMonth()))}</small></span>
      <span class="db-exp-t"><b>${esc(s.full_name)}</b><small class="muted">${esc(c.subject || '—')} · ${esc(certKind(c.cert_type))}</small></span>
      <span class="small ${d <= 30 ? 'due' : 'muted'}">${esc(d === 0 ? t('today') : d === 1 ? t('tomorrow_l') : t('n_days', { n: d }))}</span></a></li>`;
  }).join('');
  const nAll = studying.count ?? 0, nLinked = linked.count ?? 0;
  const pct = nAll ? Math.round(nLinked / nAll * 100) : 0;
  $('schoolCard').innerHTML = `
    <div class="card-h"><h2><span class="ic" data-icon="award"></span> ${esc(t('db_certs'))}</h2>
      <a class="btn ghost sm" href="students.html">${esc(t('students'))} →</a></div>
    <p class="muted small" style="margin-top:-8px">${esc(t('db_certs_sum', { n: all.length, s: nStu }))}</p>
    <h3 class="db-sub">${icon('clock', 15)} ${esc(t('db_expiring'))}${rows.length ? ` <span class="badge">${rows.length}</span>` : ''}</h3>
    ${list ? `<ul class="db-exp-list">${list}</ul>` : `<p class="muted small">${esc(t('db_no_expiring'))}</p>`}
    ${p.role === 'admin' ? `<h3 class="db-sub">${icon('user', 15)} ${esc(t('db_accounts'))}</h3>
    <p class="small" style="margin:0 0 6px">${esc(t('db_accounts_sum', { a: nLinked, n: nAll }))}</p>
    <div class="meter db-meter"><i style="width:${pct}%"></i></div>
    <a class="btn sm" style="margin-top:12px" href="students.html#link">${icon('user', 14)} ${esc(t('db_link_open'))}</a>` : ''}`;
  return true;
}

/* ---------- Dashboard card: "My school" for a student ---------- */
async function studentSchoolCard() {
  const box = $('schoolCard');
  const { data: { session } } = await sb.auth.getSession();
  const uid = session && session.user && session.user.id;
  const { data: st } = uid ? await sb.from('students').select('id, full_name, student_code, current_class_id, status').eq('profile_id', uid).maybeSingle() : { data: null };
  if (!st) {
    box.innerHTML = `<div class="card-h"><h2><span class="ic" data-icon="grad"></span> ${esc(t('db_my_school'))}</h2></div>
      ${emptyState('user', t('db_not_linked'))}`;
    return true;
  }
  const [cls, certs, apps] = await Promise.all([
    st.current_class_id ? sb.from('classes').select('name, year_id, grade').eq('id', st.current_class_id).maybeSingle() : Promise.resolve({ data: null }),
    sb.from('student_exam_certificates').select('id, subject, cert_type, level, result, valid_from, valid_to').eq('student_id', st.id).order('valid_from', { ascending: false }),
    FEATURES.universities ? sb.from('uni_applications').select('id, stage, deadline, university_id').eq('student_id', st.id) : Promise.resolve({ data: null })
  ]);
  // university applications: how many, and the nearest deadline still to meet
  const ua = apps.data || [];
  const nextApp = ua.filter(a => ['considering', 'preparing'].includes(a.stage) && a.deadline && a.deadline >= localDay()).sort((a, b) => a.deadline.localeCompare(b.deadline))[0];
  let nextUni = '';
  if (nextApp) { const { data: u } = await sb.from('universities').select('name').eq('id', nextApp.university_id).maybeSingle(); nextUni = u ? u.name : ''; }
  const list = certs.data || [];
  const today = localDay();
  const next = list.filter(c => c.valid_to && c.valid_to >= today).sort((a, b) => a.valid_to.localeCompare(b.valid_to))[0];
  box.innerHTML = `<div class="card-h"><h2><span class="ic" data-icon="grad"></span> ${esc(t('db_my_school'))}</h2></div>
    <div class="db-me">
      <div><small class="muted">${esc(t('class'))}</small><b>${esc(cls.data ? cls.data.name : '—')}</b></div>
      <div><small class="muted">${esc(t('sr_code'))}</small><b><code>${esc(st.student_code || '—')}</code></b></div>
      <div><small class="muted">${esc(t('db_certs'))}</small><b>${list.length}</b></div>
    </div>
    ${list.length ? `<ul class="db-exp-list">${list.slice(0, 4).map(c => `<li><a class="db-exp" href="profile.html#certificates">
        <span class="db-exp-t"><b>${esc(c.subject || '—')}</b><small class="muted">${esc(certKind(c.cert_type))} · ${esc(fmtDate(c.valid_from))}</small></span>
        <span class="db-score">${c.level ? `<i>${esc(c.level)}</i>` : ''}${esc(c.result || '')}</span></a></li>`).join('')}</ul>` : ''}
    ${next ? `<p class="small muted">${esc(t('db_next_expiry', { s: next.subject || '—', d: fmtDate(next.valid_to) }))}</p>` : ''}
    ${FEATURES.universities ? `<a class="db-uni" href="universities.html${nextApp ? '#a' + nextApp.id : ''}"><span class="ic">${icon('globe', 18)}</span>
      <span><b>${esc(t('un_title'))}</b><small class="muted">${ua.length ? esc(t('db_uni_n', { n: ua.length })) + (nextApp ? ' · ' + esc(t('db_uni_next', { u: nextUni, d: fmtDate(nextApp.deadline) })) : '') : esc(t('db_uni_start'))}</small></span>${icon('arrowRight', 16)}</a>` : ''}
    ${cls.data && cls.data.grade >= 9 ? `<a class="db-uni" href="student.html#dtm"><span class="ic">${icon('flag', 18)}</span>
      <span><b>${esc(t('db_dtm'))}</b><small class="muted">${esc(t('db_dtm_p'))}</small></span>${icon('arrowRight', 16)}</a>` : ''}
    <div class="db-acts"><a class="btn sm" href="student.html">${icon('user', 14)} ${esc(t('sp_my'))}</a>
      <a class="btn ghost sm" href="profile.html#certificates">${icon('award', 14)} ${esc(t('my_certificates'))}</a>
      ${FEATURES.counsel ? `<a class="btn ghost sm" href="counsel.html">${icon('calendar', 14)} ${esc(t('db_counsel'))}</a>` : ''}
      ${FEATURES.tests ? `<a class="btn ghost sm" href="tests.html">${icon('quiz', 14)} ${esc(t('db_tests'))}</a>` : ''}</div>`;
  return true;
}

/* ---------- Dashboard card: tasks from the assignment planner (staff) ---------- */
async function tasksCard(p) {
  const box = $('tasksCard');
  const [{ data: mgr }, tk, as] = await Promise.all([
    sb.rpc('can_assign_tasks'),
    fetchAll(() => sb.from('staff_tasks').select('id, title, category, priority, due_at, status, created_by, created_at').order('id')),
    fetchAll(() => sb.from('staff_task_assignees').select('id, task_id, assignee, status, submitted_at, reviewed_at').order('id'))
  ]);
  if (tk.error || as.error) return;
  const me = (await sb.auth.getSession()).data.session.user.id;
  const tasks = tk.data || [], asg = as.data || [];
  const task = (id) => tasks.find(x => x.id === id);
  const OPEN = ['assigned', 'accepted', 'returned'];
  const over = (t0, a) => t0.status === 'open' && t0.due_at && new Date(t0.due_at) < Date.now() && OPEN.includes(a.status);
  const mine = asg.filter(a => a.assignee === me && OPEN.includes(a.status) && task(a.task_id)?.status === 'open')
    .map(a => ({ a, t0: task(a.task_id) })).sort((x, y) => (x.t0.due_at ? new Date(x.t0.due_at) : 9e15) - (y.t0.due_at ? new Date(y.t0.due_at) : 9e15));
  const review = asg.filter(a => a.status === 'submitted' && (task(a.task_id)?.created_by === me || p.role === 'admin'));
  if (!mine.length && !mgr && !asg.some(a => a.assignee === me)) return;   // staff who never had a task: no card
  const rel = (d) => { const n = daysLeft(String(d).slice(0, 10)); return n < 0 ? t('tk_due_ago', { x: t('tk_days', { n: -n }) }) : n === 0 ? t('today') : t('tk_due_in', { x: t('tk_days', { n }) }); };
  const row = ({ a, t0 }) => {
    const late = over(t0, a), st = late ? 'overdue' : a.status;
    const d = t0.due_at ? new Date(t0.due_at) : null;
    return `<li><a class="db-exp" href="tasks.html#t${t0.id}">
      <span class="db-exp-d ${late ? 'due' : ''}">${d ? `<b>${d.getDate()}</b><small>${esc(monShort(d.getMonth()))}</small>` : icon('clock', 16)}</span>
      <span class="db-exp-t"><b>${esc(t0.title)}</b><small class="muted">${esc(t('tk_cat_' + t0.category))}${d ? ' · ' + esc(rel(t0.due_at)) : ''}</small></span>
      <span class="tk-st ${st}">${esc(t('tk_st_' + st))}</span></a></li>`;
  };
  // this month for managers: reports accepted vs tasks due this month
  let month = '';
  if (mgr) {
    const ym = localDay().slice(0, 7);
    const inMonth = asg.filter(a => !['removed', 'declined'].includes(a.status) && task(a.task_id)?.status !== 'cancelled'
      && String(task(a.task_id)?.due_at || task(a.task_id)?.created_at || '').slice(0, 7) === ym);
    const done = inMonth.filter(a => a.status === 'approved');
    const onTime = done.filter(a => { const t0 = task(a.task_id); return !t0.due_at || !a.submitted_at || new Date(a.submitted_at) <= new Date(t0.due_at); });
    const nOver = asg.filter(a => task(a.task_id) && over(task(a.task_id), a)).length;
    const pct = inMonth.length ? Math.round(100 * done.length / inMonth.length) : 0;
    month = `<h3 class="db-sub">${icon('chart', 15)} ${esc(t('tk_db_month'))}</h3>
      <p class="small" style="margin:0 0 6px">${esc(t('tk_progress', { a: done.length, b: inMonth.length }))}${done.length ? ` · ${esc(t('tk_k_ontime'))}: ${Math.round(100 * onTime.length / done.length)}%` : ''}${nOver ? ` · <span class="due">${esc(t('tk_st_overdue'))}: ${nOver}</span>` : ''}</p>
      <div class="meter db-meter"><i style="width:${pct}%"></i></div>
      <a class="btn ghost sm" style="margin-top:12px" href="tasks.html#stats">${icon('download', 14)} ${esc(t('tk_xlsx'))} / PDF</a>`;
  }
  const nOverMine = mine.filter(x => over(x.t0, x.a)).length;
  // reports waiting for this manager (oldest first), with the staff member's name
  let revList = '';
  if (review.length) {
    const q = review.slice().sort((x, y) => new Date(x.submitted_at) - new Date(y.submitted_at)).slice(0, 4);
    const { data: ppl } = await sb.rpc('task_names', { ids: [...new Set(q.map(a => a.assignee))] });
    const who = {}; (ppl || []).forEach(x => { who[x.id] = x.full_name; });
    revList = `<h3 class="db-sub">${icon('file', 15)} ${esc(t('tk_db_waiting'))} <span class="badge">${review.length}</span></h3>
      <ul class="db-exp-list">${q.map(a => `<li><a class="db-exp" href="tasks.html#t${a.task_id}">
        <span class="db-exp-d">${icon('file', 16)}</span>
        <span class="db-exp-t"><b>${esc(task(a.task_id).title)}</b><small class="muted">${esc(who[a.assignee] || '—')} · ${esc(fmtDateTime(a.submitted_at))}</small></span>
        <span class="tk-st submitted">${esc(t('tk_st_submitted'))}</span></a></li>`).join('')}</ul>`;
  }
  box.innerHTML = `<div class="card-h"><h2><span class="ic">${icon('check', 18)}</span> ${esc(t('tk_title'))}</h2>
      <a class="btn ghost sm" href="tasks.html">${esc(t('tk_db_all'))} →</a></div>
    <div class="db-tk-chips"><a href="tasks.html#mine" class="chip">${esc(t('tk_db_todo'))} <b>${mine.length}</b></a>
      ${nOverMine ? `<a href="tasks.html#mine" class="chip db-red">${esc(t('tk_st_overdue'))} <b>${nOverMine}</b></a>` : ''}
      ${mgr ? `<a href="tasks.html#review" class="chip ${review.length ? 'db-gold' : ''}">${esc(t('tk_db_waiting'))} <b>${review.length}</b></a>` : ''}</div>
    ${mine.length ? `<ul class="db-exp-list">${mine.slice(0, 5).map(row).join('')}</ul>` : mgr ? '' : `<p class="muted small">${esc(t('tk_db_none'))}</p>`}
    ${revList}${month}`;
  box.hidden = false;
}

/* ---------- Quick actions (staff): the things people come to the portal to do, one click away ---------- */
async function quickActions(p) {
  const { data: lvl } = await sb.rpc('task_level');   // 'director' (also admins), 'deputy' or null
  const acts = [];
  if (lvl) acts.push(['tasks.html#new', 'check', t('qa_new_task'), 'gold']);
  acts.push(['reports.html#new', 'edit', t('qa_new_report'), '']);
  if (FEATURES.students) acts.push(['students.html', 'search', t('qa_find_student'), '']);
  acts.push(['files.html', 'upload', t('qa_upload'), 'green']);
  const q = $('quick');
  q.setAttribute('aria-label', t('qa_title'));
  q.innerHTML = acts.map(([href, ic, label, c]) =>
    `<a class="qa" href="${href}"><span class="qa-ic ${c}">${icon(ic, 18)}</span><span>${esc(label)}</span></a>`).join('');
  q.hidden = false;
}

/* ---------- Dashboard card: university applications (class teachers, counselor) ---------- */
async function uniCard() {
  // current pupils only: former pupils' results (graduates imported from Notion) are history, not work to do
  const { data: apps, error } = await sb.from('uni_applications').select('id, student_id, university_id, stage, deadline, checked_at, students!inner(status)').eq('students.status', 'studying');
  if (error || !apps || !apps.length) return;   // nothing in my classes: no card
  const today = localDay(), in14 = localDay(14);
  const soon = apps.filter(a => ['considering', 'preparing'].includes(a.stage) && a.deadline && a.deadline >= today && a.deadline <= in14).sort((a, b) => a.deadline.localeCompare(b.deadline));
  const unchecked = apps.filter(a => !a.checked_at).length;
  const offers = apps.filter(a => ['offer', 'conditional', 'enrolled'].includes(a.stage)).length;
  const sIds = [...new Set(soon.slice(0, 5).map(a => a.student_id))], uIds = [...new Set(soon.slice(0, 5).map(a => a.university_id))];
  const [st, un] = await Promise.all([sIds.length ? sb.from('students').select('id, full_name').in('id', sIds) : { data: [] }, uIds.length ? sb.from('universities').select('id, name').in('id', uIds) : { data: [] }]);
  const sn = Object.fromEntries((st.data || []).map(x => [x.id, x.full_name])), un2 = Object.fromEntries((un.data || []).map(x => [x.id, x.name]));
  const days = (d) => Math.round((new Date(d + 'T00:00:00') - new Date(today + 'T00:00:00')) / 86400000);
  const box = $('uniCard');
  box.innerHTML = `<div class="card-h"><h2><span class="ic">${icon('globe', 18)}</span>${esc(t('un_title'))}</h2><a class="btn ghost sm" href="universities.html#overview">${esc(t('db_uni_open'))} →</a></div>
    <div class="db-uni-k"><a href="universities.html#students"><b>${new Set(apps.map(a => a.student_id)).size}</b><small>${esc(t('db_uni_students'))}</small></a>
      <a href="universities.html#overview" class="${unchecked ? 'warn' : ''}"><b>${unchecked}</b><small>${esc(t('db_uni_check'))}</small></a>
      <a href="universities.html#report" class="ok"><b>${offers}</b><small>${esc(t('db_uni_offers'))}</small></a></div>
    ${soon.length ? `<ul class="db-uni-list">${soon.slice(0, 5).map(a => `<li><a href="universities.html#a${a.id}"><span class="db-uni-d ${days(a.deadline) <= 3 ? 'hot' : ''}">${days(a.deadline) === 0 ? esc(t('db_today')) : esc(t('db_uni_days', { n: days(a.deadline) }))}</span>
      <b>${esc(sn[a.student_id] || '—')}</b><span class="muted">${esc(un2[a.university_id] || '')}</span></a></li>`).join('')}</ul>` : `<p class="muted small">${esc(t('db_uni_none14'))}</p>`}`;
  box.hidden = false;
}
