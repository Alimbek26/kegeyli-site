// Student page (student.html), tab "DTM points": how many of the 189 DTM admission points the student's
// certificates already guarantee, what is left for the test, and the step that adds the most.
// Shown for grades 9–11 (students in their own record, staff in any record). Labels sdm_* in students-i18n.js,
// styles sdm- in records.css. Rules only in dtm-core.js (DTM), certificate kinds in cert-core.js (CERT).
// Reads: the student's field (cert_plans, set by the class teacher or admin), certificates, mock tests (sql/33).
// When no field is saved yet, the student can try one: kept only on this device, nothing is written to the database.
const SDM = (function () {
  let st = null, plan = null, saved = false, D = null, mock = {}, ready = null, forId = null;
  const L4i = () => ({ kaa: 0, en: 1, uz: 2, ru: 3 }[LANG] ?? 0);
  const colName = (k) => (D && D.cols[k] ? D.cols[k][L4i()] : k);
  const blockName = (k) => (D && D.blocks[k] ? D.blocks[k][L4i()] : k);
  const n2 = (n) => (Math.round(n * 10) / 10).toString();
  const lsGet = (k) => { try { return localStorage.getItem(k); } catch { return null; } };
  const lsSet = (k, v) => { try { v == null ? localStorage.removeItem(k) : localStorage.setItem(k, v); } catch {} };
  const triedKey = () => 'sdm-try-' + S.id;
  const targetKey = () => 'sdm-target-' + S.id;
  const target = () => { const v = +lsGet(targetKey()); return v >= 50 && v <= 189 ? v : 150; };

  function show(cls) { return !!cls && cls.grade >= 9 && S.status === 'studying' && typeof DTM !== 'undefined'; }

  async function load() {
    forId = S.id;
    const [p, d, ms] = await Promise.all([
      sb.from('cert_plans').select('block1, block2, native').eq('student_id', S.id).maybeSingle(),
      D ? Promise.resolve(D) : fetch('data/cert-teachers.json', { cache: 'no-cache' }).then(r => (r.ok ? r.json() : null)).catch(() => null),
      sb.from('cert_mock_scores').select('mock_id, score').eq('student_id', S.id)
    ]);
    D = d || { cols: {}, blocks: {}, pairs: [] };
    saved = !!(p.data && p.data.block1 && p.data.block2);
    plan = saved ? p.data : null;
    if (!saved) { try { const x = JSON.parse(lsGet(triedKey()) || 'null'); if (x && x.block1 && x.block2) plan = x; } catch {} }
    // certificates already loaded by student.js (CERTS), in the shape dtm-core.js reads
    const certs = {};
    CERTS.forEach(c => {
      const col = CERT.colOf(c.subject, c.cert_type); if (!col) return;
      const x = { col, subject: c.subject, scope: c.scope, type: c.cert_type, level: c.level, result: c.result, valid_to: c.valid_to };
      (certs[col] = certs[col] || []).push(x);
    });
    st = { plan, certs };
    // mock tests: average of the last two results in each subject, in % (as the certificate tracker does)
    mock = {};
    const rows = ms.data || [];
    if (rows.length) {
      const ids = [...new Set(rows.map(r => r.mock_id))];
      const { data: mk } = await sb.from('cert_mocks').select('id, group_id, taken_on, max_score').in('id', ids);
      const gids = [...new Set((mk || []).map(m => m.group_id))];
      const { data: gr } = gids.length ? await sb.from('cert_groups').select('id, subject').in('id', gids) : { data: [] };
      const subj = Object.fromEntries((gr || []).map(g => [g.id, g.subject]));
      const byMock = Object.fromEntries((mk || []).map(m => [m.id, m]));
      const seq = {};
      rows.forEach(r => { const m = byMock[r.mock_id]; if (!m || !m.max_score || !subj[m.group_id]) return;
        (seq[subj[m.group_id]] = seq[subj[m.group_id]] || []).push([String(m.taken_on), r.score / m.max_score * 100]); });
      Object.entries(seq).forEach(([col, l]) => { l.sort((a, b) => a[0].localeCompare(b[0])); const last = l.slice(-2);
        mock[col] = Math.round(last.reduce((a, x) => a + x[1], 0) / last.length * 10) / 10; });
    }
  }

  const placeName = (p) => p.block ? blockName(p.block) : p.id === 'ona' ? t('sdm_native') + ' · ' + colName(p.col) : colName(p.col);
  const placeWhat = (p) => p.id === 'b1' ? t('sdm_b1') : p.id === 'b2' ? t('sdm_b2') : t('sdm_m');
  const stateOf = (p) => (p.full ? 'full' : p.pts > 0 ? 'part' : 'test');
  function tip(x) {
    const s = x.block ? blockName(x.block) : colName(x.col), n = n2(x.gain);
    if (x.kind === 'test') return t('sdm_tip_test', { s });
    if (x.kind === 'renew') return t('sdm_tip_renew', { s, n });
    if (x.kind === 'b1') return t('sdm_tip_b1', { s, n });
    if (x.kind === 'raise') return t('sdm_tip_raise', { s, v: x.score, n });
    return t('sdm_tip_none', { s, n });
  }

  function fieldPicker(cur) {
    const pairs = (D.pairs || []).slice();
    const key = cur ? cur.block1 + '|' + cur.block2 : '';
    if (cur && !pairs.some(q => q[0] + '|' + q[1] === key)) pairs.unshift([cur.block1, cur.block2]);
    const nat = (cur && cur.native) || 'kaa';
    return `<div class="sdm-try">
      <label>${esc(t('sdm_field'))}<select id="sdmF"><option value="">${esc(t('sdm_choose'))}</option>${pairs.map(q => `<option value="${q[0]}|${q[1]}"${q[0] + '|' + q[1] === key ? ' selected' : ''}>${esc(blockName(q[0]))} + ${esc(blockName(q[1]))}</option>`).join('')}</select></label>
      <label>${esc(t('sdm_native'))}<select id="sdmN">${CERT.LANGS.map(l => `<option value="${l}"${l === nat ? ' selected' : ''}>${esc(colName(l))}</option>`).join('')}</select></label>
    </div>`;
  }

  function html() {
    const adm = DTM.admissionDate(localDay());
    const head = `<div class="card-h"><h2><span class="ic">${icon('flag', 18)}</span>${esc(t('sdm_title'))}</h2></div>`;
    if (!plan) {
      return `<div class="card sdm">${head}<p class="muted">${esc(t(own ? 'sdm_nofield_me' : 'sdm_nofield'))}</p>${fieldPicker(null)}
        <p class="small muted">${icon('lock', 13)} ${esc(t('sdm_try_note'))}</p></div>${rulesHtml()}`;
    }
    const r = DTM.calc(st, adm, plan);
    if (!r) return `<div class="card sdm">${head}${emptyState('flag', t('sdm_nofield'))}</div>`;
    const T = target(), g = DTM.toTarget(r, T);
    const fc = Object.keys(mock).length ? DTM.forecast(r, mock) : null;
    const pct = (v) => Math.round(v / 189 * 1000) / 10;
    const bar = `<div class="sdm-bar" role="img" aria-label="${esc(n2(r.sure) + ' / 189')}"><b class="sdm-tg" style="left:${pct(T)}%" title="${esc(t('sdm_target') + ': ' + T)}"></b>${r.places.map(p =>
      `<span class="sdm-seg" style="flex:${p.max}" title="${esc(placeWhat(p) + ' · ' + placeName(p) + ': ' + n2(p.pts) + ' / ' + p.max)}"><i class="${stateOf(p)}" style="width:${Math.round(p.pts / p.max * 1000) / 10}%"></i></span>`).join('')}</div>`;
    const goal = g.reached ? `<p class="sdm-goal ok">${icon('check', 16)} ${esc(t('sdm_reached', { t: T }))}</p>`
      : g.impossible ? `<p class="sdm-goal x">${esc(t('sdm_impossible', { t: T }))}</p>`
      : `<p class="sdm-goal">${esc(t('sdm_need', { n: n2(g.need), t: T }))}<br><small class="muted">${esc(t('sdm_fewest'))}: ${g.answers.map(a => `${esc(a.block ? blockName(a.block) : colName(a.col))} <b>${a.n}</b>/${a.of}`).join(' · ')}</small></p>`;
    const tips = r.tips.filter(x => x.kind !== 'test').slice(0, 3);
    const lostTxt = r.lost.map(p => t('sdm_lost', { s: placeName(p), d: fmtDate(p.lost.cert.valid_to + 'T00:00:00') }));
    return `<div class="card sdm">${head}
      ${saved ? `<p class="small muted">${esc(t('sdm_field_saved'))}: <b>${esc(blockName(plan.block1))} + ${esc(blockName(plan.block2))}</b> · ${esc(colName(plan.native || 'kaa'))}</p>`
        : `<p class="small sdm-trying">${icon('edit', 13)} ${esc(t('sdm_trying'))}</p>${fieldPicker(plan)}`}
      <div class="sdm-big"><b>${esc(n2(r.sure))}</b><span>/ 189</span><small>${esc(t('sdm_sure'))}</small></div>
      ${bar}
      <ul class="sdm-places">${r.places.map(p => `<li class="${stateOf(p)}${p.lost ? ' lost' : ''}"><span><small>${esc(placeWhat(p))}</small><b>${esc(placeName(p))}</b>
          <small class="muted">${p.cert ? esc((p.cert.level ? p.cert.level + ' ' : '') + (p.cert.result || '')) : p.nocert ? esc(t('sdm_noexam')) : esc(t('sdm_nocert'))}</small></span>
          <b class="sdm-pts">${esc(n2(p.pts))}<small>/${p.max}</small></b></li>`).join('')}</ul>
      ${lostTxt.length ? `<p class="sdm-warn">${icon('alert', 15)} ${lostTxt.map(esc).join('<br>')}</p>` : ''}
      ${r.est ? `<p class="small muted">* ${esc(t('sdm_est'))}</p>` : ''}
    </div>
    <div class="card sdm mt">
      <div class="card-h"><h2><span class="ic">${icon('star', 18)}</span>${esc(t('sdm_goal_h'))}</h2>
        <label class="sdm-tgl">${esc(t('sdm_target'))} <input type="number" id="sdmT" min="50" max="189" step="1" value="${T}"></label></div>
      ${goal}
      ${tips.length ? `<h3 class="sdm-h3">${esc(t('sdm_next'))}</h3><ol class="sdm-tips">${tips.map(x => `<li>${esc(tip(x))}</li>`).join('')}</ol>` : `<p class="sdm-goal ok">${esc(t('sdm_alldone'))}</p>`}
      ${fc && fc.extra > 0 ? `<p class="sdm-fc">${icon('chart', 15)} ${esc(t('sdm_fc', { n: n2(fc.total) }))}<br><small class="muted">${fc.lines.map(l => esc(t('sdm_fc_line', { s: l.block ? blockName(l.block) : colName(l.col), p: l.pct, a: n2(l.from), b: n2(l.to) }))).join(' · ')}</small></p>` : ''}
    </div>
    ${whatIfHtml()}
    ${rulesHtml()}`;
  }

  function whatIfHtml() {
    const cols = ['ma', 'en', 'fiz', 'kim', 'bio', 'tar', 'geo', 'kaa', 'uz', 'ru'];
    return `<details class="card sdm mt"><summary><b>${esc(t('sdm_wi'))}</b> <span class="muted small">${esc(t('sdm_wi_p'))}</span></summary>
      <div class="sdm-wi"><label>${esc(t('sdm_wi_subj'))}<select id="sdmWc">${cols.map(c => `<option value="${c}">${esc(colName(c))}</option>`).join('')}</select></label>
        <label>${esc(t('sdm_wi_val'))}<input id="sdmWv" placeholder="65, B2, 6.5" maxlength="6"></label></div>
      <p class="sdm-wires" id="sdmWr" aria-live="polite"></p></details>`;
  }
  function rulesHtml() {
    const R = DTM.RULES;
    return `<details class="card sdm mt"><summary>${esc(t('sdm_rules', { y: R.year }))}</summary>
      <ul class="small sdm-rules"><li>${esc(t('dtm_r1'))}</li><li>${esc(t('dtm_r2'))}</li><li>${esc(t('dtm_r3'))}</li><li>${esc(t('dtm_r4'))}</li></ul>
      <p class="small muted">${esc(t('sdm_rules_note'))}</p></details>`;
  }

  function bind(box) {
    const F = box.querySelector('#sdmF'), N = box.querySelector('#sdmN');
    const pick = () => {
      if (!F.value) { lsSet(triedKey(), null); plan = null; }
      else { const [a, b] = F.value.split('|'); plan = { block1: a, block2: b, native: N.value }; lsSet(triedKey(), JSON.stringify(plan)); }
      st.plan = plan; paint(box);
    };
    if (F) F.onchange = pick;
    if (N) N.onchange = () => { if (F && F.value) pick(); };
    const tg = box.querySelector('#sdmT');
    if (tg) tg.onchange = () => { const v = Math.round(+tg.value); if (v >= 50 && v <= 189) { lsSet(targetKey(), String(v)); paint(box); } };
    const wc = box.querySelector('#sdmWc'), wv = box.querySelector('#sdmWv'), wr = box.querySelector('#sdmWr');
    if (wc && wv && plan) {
      const run = () => {
        if (!wv.value.trim()) { wr.textContent = ''; return; }
        const x = DTM.parseWhat(wc.value, wv.value);
        if (!x) { wr.textContent = t('dtm_wi_bad'); wr.className = 'sdm-wires x'; return; }
        const adm = DTM.admissionDate(localDay()), now = DTM.calc(st, adm, plan), r = DTM.whatIf(st, adm, plan, x);
        const d = Math.round((r.sure - now.sure) * 100) / 100;
        wr.className = 'sdm-wires' + (d > 0 ? ' ok' : '');
        wr.textContent = d > 0 ? t('sdm_wi_res', { a: n2(now.sure), b: n2(r.sure), d: n2(d) }) : t('sdm_wi_same');
      };
      wc.onchange = run; wv.oninput = run;
    }
  }
  function paint(box) { box.innerHTML = html(); bind(box); hydrateIcons(box); }

  // the pane: a placeholder at once, filled when the data is in
  function pane() {
    setTimeout(async () => {
      const box = document.getElementById('sdmBox'); if (!box) return;
      try {
        if (forId !== S.id || !ready) ready = load();
        await ready;
        if (document.getElementById('sdmBox') === box) paint(box);
      } catch (e) { box.innerHTML = `<div class="card">${emptyState('alert', niceError(e))}</div>`; }
    });
    return `<div id="sdmBox"><div class="card skel" style="height:220px"></div></div>`;
  }
  // after saving or reloading the student, read again
  function reset() { ready = null; forId = null; }
  // the same numbers for the tab "Keyingi qádem" (student-next.js)
  async function data() {
    if (forId !== S.id || !ready) ready = load();
    await ready;
    return { st, plan, saved, target: target(), colName, blockName, placeName };
  }
  return { show, pane, reset, data };
})();
