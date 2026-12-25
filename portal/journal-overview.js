// Journal page (journal.html), tab "Overview" — admins only (#overview). Loaded BEFORE journal.js (its first route may run
// before later scripts load); uses journal.js globals only when the tab is drawn
// (TERM, rpc, errBox, dShort, band). One database call: pj_overview(term) (sql/91) returns totals only.
// Three parts: class × subject averages (cells coloured like grades), journal filling per teacher for the last 8 weeks,
// and how each teacher's grades are spread over the four grade bands. Labels jo_* in journal-i18n.js, styles jo-* in journal.css.
const JOV = (function () {
  let SORT = 'fill';   // spread table: sort by 'avg' | 'name' ; fill table: worst first
  const pct = (a, b) => (b ? Math.round(a * 100 / b) : null);
  const clsKey = (c) => { const m = /^(\d+)-(.*)$/.exec(c || ''); return m ? [Number(m[1]), m[2]] : [99, c]; };
  const byCls = (a, b) => { const x = clsKey(a), y = clsKey(b); return x[0] - y[0] || String(x[1]).localeCompare(String(y[1])); };
  const fmt = (v) => (v === null || v === undefined ? '—' : Number(v).toFixed(1));

  function heat(d) {
    const cells = d.cells || [];
    if (!cells.length) return `<p class="muted">${esc(t('jo_none'))}</p>`;
    const classes = [...new Set(cells.map(c => c.cls))].sort(byCls);
    const subjN = {}; cells.forEach(c => { subjN[c.subject] = (subjN[c.subject] || 0) + c.n; });
    const subjects = Object.keys(subjN).sort((a, b) => subjN[b] - subjN[a]);
    const at = {}; cells.forEach(c => { at[c.cls + '|' + c.subject] = c; });
    const wavg = (list) => { const n = list.reduce((s, c) => s + c.n, 0); return n ? list.reduce((s, c) => s + c.avg * c.n, 0) / n : null; };
    const cell = (c) => c ? `<td class="jo-h ${band(c.avg)}" title="${esc(c.cls + ' · ' + c.subject + ': ' + fmt(c.avg) + ' · ' + t('jo_n', { n: c.n }))}">${fmt(c.avg)}</td>` : '<td class="jo-h"></td>';
    const rows = classes.map(cl => {
      const mine = cells.filter(c => c.cls === cl), a = wavg(mine);
      return `<tr><th class="jo-rh">${esc(cl)}</th>${subjects.map(s => cell(at[cl + '|' + s])).join('')}<td class="jo-h jo-tot ${band(a)}">${fmt(a)}</td></tr>`;
    }).join('');
    const foot = `<tr><th class="jo-rh">${esc(t('jo_avg'))}</th>${subjects.map(s => { const a = wavg(cells.filter(c => c.subject === s)); return `<td class="jo-h jo-tot ${band(a)}">${fmt(a)}</td>`; }).join('')}<td class="jo-h jo-tot ${band(wavg(cells))}">${fmt(wavg(cells))}</td></tr>`;
    return `<div class="jo-scroll"><table class="jo-tbl jo-heat"><thead><tr><th></th>${subjects.map(s => `<th class="jo-ch"><span>${esc(s)}</span></th>`).join('')}<th class="jo-ch"><span>${esc(t('jo_avg'))}</span></th></tr></thead>
      <tbody>${rows}</tbody><tfoot>${foot}</tfoot></table></div>`;
  }

  function fill(d) {
    const ws = d.weeks || [];
    if (!ws.length) return `<p class="muted">${esc(t('jo_none'))}</p>`;
    const weeks = [...new Set(ws.map(w => w.week))].sort();
    const by = {}; ws.forEach(w => { (by[w.slug] ||= { name: w.name, w: {} }).w[w.week] = w; });
    const score = (w) => w ? pct(w.topic + w.graded, w.lessons + w.gradable) : null;
    const last = weeks[weeks.length - 1];
    const lastFull = weeks.length > 1 ? weeks[weeks.length - 2] : last;   // the current week is not over yet
    const teachers = Object.keys(by).sort((a, b) => (score(by[a].w[lastFull]) ?? 101) - (score(by[b].w[lastFull]) ?? 101) || String(by[a].name).localeCompare(String(by[b].name)));
    const cell = (w) => {
      const p = score(w);
      if (p === null) return '<td class="jo-f"></td>';
      const tip = t('jo_fill_tip', { l: w.lessons, t: w.topic, g: w.graded, n: w.gradable });
      return `<td class="jo-f${p < 60 ? ' low' : ''}" style="--p:${p}" title="${esc(tip)}"><span>${p}%</span></td>`;
    };
    return `<div class="jo-scroll"><table class="jo-tbl jo-fill"><thead><tr><th></th>${weeks.map(w => `<th class="jo-wk${w === last ? ' cur' : ''}">${esc(dShort(w))}</th>`).join('')}</tr></thead>
      <tbody>${teachers.map(s => `<tr><th class="jo-rh">${esc(nameCase(by[s].name || s))}</th>${weeks.map(w => cell(by[s].w[w])).join('')}</tr>`).join('')}</tbody></table></div>`;
  }

  function spread(d) {
    const sp = (d.spread || []).filter(x => x.n >= 20);
    if (!sp.length) return `<p class="muted">${esc(t('jo_none'))}</p>`;
    sp.sort((a, b) => SORT === 'name' ? String(a.name).localeCompare(String(b.name)) : b.avg - a.avg);
    const lab = ['jo_b1', 'jo_b2', 'jo_b3', 'jo_b4'], cls = ['g2', 'g3', 'g4', 'g5'];
    const legend = `<div class="jo-leg">${lab.map((l, i) => `<span><i class="jo-sw ${cls[i]}"></i>${esc(t(l))}</span>`).join('')}</div>`;
    const row = (x) => {
      const top = x.b[3] / x.n, low = x.b[0] / x.n;
      const flag = top >= 0.9 ? `<span class="badge">${esc(t('jo_flag_top'))}</span>` : low >= 0.35 ? `<span class="badge rejected">${esc(t('jo_flag_low'))}</span>` : '';
      return `<div class="jo-sr"><span class="jo-sn">${esc(nameCase(x.name || x.slug))} ${flag}</span>
        <span class="jo-bar" role="img" aria-label="${esc(lab.map((l, i) => t(l) + ' ' + pct(x.b[i], x.n) + '%').join(', '))}">${x.b.map((v, i) => v ? `<i class="${cls[i]}" style="flex:${v}" title="${esc(t(lab[i]) + ': ' + v + ' (' + pct(v, x.n) + '%)')}"></i>` : '').join('')}</span>
        <span class="jo-sv"><b>${fmt(x.avg)}</b> <small class="muted">${esc(t('jo_n', { n: x.n }))}</small></span></div>`;
    };
    return `${legend}<div class="jo-sort"><button type="button" class="btn ghost sm${SORT !== 'name' ? ' on' : ''}" data-jo-sort="avg">${esc(t('jo_sort_avg'))}</button><button type="button" class="btn ghost sm${SORT === 'name' ? ' on' : ''}" data-jo-sort="name">${esc(t('jo_sort_name'))}</button></div>
      <div class="jo-spread">${sp.map(row).join('')}</div>`;
  }

  async function view(box) {
    box.innerHTML = `<div class="card skel" style="height:200px"></div>`;
    const n = ++VIEW_N;   // journal.js: another tab or term chosen meanwhile = drop this answer
    let d;
    try { d = await rpc('pj_overview', { p_term: TERM || 0 }); } catch (e) { if (n === VIEW_N) box.innerHTML = errBox(e, () => view(box)); return; }
    if (n !== VIEW_N) return;
    const draw = () => {
      box.innerHTML = `<div class="jo">
        <section class="card"><h3>${esc(t('jo_heat'))}</h3><p class="muted small">${esc(t('jo_heat_hint'))}</p>${heat(d)}</section>
        <section class="card"><h3>${esc(t('jo_fill'))}</h3><p class="muted small">${esc(t('jo_fill_hint'))}</p>${fill(d)}</section>
        <section class="card"><h3>${esc(t('jo_spread'))}</h3><p class="muted small">${esc(t('jo_spread_hint'))}</p>${spread(d)}</section></div>`;
      box.querySelectorAll('[data-jo-sort]').forEach(b => { b.onclick = () => { SORT = b.dataset.joSort; draw(); }; });
    };
    draw();
  }
  return { view };
})();
