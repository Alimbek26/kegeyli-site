/* ===== Certificate tracker · Opportunities (certs.html, tab "Opportunities") =====
   Grades 9–11, the whole school.
   · Ready to register: a student in a preparation group whose last two mock tests average at least the pass mark
     (set on the page, 70% to start). Almost ready: the last mock is within 10% of it.
   · Retake: a valid certificate below the top level, with the points still needed for the next level. The level
     boundaries are learned from the school's own certificates (the lowest score seen for each level), and shown,
     so they can be checked against the official rules.
   No new tables: mock tests are sql/33; everything else is what the tracker already reads. */

const OP = { S: null, mocks: [], scores: [], groups: [], mem: [], err: null };
const NAT_LV = ['C', 'C+', 'B', 'B+', 'A', 'A+'], LANG_LV = ['A2', 'B1', 'B2', 'C1', 'C2'];
const opTh = () => { const v = +(localStorage.getItem('op-th') || 70); return v >= 30 && v <= 100 ? v : 70; };
const isLang = (c) => /chet tili/i.test(c.type || '');
const famOf = (c) => (CERT.kind(c) !== 'nat' ? null : isLang(c) ? 'lang' : 'nat');

async function opLoad() {
  const ids = CLS.filter(c => c.grade >= 9).map(c => c.id);
  const r = await loadScope(ids, true);
  if (r.error) { OP.err = r.error; return; }
  OP.S = r.S; OP.groups = (r.GRP || []).filter(g => g.active); OP.mem = r.GMEM || []; OP.err = null; OP.stale = false;
  const [m, sc] = await Promise.all([
    sb.from('cert_mocks').select('id, group_id, title, taken_on, max_score').order('taken_on'),
    fetchAll(() => sb.from('cert_mock_scores').select('mock_id, student_id, score').order('mock_id'))
  ]);
  OP.mocksMissing = !!(m.error || sc.error);
  OP.mocks = m.data || []; OP.scores = sc.data || [];
}
// lowest score seen for each level = where that level starts (per family: national subject / foreign language)
function opBounds() {
  const b = { nat: {}, lang: {} }, n = { nat: 0, lang: 0 };
  OP.S.forEach(s => s.all.forEach(c => {
    const f = famOf(c), v = parseFloat(c.result); if (!f || !c.level || isNaN(v)) return;
    const L = String(c.level).toUpperCase(); n[f]++;
    if (b[f][L] === undefined || v < b[f][L]) b[f][L] = v;
  }));
  return { b, n };
}
function opReady() {
  const T = opTh(), byId = {}, ready = [], almost = [];
  OP.S.forEach(s => { byId[s.id] = s; });
  const sc = {}; OP.scores.forEach(r => { sc[r.mock_id + '|' + r.student_id] = +r.score; });
  OP.groups.forEach(g => {
    const ms = OP.mocks.filter(m => m.group_id === g.id).sort((a, b) => String(a.taken_on).localeCompare(String(b.taken_on)));
    if (!ms.length) return;
    OP.mem.filter(m => m.group_id === g.id).forEach(m => {
      const s = byId[m.student_id]; if (!s) return;
      const k = g.subject, tr = s.tracks[k] || {};
      if (s.st[k] === 'g' || tr.status === 'registered') return;   // already has it, or already registered
      const pc = ms.map(x => (sc[x.id + '|' + s.id] === undefined ? null : Math.round(sc[x.id + '|' + s.id] / x.max_score * 100)));
      const got = pc.filter(x => x !== null); if (!got.length) return;
      const last = got[got.length - 1], avg2 = Math.round(got.slice(-2).reduce((a, b) => a + b, 0) / Math.min(2, got.length));
      const row = { s, k, g, pc, last, avg2, n: got.length };
      if (got.length >= 2 && avg2 >= T) ready.push(row); else if (last >= T - 10) almost.push(row);
    });
  });
  const by = (a, b) => b.avg2 - a.avg2 || a.s.name.localeCompare(b.s.name);
  return { ready: ready.sort(by), almost: almost.sort(by) };
}
function opRetake(bounds) {
  const out = [], now = CERT.today();
  OP.S.forEach(s => s.all.forEach(c => {
    const f = famOf(c); if (!f || !CERT.valid(c, now) || !c.level) return;
    const order = f === 'nat' ? NAT_LV : LANG_LV, L = String(c.level).toUpperCase(), i = order.indexOf(L);
    if (i < 0 || i >= order.length - 1) return;
    // a better valid certificate of the same kind in the same subject makes this one irrelevant
    if (s.all.some(o => o !== c && famOf(o) === f && o.col === c.col && CERT.valid(o, now) && order.indexOf(String(o.level).toUpperCase()) > i)) return;
    // the very next level; its points only when the school has a certificate at that level to learn from
    const next = order[i + 1], v = parseFloat(c.result);
    const gap = bounds.b[f][next] !== undefined && !isNaN(v) ? Math.max(0, Math.round((bounds.b[f][next] - v) * 10) / 10) : null;
    out.push({ s, c, k: c.col, L, next, gap, need: !!(s.req && s.req[c.col]), reg: (s.tracks[c.col] || {}).status === 'registered' });
  }));
  return out.sort((a, b) => (a.gap === null) - (b.gap === null) || (a.gap ?? 0) - (b.gap ?? 0) || b.need - a.need || a.s.name.localeCompare(b.s.name));
}

let _opInit = false;
async function oppsView(again) {
  if (!_opInit) {
    _opInit = true;
    $('viewO').innerHTML = `<div class="card op-head"><div><h2>${icon('star', 20)} ${esc(t('op_title'))}</h2><p class="muted">${esc(t('op_lead'))}</p></div>
      <label class="op-th">${esc(t('op_th'))} <input type="number" id="opTh" min="30" max="100" step="5" value="${opTh()}"> %</label></div>
      <div id="opBody"><div class="skel" style="height:240px"></div></div>`;
    $('opTh').onchange = () => { const v = Math.min(100, Math.max(30, +$('opTh').value || 70)); try { localStorage.setItem('op-th', v); } catch {} $('opTh').value = v; opDraw(); };
    $('viewO').addEventListener('click', onOppClick);
  }
  if (!OP.S || OP.stale || again) { await opLoad(); }
  opDraw();
}
function opDraw() {
  const box = $('opBody');
  if (OP.err) { box.innerHTML = emptyState('shield', OP.err); return; }
  const { ready, almost } = opReady(), bounds = opBounds(), rt = opRetake(bounds), T = opTh();
  const pill = (k) => `<span class="op-subj">${esc(colName(k))}</span>`;
  const readyRow = (x, i, list) => `<tr><td class="ct-nm"><b>${esc(x.s.name)}</b><small>${esc(x.s.cls)}</small></td><td>${pill(x.k)}${x.s.req && x.s.req[x.k] ? ' <span class="op-req" title="' + esc(t('op_req')) + '">★</span>' : ''}</td>
      <td><small class="muted">${esc(x.g.title)}</small></td><td>${typeof spark === 'function' ? spark(x.pc) : ''}</td>
      <td class="op-n"><b>${x.avg2}%</b><small>${esc(t('op_n_mocks', { n: x.n, l: x.last }))}</small></td>
      <td>${canS(x.s) ? `<button type="button" class="btn sm" data-reg="${list}:${i}">${icon('calendar', 15)} ${esc(t('op_register'))}</button>` : ''}</td></tr>`;
  const tbl = (id, rows, list, none) => `<div class="card ct-tw op-tw" id="${id}">${rows.length ? `<table class="ct-t op-t"><tbody>${rows.map((x, i) => readyRow(x, i, list)).join('')}</tbody></table>` : `<p class="muted small op-none">${esc(none)}</p>`}</div>`;
  const lv = (f) => { const o = f === 'nat' ? NAT_LV : LANG_LV; return o.filter(L => bounds.b[f][L] !== undefined).map(L => `${L} ≥ ${bounds.b[f][L]}`).join(' · '); };
  OP.rt = rt; OP.ready = ready; OP.almost = almost;
  box.innerHTML = `
    <section class="op-sec"><h3><span class="op-dot g"></span>${esc(t('op_ready'))} <em>${ready.length}</em></h3><p class="muted small">${esc(t('op_ready_d', { t: T }))}</p>
      ${OP.mocksMissing ? `<p class="ct-ro">${icon('lock', 16)} ${esc(t('ga_not_ready'))}</p>` : tbl('opReady', ready, 'r', t('op_none_ready'))}</section>
    <section class="op-sec"><h3><span class="op-dot y"></span>${esc(t('op_almost'))} <em>${almost.length}</em></h3><p class="muted small">${esc(t('op_almost_d', { t: T - 10 }))}</p>
      ${OP.mocksMissing ? '' : tbl('opAlmost', almost, 'a', t('op_none_almost'))}</section>
    <section class="op-sec"><h3><span class="op-dot b"></span>${esc(t('op_retake'))} <em>${rt.length}</em></h3><p class="muted small">${esc(t('op_retake_d'))}</p>
      <div class="card ct-tw op-tw" id="opRetake">${rt.length ? `<table class="ct-t op-t"><thead><tr><th class="ct-nm">${esc(t('ct_student'))}</th><th>${esc(t('ct_subject'))}</th><th>${esc(t('op_level'))}</th><th>${esc(t('sp_cert_result'))}</th><th>${esc(t('op_gap'))}</th><th>${esc(t('sc_valid_to'))}</th><th></th></tr></thead><tbody>
        ${rt.map((x, i) => `<tr><td class="ct-nm"><b>${esc(x.s.name)}</b><small>${esc(x.s.cls)}</small></td><td>${pill(x.k)}${x.need ? ' <span class="op-req" title="' + esc(t('op_req')) + '">★</span>' : ''}</td>
          <td><b>${esc(x.L)}</b> → ${esc(x.next)}</td><td>${esc(x.c.result || '—')}</td>
          <td>${x.gap === null ? `<span class="muted" title="${esc(t('op_gap_unknown'))}">?</span>` : `<span class="op-gap ${x.gap <= 3 ? 'hi' : x.gap <= 6 ? 'mid' : 'lo'}">${x.gap}</span>`}</td>
          <td><small>${esc(fmtD(x.c.valid_to))}</small></td>
          <td>${x.reg ? `<span class="op-done">${icon('check', 14)} ${esc(t('ct_st_registered'))}</span>` : canS(x.s) ? `<button type="button" class="btn ghost sm" data-reg="t:${i}">${icon('calendar', 15)} ${esc(t('op_register'))}</button>` : ''}</td></tr>`).join('')}</tbody></table>`
        : `<p class="muted small op-none">${esc(t('op_none_retake'))}</p>`}</div>
      <p class="muted small" id="opLv">${icon('chart', 14)} ${esc(t('op_bounds', { n: bounds.n.nat + bounds.n.lang }))} ${esc(t('op_nat'))}: ${esc(lv('nat') || '—')}${lv('lang') ? ' · ' + esc(t('op_lang')) + ': ' + esc(lv('lang')) : ''}. ${esc(t('op_bounds_check'))}</p></section>`;
}
function onOppClick(e) {
  const b = e.target.closest('[data-reg]'); if (!b) return;
  const [l, i] = b.dataset.reg.split(':'), x = (l === 'r' ? OP.ready : l === 'a' ? OP.almost : OP.rt)[+i]; if (!x) return;
  CAN = canS(x.s);
  miniDialog(t('ct_st_registered') + ' · ' + colName(x.k), `<div><label for="mexam">${esc(t('ct_exam'))}</label><input type="date" id="mexam" min="${localDay()}"></div>
    <p class="muted small">${esc(t('op_reg_note'))}</p>`,
    async () => { await saveStatus([x.s], x.k, 'registered', $('mexam').value); setTimeout(() => oppsView(true), 200); }, x.s.name + ' · ' + x.s.cls);
}
