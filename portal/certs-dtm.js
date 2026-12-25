/* ===== Certificate tracker · DTM points (certs.html, tab "DTM points") =====
   Grades 9–11. For each student with a field (1st and 2nd subject, mother tongue: cert_plans), how many of the
   189 DTM points the certificates already guarantee on the admission date, what is left for the test, and the
   step that would add the most. The rules are in dtm-core.js (one place to update each spring).
   Reads only what the tracker already reads: no new tables. */

const DT = { S: null, err: null, open: null };
const dtGet = (k, d) => { try { return localStorage.getItem(k) || d; } catch { return d; } };
const dtSet = (k, v) => { try { localStorage.setItem(k, v); } catch {} };
const dtAdm = () => { const v = dtGet('dtm-adm', ''); return /^\d{4}-\d{2}-\d{2}$/.test(v) && v >= localDay() ? v : DTM.admissionDate(localDay()); };
const dtT = () => { const v = +dtGet('dtm-t', 150); return v >= 50 && v <= 189 ? v : 150; };
// targets by field (pair of blocks), on this device; empty = the general target
const dtTF = () => { try { const o = JSON.parse(dtGet('dtm-tf', '{}')); return o && typeof o === 'object' ? o : {}; } catch { return {}; } };
const dtTo = (plan) => { const v = +dtTF()[plan.block1 + '|' + plan.block2]; return v >= 50 && v <= 189 ? v : dtT(); };
// what is already happening in a subject: registered (exam date), in a group, preparing
function dtStat(s, col) {
  const tr = s.tracks[col] || {}, g = (s.groups[col] || [])[0];
  if (tr.status === 'registered') return tr.exam_date ? t('dtm_st_reg', { d: fmtD(tr.exam_date) }) : t('dtm_st_reg0');
  if (g) return t('dtm_st_grp', { g: g.title });
  if (tr.status === 'preparing') return t('dtm_st_prep');
  return '';
}
const dtN = (n) => (Math.round(n * 100) / 100).toString();
const dtShort = (n) => (Math.round(n * 10) / 10).toString();
function dtPlace(p) {   // "1st subject · Maths"
  const what = p.id === 'b1' ? t('dtm_p_b1') : p.id === 'b2' ? t('dtm_p_b2') : t('dtm_p_m');
  const name = p.block ? blockName(p.block) : p.id === 'ona' ? t('ct_native') + ' (' + colName(p.col) + ')' : colName(p.col);
  return { what, name };
}
function dtTip(x) {
  const s = x.block ? blockName(x.block) : colName(x.col);
  if (x.kind === 'test') return t('dtm_tip_test', { s });
  if (x.kind === 'renew') return t('dtm_tip_renew', { s, n: dtN(x.gain) });
  if (x.kind === 'b1') return t('dtm_tip_b1', { s, n: dtN(x.gain) });
  if (x.kind === 'raise') return t('dtm_tip_raise', { s, v: x.score, n: dtN(x.gain) });
  return t('dtm_tip_none', { s, n: dtN(x.gain) });
}
function dtGoal(r, T) {   // { cls, text } for the target line
  const g = DTM.toTarget(r, T);
  if (g.reached) return { g, cls: 'ok', text: t('dtm_reached') + ' (' + T + ')' };
  if (g.impossible) return { g, cls: 'x', text: t('dtm_impossible') };
  return { g, cls: g.pct > 70 ? 'x' : g.pct > 40 ? 'w' : '', text: t('dtm_need', { n: dtShort(g.need), p: g.pct }) };
}
const dtAns = (g) => g.answers.map(a => `${a.block ? blockName(a.block) : colName(a.col)} ${a.n}/${a.of}`).join(' · ');
const dtState = (p) => (p.full ? 'full' : p.pts > 0 ? 'part' : 'test');
// the 189-point bar: one segment per place, as wide as its points; filled by what the certificates give
function dtBar(r, small, T, fc) {
  const fcTo = {}; (fc ? fc.lines : []).forEach(l => { fcTo[l.id] = l.to; });
  return `<div class="dtm-bar${small ? ' sm' : ''}" role="img" aria-label="${esc(dtN(r.sure) + ' / 189')}">${T ? `<b class="dtm-tg" style="left:${Math.round(T / 189 * 1000) / 10}%" title="${esc(t('dtm_target') + ': ' + T)}"></b>` : ''}${r.places.map(p => {
    const { what, name } = dtPlace(p);
    return `<span class="dtm-seg${p.lost ? ' lost' : ''}" style="flex:${p.max}" title="${esc(what + ' · ' + name + ': ' + dtN(p.pts) + ' / ' + p.max)}">${fcTo[p.id] ? `<i class="fc" style="width:${Math.round(fcTo[p.id] / p.max * 1000) / 10}%"></i>` : ''}<i class="${dtState(p)}" style="width:${Math.round(p.pts / p.max * 1000) / 10}%"></i></span>`;
  }).join('')}</div>`;
}
const dtChips = (r) => `<div class="dtm-chips">${r.places.map(p => { const { what, name } = dtPlace(p);
  return `<span class="dtm-chip ${dtState(p)}${p.lost ? ' lost' : ''}" title="${esc(what)}"><small>${esc(what)}</small> ${esc(name)} <b>${esc(dtShort(p.pts))}<span>/${p.max}</span></b></span>`; }).join('')}</div>`;

async function dtLoad() {
  const ids = CLS.filter(c => c.grade >= 9).map(c => c.id);
  const r = await loadScope(ids, true);
  if (r.error) { DT.err = r.error; return; }
  DT.S = r.S; DT.err = null; DT.stale = false;
  // mock tests (sql/33): per student and subject, the average of the last two results in % (best group if several)
  DT.mock = {};
  const [m, sc] = await Promise.all([
    sb.from('cert_mocks').select('id, group_id, taken_on, max_score').order('taken_on'),
    fetchAll(() => sb.from('cert_mock_scores').select('mock_id, student_id, score').order('mock_id'))
  ]);
  if (m.error || sc.error) return;   // before sql/33: no forecast, everything else works
  const subj = {}; (r.GRP || []).forEach(g => { subj[g.id] = g.subject; });
  const byMock = {}; (m.data || []).forEach(x => { byMock[x.id] = x; });
  const seq = {};   // student|subject|group -> [[date, pct]]
  (sc.data || []).forEach(x => { const mk = byMock[x.mock_id]; if (!mk || !subj[mk.group_id] || !mk.max_score) return;
    const k = x.student_id + '|' + subj[mk.group_id] + '|' + mk.group_id; (seq[k] = seq[k] || []).push([String(mk.taken_on), x.score / mk.max_score * 100]); });
  Object.entries(seq).forEach(([k, l]) => {
    const [sid, col] = k.split('|'); l.sort((a, b) => a[0].localeCompare(b[0]));
    const last = l.slice(-2), v = Math.round(last.reduce((a, x) => a + x[1], 0) / last.length * 10) / 10;
    const o = DT.mock[sid] = DT.mock[sid] || {}; if (o[col] === undefined || v > o[col]) o[col] = v;
  });
}
let _dtInit = false;
async function dtmView(again) {
  if (!_dtInit) {
    _dtInit = true;
    const grades = [...new Set(CLS.filter(c => c.grade >= 9).map(c => c.grade))].sort((a, b) => b - a);
    const g0 = dtGet('dtm-g', grades.includes(11) ? '11' : 'all');
    const R = DTM.RULES;
    $('viewD').innerHTML = `<div class="card dtm-head"><div class="dtm-ht"><h2>${icon('chart', 20)} ${esc(t('dtm_title'))}</h2><p class="muted">${esc(t('dtm_lead'))}</p></div>
        <div class="dtm-ctl">
          <div class="dtm-gr" role="group" aria-label="${esc(t('ct_class'))}">${grades.map(g => `<button type="button" class="ct-ch${String(g) === g0 ? ' on' : ''}" data-dtg="${g}" aria-pressed="${String(g) === g0}">${esc(t('dtm_grade', { n: g }))}</button>`).join('')}
            <button type="button" class="ct-ch${g0 === 'all' ? ' on' : ''}" data-dtg="all" aria-pressed="${g0 === 'all'}">${esc(t('dtm_all'))}</button></div>
          <div class="search grow"><span>${icon('search', 16)}</span><input id="dtQ" type="search" autocomplete="off" placeholder="${esc(t('ct_search'))}" aria-label="${esc(t('ct_search'))}"></div>
          <label class="dtm-adm" title="${esc(t('dtm_adm_t'))}">${esc(t('dtm_adm'))} <input type="date" id="dtAdm" value="${dtAdm()}" min="${localDay()}"></label>
          <label class="dtm-adm" title="${esc(t('dtm_target_t'))}">${esc(t('dtm_target'))} <input type="number" id="dtT" min="50" max="189" step="1" value="${dtT()}" class="dtm-tn"></label>
          <label class="dtm-adm">${esc(t('dtm_sort'))} <select id="dtSort"><option value="pts">${esc(t('dtm_sort_pts'))}</option><option value="gap">${esc(t('dtm_sort_gap'))}</option><option value="name">${esc(t('ct_student'))}</option><option value="cls">${esc(t('ct_class'))}</option></select></label>
          <button type="button" class="btn ghost ct-tbtn" id="dtPrint">${icon('file', 16)} <span>${esc(t('dtm_print'))}</span></button>
          <button type="button" class="btn ghost ct-tbtn" id="dtXls">${icon('download', 16)} <span>Excel</span></button>
        </div>
        <details class="dtm-rules dtm-tfs" id="dtTfs"><summary>${icon('flag', 15)} ${esc(t('dtm_tf'))}</summary><div id="dtTfBox"></div></details>
        <details class="dtm-rules"><summary>${icon('book', 15)} ${esc(t('dtm_rules', { y: R.year }))}</summary>
          <ul><li>${esc(t('dtm_r1'))}</li><li>${esc(t('dtm_r2'))}</li><li>${esc(t('dtm_r3'))}</li><li>${esc(t('dtm_r4'))}</li><li>${esc(t('dtm_r6'))}</li><li class="w">${esc(t('dtm_r5'))}</li></ul></details>
      </div>
      <div id="dtBody"><div class="skel" style="height:260px"></div></div>`;
    $('dtSort').value = dtGet('dtm-sort', 'pts');
    $('viewD').addEventListener('click', onDtClick);
    $('dtQ').addEventListener('input', dtDraw);
    $('dtSort').onchange = () => { dtSet('dtm-sort', $('dtSort').value); dtDraw(); };
    $('dtAdm').onchange = () => { const v = $('dtAdm').value; if (/^\d{4}-\d{2}-\d{2}$/.test(v)) dtSet('dtm-adm', v); $('dtAdm').value = dtAdm(); DT.open = null; dtDraw(); };
    $('dtXls').onclick = dtXls;
    $('dtPrint').onclick = dtPrintReport;
    $('dtT').onchange = () => { const v = Math.round(Math.min(189, Math.max(50, +$('dtT').value || 150))); dtSet('dtm-t', v); $('dtT').value = v; dtTfDraw(); dtDraw(); };
    $('dtTfBox').addEventListener('change', (e) => {
      const i = e.target.closest('[data-tf]'); if (!i) return;
      const o = dtTF(), v = Math.round(+i.value);
      if (i.value === '' || !(v >= 50 && v <= 189)) { delete o[i.dataset.tf]; i.value = ''; } else { o[i.dataset.tf] = v; i.value = v; }
      dtSet('dtm-tf', JSON.stringify(o)); dtDraw();
    });
    $('viewD').addEventListener('input', (e) => { if (e.target.closest('.dtm-wi')) dtWhatIf(); });
    $('viewD').addEventListener('change', (e) => { if (e.target.closest('.dtm-wi')) dtWhatIf(); });
    $('viewD').addEventListener('toggle', (e) => { const c = e.target.classList; if (!c) return;
      if (c.contains('dtm-cls')) dtSet('dtm-cls', e.target.open ? '1' : '0'); else if (c.contains('dtm-gain')) dtSet('dtm-gain', e.target.open ? '1' : '0'); }, true);
  }
  if (!DT.S || DT.stale || again) await dtLoad();
  dtTfDraw();
  dtDraw();
}
function dtTfDraw() {
  if (!DT.S) return;
  const n = {}; DT.S.forEach(s => { if (s.plan && s.plan.block1 && s.plan.block2) { const k = s.plan.block1 + '|' + s.plan.block2; n[k] = (n[k] || 0) + 1; } });
  const tf = dtTF(), keys = Object.keys(n).sort((a, b) => n[b] - n[a] || a.localeCompare(b));
  $('dtTfBox').innerHTML = `<p class="muted small">${esc(t('dtm_tf_d', { t: dtT() }))}</p>` + (keys.length ? `<div class="dtm-tfl">${keys.map(k => { const [a, b] = k.split('|');
    return `<label><span>${esc(blockName(a))} + ${esc(blockName(b))} <small>${esc(t('dtm_tf_n', { n: n[k] }))}</small></span><input type="number" min="50" max="189" step="1" data-tf="${k}" value="${tf[k] || ''}" placeholder="${dtT()}"></label>`; }).join('')}</div>` : `<p class="muted small">${esc(t('dtm_none'))}</p>`);
}
function dtList() {
  const g = (document.querySelector('[data-dtg].on') || {}).dataset?.dtg || 'all', q = ($('dtQ').value || '').trim().toLowerCase(), adm = dtAdm();
  const inScope = DT.S.filter(s => (g === 'all' || String(s.grade) === g) && (!q || s.name.toLowerCase().includes(q) || s.cls.toLowerCase() === q));
  const rows = [], none = [];
  inScope.forEach(s => { const r = DTM.calc(s, adm); if (r) rows.push({ s, r, T: dtTo(s.plan), fc: DTM.forecast(r, (DT.mock || {})[s.id]) }); else none.push(s); });
  const so = $('dtSort').value;
  const gap = (x) => (x.r.sure >= x.T ? 1000 + (189 - x.r.sure) : x.T - x.r.sure);
  rows.sort(so === 'gap' ? (a, b) => gap(a) - gap(b) || a.s.name.localeCompare(b.s.name) : so === 'name' ? (a, b) => a.s.name.localeCompare(b.s.name) : so === 'cls' ? (a, b) => a.s.cls.localeCompare(b.s.cls, undefined, { numeric: true }) || b.r.sure - a.r.sure
    : (a, b) => b.r.sure - a.r.sure || a.s.name.localeCompare(b.s.name));
  return { rows, none, adm };
}
function dtDraw() {
  const box = $('dtBody');
  if (DT.err) { box.innerHTML = emptyState('shield', DT.err); return; }
  const { rows, none, adm } = dtList();
  DT.none = none;
  const T = dtT(), anyTf = Object.keys(dtTF()).length > 0;
  const f = DT.f || 'all', shown = rows.filter(x => f === 'all' || (f === 'below' ? x.r.sure < x.T : f === 'ok' ? x.r.sure >= x.T : x.r.lost.length));
  const avg = rows.length ? rows.reduce((a, x) => a + x.r.sure, 0) / rows.length : 0;
  const k = (v, l, cls) => `<div class="dtm-k${cls ? ' ' + cls : ''}"><b>${esc(String(v))}</b><span>${esc(l)}</span></div>`;
  const lost = rows.filter(x => x.r.lost.length).length;
  const kpis = `<div class="dtm-ks">${k(rows.length + (none.length ? ' / ' + (rows.length + none.length) : ''), t('dtm_k_field'))}${k(rows.length ? dtShort(avg) : '—', t('dtm_k_avg'))}
    ${k(rows.filter(x => x.r.sure >= 188.995).length, t('dtm_k_full'), 'g')}${k(rows.filter(x => x.r.sure >= x.T).length, anyTf ? t('dtm_k_target2') : t('dtm_k_target', { t: T }))}${k(lost, t('dtm_k_lost'), lost ? 'r' : '')}</div>
    <p class="dtm-leg"><span><i class="full"></i>${esc(t('dtm_leg_full'))}</span><span><i class="part"></i>${esc(t('dtm_leg_part'))}</span><span><i class="test"></i>${esc(t('dtm_leg_test'))}</span><span><i class="lost"></i>${esc(t('dtm_k_lost'))}</span>${rows.some(x => x.fc.extra > 0) ? `<span><i class="fc"></i>${esc(t('dtm_leg_fc'))}</span>` : ''}
      <span class="muted">${esc(t('dtm_adm'))}: ${esc(fmtD(adm))}</span></p>`;
  const byC = {}; DT.S.filter(s => rows.some(x => x.s === s) || none.includes(s)).forEach(s => { (byC[s.cls] = byC[s.cls] || { cls: s.cls, n: 0, f: [], lost: 0 }).n++; });
  rows.forEach(x => { const c = byC[x.s.cls]; c.f.push(x); if (x.r.lost.length) c.lost++; });
  const cl = Object.values(byC).sort((a, b) => a.cls.localeCompare(b.cls, undefined, { numeric: true }));
  const clsCard = cl.length > 1 ? `<details class="card dtm-gain dtm-cls" ${dtGet('dtm-cls', '0') === '1' ? 'open' : ''}><summary><b>${icon('users', 16)} ${esc(t('dtm_cls_h'))}</b></summary>
    <div class="ct-tw"><table class="dtm-ct"><thead><tr><th>${esc(t('ct_class'))}</th><th>${esc(t('dtm_k_field'))}</th><th>${esc(t('dtm_k_avg'))}</th><th>${esc(t('dtm_f_ok'))}</th><th>${esc(t('dtm_f_below'))}</th><th>${esc(t('dtm_k_lost'))}</th></tr></thead><tbody>
    ${cl.map(c => { const ok = c.f.filter(x => x.r.sure >= x.T).length, a = c.f.length ? c.f.reduce((s, x) => s + x.r.sure, 0) / c.f.length : null;
      return `<tr><th scope="row">${esc(c.cls)}</th><td>${c.f.length} / ${c.n}</td><td><b>${a === null ? '—' : esc(dtShort(a))}</b></td><td class="g">${ok}</td><td>${c.f.length - ok}</td><td class="${c.lost ? 'x' : ''}">${c.lost}</td></tr>`; }).join('')}</tbody></table></div></details>` : '';
  const fch = (k2, l, n) => `<button type="button" class="ct-ch${f === k2 ? ' on' : ''}" data-dtf="${k2}" aria-pressed="${f === k2}">${esc(l)} <em>${n}</em></button>`;
  const filters = `<div class="dtm-fl" role="group">${fch('all', t('dtm_all'), rows.length)}${fch('below', t('dtm_f_below'), rows.filter(x => x.r.sure < x.T).length)}${fch('ok', t('dtm_f_ok'), rows.filter(x => x.r.sure >= x.T).length)}${fch('lost', t('dtm_k_lost'), lost)}</div>`;
  DT.rows = shown;
  const gs = DTM.gains(rows).slice(0, 6), gmax = gs.length ? gs[0].pts : 1;
  const gain = gs.length ? `<details class="card dtm-gain" ${dtGet('dtm-gain', '1') === '1' ? 'open' : ''}><summary><b>${icon('star', 16)} ${esc(t('dtm_gain_h'))}</b></summary>
      <p class="muted small">${esc(t('dtm_gain_d'))}</p><ol>${gs.map(g => `<li><span class="dtm-gn">${esc(colName(g.col))}</span>
        <span class="dtm-gb"><i style="width:${Math.max(3, Math.round(g.pts / gmax * 100))}%"></i></span><b>+${esc(dtShort(g.pts))}</b>
        <small>${esc(t('dtm_gain_n', { n: g.n, a: g.none, b: g.raise }))}</small></li>`).join('')}</ol></details>` : '';
  const row = (x, i) => {
    const r = x.r, top = r.tips[0], on = DT.open === x.s.id, gl = dtGoal(r, x.T), st = top ? dtStat(x.s, top.col) : '';
    return `<article class="dtm-row${on ? ' on' : ''}" data-dti="${i}">
      <button type="button" class="dtm-who" data-dto="${i}" aria-expanded="${on}"><b>${esc(x.s.name)}</b><small>${esc(x.s.cls)} · ${esc(blockName(x.s.plan.block1))} + ${esc(blockName(x.s.plan.block2))}</small></button>
      <div class="dtm-mid">${dtBar(r, false, x.T, x.fc)}${dtChips(r)}</div>
      <div class="dtm-tot"><b>${esc(dtShort(r.sure))}</b><small>${esc(t('dtm_sure'))}${r.est ? ' *' : ''}</small><small class="muted">${esc(t('dtm_open', { n: dtShort(r.test) }))}</small>${x.fc.extra > 0 ? `<small class="dtm-fcn" title="${esc(t('dtm_fc_note'))}">${esc(t('dtm_fc_row', { n: dtShort(x.fc.total) }))}</small>` : ''}</div>
      <div class="dtm-tip"><p class="dtm-goal ${gl.cls}">${gl.cls === 'ok' ? icon('check', 14) + ' ' : ''}${esc(gl.text)}</p>
        ${top ? `<small>${esc(t('dtm_next'))}</small>${esc(dtTip(top))}${st ? `<span class="dtm-st">${icon('calendar', 13)} ${esc(st)}</span>`
          : top.kind !== 'test' && canS(x.s) ? ` <button type="button" class="ct-freset dtm-reg" data-dtr="${i}">${icon('calendar', 13)} ${esc(t('op_register'))}</button>` : ''}`
          : `<span class="dtm-ok">${icon('check', 15)} ${esc(t('dtm_alldone'))}</span>`}</div>
      ${on ? dtDetail(x, adm, x.T) : ''}</article>`;
  };
  box.innerHTML = kpis + gain + clsCard + (rows.length ? filters + (shown.length ? `<div class="dtm-list">${shown.map(row).join('')}</div>` : `<div class="card">${emptyState('search', t('dtm_none_f'))}</div>`) : `<div class="card">${emptyState('chart', t('dtm_none'))}</div>`) +
    (none.length ? `<section class="dtm-nof"><h3>${esc(t('dtm_nofield_h'))} <em>${none.length}</em></h3><p class="muted small">${esc(t('dtm_nofield_d'))}</p>
      <div>${none.map((s, i) => `<button type="button" class="dtm-nb" data-dtn="${i}">${esc(s.name)} <small>${esc(s.cls)}</small></button>`).join('')}</div></section>` : '');
}
function dtDetail(x, adm, T) {
  const r = x.r, gl = dtGoal(r, T);
  const line = (p) => {
    const { what, name } = dtPlace(p), c = p.cert;
    const used = c ? `${esc(CERT.label(c))}${c.result && CERT.kind(c) === 'nat' ? ' · ' + esc(c.result) : ''}${c.valid_to ? ` <small class="muted">· ${esc(t('ct_valid', { d: fmtD(c.valid_to) }))}</small>` : ''}`
      : `<span class="muted">${esc(p.nocert ? t('dtm_noexam') : t('dtm_nocert'))}</span>`;
    const notes = [p.sh && p.sh.est ? `<em class="w">* ${esc(t('dtm_est'))}</em>` : '', p.lost ? `<em class="x">${esc(t('dtm_lost', { d: fmtD(p.lost.cert.valid_to) }))} · ${esc(CERT.label(p.lost.cert))}</em>` : '',
      p.unknown ? `<em class="w">${esc(t('dtm_unknown', { n: p.unknown }))}</em>` : ''].filter(Boolean).join('');
    return `<tr><th scope="row"><small>${esc(what)}</small>${esc(name)}</th><td>${used}${notes}</td><td class="dtm-pts ${dtState(p)}"><b>${esc(dtN(p.pts))}</b> / ${p.max}</td></tr>`;
  };
  const alt = DTM.alternatives(x.s, D.pairs || [], adm).slice(0, 3);
  return `<div class="dtm-det">
    <table class="dtm-tbl"><tbody>${r.places.map(line).join('')}</tbody>
      <tfoot><tr><th scope="row">${esc(t('dtm_sure'))}</th><td>${r.tips.length > 1 ? `<small class="muted">${r.tips.slice(1, 4).map(dtTip).map(esc).join(' · ')}</small>` : ''}</td><td class="dtm-pts"><b>${esc(dtN(r.sure))}</b> / 189</td></tr></tfoot></table>
    ${!gl.g.reached && gl.g.answers.length ? `<p class="dtm-few"><b>${esc(t('dtm_fewest'))} (${T}):</b> ${esc(dtAns(gl.g))} = ${gl.g.n}</p>` : ''}
    ${x.fc.lines.length ? `<p class="dtm-few dtm-fcl"><b>${esc(t('dtm_fc'))}: ~${esc(dtShort(x.fc.total))}</b> · ${x.fc.lines.map(l => esc(t('dtm_fc_line', { s: l.block ? blockName(l.block) : colName(l.col), p: Math.round(l.pct), n: dtShort(l.to) }))).join(' · ')}<br><small class="muted">${esc(t('dtm_fc_note'))}</small></p>` : ''}
    ${dtWiBox(x)}
    ${alt.length ? `<div class="dtm-alt"><small>${esc(t('dtm_alt'))}</small>${alt.map(a => `<span class="${a.sure > r.sure ? 'up' : ''}">${esc(blockName(a.a))} + ${esc(blockName(a.b))} <b>${esc(dtShort(a.sure))}</b>${a.sure > r.sure ? ` <em>+${esc(dtShort(a.sure - r.sure))}</em>` : ''}</span>`).join('')}</div>` : ''}
    <div class="dtm-acts"><button type="button" class="btn ghost sm" data-dts="${x.s.id}">${icon('user', 15)} ${esc(t('dtm_open_st'))}</button>
      <button type="button" class="btn ghost sm" data-dtc="${x.s.id}">${icon('paste', 15)} ${esc(t('dtm_copy'))}</button>
      ${typeof univFor === 'function' ? `<button type="button" class="btn sm" data-dtu="${x.s.id}">${icon('grad', 15)} ${esc(t('otm_go'))}</button>` : ''}</div></div>`;
}
// "What if": try another field and one more certificate; nothing is saved
function dtWiBox(x) {
  const p = x.s.plan, cur = p.block1 + '|' + p.block2;
  const pairs = [[p.block1, p.block2]].concat((D.pairs || []).filter(q => q[0] + '|' + q[1] !== cur));
  const cols = CERT.COLS.filter(k => !CERT.EXTRA[k]);
  return `<div class="dtm-wi" data-wis="${esc(x.s.id)}"><b>${icon('edit', 15)} ${esc(t('dtm_wi'))}</b>
    <label>${esc(t('ct_field'))} <select id="dtWiF">${pairs.map(q => `<option value="${q[0]}|${q[1]}">${esc(blockName(q[0]))} + ${esc(blockName(q[1]))}</option>`).join('')}</select></label>
    <label>${esc(t('dtm_wi_cert'))} <select id="dtWiC"><option value="">${esc(t('dtm_wi_none'))}</option>${cols.map(k => `<option value="${k}">${esc(colName(k))}</option>`).join('')}</select></label>
    <label><input id="dtWiV" type="text" inputmode="decimal" placeholder="${esc(t('dtm_wi_val'))}" aria-label="${esc(t('dtm_wi_val'))}" autocomplete="off"></label>
    <output id="dtWiR" aria-live="polite"><small class="muted">${esc(t('dtm_wi_note'))}</small></output></div>`;
}
function dtWhatIf() {
  const box = document.querySelector('.dtm-wi'); if (!box) return;
  const s = DT.S.find(x => x.id === box.dataset.wis); if (!s) return;
  const [b1, b2] = $('dtWiF').value.split('|'), col = $('dtWiC').value, txt = $('dtWiV').value;
  const plan = { block1: b1, block2: b2, native: s.plan.native || 'kaa' };
  const extra = col && txt ? DTM.parseWhat(col, txt) : null;
  const base = DTM.calc(s, dtAdm()), r = DTM.whatIf(s, dtAdm(), plan, extra), T = dtTo(plan), d = Math.round((r.sure - base.sure) * 100) / 100, gl = dtGoal(r, T);
  $('dtWiR').innerHTML = (col && txt && !extra ? `<small class="x">${esc(t('dtm_wi_bad'))}</small>` : '') +
    `<span>${esc(t('dtm_wi_res'))}: <b>${esc(dtN(r.sure))}</b> / 189 <em class="${d > 0 ? 'up' : d < 0 ? 'dn' : ''}">${d > 0 ? '+' : ''}${esc(dtN(d))}</em></span>${dtBar(r, true, T)}
    <small class="dtm-goal ${gl.cls}">${esc(gl.text)}</small>`;
}
// plain text for a parent chat (Telegram): no table, short lines
function dtText(x) {
  const r = x.r, gl = dtGoal(r, x.T), adm = dtAdm();
  return [x.s.name + ' (' + x.s.cls + ') · ' + blockName(x.s.plan.block1) + ' + ' + blockName(x.s.plan.block2),
    t('dtm_print_h', { d: fmtD(adm) }) + ': ' + dtN(r.sure) + ' / 189', '']
    .concat(r.places.map(p => { const { what, name } = dtPlace(p); return '• ' + what + ', ' + name + ': ' + dtN(p.pts) + '/' + p.max + (p.cert ? ' (' + CERT.label(p.cert) + ')' : ''); }), [''],
      [t('dtm_target') + ' ' + x.T + ': ' + gl.text], r.tips[0] ? [t('dtm_next') + ': ' + dtTip(r.tips[0])] : [],
      x.fc.extra > 0 ? [t('dtm_fc') + ': ~' + dtShort(x.fc.total)] : [], ['', 'Kegeyli rayonı qánigelestirilgen mektebi']).join('\n');
}
async function dtCopy(x) {
  const txt = dtText(x);
  try { await navigator.clipboard.writeText(txt); toast(t('dtm_copied')); }
  catch { miniDialog(t('dtm_copy'), `<textarea readonly rows="12" style="width:100%">${esc(txt)}</textarea>`, () => {}, x.s.name); }
}
function onDtClick(e) {
  const b = e.target.closest('button'); if (!b) return;
  if (b.closest('.dtm-gain')) return;
  if (b.dataset.dtf) { DT.f = b.dataset.dtf; DT.open = null; return dtDraw(); }
  if (b.dataset.dtr !== undefined) {
    const x = DT.rows[+b.dataset.dtr], k = x && x.r.tips[0] && x.r.tips[0].col; if (!k) return;
    CAN = canS(x.s);
    return miniDialog(t('ct_st_registered') + ' · ' + colName(k), `<div><label for="mexam">${esc(t('ct_exam'))}</label><input type="date" id="mexam" min="${localDay()}"></div>
      <p class="muted small">${esc(t('op_reg_note'))}</p>`, async () => { await saveStatus([x.s], k, 'registered', $('mexam').value); setTimeout(() => dtmView(true), 200); }, x.s.name + ' · ' + x.s.cls);
  }
  if (b.dataset.dtg) {
    document.querySelectorAll('[data-dtg]').forEach(x => { const on = x === b; x.classList.toggle('on', on); x.setAttribute('aria-pressed', String(on)); });
    dtSet('dtm-g', b.dataset.dtg); DT.open = null; return dtDraw();
  }
  if (b.dataset.dto !== undefined) { const x = DT.rows[+b.dataset.dto]; DT.open = DT.open === x.s.id ? null : x.s.id; dtDraw();
    const el = document.querySelector(`[data-dto="${b.dataset.dto}"]`); if (el) el.focus(); return; }
  if (b.dataset.dtu) return univFor(b.dataset.dtu);
  if (b.dataset.dtc) { const x = DT.rows.find(y => y.s.id === b.dataset.dtc); if (x) dtCopy(x); return; }
  if (b.dataset.dts) { const s = DT.S.find(x => x.id === b.dataset.dts); if (s) openPanel(s); return; }
  if (b.dataset.dtn !== undefined) { const s = DT.none[+b.dataset.dtn]; if (s) openPanel(s); }
}
function dtXls() {
  const { rows, adm } = dtList();
  if (!rows.length) return toast(t('dtm_none'), 'err');
  const head = ['№', t('ct_student'), t('ct_class'), t('dtm_p_b1'), t('dtm_p_b2'), t('dtm_p_b1') + ' (93)', t('dtm_p_b2') + ' (63)', t('ct_native') + ' (11)', colName('ma') + ' (11)', colName('tar') + ' (11)',
    t('dtm_sure'), t('dtm_open', { n: '' }).trim(), t('dtm_fc'), t('dtm_target'), t('dtm_fewest'), t('dtm_next')].map(v => ({ v, s: 1 }));
  const fill = (p) => (p.full ? 3 : p.pts > 0 ? 5 : 8);   // green / yellow / grey, as in the tracker's Excel
  const out = [[{ v: t('dtm_title') + ' · ' + t('dtm_adm') + ' ' + fmtD(adm), s: 2 }], [], head];
  rows.forEach((x, i) => out.push([{ n: i + 1 }, { v: x.s.name }, { v: x.s.cls }, { v: blockName(x.s.plan.block1) }, { v: blockName(x.s.plan.block2) }]
    .concat(x.r.places.map(p => ({ n: p.pts, s: fill(p) })), [{ n: x.r.sure, s: 19 }, { n: x.r.test }, { n: x.fc.extra > 0 ? x.fc.total : '' }].concat((() => { const gl = dtGoal(x.r, x.T);
      return [{ v: x.T + ': ' + gl.text, s: gl.cls === 'ok' ? 3 : gl.cls === 'x' ? 6 : 0 }, { v: gl.g.reached ? '' : dtAns(gl.g) }]; })(), [{ v: x.r.tips[0] ? dtTip(x.r.tips[0]) : t('dtm_alldone') }]))));
  out.push([], [{ v: [t('dtm_r1'), t('dtm_r2'), t('dtm_r3')].join(' ') }]);
  const blob = CT_XLSX.book([{ name: 'DTM', rows: out, widths: [5, 28, 7, 16, 16, 10, 10, 10, 10, 10, 12, 10, 12, 34, 34, 42], freeze: [2, 3], filterRow: 3, fEnd: out.length - 2 }]);
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob); a.download = 'DTM ballari ' + localDay() + '.xlsx';
  document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 4000);
  toast(t('ct_xls_done', { n: rows.length }));
}
// for the student panel (certs-panel.js): a short summary with the same bar
function dtmPanel(s) {
  if (typeof DTM === 'undefined') return '';
  const r = DTM.calc(s, dtAdm()); if (!r) return '';
  const T = dtTo(s.plan), gl = dtGoal(r, T);
  return `<section class="dtm-pn"><h3>${icon('chart', 16)} ${esc(t('dtm_tab'))} <em class="sp-n">${esc(dtShort(r.sure))} / 189</em></h3>${dtBar(r, true, T)}${dtChips(r)}
    <p class="small dtm-goal ${gl.cls}">${esc(gl.text)}</p>
    <p class="small">${r.tips[0] ? `<b>${esc(t('dtm_next'))}:</b> ${esc(dtTip(r.tips[0]))}` : `<span class="dtm-ok">${icon('check', 15)} ${esc(t('dtm_alldone'))}</span>`}</p>
    <button type="button" class="ct-freset" data-sp="dtm">${esc(t('dtm_panel_go'))}</button></section>`;
}
// for the parent sheet (certs-panel.js printSheet): the five places, the total and what to do next
function dtmPrint(s) {
  if (typeof DTM === 'undefined') return '';
  const r = DTM.calc(s, dtAdm()); if (!r) return '';
  const T = dtTo(s.plan), gl = dtGoal(r, T);
  return `<h2>${esc(t('dtm_print_h', { d: fmtD(dtAdm()) }))}</h2><table><thead><tr><th>${esc(t('ct_subject'))}</th><th>${esc(t('ct_h_cert'))}</th><th>${esc(t('dtm_sure'))}</th></tr></thead><tbody>
    ${r.places.map(p => { const { what, name } = dtPlace(p); return `<tr data-st="${p.full ? 'g' : p.pts > 0 ? 'y' : 'r'}"><td>${esc(what)}: ${esc(name)}</td><td>${p.cert ? esc(CERT.label(p.cert)) : '—'}</td><td>${esc(dtN(p.pts))} / ${p.max}</td></tr>`; }).join('')}
    <tr><td><b>${esc(t('dtm_sure'))}</b></td><td></td><td><b>${esc(dtN(r.sure))} / 189</b></td></tr></tbody></table>
    <p>${esc(t('dtm_target'))} ${T}: ${esc(gl.text)}${r.tips[0] ? '. ' + esc(t('dtm_next')) + ': ' + esc(dtTip(r.tips[0])) : ''}</p>`;
}
// A4 report for the director (landscape): summary, by class, every student. Same look as the parent sheet.
function dtPrintReport() {
  const { rows, adm } = dtList();
  if (!rows.length) return toast(t('dtm_none'), 'err');
  let el = $('psheet');
  if (!el) { el = document.createElement('div'); el.id = 'psheet'; el.className = 'psheet'; document.body.appendChild(el); }
  const g = (document.querySelector('[data-dtg].on') || {}).dataset?.dtg || 'all', T = dtT();
  const gl = g === 'all' ? t('dtm_all') : t('dtm_grade', { n: g });
  const ok = rows.filter(x => x.r.sure >= x.T).length, avg = rows.reduce((a, x) => a + x.r.sure, 0) / rows.length, lost = rows.filter(x => x.r.lost.length).length;
  const byC = {}; rows.forEach(x => { (byC[x.s.cls] = byC[x.s.cls] || []).push(x); });
  const cls = Object.keys(byC).sort((a, b) => a.localeCompare(b, undefined, { numeric: true }));
  const P = ['b1', 'b2', 'ona', 'ma', 'tar'];
  el.className = 'psheet ps-wide';
  el.innerHTML = `<header><b>Kegeyli rayonı qánigelestirilgen mektebi</b><h1>${esc(t('dtm_rep_title'))}</h1>
      <p>${esc(t('dtm_rep_sub', { g: gl, d: fmtD(adm), t: T }))} · ${esc(fmtD(localDay()))}</p></header>
    <p>${esc(t('dtm_k_field'))}: <b>${rows.length}</b> · ${esc(t('dtm_k_avg'))}: <b>${esc(dtShort(avg))}</b> · ${esc(t('dtm_f_ok'))}: <b>${ok}</b> · ${esc(t('dtm_f_below'))}: <b>${rows.length - ok}</b> · ${esc(t('dtm_k_full'))}: <b>${rows.filter(x => x.r.sure >= 188.995).length}</b> · ${esc(t('dtm_k_lost'))}: <b>${lost}</b></p>
    ${cls.length > 1 ? `<h2>${esc(t('dtm_cls_h'))}</h2><table><thead><tr><th>${esc(t('ct_class'))}</th><th>${esc(t('dtm_k_field'))}</th><th>${esc(t('dtm_k_avg'))}</th><th>${esc(t('dtm_f_ok'))}</th><th>${esc(t('dtm_f_below'))}</th></tr></thead><tbody>
      ${cls.map(c => { const l = byC[c], o = l.filter(x => x.r.sure >= x.T).length; return `<tr><td>${esc(c)}</td><td>${l.length}</td><td>${esc(dtShort(l.reduce((a, x) => a + x.r.sure, 0) / l.length))}</td><td>${o}</td><td>${l.length - o}</td></tr>`; }).join('')}</tbody></table>` : ''}
    <h2>${esc(t('dtm_rep_list'))} (${rows.length})</h2>
    <table class="ps-small"><thead><tr><th>№</th><th>${esc(t('ct_student'))}</th><th>${esc(t('ct_class'))}</th><th>${esc(t('ct_field'))}</th>
      <th>${esc(t('dtm_p_b1'))}<br>93</th><th>${esc(t('dtm_p_b2'))}<br>63</th><th>${esc(t('ct_native'))}<br>11</th><th>${esc(colName('ma'))}<br>11</th><th>${esc(colName('tar'))}<br>11</th>
      <th>${esc(t('dtm_sure').replace(/^./, c => c.toUpperCase()))}</th><th>${esc(t('dtm_target'))}</th><th>${esc(t('dtm_next'))}</th></tr></thead><tbody>
      ${rows.map((x, i) => { const go = dtGoal(x.r, x.T), pl = {}; x.r.places.forEach(p => { pl[p.id] = p; });
        return `<tr><td>${i + 1}</td><td>${esc(x.s.name)}</td><td>${esc(x.s.cls)}</td><td>${esc(blockName(x.s.plan.block1))} + ${esc(blockName(x.s.plan.block2))}</td>
          ${P.map(k => `<td class="n${pl[k].full ? ' b' : ''}">${esc(dtShort(pl[k].pts))}</td>`).join('')}<td class="n b">${esc(dtShort(x.r.sure))}</td>
          <td>${x.T}: ${esc(go.g.reached ? '✓' : '−' + dtShort(go.g.need))}</td><td>${esc(x.r.tips[0] ? dtTip(x.r.tips[0]) : t('dtm_alldone'))}</td></tr>`; }).join('')}</tbody></table>
    <p class="ps-note">${esc(t('dtm_r1'))} ${esc(t('dtm_r2'))} ${esc(t('dtm_r3'))}</p>
    <footer><span>${esc(t('dtm_rep_sign'))} ____________________</span><span>${esc(t('dtm_rep_dir'))} ____________________</span></footer>`;
  document.body.classList.add('ps-printing');
  setTimeout(() => window.print(), 30);
}
addEventListener('afterprint', () => { const el = $('psheet'); if (el) el.className = 'psheet'; });
