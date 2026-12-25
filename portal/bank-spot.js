// Spot-check of the answer keys (bank.html#check, sql/126). Loaded BEFORE bank.js and uses its helpers. Labels qb_sp_*, styles qb-sp-.
// The teacher marks the option they think is right WITHOUT seeing the saved answer; the database compares. Nothing here knows the saved answer
// until the database sends it back for a question where the two differ.
const SPOT_N = 30;                 // enough questions for a subject to trust the number
let SP = null;                     // { subject, queue, cur, diff, done }
async function viewSpot() {
  if (SP) return spotQ();
  const R = await rpc('qb_spot_stats'); if (location.hash !== '#check') return;
  const by = Object.fromEntries(R.map(r => [r.subject, r]));
  $('view').innerHTML = `<div class="card"><p class="muted">${esc(t('qb_sp_p', { n: SPOT_N }))}</p>
    ${subjects().map(s => { const r = by[s] || { total: 0, checked: 0, wrong_key: 0, wrong_q: 0 }, w = r.wrong_key + r.wrong_q, left = r.total > 0;
      return `<div class="qb-row qb-sp-row"><span><b>${esc(sName(s))}</b><small class="muted">${esc(t('qb_sp_total', { n: r.total }))} · ${esc(t('qb_sp_n', { a: r.checked, b: SPOT_N }))}${r.checked ? ' · ' + esc(w ? t('qb_sp_wrong', { n: w, p: Math.round(100 * w / r.checked) }) : t('qb_sp_nowrong')) : ''}</small>
        <i class="qb-sp-bar${w ? ' bad' : ''}" aria-hidden="true"><i style="width:${Math.min(100, Math.round(100 * r.checked / SPOT_N))}%"></i></i></span>
        ${left ? `<button type="button" class="btn sm${r.checked >= SPOT_N ? ' ghost' : ''}" data-sp="${s}">${esc(t(r.checked ? 'qb_sp_go' : 'qb_sp_start'))}</button>` : ''}</div>`; }).join('')}</div>`;
  $('view').querySelectorAll('[data-sp]').forEach(b => { b.onclick = () => { SP = { subject: b.dataset.sp, queue: [], cur: null, diff: null, done: 0 }; spotQ().catch(fail); }; });
  hydrateIcons($('view'));
}
async function spotQ() {
  if (!SP.cur) {
    if (!SP.queue.length) { const mine = SP, q = await rpc('qb_spot_next', { p_subject: SP.subject, p_n: 10 }); if (SP !== mine) return; SP.queue = q; }   // left the tab meanwhile
    SP.cur = SP.queue.shift() || null; SP.diff = null;
  }
  const q = SP.cur, stop = `<button type="button" class="btn sm ghost" id="spStop">${esc(t('qb_sp_stop'))}</button>`;
  if (!q) { $('view').innerHTML = `<div class="card">${emptyState('check', t('qb_sp_done'))}<p class="qb-center">${stop}</p></div>`; }
  else {
    const d = SP.diff;
    $('view').innerHTML = `<article class="card qb-q qb-sp"><p class="qb-meta"><b class="qb-one">${esc(sName(SP.subject))}</b><b class="qb-id">№ ${q.id}</b><span class="qb-tag">${q.pos}. ${esc(q.topic)}</span><span class="muted small">${esc(lName(q.lang))} · ${esc(t('qb_sp_mine', { n: SP.done }))}</span></p>
      ${q.passage_body ? `<div class="qb-px open">${text(q.passage_body)}</div>` : ''}<p class="qb-p">${text(q.prompt)}</p>${q.image ? `<img class="qb-img" src="${esc(q.image)}" alt="">` : ''}
      ${d ? `<ol class="qb-o">${q.options.map((o, i) => `<li class="${i === d.answer ? 'ok' : i === d.pick ? 'qb-sp-me' : ''}"><b>${LET[i]}</b><span>${QM.html(o)}</span></li>`).join('')}</ol>
        <p class="qb-fixn">${icon('alert', 15)} ${esc(t('qb_sp_diff', { a: LET[d.pick], b: LET[d.answer] }))}</p>${d.solution ? `<p class="qb-sol"><b>${esc(t('qb_solution'))}:</b> ${text(d.solution)}</p>` : ''}
        <textarea id="spNote" rows="2" maxlength="400" aria-label="${esc(t('qb_sp_note_ph'))}" placeholder="${esc(t('qb_sp_note_ph'))}"></textarea>
        <div class="qb-a"><button type="button" class="btn sm ghost" data-v="ok">${esc(t('qb_sp_v_ok'))}</button><button type="button" class="btn sm" data-v="key">${esc(t('qb_sp_v_key', { a: LET[d.pick] }))}</button><button type="button" class="btn sm danger" data-v="bad">${esc(t('qb_sp_v_bad'))}</button></div>`
      : `<p class="muted small">${esc(t('qb_sp_pick'))}</p><div class="qb-o qb-sp-o">${q.options.map((o, i) => `<button type="button" data-pick="${i}"><b>${LET[i]}</b><span>${QM.html(o)}</span></button>`).join('')}</div>`}
      <p class="ask-err" id="spErr" hidden></p><div class="qb-a qb-sp-foot"><button type="button" class="btn sm ghost" id="spSkip">${esc(t('qb_sp_skip'))}</button>${stop}</div></article>`;
  }
  const v = $('view'), next = () => { SP.cur = null; spotQ().catch(fail); }, bad = (e) => { $('spErr').textContent = errText(e); $('spErr').hidden = false; v.querySelectorAll('button').forEach(b => { b.disabled = false; }); };
  $('spStop').onclick = () => { SP = null; route(); };
  if ($('spSkip')) $('spSkip').onclick = next;
  const send = async (pick, verdict, note) => {
    v.querySelectorAll('button').forEach(b => { b.disabled = true; });
    try {
      const r = await sb.rpc('qb_spot_answer', { p_id: q.id, p_pick: pick, p_verdict: verdict, p_note: note }); if (r.error) throw r.error;
      const a = r.data || {};
      if (!a.done && !a.verdict) { SP.diff = { pick, answer: a.answer, solution: a.solution }; return spotQ(); }
      if (a.verdict) { SP.done++; toast(t(a.same ? 'qb_sp_same' : a.verdict === 'ok' ? 'saved' : 'qb_sp_tofix')); }
      next();
    } catch (e) { bad(e); }
  };
  v.querySelectorAll('[data-pick]').forEach(b => { b.onclick = () => send(+b.dataset.pick, null, null); });
  v.querySelectorAll('[data-v]').forEach(b => { b.onclick = () => { const n = $('spNote').value.trim();
    if (b.dataset.v === 'bad' && !n) { $('spNote').focus(); return bad(t('qb_e_note')); }
    send(SP.diff.pick, b.dataset.v, n || null); }; });
  hydrateIcons(v);
}
