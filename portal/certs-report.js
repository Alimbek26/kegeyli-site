/* ===== Certificate tracker · Report (certs.html, tab "Report") =====
   Certificates gained in a month, a school year, any period or all time: totals compared with the period before
   (not for all time), by school year (all time and long periods), by class, by subject,
   by teacher (teacher results) and the full list. Prints as an A4 report and downloads as Excel. */

let RP = { data: null, mode: 'month', month: localDay().slice(0, 7), from: localDay().slice(0, 4) + '-01-01', to: localDay() };
const rpNext = (d) => { const x = new Date(d + 'T00:00:00Z'); x.setUTCDate(x.getUTCDate() + 1); return x.toISOString().slice(0, 10); };   // date arithmetic only, not "today"
const rpSy = (d) => { const y = +d.slice(0, 4); return +d.slice(5, 7) >= 9 ? y : y - 1; };   // school year of a date (starts 1 September)
async function rpLoad() {
  if (RP.data && !RP.stale) return RP.data;
  const [st, ce, tr, gr, gm] = await Promise.all([
    fetchAll(() => sb.from('students').select('id, full_name, current_class_id, status').order('id')),
    fetchAll(() => sb.from('student_exam_certificates').select('id, student_id, subject, scope, cert_type, level, result, valid_from').order('id')),
    fetchAll(() => sb.from('cert_tracks').select('student_id, subject, teacher_slug, helped_slug').order('student_id')),
    sb.from('cert_groups').select('id, subject, teacher_slug'),
    fetchAll(() => sb.from('cert_group_members').select('group_id, student_id').order('group_id'))
  ]);
  const named = await fetchAll(() => sb.from('student_exam_certificates').select('id, teacher_slug, teacher_other').or('teacher_slug.not.is.null,teacher_other.not.is.null').order('id'));   // sql/189; an error = not run yet
  const nm = {}; (named.data || []).forEach(x => { nm[x.id] = x; }); (ce.data || []).forEach(c => { c.tch = nm[c.id] || null; });
  const err = st.error || ce.error; if (err) throw err;
  const stu = {}; (st.data || []).forEach(s => { stu[s.id] = s; });
  RP.data = { stu, certs: ce.data || [], tracks: tr.data || [], groups: gr.data || [], mem: gm.data || [] }; RP.stale = false;
  return RP.data;
}
// period [from, to) and the one before it
function rpPeriod() {
  if (RP.mode === 'all') {
    const ds = RP.data.certs.map(c => c.valid_from).filter(Boolean).sort();
    return { all: true, a: '0000-01-01', b: '9999-12-31', label: t('cr_all_label', { a: ds.length ? fmtD(ds[0]) : '—', b: fmtD(localDay()) }), plabel: null };
  }
  if (RP.mode === 'range') {
    let f = RP.from, to = RP.to; if (f > to) [f, to] = [to, f];
    const days = Math.round((Date.parse(rpNext(to)) - Date.parse(f)) / 864e5), pa = new Date(Date.parse(f) - days * 864e5).toISOString().slice(0, 10);
    return { a: f, b: rpNext(to), pa, pb: f, label: fmtD(f) + ' – ' + fmtD(to), plabel: fmtD(pa) + ' – ' + fmtD(new Date(Date.parse(f) - 864e5).toISOString().slice(0, 10)), long: days > 200 };
  }
  if (RP.mode === 'year') {
    const [y, m] = RP.month.split('-').map(Number), sy = m >= 9 ? y : y - 1;
    return { a: `${sy}-09-01`, b: `${sy + 1}-09-01`, pa: `${sy - 1}-09-01`, pb: `${sy}-09-01`, label: `${sy}–${sy + 1}`, plabel: `${sy - 1}–${sy}` };
  }
  const [y, m] = RP.month.split('-').map(Number);
  const iso = (yy, mm) => `${yy + Math.floor((mm - 1) / 12)}-${String(((mm - 1) % 12 + 12) % 12 + 1).padStart(2, '0')}-01`;
  const mon = (yy, mm) => LANG === 'kaa' ? `${MONTHS.kaa[(mm + 11) % 12]}, ${iso(yy, mm).slice(0, 4)}` : new Date(Date.UTC(yy, mm - 1, 1)).toLocaleDateString({ en: 'en', uz: 'uz', ru: 'ru' }[LANG] || 'en', { month: 'long', year: 'numeric', timeZone: 'UTC' });
  return { a: iso(y, m), b: iso(y, m + 1), pa: iso(y, m - 1), pb: iso(y, m), label: mon(y, m), plabel: mon(y, m - 1) };
}
const intlKind = (c) => c.scope === 'international';
// which teacher gets credit for a certificate: named on the certificate → helped → responsible → group teacher → teacher of the subject in the class
function creditOf(c, d) {
  if (c.tch) return c.tch.teacher_slug ? [c.tch.teacher_slug, 'cert'] : [null, 'other'];
  const col = CERT.colOf(c.subject, c.cert_type), k = /ielts/i.test(c.cert_type || '') ? 'ielts' : /sat/i.test(c.cert_type || '') ? 'sat' : col;
  const tr = d.tracks.find(x => x.student_id === c.student_id && (x.subject === k || x.subject === col)) || {};
  if (tr.helped_slug) return [tr.helped_slug, 'helped'];
  if (tr.teacher_slug) return [tr.teacher_slug, 'resp'];
  const gids = new Set(d.mem.filter(m => m.student_id === c.student_id).map(m => m.group_id));
  const g = d.groups.find(x => gids.has(x.id) && (x.subject === k || x.subject === col) && x.teacher_slug);
  if (g) return [g.teacher_slug, 'group'];
  const s = d.stu[c.student_id], cls = s ? (CLSBY[s.current_class_id] || {}).name : '';
  const dl = ((D.dflt[cls] || {})[col] || []); if (dl[0]) return [dl[0], 'dflt'];
  return [null, ''];
}
function rpCalc() {
  const d = RP.data, P = rpPeriod();
  const inP = P.all ? d.certs.slice() : d.certs.filter(c => c.valid_from && c.valid_from >= P.a && c.valid_from < P.b);
  const prev = P.all ? [] : d.certs.filter(c => c.valid_from && c.valid_from >= P.pa && c.valid_from < P.pb);
  const clsOf = (c) => { const s = d.stu[c.student_id]; return s ? (CLSBY[s.current_class_id] || {}).name || t('cr_grad') : '—'; };
  const firstEver = new Set(); const byStu = {};
  d.certs.slice().sort((a, b) => String(a.valid_from).localeCompare(String(b.valid_from))).forEach(c => { if (!byStu[c.student_id]) { byStu[c.student_id] = c; if (c.valid_from >= P.a && c.valid_from < P.b) firstEver.add(c.student_id); } });
  const group = (list, key) => { const m = {}; list.forEach(c => { const k = key(c); (m[k] = m[k] || []).push(c); }); return m; };
  const byCls = group(inP, clsOf), byCol = group(inP, c => (/ielts/i.test(c.cert_type || '') ? 'ielts' : /sat/i.test(c.cert_type || '') ? 'sat' : CERT.colOf(c.subject, c.cert_type)) || 'other');
  const pCls = group(prev, clsOf);
  const byYear = group(inP, c => (c.valid_from ? rpSy(c.valid_from) : ''));
  const credit = {}; inP.forEach(c => { const [tch, why] = creditOf(c, d); const k = tch || '—'; (credit[k] = credit[k] || { list: [], why: {} }).list.push(c); credit[k].why[why] = (credit[k].why[why] || 0) + 1; });
  return { P, inP, prev, firstEver, byCls, byCol, pCls, credit, nat: inP.filter(c => !intlKind(c)).length, intl: inP.filter(intlKind).length,
    stuN: new Set(inP.map(c => c.student_id)).size, clsOf, byYear };
}
const LV = { 'A+': 6, A: 5, 'B+': 4, B: 3, 'C+': 2, C: 1, C2: 6, C1: 5, B2: 4, B1: 3 };
function topLevels(list) { const m = {}; list.forEach(c => { if (c.level) m[c.level] = (m[c.level] || 0) + 1; }); return Object.entries(m).sort((a, b) => (LV[b[0]] || 0) - (LV[a[0]] || 0)).map(([l, n]) => `${l}×${n}`).join(' '); }
function delta(a, b) { if (!b) return a ? '<span class="cr-up">▲ ' + a + '</span>' : '—'; const p = Math.round((a - b) / b * 100); return `<span class="${p >= 0 ? 'cr-up' : 'cr-dn'}">${p >= 0 ? '▲' : '▼'} ${Math.abs(p)}%</span>`; }

let _rpInit = false;
async function reportView() {
  if (!_rpInit) {
    _rpInit = true;
    $('viewR').innerHTML = `<div class="card cr-bar">
      <div class="seg cr-mode"><label><input type="radio" name="crm" value="month" checked><span class="pill">${esc(t('cr_month'))}</span></label><label><input type="radio" name="crm" value="year"><span class="pill">${esc(t('cr_year'))}</span></label><label><input type="radio" name="crm" value="range"><span class="pill">${esc(t('cr_range'))}</span></label><label><input type="radio" name="crm" value="all"><span class="pill">${esc(t('cr_all'))}</span></label></div>
      <input type="month" id="crMonth" value="${RP.month}" max="${localDay().slice(0, 7)}" aria-label="${esc(t('cr_month'))}">
      <span class="cr-range" id="crRange" hidden><label>${esc(t('cr_from'))} <input type="date" id="crFrom" value="${RP.from}" max="${localDay()}"></label><label>${esc(t('cr_to'))} <input type="date" id="crTo" value="${RP.to}" max="${localDay()}"></label></span>
      <span class="grow"></span>
      <a class="btn ghost" href="cert-mag.html" id="crMag" title="${esc(t('mg_open_t'))}">${icon('award', 16)} ${esc(t('mg_open'))}</a>
      <button type="button" class="btn ghost" id="crXls">${icon('download', 16)} Excel</button>
      <button type="button" class="btn" id="crPrn">${icon('file', 16)} ${esc(t('cr_print'))}</button></div>
      <article class="cr-doc card" id="crDoc"><div class="skel" style="height:300px"></div></article>`;
    const modeUi = () => { $('crMonth').hidden = RP.mode === 'all' || RP.mode === 'range'; $('crRange').hidden = RP.mode !== 'range'; };
    $('viewR').querySelectorAll('[name=crm]').forEach(r => { r.onchange = () => { RP.mode = r.value; modeUi(); drawReport(); }; });
    $('crFrom').onchange = () => { if ($('crFrom').value) { RP.from = $('crFrom').value; drawReport(); } };
    $('crTo').onchange = () => { if ($('crTo').value) { RP.to = $('crTo').value; drawReport(); } };
    $('crMonth').onchange = () => { if ($('crMonth').value) { RP.month = $('crMonth').value; drawReport(); } };
    $('crPrn').onclick = () => { document.body.classList.add('cr-printing'); setTimeout(() => window.print(), 50); };
    addEventListener('afterprint', () => document.body.classList.remove('cr-printing'));
    $('crXls').onclick = reportXlsx;
  }
  try { await rpLoad(); } catch (e) { $('crDoc').innerHTML = emptyState('shield', niceError(e)); return; }
  drawReport();
}
function drawReport() {
  const R = rpCalc(), P = R.P;
  const kpi = (n, l, x) => `<div class="cr-k"><b>${n}</b><span>${esc(l)}</span>${x ? `<small>${x}</small>` : ''}</div>`;
  const mx = Math.max(1, ...Object.values(R.byCol).map(x => x.length));
  const clsRows = CLS.map(c => c.name).concat(Object.keys(R.byCls).filter(k => !CLS.some(c => c.name === k)))
    .filter(k => R.byCls[k] || R.pCls[k]).map(k => { const l = R.byCls[k] || []; return `<tr><td><b>${esc(k)}</b></td><td>${l.length}</td><td>${new Set(l.map(c => c.student_id)).size}</td><td>${esc(topLevels(l))}</td>${P.plabel ? `<td>${(R.pCls[k] || []).length}</td><td>${delta(l.length, (R.pCls[k] || []).length)}</td>` : ''}</tr>`; }).join('');
  const tch = Object.entries(R.credit).sort((a, b) => b[1].list.length - a[1].list.length);
  const why = (w) => Object.entries(w).filter(([k]) => k).map(([k, n]) => `${t('cr_why_' + k)} ${n}`).join(' · ');
  const list = R.inP.slice().sort((a, b) => String(a.valid_from).localeCompare(String(b.valid_from)));
  $('crDoc').innerHTML = `
    <header class="cr-h"><small>Kegeyli rayonı qánigelestirilgen mektebi</small><h2>${esc(t('cr_title'))}</h2><p>${esc(P.label)} · ${esc(t('cr_made', { d: fmtD(localDay()) }))}</p></header>
    <div class="cr-ks">${kpi(R.inP.length, t('cr_k_certs'), P.plabel ? delta(R.inP.length, R.prev.length) + ' ' + esc(t('cr_vs', { n: R.prev.length, p: P.plabel })) : '')}
      ${kpi(R.stuN, t('cr_k_stu'))}${kpi(R.firstEver.size, t('cr_k_first'))}${kpi(R.nat + ' / ' + R.intl, t('cr_k_kind'))}</div>
    ${R.inP.length ? `
    ${(P.all || P.long) && Object.keys(R.byYear).length ? `<section><h3>${esc(t('cr_by_year'))}</h3><table class="cr-t cr-years"><thead><tr><th>${esc(t('cr_year'))}</th><th>${esc(t('cr_c_certs'))}</th><th>${esc(t('cr_c_stu'))}</th><th>${esc(t('cr_c_nat'))}</th><th>${esc(t('cr_c_levels'))}</th><th>±</th></tr></thead><tbody>
      ${(() => { const ys = Object.keys(R.byYear).filter(Boolean).sort(); return ys.map((y, i) => { const l = R.byYear[y], pl = i ? R.byYear[ys[i - 1]] : null;
        return `<tr><td><b>${y}–${+y + 1}</b></td><td>${l.length}</td><td>${new Set(l.map(c => c.student_id)).size}</td><td>${l.filter(c => !intlKind(c)).length} / ${l.filter(intlKind).length}</td><td>${esc(topLevels(l))}</td><td>${pl ? delta(l.length, pl.length) : '—'}</td></tr>`; }).join('') +
        (R.byYear[''] ? `<tr><td><b>${esc(t('cr_nodate'))}</b></td><td>${R.byYear[''].length}</td><td>${new Set(R.byYear[''].map(c => c.student_id)).size}</td><td></td><td>${esc(topLevels(R.byYear['']))}</td><td></td></tr>` : ''); })()}</tbody></table></section>` : ''}
    <section><h3>${esc(t('cr_by_subj'))}</h3><div class="cr-bars">${Object.entries(R.byCol).sort((a, b) => b[1].length - a[1].length).map(([k, l]) =>
      `<div class="cr-b"><span>${esc(k === 'other' ? t('sc_other') : colName(k))}</span><i><em style="width:${Math.round(l.length / mx * 100)}%"></em></i><b>${l.length}</b><small>${esc(topLevels(l))}</small></div>`).join('')}</div></section>
    <section><h3>${esc(t('cr_by_class'))}</h3><table class="cr-t"><thead><tr><th>${esc(t('ct_class'))}</th><th>${esc(t('cr_c_certs'))}</th><th>${esc(t('cr_c_stu'))}</th><th>${esc(t('cr_c_levels'))}</th>${P.plabel ? `<th>${esc(P.plabel)}</th><th>±</th>` : ''}</tr></thead><tbody>${clsRows}</tbody></table></section>
    <section><h3>${esc(t('cr_by_teacher'))}</h3><p class="muted small">${esc(t('cr_teacher_note'))}</p><table class="cr-t"><thead><tr><th>${esc(t('ct_teacher'))}</th><th>${esc(t('cr_c_certs'))}</th><th>${esc(t('cr_c_stu'))}</th><th>${esc(t('cr_c_levels'))}</th><th>${esc(t('cr_c_how'))}</th></tr></thead><tbody>
      ${tch.map(([k, v]) => `<tr><td><b>${esc(k === '—' ? t('cr_noteacher') : tName(k))}</b></td><td>${v.list.length}</td><td>${new Set(v.list.map(c => c.student_id)).size}</td><td>${esc(topLevels(v.list))}</td><td class="muted small">${esc(why(v.why))}</td></tr>`).join('')}</tbody></table></section>
    <section><h3>${esc(t('cr_list'))} (${list.length})</h3><table class="cr-t cr-list"><thead><tr><th>№</th><th>${esc(t('ct_student'))}</th><th>${esc(t('ct_class'))}</th><th>${esc(t('ct_subject'))}</th><th>${esc(t('sp_cert_level'))}</th><th>${esc(t('sp_cert_result'))}</th><th>${esc(t('sc_valid_from'))}</th></tr></thead><tbody>
      ${list.map((c, i) => `<tr><td>${i + 1}</td><td>${esc((RP.data.stu[c.student_id] || {}).full_name || '—')}</td><td>${esc(R.clsOf(c))}</td><td>${esc(c.subject || '')}${intlKind(c) ? ' <small class="muted">' + esc(/sat/i.test(c.cert_type || '') ? 'SAT' : 'IELTS') + '</small>' : ''}</td><td><b>${esc(c.level || '')}</b></td><td>${esc(c.result || '')}</td><td>${esc(fmtD(c.valid_from))}</td></tr>`).join('')}</tbody></table></section>`
    : emptyState('award', t('cr_none'))}
    <footer class="cr-sign"><div>${esc(t('cr_sign1'))} <span></span></div><div>${esc(t('cr_sign2'))} <span></span></div></footer>`;
}
function reportXlsx() {
  if (!RP.data) return;
  const R = rpCalc(), P = R.P, h = (a) => a.map(v => ({ v, s: 1 }));
  const s1 = [[{ v: t('cr_title') + ' · ' + P.label, s: 2 }], [], h([t('ct_class'), t('cr_c_certs'), t('cr_c_stu'), t('cr_c_levels')].concat(P.plabel ? [P.plabel] : []))]
    .concat(Object.keys(R.byCls).sort((a, b) => a.localeCompare(b, undefined, { numeric: true })).map(k => [{ v: k }, { n: R.byCls[k].length }, { n: new Set(R.byCls[k].map(c => c.student_id)).size }, { v: topLevels(R.byCls[k]) }].concat(P.plabel ? [{ n: (R.pCls[k] || []).length }] : [])));
  const s2 = [[{ v: t('cr_by_teacher') + ' · ' + P.label, s: 2 }], [], h([t('ct_teacher'), t('cr_c_certs'), t('cr_c_stu'), t('cr_c_levels')])]
    .concat(Object.entries(R.credit).sort((a, b) => b[1].list.length - a[1].list.length).map(([k, v]) => [{ v: k === '—' ? t('cr_noteacher') : tName(k) }, { n: v.list.length }, { n: new Set(v.list.map(c => c.student_id)).size }, { v: topLevels(v.list) }]));
  const s3 = [[{ v: t('cr_list') + ' · ' + P.label, s: 2 }], [], h(['№', t('ct_student'), t('ct_class'), t('ct_subject'), t('sp_cert_level'), t('sp_cert_result'), t('sc_valid_from')])]
    .concat(R.inP.map((c, i) => [{ n: i + 1 }, { v: (RP.data.stu[c.student_id] || {}).full_name || '' }, { v: R.clsOf(c) }, { v: c.subject }, { v: c.level || '' }, { n: c.result }, { v: fmtD(c.valid_from) }]));
  const ys = Object.keys(R.byYear).sort((a, b) => (a === '') - (b === '') || a.localeCompare(b));
  const s0 = [[{ v: t('cr_by_year') + ' · ' + P.label, s: 2 }], [], h([t('cr_year'), t('cr_c_certs'), t('cr_c_stu'), t('cr_c_nat'), t('cr_c_levels')])]
    .concat(ys.map(y => { const l = R.byYear[y]; return [{ v: y ? `${y}–${+y + 1}` : t('cr_nodate') }, { n: l.length }, { n: new Set(l.map(c => c.student_id)).size }, { v: l.filter(c => !intlKind(c)).length + ' / ' + l.filter(intlKind).length }, { v: topLevels(l) }]; }));
  const blob = CT_XLSX.book((P.all || P.long ? [{ name: t('cr_by_year'), rows: s0, widths: [14, 14, 12, 22, 30], freeze: [0, 3], filterRow: 3 }] : []).concat([
    { name: t('cr_by_class'), rows: s1, widths: [10, 14, 12, 30, 14], freeze: [0, 3], filterRow: 3 },
    { name: t('cr_by_teacher'), rows: s2, widths: [30, 14, 12, 30], freeze: [0, 3], filterRow: 3 },
    { name: t('cr_list'), rows: s3, widths: [5, 30, 8, 28, 8, 8, 12], freeze: [0, 3], filterRow: 3 }]));
  const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = (t('cr_title') + ' ' + P.label).replace(/[\\/:*?"<>|]+/g, ' ') + '.xlsx'; a.click();
}
