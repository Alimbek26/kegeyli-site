// ===== Student profile (school records, phase 1) =====
// Who sees what (enforced by the database, sql/06-records-core.sql):
//   teachers + admin: every student · students: only their own record (students.profile_id = their account)
//   personal details (student_private): admin, the class's head teacher, the student themself
//   edits: admin and the class's head teacher · change log: admin only
// Public facts (Term I summative assessment, achievements, photo) come from data/students.json, made by the site build from public pages.
const $ = (id) => document.getElementById(id);
let ME = null, ACC = null, S = null, CLASSES_ALL = [], YEARS = [], PRIV = null, PRIV_ERR = null, ENR = [], AUDIT = null, PUB = null, IDN = null, CERTS = [], PUBALL = null, HEADROW = null, MATES = [];
const params = new URLSearchParams(location.search);
const L4 = (a) => (Array.isArray(a) ? a[{ kaa: 0, en: 1, uz: 2, ru: 3 }[LANG]] : a);
const isAdmin = () => ME.profile.role === 'admin';
const classById = (id) => CLASSES_ALL.find(c => c.id === id);
let canEdit = false, canPriv = false, own = false;
let NOTE_DRAFT = null;
let EXTRA = null, EXTRA_ERR = null, SNOTES = [], SNAMES = {}, PHOTO_SIGNED = '', UAPPS = null, UNAMES = {}, SLET = null;

(async () => {
  ME = await getMe();
  if (!ME) return location.replace('index.html?next=' + encodeURIComponent(location.pathname + location.search));
  fillUser(ME.profile, ME.user);
  $('nav').innerHTML = navHtml(isStaff(ME.profile) ? 'students' : 'sp_my', ME.profile);
  hydrateIcons();
  let id = params.get('id');
  if (!id && !isStaff(ME.profile)) {   // a student opening "my record"
    const { data } = await sb.from('students').select('id').eq('profile_id', ME.user.id).maybeSingle();
    if (!data) return fail(t('sp_not_linked'), 'user');
    id = data.id;
  }
  if (!id) return location.replace('students.html');
  await load(id);
})();

function fail(msg, ic = 'search') {
  $('box').innerHTML = `<div class="card">${emptyState(ic, msg)}</div>`;
  document.title = t('sp_title') + ' · ' + t('portal');
}

async function load(id) {
  if (typeof SDM !== 'undefined') SDM.reset();
  if (typeof SJR !== 'undefined') SJR.reset();
  if (typeof SQX !== 'undefined') SQX.reset();
  if (typeof ECO !== 'undefined') ECO.reset();
  if (typeof UMX !== 'undefined') UMX.reset();
  // essay coach tab (student-essay.js, sql/174): counsellors + admins only; asked once per browser tab
  if (typeof ECO !== 'undefined' && isStaff(ME.profile)) await ECO.check();
  const [s, c, y, e, pub] = await Promise.all([
    sb.from('students').select('*').eq('id', id).maybeSingle(),
    fetchAll(() => sb.from('classes').select('id, year_id, name, grade, letter').order('id')),
    sb.from('academic_years').select('*').order('id', { ascending: false }),
    sb.from('enrollments').select('*').eq('student_id', id).order('from_date'),
    PUBALL ? Promise.resolve(PUBALL) : fetch('data/students.json', { cache: 'no-cache' }).then(r => r.ok ? r.json() : null).catch(() => null)
  ]);
  if (s.error || !s.data) return fail(s.error && tableMissing(s.error) ? t('sr_not_ready') : t('sp_not_found'));
  S = s.data; CLASSES_ALL = c.data || []; YEARS = y.data || []; ENR = e.data || []; PUBALL = pub;
  own = S.profile_id === ME.user.id;
  // names were updated from Eduerp (Dec 2026); the public file may still use the name the student was imported with
  const oldName = (S.import_key || '').startsWith('roster:') ? S.import_key.split(':').slice(2).join(':') : '';
  PUB = PUBALL?.students?.[S.full_name] || (oldName && PUBALL?.students?.[oldName]) || null;
  const cls = classById(S.current_class_id);
  HEADROW = cls && PUBALL?.heads?.[cls.name] || null;
  // head teacher in the portal (teacher_classes) — decides edit rights together with the database rules
  let isHead = false;
  if (cls && isStaff(ME.profile)) {
    const { data } = await sb.from('teacher_classes').select('profile_id').eq('class_id', cls.id).eq('role', 'head').eq('profile_id', ME.user.id);
    isHead = !!(data && data.length);
  }
  canEdit = isAdmin() || isHead;
  canPriv = canEdit || own;
  const jobs = [];
  if (canPriv) jobs.push(sb.from('student_private').select('*').eq('student_id', S.id).maybeSingle().then(r => { PRIV = r.data; PRIV_ERR = r.error; }));
  IDN = null; CERTS = [];
  jobs.push(sb.from('student_exam_certificates').select('*').eq('student_id', S.id).order('valid_from', { ascending: false }).then(r => { CERTS = r.data || []; }));
  if (isAdmin()) jobs.push(sb.from('student_identity').select('*').eq('student_id', S.id).maybeSingle().then(r => { IDN = r.data; }));
  if (isAdmin()) jobs.push(sb.from('audit_log').select('*').in('table_name', ['students', 'student_private', 'enrollments'])
    .or([`row_id.eq.${S.id}`, `changed->>student_id.eq.${S.id}`].concat(ENR.length ? [`row_id.in.(${ENR.map(x => x.id).join(',')})`] : []).join(',')).order('at', { ascending: false }).limit(60).then(r => { AUDIT = r.error ? [] : r.data; }));
  ACC = null;
  if (S.profile_id && isStaff(ME.profile)) jobs.push(sb.from('profiles').select('id, full_name, class_name, created_at').eq('id', S.profile_id).maybeSingle().then(r => { ACC = r.data; }));
  if (isStaff(ME.profile) && cls) jobs.push(sb.from('students').select('id, full_name, status').eq('current_class_id', cls.id).order('full_name').then(r => { MATES = r.data || []; }));
  EXTRA = null; SNOTES = []; PHOTO_SIGNED = '';
  UAPPS = null; SLET = null;
  // letters and documents (letter desk): the database shows each person only the ones they may see
  jobs.push(sb.from('uni_letters').select('id, kind, status, teacher_id, due_date, letter_no, revoked_at, verify_count').eq('student_id', S.id).order('created_at', { ascending: false }).then(async r => {
    if (r.error) return; SLET = r.data || [];
    const ids = [...new Set(SLET.map(x => x.teacher_id))].filter(x => !SNAMES[x]);
    if (ids.length) { const { data } = await sb.rpc('task_names', { ids }); (data || []).forEach(p => { SNAMES[p.id] = p.full_name; }); }
  }));
  jobs.push(sb.from('uni_applications').select('id, stage, university_id, program, intake_year, scholarship_note, notes').eq('student_id', S.id).then(async r => {
    if (r.error || !r.data) return; UAPPS = r.data;
    const ids = [...new Set(UAPPS.map(a => a.university_id))];
    if (ids.length) { const u = await sb.from('universities').select('id, name, country').in('id', ids); UNAMES = Object.fromEntries((u.data || []).map(x => [x.id, x])); }
  }));
  if (canEdit && typeof sdLoad === 'function') jobs.push(sdLoad(S.id));
  if (canPriv) jobs.push(sb.from('student_profile_extra').select('*').eq('student_id', S.id).maybeSingle().then(r => { EXTRA = r.error ? null : r.data; EXTRA_ERR = r.error; }));
  if (canEdit) jobs.push(sb.from('student_notes').select('*').eq('student_id', S.id).order('created_at', { ascending: false }).then(async r => {
    SNOTES = r.error ? [] : (r.data || []);
    const ids = [...new Set(SNOTES.map(n => n.author_id))].filter(x => !SNAMES[x]);
    if (ids.length) { const { data } = await sb.rpc('task_names', { ids }); (data || []).forEach(p => { SNAMES[p.id] = p.full_name; }); }
  }));
  await Promise.all(jobs);
  // a photo uploaded in the portal (private, staff only); otherwise the photo from the school website
  if (EXTRA?.photo_path) { try { PHOTO_SIGNED = (await filesApi({ action: 'sign-download', id: EXTRA.photo_path.slice(3) })).url || ''; } catch (_) { PHOTO_SIGNED = ''; } }
  render();
}

/* ---------- small pieces ---------- */
const photoUrl = () => PHOTO_SIGNED || (PUB && PUB.ph ? (/^https:\/\//.test(PUB.ph) ? PUB.ph : '/' + PUB.ph) : '');
function ageOf(d) {
  if (!d) return null;
  const b = new Date(d + 'T00:00:00'), n = new Date();
  let a = n.getFullYear() - b.getFullYear();
  if (n.getMonth() < b.getMonth() || (n.getMonth() === b.getMonth() && n.getDate() < b.getDate())) a--;
  return a;
}
const tel = (p) => p ? `<a href="tel:${esc(p.replace(/[^\d+]/g, ''))}">${esc(p)}</a>` : '—';
const fact = (label, value, ic) => `<div class="sp-fact">${ic ? `<span class="ic">${icon(ic, 18)}</span>` : ''}<div><small>${esc(label)}</small><b>${value}</b></div></div>`;
const pubLink = (sub) => '/' + ({ kaa: '', en: 'en/', uz: 'uz/', ru: 'ru/' }[LANG]) + sub;
function yearsAtSchool() {
  const y0 = S.admission_year || (ENR[0] && +String(ENR[0].from_date).slice(0, 4));
  if (!y0) return null;
  const n = S.left_on ? new Date(S.left_on + 'T00:00:00') : new Date(), sy =n.getMonth() >= 8 ? n.getFullYear() : n.getFullYear() - 1;   // school year starts in September
  return Math.max(0, sy - y0) + 1;
}

/* ---------- page ---------- */
function render() {
  const cls = classById(S.current_class_id);
  document.title = S.full_name + ' · ' + t('portal');
  if (!isStaff(ME.profile)) { $('backLink').href = 'dashboard.html'; $('backLink').querySelector('[data-i18n]').textContent = t('dashboard'); }
  // previous / next student in the same class
  if (MATES.length > 1) {
    const k = MATES.findIndex(m => m.id === S.id), go = (j) => 'student.html?id=' + MATES[(j + MATES.length) % MATES.length].id + location.hash;
    $('stepNav').hidden = false; $('prevS').href = go(k - 1); $('nextS').href = go(k + 1);
    $('stepPos').textContent = `${k + 1} / ${MATES.length}`;
  }
  const ph = photoUrl();
  const yrs = yearsAtSchool();
  const heroActs = [
    canEdit ? `<button class="btn sm" type="button" data-act="edit">${icon('edit', 15)} ${esc(t('sp_edit'))}</button>` : '',
    `<button class="btn ghost sm" type="button" data-act="sheet">${icon('file', 15)} ${esc(t('sp_report'))}</button>`,
    PUB ? `<a class="btn ghost sm" href="${esc(pubLink(PUB.sub))}" target="_blank" rel="noopener">${icon('globe', 15)} ${esc(t('sp_public'))}</a>` : '',
    FEATURES.portfolio && canPriv ? `<a class="btn ghost sm" href="portfolio.html${own ? '' : '?id=' + esc(S.id)}">${icon('star', 15)} ${esc(t('po_title'))}</a>` : '',
    // teachers: tell the psychologist about this pupil (psych.html, sql/51)
    isStaff(ME.profile) && FEATURES.psych && S.status === 'studying' ? `<a class="btn ghost sm" href="psych.html#refer:${esc(S.id)}">${icon('heart', 15)} ${esc(t('sp_refer_psy'))}</a>` : ''
  ].join('');
  const tabs = [['overview', 'home'], ['future', 'star'], ['personal', 'lock'], ['results', 'chart']]
    .concat(sjrOn() ? [['journal', 'quiz']] : [])
    .concat(dtmOn() ? [['dtm', 'flag']] : []).concat(sqxOn() ? [['paper', 'quiz']] : []).concat(ecoOn() ? [['essay', 'edit'], ['match', 'compass']] : []).concat([['ach', 'award']])
    .concat(canEdit ? [['notes', 'chat']] : []).concat([['history', 'clock']]);
  $('box').innerHTML = `
  <section class="card sp-hero">
    <div class="sp-photo${ph ? ' has' : ''}" style="--c:${nameColor(S.full_name)}">${ph ? `<img src="${esc(ph)}" alt="">` : esc(initials(S.full_name))}
      ${canEdit ? `<label class="sp-photo-btn" title="${esc(t('spx_photo'))}">${icon('camera', 16)}<span class="sr-only">${esc(t('spx_photo'))}</span><input type="file" accept="image/*" data-photo-in hidden></label>` : ''}</div>
    <div class="sp-id">
      <div class="sp-badges">${statusBadge(S.status)}${own ? `<span class="badge st-studying">${esc(t('sp_my'))}</span>` : ''}</div>
      <h1>${esc(S.full_name)}</h1>
      ${S.father_name ? `<p class="sp-father muted">${esc(S.father_name)}</p>` : ''}
      <div class="sp-meta">
        ${cls ? `<span class="sp-chip cls">${icon('users', 15)} ${esc(cls.name)}</span>` : ''}
        <button type="button" class="sp-chip code" data-act="copy" title="${esc(t('sp_copy'))}"><code>${esc(S.student_code || '')}</code>${icon('paste', 14)}</button>
        ${HEADROW ? `<a class="sp-chip" href="/${{ kaa: '', en: 'en/', uz: 'uz/', ru: 'ru/' }[LANG]}teachers/${esc(HEADROW.sub)}/" target="_blank" rel="noopener">${icon('user', 15)} ${esc(t('sp_head'))}: <b>${esc(L4(HEADROW.n))}</b></a>` : ''}
      </div>
      <div class="sp-acts">${heroActs}</div>
    </div>
    <div class="sp-kpis">
      ${kpi(PUB?.test ? PUB.test.t + '%' : '—', t('sp_score'), 'chart')}
      ${kpi(PUB?.test ? `${PUB.test.rank}<small>/${PUB.test.n}</small>` : '—', t('sp_rank'), 'star')}
      ${kpi((PUB?.ach || []).length + CERTS.length, t('sp_tab_ach'), 'award')}
      ${kpi(yrs ? esc(t('sp_years_n', { n: yrs })) : '—', t('sp_in_school'), 'calendar')}
    </div>
  </section>
  <nav class="subtabs sp-tabs" role="tablist">${tabs.map(([k, ic]) => `<button type="button" role="tab" data-tab="${k}">${icon(ic, 16)} <span>${esc(t('sp_tab_' + k))}</span></button>`).join('')}</nav>
  <div id="pane"></div>`;
  hydrateIcons();
  showTab((location.hash || '#overview').slice(1));
}
function kpi(v, label, ic) { return `<div class="sp-kpi"><span class="ic">${icon(ic, 18)}</span><b>${v}</b><small>${esc(label)}</small></div>`; }
function nameColor(n) { let h = 0; for (const ch of n || '') h = (h * 31 + ch.charCodeAt(0)) % 360; return `hsl(${h} 45% 40%)`; }

// DTM points tab (student-dtm.js): grades 9–11
const dtmOn = () => typeof SDM !== 'undefined' && SDM.show(classById(S.current_class_id));
// Journal tab (student-journal.js): grades and absences from the PIIMA journal copy (sql/86)
const sjrOn = () => typeof SJR !== 'undefined' && SJR.show();
// Paper tests tab (student-qx.js): DTM paper test results (sql/119)
const sqxOn = () => typeof SQX !== 'undefined' && SQX.show();
// Essay coach tab (student-essay.js): Claude's feedback on application essays (sql/174)
const ecoOn = () => typeof ECO !== 'undefined' && ECO.show() && S.status === 'studying';
function showTab(k) {
  if (!['overview', 'future', 'personal', 'results', 'ach', 'history'].concat(canEdit ? ['notes'] : []).concat(dtmOn() ? ['dtm'] : []).concat(sjrOn() ? ['journal'] : []).concat(sqxOn() ? ['paper'] : []).concat(ecoOn() ? ['essay', 'match'] : []).includes(k)) k = 'overview';
  document.querySelectorAll('.sp-tabs [data-tab]').forEach(b => { const on = b.dataset.tab === k; b.classList.toggle('on', on); b.setAttribute('aria-selected', on); });
  history.replaceState(null, '', '#' + k);
  $('pane').innerHTML = ({ overview: paneOverview, future: paneFuture, personal: panePersonal, results: paneResults, ach: paneAch, notes: paneNotes, history: paneHistory, dtm: () => SDM.pane(), journal: () => SJR.pane(), paper: () => SQX.pane(), essay: () => ECO.pane(), match: () => UMX.pane() }[k])();
  if (k === 'personal' && canEdit && typeof sdCard === 'function') $('pane').insertAdjacentHTML('beforeend', sdCard());
  if (k === 'notes' && $('spnBody')) NOTE_DRAFT = keepDraft('student-note-' + S.id, ['spnBody'], $('spnBody').closest('.spn-new'));
  hydrateIcons();
}

/* ---------- Overview ---------- */
// A graduate's year, last class, class teacher and what they do now, from "11A klass, 2025-jılı pitkergen;
// klass basshısı X; házir: oqıwda" (graduates import). null for anyone else or a reason typed by hand.
function gradOf() {
  if (S.status !== 'graduated') return null;
  const r = S.left_reason || '', m = r.match(/^\s*(\d{1,2})\s*-?\s*([A-Za-zА-Яа-я])\s*klass/);
  if (!m) return null;
  const now = ((r.match(/házir:\s*([^;]+)/) || [])[1] || '').trim().toLowerCase();
  return { cls: m[1] + '-' + m[2].toUpperCase(), year: S.left_on ? +S.left_on.slice(0, 4) : null,
    head: ((r.match(/klass basshısı\s*([^;]+)/) || [])[1] || '').trim(),
    now: { 'oqıwda': 'study', 'jumısta': 'work', 'tayarlıqta': 'prep', 'bandsız': 'idle' }[now] || null };
}
// result of the best application: grant / kontrakt / kvota / failed
function uniResult(a) {
  if (a.stage === 'rejected') return 'failed';
  const n = (a.scholarship_note || '').toLowerCase();
  return /grant/.test(n) ? 'grant' : /kvota|quota/.test(n) ? 'kvota' : /kontrakt|contract/.test(n) ? 'kontrakt' : a.stage === 'enrolled' ? 'enrolled' : null;
}
function gradCard(G) {
  const apps = (UAPPS || []).slice().sort((a, b) => (b.stage === 'enrolled') - (a.stage === 'enrolled') || (b.intake_year || 0) - (a.intake_year || 0));
  const a = apps[0], res = a && uniResult(a), dtm = a ? ((a.notes || '').match(/DTM[^0-9]*([0-9]+(?:[.,][0-9]+)?)/) || [])[1] : '';
  const RIC = { grant: 'star', kvota: 'flag', kontrakt: 'book', enrolled: 'check', failed: 'x' };
  return `<div class="card sp-grad"><div class="card-h"><h2><span class="ic">${icon('grad', 18)}</span>${esc(t('sx_grad'))}${G.year ? ` · ${G.year}` : ''}</h2>
      ${isStaff(ME.profile) ? `<a class="btn ghost sm" href="universities.html#s${S.id}">${esc(t('un_title'))} →</a>` : ''}</div>
    <div class="sp-grad-main">
      ${a ? `<div class="sp-grad-uni"><b>${esc(UNAMES[a.university_id]?.name || '—')}</b><small class="muted">${esc(a.program || '')}</small>
        <div class="sp-grad-tags">${res ? `<span class="sx-res sx-r-${res}">${icon(RIC[res], 12)} ${esc(t('sx_res_' + res))}</span>` : ''}${dtm ? `<span class="sp-grad-dtm">${esc(t('sx_dtm'))} <b>${esc(dtm)}</b></span>` : ''}</div></div>`
        : `<p class="muted">${esc(t('sx_res_none'))}</p>`}
    </div>
    <div class="sp-facts">
      ${fact(t('sx_last_class'), esc(G.cls), 'users')}
      ${fact(t('sx_head'), esc(G.head || '—'), 'user')}
      ${fact(t('sx_now'), G.now ? esc(t('sx_now_' + G.now)) : '—', 'clock')}
    </div></div>`;
}
function paneOverview() {
  const G = gradOf();
  const cls = classById(S.current_class_id), yr = YEARS.find(y => y.id === cls?.year_id);
  const facts = [
    fact(G ? t('sx_last_class') : t('class'), G ? esc(G.cls) : cls ? esc(cls.name) + (yr ? ` <small class="muted">${esc(yr.id)}</small>` : '') : '—', 'users'),
    fact(t('sr_code'), `<code>${esc(S.student_code || '—')}</code>`, 'key'),
    fact(t('sp_father'), esc(S.father_name || '—'), 'user'),
    fact(t('sp_gender'), S.gender ? esc(t('sp_g_' + S.gender)) : '—', 'user'),
    fact(t('status'), statusBadge(S.status), 'flag'),
    fact(t('sr_adm_year'), esc(S.admission_year || '—') + (S.admitted_on ? ` <small class="muted">${esc(fmtDate(S.admitted_on))}</small>` : ''), 'calendar'),
    fact(t('sp_head'), HEADROW ? esc(L4(HEADROW.n)) : G && G.head ? esc(G.head) : '—', 'user'),
    S.left_on ? fact(t('sr_st_' + S.status), esc(fmtDate(S.left_on)) + (S.left_reason && !G ? ` <small class="muted">${esc(S.left_reason)}</small>` : ''), 'flag') : '',
    fact(t('sp_account'), (S.profile_id ? `<span class="okmark">${icon('check', 14)}</span> ${esc(ACC ? ACC.full_name : t('sp_acc_yes'))}${ACC && ACC.class_name ? ` <small class="muted">${esc(ACC.class_name)}</small>` : ''}` : esc(t('sp_acc_no')))
      + (isAdmin() ? `<span class="sp-acc-act">${S.profile_id ? `<button class="btn ghost sm" type="button" data-act="unlink">${esc(t('lk_unlink'))}</button>` : `<button class="btn sm" type="button" data-act="link">${icon('user', 14)} ${esc(t('lk_link'))}</button>`}</span>` : ''), 'lock')
  ].join('');
  const tst = PUB?.test;
  const testCard = tst ? `<div class="card"><div class="card-h"><h2><span class="ic">${icon('chart', 18)}</span>${esc(t('sp_test'))}</h2><button class="btn ghost sm" data-go="results">${esc(t('sp_tab_results'))} →</button></div>
      ${scoreRing(tst)}</div>` : '';
  const ach = (PUB?.ach || []).slice(0, 3);
  // latest exam certificates, so the overview is not "no achievements" for a student with certificates
  const lastCerts = CERTS.slice(0, 3).map(c => `<div class="sp-mini-cert"><span><b>${esc(c.subject || '—')}</b><small class="muted">${esc(certType(c))} · ${esc(c.valid_from ? fmtDate(c.valid_from) : '—')}</small></span>
      <span class="sp-mini-score">${c.level ? `<span class="badge st-studying">${esc(c.level)}</span>` : ''}<b>${esc(c.result || '')}</b></span></div>`).join('');
  const anyAch = ach.length || CERTS.length;
  const achCard = `<div class="card"><div class="card-h"><h2><span class="ic">${icon('award', 18)}</span>${esc(t('sp_tab_ach'))}</h2>${anyAch ? `<button class="btn ghost sm" data-go="ach">${esc(t('sp_tab_ach'))} →</button>` : ''}</div>
      ${ach.length ? `<div class="sp-ach">${ach.map(achRow).join('')}</div>` : ''}
      ${CERTS.length ? `<h3 class="sp-mini-h">${esc(t('sp_latest_certs'))} <small class="muted">${CERTS.length}</small></h3>${lastCerts}` : ''}
      ${anyAch ? '' : `<p class="muted">${esc(t('sp_no_ach'))}</p>`}</div>`;
  return `<div class="sp-grid">
    <div class="card"><div class="card-h"><h2><span class="ic">${icon('user', 18)}</span>${esc(t('sp_main'))}</h2>${canEdit ? `<button class="btn ghost sm" data-act="edit">${icon('edit', 14)} ${esc(t('sp_edit'))}</button>` : ''}</div>
      <div class="sp-facts">${facts}</div></div>
    ${G ? gradCard(G) : ''}${testCard}${achCard}
    <div class="card"><div class="card-h"><h2><span class="ic">${icon('clock', 18)}</span>${esc(t('sp_hist_classes'))}</h2></div>${timeline()}</div>
  </div>`;
}
function scoreRing(tst, noDate) {
  const r = 52, C = 2 * Math.PI * r, v = Math.max(0, Math.min(100, tst.t)), diff = Math.round((tst.t - tst.cavg) * 10) / 10;
  const col = v >= 80 ? 'var(--green)' : v >= 60 ? 'var(--teal)' : v >= 40 ? '#d97706' : 'var(--red)';
  return `<div class="sp-ring"><svg viewBox="0 0 128 128" width="128" height="128" aria-hidden="true"><circle cx="64" cy="64" r="${r}" fill="none" stroke="var(--line)" stroke-width="12"/>
      <circle cx="64" cy="64" r="${r}" fill="none" stroke="${col}" stroke-width="12" stroke-linecap="round" stroke-dasharray="${(C * v / 100).toFixed(1)} ${C.toFixed(1)}" transform="rotate(-90 64 64)"/></svg>
      <div class="sp-ring-v"><b>${tst.t}%</b><small>${tst.ok != null ? esc(t('sp_correct', { a: tst.ok, b: tst.qn })) : ''}</small></div></div>
    <ul class="sp-mini">
      <li><span>${esc(t('sp_rank'))}</span><b>${esc(t('sp_rank_v', { r: tst.rank, n: tst.n }))}</b></li>
      <li><span>${esc(t('sp_cavg'))}</span><b>${tst.cavg}%</b></li>
      <li><span>${esc(t('sp_gavg'))}</span><b>${tst.gavg}%</b></li>
      <li class="${diff >= 0 ? 'up' : 'down'}"><span>${icon(diff >= 0 ? 'up' : 'down', 14)}</span><b>${esc(t(diff >= 0 ? 'sp_above' : 'sp_below', { n: Math.abs(diff) }))}</b></li>
    </ul>${noDate ? '' : `<p class="muted small">${esc(t('sp_test_of', { d: fmtDate(tst.date) }))}</p>`}`;
}
function timeline() {
  const G = gradOf();
  if (!ENR.length && G) return `<ol class="sp-tl"><li><span class="dot"></span><div><b>${esc(G.cls)}</b>${G.year ? ` <small class="muted">${G.year - 1}/${G.year}</small>` : ''}
      <div class="small">${esc(t('sr_st_graduated'))}</div>${S.left_on ? `<small class="muted">${esc(fmtDate(S.left_on))}</small>` : ''}</div></li></ol>`;
  if (!ENR.length) return `<p class="muted">—</p>`;
  return `<ol class="sp-tl">${ENR.slice().reverse().map(e => {
    const c = classById(e.class_id);
    return `<li class="${e.to_date ? '' : 'now'}"><span class="dot"></span><div><b>${esc(c ? c.name : '?')}</b> <small class="muted">${esc(c?.year_id || '')}</small>
      <div class="small">${esc(t('sp_r_' + e.reason))}</div>
      <small class="muted">${esc(fmtDate(e.from_date))} — ${e.to_date ? esc(fmtDate(e.to_date)) : esc(t('sp_now'))}</small></div></li>`;
  }).join('')}</ol>`;
}

/* ---------- Personal details ---------- */
function panePersonal() {
  if (!canPriv) return `<div class="card">${emptyState('lock', t('sp_no_access'))}</div>`;
  if (PRIV_ERR) return `<div class="card">${emptyState('shield', niceError(PRIV_ERR))}</div>`;
  const P = PRIV || {};
  const head = `<div class="sp-lock">${icon('shield', 16)} ${esc(t('sp_private_lock'))}</div>`;
  if (!PRIV) return `<div class="card">${head}${emptyState('user', t('sp_private_none'))}${canEdit ? `<p class="center"><button class="btn" data-act="priv">${icon('plus', 16)} ${esc(t('sp_private_add'))}</button></p>` : ''}</div>`;
  const age = ageOf(P.birth_date);
  const g = (n) => {
    const nm = P['guardian' + n + '_name'], rel = P['guardian' + n + '_relation'], phn = P['guardian' + n + '_phone'], gb = P['guardian' + n + '_birth_date'];
    if (!nm && !phn) return '';
    return `<div class="sp-guard"><span class="ic">${icon('users', 18)}</span><div><small>${esc(t('sp_guardian', { n }))}${rel ? ' · ' + esc(rel) : ''}</small><b>${esc(nm || '—')}</b>${gb ? `<div class="muted small">${esc(t('sp_birth'))}: ${esc(fmtDate(gb))}</div>` : ''}<div>${tel(phn)}</div></div>
      ${phn ? `<a class="iconbtn" href="tel:${esc(phn.replace(/[^\d+]/g, ''))}" title="${esc(phn)}">${icon('send', 16)}</a>` : ''}</div>`;
  };
  return `<div class="card">${head}
    <div class="card-h"><h2><span class="ic">${icon('lock', 18)}</span>${esc(t('sp_tab_personal'))}</h2>${canEdit ? `<button class="btn ghost sm" data-act="priv">${icon('edit', 14)} ${esc(t('sp_edit'))}</button>` : ''}</div>
    <div class="sp-facts">
      ${fact(t('sp_birth'), P.birth_date ? esc(fmtDate(P.birth_date)) + (age != null ? ` <small class="muted">· ${esc(t('sp_age', { n: age }))}</small>` : '') : '—', 'calendar')}
      ${fact(t('sp_phone'), tel(P.phone), 'send')}
      ${fact(t('sp_address'), esc(P.address || '—'), 'pin')}
      ${fact(t('sp_prev'), esc(P.previous_school || '—'), 'book')}
      ${fact(t('sp_nat'), esc(P.nationality || '—'), 'flag')}
      ${fact(t('sp_citizen'), esc(P.citizenship || '—'), 'flag')}
      ${fact(t('sp_birth_place'), esc(P.birth_place || '—'), 'pin')}
      ${fact(t('sp_live_place'), esc(P.live_place || '—'), 'home')}
    </div>
    <div class="sp-guards">${g(1)}${g(2)}</div>
    ${schoolHist(P.school_history)}
    ${P.notes ? `<div class="sp-notes"><small>${esc(t('sp_notes'))}</small><p>${esc(P.notes).replace(/\n/g, '<br>')}</p></div>` : ''}
    <p class="muted small">${esc(t('sp_saved'))}: ${esc(fmtDateTime(P.updated_at))}</p></div>${identityCard()}`;
}
function schoolHist(h) {
  if (!Array.isArray(h) || !h.length) return '';
  return `<div class="sp-hist"><h3>${icon('book', 16)} ${esc(t('sp_school_hist'))}</h3><ul class="sp-hlist">${h.slice().reverse().map(x => `<li><b>${esc(x.school || '—')}</b>${x.grade ? ` · ${esc(x.grade)}` : ''}<small class="muted"> ${esc(x.from ? fmtDate(x.from) : '…')} — ${esc(x.to ? fmtDate(x.to) : t('sp_now'))}${x.place ? ' · ' + esc(x.place) : ''}</small></li>`).join('')}</ul></div>`;
}
// ID numbers, documents, disability and parents' ID numbers (table student_identity): administrator only
function identityCard() {
  if (!isAdmin() || !IDN) return '';
  const I = IDN;
  const rel = (I.relatives || []).map(r => `<li><b>${esc(nameCase(r.name) || '—')}</b> <small class="muted">${esc(r.relation === 'Ota' ? t('sp_father_rel') : r.relation === 'Ona' ? t('sp_mother_rel') : (r.relation || ''))}${r.birth_date ? ' · ' + esc(fmtDate(r.birth_date)) : ''}${r.died ? ' · †' : ''}</small><div>${esc(t('sp_pinfl'))}: <code>${esc(r.pinfl || '—')}</code></div></li>`).join('');
  const dis = I.is_disabled ? `<span class="badge st-expelled">${esc(t('yes'))}</span>` : esc(t('no'));
  return `<div class="card sp-idn"><div class="sp-lock">${icon('shield', 16)} ${esc(t('sp_idn_lock'))}</div>
    <div class="card-h"><h2><span class="ic">${icon('key', 18)}</span>${esc(t('sp_idn'))}</h2><small class="muted">Eduerp · ${esc(fmtDate(I.synced_at))}</small></div>
    <div class="sp-facts">
      ${fact(t('sp_pinfl'), `<code>${esc(I.pinfl || '—')}</code>`, 'key')}
      ${fact(t('sp_inn'), `<code>${esc(I.inn || '—')}</code>`, 'key')}
      ${fact(t('sp_doc'), esc(I.doc_type || '—') + (I.doc_series || I.doc_number ? ` <code>${esc([I.doc_series, I.doc_number].filter(Boolean).join(' '))}</code>` : '') + (I.doc_issued_on ? ` <small class="muted">${esc(fmtDate(I.doc_issued_on))}</small>` : ''), 'paste')}
      ${fact(t('sp_disabled'), dis + (I.attended_pmpk ? ` <small class="muted">· PMPK</small>` : ''), 'shield')}
    </div>
    ${rel ? `<h3>${icon('users', 16)} ${esc(t('sp_parents'))}</h3><ul class="sp-hlist">${rel}</ul>` : ''}</div>`;
}

/* ---------- Results ---------- */
function paneResults() {
  const tst = PUB?.test;
  if (!tst) return `<div class="card">${emptyState('chart', t('sp_no_test'))}</div>`;
  const subj = PUBALL.subj, keys = Object.keys(tst.s);
  const rows = keys.map(k => {
    const v = tst.s[k], [ca, ga] = tst.savg[k] || [null, null], nm = L4(subj[k]?.[0]) || k, col = subj[k]?.[1] || 'var(--teal)';
    return { k, v, ca, ga, nm, col };
  });
  // Strongest / needs attention: by the student's own score; a tie goes to the bigger gap from the class average.
  // (Before, it used only the gap, so a 100% subject could be shown as "needs more attention".)
  const gap = (r) => r.v - (r.ca ?? r.v);
  const best = rows.slice().sort((a, b) => (b.v - a.v) || (gap(b) - gap(a)))[0];
  const low = rows.slice().sort((a, b) => (a.v - b.v) || (gap(a) - gap(b)))[0];
  const showSW = rows.length > 1 && best.v !== low.v;
  const bars = rows.map(r => `<div class="sp-bar" style="--c:${r.col}">
      <div class="sp-bar-h"><b>${esc(r.nm)}</b><span><b>${r.v}%</b>${r.ca != null ? ` <small class="${r.v >= r.ca ? 'up' : 'down'}">${r.v >= r.ca ? '+' : ''}${Math.round((r.v - r.ca) * 10) / 10}</small>` : ''}</span></div>
      <div class="sp-track"><i style="width:${Math.max(2, r.v)}%"></i>${r.ca != null ? `<em class="m-c" style="left:${r.ca}%" title="${esc(t('sp_cavg'))}: ${r.ca}%"></em>` : ''}${r.ga != null ? `<em class="m-g" style="left:${r.ga}%" title="${esc(t('sp_gavg'))}: ${r.ga}%"></em>` : ''}</div>
    </div>`).join('');
  return `<div class="sp-grid">
    <div class="card"><div class="card-h"><h2><span class="ic">${icon('chart', 18)}</span>${esc(t('sp_test'))}</h2><small class="muted">${esc(t('sp_test_of', { d: fmtDate(tst.date) }))}</small></div>${scoreRing(tst, true)}
      ${showSW ? `<div class="sp-sw"><div class="up">${icon('up', 14)} <small>${esc(t('sp_strong'))}</small><b>${esc(best.nm)}</b></div><div class="down">${icon('down', 14)} <small>${esc(t('sp_grow'))}</small><b>${esc(low.nm)}</b></div></div>` : ''}</div>
    <div class="card"><div class="card-h"><h2><span class="ic">${icon('book', 18)}</span>${esc(t('sp_by_subj'))}</h2></div>${bars}
      <div class="sp-legend"><span><i class="l-s"></i>${esc(t('sp_student'))}</span><span><i class="l-c"></i>${esc(t('sp_cavg'))}</span><span><i class="l-g"></i>${esc(t('sp_gavg'))}</span></div></div>
  </div>`;
}

/* ---------- Achievements ---------- */
function achRow(a) {
  return `<div class="sp-a"><span class="em">${esc(a.e)}</span><div><b>${esc(L4(a.t))}</b><small>${esc(L4(a.d))}</small>
    <small class="muted">${esc(fmtDate(a.date))}${a.link ? ` · <a href="${esc(pubLink(a.link))}" target="_blank" rel="noopener">${esc(t('sp_public'))} ↗</a>` : ''}</small></div></div>`;
}
function paneAch() {
  const a = PUB?.ach || [];
  return `${certCard()}<div class="card"><div class="card-h"><h2><span class="ic">${icon('award', 18)}</span>${esc(t('sp_tab_ach'))}</h2></div>
    ${a.length ? `<div class="sp-ach">${a.map(achRow).join('')}</div>` : emptyState('award', t('sp_no_ach'))}
    <p class="muted small">${esc(t('sp_ach_src'))}</p></div>`;
}

// Exam certificates (national certificate, IELTS, SAT...) copied from Eduerp
function certType(c) {
  const ty = c.cert_type || '';
  if (/Chet tilini/i.test(ty)) return t('sp_cert_lang');
  if (/Umumta/i.test(ty)) return t('sp_cert_nat');
  return ty.replace(/\s*\(.*\)\s*$/, '') || '—';
}
// head teachers change only certificates added in the portal; rows copied from Eduerp are admin-only
const canCert = (c) => canEdit && (isAdmin() || !c.eduerp_id);
function certCard() {
  const addBtn = canEdit ? `<button type="button" class="btn sm" data-act="certadd">${icon('plus', 15)} ${esc(t('sc_add'))}</button>` : '';
  if (!CERTS.length) return `<div class="card"><div class="card-h"><h2><span class="ic">${icon('award', 18)}</span>${esc(t('sp_certs'))}</h2>${addBtn}</div>${emptyState('award', t('sp_no_certs'))}</div>`;
  const today = localDay(), soonD = localDay(90);
  const rows = CERTS.map(c => {
    const exp = c.valid_to && c.valid_to < today;
    const soon = !exp && c.valid_to && c.valid_to <= soonD;
    return `<tr class="${exp ? 'muted' : ''}"><td><b>${esc(c.subject || '—')}</b><small class="muted">${esc(certType(c))}${c.scope === 'international' ? ' · ' + esc(t('sp_cert_intl')) : ''}</small></td>
      <td>${c.level ? `<span class="badge st-studying">${esc(c.level)}</span>` : '—'}</td><td><b>${esc(c.result || '—')}</b></td>
      <td><code>${esc(c.cert_number || '—')}</code><small class="muted">${esc(c.issued_by || '')}</small></td>
      <td>${esc(c.valid_from ? fmtDate(c.valid_from) : '—')} — ${esc(c.valid_to ? fmtDate(c.valid_to) : '—')}${exp ? ` <small>(${esc(t('sp_cert_expired'))})</small>` : ''}${soon ? ` <span class="cert-soon">${esc(t('sp_cert_soon'))}</span>` : ''}</td>
      <td>${(c.file_key || c.file_id) ? `<button type="button" class="btn sm" data-act="certpdf" data-id="${esc(String(c.id))}">${icon('download', 14)} ${esc(t('open'))}</button>` : '<small class="muted">—</small>'}</td>
      ${canEdit ? `<td class="nowrap">${canCert(c) ? `<button type="button" class="iconbtn" data-act="certedit" data-id="${esc(String(c.id))}" title="${esc(t('sp_edit'))}">${icon('edit', 15)}</button><button type="button" class="iconbtn" data-act="certdel" data-id="${esc(String(c.id))}" title="${esc(t('delete'))}">${icon('trash', 15)}</button>` : `<small class="muted" title="${esc(t('sc_eduerp_lock'))}">${icon('lock', 14)}</small>`}</td>` : ''}</tr>`;
  }).join('');
  return `<div class="card"><div class="card-h"><h2><span class="ic">${icon('award', 18)}</span>${esc(t('sp_certs'))} <small class="muted">${CERTS.length}</small></h2>${addBtn}</div>
    <div class="table-wrap"><table class="sp-certs"><thead><tr><th>${esc(t('sp_cert_subj'))}</th><th>${esc(t('sp_cert_level'))}</th><th>${esc(t('sp_cert_result'))}</th><th>${esc(t('sp_cert_no'))}</th><th>${esc(t('sp_cert_valid'))}</th><th>${esc(t('sp_cert_file'))}</th>${canEdit ? '<th></th>' : ''}</tr></thead><tbody>${rows}</tbody></table></div>
    <p class="muted small">${esc(t(CERTS.some(c => c.eduerp_id) ? 'sp_cert_src' : 'sc_src_staff'))} ${esc(t('sp_cert_priv'))}</p></div>`;
}

/* ---------- History ---------- */
const FIELD = { full_name: 'sp_full_name', father_name: 'sp_father', gender: 'sp_gender', nationality: 'sp_nat', citizenship: 'sp_citizen', birth_place: 'sp_birth_place', live_place: 'sp_live_place', guardian1_birth_date: 'sp_birth', guardian2_birth_date: 'sp_birth', school_history: 'sp_school_hist', status: 'status', admission_year: 'sr_adm_year', admitted_on: 'sr_adm_date', current_class_id: 'class', profile_id: 'sp_account',
  birth_date: 'sp_birth', phone: 'sp_phone', address: 'sp_address', previous_school: 'sp_prev', notes: 'sp_notes',
  class_id: 'class', to_date: 'sp_now', reason: 'status' };
function showVal(k, v) {
  if (v == null || v === '') return '—';
  if (k === 'status') return t('sr_st_' + v);
  if (k === 'gender') return t('sp_g_' + v);
  if (typeof v === 'object') return t('sp_changed');
  if (k === 'current_class_id' || k === 'class_id') return classById(v)?.name || v;
  if (k === 'profile_id') return t('sp_acc_yes');
  return String(v).length > 60 ? String(v).slice(0, 60) + '…' : String(v);
}
function paneHistory() {
  let log = '';
  if (isAdmin()) {
    const items = (AUDIT || []).map(a => {
      let det = '';
      if (a.action === 'UPDATE' && a.changed) det = Object.entries(a.changed).map(([k, v]) => `<li><b>${esc(FIELD[k] ? t(FIELD[k]) : k)}</b>: ${esc(showVal(k, v[0]))} → ${esc(showVal(k, v[1]))}</li>`).join('');
      return `<li><div class="sp-log-h"><span class="badge">${esc(t('sp_act_' + a.action))}</span><small class="muted">${esc(fmtDateTime(a.at))}${a.actor_name ? ' · <b>' + esc(a.actor_name) + '</b>' : ''} · ${esc(a.table_name === 'student_private' ? t('sp_tab_personal') : a.table_name === 'enrollments' ? t('sp_hist_classes') : t('sp_main'))}</small></div>${det ? `<ul>${det}</ul>` : ''}</li>`;
    }).join('');
    log = `<div class="card"><div class="card-h"><h2><span class="ic">${icon('shield', 18)}</span>${esc(t('sp_hist_changes'))}</h2></div><p class="muted small">${esc(t('sp_hist_note'))}</p>
      ${items ? `<ul class="sp-log">${items}</ul>` : `<p class="muted">${esc(t('sp_no_changes'))}</p>`}</div>`;
  }
  return `<div class="sp-grid"><div class="card"><div class="card-h"><h2><span class="ic">${icon('clock', 18)}</span>${esc(t('sp_hist_classes'))}</h2></div>${timeline()}</div>${log}</div>`;
}

/* ---------- Actions ---------- */
$('box').addEventListener('click', async (e) => {
  const tb = e.target.closest('[data-tab]'); if (tb) return showTab(tb.dataset.tab);
  const go = e.target.closest('[data-go]'); if (go) { showTab(go.dataset.go); window.scrollTo({ top: $('pane').offsetTop - 90, behavior: 'smooth' }); return; }
  const b = e.target.closest('[data-act]'); if (!b) return;
  const a = b.dataset.act;
  if (a === 'certpdf') {
    const w = window.open('', '_blank');   // opened now, so pop-up blockers allow it
    b.disabled = true;
    try {
      const j = await filesApi({ action: 'cert-download', cert_id: Number(b.dataset.id) });
      if (w) w.location.href = j.url; else location.href = j.url;
    } catch (err) {
      if (w) w.close();
      toast(t('sp_cert_pdf_err') + (err && err.message ? ' (' + err.message + ')' : ''), 'err');
    } finally { b.disabled = false; }
    return;
  }
  if (a === 'certadd') return openCert(null);
  if (a === 'certedit') return openCert(CERTS.find(c => String(c.id) === b.dataset.id));
  if (a === 'certdel') return delCert(CERTS.find(c => String(c.id) === b.dataset.id));
  if (a === 'copy') { try { await navigator.clipboard.writeText(S.student_code); toast(t('sp_copied')); } catch (_) {} }
  if (a === 'edit') openMain();
  if (a === 'priv') openPriv();
  if (a === 'extra') openExtra(b.dataset.part);
  if (a === 'noteadd') return addNote();
  if (a === 'notedel') return delNote(+b.dataset.id);
  if (a === 'sheet') openSheet();
  if (a === 'link') lkForStudent(S, () => load(S.id));
  if (a === 'unlink') { if (!(await ask(t('lk_unlink_q'), { key: 'lk_unlink_q' }))) return; if (await lkLink(S.id, null)) await load(S.id); }
});
window.addEventListener('hashchange', () => { if (S) showTab(location.hash.slice(1)); });

function openMain() {
  const f = $('fMain');
  f.status.innerHTML = STUDENT_STATUSES.map(s => `<option value="${s}">${esc(t('sr_st_' + s))}</option>`).join('');
  f.full_name.value = S.full_name; f.father_name.value = S.father_name || ''; f.gender.value = S.gender || ''; f.status.value = S.status; f.admission_year.value = S.admission_year || ''; f.admitted_on.value = S.admitted_on || '';
  $('errMain').hidden = true; $('dlgMain').showModal();
}
$('fMain').addEventListener('submit', async (e) => {
  if (e.submitter?.value === 'cancel') return;
  e.preventDefault();
  const f = $('fMain'), upd = { full_name: f.full_name.value.trim().replace(/\s+/g, ' '), father_name: f.father_name.value.trim().replace(/\s+/g, ' ') || null, gender: f.gender.value || null, status: f.status.value,
    admission_year: f.admission_year.value ? +f.admission_year.value : null, admitted_on: f.admitted_on.value || null };
  if (upd.full_name.length < 3) return f.full_name.focus();
  $('saveMain').disabled = true;
  const { error } = await sb.from('students').update(upd).eq('id', S.id);
  $('saveMain').disabled = false;
  if (error) { $('errMain').textContent = niceError(error); $('errMain').hidden = false; return; }
  $('dlgMain').close(); toast(t('sp_saved')); await load(S.id);
});

const PRIV_FIELDS = ['birth_date', 'phone', 'address', 'nationality', 'citizenship', 'birth_place', 'live_place', 'guardian1_name', 'guardian1_relation', 'guardian1_birth_date', 'guardian1_phone',
  'guardian2_name', 'guardian2_relation', 'guardian2_birth_date', 'guardian2_phone', 'previous_school', 'notes'];
function openPriv() {
  const f = $('fPriv'), P = PRIV || {};
  $('g1l').textContent = t('sp_guardian', { n: 1 }); $('g2l').textContent = t('sp_guardian', { n: 2 });
  PRIV_FIELDS.forEach(k => { f[k].value = P[k] || ''; });
  $('errPriv').hidden = true; $('dlgPriv').showModal();
}
$('fPriv').addEventListener('submit', async (e) => {
  if (e.submitter?.value === 'cancel') return;
  e.preventDefault();
  const f = $('fPriv'), row = { student_id: S.id };
  PRIV_FIELDS.forEach(k => { const v = f[k].value.trim(); row[k] = v || null; });
  $('savePriv').disabled = true;
  const { error } = await sb.from('student_private').upsert(row, { onConflict: 'student_id' });
  $('savePriv').disabled = false;
  if (error) { $('errPriv').textContent = niceError(error); $('errPriv').hidden = false; return; }
  $('dlgPriv').close(); toast(t('sp_saved')); await load(S.id); showTab('personal');
});

/* ---------- Certificates: added by the class (head) teacher or an admin ---------- */
// Presets match the certificates already copied from Eduerp, so new ones show the same way.
const CERT_TYPES = {
  nat: { type: 'Umumtaʼlim fanini bilish darajasi toʻgʻrisidagi milliy sertifikat', scope: 'national', by: 'Bilim va malakalarni baholash agentligi', years: 3, levels: ['A+', 'A', 'B+', 'B', 'C+', 'C'] },
  lang: { type: 'Chet tilini bilish darajasini aniqlash boʻyicha milliy sertifikat', scope: 'national', by: 'Bilim va malakalarni baholash agentligi', years: 2, levels: ['C1', 'B2', 'B1', 'A2'], subj: 'Ingliz tili' },
  ielts: { type: 'IELTS (Academic)', scope: 'international', by: 'British Council', years: 2, levels: ['C2', 'C1', 'B2', 'B1'], subj: 'Ingliz tili' },
  sat: { type: 'Digital Scholastic Assessment Test (Digital SAT)', scope: 'international', by: 'College Board (USA)', years: 0, levels: [], subj: 'SAT' },
  other: { type: '', scope: 'national', by: '', years: 0, levels: [] }
};
const CERT_SUBJECTS = ['Matematika', 'Fizika', 'Kimyo', 'Biologiya', 'Tarix', 'Ingliz tili', 'Qoraqalpoq tili va adabiyoti', 'Ona tili va adabiyot (O‘zb)', 'Rus tili va adabiyoti (rus)', 'Nemis tili', 'Fransuz tili', 'Turk tili', 'Informatika', 'Geografiya'];
let CERT_EDIT = null;
const certKind = (c) => Object.keys(CERT_TYPES).find(k => k !== 'other' && CERT_TYPES[k].type === c.cert_type) || 'other';
function certPreset(fillDefaults) {
  const f = $('fCert'), k = f.ctype.value, p = CERT_TYPES[k];
  $('certOtherL').hidden = k !== 'other';
  f.cert_type.required = k === 'other';
  $('certLevels').innerHTML = p.levels.map(l => `<option value="${esc(l)}">`).join('');
  if (fillDefaults) {
    f.issued_by.value = p.by;
    if (p.subj && !f.subject.value) f.subject.value = p.subj;
    certValidTo();
  }
}
function certValidTo() {
  const f = $('fCert'), p = CERT_TYPES[f.ctype.value];
  if (!p.years || !f.valid_from.value || (CERT_EDIT && f.valid_to.value)) return;
  const d = new Date(f.valid_from.value + 'T00:00:00Z');
  d.setUTCFullYear(d.getUTCFullYear() + p.years); d.setUTCDate(d.getUTCDate() - 1);
  f.valid_to.value = d.toISOString().slice(0, 10);
}
function openCert(c) {
  const f = $('fCert'); f.reset(); CERT_EDIT = c || null;
  $('certSubjects').innerHTML = [...new Set(CERT_SUBJECTS.concat(CERTS.map(x => x.subject).filter(Boolean)))].map(x => `<option value="${esc(x)}">`).join('');
  $('certDlgH').textContent = t(c ? 'sc_edit' : 'sc_add');
  $('errCert').hidden = true; $('certFileNow').textContent = '';
  if (c) {
    f.ctype.value = certKind(c);
    ['cert_type', 'subject', 'level', 'result', 'cert_number', 'issued_by', 'valid_from', 'valid_to', 'note'].forEach(k => { f[k].value = c[k] || ''; });
    if ((c.file_key || c.file_id)) $('certFileNow').textContent = t('sc_file_keep');
    certPreset(false);
  } else certPreset(true);
  $('dlgCert').showModal();
}
$('fCert').ctype.addEventListener('change', () => { $('fCert').subject.value = ''; certPreset(true); });
$('fCert').valid_from.addEventListener('change', certValidTo);
$('fCert').addEventListener('submit', async (e) => {
  if (e.submitter?.value === 'cancel') return;
  e.preventDefault();
  const f = $('fCert'), k = f.ctype.value, p = CERT_TYPES[k], val = (n) => f[n].value.trim() || null;
  if (f.valid_to.value && f.valid_from.value && f.valid_to.value < f.valid_from.value) { $('errCert').textContent = t('sc_bad_dates'); $('errCert').hidden = false; return; }
  const row = {
    cert_type: k === 'other' ? val('cert_type') : p.type, scope: (k === 'other' && CERT_EDIT?.scope) || p.scope,
    subject: val('subject'), level: val('level'), result: val('result'), cert_number: val('cert_number'),
    issued_by: val('issued_by'), valid_from: val('valid_from'), valid_to: val('valid_to'), note: val('note')
  };
  const file = f.file.files[0];
  if (file && file.size > 20 * 1024 * 1024) { $('errCert').textContent = t('file_too_big', { x: file.name }); $('errCert').hidden = false; return; }
  $('saveCert').disabled = true; $('errCert').hidden = true;
  let up = null;
  try {
    if (file) { up = await r2Upload(file, { purpose: 'exam-certs', name: file.name }); row.file_id = up.id; }
    const q = CERT_EDIT ? sb.from('student_exam_certificates').update(row).eq('id', CERT_EDIT.id)
      : sb.from('student_exam_certificates').insert({ ...row, student_id: S.id });
    const { error } = await q;
    if (error) throw error;
    // replaced file: remove the old one (only portal uploads; Eduerp PDFs are kept)
    if (up && CERT_EDIT?.file_id) filesApi({ action: 'delete', id: CERT_EDIT.file_id }).catch(() => {});
    $('dlgCert').close(); toast(t('sp_saved')); await load(S.id); showTab('ach');
  } catch (err) {
    if (up) filesApi({ action: 'delete', id: up.id }).catch(() => {});
    $('errCert').textContent = niceError(err); $('errCert').hidden = false;
  } finally { $('saveCert').disabled = false; }
});
async function delCert(c) {
  if (!c || !(await ask(t('sc_del_q', { x: c.subject || '' }), { key: 'sc_del_q' }))) return;
  const { error } = await sb.from('student_exam_certificates').delete().eq('id', c.id);
  if (error) return toast(niceError(error), 'err');
  if (c.file_id) filesApi({ action: 'delete', id: c.file_id }).catch(() => {});
  toast(t('sc_deleted')); await load(S.id); showTab('ach');
}

/* ---------- Information sheet (print / PDF) ---------- */
function openSheet() {
  $('sheetPriv').checked = false; $('sheetPriv').parentElement.hidden = !(canPriv && PRIV);
  drawSheet(); $('sheetWrap').hidden = false; document.body.classList.add('sheet-open');
}
$('sheetPriv').addEventListener('change', drawSheet);
$('sheetClose').addEventListener('click', () => { $('sheetWrap').hidden = true; document.body.classList.remove('sheet-open'); });
$('sheetPrint').addEventListener('click', () => window.print());
document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && !$('sheetWrap').hidden) $('sheetClose').click(); });
function drawSheet() {
  const cls = classById(S.current_class_id), tst = PUB?.test, P = PRIV || {}, withP = $('sheetPriv').checked;
  const row = (k, v) => `<tr><th>${esc(k)}</th><td>${v}</td></tr>`;
  const subj = tst ? Object.keys(tst.s).map(k => `<tr><th>${esc(L4(PUBALL.subj[k]?.[0]) || k)}</th><td>${tst.s[k]}%</td><td>${tst.savg[k]?.[0] ?? '—'}%</td></tr>`).join('') : '';
  const sch = { kaa: 'KEGEYLI RAYONÍ QÁNIGELESTIRILGEN MEKTEBI', en: 'KEGEYLI DISTRICT SPECIALIZED SCHOOL', uz: 'KEGEYLI TUMANI IXTISOSLASHTIRILGAN MAKTABI', ru: 'КЕГЕЙЛИЙСКАЯ РАЙОННАЯ СПЕЦИАЛИЗИРОВАННАЯ ШКОЛА' }[LANG];
  $('sheet').innerHTML = `
    <header class="sh-head"><img src="/logo-512.png" alt=""><div><b>${esc(sch)}</b><small>Kegeyli, Qaraqalpaqstan · kegeyliqm.uz</small></div></header>
    <h1>${esc(t('sp_sheet'))}</h1>
    <div class="sh-who">${photoUrl() ? `<img src="${esc(photoUrl())}" alt="">` : ''}<div><h2>${esc(S.full_name)}</h2>${S.father_name ? `<p>${esc(S.father_name)}</p>` : ''}<p>${esc(t('sr_code'))}: <b>${esc(S.student_code || '')}</b></p></div></div>
    <table class="sh-t">
      ${row(t('class'), esc(cls ? cls.name + ' (' + cls.year_id + ')' : '—'))}
      ${row(t('sp_father'), esc(S.father_name || '—'))}
      ${row(t('sp_gender'), esc(S.gender ? t('sp_g_' + S.gender) : '—'))}
      ${row(t('status'), esc(t('sr_st_' + S.status)))}
      ${row(t('sr_adm_year'), esc(S.admission_year || '—') + (S.admitted_on ? ' · ' + esc(fmtDate(S.admitted_on)) : ''))}
      ${row(t('sp_head'), esc(HEADROW ? L4(HEADROW.n) : '—'))}
      ${withP ? row(t('sp_birth'), esc(P.birth_date ? fmtDate(P.birth_date) : '—')) + row(t('sp_birth_place'), esc(P.birth_place || '—')) + row(t('sp_nat'), esc([P.nationality, P.citizenship].filter(Boolean).join(' · ') || '—')) + row(t('sp_live_place'), esc(P.live_place || '—')) + row(t('sp_address'), esc(P.address || '—'))
        + row(t('sp_guardian', { n: 1 }), esc([P.guardian1_name, P.guardian1_relation, P.guardian1_phone].filter(Boolean).join(' · ') || '—'))
        + (P.guardian2_name ? row(t('sp_guardian', { n: 2 }), esc([P.guardian2_name, P.guardian2_relation, P.guardian2_phone].filter(Boolean).join(' · '))) : '')
        + row(t('sp_prev'), esc(P.previous_school || '—')) : ''}
    </table>
    ${sheetExtra()}
    ${ENR.length ? `<h3>${esc(t('sp_hist_classes'))}</h3><table class="sh-t">${ENR.map(e => row(classById(e.class_id)?.name || '?', esc(fmtDate(e.from_date) + ' — ' + (e.to_date ? fmtDate(e.to_date) : t('sp_now')) + ' · ' + t('sp_r_' + e.reason)))).join('')}</table>` : ''}
    ${tst ? `<h3>${esc(t('sp_test'))} — ${esc(fmtDate(tst.date))}</h3><p>${esc(t('sp_score'))}: <b>${tst.t}%</b> · ${esc(t('sp_rank'))}: <b>${esc(t('sp_rank_v', { r: tst.rank, n: tst.n }))}</b> · ${esc(t('sp_cavg'))}: ${tst.cavg}%</p>
      <table class="sh-t sh-3"><tr><th></th><td><b>${esc(t('sp_student'))}</b></td><td><b>${esc(t('sp_cavg'))}</b></td></tr>${subj}</table>` : ''}
    ${(PUB?.ach || []).length ? `<h3>${esc(t('sp_tab_ach'))}</h3><ul class="sh-ach">${PUB.ach.map(a => `<li>${esc(a.e)} <b>${esc(L4(a.t))}</b> — ${esc(L4(a.d))} (${esc(fmtDate(a.date))})</li>`).join('')}</ul>` : ''}
    <footer class="sh-foot"><div>${esc(t('sp_issued'))}: <b>${esc(fmtDate(localDay()))}</b></div>
      <div class="sh-sign">${esc(t('sp_director'))}: ______________ ${LANG === 'kaa' ? 'F. Nızamatdinova' : LANG === 'ru' ? 'Ф. Низаматдинова' : 'F. Nizamatdinova'}</div></footer>
    <p class="sh-note">${esc(t('sp_sheet_valid'))}</p>`;
}


/* ---------- Goals, interests, contacts (student_profile_extra, sql/26) ---------- */
const EXTRA_PARTS = {
  goals: { ic: 'grad', fields: [['goal_countries', 'list', 'spx_countries', ['USA', 'UK', 'South Korea', 'Germany', 'Turkey', 'China', 'Japan', 'Hungary', 'Malaysia', 'Russia', 'Kazakhstan', 'Uzbekistan']],
    ['goal_universities', 'area', 'spx_unis'], ['goal_major', 'text', 'spx_major'], ['goal_career', 'text', 'spx_career'], ['exam_plans', 'area', 'spx_exams']] },
  interests: { ic: 'star', fields: [['olympiad_subjects', 'list', 'spx_olymp', ['Matematika', 'Fizika', 'Ximiya', 'Biologiya', 'Informatika', 'Ingliz tili', 'Tariyx', 'Geografiya', 'Qaraqalpaq tili', 'Ózbek tili', 'Rus tili']],
    ['clubs', 'area', 'spx_clubs'], ['sports', 'text', 'spx_sports'], ['hobbies', 'area', 'spx_hobbies'], ['languages', 'text', 'spx_langs'], ['volunteering', 'area', 'spx_volunteer']] },
  contacts: { ic: 'send', fields: [['student_telegram', 'text', 'spx_tg'], ['student_email', 'email', 'spx_email'], ['parent_telegram', 'text', 'spx_ptg']] }
};
const tgLink = (v) => { const u = String(v || '').trim().replace(/^@/, '').replace(/^https?:\/\/t\.me\//, ''); return /^[A-Za-z0-9_]{4,32}$/.test(u) ? `<a href="https://t.me/${esc(u)}" target="_blank" rel="noopener">@${esc(u)}</a>` : esc(v); };
function extraValue(k, v) {
  if (Array.isArray(v)) return v.length ? `<span class="spx-chips">${v.map(x => `<span class="spx-chip">${esc(x)}</span>`).join('')}</span>` : '';
  if (!v) return '';
  if (k.endsWith('telegram')) return tgLink(v);
  if (k === 'student_email') return `<a href="mailto:${esc(v)}">${esc(v)}</a>`;
  return esc(v).replace(/\n/g, '<br>');
}
function paneFuture() {
  if (!canPriv) return `<div class="card">${emptyState('lock', t('sp_no_access'))}</div>`;
  const E = EXTRA || {};
  const card = (part) => {
    const P = EXTRA_PARTS[part];
    const rows = P.fields.map(([k, , label]) => { const v = extraValue(k, E[k]); return v ? `<div class="spx-row"><small>${esc(t(label))}</small><div>${v}</div></div>` : ''; }).join('');
    return `<div class="card spx-card"><div class="card-h"><h2><span class="ic">${icon(P.ic, 18)}</span>${esc(t('spx_' + part))}</h2>
        ${canEdit ? `<button class="btn ghost sm" data-act="extra" data-part="${part}">${icon(rows ? 'edit' : 'plus', 14)} ${esc(t(rows ? 'sp_edit' : 'spx_fill'))}</button>` : ''}</div>
      ${rows || `<p class="muted spx-empty">${esc(t(canEdit ? 'spx_empty_staff' : 'spx_empty'))}</p>`}</div>`;
  };
  const uni = UAPPS ? `<div class="card spx-card"><div class="card-h"><h2><span class="ic">${icon('globe', 18)}</span>${esc(t('un_title'))}</h2>
      <a class="btn ghost sm" href="universities.html${isStaff(ME.profile) ? '#s' + S.id : ''}">${icon('eye', 14)} ${esc(t('un_title'))}</a></div>
    ${UAPPS.length ? `<p class="muted small">${esc(t('un_summary', { n: UAPPS.length, o: UAPPS.filter(a => ['offer', 'conditional', 'enrolled'].includes(a.stage)).length }))}</p>
      <div class="spx-chips">${UAPPS.map(a => `<span class="spx-chip${a.stage === 'enrolled' ? ' on' : ''}">${esc(UNAMES[a.university_id]?.name || '—')}</span>`).join('')}</div>` : `<p class="muted spx-empty">${esc(t('spx_empty'))}</p>`}</div>` : '';
  const lst = (x) => (x.revoked_at ? 'withdrawn' : x.status);
  const lets = SLET ? `<div class="card spx-card"><div class="card-h"><h2><span class="ic">${icon('send', 18)}</span>${esc(t('sp_lt_h'))}</h2>
      <a class="btn ghost sm" href="letters.html">${icon('eye', 14)} ${esc(t('sp_lt_open'))}</a></div>
    ${SLET.length ? `<ul class="sp-lt-list">${SLET.map(x => `<li><a href="letters.html#l${x.id}"><span><b>${esc(t('sp_lt_k_' + (x.kind || 'teacher')))}</b> <small>· ${esc(SNAMES[x.teacher_id] || '')}${x.letter_no ? ' · ' + esc(x.letter_no) : ''}</small></span>
        <span class="sp-lt-st ${lst(x)}">${esc(t('sp_lt_s_' + lst(x)))}</span></a></li>`).join('')}</ul>` : `<p class="muted spx-empty">${esc(t('sp_lt_none'))}</p>`}</div>` : '';
  return `<div class="sp-grid">${card('goals')}${uni}${lets}${card('interests')}${card('contacts')}
    ${EXTRA ? `<p class="muted small spx-saved">${esc(t('sp_saved'))}: ${esc(fmtDateTime(EXTRA.updated_at))}</p>` : ''}</div>`;
}
function openExtra(part) {
  if (EXTRA_ERR) return toast(niceError(EXTRA_ERR), 'err');   // not read: saving an empty form would wipe what is there
  const P = EXTRA_PARTS[part], E = EXTRA || {};
  const d = document.createElement('dialog');
  d.className = 'spx-dlg';
  const field = ([k, type, label, picks]) => {
    const id = 'x_' + k;
    if (type === 'list') {
      const cur = E[k] || [];
      const all = [...new Set([...(picks || []), ...cur])];
      return `<fieldset class="spx-pick"><legend>${esc(t(label))}</legend><div class="spx-chips">${all.map(x => `<label class="spx-tog"><input type="checkbox" name="${k}" value="${esc(x)}" ${cur.includes(x) ? 'checked' : ''}><span>${esc(x)}</span></label>`).join('')}</div>
        <input type="text" id="${id}_more" aria-label="${esc(t(label))}: ${esc(t('spx_other'))}" placeholder="${esc(t('spx_other'))}" maxlength="120"></fieldset>`;
    }
    const v = esc(E[k] || '');
    return `<label for="${id}">${esc(t(label))}</label>` + (type === 'area' ? `<textarea id="${id}" name="${k}" rows="2" maxlength="600" placeholder="${esc(t(label + '_ph'))}">${v}</textarea>`
      : `<input id="${id}" name="${k}" type="${type === 'email' ? 'email' : 'text'}" value="${v}" maxlength="${type === 'email' ? 120 : 300}" placeholder="${esc(t(label + '_ph'))}">`);
  };
  d.innerHTML = `<form method="dialog" novalidate><div class="card-h"><h2><span class="ic">${icon(P.ic, 18)}</span>${esc(t('spx_' + part))}</h2></div>
    <p class="muted small">${esc(S.full_name)}</p><div class="spx-form">${P.fields.map(field).join('')}</div>
    <p class="err" hidden></p>
    <div class="dlg-acts"><button type="button" class="btn ghost" value="0">${esc(t('cancel'))}</button><button type="submit" class="btn">${icon('check', 16)} ${esc(t('save'))}</button></div></form>`;
  document.body.appendChild(d); d.showModal();
  const close = () => { d.close(); d.remove(); };
  d.querySelector('button[value="0"]').onclick = close;
  d.addEventListener('cancel', (e) => { e.preventDefault(); close(); });
  d.querySelector('form').onsubmit = async (e) => {
    e.preventDefault();
    const f = e.target, row = { student_id: S.id };
    for (const [k, type] of P.fields) {
      if (type === 'list') {
        const more = (f.querySelector('#x_' + k + '_more').value || '').split(',').map(x => x.trim()).filter(Boolean);
        row[k] = [...new Set([...[...f.querySelectorAll(`input[name="${k}"]:checked`)].map(x => x.value), ...more])];
      } else { const v = f.elements[k].value.trim(); row[k] = v || null; }
    }
    if (row.student_email && !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(row.student_email)) { const er = d.querySelector('.err'); er.textContent = t('spx_bad_email'); er.hidden = false; return; }
    const btn = f.querySelector('button[type=submit]'); btn.disabled = true;
    const { error } = await sb.from('student_profile_extra').upsert(row, { onConflict: 'student_id' });
    btn.disabled = false;
    if (error) { const er = d.querySelector('.err'); er.textContent = niceError(error); er.hidden = false; return; }
    close(); toast(t('sp_saved')); await load(S.id); showTab('future');
  };
  d.querySelector('input, textarea')?.focus();
}
// Photo (head teacher / admin): shrunk on the phone, kept private, shown on this profile only
document.addEventListener('change', async (e) => {
  const inp = e.target.closest('[data-photo-in]'); if (!inp || !inp.files[0]) return;
  const f0 = inp.files[0]; inp.value = '';
  if (!/^image\//.test(f0.type)) return toast(t('spx_photo_bad'), 'err');
  try {
    toast(t('spx_photo_up'));
    const f = await compressImage(f0, 900, 0.85);
    const up = await r2Upload(f, { purpose: 'student-photo', name: f.name || 'photo.jpg' });
    const { error } = await sb.from('student_profile_extra').upsert({ student_id: S.id, photo_path: 'r2:' + up.id }, { onConflict: 'student_id' });
    if (error) throw error;
    toast(t('spx_photo_ok')); await load(S.id);
  } catch (err) { toast(niceError(err), 'err'); }
});

/* ---------- Staff notes (student_notes, sql/26): admin + head teacher; the student never sees them ---------- */
const NOTE_KINDS = ['meeting', 'advice', 'concern', 'achievement', 'note'];
const NOTE_IC = { meeting: 'users', advice: 'chat', concern: 'flag', achievement: 'award', note: 'edit' };
function paneNotes() {
  const mine = (n) => n.author_id === ME.user.id;
  return `<div class="card"><div class="sp-lock">${icon('shield', 16)} ${esc(t('spn_lock'))}</div>
    <div class="card-h"><h2><span class="ic">${icon('chat', 18)}</span>${esc(t('sp_tab_notes'))}</h2><small class="muted">${SNOTES.length || ''}</small></div>
    <div class="spn-new">
      <div class="spn-kinds" role="radiogroup" aria-label="${esc(t('sp_tab_notes'))}">${NOTE_KINDS.map((k, i) => `<label class="spx-tog"><input type="radio" name="spnKind" value="${k}" ${i === 4 ? 'checked' : ''}><span>${icon(NOTE_IC[k], 14)} ${esc(t('spn_k_' + k))}</span></label>`).join('')}</div>
      <textarea id="spnBody" rows="3" maxlength="3000" placeholder="${esc(t('spn_ph'))}"></textarea>
      <div class="dlg-acts"><button type="button" class="btn" data-act="noteadd">${icon('plus', 16)} ${esc(t('spn_add'))}</button></div>
    </div>
    ${SNOTES.length ? `<ol class="spn-list">${SNOTES.map(n => `<li class="spn-${esc(n.kind)}"><span class="spn-ic">${icon(NOTE_IC[n.kind] || 'edit', 16)}</span>
      <div><div class="spn-meta"><b>${esc(t('spn_k_' + n.kind))}</b> · ${esc(SNAMES[n.author_id] || (n.author_id === ME.user.id ? ME.profile.full_name : '') || '—')} · <span class="muted">${esc(fmtDateTime(n.created_at))}</span></div>
      <p>${esc(n.body).replace(/\n/g, '<br>')}</p></div>
      ${mine(n) || isAdmin() ? `<button class="iconbtn sm" data-act="notedel" data-id="${n.id}" title="${esc(t('spn_del'))}" aria-label="${esc(t('spn_del'))}">${icon('trash', 15)}</button>` : ''}</li>`).join('')}</ol>`
      : `<p class="muted">${esc(t('spn_none'))}</p>`}</div>`;
}
async function addNote() {
  const body = ($('spnBody').value || '').trim();
  if (body.length < 2) return toast(t('spn_need'), 'err');
  const kind = document.querySelector('input[name="spnKind"]:checked')?.value || 'note';
  const { error } = await sb.from('student_notes').insert({ student_id: S.id, kind, body });
  if (error) return toast(niceError(error), 'err');
  NOTE_DRAFT?.clear();
  toast(t('spn_saved')); await load(S.id); showTab('notes');
}
async function delNote(id) {
  if (!(await ask(t('spn_del_q'), { danger: true }))) return;
  const { error } = await sb.from('student_notes').delete().eq('id', id);
  if (error) return toast(niceError(error), 'err');
  await load(S.id); showTab('notes');
}

// Goals and interests on the printable profile (contacts stay off the paper)
function sheetExtra() {
  if (!EXTRA) return '';
  const row = (k, v) => v ? `<tr><th>${esc(t(k))}</th><td>${v}</td></tr>` : '';
  const val = (k) => { const v = EXTRA[k]; return Array.isArray(v) ? esc(v.join(', ')) : esc(v || ''); };
  const goals = ['goal_countries', 'goal_universities', 'goal_major', 'goal_career', 'exam_plans'].map(k => row(EXTRA_PARTS.goals.fields.find(f => f[0] === k)[2], val(k))).join('');
  const ints = EXTRA_PARTS.interests.fields.map(f => row(f[2], val(f[0]))).join('');
  return (goals ? `<h3>${esc(t('spx_goals'))}</h3><table class="sh-t">${goals}</table>` : '') + (ints ? `<h3>${esc(t('spx_interests'))}</h3><table class="sh-t">${ints}</table>` : '');
}
