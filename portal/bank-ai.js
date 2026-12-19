// AI check of the bank (bank.html#ai, sql/128), admins only, read-only for now. Loaded BEFORE bank.js and uses its helpers.
// Labels qb_ai_*, styles qb-ai-. Computers running Ollama answer bank questions through the bridge program (not in this repository);
// the database compares the answer with the saved key. This tab shows the machines, the queue and the questions where they differ.
// Never shows or stores anything outside the database: questions are read through qb_ai_list() only.
let AI = { kind: 'differ', subject: '', off: 0, rows: [], timer: 0 };
async function viewAi() {
  clearTimeout(AI.timer);
  const [o, rows] = await Promise.all([rpc('qb_ai_overview'), rpc('qb_ai_list', { p_kind: AI.kind, p_subject: AI.subject || null, p_limit: 30, p_offset: 0 })]);
  AI.rows = rows; AI.off = rows.length;
  const Q = o.queue || [], left = Q.reduce((a, q) => a + q.waiting + q.taken, 0), perH = o.last_hour || 0;
  const S = o.subjects || [], tot = S.reduce((a, s) => ({ agree: a.agree + s.agree, differ: a.differ + s.differ, none: a.none + s.none }), { agree: 0, differ: 0, none: 0 });
  const machines = (o.workers || []).map(w => `<div class="qb-row qb-ai-m"><i class="qb-ai-dot${w.online ? ' on' : ''}" aria-hidden="true"></i>
      <span><b>${esc(w.name)}</b><small class="muted">${esc(t(w.online ? 'qb_ai_online' : 'qb_ai_offline'))} · ${esc(t('qb_ai_seen', { d: fmtDateTime(w.last_seen) }))}</small></span>
      <span class="qb-ai-num"><b>${w.taken}</b><small class="muted">${esc(t('qb_ai_taken'))}</small></span>
      <span class="qb-ai-num"><b>${w.done_24h}</b><small class="muted">${esc(t('qb_ai_24h'))}</small></span>
      <span class="qb-ai-num"><b>${w.tok_s ?? '—'}</b><small class="muted">${esc(t('qb_ai_toks'))}</small></span></div>`).join('') || `<p class="muted">${esc(t('qb_ai_nom'))}</p>`;
  const queue = Q.map(q => { const all = q.waiting + q.taken + q.done + q.failed, p = all ? Math.round(100 * q.done / all) : 0;
    return `<div class="qb-row"><span><b>${esc(q.model)}</b><small class="muted">${esc(t('qb_ai_q', { w: q.waiting, t: q.taken, d: q.done, f: q.failed }))}</small>
      <i class="qb-sp-bar" aria-hidden="true"><i style="width:${p}%"></i></i></span><b class="qb-ai-pct">${p}%</b></div>`; }).join('') || `<p class="muted">${esc(t('qb_ai_noq'))}</p>`;
  const eta = left && perH ? `<p class="muted small">${esc(t('qb_ai_eta', { n: perH, h: Math.max(1, Math.round(left / perH)) }))}</p>` : '';
  const subj = S.length ? `<table class="qb-ai-t"><thead><tr><th>${esc(t('qb_subject'))}</th><th>${esc(t('qb_ai_k_agree'))}</th><th>${esc(t('qb_ai_k_differ'))}</th><th>${esc(t('qb_ai_k_none'))}</th><th>${esc(t('qb_ai_secs'))}</th></tr></thead><tbody>
      ${S.map(s => `<tr><td>${esc(sName(s.subject))}</td><td>${s.agree}</td><td class="${s.differ ? 'bad' : ''}">${s.differ}</td><td>${s.none}</td><td>${s.secs ?? '—'}</td></tr>`).join('')}</tbody></table>` : `<p class="muted">${esc(t('qb_ai_nor'))}</p>`;
  const kinds = ['differ', 'none', 'agree', 'all'].map(k => `<button type="button" class="chip${AI.kind === k ? ' on' : ''}" data-k="${k}">${esc(t('qb_ai_k_' + k))}${k === 'all' ? '' : ` <small>${tot[k]}</small>`}</button>`).join('');
  $('view').innerHTML = `<p class="muted qb-ai-p">${esc(t('qb_ai_p'))}</p>
    <div class="qb-ai-grid"><section class="card"><h2>${esc(t('qb_ai_machines'))}</h2>${machines}</section>
    <section class="card"><h2>${esc(t('qb_ai_queue'))}</h2>${queue}${eta}</section></div>
    <section class="card"><h2>${esc(t('qb_ai_results'))}</h2>${subj}</section>
    <div class="qb-ai-f"><div class="qb-ai-k" role="group">${kinds}</div>
      <select id="aiSj" aria-label="${esc(t('qb_subject'))}"><option value="">${esc(t('qb_ai_allsj'))}</option>${S.map(s => `<option value="${s.subject}"${AI.subject === s.subject ? ' selected' : ''}>${esc(sName(s.subject))}</option>`).join('')}</select></div>
    <div id="aiList"></div>`;
  aiList();
  const v = $('view');
  v.querySelectorAll('[data-k]').forEach(b => { b.onclick = () => { AI.kind = b.dataset.k; viewAi().catch(fail); }; });
  $('aiSj').onchange = (e) => { AI.subject = e.target.value; viewAi().catch(fail); };
  hydrateIcons(v);
  // fresh numbers every 30 s while the tab is open, unless a reasoning is being read
  AI.timer = setTimeout(() => { if (location.hash === '#ai' && !document.hidden && !v.querySelector('details[open]')) viewAi().catch(() => {}); }, 30000);
}
function aiCard(r) {
  const changed = r.answer_now !== r.bank_answer;
  return `<article class="card qb-q qb-ai-c"><p class="qb-meta"><b class="qb-one">${esc(sName(r.subject))}</b><b class="qb-id">№ ${r.id}</b><span class="qb-tag">${r.pos}. ${esc(r.topic)}</span>
      <span class="muted small">${esc(lName(r.lang))} · ${esc(r.model)} · ${esc(r.worker || '')} · ${r.seconds ?? '—'} s · ${esc(fmtDateTime(r.checked_at))}</span></p>
    <p class="qb-p">${text(r.prompt)}</p>${r.image ? `<img class="qb-img" src="${esc(r.image)}" alt="">` : ''}
    <ol class="qb-o">${(r.options || []).map((o, i) => `<li class="${i === r.bank_answer ? 'ok' : i === r.model_answer ? 'qb-sp-me' : ''}"><b>${LET[i] || i + 1}</b><span>${QM.html(o)}</span></li>`).join('')}</ol>
    <p class="small">${esc(t('qb_ai_key', { a: LET[r.bank_answer] || '—' }))} · ${esc(r.model_answer == null ? t('qb_ai_noans', { n: r.tokens || 0 }) : t('qb_ai_pick', { a: LET[r.model_answer] || '?' }))}</p>
    ${changed ? `<p class="qb-fixn">${icon('alert', 15)} ${esc(t('qb_ai_changed', { a: LET[r.answer_now] || '—' }))}</p>` : ''}
    ${r.reply ? `<details class="qb-ai-r"><summary>${esc(t('qb_ai_reason'))}</summary><pre>${esc(r.reply)}</pre></details>` : ''}</article>`;
}
function aiList() {
  const el = $('aiList'); if (!el) return;
  el.innerHTML = AI.rows.length ? AI.rows.map(aiCard).join('') + (AI.rows.length >= 30 && AI.rows.length === AI.off ? `<p class="qb-center"><button type="button" class="btn sm ghost" id="aiMore">${esc(t('qb_ai_more'))}</button></p>` : '')
    : `<div class="card">${emptyState('check', t('qb_ai_empty'))}</div>`;
  const m = $('aiMore');
  if (m) m.onclick = async () => { m.disabled = true;
    try { const more = await rpc('qb_ai_list', { p_kind: AI.kind, p_subject: AI.subject || null, p_limit: 30, p_offset: AI.off });
      AI.rows = AI.rows.concat(more); AI.off += more.length; if (more.length < 30) AI.off = -1; aiList(); } catch (e) { toast(errText(e), 'err'); m.disabled = false; } };
  hydrateIcons(el);
}
