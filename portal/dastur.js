// The programme students' own page (dastur.html, sql/198): stands apart from the portal, with its own name and mark. The emblem of the programme's community (given by the owner, 26 Dec 2026) is only on the sign-in page, always together with the line that names the official platform (dk_foot).
// Everything comes from ONE function, md_me(); no table is read. The student writes one thing: "I have done it" (md_task_said). The way in: the Gmail an admin wrote down (md_enter, sql/199), or a one-time code (md_join). ?as=<id>: an admin looks at a student's page.
// Rules MDC (milliy-core.js: mine, pace, course …), labels dastur-i18n.js (dk_), styles dastur.css (dk-).
const $ = (id) => document.getElementById(id), VIEWS = ['home', 'tasks', 'unis', 'wins'], AS = (/[?&]as=(\d+)\b/.exec(location.search) || [])[1];
const rpc = async (name, args) => { const { data, error } = await sb.rpc(name, args); if (error) throw error; return data; };
let MODE = location.hash === '#signup' ? 'up' : 'in', D = null, SENT = null;   // SENT: documents the student sent (sql/201), null = not switched on
const loadMine = async (args) => { const [d, s] = await Promise.all([rpc('md_me', args), rpc('md_sent_mine', args).catch(() => null)]); SENT = Array.isArray(s) ? s : null; return d; };
const today = () => localDay(), num = (v) => (v == null ? null : +v), left = (d) => daysLeft(d);
function errText(e) {
  const m = String(e?.message || e || ''), hit = [['too many tries', 'dk_wait'], ['cannot be a student', 'dk_not'], ['Invalid login', 'dk_e_login'], ['already registered', 'dk_e_exists'], ['Password should', 'dk_pw']].find(([k]) => m.includes(k));
  return hit ? t(hit[1]) : niceError(e);
}
const note = (ic, text, extra = '') => { $('dkNav').hidden = true; document.body.classList.remove('dk-in'); $('view').innerHTML = `<section class="card dk-msg">${icon(ic, 30)}<p>${esc(text)}</p>${extra}</section>`; };
const fld = (id, label, type, extra) => `<label class="dk-f">${esc(t(label))}<input id="${id}" type="${type}" ${extra}></label>`;

/* ---------- not signed in / no code yet ---------- */
const door = (inner) => { $('dkNav').hidden = true; document.body.classList.add('dk-in'); $('view').innerHTML = `<div class="dk-door"><section class="dk-cover"><img src="app/dst-emblem.webp" width="320" height="320" alt="“Prezident iqtidorli farzandlari” hamjamiyati"><h1>${esc(t('dk_h'))}</h1><p>${esc(t('dk_p'))}</p><ol>${[1, 2, 3].map(i => `<li><b>${i}</b> ${esc(t('dk_s' + i))}</li>`).join('')}</ol></section><section class="card dk-auth">${inner}</section></div>`; };
function viewOut(msg) {
  $('dkOut').hidden = true;
  door(`<div class="dk-mode">${['in', 'up'].map(k => `<button type="button" class="${MODE === k ? 'on' : ''}" data-m="${k}" aria-pressed="${MODE === k}">${esc(t('dk_' + k))}</button>`).join('')}</div>${msg ? `<p class="dk-note">${esc(msg)}</p>` : ''}
    <div data-pr-google="dastur.html"></div><form id="dkF" novalidate>${MODE === 'up' ? fld('fN', 'dk_name', 'text', 'autocomplete="name" maxlength="120"') : ''}${fld('fE', 'dk_email', 'email', 'autocomplete="email"')}${fld('fW', 'dk_pw', 'password', `autocomplete="${MODE === 'up' ? 'new' : 'current'}-password"`)}
    <p class="dk-err" role="alert" hidden></p><button class="btn">${esc(t('dk_' + MODE))}</button>${MODE === 'in' ? `<a href="forgot.html">${esc(t('pr_forgot_link'))}</a>` : ''}</form>`);
  prMountGoogle(); document.querySelectorAll('[data-m]').forEach(b => { b.onclick = () => { MODE = b.dataset.m; viewOut(); }; });
  $('dkF').onsubmit = async (e) => {
    e.preventDefault(); const er = e.target.querySelector('.dk-err'), go = e.target.querySelector('.btn'), v = (id) => ($(id)?.value || '').trim(), fail = (x) => { er.textContent = typeof x === 'string' ? x : errText(x); er.hidden = false; go.disabled = false; };
    er.hidden = true; if (MODE === 'up' && v('fN').length < 3) return fail(t('dk_name') + '?'); if (!/^\S+@\S+\.\S+$/.test(v('fE'))) return fail(t('dk_email') + '?'); if ($('fW').value.length < 8) return fail(t('dk_pw'));
    go.disabled = true; const email = v('fE').toLowerCase(), password = $('fW').value;
    if (MODE === 'in') { const { error } = await sb.auth.signInWithPassword({ email, password }); return error ? fail(error) : start(); }
    const { data, error } = await sb.auth.signUp({ email, password, options: { emailRedirectTo: prUrl('dastur.html'), data: { full_name: v('fN'), kq_md: true } } });
    if (error) return fail(error); if (data?.session) return start(); MODE = 'in'; viewOut(t('dk_sent'));
  };
}
function viewCode(mail) {
  door(`${mail ? `<p class="dk-note">${esc(t('dk_no_mail', { m: mail }))} <button type="button" class="dk-link" id="dkOther">${esc(t('dk_other'))}</button></p>` : ''}<h2>${esc(t('dk_code_h'))}</h2><p>${esc(t('dk_code_p'))}</p><form id="dkC" novalidate><label class="dk-f"><span class="dk-sr">${esc(t('dk_code_h'))}</span><input id="fC" class="dk-code" autocomplete="off" autocapitalize="characters" spellcheck="false" maxlength="14" placeholder="ABCDE-FGHJK"></label><p class="dk-err" role="alert" hidden></p><button class="btn">${esc(t('dk_open'))}</button></form>`);
  if (mail) $('dkOther').onclick = () => $('dkOut').click();
  $('dkC').onsubmit = async (e) => {
    e.preventDefault(); const er = e.target.querySelector('.dk-err'), b = e.target.querySelector('.btn'), fail = (m) => { er.textContent = m; er.hidden = false; b.disabled = false; }; if ($('fC').value.trim().length < 8) return fail(t('dk_bad'));
    b.disabled = true; er.hidden = true; try { if (!await rpc('md_join', { p_code: $('fC').value })) return fail(t('dk_bad')); await start(); } catch (x) { fail(errText(x)); }
  };
}

/* ---------- the page ---------- */
const card = (ic, title, body, side = '', cls = '') => `<section class="card ${cls}"><div class="dk-h"><h2>${icon(ic, 19)} ${esc(title)}</h2>${side}</div>${body}</section>`;
const when = (d) => (left(d) < 0 ? fmtDate(d) : `${fmtDate(d)} · ${daysText(left(d))}`);
const score = (k, mock) => num(MDC.latest(D.scores, k, mock)?.score);
const av = () => (/^data:image\/jpeg;base64,[A-Za-z0-9+/]+=*$/.test(D.me.photo || '') ? `<img class="dk-av" src="${D.me.photo}" alt="">` : `<span class="dk-av" aria-hidden="true">${esc(initials(D.me.full_name))}</span>`);
function nextCard() {
  const l = MDC.mine(D, today()), IC = { late: 'flag', task: 'check', meet: 'calendar', app: 'globe', exam: 'award', proof: 'file' }, GO = { late: 'tasks', task: 'tasks', meet: 'tasks', app: 'unis', exam: 'home', proof: 'wins' };
  const row = (x) => { const head = x.k === 'exam' ? t('dk_n_exam', { k: x.t }) : x.t, sub = [x.k === 'exam' ? '' : t('dk_n_' + x.k), x.k === 'app' && x.n ? t('dk_n_docs', { n: x.n }) : '', x.d ? when(x.d) : '', x.at ? x.at.slice(0, 5) : ''].filter(Boolean).join(' · '); return `<li class="k-${x.k}"><a href="#${GO[x.k]}"><span>${icon(IC[x.k], 18)}</span><div><b>${esc(head)}</b><small>${esc(sub)}</small></div></a></li>`; };
  const no = (SENT || []).filter(x => x.state === 'no').slice(0, 2).map(x => `<li class="k-late"><a href="#wins"><span>${icon('file', 18)}</span><div><b>${esc(x.title)}</b><small>${esc(t('dk_sd_fix'))}</small></div></a></li>`);
  return card('flag', t('dk_next'), l.length || no.length ? `<ol class="dk-next">${no.join('')}${l.slice(0, 4 - no.length).map(row).join('')}</ol>` : `<p class="dk-good">${icon('check', 18)} ${esc(t('dk_next_no'))}</p>`, '', 'dk-first');
}
function scoreCard() {
  const p = D.progress[0], one = (k) => {
    const now = score(k), goal = num(D.me[k + '_target']), on = D.me[k + '_on'], mock = score(k, true), [lo, hi] = k === 'ielts' ? [0, 9] : [400, 1600], at = (v) => Math.max(0, Math.min(100, (v - lo) / (hi - lo) * 100)), pc = MDC.pace(p, k, on, today()), ok = goal && now >= goal;
    return `<div class="dk-sc"><small>${k.toUpperCase()}</small><b>${now ?? '—'}</b><span class="${ok ? 'dk-ok' : ''}">${esc(ok ? t('dk_reached') : goal ? t('dk_target', { n: goal }) : '')}</span><div class="dk-line" aria-hidden="true"><i style="width:${now == null ? 0 : at(now)}%"></i>${goal ? `<s style="left:${at(goal)}%"></s>` : ''}</div>
      ${mock != null ? `<em>${esc(t('dk_mock'))}: ${mock}</em>` : ''}${on && left(on) >= 0 ? `<em>${icon('calendar', 13)} ${esc(when(on))}</em>` : ''}${pc && pc.left && !ok ? `<em>${esc(t('dk_pace', { k: k.toUpperCase(), n: pc.per }))}</em>` : ''}</div>`;
  }, g = score('gpa');
  return card('chart', t('dk_scores'), `<div class="dk-scs">${one('ielts')}${one('sat')}${g != null ? `<div class="dk-sc"><small>${esc(t('dk_gpa'))}</small><b>${g}</b><span>/ 5</span></div>` : ''}</div>`);
}
const NAME = { ielts: 'IELTS', math: 'SAT Math', eng: 'SAT English' };
function lessonCard() {
  const p = D.progress[0]; if (!p) return ''; const ch = MDC.change(D.progress);
  return card('book', t('dk_lessons'), `<div class="dk-ls">${MDC.KINDS.map(k => { const c = MDC.course(p, k), v = MDC.share(c); return c ? `<div><span><b>${NAME[k]}</b> ${c.all ? '✓' : `${c.d} / ${c.t}`}</span><div class="dk-line" role="img" aria-label="${NAME[k]} ${v}%"><i style="width:${v}%"></i></div><strong>${v}%</strong></div>` : ''; }).join('')}</div>${ch?.n ? `<p class="dk-good">${icon('chart', 16)} ${esc(t('dk_up_n', { n: ch.n, d: fmtDate(ch.from) }))}</p>` : ''}`, `<small>${esc(t('dk_at', { d: fmtDate(p.taken_on) }))}</small>`);
}
const newsCard = () => (D.news.length ? card('megaphone', t('dk_news'), D.news.slice(0, 5).map(n => `<article class="dk-news"><b>${esc(n.title)}</b>${n.body ? `<p>${esc(n.body)}</p>` : ''}<small>${fmtDate(n.created_at)}</small></article>`).join('')) : '');
function viewHome() {
  return `<section class="dk-hero">${av()}<div><h1>${esc(t('dk_hi', { n: D.me.full_name.trim().split(/\s+/)[0] }))}</h1>${D.me.goal ? `<p><b>${esc(t('dk_goal'))}:</b> ${esc(D.me.goal)}</p>` : ''}</div></section><div class="dk-cols"><div>${nextCard()}${newsCard()}</div><div>${scoreCard()}${lessonCard()}</div></div>`;
}
function meetCard() {
  const row = (m) => `<li><span class="dk-day"><b>${+m.held_on.slice(8)}</b><small>${esc(monShort(+m.held_on.slice(5, 7) - 1))}</small></span><div><b>${esc(m.topic)}</b><small>${[m.starts_at && m.starts_at.slice(0, 5), t('mq_f_' + m.form)].filter(Boolean).map(esc).join(' · ')}</small></div><em class="${m.status === 'held' ? m.mark || '' : m.status}">${esc(m.status === 'held' ? t('mq_m_' + (m.mark || 'none')) : t('mq_ms_' + m.status))}</em></li>`;
  return card('calendar', t('dk_meets'), D.meetings.length ? `<ul class="dk-meets">${D.meetings.slice(0, 20).map(row).join('')}</ul>` : `<p class="muted">${esc(t('dk_meets_no'))}</p>`);
}
function viewTasks() {
  const open = D.tasks.filter(x => !x.done_on), done = D.tasks.filter(x => x.done_on).sort((a, b) => b.done_on.localeCompare(a.done_on));
  const row = (x) => `<li class="${x.said_on ? 'said' : ''}"><div><b>${esc(x.title)}</b>${x.details ? `<p>${esc(x.details)}</p>` : ''}${x.due_on ? `<small class="${!x.said_on && left(x.due_on) < 0 ? 'dk-bad' : ''}">${icon('calendar', 13)} ${esc(left(x.due_on) < 0 ? `${fmtDate(x.due_on)} · ${t('mq_overdue')}` : when(x.due_on))}</small>` : ''}${x.said_on ? `<small class="dk-ok">${icon('check', 13)} ${esc(t('dk_said'))}</small>` : ''}</div><button type="button" class="btn ${x.said_on ? 'ghost ' : ''}sm" data-said="${x.id}:${x.said_on ? 0 : 1}"${AS ? ' disabled' : ''}>${x.said_on ? esc(t('dk_undo')) : `${icon('check', 15)} ${esc(t('dk_did'))}`}</button></li>`;
  return `<div class="dk-cols"><div>${card('flag', t('dk_open_t'), open.length ? `<ul class="dk-tasks">${open.map(row).join('')}</ul>` : `<p class="muted">${esc(t('dk_tasks_no'))}</p>`)}${done.length ? card('check', t('dk_done_t'), `<ul class="dk-tasks done">${done.map(x => `<li><div><b>${esc(x.title)}</b><small>${fmtDate(x.done_on)}</small></div>${icon('check', 18)}</li>`).join('')}</ul>`) : ''}</div><div>${meetCard()}</div></div>`;
}
const GOOD = ['offer', 'conditional', 'enrolled'], BAD = ['rejected', 'withdrawn'];
function viewUnis() {
  if (!D.apps.length) return card('globe', t('dk_t_unis'), `<p class="muted">${esc(t('dk_unis_no'))}</p>`);
  const url = (v) => (/^https?:\/\//i.test(v || '') ? v : null);
  return `<div class="dk-unis">${D.apps.map(a => {
    const ck = a.checklist || [], n = ck.filter(x => x.done).length, plan = ['considering', 'preparing'].includes(a.stage), link = url(a.portal_url) || url(a.website);
    const need = [['IELTS', num(a.ielts_min), score('ielts')], ['SAT', num(a.sat_min), score('sat')]].filter(x => x[1]).map(([k, min, has]) => `<li class="${has == null ? '' : has >= min ? 'dk-ok' : 'dk-bad'}">${esc(t('dk_need', { n: `${k} ${min}` }))}${has != null ? ` · ${esc(t('dk_have', { n: has }))}` : ''}</li>`).join('');
    return `<section class="card dk-uni"><div class="dk-h"><h2>${esc(a.name)}</h2><em class="${GOOD.includes(a.stage) ? 'came' : BAD.includes(a.stage) ? 'absent' : ''}">${esc(t('un_st_' + a.stage))}</em></div><p class="muted">${[a.country, a.program].filter(Boolean).map(esc).join(' · ')}</p>
      ${plan ? `<p class="dk-dl${a.deadline && left(a.deadline) <= 14 ? ' dk-bad' : ''}">${icon('calendar', 16)} ${esc(a.deadline ? (left(a.deadline) < 0 ? `${fmtDate(a.deadline)} · ${t('mq_overdue')}` : when(a.deadline)) : t('dk_nodl'))}</p>` : ''}${a.scholarship_pct != null ? `<p class="dk-ok">${esc(t('mq_u_pct', { n: a.scholarship_pct }))}</p>` : ''}${need ? `<ul class="dk-need">${need}</ul>` : ''}
      ${ck.length && plan ? `<details${n < ck.length ? ' open' : ''}><summary>${esc(t('dk_docs'))}: ${n} / ${ck.length}</summary><ul class="dk-ck">${ck.map(x => `<li class="${x.done ? 'on' : ''}">${icon(x.done ? 'check' : 'file', 15)} ${esc(x.k ? t('un_ck_' + x.k) : x.t)}</li>`).join('')}</ul></details>` : ''}${link ? `<a class="btn ghost sm" href="${esc(link)}" target="_blank" rel="noopener">${esc(t('dk_go'))} ↗</a>` : ''}</section>`;
  }).join('')}</div>`;
}
function viewWins() {
  const v = MDC.points(D.rating);
  return `<section class="dk-hero dk-pts"><div><h1>${v ?? '—'} <small>/ 100</small></h1><p>${esc(t('dk_pts'))}</p></div></section><p class="dk-lead">${esc(t('dk_wins_p'))}</p>${DKS.card()}<div class="dk-cats">${MDC.RCATS.map(c => {
    const r = D.rating.find(x => x.category === c); return `<section class="card dk-cat${r ? '' : ' no'}"><div class="dk-h"><h2>${esc(t('mq_k_' + c))}</h2>${r ? `<em class="${{ approved: 'came', rejected: 'absent', review: 'late' }[r.state] || ''}">${r.state === 'approved' && r.points != null ? +r.points + ' · ' : ''}${esc(t('mq_k_s_' + r.state))}</em>` : ''}</div>${r ? `<ul>${(r.items || []).map(i => `<li>${esc(i.t)}${!i.p && r.state !== 'approved' ? ` <span class="dk-bad">${esc(t('dk_noproof'))}</span>` : ''}</li>`).join('')}</ul>` : `<p class="muted">${esc(t('dk_empty'))}</p>`}</section>`;
  }).join('')}</div>`;
}
function draw() {
  if (!D) return; const h = location.hash.slice(1), v = VIEWS.includes(h) ? h : 'home', IC = { home: 'home', tasks: 'check', unis: 'globe', wins: 'star' }, n = D.tasks.filter(x => !x.done_on && !x.said_on).length;
  document.body.classList.remove('dk-in'); $('dkNav').hidden = false; $('dkNav').innerHTML = VIEWS.map(k => `<a href="#${k}" class="${k === v ? 'on' : ''}"${k === v ? ' aria-current="page"' : ''}>${icon(IC[k], 20)}<span>${esc(t('dk_t_' + k))}</span>${k === 'tasks' && n ? `<i>${n}</i>` : ''}</a>`).join('');
  $('view').innerHTML = (AS ? `<p class="dk-as">${icon('eye', 16)} ${esc(t('dk_as', { n: D.me.full_name }))} <a href="milliy.html#s${AS}">←</a></p>` : '') + ({ home: viewHome, tasks: viewTasks, unis: viewUnis, wins: viewWins })[v]();
  DKS.wire();
  document.querySelectorAll('[data-said]').forEach(b => { b.onclick = async () => { const [id, on] = b.dataset.said.split(':').map(Number); b.disabled = true; try { await rpc('md_task_said', { p_task: id, p_on: !!on }); D.tasks.find(x => x.id === id).said_on = on ? today() : null; draw(); } catch (x) { toast(errText(x), 'err'); b.disabled = false; } }; });
}
async function start() {
  if (!FEATURES.milliy) return note('clock', t('dk_not'));
  const { data: { session } } = await sb.auth.getSession(); if (!session) return viewOut();
  $('dkOut').hidden = false; D = await loadMine(AS ? { p_student: +AS } : {});
  if (D) return draw();
  const { data: prof } = await sb.from('profiles').select('role').eq('id', session.user.id).maybeSingle();
  if (['pending', 'dastur', 'student'].includes(prof?.role || 'pending')) {
    if (await rpc('md_enter').catch(() => false)) { D = await loadMine({}); if (D) return draw(); }   // the Gmail is on the counsellor's list (sql/199)
    return viewCode(session.user.email);
  }
  note('lock', t('dk_not'), `<a class="btn" href="${prof.role === 'admin' ? 'milliy.html#students' : 'dashboard.html'}">${esc(t('my_dashboard'))}</a>`);
}
addEventListener('hashchange', () => { if (D) { draw(); scrollTo(0, 0); } });
$('dkOut').onclick = async () => { await sb.auth.signOut(); location.replace('dastur.html'); };
drawThemeBtn(); start().catch(e => note('alert', errText(e)));
