// ===== Certificate tracker (certs.html) =====
// Class teachers and admins choose each student's field (two DTM blocks + mother tongue), mark who is preparing or
// registered for an exam, and set the responsible teacher and the teacher who helped. Data: sql/28-cert-tracker.sql.
// Colour rules are shared with the website page certificates/ (cert-core.js). Default responsible teachers come
// from the timetable through data/cert-teachers.json (made by the site build).
const $ = (id) => document.getElementById(id);
const L4 = (a) => (Array.isArray(a) ? a[{ kaa: 0, en: 1, uz: 2, ru: 3 }[LANG]] : a);
let GRP = [], GMEM = [];   // preparation groups (sql/30), see certs-groups.js
let TPROF = {};
let ME = null, ADMIN = false, D = null, CLS = [], MYHEAD = [], TEACH = [], TNAME = {}, CUR = null, CAN = false;
let LOADED_AT = 0;   // when this class was last read (see refresh on return, certs-pro.js)
let STU = [], S = [], CT_NOTES = {}, CROW = {}, MYSLUG = null, CLSBY = {};
// scopes besides one class: whole school, grades 10–11, students this teacher is responsible for
const SCOPES = ['all', 'senior', 'mine'];
const canS = (s) => ADMIN || MYHEAD.includes(s.classId);

const colName = (k) => L4(D.cols[k]) || k;
const colShort = (k) => (D.short && L4(D.short[k])) || colName(k);
const blockName = (k) => L4(D.blocks[k]) || k;
const tName = (s) => (D.teachers[s] ? L4(D.teachers[s]) : TNAME[s] || s);
const fmtD = (d) => (d ? String(d).slice(0, 10).split('-').reverse().join('.') : '');
const dfltOf = (st, k) => ((D.dflt[st.cls] || {})[k] || []);

const START_HASH = location.hash;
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
    sb.from('teachers').select('slug, full_name, profile_id')
  ]);
  if (!d || c.error) { $('rows').innerHTML = `<tr><td>${emptyState('x', t('something_wrong'))}</td></tr>`; return; }
  D = d;
  const year = (c.data || []).map(x => x.year_id).sort().pop();
  CLS = (c.data || []).filter(x => x.year_id === year).sort(classSort);
  CLS.forEach(x => { CLSBY[x.id] = x; });
  MYHEAD = (h.data || []).map(x => x.class_id);
  (tq.data || []).forEach(x => { TNAME[x.slug] = x.full_name; if (x.profile_id === ME.user.id) MYSLUG = x.slug; if (x.profile_id) TPROF[x.profile_id] = x.full_name; });
  const slugs = new Set([...(tq.data || []).map(x => x.slug)]);
  if (!slugs.size) Object.keys(D.teachers).forEach(s => slugs.add(s));
  TEACH = [...slugs].sort((a, b) => tName(a).localeCompare(tName(b)));
  legend();
  let want = new URLSearchParams(location.search).get('c');
  try { want = want || localStorage.getItem('ct-class'); } catch {}
  const pick = SCOPES.includes(want) && (want !== 'mine' || MYSLUG) ? want : (CLS.find(x => x.name === want) || CLS.find(x => MYHEAD.includes(x.id)) || CLS[CLS.length - 1] || {}).id;
  $('classes').addEventListener('click', (e) => { const b = e.target.closest('[data-id]'); if (b) openClass(SCOPES.includes(b.dataset.id) ? b.dataset.id : +b.dataset.id); });
  $('q').addEventListener('input', render);
  sortSetup();
  $('rows').addEventListener('click', onRowClick);
  $('bApply').onclick = bulkApply; $('bReset').onclick = bulkReset;
  $('bSubj').innerHTML = CERT.COLS.filter(k => !CERT.EXTRA[k]).map(k => `<option value="${k}">${esc(colName(k))}</option>`).join('');
  $('bTeach').innerHTML = TEACH.map(s => `<option value="${esc(s)}">${esc(tName(s))}</option>`).join('');
  $('bSubj').onchange = () => { const dl = (D.dflt[CUR.name] || {})[$('bSubj').value] || []; if (dl[0]) $('bTeach').value = dl[0]; };
  if (pick) openClass(pick);
  const hs = { '#groups': 'g', '#opps': 'o', '#dtm': 'd', '#uni': 'u', '#import': 'i', '#check': 'c', '#teachers': 't', '#report': 'r' }[START_HASH];
  if (hs && typeof showTab === 'function') showTab(hs);
})();

function classChips() {
  const on = (id) => CUR && CUR.id === id;
  const sc = (id, ic, label) => `<button type="button" class="ct-ch ct-sc${on(id) ? ' on' : ''}" data-id="${id}" aria-pressed="${on(id)}">${icon(ic, 15)} ${esc(label)}</button>`;
  $('classes').innerHTML = sc('all', 'grad', t('ct_sc_all')) + sc('senior', 'award', t('ct_sc_senior')) + (MYSLUG ? sc('mine', 'user', t('ct_sc_mine')) : '') +
    '<span class="ct-chsep" aria-hidden="true"></span>' +
    CLS.map(c => `<button type="button" class="ct-ch${on(c.id) ? ' on' : ''}" data-id="${c.id}" aria-pressed="${on(c.id)}">
    ${esc(c.name)}${MYHEAD.includes(c.id) ? `<small>${esc(t('ct_mine'))}</small>` : ''}</button>`).join('');
}
function legend() {
  $('legend').innerHTML = 'gbyrone'.split('').map(k => `<span><i class="ct-k k-${k}"></i>${esc(t('ct_s_' + k))}</span>`).join('');
}

async function openClass(id) {
  const multi = SCOPES.includes(id), again = !!CUR && CUR.id === id;   // again = read once more after a save
  CUR = multi ? { id, name: t('ct_sc_' + id), multi: true } : CLS.find(c => c.id === id); if (!CUR) return;
  try { localStorage.setItem('ct-class', multi ? id : CUR.name); } catch {}
  const u0 = new URLSearchParams(location.search); u0.set('c', multi ? id : CUR.name);   // keep filters, sort and panel in the address
  history.replaceState(null, '', location.pathname + '?' + u0.toString() + location.hash);
  CAN = multi ? (ADMIN || MYHEAD.length > 0) : (ADMIN || MYHEAD.includes(CUR.id));
  if (typeof clearSel === 'function') clearSel();
  classChips();
  $('ro').hidden = CAN; $('bulk').hidden = multi || !CAN;
  $('rows').innerHTML = `<tr><td><div class="skel" style="height:160px"></div></td></tr>`; $('sum').innerHTML = '';
  const clsIds = id === 'senior' ? CLS.filter(c => c.grade >= 10).map(c => c.id) : multi ? CLS.map(c => c.id) : [id];
  const r = await loadScope(clsIds, multi);
  if (CUR.id !== id) return;   // another class was chosen meanwhile
  if (r.error) { $('rows').innerHTML = `<tr><td>${emptyState(r.shield ? 'shield' : 'x', r.error)}</td></tr>`; return; }
  ({ STU, S, CROW, CT_NOTES, GRP, GMEM } = r);
  LOADED_AT = Date.now();
  render();
  if (typeof panelAfterLoad === 'function') panelAfterLoad();
  if (again && typeof tabsStale === 'function') tabsStale();
}

/* Read students of some classes with their field, preparation, certificates and groups, and build the
   rows the tracker shows. Used by openClass (Students tab) and by the Opportunities tab (certs-opps.js). */
async function loadScope(clsIds, multi) {
  let STU, S, CROW = {}, CT_NOTES = {}, GRP, GMEM;
  const st = await fetchAll(() => sb.from('students').select('id, full_name, current_class_id').in('current_class_id', clsIds).eq('status', 'studying').order('full_name').order('id'));
  if (st.error) return { error: niceError(st.error) };
  STU = st.data || [];
  const ids = STU.map(s => s.id), inSet = new Set(ids);
  if (!ids.length) return { STU, S: [], CROW, CT_NOTES, GRP: [], GMEM: [] };
  // one class: ask only for its students; several classes: read the (small) tables whole and keep this scope
  const pick = (tbl, cols) => multi ? fetchAll(() => sb.from(tbl).select(cols).order(tbl === 'student_exam_certificates' ? 'id' : 'student_id'))
    : sb.from(tbl).select(cols).in('student_id', ids);
  const CCOLS = 'id, student_id, subject, scope, cert_type, level, result, cert_number, issued_by, valid_from, valid_to, note, file_id, file_key, eduerp_id, added_by, added_at';
  const [p, tr, ce, gq, gm] = await Promise.all([
    pick('cert_plans', 'student_id, block1, block2, native'),
    pick('cert_tracks', 'student_id, subject, status, exam_date, teacher_slug, helped_slug, note'),
    pick('student_exam_certificates', CCOLS),
    sb.from('cert_groups').select('*').order('subject').order('title'),
    multi ? fetchAll(() => sb.from('cert_group_members').select('group_id, student_id').order('group_id')) : sb.from('cert_group_members').select('group_id, student_id').in('student_id', ids)
  ]);
  // groups are optional: before sql/30 is run the page still works without them
  GRP = gq.error ? [] : (gq.data || []); GMEM = gm.error ? [] : (gm.data || []).filter(m => inSet.has(m.student_id));
  const err = p.error || tr.error || ce.error;
  if (err) return { error: tableMissing(err) ? t('ct_not_ready') : niceError(err), shield: true };
  const idx = {}; STU.forEach((s, i) => { idx[s.id] = i; });
  const plan = {}; (p.data || []).forEach(r => { if (inSet.has(r.student_id)) plan[r.student_id] = r; });
  const certs = (ce.data || []).filter(r => inSet.has(r.student_id));
  certs.forEach(r => { CROW[r.id] = r; });
  const raw = {
    s: STU.map(s => { const r = plan[s.id] || {}; return [s.full_name, (CLSBY[s.current_class_id] || {}).name || '', r.block1 || null, r.block2 || null, r.native || null, s.id]; }),
    c: certs.map(r => [idx[r.student_id], r.subject, r.scope, r.cert_type, r.level, r.result, r.valid_to, r.valid_from, r.id, !!(r.file_id || r.file_key)]),
    t: (tr.data || []).filter(r => inSet.has(r.student_id)).map(r => { CT_NOTES[r.student_id + '|' + r.subject] = r.note || ''; return [idx[r.student_id], r.subject, r.status, r.exam_date, r.teacher_slug, r.helped_slug]; })
  };
  const act = GRP.filter(g => g.active), gix = {}; act.forEach((g, i) => { gix[g.id] = i; });
  raw.g = act.map(g => [g.subject, g.title, g.teacher_slug, g.tutor, g.days, g.start_time, g.end_time, g.place, g.room, g.centre, g.address, g.map_url, g.starts_on, g.ends_on, g.exam_date, g.note, g.id]);
  raw.m = GMEM.filter(m => m.group_id in gix && m.student_id in idx).map(m => [idx[m.student_id], gix[m.group_id]]);
  S = CERT.build(raw);
  S.forEach((x, i) => { x.classId = STU[i].current_class_id; });
  return { STU, S, CROW, CT_NOTES, GRP, GMEM };
}

function summary() {
  const n = S.length, fld = S.filter(s => s.req).length, crt = S.filter(s => s.cnt > 0).length;
  let y = 0, b = 0, need = 0, got = 0;
  S.forEach(s => { CERT.COLS.forEach(k => { if (s.st[k] === 'y') y++; if (s.st[k] === 'b') b++; }); need += s.need; got += s.got; });
  const chip = (ic, txt) => `<span class="ct-chip">${icon(ic, 16)} ${esc(txt)}</span>`;
  $('sum').innerHTML = chip('award', t('ct_n_cert', { a: crt, b: n })) + chip('flag', t('ct_n_field', { a: fld, b: n })) +
    chip('clock', t('ct_n_prep', { a: y, b: b })) + (need ? chip('check', t('ct_n_need', { a: got, b: need })) : '') +
    (() => { const n = S.reduce((a, s) => a + CERT.COLS.filter(k => soonCert(s, k)).length, 0);
      return n ? `<button type="button" class="ct-chip warn" data-flag="soon">${icon('clock', 16)} ${esc(t('ct_n_soon', { n }))}</button>` : ''; })();
}
function fieldText(s) {
  if (!s.req) return '';
  const p = s.plan;
  return [p.block1, p.block2].filter(Boolean).map(blockName).join(' + ') + ' · ' + colName(p.native || 'kaa');
}
function cellTxt(s, k) {
  const st = s.st[k], cs = s.certs[k] || [];
  if (st === 'g' || st === 'o') { const b = CERT.best(cs, CERT.today()); return esc(CERT.label(b)) + (cs.length > 1 ? `<sup>×${cs.length}</sup>` : ''); }
  if (st === 'b') { const ex = (s.tracks[k] || {}).exam_date; return ex ? '✓ ' + esc(fmtD(ex).slice(0, 5)) : '✓'; }
  return { r: '—', y: '…', n: '', e: '', x: '' }[st];
}
// a valid certificate that runs out within 90 days
const CERT_SOON = () => localDay(90);
function soonCert(s, k) {
  if (s.st[k] !== 'g') return null;
  const now = CERT.today(), lim = CERT_SOON();
  const v = (s.certs[k] || []).filter(c => CERT.valid(c, now));
  if (!v.length || v.some(c => !c.valid_to || c.valid_to > lim)) return null;   // another one stays valid longer
  return v.map(c => c.valid_to).sort().pop();
}
let LIMIT = 150;
// totals under the table, for everyone shown (not only the first 150): valid certificates, required done, preparing
function footRow(list, cols) {
  const cell = (k) => {
    const g = list.filter(s => s.st[k] === 'g').length, nd = list.filter(s => s.req && s.req[k]), ng = nd.filter(s => s.st[k] === 'g').length;
    const pr = list.filter(s => s.st[k] === 'y' || s.st[k] === 'b').length;
    const tip = t('ct_tf_tip', { s: colName(k), g, a: ng, b: nd.length, p: pr });
    return `<td data-tk="${k}" title="${esc(tip)}"><b${g ? "" : " class=\"z\""}>${g}</b>${nd.length ? `<small>${ng}/${nd.length}</small>` : ''}${pr ? `<em>+${pr}</em>` : ''}</td>`;
  };
  return `<tr><td class="ct-nm"><b>${esc(t('ct_tf'))}</b><small>${esc(t('ct_tf_s'))}</small></td>${cols.map(cell).join('')}<td class="ct-tot"><b>${list.reduce((a, s) => a + s.cnt, 0)}</b></td></tr>`;
}
function render() {
  summary(); filtersUi(); drawCmp();
  const narrow = innerWidth < 1100, multi = !!(CUR && CUR.multi), cols = viewCols();
  const selAll = CAN ? `<input type="checkbox" class="ct-sel" id="selAll" aria-label="${esc(t('ct_sel_all'))}" title="${esc(t('ct_sel_all'))}">` : '';
  $('th').innerHTML = `<tr><th class="ct-nm" aria-sort="${SORT === 'name' ? 'ascending' : 'none'}">${selAll}<button type="button" class="ct-sh${SORT === 'name' ? ' on' : ''}" data-sort="name">${esc(t('ct_student'))}${SORT === 'name' ? ' ↑' : ''}</button></th>` +
    cols.map(k => { const on = SORT === 'col:' + k;
      return `<th${CERT.EXTRA[k] ? ' class="ct-xh"' : ''} aria-sort="${on ? 'descending' : 'none'}"><button type="button" class="ct-sh${on ? ' on' : ''}" data-sort="col:${k}" title="${esc(colName(k) + ' · ' + t('ct_sort_hint'))}">${esc(narrow && cols.length > 4 ? colShort(k) : colName(k))}${on ? ' ↓' : ''}</button></th>`; }).join('') +
    `<th aria-sort="${SORT === 'most' ? 'descending' : 'none'}"><button type="button" class="ct-sh${SORT === 'most' ? ' on' : ''}" data-sort="most">${esc(t('ct_tot'))}${SORT === 'most' ? ' ↓' : ''}</button></th></tr>`;
  const list = visible();
  VIS = list;
  $('fcount').textContent = list.length === S.length ? t('ct_count_all', { n: S.length }) : t('ct_count', { a: list.length, b: S.length });
  $('tf').innerHTML = list.length ? footRow(list, cols) : '';
  if (!list.length) { $('rows').innerHTML = `<tr><td colspan="${cols.length + 2}">${emptyState('search', S.length ? t('ct_none_f') : t('sr_none'))}</td></tr>`; $('more').hidden = true; return; }
  const show = PRINTING ? list : list.slice(0, LIMIT);
  $('rows').innerHTML = show.map(s => {
    const can = canS(s), f = fieldText(s);
    const fb = f ? `<button type="button" class="ct-fld" data-f="${s.i}" ${can ? '' : 'disabled'}>${icon('flag', 13)} ${esc(f)}</button>`
      : can ? `<button type="button" class="ct-fld add" data-f="${s.i}">${icon('plus', 13)} ${esc(t('ct_choose'))}</button>` : '';
    const sel = can ? `<input type="checkbox" class="ct-sel" data-sel="${s.i}" aria-label="${esc(s.name)}"${SEL.has(s.i) ? ' checked' : ''}>` : (CAN ? '<span class="ct-selx"></span>' : '');
    return `<tr${SEL.has(s.i) ? ' class="sel"' : ''}><td class="ct-nm">${sel}<div><button type="button" class="ct-who" data-who="${s.i}" title="${esc(t('pn_open'))}">${esc(s.name)}</button>${multi ? `<span class="ct-cls">${esc(s.cls)}</span>` : ''}${fb}</div></td>` +
      cols.map(k => { const so = soonCert(s, k), mine = isMine(s, k), note = CT_NOTES[s.id + '|' + k];
        const tip = colName(k) + ': ' + t('ct_s_' + s.st[k]) + (so ? ' · ' + t('ct_soon_tip', { d: fmtD(so) }) : '') + (mine ? ' · ' + t('ct_mine_tip') : '') + (note ? ' · ✎ ' + note : '');
        return `<td class="cc-${s.st[k]}"><button type="button" data-l="${esc(colShort(k))}" class="ct-c k-${s.st[k]}${s.req && s.req[k] ? ' need' : ''}${so ? ' soon' : ''}${mine ? ' mine' : ''}${note ? ' hasnote' : ''}" data-i="${s.i}" data-k="${k}" title="${esc(tip)}" aria-label="${esc(s.name + ' · ' + tip)}">${cellTxt(s, k)}${so ? '<i class="ct-dot" aria-hidden="true"></i>' : ''}</button></td>`; }).join('') +
      `<td class="ct-tot"><b>${s.cnt}</b>${s.req ? `<small>${s.got}/${s.need}</small>` : ''}</td></tr>`;
  }).join('');
  $('more').hidden = PRINTING || list.length <= LIMIT;
  $('more').textContent = t('ct_more', { n: list.length - LIMIT });
  if ($('selAll')) $('selAll').checked = show.some(s => canS(s)) && show.filter(s => canS(s)).every(s => SEL.has(s.i));
  if (typeof selBar === 'function') selBar();
}
function onRowClick(e) {
  if (e.target.closest('.ct-sel')) return;
  const w = e.target.closest('[data-who]'); if (w) return openPanel(S[+w.dataset.who]);
  const f = e.target.closest('[data-f]'); if (f) return fieldDialog(S[+f.dataset.f]);
  const c = e.target.closest('button.ct-c'); if (c) return cellDialog(S[+c.dataset.i], c.dataset.k);
}

/* ---------- field (DTM blocks + mother tongue) ---------- */
function fieldDialog(s) {
  CAN = canS(s);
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
  CAN = canS(s);   // in a whole-school view the rights depend on the student's class
  const d = $('dlg'), st = s.st[k], tr = s.tracks[k] || {}, now = CERT.today();
  const cs = (s.certs[k] || []).slice().sort((a, b) => String(b.valid_to).localeCompare(String(a.valid_to)));
  const dl = dfltOf(s, k);
  const certs = (cs.length ? cs.map(c => {
    const ok = CERT.valid(c, now);
    const r = CROW[c.id] || {}, soon = ok && c.valid_to && c.valid_to <= CERT_SOON();
    const who = r.added_at ? t('ct_added_by', { n: TPROF[r.added_by] || (r.eduerp_id ? 'Eduerp' : '—'), d: fmtD(r.added_at) }) : (r.eduerp_id ? 'Eduerp' : '');
    const ed = c.id && canCert(s, r) ? `<span class="ct-cact"><button type="button" class="ct-ib" data-cedit="${c.id}" title="${esc(t('sc_edit'))}" aria-label="${esc(t('sc_edit'))}">${icon('edit', 15)}</button><button type="button" class="ct-ib dng" data-cdel="${c.id}" title="${esc(t('ct_del'))}" aria-label="${esc(t('ct_del'))}">${icon('trash', 15)}</button></span>` : '';
    return `<div class="ct-cert${ok ? '' : ' ex'}${soon ? ' soon' : ''}"><b>${esc(CERT.label(c))}</b><span>${esc(c.type ? c.type.split(' ').slice(0, 4).join(' ') : '')}${r.cert_number ? ' · ' + esc(r.cert_number) : ''}</span>
      <em>${c.valid_to ? esc(ok ? (soon ? '⚠ ' : '') + t('ct_valid', { d: fmtD(c.valid_to) }) : t('ct_expired') + ' · ' + fmtD(c.valid_to)) : ''}</em>${who ? `<small class="ct-who">${esc(who)}</small>` : ''}${ed}${c.file && c.id ? `<button type="button" class="ct-file" data-cfile="${c.id}">${icon('download', 14)} ${esc(t('ca_file'))}</button>` : ''}</div>`;
  }).join('') : `<p class="muted small">${esc(t('ct_nocert'))}</p>`) + (CAN ? `<button type="button" class="btn sm ghost ct-addc" id="cadd">${icon('plus', 15)} ${esc(t('sc_add'))}</button>` : '');
  const tOpts = (v, first) => `<option value="">${esc(first)}</option>` + TEACH.map(x => `<option value="${esc(x)}"${x === v ? ' selected' : ''}>${esc(tName(x))}</option>`).join('');
  const dText = dl.length ? t('ct_dflt', { n: dl.map(tName).join(', ') }) : t('ct_dflt_none');
  const stv = tr.status || 'none', note = CT_NOTES[s.id + '|' + k] || '';
  const ro = !CAN;
  if (CERT.EXTRA[k]) {
    d.innerHTML = `<form method="dialog"><div class="ct-dh k-${st}"><small>${esc(s.name)} · ${esc(s.cls)}</small><h2>${esc(colName(k))}</h2><p>${esc(t('ct_s_' + st))}</p></div>
      <div class="ct-db"><div><label>${esc(t('ct_certs'))}</label>${certs}</div>${groupBlock(s, k)}<p class="muted small">${esc(t('ct_x_note'))}</p>${histBlock()}</div>
      <div class="ct-df"><span class="grow"></span><button type="button" class="btn ghost" id="ccan">${esc(t('ct_cancel'))}</button></div></form>`;
    $('ccan').onclick = () => d.close();
    bindGroupBlock(s, k); bindCertAdd(s, k); bindHist(s, k);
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
      ${histBlock()}
      <p class="ct-err" id="cerr" hidden></p>
    </div>
    <div class="ct-df"><span class="grow"></span><button type="button" class="btn ghost" id="ccan">${esc(t('ct_cancel'))}</button>${ro ? '' : `<button type="submit" class="btn" id="csave">${esc(t('ct_save'))}</button>`}</div>
  </form>`;
  d.querySelectorAll('[name=cst]').forEach(r => { r.onchange = () => { $('cdate').hidden = r.value !== 'registered' || !r.checked; }; });
  bindGroupBlock(s, k); bindCertAdd(s, k); bindHist(s, k);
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
  if (st === 'g') { const b = CERT.best(s.certs[k] || [], CERT.today()); v += k === 'sat' ? (CERT.satMath(b) ? 0 : 2) + Math.min(parseFloat(b.result) || 0, 1600) / 1000   // SAT: totals first, Math-only records after them
      : (CERT.RANK[b.level] || 0) * 2 + Math.min(parseFloat(b.result) || 0, 1600) / 1000; }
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
  if (typeof syncUrl === 'function') syncUrl();
  sortOptions(); if (S.length) render();
}
function sortSetup() {
  try { SORT = new URLSearchParams(location.search).get('sort') || localStorage.getItem('ct-sort') || 'name'; } catch {}
  if (!SO_KEYS.includes(SORT) && !(SORT.startsWith('col:') && CERT.COLS.includes(SORT.slice(4)))) SORT = 'name';
  sortOptions();
  $('sort').onchange = () => setSort($('sort').value);
  $('th').addEventListener('click', (e) => { const b = e.target.closest('[data-sort]'); if (b) setSort(b.dataset.sort); });
}
