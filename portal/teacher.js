// ===== Teacher profile (portal) =====
// Facts: data/teachers.json (from the public website). Phone + Telegram: table teacher_contacts (members only).
// Account link + class-teacher rights: table teachers (sql/14-teachers.sql); only the admin links accounts.
const $ = (id) => document.getElementById(id);
const L4 = (a) => (Array.isArray(a) ? a[{ kaa: 0, en: 1, uz: 2, ru: 3 }[LANG]] : a);
const PUBP = () => '/' + ({ kaa: '', en: 'en/', uz: 'uz/', ru: 'ru/' }[LANG]);
let ME = null, TD = null, T = null, ROW = null, CT = null, ACC = null, SR = null, MINE = false;
const isAdmin = () => ME.profile.role === 'admin';

(async () => {
  ME = await getMe();
  if (!ME) return location.replace('index.html?next=' + encodeURIComponent(location.pathname + location.search));
  if (!isMember(ME.profile)) return location.replace('dashboard.html');
  fillUser(ME.profile, ME.user);
  TD = await fetch('data/teachers.json', { cache: 'no-cache' }).then(r => r.ok ? r.json() : null).catch(() => null);
  const qs = new URLSearchParams(location.search);
  let slug = qs.get('s'), lead = qs.get('a');
  if (!slug && !lead) {
    const { data } = await sb.from('teachers').select('slug').eq('profile_id', ME.user.id).maybeSingle();
    if (!data) { $('nav').innerHTML = navHtml(isAdmin() ? 'te_my_profile' : 'te_my', ME.profile); hydrateIcons(); return fail(t('te_not_linked'), 'user'); }
    if (TD && (TD.leaders || []).some(x => x.slug === data.slug)) lead = data.slug; else slug = data.slug;
  }
  if (lead) {
    const L = TD && (TD.leaders || []).find(x => x.slug === lead);
    if (L && L.teacher) slug = L.teacher; else return loadLeader(lead);   // a leader who also teaches has one profile: the teacher one
  }
  await load(slug);
})();
function fail(msg, ic = 'search') { $('box').innerHTML = `<div class="card">${emptyState(ic, msg)}</div>`; }

async function load(slug) {
  T = TD && TD.teachers.find(x => x.slug === slug);
  if (!T) { $('nav').innerHTML = navHtml('te_title', ME.profile); hydrateIcons(); return fail(t('te_not_found')); }
  const [r, c] = await Promise.all([
    sb.from('teachers').select('slug, profile_id').eq('slug', slug).maybeSingle(),
    sb.from('teacher_contacts').select('phone, tg').eq('slug', slug).maybeSingle()
  ]);
  ROW = r.data; CT = c.data; ACC = null;
  if (typeof TJR !== 'undefined') TJR.reset();
  const mine = ROW && ROW.profile_id === ME.user.id;
  $('nav').innerHTML = navHtml(mine ? (isAdmin() ? 'te_my_profile' : 'te_my') : 'te_title', ME.profile);
  if (isAdmin() && ROW && ROW.profile_id) { const { data } = await sb.from('profiles').select('id, full_name, role').eq('id', ROW.profile_id).maybeSingle(); ACC = data; }
  await loadStaffRecord(slug);
  render(mine);
}

function nameColor(n) { let h = 0; for (const ch of n || '') h = (h * 31 + ch.charCodeAt(0)) % 360; return `hsl(${h} 45% 40%)`; }
const fact = (label, value, ic) => `<div class="sp-fact">${ic ? `<span class="ic">${icon(ic, 18)}</span>` : ''}<div><small>${esc(label)}</small><b>${value}</b></div></div>`;
const kpi = (v, label, ic) => `<div class="sp-kpi"><span class="ic">${icon(ic, 18)}</span><b>${v}</b><small>${esc(label)}</small></div>`;
const telHref = (p) => 'tel:' + String(p).replace(/[^\d+]/g, '');
const fmtPhone = (p) => p && p.length === 13 ? `${p.slice(0, 4)} ${p.slice(4, 6)} ${p.slice(6, 9)} ${p.slice(9, 11)} ${p.slice(11)}` : (p || '');
function expYears() { if (!T.exp) return null; return Math.max(1, new Date().getFullYear() - T.exp); }

function render(mine) {
  MINE = !!mine;
  document.title = L4(T.n) + ' · ' + t('portal');
  // previous / next teacher in the same subject
  const same = TD.teachers.filter(x => x.sk === T.sk).sort((a, b) => L4(a.n).localeCompare(L4(b.n)));
  if (same.length > 1) {
    const k = same.indexOf(T), go = (j) => 'teacher.html?s=' + same[(j + same.length) % same.length].slug + location.hash;
    $('stepNav').hidden = false; $('prevS').href = go(k - 1); $('nextS').href = go(k + 1); $('stepPos').textContent = `${k + 1} / ${same.length} · ${L4(T.subj)}`;
  }
  const ph = T.ph ? '/' + T.ph : '', yrs = expYears();
  const tabs = [['overview', 'home'], ['timetable', 'calendar'], ['classes', 'users']].concat(tjrOn() ? [['journal', 'quiz']] : []).concat([['ach', 'award'], ['contact', 'send']]);
  $('box').innerHTML = `
  <section class="card sp-hero te-hero" style="--cc:${esc(T.col)}">
    <div class="sp-photo${ph ? ' has' : ''}" style="--c:${nameColor(T.cy)}">${ph ? `<img src="${esc(ph)}" alt="">` : esc(initials(L4(T.n)))}</div>
    <div class="sp-id">
      <div class="sp-badges">${T.cat ? `<span class="badge te-catb">${icon('star', 12)} ${esc(L4(T.cat))}</span>` : ''}${mine ? `<span class="badge st-studying">${esc(t('te_my'))}</span>` : ''}</div>
      <h1>${esc(L4(T.n))}</h1>
      <div class="sp-meta">
        <span class="sp-chip cls">${icon('book', 15)} ${esc(L4(T.subj))}</span>
        ${(TD.leaders || []).filter(x => x.teacher === T.slug).map(x => `<span class="sp-chip te-rolechip" style="--rc:${esc(x.col)}">${icon('shield', 15)} ${esc(L4(x.rn))}</span>`).join('')}
        ${T.head.map(c => `<span class="sp-chip">${icon('users', 15)} ${esc(t('te_head_of', { c }))}</span>`).join('')}
        ${T.clubs.map(c => `<a class="sp-chip" href="${esc(PUBP() + c.sub)}" target="_blank" rel="noopener">${icon('star', 15)} ${esc(L4(c.n))}</a>`).join('')}
      </div>
      <div class="sp-acts">
        ${CT && CT.phone ? `<a class="btn sm" href="${esc(telHref(CT.phone))}">${icon('send', 15)} ${esc(t('te_call'))}</a>` : ''}
        ${CT && CT.tg ? `<a class="btn ghost sm" href="https://t.me/${esc(CT.tg)}" target="_blank" rel="noopener">${icon('chat', 15)} Telegram</a>` : ''}
        <a class="btn ghost sm" href="${esc(PUBP() + T.sub)}" target="_blank" rel="noopener">${icon('globe', 15)} ${esc(t('sp_public'))}</a>
      </div>
    </div>
    <div class="sp-kpis">
      ${kpi(T.lpw != null ? T.lpw : '—', t('te_lpw'), 'clock')}
      ${kpi(T.classes.length || '—', t('te_ncls'), 'users')}
      ${kpi(T.ach.length, t('te_tab_ach'), 'award')}
      ${kpi(yrs ? esc(t('te_exp_n', { n: yrs })) : '—', t('te_exp'), 'calendar')}
    </div>
  </section>
  <nav class="subtabs sp-tabs" role="tablist">${tabs.map(([k, ic]) => `<button type="button" role="tab" data-tab="${k}">${icon(ic, 16)} <span>${esc(t('te_tab_' + k))}</span></button>`).join('')}</nav>
  <div id="pane"></div>`;
  hydrateIcons();
  showTab((location.hash || '#overview').slice(1));
}

// Journal tab (teacher-journal.js): own journals from the PIIMA copy (sql/86); the teacher themself and admins
const tjrOn = () => typeof TJR !== 'undefined' && TJR.show(MINE);
function showTab(k) {
  if (!['overview', 'timetable', 'classes', 'ach', 'contact'].concat(tjrOn() ? ['journal'] : []).includes(k)) k = 'overview';
  document.querySelectorAll('.sp-tabs [data-tab]').forEach(b => { const on = b.dataset.tab === k; b.classList.toggle('on', on); b.setAttribute('aria-selected', on); });
  history.replaceState(null, '', '#' + k);
  $('pane').innerHTML = ({ overview: paneOverview, timetable: paneTimetable, classes: paneClasses, ach: paneAch, contact: paneContact, journal: () => TJR.pane() }[k])();
  hydrateIcons();
}

/* ---------- Overview ---------- */
function paneOverview() {
  const mon = (MONTHS[LANG] || [])[T.bd ? T.bd[0] - 1 : 0];   // bd = [month, day]
  const facts = [
    fact(t('te_spec'), T.spec ? esc(L4(T.spec)) : '—', 'book'),
    T.pos ? fact(t('te_pos'), esc(L4(T.pos)), 'flag') : '',
    fact(t('te_cat'), T.cat ? esc(L4(T.cat)) : '—', 'star'),
    fact(t('te_train'), T.train ? esc(T.train) : '—', 'grad'),
    fact(t('te_exp'), T.exp ? `${esc(t('te_exp_n', { n: expYears() }))} <small class="muted">· ${esc(T.exp)}</small>` : '—', 'calendar'),
    fact(t('te_bday'), T.bd ? esc(T.bd[1] + ' ' + mon) : '—', 'heart')
  ].join('');
  const edu = T.edu.length ? `<ol class="sp-tl">${T.edu.slice().reverse().map(([y, u, d], i) => `<li class="${i === 0 ? 'now' : ''}"><span class="dot"></span><div><b>${esc(L4(u))}</b><div class="small">${esc(L4(d))}</div><small class="muted">${esc(y)}</small></div></li>`).join('')}</ol>` : '<p class="muted">—</p>';
  const today = todayLessons();
  return `<div class="sp-grid">
    <div class="card"><div class="card-h"><h2><span class="ic">${icon('user', 18)}</span>${esc(t('sp_main'))}</h2></div><div class="sp-facts">${facts}</div>${accountBox()}</div>
    <div class="card"><div class="card-h"><h2><span class="ic">${icon('grad', 18)}</span>${esc(t('te_edu'))}</h2></div>${edu}</div>
    ${today}
    <div class="card"><div class="card-h"><h2><span class="ic">${icon('award', 18)}</span>${esc(t('te_tab_ach'))}</h2>${T.ach.length > 3 ? `<button class="btn ghost sm" data-go="ach">${esc(t('te_tab_ach'))} →</button>` : ''}</div>
      ${T.ach.length ? `<ul class="te-ach">${T.ach.slice(0, 3).map(a => `<li>${icon('award', 16)}<span>${esc(L4(a))}</span></li>`).join('')}</ul>` : `<p class="muted">${esc(t('te_no_ach'))}</p>`}</div>
  </div>${staffCard()}`;
}
function accountBox() {
  if (!isAdmin()) return '';
  const linked = ROW && ROW.profile_id;
  return `<div class="te-accbox"><div><small>${esc(t('te_account'))}</small><b>${linked ? `<span class="okmark">${icon('check', 14)}</span> ${esc(ACC ? ACC.full_name : t('sp_acc_yes'))}` : esc(t('sp_acc_no'))}</b>
      <p class="muted small">${esc(t('te_acc_note'))}</p></div>
    ${linked ? `<button class="btn ghost sm" type="button" data-act="unlink">${esc(t('lk_unlink'))}</button>` : `<button class="btn sm" type="button" data-act="link">${icon('user', 14)} ${esc(t('lk_link'))}</button>`}</div>`;
}
// Today's lessons, with the current one marked (Tashkent time)
function nowParts() {
  const p = {}; new Intl.DateTimeFormat('en-US', { timeZone: 'Asia/Samarkand', weekday: 'short', hour: 'numeric', minute: 'numeric', hour12: false }).formatToParts(new Date()).forEach(x => { p[x.type] = x.value; });
  return { d: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'].indexOf(p.weekday), m: (+p.hour % 24) * 60 + +p.minute };
}
const toMin = (s) => { const [h, m] = s.split(':').map(Number); return h * 60 + m; };
function todayLessons() {
  const n = nowParts(); if (n.d < 0 || n.d > 4) return '';
  const ls = T.sched.filter(x => x[0] === n.d).sort((a, b) => a[1] - b[1]);
  if (!ls.length) return '';
  return `<div class="card"><div class="card-h"><h2><span class="ic">${icon('clock', 18)}</span>${esc(t('te_today'))}</h2><button class="btn ghost sm" data-go="timetable">${esc(t('te_tab_timetable'))} →</button></div>
    <ul class="te-today">${ls.map(([d, p, c, s, col]) => {
      const b = TD.bells[p - 1] || ['', ''], on = b[0] && n.m >= toMin(b[0]) && n.m < toMin(b[1]), past = b[1] && n.m >= toMin(b[1]);
      return `<li class="${on ? 'on' : past ? 'past' : ''}" style="--sc:${esc(col)}"><span class="te-p">${p}</span><span class="te-t">${esc(b[0])}–${esc(b[1])}</span><b>${esc(c)}</b><span>${esc(L4(s))}</span>${on ? `<em>${esc(t('te_now'))}</em>` : ''}</li>`;
    }).join('')}</ul></div>`;
}

/* ---------- Timetable ---------- */
function paneTimetable() {
  if (!T.sched.length) return `<div class="card">${emptyState('calendar', t('te_no_lessons'))}</div>`;
  const days = t('te_days').split(','), n = nowParts(), maxP = Math.max(...T.sched.map(x => x[1]), 1);
  const at = {}; T.sched.forEach(([d, p, c, s, col]) => { (at[d + '-' + p] = at[d + '-' + p] || []).push({ c, s, col }); });
  let rows = '';
  for (let p = 1; p <= maxP; p++) {
    const b = TD.bells[p - 1] || ['', ''];
    rows += `<tr><th><b>${p}</b><small>${esc(b[0])}<br>${esc(b[1])}</small></th>` + [0, 1, 2, 3, 4].map(d => {
      const xs = at[d + '-' + p] || [], on = d === n.d && b[0] && n.m >= toMin(b[0]) && n.m < toMin(b[1]);
      return `<td class="${d === n.d ? 'td-today' : ''}${on ? ' td-now' : ''}">${xs.map(x => `<div class="te-cell" style="--sc:${esc(x.col)}"><b>${esc(x.c)}</b><small>${esc(L4(x.s))}</small></div>`).join('')}</td>`;
    }).join('') + '</tr>';
  }
  return `<div class="card"><div class="card-h"><h2><span class="ic">${icon('calendar', 18)}</span>${esc(t('te_tab_timetable'))}</h2>${T.lpw ? `<small class="muted">${esc(t('te_per_week', { n: T.lpw }))}</small>` : ''}</div>
    <div class="te-tt-wrap"><table class="te-tt"><thead><tr><th></th>${days.map((x, d) => `<th class="${d === n.d ? 'td-today' : ''}">${esc(x)}</th>`).join('')}</tr></thead><tbody>${rows}</tbody></table></div></div>`;
}

/* ---------- Classes ---------- */
function paneClasses() {
  if (!T.classes.length && !T.head.length) return `<div class="card">${emptyState('users', t('te_no_lessons'))}</div>`;
  const pub = (c) => PUBP() + 'classes/' + c.toLowerCase() + '/';
  return `<div class="card"><div class="card-h"><h2><span class="ic">${icon('users', 18)}</span>${esc(t('te_tab_classes'))}</h2></div>
    <div class="te-classes">${T.classes.map(x => `<div class="te-cls${T.head.includes(x.c) ? ' head' : ''}">
        <b>${esc(x.c)}</b><span>${x.s.map(s => esc(L4(s))).join(', ')}</span><small class="muted">${esc(t('te_per_week', { n: x.n }))}</small>
        ${T.head.includes(x.c) ? `<span class="te-tag head">${icon('users', 13)} ${esc(t('sp_head'))}</span>` : ''}
        <a class="btn ghost sm" href="${esc(pub(x.c))}" target="_blank" rel="noopener">${esc(t('te_open_class'))} ↗</a></div>`).join('')}
      ${T.head.filter(c => !T.classes.some(x => x.c === c)).map(c => `<div class="te-cls head"><b>${esc(c)}</b><span class="te-tag head">${icon('users', 13)} ${esc(t('sp_head'))}</span><a class="btn ghost sm" href="${esc(pub(c))}" target="_blank" rel="noopener">${esc(t('te_open_class'))} ↗</a></div>`).join('')}
    </div></div>`;
}

/* ---------- Achievements ---------- */
function paneAch() {
  return `<div class="card"><div class="card-h"><h2><span class="ic">${icon('award', 18)}</span>${esc(t('te_tab_ach'))}</h2></div>
    ${T.ach.length ? `<ul class="te-ach">${T.ach.map(a => `<li>${icon('award', 16)}<span>${esc(L4(a))}</span></li>`).join('')}</ul>` : emptyState('award', t('te_no_ach'))}
    <p class="muted small">${esc(t('sp_ach_src'))}</p></div>`;
}

/* ---------- Contact ---------- */
function paneContact() {
  const rows = [];
  const ph = CT && (CT.phone || (CT.tg && CT.tg[0] === '+' ? CT.tg : ''));
  if (ph) rows.push(`<li class="call"><span class="tpci">${icon('send', 20)}</span><div><small>${esc(t('te_phone'))}</small><b>${esc(fmtPhone(ph))}</b></div><a class="btn sm" href="${esc(telHref(ph))}">${esc(t('te_call'))}</a></li>`);
  if (CT && CT.tg) rows.push(`<li class="tg"><span class="tpci">${icon('chat', 20)}</span><div><small>Telegram</small><b>${esc(CT.tg[0] === '+' ? fmtPhone(CT.tg) : '@' + CT.tg)}</b></div><a class="btn sm" href="https://t.me/${esc(CT.tg)}" target="_blank" rel="noopener">${esc(t('te_write'))}</a></li>`);
  if (T.email) rows.push(`<li class="mail"><span class="tpci">${icon('send', 20)}</span><div><small>${esc(t('te_email'))}</small><b>${esc(T.email)}</b></div><a class="btn sm" href="mailto:${esc(T.email)}">${esc(t('te_write'))}</a></li>`);
  return `<div class="card"><div class="card-h"><h2><span class="ic">${icon('send', 18)}</span>${esc(t('te_tab_contact'))}</h2></div>
    <div class="sp-lock">${icon('lock', 16)} ${esc(t('te_contact_note'))}</div>
    ${rows.length ? `<ul class="te-contact">${rows.join('')}</ul>` : emptyState('send', t('te_no_contact'))}</div>`;
}

/* ---------- Actions ---------- */
$('box').addEventListener('click', async (e) => {
  const tb = e.target.closest('[data-tab]'); if (tb) return showTab(tb.dataset.tab);
  const go = e.target.closest('[data-go]'); if (go) { showTab(go.dataset.go); window.scrollTo({ top: $('pane').offsetTop - 90, behavior: 'smooth' }); return; }
  const b = e.target.closest('[data-act]'); if (!b) return;
  if (b.dataset.act === 'link') teLinkDialog();
  if (b.dataset.act === 'unlink') {
    if (!(await ask(t('lk_unlink_q'), { key: 'lk_unlink_q' }))) return;
    const { error } = await sb.rpc('link_teacher_account', { p_slug: T.slug, p_profile: null });
    if (error) return toast(niceError(error), 'err');
    toast(t('lk_unlinked_ok')); if (A) await loadLeader(A.slug); else await load(T.slug);
  }
});
window.addEventListener('hashchange', () => { if (A) showLTab(location.hash.slice(1)); else if (T) showTab(location.hash.slice(1)); });

async function teLinkDialog() {
  const d = lkDialog(); document.getElementById('lkH').textContent = t('te_lk_for', { n: L4(T.n) });
  document.getElementById('lkBody').innerHTML = `<div class="skel" style="height:120px"></div>`; d.showModal();
  const [a, r] = await Promise.all([sb.from('profiles').select('id, full_name, role, created_at').in('role', ['teacher', 'admin']), sb.from('teachers').select('profile_id')]);
  if (a.error) { document.getElementById('lkBody').innerHTML = emptyState('x', niceError(a.error)); return; }
  const taken = new Set((r.data || []).map(x => x.profile_id).filter(Boolean));
  const score = (acc) => Math.max(lkScore(acc.full_name, null, { full_name: T.n[0], current_class_id: null }), lkScore(acc.full_name, null, { full_name: T.cy, current_class_id: null }));
  const draw = (q) => {
    const list = (a.data || []).filter(x => !taken.has(x.id)).map(x => ({ x, sc: score(x) }))
      .filter(o => !q || nameMatches(normName(o.x.full_name), q)).sort((p, q2) => q2.sc - p.sc).slice(0, 30);
    document.getElementById('lkList').innerHTML = list.length ? list.map(({ x, sc }) => `<div class="lk-row"><span class="avatar sm">${esc(initials(x.full_name))}</span>
      <div class="lk-who"><b>${esc(x.full_name)}</b><small>${esc(t('role_' + x.role))} · ${esc(t('lk_signed', { d: fmtDate(x.created_at) }))}</small></div>
      <div class="lk-sc">${lkBar(sc)}</div><button class="btn sm" type="button" data-tacc="${x.id}">${icon('check', 15)} ${esc(t('lk_link'))}</button></div>`).join('') : emptyState('user', t('te_lk_none'));
  };
  document.getElementById('lkBody').innerHTML = `<p class="muted small">${esc(t('te_acc_note'))}</p><div class="search"><span>${icon('search', 16)}</span><input id="lkQ" type="search" autocomplete="off" placeholder="${esc(t('lk_search_a'))}"></div><div id="lkList" class="lk-list"></div>`;
  draw(''); document.getElementById('lkQ').oninput = (e) => draw(e.target.value);
  document.getElementById('lkList').onclick = async (e) => {
    const b = e.target.closest('[data-tacc]'); if (!b) return; b.disabled = true;
    const { error } = await sb.rpc('link_teacher_account', { p_slug: T.slug, p_profile: b.dataset.tacc });
    if (error) { toast(niceError(error), 'err'); b.disabled = false; return; }
    toast(t('lk_linked_ok')); d.close(); if (A) await loadLeader(A.slug); else await load(T.slug);
  };
}

/* ===================== Administration staff (teacher.html?a=slug) ===================== */
let A = null;
async function loadLeader(slug) {
  A = TD && (TD.leaders || []).find(x => x.slug === slug);
  if (!A) { $('nav').innerHTML = navHtml('te_title', ME.profile); hydrateIcons(); return fail(t('te_not_found')); }
  const r = await sb.from('teachers').select('slug, profile_id').eq('slug', slug).maybeSingle();
  ROW = r.data; ACC = null;
  const mine = ROW && ROW.profile_id === ME.user.id;
  $('nav').innerHTML = navHtml(mine ? (isAdmin() ? 'te_my_profile' : 'te_my') : 'te_title', ME.profile);
  if (isAdmin() && ROW && ROW.profile_id) { const { data } = await sb.from('profiles').select('id, full_name, role').eq('id', ROW.profile_id).maybeSingle(); ACC = data; }
  // T is what the shared link dialog / buttons use
  T = { slug: A.slug, n: A.n, cy: A.cy };
  await loadStaffRecord(slug);
  renderLeader(mine);
}
function renderLeader(mine) {
  document.title = L4(A.n) + ' · ' + t('portal');
  const all = TD.leaders, k = all.indexOf(A), go = (j) => { const x = all[(j + all.length) % all.length]; return x.teacher ? 'teacher.html?s=' + x.teacher : 'teacher.html?a=' + x.slug; };
  $('stepNav').hidden = false; $('prevS').href = go(k - 1); $('nextS').href = go(k + 1); $('stepPos').textContent = `${k + 1} / ${all.length} · ${t('te_admin')}`;
  const boss = A.boss && all.find(x => x.slug === A.boss);
  const ph = A.ph ? '/' + A.ph : '';
  const tabs = [['overview', 'home'], ['duties', 'check'], ['team', 'users'], ['contact', 'send']];
  $('box').innerHTML = `
  <section class="card sp-hero te-hero" style="--cc:${esc(A.col)}">
    <div class="sp-photo${ph ? ' has' : ''}" style="--c:${nameColor(A.cy)}">${ph ? `<img src="${esc(ph)}" alt="">` : esc(initials(L4(A.n)))}</div>
    <div class="sp-id">
      <div class="sp-badges"><span class="badge te-catb">${icon('shield', 12)} ${esc(t('te_admin'))}</span>${mine ? `<span class="badge st-studying">${esc(t('te_my_profile'))}</span>` : ''}</div>
      <h1>${esc(L4(A.n))}</h1>
      <div class="sp-meta">
        <span class="sp-chip te-rolechip" style="--rc:${esc(A.col)}">${icon('shield', 15)} ${esc(L4(A.rn))}</span>
        ${A.extra.map(e => `<span class="sp-chip">${icon('globe', 15)} ${esc(L4(e))}</span>`).join('')}
        ${boss ? `<a class="sp-chip" href="teacher.html?a=${esc(boss.slug)}">${icon('user', 15)} ${esc(t('te_reports_to'))}: <b>${esc(L4(boss.n))}</b></a>` : ''}
      </div>
      <div class="sp-acts">
        ${A.phone ? `<a class="btn sm" href="${esc(telHref(A.phone))}">${icon('send', 15)} ${esc(t('te_call'))}</a>` : ''}
        ${A.tg ? `<a class="btn ghost sm" href="https://t.me/${esc(A.tg)}" target="_blank" rel="noopener">${icon('chat', 15)} Telegram</a>` : ''}
        <a class="btn ghost sm" href="${esc(PUBP() + A.sub)}" target="_blank" rel="noopener">${icon('globe', 15)} ${esc(t('sp_public'))}</a>
      </div>
    </div>
    <div class="sp-kpis">
      ${kpi(A.duties.length, t('te_duties'), 'check')}
      ${kpi(A.info.length || '—', t('te_background'), 'grad')}
      ${kpi(all.filter(x => x.boss === A.slug).length || '—', t('te_reports_n'), 'users')}
    </div>
  </section>
  <nav class="subtabs sp-tabs" role="tablist">${tabs.map(([k2, ic]) => `<button type="button" role="tab" data-ltab="${k2}">${icon(ic, 16)} <span>${esc(t('te_tab_' + k2))}</span></button>`).join('')}</nav>
  <div id="pane"></div>`;
  hydrateIcons();
  showLTab((location.hash || '#overview').slice(1));
}
function showLTab(k) {
  if (!['overview', 'duties', 'team', 'contact'].includes(k)) k = 'overview';
  document.querySelectorAll('.sp-tabs [data-ltab]').forEach(b => { const on = b.dataset.ltab === k; b.classList.toggle('on', on); b.setAttribute('aria-selected', on); });
  history.replaceState(null, '', '#' + k);
  $('pane').innerHTML = ({ overview: lOverview, duties: lDuties, team: lTeam, contact: lContact }[k])();
  hydrateIcons();
}
function lDutyList(xs) { return `<ul class="te-duty">${xs.map(d => `<li><span>${icon('check', 15)}</span>${esc(L4(d))}</li>`).join('')}</ul>`; }
function lOverview() {
  return `<div class="sp-grid">
    <div class="card"><div class="card-h"><h2><span class="ic">${icon('check', 18)}</span>${esc(t('te_duties'))}</h2></div>${A.duties.length ? lDutyList(A.duties) : `<p class="muted">${esc(t('te_no_info'))}</p>`}${leaderAccBox()}</div>
    <div class="card"><div class="card-h"><h2><span class="ic">${icon('grad', 18)}</span>${esc(t('te_background'))}</h2></div>
      ${A.info.length ? `<ul class="te-ach">${A.info.map(x => `<li>${icon('award', 16)}<span>${esc(L4(x))}</span></li>`).join('')}</ul>` : `<p class="muted">${esc(t('te_no_info'))}</p>`}</div>
  </div>${staffCard()}`;
}
function leaderAccBox() {
  if (!isAdmin()) return '';
  const linked = ROW && ROW.profile_id;
  return `<div class="te-accbox"><div><small>${esc(t('te_account'))}</small><b>${linked ? `<span class="okmark">${icon('check', 14)}</span> ${esc(ACC ? ACC.full_name : t('sp_acc_yes'))}` : esc(t('sp_acc_no'))}</b>
      <p class="muted small">${esc(t('te_lead_acc_note'))}</p></div>
    ${linked ? `<button class="btn ghost sm" type="button" data-act="unlink">${esc(t('lk_unlink'))}</button>` : `<button class="btn sm" type="button" data-act="link">${icon('user', 14)} ${esc(t('lk_link'))}</button>`}</div>`;
}
function lDuties() { return `<div class="card"><div class="card-h"><h2><span class="ic">${icon('check', 18)}</span>${esc(t('te_duties'))}</h2></div>${A.duties.length ? lDutyList(A.duties) : emptyState('check', t('te_no_info'))}</div>`; }
function lTeam() {
  const all = TD.leaders, card = (x) => `<a class="te-orgmini${x === A ? ' me' : ''}" href="${x.teacher ? 'teacher.html?s=' + esc(x.teacher) : 'teacher.html?a=' + esc(x.slug)}" style="--cc:${esc(x.col)}">
      <span class="te-ph sm" style="--c:${nameColor(x.cy)}">${x.ph ? `<img src="/${esc(x.ph)}" alt="" loading="lazy">` : esc(initials(L4(x.n)))}</span><span><b>${esc(L4(x.n))}</b><small>${esc(L4(x.rn))}</small></span></a>`;
  return `<div class="card"><div class="card-h"><h2><span class="ic">${icon('users', 18)}</span>${esc(t('te_team'))}</h2></div>
    <div class="te-tree">${[0, 1, 2].map(v => all.filter(x => x.lv === v)).filter(g => g.length).map(g => `<div class="te-treerow">${g.map(card).join('')}</div>`).join('<div class="te-treeline"></div>')}</div></div>`;
}
function lContact() {
  const rows = [];
  if (A.phone) rows.push(`<li class="call"><span class="tpci">${icon('send', 20)}</span><div><small>${esc(t('te_phone'))}</small><b>${esc(fmtPhone(A.phone))}</b></div><a class="btn sm" href="${esc(telHref(A.phone))}">${esc(t('te_call'))}</a></li>`);
  if (A.tg) rows.push(`<li class="tg"><span class="tpci">${icon('chat', 20)}</span><div><small>Telegram</small><b>@${esc(A.tg)}</b></div><a class="btn sm" href="https://t.me/${esc(A.tg)}" target="_blank" rel="noopener">${esc(t('te_write'))}</a></li>`);
  if (A.email) rows.push(`<li class="mail"><span class="tpci">${icon('send', 20)}</span><div><small>${esc(t('te_email'))}</small><b>${esc(A.email)}</b></div><a class="btn sm" href="mailto:${esc(A.email)}">${esc(t('te_write'))}</a></li>`);
  if (A.li) rows.push(`<li><span class="tpci">${icon('globe', 20)}</span><div><small>${esc(t('te_linkedin'))}</small><b>LinkedIn</b></div><a class="btn sm" href="${esc(A.li)}" target="_blank" rel="noopener">↗</a></li>`);
  return `<div class="card"><div class="card-h"><h2><span class="ic">${icon('send', 18)}</span>${esc(t('te_tab_contact'))}</h2></div>${rows.length ? `<ul class="te-contact">${rows.join('')}</ul>` : emptyState('send', t('te_no_contact'))}</div>`;
}
$('box').addEventListener('click', (e) => { const tb = e.target.closest('[data-ltab]'); if (tb) showLTab(tb.dataset.ltab); });

/* ===================== Eduerp personal record (table staff_records): administrator only ===================== */
async function loadStaffRecord(slug) {
  SR = null;
  if (!isAdmin()) return;
  const { data } = await sb.from('staff_records').select('*').eq('teacher_slug', slug).maybeSingle();
  SR = data;
}
function staffCard() {
  if (!isAdmin() || !SR) return '';
  const R = SR, d = (x) => x || '—';
  const pos = (R.positions || []).map(p => [p.position, p.subject, p.employment].filter(Boolean).join(' · ')).filter(Boolean);
  const doc = R.document ? [R.document.type, [R.document.series, R.document.number].filter(Boolean).join(' '), R.document.issued ? t('sr_doc_issued', { d: R.document.issued }) : '', R.document.expires ? t('sr_doc_until', { d: R.document.expires }) : ''].filter(Boolean).join(' · ') : '';
  const facts = [
    pos.length ? fact(t('te_pos'), pos.map(esc).join('<br>'), 'flag') : '',
    fact(t('sp_birth'), R.birth_date ? esc(fmtDate(R.birth_date)) : '—', 'calendar'),
    fact(t('sp_gender'), esc(d(R.gender)), 'user'),
    fact(t('sp_nat'), esc([R.nationality, R.citizenship].filter(Boolean).join(' · ') || '—'), 'flag'),
    fact(t('sp_birth_place'), esc(d(R.birth_place)), 'pin'),
    fact(t('sp_live_place'), esc(d(R.live_place)), 'home'),
    fact(t('sp_phone'), R.phone ? `<a href="${esc(telHref(R.phone))}">${esc(R.phone)}</a>` : '—', 'send'),
    fact(t('sp_pinfl'), `<code>${esc(d(R.pinfl))}</code>`, 'key'),
    fact(t('sp_inn'), `<code>${esc(d(R.inn))}</code>`, 'key'),
    fact(t('sp_doc'), esc(doc || '—'), 'paste'),
    fact(t('sp_disabled'), R.is_disabled ? esc(t('yes')) : esc(t('no')), 'shield')
  ].join('');
  const list = (arr, fn) => (arr && arr.length) ? `<ul class="sp-hlist">${arr.map(fn).join('')}</ul>` : `<p class="muted">—</p>`;
  const dipl = list(R.diplomas, x => `<li><b>${esc(x.institution_name || '—')}</b><div class="small">${esc([x.edu_type_name, x.degree_name, x.speciality_name, x.speciality_code].filter(Boolean).join(' · '))}</div>
    <small class="muted">${esc([x.edu_starting_date && (x.edu_starting_date + ' — ' + (x.edu_finishing_date || '')), x.edu_form_name, (x.diploma_serial || x.diploma_number) ? t('sr_diploma') + ' ' + [x.diploma_serial, x.diploma_number].filter(Boolean).join(' ') : '', x.diploma_given_date, x.status_name].filter(Boolean).join(' · '))}</small></li>`);
  const qual = list(R.qual_categories, x => `<li><b>${esc(x.qualificationcategoryname || '—')}</b>${x.schoolsubjectname ? ' · ' + esc(x.schoolsubjectname) : ''}
    <small class="muted"> ${esc([x.startdate && (x.startdate + ' — ' + (x.isindefinitely ? '∞' : (x.enddate || ''))), x.totalball ? t('sr_ball', { n: x.totalball }) : '', x.givenorganization, x.statusname].filter(Boolean).join(' · '))}</small></li>`);
  const cert = list(R.certificates, x => `<li><b>${esc(x.edustudycertificatetypename || '—')}</b>${x.edustudycertificatetypeleveltablename ? ` <span class="badge st-studying">${esc(x.edustudycertificatetypeleveltablename)}</span>` : ''}${x.result ? ' · ' + esc(x.result) : ''}
    <small class="muted"> ${esc([x.schoolsubjectname, x.givenorganization, [x.documentseries, x.documentnumber].filter(Boolean).join(' '), x.startdate && (x.startdate + ' — ' + (x.enddate || '')), x.statusname].filter(Boolean).join(' · '))}</small></li>`);
  const rel = (R.relatives || []).length ? `<h3>${icon('users', 16)} ${esc(t('sr_relatives'))}</h3>` + list(R.relatives, x => `<li><b>${esc(x.name || '—')}</b> <small class="muted">${esc([x.relation, x.birth_date].filter(Boolean).join(' · '))}</small><div>${esc(t('sp_pinfl'))}: <code>${esc(x.pinfl || '—')}</code></div></li>`) : '';
  return `<div class="card sp-idn"><div class="sp-lock">${icon('shield', 16)} ${esc(t('sp_idn_lock'))}</div>
    <div class="card-h"><h2><span class="ic">${icon('key', 18)}</span>${esc(t('sr_card'))}</h2><small class="muted">Eduerp · ${esc(fmtDate(R.synced_at))}</small></div>
    <div class="sp-facts">${facts}</div>
    <h3>${icon('grad', 16)} ${esc(t('sr_diplomas'))}</h3>${dipl}
    <h3>${icon('star', 16)} ${esc(t('sr_quals'))}</h3>${qual}
    <h3>${icon('award', 16)} ${esc(t('sp_certs'))}</h3>${cert}
    ${rel}</div>`;
}
