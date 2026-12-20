// Student page (student.html), tab "Paper tests": this student's DTM paper tests (bank.html, sql/112, 119).
// The database decides who sees what (qx_student_results): the student and their class teacher only tests whose results an admin
// published, admins every test. Points come from the database (worked out from the frozen key); this page only draws them.
// Labels sqx_* (students-i18n.js) + qb_rs_* / qb_s_* (bank-i18n.js). Styles sqx- (records.css).
const SQX = (function () {
  let D = null, forId = null, err = null, busy = false, open = null, EX = {};   // EX: test id -> {n: explanation} (sql/176, qx_student_explain)
  const COUNT = { ona: 10, mam: 10, tar: 10, b1: 30, b2: 30 }, PTS = { ona: 1.1, mam: 1.1, tar: 1.1, b1: 3.1, b2: 2.1 }, ORDER = ['ona', 'mam', 'tar', 'b1', 'b2'], AB = 'ABCD';
  const num = (x) => (Math.round(x * 10) / 10).toLocaleString('ru-RU').replace(/\s/g, ' ');
  const maxOf = (parts) => parts.reduce((s, p) => s + COUNT[p] * PTS[p], 0);
  const certPts = (r) => Object.entries(r.certs || {}).filter(([, c]) => c.s).reduce((s, [, c]) => s + +c.p, 0);
  const certParts = (r) => Object.entries(r.certs || {}).filter(([, c]) => c.s).map(([p]) => p);
  const band = (pc) => pc >= 80 ? 'g5' : pc >= 60 ? 'g4' : pc >= 40 ? 'g3' : 'g2';
  const partName = (r, p) => p === 'b1' || p === 'b2' ? `${t('qb_rs_' + p)} · ${t('qb_s_' + (r[p] || ''))}` : t('qb_rs_' + p);

  function show() { return typeof FEATURES !== 'undefined' && FEATURES.bank !== false && S && S.status === 'studying'; }
  function reset() { D = null; forId = null; err = null; open = null; EX = {}; }
  function pane() {
    if (D && forId === S.id) setTimeout(draw, 0);
    else if (!busy) {
      busy = true; forId = S.id;
      sb.rpc('qx_student_results', { p_student: S.id }).then(({ data, error }) => { if (error) throw error; D = data || []; err = null; })
        .catch(e => { err = e; D = null; }).finally(() => { busy = false; if (location.hash === '#paper') draw(); });
    }
    return `<div id="sqx" class="sqx"><div class="card skel" style="height:180px"></div></div>`;
  }

  // what this test means for the student: total with certificates, the parts, the topics to repeat and every mistake
  function view(r) {
    const all = [...new Set([...(r.parts || []), ...certParts(r)])].sort((a, b) => ORDER.indexOf(a) - ORDER.indexOf(b)), mx = maxOf(all), pc = mx ? r.total * 100 / mx : 0;
    const per = (p) => { const k = r.rights?.[p] ?? 0; return { k, n: COUNT[p], pc: k * 100 / COUNT[p] }; };
    const topics = new Map(); (r.items || []).forEach(q => { const key = `${q.part}|${q.topic || '—'}`, z = topics.get(key) || { part: q.part, name: q.topic || '—', pos: q.tpos || 0, n: 0, ok: 0 }; z.n++; if (q.v || q.my === AB[q.a]) z.ok++; topics.set(key, z); });
    const weak = [...topics.values()].filter(z => z.ok < z.n).sort((a, b) => a.ok / a.n - b.ok / b.n || b.n - a.n).slice(0, 6);
    const wrong = (r.items || []).filter(q => !q.v && q.my !== AB[q.a]);
    return `<div class="sqx-top"><div class="sqx-big"><span class="sqx-ring ${band(pc)}" style="--p:${Math.min(100, pc).toFixed(1)}"><b>${num(r.total)}</b><small>/ ${num(mx)}</small></span>
        <div><p class="sqx-rank">${esc(t('sqx_rank', { a: r.rank, b: r.of }))}</p><p class="muted small">${esc(t('sqx_avg', { n: num(r.avg) }))}${certPts(r) ? ' · ' + esc(t('sqx_cert', { n: num(certPts(r)) })) : ''}</p>
        ${r.published ? '' : `<span class="qb-tag">${esc(t('sqx_hidden'))}</span>`}</div></div>
      <div class="sqx-parts">${all.map(p => { if (!(r.parts || []).includes(p)) { const c = r.certs[p]; return `<div class="sqx-part"><span>${esc(partName(r, p))}</span><span class="sqx-bar crt"><i style="width:100%"></i></span><b>${esc(t('sqx_crt', { n: num(c.p) }))}</b></div>`; }
        const x = per(p); return `<div class="sqx-part"><span>${esc(partName(r, p))}</span><span class="sqx-bar ${band(x.pc)}"><i style="width:${x.pc}%"></i></span><b>${x.k}/${x.n}</b></div>`; }).join('')}</div></div>
      ${weak.length ? `<h4>${esc(t('sqx_weak'))}</h4><div class="sqx-weak">${weak.map(z => `<span class="sqx-chip"><b>${z.n - z.ok}</b> ${esc(z.name)} <small class="muted">${esc(t('qb_rs_' + z.part))}</small></span>`).join('')}</div>` : ''}
      ${wrong.length ? `<details class="sqx-wrong"><summary>${esc(t('sqx_wrong', { n: wrong.length }))}</summary>${wrong.map(q => `<div class="sqx-q"><b>${q.n}.</b><div><p>${QM.html(q.p, { br: 1 })}</p><small class="muted">${esc(q.topic || '')}</small>
          <ol class="sqx-o">${(q.o || []).map((o, i) => `<li class="${i === q.a ? 'ok' : AB[i] === q.my ? 'no' : ''}"><i>${AB[i]})</i> ${QM.html(o)}${i === q.a ? ` <span>${esc(t('sqx_right'))}</span>` : AB[i] === q.my ? ` <span>${esc(t('sqx_mine'))}</span>` : ''}</li>`).join('')}</ol>
          ${q.my ? '' : `<small class="sqx-blank">${esc(t('sqx_blank'))}</small>`}${EX[r.id] && EX[r.id][q.n] ? `<div class="sqx-ex"><b>${esc(t('sqx_why'))}</b> ${QM.html(EX[r.id][q.n], { br: 1 })}</div>` : ''}</div></div>`).join('')}</details>`
        : `<p class="sqx-all">${esc(t('sqx_allok'))}</p>`}`;
  }
  // a small line of the student's % over time (oldest left)
  function trend() {
    if (D.length < 2) return '';
    const pts = D.slice().reverse().map(r => { const all = [...new Set([...(r.parts || []), ...certParts(r)])], mx = maxOf(all); return mx ? r.total * 100 / mx : 0; });
    const W = 300, H = 64, x = (i) => 8 + i * (W - 16) / (pts.length - 1), y = (v) => H - 8 - v * (H - 16) / 100;
    return `<div class="card sqx-tr"><h3>${esc(t('sqx_trend'))}</h3><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(t('sqx_trend'))}: ${pts.map(v => Math.round(v) + '%').join(', ')}">
      <path d="${pts.map((v, i) => `${i ? 'L' : 'M'}${x(i).toFixed(1)} ${y(v).toFixed(1)}`).join('')}" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linejoin="round"/>
      ${pts.map((v, i) => `<circle cx="${x(i).toFixed(1)}" cy="${y(v).toFixed(1)}" r="3.5"><title>${esc(D[D.length - 1 - i].title)}: ${Math.round(v)}%</title></circle>`).join('')}</svg></div>`;
  }
  function draw() {
    const box = document.getElementById('sqx'); if (!box) return;
    if (err) { box.innerHTML = `<div class="card">${emptyState('alert', niceError(err))}<p class="qb-center"><button type="button" class="btn sm" data-sqx="retry">${esc(t('jr_retry'))}</button></p></div>`; hydrateIcons(box); return; }
    if (!D) return;
    if (!D.length) { box.innerHTML = `<div class="card">${emptyState('quiz', t('sqx_none'))}<p class="qb-center muted">${esc(t('sqx_none_p'))}</p></div>`; hydrateIcons(box); return; }
    if (open === null) open = D[0].id;
    box.innerHTML = trend() + D.map(r => `<div class="card sqx-t${r.id === open ? ' on' : ''}"><button type="button" class="sqx-h" data-sqx="${r.id}" aria-expanded="${r.id === open}">
        <span><b>${esc(r.title)}</b><small class="muted">${esc(fmtDate(r.held_on))} · ${esc(t('sqx_bk', { n: r.booklet }))}</small></span><span class="sqx-pts"><b>${num(r.total)}</b> ${esc(t('sqx_pts'))}</span>${icon(r.id === open ? 'up' : 'down', 18)}</button>
        ${r.id === open ? `<div class="sqx-b">${view(r)}</div>` : ''}</div>`).join('');
    hydrateIcons(box);
    // explanations of the open test, once (sql/176; nothing happens when the function is not there yet)
    if (open && !(open in EX)) { const id = open; EX[id] = null;
      sb.rpc('qx_student_explain', { p_student: S.id, p_exam: id }).then(({ data, error }) => { EX[id] = error ? {} : (data || {}); if (Object.keys(EX[id]).length && open === id) draw(); }); }
  }
  document.addEventListener('click', (e) => {
    const b = e.target.closest('[data-sqx]'); if (!b || !b.closest('#sqx')) return;
    if (b.dataset.sqx === 'retry') { reset(); document.getElementById('pane').innerHTML = pane(); return; }
    open = open === +b.dataset.sqx ? 0 : +b.dataset.sqx; draw();
  });
  return { show, pane, reset };
})();
