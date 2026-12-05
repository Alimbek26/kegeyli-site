// ===== Link student portal accounts to school records (admin) =====
// Automatic linking happens in the database (sql/13-link-student-accounts.sql) when name + class clearly match.
// This tool is for the rest: it ranks likely matches so the admin can link with one click.
// Needs config.js + records.js (normName, fetchAll, classSort). Used by students.html and student.html.

const LK = { accounts: [], students: [], classes: [] };
async function lkLoad() {
  const [a, s, c] = await Promise.all([
    sb.from('profiles').select('id, full_name, class_name, created_at, role').eq('role', 'student').order('created_at', { ascending: false }),
    fetchAll(() => sb.from('students').select('id, full_name, current_class_id, profile_id, status, student_code').order('id')),
    fetchAll(() => sb.from('classes').select('id, name, year_id, grade, letter').order('id'))
  ]);
  if (a.error || s.error || c.error) return a.error || s.error || c.error;
  LK.accounts = a.data || []; LK.students = s.data || []; LK.classes = c.data || [];
  return null;
}
const lkClass = (id) => LK.classes.find(c => c.id === id);
const lkLinked = () => new Set(LK.students.filter(s => s.profile_id).map(s => s.profile_id));
const lkFree = () => { const l = lkLinked(); return LK.accounts.filter(a => !l.has(a.id)); };

// 0..100: how well an account name fits a record name (word order, spelling and short forms don't matter much)
function lev(a, b) {
  const m = a.length, n = b.length; if (!m || !n) return Math.max(m, n);
  let p = Array.from({ length: n + 1 }, (_, j) => j);
  for (let i = 1; i <= m; i++) { const q = [i]; for (let j = 1; j <= n; j++) q[j] = Math.min(p[j] + 1, q[j - 1] + 1, p[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1)); p = q; }
  return p[n];
}
function wordFit(w, r) {
  if (w === r) return 1;
  if (w.length >= 4 && r.startsWith(w) || r.length >= 4 && w.startsWith(r)) return .92;
  return Math.max(0, 1 - lev(w, r) / Math.max(w.length, r.length));
}
function lkScore(accName, accClass, st) {
  const a = normName(accName).split(' ').filter(Boolean), r = normName(st.full_name).split(' ').filter(Boolean);
  if (!a.length || !r.length) return 0;
  const used = new Set(); let sum = 0;
  for (const w of a) {
    let best = 0, bi = -1;
    r.forEach((x, i) => { if (used.has(i)) return; const f = wordFit(w, x); if (f > best) { best = f; bi = i; } });
    if (bi >= 0) used.add(bi); sum += best;
  }
  let sc = sum / Math.max(a.length, Math.min(r.length, 2));
  const cls = lkClass(st.current_class_id);
  if (accClass && cls) sc = sc * .82 + (cls.name === accClass ? .18 : 0);
  return Math.round(sc * 100);
}
const lkBar = (n) => `<span class="lk-m ${n >= 85 ? 'hi' : n >= 60 ? 'mid' : 'lo'}"><i style="width:${n}%"></i></span><small>${esc(t('lk_match', { n }))}</small>`;

async function lkLink(studentId, profileId) {
  const { error } = await sb.rpc('link_student_account', { p_student: studentId, p_profile: profileId });
  if (error) { toast(niceError(error), 'err'); return false; }
  const s = LK.students.find(x => x.id === studentId);
  LK.students.forEach(x => { if (profileId && x.profile_id === profileId) x.profile_id = null; });
  if (s) s.profile_id = profileId;
  toast(t(profileId ? 'lk_linked_ok' : 'lk_unlinked_ok'));
  return true;
}

function lkDialog() {
  let d = document.getElementById('lkDlg');
  if (!d) {
    d = document.createElement('dialog'); d.id = 'lkDlg'; d.className = 'lk-dlg';
    d.innerHTML = `<div class="lk-box"><div class="lk-head"><h2 id="lkH"></h2><button class="iconbtn" type="button" data-lkclose aria-label="${esc(t('sp_close'))}">${icon('x', 18)}</button></div><div id="lkBody"></div></div>`;
    document.body.appendChild(d);
    d.addEventListener('click', (e) => { if (e.target === d || e.target.closest('[data-lkclose]')) d.close(); });
  }
  return d;
}

// From a student's profile: pick the account that belongs to this student
async function lkForStudent(student, onDone) {
  const d = lkDialog(); document.getElementById('lkH').textContent = t('lk_for', { n: student.full_name });
  document.getElementById('lkBody').innerHTML = `<div class="skel" style="height:120px"></div>`; d.showModal();
  const err = await lkLoad(); if (err) { document.getElementById('lkBody').innerHTML = emptyState('x', niceError(err)); return; }
  const cls = lkClass(student.current_class_id)?.name;
  const draw = (q) => {
    const list = lkFree().map(a => ({ a, sc: lkScore(a.full_name, a.class_name, { ...student }) }))
      .filter(x => !q || nameMatches(normName(x.a.full_name), q)).sort((x, y) => y.sc - x.sc).slice(0, 30);
    document.getElementById('lkList').innerHTML = list.length ? list.map(({ a, sc }) => `<div class="lk-row">
        <span class="avatar sm">${esc(initials(a.full_name))}</span>
        <div class="lk-who"><b>${esc(a.full_name)}</b><small>${esc(a.class_name || '—')}${a.class_name && cls && a.class_name !== cls ? ` · <em>${esc(t('lk_class_diff'))}</em>` : ''} · ${esc(t('lk_signed', { d: fmtDate(a.created_at) }))}</small></div>
        <div class="lk-sc">${lkBar(sc)}</div>
        <button class="btn sm" type="button" data-lkacc="${a.id}">${icon('check', 15)} ${esc(t('lk_link'))}</button></div>`).join('') : emptyState('user', t('lk_no_acc'));
  };
  document.getElementById('lkBody').innerHTML = `<div class="search"><span>${icon('search', 16)}</span><input id="lkQ" type="search" autocomplete="off" placeholder="${esc(t('lk_search_a'))}"></div><div id="lkList" class="lk-list"></div>`;
  draw('');
  document.getElementById('lkQ').oninput = (e) => draw(e.target.value);
  document.getElementById('lkList').onclick = async (e) => {
    const b = e.target.closest('[data-lkacc]'); if (!b) return; b.disabled = true;
    if (await lkLink(student.id, b.dataset.lkacc)) { d.close(); onDone && onDone(); } else b.disabled = false;
  };
}

// From the student database: every unlinked account with its best matches
async function lkAll(onDone) {
  const d = lkDialog(); document.getElementById('lkH').textContent = t('lk_title');
  document.getElementById('lkBody').innerHTML = `<div class="skel" style="height:160px"></div>`; d.showModal();
  const err = await lkLoad(); if (err) { document.getElementById('lkBody').innerHTML = emptyState('x', niceError(err)); return; }
  const studentRow = (a, s, sc) => {
    const c = lkClass(s.current_class_id);
    return `<div class="lk-opt"><div class="lk-who"><b>${esc(s.full_name)}</b><small>${esc(c ? c.name : '—')} · <code>${esc(s.student_code || '')}</code>${s.profile_id ? ` · <em>${esc(t('lk_taken'))}</em>` : ''}</small></div>
      <div class="lk-sc">${lkBar(sc)}</div><button class="btn sm${sc >= 85 ? '' : ' ghost'}" type="button" data-lka="${a.id}" data-lks="${s.id}">${icon('check', 15)} ${esc(t('lk_link'))}</button></div>`;
  };
  const draw = () => {
    const free = lkFree();
    if (!free.length) { document.getElementById('lkBody').innerHTML = `<p class="muted small">${esc(t('lk_auto'))}</p>` + emptyState('check', t('lk_none')); return; }
    document.getElementById('lkBody').innerHTML = `<p class="muted small">${esc(t('lk_help'))}</p><p class="lk-count">${esc(t('lk_unlinked', { n: free.length }))}</p>` + free.map(a => {
      const top = LK.students.filter(s => s.status === 'studying').map(s => ({ s, sc: lkScore(a.full_name, a.class_name, s) })).sort((x, y) => y.sc - x.sc).slice(0, 3);
      return `<section class="lk-acc" data-acc="${a.id}"><div class="lk-row lk-top"><span class="avatar sm">${esc(initials(a.full_name))}</span>
          <div class="lk-who"><b>${esc(a.full_name)}</b><small>${esc(a.class_name || '—')} · ${esc(t('lk_signed', { d: fmtDate(a.created_at) }))}</small></div></div>
        <div class="lk-opts">${top.map(x => studentRow(a, x.s, x.sc)).join('')}</div>
        <div class="search lk-s"><span>${icon('search', 15)}</span><input type="search" autocomplete="off" data-lkq="${a.id}" placeholder="${esc(t('lk_search_s'))}"></div><div class="lk-opts" data-lkres="${a.id}"></div></section>`;
    }).join('');
  };
  draw();
  const body = document.getElementById('lkBody');
  body.oninput = (e) => {
    const id = e.target.dataset.lkq; if (!id) return;
    const a = LK.accounts.find(x => x.id === id), q = e.target.value.trim(), box = body.querySelector(`[data-lkres="${id}"]`);
    box.innerHTML = q.length < 2 ? '' : LK.students.filter(s => nameMatches(normName(s.full_name), q)).slice(0, 8).map(s => studentRow(a, s, lkScore(a.full_name, a.class_name, s))).join('');
  };
  body.onclick = async (e) => {
    const b = e.target.closest('[data-lka]'); if (!b) return; b.disabled = true;
    if (await lkLink(b.dataset.lks, b.dataset.lka)) { draw(); onDone && onDone(); } else b.disabled = false;
  };
}
