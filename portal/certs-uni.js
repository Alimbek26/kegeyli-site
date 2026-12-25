/* ===== Certificate tracker · Universities (certs.html, tab "Universities") =====
   Where can a student study? Every direction of last year's admission (official pass scores and subject pairs,
   portal/data/uni-2026.json from _src/unis.py) is scored with ITS OWN two subjects and the student's real
   certificates (uni-core.js + dtm-core.js), then compared with the grant and contract pass scores.
   "Any score" mode compares a typed score with every direction (for any pupil or parent).
   Reads only what the tracker already reads: no new tables. */

const OT = { data: null, rows: null, err: null, sid: null, lim: 100 };
const OT_YEAR = 2026;
const otPrefs = () => { try { return Object.assign({ mode: 'st', num: 150, pair: '', base: 'sure', form: '0', lang: 'all', region: '', field: 'all' }, JSON.parse(dtGet('otm-f', '{}'))); } catch { return {}; } };
const otSave = (p) => dtSet('otm-f', JSON.stringify(p));
const otPair = (a, b) => `${otSubj(a)} + ${otSubj(b)}`;
function otSubj(k) {
  if (k === 'kaa') return colName('kaa');
  if (k === 'kasb' || k === 'oth') return k;
  return blockName(k);
}
async function otLoad() {
  OT.err = null;   // an earlier failed request must not stay on the page
  if (!OT.data) {
    try {
      const r = await fetch('data/uni-' + OT_YEAR + '.json', { cache: 'no-cache' });
      if (!r.ok) throw new Error(r.status);
      OT.data = await r.json(); OT.rows = UNI.rows(OT.data);
    } catch { OT.err = t('otm_nodata'); return; }
  }
  if (!DT.S || DT.stale) await dtLoad();  // students and certificates, shared with the DTM tab
  if (DT.err) OT.err = DT.err;
}
let _otInit = false;
async function univView(again) {
  if (!_otInit) {
    _otInit = true;
    $('viewU').innerHTML = `<div class="card otm-head" id="otHead"><div class="skel" style="height:120px"></div></div><div id="otBody"><div class="skel" style="height:260px"></div></div>`;
    $('viewU').addEventListener('click', onOtClick);
    $('viewU').addEventListener('change', onOtChange);
    $('viewU').addEventListener('input', (e) => { if (e.target.id === 'otQ' || e.target.id === 'otNum') { OT.lim = 100; otDraw(); } });
  }
  if (!OT.rows || !DT.S || DT.stale || OT.err || again) { if (again) DT.S = null; await otLoad(); }
  otHead(); otDraw();
}
function otHead() {
  const box = $('otHead');
  if (OT.err) { box.innerHTML = emptyState('shield', OT.err); return; }
  const p = otPrefs();
  const studs = DT.S.slice().sort((a, b) => a.cls.localeCompare(b.cls, undefined, { numeric: true }) || a.name.localeCompare(b.name));
  if (!OT.sid || !studs.some(s => s.id === OT.sid)) OT.sid = (studs.find(s => s.plan && s.plan.block1) || studs[0] || {}).id || null;
  const byCls = {}; studs.forEach(s => { (byCls[s.cls] = byCls[s.cls] || []).push(s); });
  const regions = [...new Set(OT.data.u.map(u => u[1]))].sort();
  const pairs = {}; OT.rows.forEach(r => { if (r.s1 !== 'kasb' && r.s1 !== 'oth' && r.s2 !== 'kasb' && r.s2 !== 'oth') pairs[r.s1 + '|' + r.s2] = (pairs[r.s1 + '|' + r.s2] || 0) + 1; });
  const sel = (id, label, opts, val) => `<label class="otm-f">${esc(label)} <select id="${id}">${opts.map(([v, l]) => `<option value="${esc(v)}"${String(v) === String(val) ? ' selected' : ''}>${esc(l)}</option>`).join('')}</select></label>`;
  box.innerHTML = `<div class="dtm-ht"><h2>${icon('grad', 20)} ${esc(t('otm_title'))}</h2><p class="muted">${esc(t('otm_lead', { y: OT_YEAR }))}</p></div>
    <div class="otm-ctl">
      <div class="dtm-gr" role="group"><button type="button" class="ct-ch${p.mode === 'st' ? ' on' : ''}" data-otm="st" aria-pressed="${p.mode === 'st'}">${icon('user', 15)} ${esc(t('ct_student'))}</button>
        <button type="button" class="ct-ch${p.mode === 'num' ? ' on' : ''}" data-otm="num" aria-pressed="${p.mode === 'num'}">${esc(t('otm_any'))}</button></div>
      ${p.mode === 'st' ? `<label class="otm-f otm-st">${esc(t('ct_student'))} <select id="otSt">${Object.entries(byCls).map(([c, l]) => `<optgroup label="${esc(c)}">${l.map(s => `<option value="${esc(s.id)}"${s.id === OT.sid ? ' selected' : ''}>${esc(s.name)}${s.plan && s.plan.block1 ? '' : ' ·'}</option>`).join('')}</optgroup>`).join('')}</select></label>
        ${sel('otBase', t('otm_base'), [['sure', t('otm_b_sure')], ['target', t('otm_b_target')]], p.base)}`
      : `<label class="otm-f">${esc(t('otm_score'))} <input type="number" id="otNum" min="56" max="189" step="0.1" value="${p.num}" class="dtm-tn"></label>
        ${sel('otPair', t('otm_subj'), [['', t('otm_all_pairs')]].concat(Object.keys(pairs).sort((a, b) => pairs[b] - pairs[a]).map(k => [k, otPair(...k.split('|'))])), p.pair)}`}
      ${sel('otForm', t('otm_form'), [['all', t('otm_all_forms')]].concat(UNI.FORMS.map((f, i) => [String(i), t('otm_f' + i)])), p.form)}
      ${sel('otLang', t('otm_lang'), [['all', t('otm_all_langs')]].concat(UNI.LANGS.map((f, i) => [String(i), t('otm_l' + i)])), p.lang)}
      ${sel('otReg', t('otm_region'), [['', t('otm_all_regions')]].concat(regions.map(r => [r, r])), p.region)}
      ${p.mode === 'st' ? `<div class="dtm-gr" role="group"><button type="button" class="ct-ch${p.field !== 'mine' ? ' on' : ''}" data-otf="all" aria-pressed="${p.field !== 'mine'}">${esc(t('otm_field_all'))}</button>
        <button type="button" class="ct-ch${p.field === 'mine' ? ' on' : ''}" data-otf="mine" aria-pressed="${p.field === 'mine'}">${esc(t('otm_field_mine'))}</button></div>` : ''}
      <div class="search grow"><span>${icon('search', 16)}</span><input id="otQ" type="search" autocomplete="off" placeholder="${esc(t('otm_search'))}" aria-label="${esc(t('otm_search'))}"></div>
      <button type="button" class="btn ghost ct-tbtn" id="otXls">${icon('download', 16)} <span>Excel</span></button>
    </div>`;
}
// the list for the current settings: [{ row, pts, j, mine, r }]
function otList() {
  const p = otPrefs(), q = ($('otQ') && $('otQ').value || '').trim().toLowerCase();
  const o = { onDate: dtAdm(), form: p.form === 'all' ? null : +p.form, lang: p.lang === 'all' ? null : +p.lang, region: p.region || null };
  let list, st = null;
  if (p.mode === 'num') {
    const n = Math.min(189, Math.max(0, +($('otNum') ? $('otNum').value : p.num) || 0));
    list = OT.rows.filter(r => (o.form === null || r.form === o.form) && (o.lang === null || r.lang === o.lang) && (!o.region || r.region === o.region) &&
      r.s1 !== 'kasb' && r.s2 !== 'kasb' && r.s1 !== 'oth' && r.s2 !== 'oth' && (!p.pair || r.s1 + '|' + r.s2 === p.pair))
      .map(row => ({ row, pts: n, mine: false, j: UNI.judge(row, n, 0) }));
  } else {
    st = DT.S.find(s => s.id === OT.sid);
    if (!st) return { list: [], st: null, p };
    o.field = p.field === 'mine' && st.plan && st.plan.block1 ? 'mine' : 'all';
    if (p.base === 'target' && st.plan && st.plan.block1) { o.base = 'target'; o.target = dtTo(st.plan); }
    list = UNI.match(st, OT.rows, o);
  }
  if (q) list = list.filter(m => (m.row.uni + ' ' + m.row.name + ' ' + m.row.code).toLowerCase().includes(q));
  return { list: UNI.rank(list), st, p };
}
const otChip = (x, places) => {
  if (!x) return `<span class="otm-c na">—</span>`;
  const cls = x.st === 'ok' ? 'ok' : x.st === 'test' ? 'test' : 'no';
  const txt = x.st === 'ok' ? t('otm_ok', { n: dtShort(x.margin) }) : x.st === 'test' ? t('otm_test', { n: dtShort(x.need) }) : t('otm_no', { n: dtShort(x.need) });
  return `<span class="otm-c ${cls}">${x.st === 'ok' ? icon('check', 13) + ' ' : ''}${esc(txt)}</span>`;
};
function otDraw() {
  const box = $('otBody');
  if (OT.err) { box.innerHTML = ''; return; }
  const { list, st, p } = otList(), n = UNI.counts(list);
  const k = (v, l, cls) => `<div class="dtm-k${cls ? ' ' + cls : ''}"><b>${v}</b><span>${esc(l)}</span></div>`;
  let who = '';
  if (st) {
    const own = st.plan && st.plan.block1 ? DTM.calc(st, dtAdm()) : null;
    who = `<p class="otm-who"><b>${esc(st.name)}</b> · ${esc(st.cls)}${own ? ` · ${esc(blockName(st.plan.block1))} + ${esc(blockName(st.plan.block2))} · <b>${esc(dtShort(own.sure))}</b> / 189 ${esc(t('dtm_sure'))}` : ` · ${esc(t('dtm_nofield_h'))}`}
      ${p.base === 'target' && own ? ` · ${esc(t('dtm_target'))} ${dtTo(st.plan)}` : ''}</p>`;
  }
  const head = `<tr><th>${esc(t('otm_col_uni'))}</th><th>${esc(t('otm_col_dir'))}</th><th>${esc(t('otm_form'))}</th><th class="n">${esc(p.mode === 'st' ? t('otm_col_pts') : t('otm_score'))}</th>
    <th>${esc(t('otm_grant'))}</th><th>${esc(t('otm_contract'))}</th></tr>`;
  const row = (m) => `<tr class="${m.mine ? 'mine' : ''}"><td><b>${esc(m.row.uni)}</b><small>${esc(m.row.region)}</small></td>
    <td>${esc(m.row.name)}${m.mine ? ` <em class="otm-mine">${esc(t('otm_mine'))}</em>` : ''}<small>${esc(m.row.code)} · ${esc(otPair(m.row.s1, m.row.s2))}</small></td>
    <td><small>${esc(t('otm_f' + m.row.form))}<br>${esc(t('otm_l' + m.row.lang))}</small></td>
    <td class="n" ${m.r ? `title="${esc(t('otm_pts_note', { n: dtShort(m.r.sure) }))}"` : ''}><b>${esc(dtShort(m.pts))}</b></td>
    <td>${m.row.gN ? `<span class="otm-s">${esc(dtShort(m.row.g))} <small>${esc(t('otm_places', { n: m.row.gN }))}</small></span>` : ''}${otChip(m.j.g)}</td>
    <td>${m.row.cN ? `<span class="otm-s">${esc(dtShort(m.row.c))} <small>${esc(t('otm_places', { n: m.row.cN }))}</small></span>` : ''}${otChip(m.j.c)}</td></tr>`;
  const shown = list.slice(0, OT.lim);
  box.innerHTML = who + `<div class="dtm-ks otm-ks">${k(n.gOk, t('otm_k_gok'), 'g')}${k(n.gTest, t('otm_k_gtest'))}${k(n.cOk, t('otm_k_cok'), 'g')}${k(n.cTest, t('otm_k_ctest'))}${k(list.length, t('otm_k_n'))}</div>` +
    (list.length ? `<div class="card ct-tw otm-tw"><table class="otm-t" id="otTable"><thead>${head}</thead><tbody>${shown.map(row).join('')}</tbody></table></div>
      ${list.length > OT.lim ? `<p class="otm-more"><button type="button" class="btn ghost" id="otMore">${esc(t('otm_more', { n: Math.min(100, list.length - OT.lim) }))}</button></p>` : ''}`
      : `<div class="card">${emptyState('search', t('otm_none'))}</div>`) +
    `<p class="muted small otm-src">${icon('book', 14)} ${esc(t('otm_src', { s: OT.data.source }))} ${esc(t('otm_creative'))}</p>`;
}
function onOtChange(e) {
  const p = otPrefs(), id = e.target.id;
  if (id === 'otSt') { OT.sid = e.target.value; OT.lim = 100; return otDraw(); }
  const map = { otBase: 'base', otForm: 'form', otLang: 'lang', otReg: 'region', otPair: 'pair', otNum: 'num' };
  if (!map[id]) return;
  p[map[id]] = e.target.value; otSave(p); OT.lim = 100; otDraw();
}
function onOtClick(e) {
  const b = e.target.closest('button'); if (!b) return;
  const p = otPrefs();
  if (b.dataset.otm) { p.mode = b.dataset.otm; otSave(p); OT.lim = 100; otHead(); return otDraw(); }
  if (b.dataset.otf) { p.field = b.dataset.otf; otSave(p); OT.lim = 100; otHead(); return otDraw(); }
  if (b.id === 'otMore') { OT.lim += 100; return otDraw(); }
  if (b.id === 'otXls') return otXls();
}
// from the DTM tab: open this tab for one student
function univFor(sid) {
  OT.sid = sid; const p = otPrefs(); p.mode = 'st'; otSave(p);
  showTab('u');
}
function otXls() {
  const { list, st, p } = otList();
  if (!list.length) return toast(t('otm_none'), 'err');
  const txt = (x) => (!x ? '' : x.st === 'ok' ? t('otm_ok', { n: dtShort(x.margin) }) : x.st === 'test' ? t('otm_test', { n: dtShort(x.need) }) : t('otm_no', { n: dtShort(x.need) }));
  const fill = (x) => (!x ? 0 : x.st === 'ok' ? 3 : x.st === 'test' ? 5 : 8);
  const title = t('otm_title') + ' · ' + (st ? st.name + ' (' + st.cls + ')' : t('otm_any') + ' ' + (+$('otNum').value || p.num)) + ' · ' + OT_YEAR;
  const out = [[{ v: title, s: 2 }], [], ['№', t('otm_col_uni'), t('otm_region'), t('otm_col_dir'), 'Kod', t('otm_subj'), t('otm_form'), t('otm_lang'), p.mode === 'st' ? t('otm_col_pts') : t('otm_score'),
    t('otm_grant'), t('otm_places', { n: '' }).trim(), t('otm_grant'), t('otm_contract'), t('otm_places', { n: '' }).trim(), t('otm_contract')].map(v => ({ v, s: 1 }))];
  list.forEach((m, i) => out.push([{ n: i + 1 }, { v: m.row.uni }, { v: m.row.region }, { v: m.row.name }, { v: m.row.code }, { v: otPair(m.row.s1, m.row.s2) }, { v: t('otm_f' + m.row.form) }, { v: t('otm_l' + m.row.lang) },
    { n: m.pts, s: 19 }, { n: m.row.gN ? m.row.g : '' }, { n: m.row.gN || '' }, { v: txt(m.j.g), s: fill(m.j.g) }, { n: m.row.cN ? m.row.c : '' }, { n: m.row.cN || '' }, { v: txt(m.j.c), s: fill(m.j.c) }]));
  out.push([], [{ v: t('otm_src', { s: OT.data.source }) }]);
  const blob = CT_XLSX.book([{ name: t('otm_tab'), rows: out, widths: [5, 40, 18, 40, 11, 26, 12, 12, 9, 9, 7, 20, 9, 7, 20], freeze: [2, 3], filterRow: 3, fEnd: out.length - 2 }]);
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob); a.download = ('Oliygohlar ' + (st ? st.name : (+$('otNum').value || p.num)) + ' ' + localDay()).replace(/[\\/:*?"<>|]+/g, ' ') + '.xlsx';
  document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 4000);
  toast(t('otm_xls_done', { n: list.length }));
}
