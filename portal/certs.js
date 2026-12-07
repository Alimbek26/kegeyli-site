// ===== Certificate tracker (certs.html) =====
// Class teachers and admins choose each student's field (two DTM blocks + mother tongue), mark who is preparing or
// registered for an exam, and set the responsible teacher and the teacher who helped. Data: sql/28-cert-tracker.sql.
// Colour rules are shared with the website page certificates/ (cert-core.js). Default responsible teachers come
// from the timetable through data/cert-teachers.json (made by the site build).
const $ = (id) => document.getElementById(id);
const L4 = (a) => (Array.isArray(a) ? a[{ kaa: 0, en: 1, uz: 2, ru: 3 }[LANG]] : a);
let GRP = [], GMEM = [];   // preparation groups (sql/30), see certs-groups.js
let ME = null, ADMIN = false, D = null, CLS = [], MYHEAD = [], TEACH = [], TNAME = {}, CUR = null, CAN = false;
let STU = [], S = [], CT_NOTES = {};

const colName = (k) => L4(D.cols[k]) || k;
const colShort = (k) => (D.short && L4(D.short[k])) || colName(k);
const blockName = (k) => L4(D.blocks[k]) || k;
const tName = (s) => (D.teachers[s] ? L4(D.teachers[s]) : TNAME[s] || s);
const fmtD = (d) => (d ? String(d).slice(0, 10).split('-').reverse().join('.') : '');
const dfltOf = (st, k) => ((D.dflt[st.cls] || {})[k] || []);

(async () => {
  ME = await getMe();
  if (!ME) return location.replace('index.html?next=' + encodeURIComponent(location.pathname + location.search));
  if (!isStaff(ME.profile)) return location.replace('dashboard.html');
  fillUser(ME.profile, ME.user);
  $('nav').innerHTML = navHtml('ct_title', ME.profile);
  hydrateIcons();
  ADMIN = ME.profile.role === 'admin';
  $('siteLink').href = '/' + ({ kaa: '', en: 'en/', uz: 'uz/', ru: 'ru/' }[LANG]) + 'certificates/';
  const [d, c, h, tq] = await Promise.all([
    fetch('data/cert-teachers.json', { cache: 'no-cache' }).then(r => (r.ok ? r.json() : null)).catch(() => null),
    sb.from('classes').select('id, year_id, name, grade, letter'),
    sb.from('teacher_classes').select('class_id').eq('role', 'head').eq('profile_id', ME.user.id),
    sb.from('teachers').select('slug, full_name')
  ]);
  if (!d || c.error) { $('rows').innerHTML = `<tr><td>${emptyState('x', t('something_wrong'))}</td></tr>`; return; }
  D = d;
  const year = (c.data || []).map(x => x.year_id).sort().pop();
  CLS = (c.data || []).filter(x => x.year_id === year).sort(classSort);
  MYHEAD = (h.data || []).map(x => x.class_id);
  (tq.data || []).forEach(x => { TNAME[x.slug] = x.full_name; });
  const slugs = new Set([...(tq.data || []).map(x => x.slug)]);
  if (!slugs.size) Object.keys(D.teachers).forEach(s => slugs.add(s));
  TEACH = [...slugs].sort((a, b) => tName(a).localeCompare(tName(b)));
  legend();
  let want = new URLSearchParams(location.search).get('c');
  try { want = want || localStorage.getItem('ct-class'); } catch {}
  const pick = CLS.find(x => x.name === want) || CLS.find(x => MYHEAD.includes(x.id)) || CLS[CLS.length - 1];
  $('classes').addEventListener('click', (e) => { const b = e.target.closest('[data-id]'); if (b) openClass(+b.dataset.id); });
  $('q').addEventListener('input', render);
  sortSetup();
  $('rows').addEventListener('click', onRowClick);
  $('bApply').onclick = bulkApply; $('bReset').onclick = bulkReset;
  $('bSubj').innerHTML = CERT.COLS.filter(k => !CERT.EXTRA[k]).map(k => `<option value="${k}">${esc(colName(k))}</option>`).join('');
  $('bTeach').innerHTML = TEACH.map(s => `<option value="${esc(s)}">${esc(tName(s))}</option>`).join('');
  $('bSubj').onchange = () => { const dl = (D.dflt[CUR.name] || {})[$('bSubj').value] || []; if (dl[0]) $('bTeach').value = dl[0]; };
  if (pick) openClass(pick.id);
  if (location.hash === '#groups' && typeof showTab === 'function') showTab('g');
})();

function classChips() {
  $('classes').innerHTML = CLS.map(c => `<button type="button" class="ct-ch${CUR && c.id === CUR.id ? ' on' : ''}" data-id="${c.id}" aria-pressed="${!!CUR && c.id === CUR.id}">
    ${esc(c.name)}${MYHEAD.includes(c.id) ? `<small>${esc(t('ct_mine'))}</small>` : ''}</button>`).join('');
}
function legend() {
  $('legend').innerHTML = 'gbyrone'.split('').map(k => `<span><i class="ct-k k-${k}"></i>${esc(t('ct_s_' + k))}</span>`).join('');
}

async function openClass(id) {
  CUR = CLS.find(c => c.id === id); if (!CUR) return;
  try { localStorage.setItem('ct-class', CUR.name); } catch {}
  history.replaceState(null, '', location.pathname + '?c=' + encodeURIComponent(CUR.name));
  CAN = ADMIN || MYHEAD.includes(CUR.id);
  classChips();
  $('ro').hidden = CAN; $('bulk').hidden = !CAN;
  $('rows').innerHTML = `<tr><td><div class="skel" style="height:160px"></div></td></tr>`; $('sum').innerHTML = '';
  const st = await sb.from('students').select('id, full_name').eq('current_class_id', id).eq('status', 'studying').order('full_name');
  if (st.error) { $('rows').innerHTML = `<tr><td>${emptyState('x', niceError(st.error))}</td></tr>`; return; }
  STU = st.data || [];
  const ids = STU.map(s => s.id);
  if (!ids.length) { S = []; render(); return; }
  const [p, tr, ce, gq, gm] = await Promise.all([
    sb.from('cert_plans').select('student_id, block1, block2, native').in('student_id', ids),
    sb.from('cert_tracks').select('student_id, subject, status, exam_date, teacher_slug, helped_slug, note').in('student_id', ids),
    sb.from('student_exam_certificates').select('id, student_id, subject, scope, cert_type, level, result, valid_from, valid_to, file_id, file_key').in('student_id', ids),
    sb.from('cert_groups').select('*').order('subject').order('title'),
    sb.from('cert_group_members').select('group_id, student_id').in('student_id', ids)
  ]);
  // groups are optional: before sql/30 is run the page still works without them
  GRP = gq.error ? [] : (gq.data || []); GMEM = gm.error ? [] : (gm.data || []);
  const err = p.error || tr.error || ce.error;
  if (err) { $('rows').innerHTML = `<tr><td>${emptyState('shield', tableMissing(err) ? t('ct_not_ready') : niceError(err))}</td></tr>`; return; }
  const idx = {}; STU.forEach((s, i) => { idx[s.id] = i; });
  const plan = {}; (p.data || []).forEach(r => { plan[r.student_id] = r; });
  CT_NOTES = {};
  const raw = {
    s: STU.map(s => { const r = plan[s.id] || {}; return [s.full_name, CUR.name, r.block1 || null, r.block2 || null, r.native || null, s.id]; }),
    c: (ce.data || []).map(r => [idx[r.student_id], r.subject, r.scope, r.cert_type, r.level, r.result, r.valid_to, r.valid_from, r.id, !!(r.file_id || r.file_key)]),
    t: (tr.data || []).map(r => { CT_NOTES[r.student_id + '|' + r.subject] = r.note || ''; return [idx[r.student_id], r.subject, r.status, r.exam_date, r.teacher_slug, r.helped_slug]; })
  };
  const act = GRP.filter(g => g.active), gix = {}; act.forEach((g, i) => { gix[g.id] = i; });
  raw.g = act.map(g => [g.subject, g.title, g.teacher_slug, g.tutor, g.days, g.start_time, g.end_time, g.place, g.room, g.centre, g.address, g.map_url, g.starts_on, g.ends_on, g.exam_date, g.note, g.id]);
  raw.m = GMEM.filter(m => m.group_id in gix && m.student_id in idx).map(m => [idx[m.student_id], gix[m.group_id]]);
  S = CERT.build(raw);
  render();
}

function summary() {
  const n = S.length, fld = S.filter(s => s.req).length, crt = S.filter(s => s.cnt > 0).length;
  let y = 0, b = 0, need = 0, got = 0;
  S.forEach(s => { CERT.COLS.forEach(k => { if (s.st[k] === 'y') y++; if (s.st[k] === 'b') b++; }); need += s.need; got += s.got; });
  const chip = (ic, txt) => `<span class="ct-chip">${icon(ic, 16)} ${esc(txt)}</span>`;
  $('sum').innerHTML = chip('award', t('ct_n_cert', { a: crt, b: n })) + chip('flag', t('ct_n_field', { a: fld, b: n })) +
    chip('clock', t('ct_n_prep', { a: y, b: b })) + (need ? chip('check', t('ct_n_need', { a: got, b: need })) : '');
}
function fieldText(s) {
  if (!s.req) return '';
  const p = s.plan;
  return [p.block1, p.block2].filter(Boolean).map(blockName).join(' + ') + ' · ' + colName(p.native || 'kaa');
}
function cellTxt(s, k) {
  const st = s.st[k], cs = s.certs[k] || [];
  if (st === 'g' || st === 'o') { const b = CERT.best(cs, CERT.today()); return esc(CERT.label(b)) + (cs.length > 1 ? `<sup>×${cs.length}</sup>` : ''); }
  return { r: '—', y: '…', b: '✓', n: '', e: '', x: '' }[st];
}
function render() {
  summary();
  const narrow = innerWidth < 1100;
  $('th').innerHTML = `<tr><th class="ct-nm" aria-sort="${SORT === 'name' ? 'ascending' : 'none'}"><button type="button" class="ct-sh${SORT === 'name' ? ' on' : ''}" data-sort="name">${esc(t('ct_student'))}${SORT === 'name' ? ' ↑' : ''}</button></th>` +
    CERT.COLS.map(k => { const on = SORT === 'col:' + k;
      return `<th${CERT.EXTRA[k] ? ' class="ct-xh"' : ''} aria-sort="${on ? 'descending' : 'none'}"><button type="button" class="ct-sh${on ? ' on' : ''}" data-sort="col:${k}" title="${esc(colName(k) + ' · ' + t('ct_sort_hint'))}">${esc(narrow ? colShort(k) : colName(k))}${on ? ' ↓' : ''}</button></th>`; }).join('') +
    `<th aria-sort="${SORT === 'most' ? 'descending' : 'none'}"><button type="button" class="ct-sh${SORT === 'most' ? ' on' : ''}" data-sort="most">${esc(t('ct_tot'))}${SORT === 'most' ? ' ↓' : ''}</button></th></tr>`;
  const q = normName($('q').value || '');
  const list = sortList(S.filter(s => !q || normName(s.name).includes(q)));
  if (!list.length) { $('rows').innerHTML = `<tr><td colspan="${CERT.COLS.length + 2}">${emptyState('search', t('sr_none'))}</td></tr>`; return; }
  $('rows').innerHTML = list.map(s => {
    const f = fieldText(s);
    const fb = f ? `<button type="button" class="ct-fld" data-f="${s.i}" ${CAN ? '' : 'disabled'}>${icon('flag', 13)} ${esc(f)}</button>`
      : CAN ? `<button type="button" class="ct-fld add" data-f="${s.i}">${icon('plus', 13)} ${esc(t('ct_choose'))}</button>` : '';
    return `<tr><td class="ct-nm"><b>${esc(s.name)}</b>${fb}</td>` +
      CERT.COLS.map(k => `<td><button type="button" class="ct-c k-${s.st[k]}${s.req && s.req[k] ? ' need' : ''}" data-i="${s.i}" data-k="${k}" title="${esc(colName(k) + ': ' + t('ct_s_' + s.st[k]))}">${cellTxt(s, k)}</button></td>`).join('') +
      `<td class="ct-tot"><b>${s.cnt}</b>${s.req ? `<small>${s.got}/${s.need}</small>` : ''}</td></tr>`;
  }).join('');
}
function onRowClick(e) {
  const f = e.target.closest('[data-f]'); if (f) return fieldDialog(S[+f.dataset.f]);
  const c = e.target.closest('button.ct-c'); if (c) return cellDialog(S[+c.dataset.i], c.dataset.k);
}

/* ---------- field (DTM blocks + mother tongue) ---------- */
function fieldDialog(s) {
  if (!CAN) return;
  const p = s.plan, d = $('dlg');
  const opt = (v) => `<option value="">${esc(t('ct_pick'))}</option>` + CERT.BLOCKS.map(k => `<option value="${k}"${k === v ? ' selected' : ''}>${esc(blockName(k))}</option>`).join('');
  const nat = p.native || 'kaa';
  d.innerHTML = `<form method="dialog" novalidate>
    <div class="ct-dh"><small>${esc(s.name)} · ${esc(s.cls)}</small><h2>${esc(t('ct_field'))}</h2></div>
    <div class="ct-db">
      <div class="ct-pairs"><small>${esc(t('ct_common'))}</small><div>${(D.pairs || []).slice(0, 10).map(([a, b]) => `<button type="button" class="ct-pair" data-a="${a}" data-b="${b}">${esc(blockName(a))} + ${esc(blockName(b))}</button>`).join('')}</div></div>
      <div class="ct-2"><div><label for="fb1">${esc(t('ct_b1'))}</label><select id="fb1">${opt(p.block1)}</select></div>
        <div><label for="fb2">${esc(t('ct_b2'))}</label><select id="fb2">${opt(p.block2)}</select></div></div>
      <div><label>${esc(t('ct_native'))}</label><div class="seg ct-seg3">${CERT.LANGS.map(l => `<label><input type="radio" name="fnat" value="${l}"${l === nat ? ' checked' : ''}><span class="pill">${esc(colName(l))}</span></label>`).join('')}</div></div>
      <p class="muted small">${esc(t('ct_mand'))}</p>
      <p class="ct-prev" id="fprev"></p>
      <p class="ct-err" id="ferr" hidden></p>
    </div>
    <div class="ct-df">${s.req ? `<button type="button" class="btn danger" id="fclr">${esc(t('ct_clear'))}</button>` : ''}<span class="grow"></span>
      <button type="button" class="btn ghost" value="cancel" id="fcan">${esc(t('ct_cancel'))}</button><button type="submit" class="btn" id="fsave">${esc(t('ct_save'))}</button></div>
  </form>`;
  const val = () => ({ b1: $('fb1').value || null, b2: $('fb2').value || null, nat: (d.querySelector('[name=fnat]:checked') || {}).value || 'kaa' });
  const prev = () => {
    const v = val(), r = CERT.required({ block1: v.b1, block2: v.b2, native: v.nat });
    $('fprev').innerHTML = r ? esc(t('ct_needs', { s: CERT.COLS.filter(k => r[k]).map(colName).join(', ') })) : '';
    const law = [v.b1, v.b2].includes('huq');
    if (law) $('fprev').innerHTML += '<br>' + esc(t('ct_nocertexam', { s: blockName('huq') }));
  };
  d.querySelectorAll('.ct-pair').forEach(b => { b.onclick = () => { $('fb1').value = b.dataset.a; $('fb2').value = b.dataset.b; prev(); }; });
  ['fb1', 'fb2'].forEach(id => { $(id).onchange = prev; });
  d.querySelectorAll('[name=fnat]').forEach(r => { r.onchange = prev; });
  prev();
  $('fcan').onclick = () => d.close();
  if ($('fclr')) $('fclr').onclick = async () => {
    const { error } = await sb.from('cert_plans').delete().eq('student_id', s.id);
    if (error) return toast(niceError(error), 'err');
    d.close(); toast(t('ct_saved')); openClass(CUR.id);
  };
  d.querySelector('form').onsubmit = async (e) => {
    e.preventDefault();
    const v = val(), er = $('ferr');
    if (!v.b1 || !v.b2) { er.textContent = t('ct_both'); er.hidden = false; return; }
    if (v.b1 === v.b2) { er.textContent = t('ct_same'); er.hidden = false; return; }
    $('fsave').disabled = true;
    // plain insert or update: the database allows these, not a combined upsert (sql/28 column grants)
    const row = { block1: v.b1, block2: v.b2, native: v.nat }, had = !!(p.block1 || p.block2 || p.native);
    const { error } = had ? await sb.from('cert_plans').update(row).eq('student_id', s.id)
      : await sb.from('cert_plans').insert({ student_id: s.id, ...row });
    $('fsave').disabled = false;
    if (error) { er.textContent = niceError(error); er.hidden = false; return; }
    d.close(); toast(t('ct_saved')); openClass(CUR.id);
  };
  d.showModal();
}

/* ---------- one cell: certificates, status, teachers ---------- */
function cellDialog(s, k) {
  const d = $('dlg'), st = s.st[k], tr = s.tracks[k] || {}, now = CERT.today();
  const cs = (s.certs[k] || []).slice().sort((a, b) => String(b.valid_to).localeCompare(String(a.valid_to)));
  const dl = dfltOf(s, k);
  const certs = (cs.length ? cs.map(c => {
    const ok = CERT.valid(c, now);
    return `<div class="ct-cert${ok ? '' : ' ex'}"><b>${esc(CERT.label(c))}</b><span>${esc(c.type ? c.type.split(' ').slice(0, 4).join(' ') : '')}</span>
      <em>${c.valid_to ? esc(ok ? t('ct_valid', { d: fmtD(c.valid_to) }) : t('ct_expired') + ' · ' + fmtD(c.valid_to)) : ''}</em>${c.file && c.id ? `<button type="button" class="ct-file" data-cfile="${c.id}">${icon('download', 14)} ${esc(t('ca_file'))}</button>` : ''}</div>`;
  }).join('') : `<p class="muted small">${esc(t('ct_nocert'))}</p>`) + (CAN ? `<button type="button" class="btn sm ghost ct-addc" id="cadd">${icon('plus', 15)} ${esc(t('sc_add'))}</button>` : '');
  const tOpts = (v, first) => `<option value="">${esc(first)}</option>` + TEACH.map(x => `<option value="${esc(x)}"${x === v ? ' selected' : ''}>${esc(tName(x))}</option>`).join('');
  const dText = dl.length ? t('ct_dflt', { n: dl.map(tName).join(', ') }) : t('ct_dflt_none');
  const stv = tr.status || 'none', note = CT_NOTES[s.id + '|' + k] || '';
  const ro = !CAN;
  if (CERT.EXTRA[k]) {
    d.innerHTML = `<form method="dialog"><div class="ct-dh k-${st}"><small>${esc(s.name)} · ${esc(s.cls)}</small><h2>${esc(colName(k))}</h2><p>${esc(t('ct_s_' + st))}</p></div>
      <div class="ct-db"><div><label>${esc(t('ct_certs'))}</label>${certs}</div>${groupBlock(s, k)}<p class="muted small">${esc(t('ct_x_note'))}</p></div>
      <div class="ct-df"><span class="grow"></span><button type="button" class="btn ghost" id="ccan">${esc(t('ct_cancel'))}</button></div></form>`;
    $('ccan').onclick = () => d.close();
    bindGroupBlock(s, k); bindCertAdd(s, k);
    return d.showModal();
  }
  d.innerHTML = `<form method="dialog" novalidate>
    <div class="ct-dh k-${st}"><small>${esc(s.name)} · ${esc(s.cls)}</small><h2>${esc(colName(k))}</h2><p>${esc(t('ct_s_' + st))}</p></div>
    <div class="ct-db">
      <div><label>${esc(t('ct_certs'))}</label>${certs}</div>
      ${groupBlock(s, k)}
      <div><label>${esc(t('ct_status'))}</label><div class="seg ct-seg3">${['none', 'preparing', 'registered'].map(v => `<label><input type="radio" name="cst" value="${v}"${v === stv ? ' checked' : ''}${ro ? ' disabled' : ''}><span class="pill">${esc(t('ct_st_' + v))}</span></label>`).join('')}</div></div>
      <div id="cdate" ${stv === 'registered' ? '' : 'hidden'}><label for="cexam">${esc(t('ct_exam'))}</label><input type="date" id="cexam" value="${esc(tr.exam_date || '')}"${ro ? ' disabled' : ''}></div>
      <div><label for="cresp">${esc(t('ct_resp'))}</label><select id="cresp"${ro ? ' disabled' : ''}>${tOpts(tr.teacher, dText)}</select></div>
      <div><label for="chelp">${esc(t('ct_helped'))}</label><select id="chelp"${ro ? ' disabled' : ''}>${tOpts(tr.helped, t('ct_nobody'))}</select></div>
      <div><label for="cnote">${esc(t('ct_note'))}</label><textarea id="cnote" rows="2" maxlength="300" placeholder="${esc(t('ct_note_ph'))}"${ro ? ' disabled' : ''}>${esc(note)}</textarea></div>
      <p class="ct-err" id="cerr" hidden></p>
    </div>
    <div class="ct-df"><span class="grow"></span><button type="button" class="btn ghost" id="ccan">${esc(t('ct_cancel'))}</button>${ro ? '' : `<button type="submit" class="btn" id="csave">${esc(t('ct_save'))}</button>`}</div>
  </form>`;
  d.querySelectorAll('[name=cst]').forEach(r => { r.onchange = () => { $('cdate').hidden = r.value !== 'registered' || !r.checked; }; });
  bindGroupBlock(s, k); bindCertAdd(s, k);
  $('ccan').onclick = () => d.close();
  d.querySelector('form').onsubmit = async (e) => {
    e.preventDefault(); if (ro) return;
    const status = (d.querySelector('[name=cst]:checked') || {}).value || 'none';
    const row = { student_id: s.id, subject: k, status, exam_date: status === 'registered' ? ($('cexam').value || null) : null,
      teacher_slug: $('cresp').value || null, helped_slug: $('chelp').value || null, note: $('cnote').value.trim() || null };
    $('csave').disabled = true;
    const empty = status === 'none' && !row.teacher_slug && !row.helped_slug && !row.note;
    const { error } = empty ? await sb.from('cert_tracks').delete().eq('student_id', s.id).eq('subject', k)
      : s.tracks[k] ? await sb.from('cert_tracks').update({ status: row.status, exam_date: row.exam_date, teacher_slug: row.teacher_slug, helped_slug: row.helped_slug, note: row.note }).eq('student_id', s.id).eq('subject', k)
      : await sb.from('cert_tracks').insert(row);
    $('csave').disabled = false;
    if (error) { $('cerr').textContent = niceError(error); $('cerr').hidden = false; return; }
    d.close(); toast(t('ct_saved')); openClass(CUR.id);
  };
  d.showModal();
}

/* ---------- whole class ---------- */
async function bulkApply() {
  const k = $('bSubj').value, sl = $('bTeach').value;
  if (!CAN || !S.length || !k || !sl) return;
  if (!(await ask(t('ct_bulk_ask', { c: CUR.name, s: colName(k), t: tName(sl) }), { danger: false }))) return;
  const have = S.filter(s => s.tracks[k]), fresh = S.filter(s => !s.tracks[k]);
  if (have.length) { const { error } = await sb.from('cert_tracks').update({ teacher_slug: sl }).in('student_id', have.map(s => s.id)).eq('subject', k); if (error) return toast(niceError(error), 'err'); }
  if (fresh.length) { const { error } = await sb.from('cert_tracks').insert(fresh.map(s => ({ student_id: s.id, subject: k, teacher_slug: sl }))); if (error) return toast(niceError(error), 'err'); }
  toast(t('ct_bulk_done', { n: S.length })); openClass(CUR.id);
}
async function bulkReset() {
  const k = $('bSubj').value;
  if (!CAN || !S.length || !k) return;
  if (!(await ask(t('ct_bulk_reset_ask', { c: CUR.name, s: colName(k) }), { danger: false }))) return;
  const { error } = await sb.from('cert_tracks').update({ teacher_slug: null }).in('student_id', S.map(s => s.id)).eq('subject', k);
  if (error) return toast(niceError(error), 'err');
  toast(t('ct_bulk_done', { n: S.length })); openClass(CUR.id);
}
let _rw; addEventListener('resize', () => { clearTimeout(_rw); _rw = setTimeout(() => { if (S.length) render(); }, 200); });

/* ---------- sorting: menu above the table, or click a column header ---------- */
let SORT = 'name';
const SO_KEYS = ['name', 'most', 'least', 'miss', 'done', 'field', 'nofield', 'prep'];
// a cell's strength for "sort by subject": valid certificate (by level/score) > registered > preparing > expired > needed > rest
const CELL_RANK = { g: 100, b: 40, y: 30, o: 20, r: 10, x: 5, n: 2, e: 1 };
function cellScore(s, k) {
  const st = s.st[k]; let v = CELL_RANK[st] || 0;
  if (st === 'g') { const b = CERT.best(s.certs[k] || [], CERT.today()); v += (CERT.RANK[b.level] || 0) * 2 + Math.min(parseFloat(b.result) || 0, 1600) / 1000; }
  return v;
}
function sortList(list) {
  const nm = (a, b) => a.name.localeCompare(b.name);
  const fk = (s) => (s.req ? [s.plan.block1, s.plan.block2].filter(Boolean).map(blockName).join(' + ') : '\uffff');
  const miss = (s) => (s.req ? s.need - s.got : -1);
  const prep = (s) => CERT.COLS.filter(k => s.st[k] === 'y' || s.st[k] === 'b').length;
  const by = {
    name: nm,
    most: (a, b) => b.cnt - a.cnt || b.score - a.score || nm(a, b),
    least: (a, b) => a.cnt - b.cnt || nm(a, b),
    miss: (a, b) => miss(b) - miss(a) || nm(a, b),
    done: (a, b) => (b.req ? b.got / b.need : -1) - (a.req ? a.got / a.need : -1) || b.cnt - a.cnt || nm(a, b),
    field: (a, b) => fk(a).localeCompare(fk(b)) || nm(a, b),
    nofield: (a, b) => (!!a.req - !!b.req) || nm(a, b),
    prep: (a, b) => prep(b) - prep(a) || nm(a, b)
  };
  let f = by[SORT];
  if (!f && SORT.startsWith('col:')) { const k = SORT.slice(4); f = (a, b) => cellScore(b, k) - cellScore(a, k) || nm(a, b); }
  return list.slice().sort(f || nm);
}
function sortOptions() {
  const col = SORT.startsWith('col:') ? SORT.slice(4) : null;
  $('sort').innerHTML = SO_KEYS.map(k => `<option value="${k}"${k === SORT ? ' selected' : ''}>${esc(t('ct_so_' + k))}</option>`).join('') +
    `<optgroup label="${esc(t('ct_sort'))}">` + CERT.COLS.map(k => `<option value="col:${k}"${k === col ? ' selected' : ''}>${esc(t('ct_so_col', { s: colName(k) }))}</option>`).join('') + '</optgroup>';
}
function setSort(v) {
  SORT = v || 'name';
  try { localStorage.setItem('ct-sort', SORT); } catch {}
  sortOptions(); if (S.length) render();
}
function sortSetup() {
  try { SORT = localStorage.getItem('ct-sort') || 'name'; } catch {}
  if (!SO_KEYS.includes(SORT) && !(SORT.startsWith('col:') && CERT.COLS.includes(SORT.slice(4)))) SORT = 'name';
  sortOptions();
  $('sort').onchange = () => setSort($('sort').value);
  $('th').addEventListener('click', (e) => { const b = e.target.closest('[data-sort]'); if (b) setSort(b.dataset.sort); });
}
