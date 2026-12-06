// ===== Student database (school records, module 1) =====
// Staff see the list; only the admin changes it (bulk move, status, admissions, new year).
let ME = null, YEARS = [], CLASSES_ALL = [], STUDENTS = [], HEADS = [], TEACHERS = [];
let CERTN = {};                  // exam certificates per student: {student_id: count}
let YEAR_ROWS = null;            // when a past year is chosen: {student_id: class_id} for that year
let SORT = { key: 'class', dir: 1 };
const SEL = new Set();
const $ = (id) => document.getElementById(id);
const admin = () => ME.profile.role === 'admin';
const currentYear = () => YEARS.find(y => y.is_current);
const classById = (id) => CLASSES_ALL.find(c => c.id === id);
const classesOf = (yearId) => CLASSES_ALL.filter(c => c.year_id === yearId).sort(classSort);

(async () => {
  if (!FEATURES.students) return location.replace('dashboard.html');
  ME = await getMe();
  if (!ME) return location.replace('index.html');
  if (!isStaff(ME.profile)) return location.replace('dashboard.html');
  fillUser(ME.profile, ME.user);
  $('nav').innerHTML = navHtml('students', ME.profile);
  document.body.classList.toggle('is-admin', admin());
  $('adminActions').hidden = !admin();
  if (!admin()) $('headNote').textContent = t('sr_readonly');
  await loadAll();
  // students.html#link (from the dashboard): open the account linking window straight away
  if (admin() && location.hash === '#link') { history.replaceState(null, '', location.pathname + location.search); lkAll(() => loadAll()); }
})();

async function loadAll() {
  const [y, c, s, h, ce] = await Promise.all([
    sb.from('academic_years').select('*').order('id', { ascending: false }),
    fetchAll(() => sb.from('classes').select('id, year_id, name, grade, letter').order('id')),
    fetchAll(() => sb.from('students').select('id, student_code, full_name, search_key, status, admission_year, current_class_id, profile_id').order('id')),
    sb.from('teacher_classes').select('profile_id, class_id, role').eq('role', 'head'),
    fetchAll(() => sb.from('student_exam_certificates').select('student_id').order('id'))
  ]);
  CERTN = {};
  (ce.data || []).forEach(r => { CERTN[r.student_id] = (CERTN[r.student_id] || 0) + 1; });
  const err = y.error || c.error || s.error || h.error;
  if (err) {
    $('rows').innerHTML = '';
    $('emptyBox').innerHTML = emptyState('shield', tableMissing(err) ? t('sr_not_ready') : niceError(err));
    return;
  }
  YEARS = y.data; CLASSES_ALL = c.data; STUDENTS = s.data; HEADS = h.data;
  if (admin()) linkCount();
  fillFilters();
  render();
}

/* ---------- Student accounts not yet linked to a record (admin) ---------- */
async function linkCount() {
  const { data } = await sb.from('profiles').select('id').eq('role', 'student');
  const linked = new Set(STUDENTS.filter(s => s.profile_id).map(s => s.profile_id));
  const n = (data || []).filter(p => !linked.has(p.id)).length;
  $('linkDot').textContent = n; $('linkDot').hidden = !n;
}
$('linkBtn').addEventListener('click', () => lkAll(() => loadAll()));

/* ---------- Filters ---------- */
function fillFilters() {
  const cur = currentYear();
  const keepYear = $('fYear').value || cur?.id || '';
  $('fYear').innerHTML = YEARS.map(y => `<option value="${esc(y.id)}">${esc(y.id)}${y.is_current ? ' ✓' : ''}</option>`).join('')
    || `<option value="">${esc(t('sr_all_years'))}</option>`;
  $('fYear').value = keepYear;
  fillClassFilter();
  $('fStatus').innerHTML = `<option value="">${esc(t('sr_all_statuses'))}</option>` +
    STUDENT_STATUSES.map(st => `<option value="${st}">${esc(t('sr_st_' + st))}</option>`).join('');
  if (!$('fStatus').dataset.init) { $('fStatus').value = 'studying'; $('fStatus').dataset.init = '1'; }
  const adm = [...new Set(STUDENTS.map(s => s.admission_year).filter(Boolean))].sort((a, b) => b - a);
  const keepAdm = $('fAdm').value;
  $('fAdm').innerHTML = `<option value="">${esc(t('sr_adm_year'))}</option>` + adm.map(a => `<option>${a}</option>`).join('');
  $('fAdm').value = keepAdm;
}
function fillClassFilter() {
  const list = classesOf($('fYear').value);
  const mine = HEADS.filter(h => h.profile_id === ME.profile.id).map(h => h.class_id);
  const keep = $('fClass').value;
  $('fClass').innerHTML = `<option value="">${esc(t('all_classes'))}</option>` +
    list.map(c => `<option value="${c.id}">${esc(c.name)}${mine.includes(c.id) ? ' · ' + esc(t('sr_your_class')) : ''}</option>`).join('');
  if (list.some(c => String(c.id) === keep)) $('fClass').value = keep;
  else if (!$('fClass').dataset.init) {           // a class teacher starts with their own class
    const own = list.find(c => mine.includes(c.id));
    if (own) $('fClass').value = String(own.id);
  }
  $('fClass').dataset.init = '1';
}

$('fYear').addEventListener('change', async () => {
  YEAR_ROWS = null;
  $('fClass').value = '';
  const y = $('fYear').value;
  if (y && y !== currentYear()?.id) {
    // Past (or future) year: who was in which class comes from the class history
    const ids = classesOf(y).map(c => c.id);
    if (ids.length) {
      const { data, error } = await fetchAll(() => sb.from('enrollments').select('student_id, class_id').in('class_id', ids).order('id'));
      if (error) return toast(niceError(error), 'err');
      YEAR_ROWS = {};
      data.forEach(e => { YEAR_ROWS[e.student_id] = e.class_id; });
    } else YEAR_ROWS = {};
    $('fStatus').value = '';
  }
  fillClassFilter();
  render();
});
['fClass', 'fStatus', 'fAdm'].forEach(id => $(id).addEventListener('change', render));
let qTimer;
$('q').addEventListener('input', () => { clearTimeout(qTimer); qTimer = setTimeout(render, 120); });

// Class to show for a student under the chosen year
function shownClass(s) {
  const cid = YEAR_ROWS ? YEAR_ROWS[s.id] : s.current_class_id;
  return cid ? classById(cid) : null;
}
function filtered() {
  const q = $('q').value.trim(), cls = $('fClass').value, st = $('fStatus').value, adm = $('fAdm').value;
  const year = $('fYear').value;
  return STUDENTS.filter(s => {
    const c = shownClass(s);
    if (YEAR_ROWS && !(s.id in YEAR_ROWS)) return false;
    if (!YEAR_ROWS && year && st === 'studying' && c && c.year_id !== year) return false;
    if (cls && String(c?.id) !== cls) return false;
    if (st && s.status !== st) return false;
    if (adm && String(s.admission_year) !== adm) return false;
    if (q && !nameMatches(s.search_key || normName(s.full_name), q) && !s.student_code?.toLowerCase().includes(q.toLowerCase())) return false;
    return true;
  });
}
function sorted(list) {
  const k = SORT.key, d = SORT.dir;
  const cmpName = (a, b) => (a.search_key || '').localeCompare(b.search_key || '');
  return list.slice().sort((a, b) => {
    let r = 0;
    if (k === 'class') { const ca = shownClass(a), cb = shownClass(b); r = (ca ? 0 : 1) - (cb ? 0 : 1) || (ca && cb ? classSort(ca, cb) : 0); }
    else if (k === 'code') r = String(a.student_code).localeCompare(String(b.student_code));
    else if (k === 'adm') r = (a.admission_year || 0) - (b.admission_year || 0);
    else if (k === 'certs') r = (CERTN[a.id] || 0) - (CERTN[b.id] || 0);
    return (r || cmpName(a, b)) * d;
  });
}

/* ---------- List ---------- */
function render() {
  const list = sorted(filtered());
  document.querySelectorAll('.th-sort').forEach(b => {
    b.classList.toggle('on', b.dataset.sort === SORT.key);
    b.dataset.dir = SORT.dir > 0 ? 'up' : 'down';
    b.title = t('sr_sort_by', { x: b.textContent.trim() });
  });
  $('countNote').textContent = list.length === STUDENTS.length ? t('sr_n', { n: list.length }) : t('sr_shown', { n: list.length, m: STUDENTS.length });
  if (!STUDENTS.length) {
    $('rows').innerHTML = '';
    $('emptyBox').innerHTML = emptyState('users', t('sr_empty_db'));
    return;
  }
  $('emptyBox').innerHTML = list.length ? '' : emptyState('search', t('sr_none'));
  // Draw at most 600 rows at once so old phones stay fast; search narrows it down
  $('rows').innerHTML = list.slice(0, 600).map(s => {
    const c = shownClass(s);
    return `<tr data-id="${s.id}" class="${SEL.has(s.id) ? 'sel' : ''}">
      <td class="ck admin-only"><input type="checkbox" data-ck="${s.id}" ${SEL.has(s.id) ? 'checked' : ''} aria-label="${esc(s.full_name)}"></td>
      <td class="nm"><div class="person"><span class="avatar sm">${esc(initials(s.full_name))}</span><div><a class="sp-link" href="student.html?id=${s.id}"><b>${esc(s.full_name)}</b></a>
        <small class="m-only">${esc(s.student_code || '')}${CERTN[s.id] ? ` · <span class="crt-n">${icon('award', 12)} ${CERTN[s.id]}</span>` : ''}${s.profile_id ? ' · ' + icon('user', 12) : ''}${s.status !== 'studying' ? ' ' + statusBadge(s.status) : ''}</small></div></div></td>
      <td class="cl" data-label="${esc(t('class'))}">${c ? esc(c.name) : '—'}${c && c.year_id !== currentYear()?.id && !YEAR_ROWS ? ` <small class="muted">${esc(c.year_id)}</small>` : ''}</td>
      <td class="code d-only"><code>${esc(s.student_code || '')}</code>${s.profile_id ? ` <span class="acc" title="${esc(t('sr_has_account'))}">${icon('user', 13)}</span>` : ''}</td>
      <td class="adm d-only">${s.admission_year || '—'}</td>
      <td class="crt d-only">${CERTN[s.id] ? `<span class="crt-n" title="${esc(t('sp_certs'))}">${icon('award', 13)} ${CERTN[s.id]}</span>` : '<span class="muted">—</span>'}</td>
      <td class="st d-only">${statusBadge(s.status)}</td>
    </tr>`;
  }).join('');
  updateBulk();
}

document.querySelector('#table thead').addEventListener('click', (e) => {
  const b = e.target.closest('.th-sort');
  if (!b) return;
  SORT = { key: b.dataset.sort, dir: SORT.key === b.dataset.sort ? -SORT.dir : 1 };
  render();
});

// open the student's profile from anywhere on the row (not the checkbox)
$('rows').addEventListener('click', (e) => {
  if (e.target.closest('input, a, button, label')) return;
  const tr = e.target.closest('tr[data-id]'); if (!tr) return;
  if (e.ctrlKey || e.metaKey) window.open('student.html?id=' + tr.dataset.id); else location.href = 'student.html?id=' + tr.dataset.id;
});

/* ---------- Selection and bulk actions (admin) ---------- */
$('rows').addEventListener('change', (e) => {
  const id = e.target.dataset?.ck;
  if (!id) return;
  e.target.checked ? SEL.add(id) : SEL.delete(id);
  e.target.closest('tr').classList.toggle('sel', e.target.checked);
  updateBulk();
});
$('ckAll').addEventListener('change', (e) => {
  filtered().forEach(s => e.target.checked ? SEL.add(s.id) : SEL.delete(s.id));
  render();
});
$('bulkClear').addEventListener('click', () => { SEL.clear(); render(); });
function updateBulk() {
  const n = SEL.size;
  $('bulkBar').hidden = !admin() || !n;
  $('bulkCount').textContent = t('sr_selected', { n });
  const shown = filtered();
  $('ckAll').checked = shown.length > 0 && shown.every(s => SEL.has(s.id));
}

let BULK_MODE = 'move';
function openBulk(mode) {
  BULK_MODE = mode;
  $('bulkTitle').textContent = `${t(mode === 'move' ? 'sr_move' : 'sr_mark_as')} · ${t('sr_selected', { n: SEL.size })}`;
  $('bwClass').hidden = mode !== 'move';
  $('bwStatus').hidden = $('bwReason').hidden = mode !== 'status';
  const cur = currentYear();
  $('bClass').innerHTML = `<option value="">${esc(t('sr_pick_class'))}</option>` +
    (cur ? classesOf(cur.id) : []).map(c => `<option value="${c.id}">${esc(c.name)}</option>`).join('');
  $('bStatusSel').innerHTML = STUDENT_STATUSES.map(st => `<option value="${st}">${esc(t('sr_st_' + st))}</option>`).join('');
  $('bStatusSel').value = 'transferred';
  $('bDate').value = new Date().toISOString().slice(0, 10);
  $('bReason').value = '';
  $('bulkDlg').showModal();
}
$('bulkMove').addEventListener('click', () => openBulk('move'));
$('bulkStatus').addEventListener('click', () => openBulk('status'));
$('bulkForm').addEventListener('submit', async (e) => {
  if (e.submitter?.value !== 'ok') return;
  e.preventDefault();
  const ids = [...SEL];
  let res;
  if (BULK_MODE === 'move') {
    const c = classById(+$('bClass').value);
    if (!c) return toast(t('sr_pick_class'), 'err');
    if (!(await ask(t('sr_move_confirm', { n: ids.length, c: c.name }), { key: 'sr_move_confirm' }))) return;
    res = await sb.rpc('move_students', { p_ids: ids, p_class: c.id, p_reason: 'moved', p_date: $('bDate').value });
    if (!res.error) toast(t('sr_moved', { n: res.data }));
  } else {
    const st = $('bStatusSel').value;
    if (!(await ask(t('sr_status_confirm', { n: ids.length, s: t('sr_st_' + st) }), { key: 'sr_status_confirm' }))) return;
    res = await sb.rpc('set_students_status', { p_ids: ids, p_status: st, p_date: $('bDate').value, p_note: $('bReason').value.trim() || null });
    if (!res.error) toast(t('sr_status_done', { n: res.data }));
  }
  if (res.error) return toast(niceError(res.error), 'err');
  $('bulkDlg').close();
  SEL.clear();
  await loadAll();
});

/* ---------- Download the shown list (never personal details) ---------- */
$('dlBtn').addEventListener('click', () => {
  const rows = sorted(filtered()).map(s => [s.student_code, s.full_name, shownClass(s)?.name || '', s.admission_year || '', CERTN[s.id] || 0, t('sr_st_' + s.status)]);
  downloadCsv(`students-${new Date().toISOString().slice(0, 10)}.csv`,
    [[t('sr_code'), t('th_name'), t('class'), t('sr_adm_year'), t('sp_certs'), t('status')], ...rows]);
});

/* ---------- Add students from Excel / CSV ---------- */
const IMPORT_COLS = ['full_name', 'class_name', 'admission_year', 'admitted_on', 'birth_date', 'phone', 'address',
  'guardian1_name', 'guardian1_relation', 'guardian1_phone', 'previous_school'];
const PERSONAL = ['birth_date', 'phone', 'address', 'guardian1_name', 'guardian1_relation', 'guardian1_phone', 'previous_school'];
const COL_LABEL = { full_name: 'col_full_name', class_name: 'class', admission_year: 'sr_adm_year', admitted_on: 'sr_adm_date',
  birth_date: 'col_birth', phone: 'phone', address: 'col_address', guardian1_name: 'col_g_name', guardian1_relation: 'col_g_rel',
  guardian1_phone: 'col_g_phone', previous_school: 'col_prev' };
// Recognise a column from its heading, in any of the 4 languages
function headerToCol(h) {
  const k = ' ' + normName(h) + ' ';
  const has = (...w) => w.some(x => k.includes(x));
  if (has('relation', 'kimi', 'prixod', 'otnosh')) return 'guardian1_relation';
  if (has('ata ana', 'ota ona', 'parent', 'guardian', 'roditel', 'vasiy')) return has('telefon', 'phone', ' tel ') ? 'guardian1_phone' : 'guardian1_name';
  if (has('birth', 'tuwilgan', 'tugilgan', 'rojd')) return 'birth_date';
  if (has('kabil', 'kabul', 'postup', 'admission', 'admitted')) return has('sana', 'sane', 'date', 'data ', ' kun') ? 'admitted_on' : 'admission_year';
  if (has('previous', 'aldingi', 'oldingi', 'predid', 'predyd')) return 'previous_school';
  if (has('address', 'adres', 'manzil', 'mekenjay')) return 'address';
  if (has('telefon', 'phone', ' tel ')) return 'phone';
  if (has('klass', 'class', 'sinf', ' klas ')) return 'class_name';
  if (has('name', 'fio', 'f i o', ' ati', 'ism', 'familiya', 'oqiwshi', 'oquvchi', 'uchenik', 'student', 'imya')) return 'full_name';
  return null;
}
let IMP_ROWS = [];
function resetImport() {
  IMP_ROWS = []; $('impPreview').innerHTML = ''; $('impGo').disabled = true; $('impGo').textContent = t('sr_add_n', { n: 0 });
  $('impGo').hidden = $('impCheck').hidden = false;
  $('importForm').querySelector('button[value=cancel]').textContent = t('cancel');
}
$('addBtn').addEventListener('click', () => {
  $('impText').value = ''; $('impFile').value = ''; resetImport();
  $('impPersonal').hidden = FEATURES.personal_data;
  $('importDlg').showModal();
});
$('tplBtn').addEventListener('click', () => {
  const cur = currentYear(), first = cur ? classesOf(cur.id)[0]?.name : '5-A';
  downloadCsv('students-template.csv', [IMPORT_COLS.map(c => t(COL_LABEL[c])),
    ['Familiyası Atı', first || '5-A', String(new Date().getFullYear()), new Date().toISOString().slice(0, 10), '01.09.2015', '+998 90 000 00 00', '', '', '', '', '']]);
});
$('impFile').addEventListener('change', async () => {
  const f = $('impFile').files[0];
  if (!f) return;
  try { previewImport(await readTableFile(f)); } catch { resetImport(); toast(t('sr_unparsed'), 'err'); }
});
$('impCheck').addEventListener('click', () => previewImport(parseDelimited($('impText').value)));
$('impText').addEventListener('paste', () => setTimeout(() => previewImport(parseDelimited($('impText').value)), 0));

// A typed line like "Erkebaev Jasur - 11A", "Erkebaev Jasur, 11-a" or "Erkebaev Jasur 11 A" → [name, class]
const CLASS_TAIL = /^(.*?\S)[\s,;:–—\-]+(\d{1,2})\s*[-–—]?\s*([A-Za-zА-Яа-яЁё])\s*\.?$/;
function splitTyped(table) {
  return table.map(cells => {
    const filled = cells.filter(c => String(c ?? '').trim() !== '');
    if (filled.length !== 1) return cells;
    const m = String(filled[0]).trim().match(CLASS_TAIL);
    return m ? [m[1].replace(/[\s,;:–—\-]+$/, ''), m[2] + '-' + m[3]] : cells;
  });
}
function previewImport(table) {
  resetImport();
  table = splitTyped(table);
  if (!table.length) { $('impPreview').innerHTML = emptyState('file', t('sr_nothing_read')); return; }
  let map = table[0].map(headerToCol), body = table.slice(1);
  if (!map.includes('full_name')) { map = IMPORT_COLS.slice(); body = table; }   // no heading row: template order (name, class, …)
  const cur = currentYear();
  const classes = cur ? classesOf(cur.id) : [];
  const seen = new Set();
  IMP_ROWS = body.map((cells, i) => {
    const r = { _row: i + 1 + (body === table ? 0 : 1) };
    map.forEach((col, j) => { if (col && cells[j] != null && cells[j] !== '' && !(col in r)) r[col] = cells[j]; });
    r.full_name = String(r.full_name || '').replace(/\s+/g, ' ').trim();
    const probs = [];
    if (r.full_name.length < 3) probs.push(t('sr_err_name'));
    const cname = String(r.class_name || '').toUpperCase().replace(/\s+/g, '').replace(/[–—]/g, '-').replace(/^(\d+)([A-ZА-ЯЁ])$/, '$1-$2')
      .replace(/-А$/, '-A').replace(/-В$/, '-B').replace(/-С$/, '-C').replace(/-Б$/, '-B').replace(/-Ц$/, '-C');
    const cls = classes.find(c => c.name.toUpperCase() === cname);
    if (!cls) probs.push(t('sr_err_class')); else r.class_name = cls.name;
    for (const d of ['admitted_on', 'birth_date']) {
      if (r[d] == null) continue;
      const v = parseDateCell(r[d]);
      if (v === null) probs.push(`${t(COL_LABEL[d])}: ${t('sr_err_date')}`); else r[d] = v;
    }
    if (r.admission_year != null && !/^(19|20)\d\d$/.test(String(r.admission_year).trim())) probs.push(t('sr_err_year'));
    const key = normName(r.full_name) + '|' + r.class_name;
    if (seen.has(key)) probs.push(t('sr_dup_file')); seen.add(key);
    if (cls && STUDENTS.some(s => s.current_class_id === cls.id && s.status === 'studying' && s.search_key === normName(r.full_name))) probs.push(t('sr_exists'));
    if (!FEATURES.personal_data) PERSONAL.forEach(p => delete r[p]);
    r._probs = probs;
    return r;
  });
  const ok = IMP_ROWS.filter(r => !r._probs.length);
  $('impPreview').innerHTML = `<p class="small"><b>${esc(t('sr_preview', { n: IMP_ROWS.length, ok: ok.length, bad: IMP_ROWS.length - ok.length }))}</b></p>
    <div class="table-wrap imp-table"><table><thead><tr><th>${esc(t('sr_row'))}</th><th>${esc(t('th_name'))}</th><th>${esc(t('class'))}</th></tr></thead><tbody>
    ${IMP_ROWS.slice(0, 300).map(r => `<tr class="${r._probs.length ? 'bad' : ''}"><td>${r._row}</td>
      <td>${esc(r.full_name || '—')}<small class="why">${r._probs.length ? esc(r._probs.join('; ')) : `<span class="okmark">${icon('check', 13)} ${esc(t('sr_ok'))}</span>`}</small></td>
      <td>${esc(r.class_name || '—')}</td></tr>`).join('')}
    </tbody></table></div>`;
  $('impGo').disabled = !ok.length;
  $('impGo').textContent = t('sr_add_n', { n: ok.length });
}
$('impGo').addEventListener('click', async () => {
  const rows = IMP_ROWS.filter(r => !r._probs.length).map(r => Object.fromEntries(Object.entries(r).filter(([k]) => !k.startsWith('_'))));
  if (!rows.length) return;
  $('impGo').disabled = true;
  const { data, error } = await sb.rpc('admit_students', { p_rows: rows });
  if (error) { $('impGo').disabled = false; return toast(niceError(error), 'err'); }
  toast(t('sr_added', { n: data.added.length }));
  $('impPreview').innerHTML = `<div class="result">
    <p><b>${esc(t('sr_added_list'))}</b></p>
    <ul class="codes">${data.added.map(a => `<li><code>${esc(a.code)}</code> ${esc(a.name)}</li>`).join('') || '<li>—</li>'}</ul>
    ${data.skipped.length ? `<p class="muted small">${esc(t('sr_skipped', { n: data.skipped.length }))}: ${esc(data.skipped.map(x => x.name).join(', '))}</p>` : ''}
    ${data.errors.length ? `<p class="err-text small">${esc(t('sr_failed', { n: data.errors.length }))}: ${esc(data.errors.map(x => `${x.name || '#' + x.row} (${x.error})`).join('; '))}</p>` : ''}
  </div>`;
  $('impGo').hidden = $('impCheck').hidden = true;
  $('importForm').querySelector('button[value=cancel]').textContent = t('sr_done');
  await loadAll();
});

/* ---------- Add ONE student by hand (admin) ---------- */
let ONE_DUP_OK = false;
function oneClasses() {
  const cur = currentYear();
  return (cur ? classesOf(cur.id) : []).slice().sort(classSort);
}
$('addOneBtn').addEventListener('click', () => {
  const f = $('fOne'), cls = oneClasses(), keep = f.class_name.value;
  f.class_name.innerHTML = `<option value="">—</option>` + cls.map(c => `<option value="${esc(c.name)}">${esc(c.name)}</option>`).join('');
  if (keep && cls.some(c => c.name === keep)) f.class_name.value = keep;
  else if ($('fClass') && $('fClass').value) { const c = CLASSES_ALL.find(x => String(x.id) === $('fClass').value); if (c) f.class_name.value = c.name; }
  f.full_name.value = ''; f.admission_year.value = new Date().getFullYear(); f.admitted_on.value = new Date().toISOString().slice(0, 10);
  ['oneWarn', 'oneErr', 'oneDone'].forEach(id => { $(id).hidden = true; }); ONE_DUP_OK = false;
  $('dlgOne').showModal(); f.full_name.focus();
});
$('fOne').full_name.addEventListener('input', () => { ONE_DUP_OK = false; $('oneWarn').hidden = true; });
$('fOne').class_name.addEventListener('change', () => { ONE_DUP_OK = false; $('oneWarn').hidden = true; });
$('fOne').addEventListener('submit', async (e) => {
  if (e.submitter?.value === 'cancel') return;
  e.preventDefault();
  const f = $('fOne'), name = f.full_name.value.replace(/\s+/g, ' ').trim(), cn = f.class_name.value;
  $('oneErr').hidden = true;
  if (name.length < 3) { f.full_name.focus(); return; }
  if (!cn) { f.class_name.focus(); return; }
  const cls = CLASSES_ALL.find(c => c.name === cn && c.year_id === currentYear()?.id);
  const dup = cls && STUDENTS.find(s => s.current_class_id === cls.id && s.status === 'studying' && s.search_key === normName(name));
  if (dup && !ONE_DUP_OK) { $('oneWarn').textContent = t('sr_one_dup', { n: dup.full_name }); $('oneWarn').hidden = false; ONE_DUP_OK = true; return; }
  const row = { full_name: name, class_name: cn };
  if (f.admission_year.value) row.admission_year = f.admission_year.value;
  if (f.admitted_on.value) row.admitted_on = f.admitted_on.value;
  $('oneSave').disabled = true;
  const { data, error } = await sb.rpc('admit_students', { p_rows: [row] });
  $('oneSave').disabled = false;
  const err = error ? niceError(error) : (data.errors[0] && data.errors[0].error) || (data.skipped[0] && t('sr_exists'));
  if (err && !(data && data.added.length)) { $('oneErr').textContent = err; $('oneErr').hidden = false; return; }
  const a = data.added[0];
  toast(t('sr_one_ok', { n: a.name, c: a.code }));
  await loadAll();
  const st = STUDENTS.find(s => s.student_code === a.code);
  $('oneDone').innerHTML = `<span class="okmark">${icon('check', 16)}</span> ${esc(t('sr_one_ok', { n: a.name, c: a.code }))}${st ? ` · <a href="student.html?id=${st.id}">${esc(t('sr_one_open'))} →</a>` : ''}`;
  $('oneDone').hidden = false; ONE_DUP_OK = false; $('oneWarn').hidden = true;
  if ($('oneMore').checked) { f.full_name.value = ''; f.full_name.focus(); } else setTimeout(() => $('dlgOne').open && $('dlgOne').close(), 1400);
});

/* ---------- Classes and class teachers (admin) ---------- */
$('classesBtn').addEventListener('click', async () => {
  const cur = currentYear();
  if (!cur) return toast(t('sr_ny_none'), 'err');
  // Class teachers come from the school's teacher list (the `teachers` table, same as the public site),
  // so they show here even before a teacher has a portal account.
  const { data, error } = await sb.from('teachers').select('slug, full_name, subject, head_classes, kind, position').order('full_name');
  if (error) return toast(niceError(error), 'err');
  TEACHERS = data || [];
  const opt = (p, sel) => `<option value="${esc(p.slug)}" ${sel ? 'selected' : ''}>${esc(p.full_name)}${p.subject || p.position ? ' · ' + esc(p.subject || p.position) : ''}</option>`;
  const teach = TEACHERS.filter(p => p.kind !== 'leader'), lead = TEACHERS.filter(p => p.kind === 'leader');
  const count = (cid) => STUDENTS.filter(s => s.current_class_id === cid && s.status === 'studying').length;
  $('classList').innerHTML = classesOf(cur.id).map(c => {
    const head = TEACHERS.find(p => (p.head_classes || []).includes(c.name))?.slug || '';
    return `<div class="class-row"><b>${esc(c.name)}</b><span class="muted small">${esc(t('sr_n', { n: count(c.id) }))}</span>
      <select data-head="${c.id}" aria-label="${esc(t('sr_head'))} ${esc(c.name)}"><option value="">${esc(t('sr_no_head'))}</option>
      ${teach.map(p => opt(p, p.slug === head)).join('')}
      ${lead.length ? `<optgroup label="—">${lead.map(p => opt(p, p.slug === head)).join('')}</optgroup>` : ''}</select></div>`;
  }).join('') || emptyState('users', t('sr_empty_db'));
  $('classesDlg').showModal();
});
$('classList').addEventListener('change', async (e) => {
  const cid = +e.target.dataset.head;
  if (!cid) return;
  const slug = e.target.value || null, name = classById(cid)?.name;
  const { error } = await sb.rpc('assign_class_head', { p_class: cid, p_slug: slug });
  if (error) return toast(niceError(error), 'err');
  // keep the local list in step: one class teacher per class
  TEACHERS.forEach(p => { p.head_classes = (p.head_classes || []).filter(n => n !== name); });
  const tch = TEACHERS.find(p => p.slug === slug);
  if (tch) tch.head_classes.push(name);
  const h = await sb.from('teacher_classes').select('profile_id, class_id, role').eq('role', 'head');
  if (!h.error) HEADS = h.data;
  toast(t('sr_head_saved', { c: name }));
});

/* ---------- New academic year (admin) ---------- */
$('newYearBtn').addEventListener('click', () => {
  const cur = currentYear();
  if (!cur) return toast(t('sr_ny_none'), 'err');
  const y = +cur.id.slice(0, 4) + 1;
  $('nyYear').value = `${y}/${y + 1}`;
  const shift = (d) => { const x = new Date(d + 'T00:00:00Z'); x.setUTCFullYear(x.getUTCFullYear() + 1); return x.toISOString().slice(0, 10); };
  $('nyStart').value = shift(cur.starts_on);
  $('nyEnd').value = shift(cur.ends_on);
  $('nyPreview').innerHTML = '';
  $('nyAgreeLine').hidden = true; $('nyAgree').checked = false; $('nyGo').disabled = true;
  $('yearDlg').showModal();
});
['nyYear', 'nyStart', 'nyEnd'].forEach(id => $(id).addEventListener('input', () => {
  $('nyPreview').innerHTML = ''; $('nyAgreeLine').hidden = true; $('nyAgree').checked = false; $('nyGo').disabled = true;
}));
async function runYear(apply) {
  return sb.rpc('new_academic_year', { p_year: $('nyYear').value.trim(), p_starts: $('nyStart').value, p_ends: $('nyEnd').value, p_apply: apply });
}
$('nyPreviewBtn').addEventListener('click', async () => {
  if (!$('yearForm').reportValidity()) return;
  const { data, error } = await runYear(false);
  if (error) return toast(niceError(error), 'err');
  const moving = data.classes.filter(c => c.from && c.to).reduce((n, c) => n + c.students, 0);
  $('nyPreview').innerHTML = `<p class="small"><b>${esc(t('sr_ny_summary', { s: moving, g: data.graduates }))}</b></p>
    <div class="ny-grid">${data.classes.map(c => `<div class="${c.to ? '' : 'grad'}">
      <span>${c.from ? esc(c.from) : `<i>${esc(t('sr_ny_newclass'))}</i>`}</span> → <b>${c.to ? esc(c.to) : esc(t('sr_ny_grad'))}</b>
      <small>${c.students}</small></div>`).join('')}</div>`;
  $('nyAgreeLine').hidden = false;
});
$('nyAgree').addEventListener('change', () => { $('nyGo').disabled = !$('nyAgree').checked; });
$('nyGo').addEventListener('click', async () => {
  const y = $('nyYear').value.trim();
  if (!(await ask(t('sr_ny_confirm', { y }), { key: 'sr_ny_confirm' }))) return;
  $('nyGo').disabled = true;
  const { error } = await runYear(true);
  if (error) { $('nyGo').disabled = false; return toast(niceError(error), 'err'); }
  $('yearDlg').close();
  toast(t('sr_ny_done', { y }));
  $('fYear').value = '';
  SEL.clear(); YEAR_ROWS = null;
  await loadAll();
});
