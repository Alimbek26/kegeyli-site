// AI check of the bank (bank.html#ai, sql/128–132; 132 = second opinion: `others`, `pending`, kind 'cleared'). Loaded BEFORE bank.js and uses its helpers. Labels qb_ai_*, styles qb-ai-.
// Computers running Ollama answer bank questions through the bridge (_src/tools/ai-bridge/qb_bridge.py); the database compares with the key.
// Admins: computers (add with a one-time code, pause, settings, models, restart, switch off), queue (add work, retry, empty), results.
// Automatic retry at the thinking limit (sql/134): switch in the automatic check dialog.
// Text problems (everyone with the tab): bank-ai-text.js (AIT, sql/137), filter "text".
// Order of the queue (admins, sql/138): bank-ai-prio.js (AIP) fills #aiUp in the Queue card.
// Statistics (admins): bank-ai-stats.js (AIS, sql/133), a closed box under the results card.
// Live view while a computer solves (admins, sql/142): bank-ai-live.js (AIL) fills the .qb-ail box of each computer card every second.
// Update / free memory / remove results (admins, sql/144, bridge 2.4): bank-ai-tools.js (AIX): AIX.card(w) in each card, #aiRm on the results card.
// Subject teachers: only the review of their subjects ("fine" / "needs fixing"). Questions are read through qb_ai_list() only.
// Own tabs since 21 Dec 2026 (owner: the AI tab had too much): #chat = chat with the local model (ACH), #claude = work done through the Claude API (ACL).
let AI = { kind: 'open', subject: '', off: 0, rows: [], timer: 0, o: null, more: false };
const AI_SRC = 'https://github.com/Alimbek26/kegeyli-site/tree/main/_src/tools/ai-bridge';
async function viewAiChat() {      // #chat: the chat card alone; the computers' models are read again every 30 s for its model list
  clearTimeout(AI.timer);
  if (typeof ACH === 'undefined') return;
  AI.o = await rpc('qb_ai_overview');
  $('view').innerHTML = `<p class="muted qb-ai-p">${esc(t('qb_tab_chat_p'))}</p>${ACH.slot()}`;
  ACH.mount(); if (ACH.el && !ACH.el.open) ACH.el.open = true;
  const again = () => { AI.timer = setTimeout(() => { if (location.hash !== '#chat') return;
    rpc('qb_ai_overview').then(o => { AI.o = o; ACH.head(); }).catch(() => {}).finally(again); }, 30000); };
  again();
}
async function viewAiClaude() {    // #claude: everything paid through the Claude API (today: difficulty by Claude)
  clearTimeout(AI.timer);
  $('view').innerHTML = `<p class="muted qb-ai-p">${esc(t('qb_tab_claude_p'))}</p>${typeof ACL !== 'undefined' ? ACL.slot() : ''}`;
  if (typeof ACL !== 'undefined') ACL.mount();
}
async function viewAi() {
  clearTimeout(AI.timer);
  const TX = typeof AIT !== 'undefined';   // text problems (bank-ai-text.js, sql/137)
  if (!TX && AI.kind === 'text') AI.kind = 'open';
  const [o, rows] = await Promise.all([ADMIN ? rpc('qb_ai_overview') : rpc('qb_ai_mine'),
    AI.kind === 'text' ? AIT.load(AI.subject) : rpc('qb_ai_list', { p_kind: AI.kind, p_subject: AI.subject || null, p_limit: 30, p_offset: 0 }), TX ? AIT.counts() : null]);
  AI.o = o; AI.rows = rows; AI.off = rows.length; AI.more = rows.length >= 30;
  AI.tags = ADMIN ? await rpc('qb_tag_stats').catch(() => null) : null;   // topic tagging (sql/160), shown in the same queue
  AI.rates = ADMIN ? await rpc('qb_rate_stats').catch(() => null) : null;  // difficulty by the local AI (sql/170), null = 170 not run
  const S = ADMIN ? (o.subjects || []) : o;
  const SJ = [...new Set(S.map(s => s.subject).concat(TX ? Object.keys(AIT.n) : []))].sort();
  const kinds = ['open', 'cleared', 'differ', 'none', ...(ADMIN ? ['agree'] : []), 'reviewed', ...(TX ? ['text'] : [])].map(k => `<button type="button" class="chip${AI.kind === k ? ' on' : ''}${k === 'text' ? ' qb-at-chip' : ''}" data-k="${k}">${esc(t(k === 'text' ? 'qb_at_k' : 'qb_ai_k_' + k))}${k === 'open' || k === 'cleared' ? ` <small>${S.reduce((a, s) => a + (s[k] || 0), 0)}</small>` : k === 'text' ? ` <small>${AIT.total()}</small>` : ''}</button>`).join('');
  if (typeof QAA !== 'undefined') QAA.badge(S.reduce((a, s) => a + (s.open || 0), 0));
  $('view').innerHTML = `<p class="muted qb-ai-p">${esc(t(ADMIN ? 'qb_ai_p' : 'qb_ai_pt'))}</p>${typeof QAA !== 'undefined' ? QAA.card(ADMIN) : ''}
    ${ADMIN ? aiAdmin(o) : aiMine(S)}
    <div class="qb-ai-f"><div class="qb-ai-k" role="group">${kinds}</div>
      <select id="aiSj" aria-label="${esc(t('qb_subject'))}"><option value="">${esc(t('qb_ai_allsj'))}</option>${SJ.map(s => `<option value="${s}"${AI.subject === s ? ' selected' : ''}>${esc(sName(s))}</option>`).join('')}</select></div>
    <div id="aiList"></div>`;
  aiList();
  const v = $('view');
  v.querySelectorAll('[data-k]').forEach(b => { b.onclick = () => { AI.kind = b.dataset.k; viewAi().catch(fail); }; });
  $('aiSj').onchange = (e) => { AI.subject = e.target.value; viewAi().catch(fail); };
  if (ADMIN) aiAdminWire(v);
  if (ADMIN && typeof AIS !== 'undefined') AIS.wire();
  if (ADMIN && typeof AIP !== 'undefined') AIP.mount($('aiUp'));
  if (ADMIN && typeof AIL !== 'undefined') AIL.mount();
  if (ADMIN && typeof AIX !== 'undefined') AIX.wire(v);
  hydrateIcons(v);
  // fresh numbers every 30 s while the tab is open, unless something is being read or typed
  AI.timer = setTimeout(() => { if (location.hash === '#ai' && !document.hidden && !v.querySelector('details[open]:not(.qb-ais-d)') && !v.querySelector('.qb-ais-d :focus') && !aiTyping() && !document.querySelector('dialog[open]')) viewAi().catch(() => {}); }, 30000);
}
const aiTyping = () => [...document.querySelectorAll('.qb-ai-note')].some(x => x.value.trim() || x === document.activeElement);
function aiMine(S) {
  return `<section class="card"><h2>${esc(t('qb_ai_results'))}</h2>${S.length ? `<div class="qb-ai-scroll"><table class="qb-ai-t"><thead><tr><th>${esc(t('qb_subject'))}</th><th>${esc(t('qb_ai_k_open'))}</th><th>${esc(t('qb_ai_k_cleared'))}</th><th>${esc(t('qb_ai_checked'))}</th><th>${esc(t('qb_ai_k_agree'))}</th><th>${esc(t('qb_ai_fixed'))}</th></tr></thead><tbody>
    ${S.map(s => `<tr><td>${esc(sName(s.subject))}</td><td class="${s.open ? 'bad' : ''}">${s.open}</td><td>${s.cleared ?? '—'}</td><td>${s.checked}</td><td>${s.agree}</td><td>${s.fixed}</td></tr>`).join('')}</tbody></table></div>` : `<p class="muted">${esc(t('qb_ai_nor'))}</p>`}</section>`;
}
function aiMachine(w) {
  const i = w.info || {}, st = w.enrol && !w.last_seen ? 'enrol' : !w.online ? (w.web ? 'sleep' : 'offline') : w.paused ? 'paused' : 'online';
  // a phone tells what it is doing (ai-worker.js report()); the last thing it said stays visible after it goes quiet
  const ws = w.web && ['idle', 'loading', 'waiting', 'solving', 'paused', 'hours', 'stopped', 'crashed'].includes(i.state) ? t('qb_ai_ws_' + i.state) : '';
  const models = (i.models || []).map(m => `<span class="qb-tag">${esc(m.name)}${m.gb ? ` · ${m.gb} GB` : ''}</span>`).join(' ');
  const facts = [i.ram_gb ? t('qb_ai_ram', { n: i.ram_gb }) : '', i.disk_free_gb != null ? t('qb_ai_disk', { n: i.disk_free_gb }) : '', w.settings?.hours ? t('qb_ai_hours_is', { h: w.settings.hours }) : '',
    w.settings?.workers ? t('qb_ai_par_is', { n: w.settings.workers }) : '', i.ollama === false ? t('qb_ai_noollama') : '', i.version ? (/^\d/.test(i.version) ? 'v' : '') + i.version : '', (i.toobig || []).length ? t('qb_ai_toobig', { m: i.toobig.join(', ') }) : ''].filter(Boolean).join(' · ');
  const cmds = (w.commands || []).filter(c => c.status !== 'done' || Date.now() - new Date(c.at) < 864e5).slice(0, 3)
    .map(c => `<li class="${c.status}">${esc(t('qb_ai_c_' + c.cmd))} ${esc(/^[0-9a-f]{64}$/.test(c.arg || '') ? c.arg.slice(0, 10) + '…' : c.arg || '')} · ${c.status === 'done' && c.result && c.cmd === 'update' ? esc(c.result) + ' · ' : ''}${esc(t('qb_ai_cs_' + c.status))}${c.result && c.status === 'failed' ? ` · ${esc(c.result.slice(0, 120))}` : ''}</li>`).join('');
  return `<div class="qb-ai-m"><div class="qb-row"><i class="qb-ai-dot ${st}" aria-hidden="true"></i>
    <span><b>${esc(w.name)}</b><small class="muted">${esc(t('qb_ai_st_' + st))}${ws ? ` · <b class="qb-ai-ws ${esc(i.state)}">${esc(ws)}</b>` : ''} · ${esc(t('qb_ai_seen', { d: fmtDateTime(w.last_seen) }))}</small></span>
    <span class="qb-ai-num"><b>${w.taken}</b><small class="muted">${esc(t('qb_ai_taken'))}</small></span>
    <span class="qb-ai-num"><b>${w.done_24h}</b><small class="muted">${esc(t('qb_ai_24h'))}</small></span>
    <span class="qb-ai-num"><b>${w.tok_s ?? '—'}</b><small class="muted">${esc(t('qb_ai_toks'))}</small></span></div>
    ${facts || models ? `<p class="small muted qb-ai-facts">${esc(facts)}${models ? `<br>${models}` : ''}</p>` : ''}${cmds ? `<ul class="qb-ai-cmds small">${cmds}</ul>` : ''}
    ${!w.web && typeof AIX !== 'undefined' ? AIX.card(w) : ''}
    ${w.web ? '' : `<div class="qb-ail" data-ail="${esc(w.name)}" hidden></div>`}
    <div class="qb-a qb-ai-acts" data-w="${esc(w.name)}">
      <button type="button" class="btn sm${w.paused ? '' : ' ghost'}" data-wa="pause">${esc(t(w.paused ? 'qb_ai_resume' : 'qb_ai_pause'))}</button>
      <button type="button" class="btn sm ghost" data-wa="set">${esc(t('qb_ai_settings'))}</button>
      ${w.web ? '' : `<button type="button" class="btn sm ghost" data-wa="model">${esc(t('qb_ai_models'))}</button>`}
      <button type="button" class="btn sm ghost" data-wa="restart">${esc(t('qb_ai_restart'))}</button>
      <button type="button" class="btn sm ghost" data-wa="code">${esc(t('qb_ai_newcode'))}</button>
      <button type="button" class="btn sm ghost danger" data-wa="off">${esc(t('qb_ai_off'))}</button></div></div>`;
}
function aiAdmin(o) {
  const Q = o.queue || [], left = Q.reduce((a, q) => a + q.waiting + q.taken, 0), perH = o.last_hour || 0, S = o.subjects || [];
  const machines = (o.workers || []).filter(w => w.active).map(aiMachine).join('') || `<p class="muted">${esc(t('qb_ai_nom'))}</p>`;
  const queue = Q.map(q => { const all = q.waiting + q.taken + q.done + q.failed, p = all ? Math.round(100 * q.done / all) : 0;
    return `<div class="qb-ai-qm"><div class="qb-row"><span><b>${esc(q.model)}</b><small class="muted">${esc(t('qb_ai_q', { w: q.waiting, t: q.taken, d: q.done, f: q.failed }))}</small>
      <i class="qb-sp-bar" aria-hidden="true"><i style="width:${p}%"></i></i></span><b class="qb-ai-pct">${p}%</b></div>
      <div class="qb-a" data-m="${esc(q.model)}"><button type="button" class="btn sm ghost" data-qa="none">${esc(t('qb_ai_retry_none'))}</button>
        ${q.failed ? `<button type="button" class="btn sm ghost" data-qa="failed">${esc(t('qb_ai_retry_failed'))}</button>` : ''}
        ${q.waiting || q.taken ? `<button type="button" class="btn sm ghost danger" data-qa="cancel">${esc(t('qb_ai_cancel'))}</button>` : ''}</div></div>`; }).join('') || `<p class="muted">${esc(t('qb_ai_noq'))}</p>`;
  const T = AI.tags, tagRow = T && T.length ? (() => {
    const sum = (k) => T.reduce((a, r) => a + r[k], 0), on = T[0].on_, w = sum('waiting'), done = sum('auto') + sum('ai') + sum('ok'), all = sum('total'), p = all ? Math.round(100 * done / all) : 0;
    return `<div class="qb-ai-qm qb-ai-tagq"><div class="qb-row"><span><b>${icon('book', 15)} ${esc(t('qb_tg_title'))}</b>
        <small class="muted">${esc(t('qb_ai_tagline', { m: T[0].model, w, d: done, a: all, f: sum('failed') }))} · <span class="qb-tg-st ${on ? 'on' : ''}">${esc(t(on ? 'qb_tg_on' : 'qb_tg_off'))}</span></small>
        <i class="qb-sp-bar" aria-hidden="true"><i style="width:${p}%"></i></i></span><b class="qb-ai-pct">${p}%</b></div>
      ${!on && w ? `<p class="small qb-tg-hint">${esc(t('qb_tg_hint'))}</p>` : ''}
      <div class="qb-a"><button type="button" class="btn sm${on ? ' ghost' : ''}" id="aiTagOn">${esc(t(on ? 'qb_tg_stop' : 'qb_tg_go'))}</button>
        ${w ? `<button type="button" class="btn sm ghost danger" id="aiTagClr" data-n="${w}">${esc(t('qb_ai_cancel'))}</button>` : ''}</div></div>`; })() : '';
  const R = AI.rates, rateRow = R && R.length ? (() => {
    const sum = (k) => R.reduce((a, r) => a + r[k], 0), on = R[0].on_, w = sum('waiting'), done = sum('ai') + sum('better'), all = sum('total'), p = all ? Math.round(100 * done / all) : 0;
    const e = sum('easy'), m = sum('medium'), h = sum('hard'), n = e + m + h, pc = (x) => n ? Math.round(100 * x / n) : 0;
    return `<div class="qb-ai-qm qb-ai-rateq"><div class="qb-row"><span><b>${icon('chart', 15)} ${esc(t('qb_rt_title'))}</b>
        <small class="muted">${esc(t('qb_rt_line', { m: R[0].model, w, d: done, a: all, f: sum('failed') }))} · <span class="qb-tg-st ${on ? 'on' : ''}">${esc(t(on ? 'qb_tg_on' : 'qb_tg_off'))}</span></small>
        ${n ? `<small class="muted">${esc(t('qb_rt_mix', { e: pc(e), m: pc(m), h: pc(h) }))}</small>` : ''}
        <i class="qb-sp-bar" aria-hidden="true"><i style="width:${p}%"></i></i></span><b class="qb-ai-pct">${p}%</b></div>
      ${!on && w ? `<p class="small qb-tg-hint">${esc(t('qb_tg_hint'))}</p>` : ''}
      <div class="qb-a"><button type="button" class="btn sm${on ? ' ghost' : ''}" id="aiRateOn">${esc(t(on ? 'qb_tg_stop' : 'qb_tg_go'))}</button>
        ${w ? `<button type="button" class="btn sm ghost danger" id="aiRateClr" data-n="${w}">${esc(t('qb_ai_cancel'))}</button>` : ''}</div></div>`; })() : '';
  const au = o.auto || null;
  const auto = au ? `<div class="qb-ai-auto${au.model ? ' on' : ''}"><span><b>${icon(au.model ? 'check' : 'clock', 15)} ${esc(t(au.model ? 'qb_ai_auto_on' : 'qb_ai_auto_off'))}</b>
      ${au.model ? `<small class="muted">${esc(au.model)} · ${esc(t('qb_ai_auto_day', { n: au.day || 0 }))}</small>` : `<small class="muted">${esc(t('qb_ai_auto_hint'))}</small>`}
      ${'digest' in au ? `<small class="muted">${icon('bell', 13)} ${esc(t(au.digest ? 'qb_ai_dg_is' : 'qb_ai_dg_no'))}</small>` : ''}
      ${'watch' in au ? `<small class="muted">${icon('bell', 13)} ${esc(t(au.watch ? 'qb_ai_w_is' : 'qb_ai_w_no'))}</small>` : ''}
      ${'retry' in au ? `<small class="muted">${icon('clock', 13)} ${esc(au.retry ? t('qb_ai_rt_is', { n: au.retry_day || 0 }) : t('qb_ai_rt_no'))}</small>` : ''}
      ${'judge' in au ? `<small class="muted">${esc(au.judge ? t('qb_ai_jd_is', { m: au.judge, n: au.judge_wait || 0 }) : t('qb_ai_jd_no'))}</small>` : ''}</span>
      <button type="button" class="btn sm ghost" id="aiAuto">${esc(t('qb_ai_settings'))}</button></div>` : '';
  const eta = left && perH ? `<p class="muted small qb-ai-eta">${esc(t('qb_ai_eta', { n: perH, h: Math.max(1, Math.round(left / perH)) }))}</p>` : '';
  const subj = S.length ? `<div class="qb-ai-scroll"><table class="qb-ai-t"><thead><tr><th>${esc(t('qb_subject'))}</th><th>${esc(t('qb_ai_k_agree'))}</th><th>${esc(t('qb_ai_k_differ'))}</th><th>${esc(t('qb_ai_k_none'))}</th><th>${esc(t('qb_ai_k_open'))}</th><th>${esc(t('qb_ai_k_cleared'))}</th><th>${esc(t('qb_ai_fixed'))}</th><th>${esc(t('qb_ai_secs'))}</th></tr></thead><tbody>
      ${S.map(s => `<tr><td>${esc(sName(s.subject))}</td><td>${s.agree}</td><td class="${s.differ ? 'bad' : ''}">${s.differ}</td><td>${s.none}</td><td>${s.open}</td><td>${s.cleared ?? '—'}</td><td>${s.fixed}</td><td>${s.secs ?? '—'}</td></tr>`).join('')}</tbody></table></div>` : `<p class="muted">${esc(t('qb_ai_nor'))}</p>`;
  return `<div class="qb-ai-grid"><section class="card"><div class="qb-ai-h"><h2>${esc(t('qb_ai_machines'))}</h2><button type="button" class="btn sm ghost" id="aiAddW">${icon('plus', 15)} ${esc(t('qb_ai_addw'))}</button></div>${machines}</section>
    <section class="card"><div class="qb-ai-h"><h2>${esc(t('qb_ai_queue'))}</h2><button type="button" class="btn sm" id="aiAddQ">${icon('plus', 15)} ${esc(t('qb_ai_addq'))}</button></div>${auto}${tagRow}${rateRow}${queue}${eta}<div id="aiUp"></div></section></div>
    <section class="card"><div class="qb-ai-h"><h2>${esc(t('qb_ai_results'))}</h2>${typeof AIX !== 'undefined' ? `<button type="button" class="btn sm ghost" id="aiRm">${icon('trash', 15)} ${esc(t('qb_ax_rm_open'))}</button>` : ''}</div>${subj}</section>${typeof AIS !== 'undefined' ? AIS.html() : ''}`;
}
const aiModels = () => [...new Set((AI.o?.workers || []).filter(w => w.active).flatMap(w => (w.info?.models || []).map(m => m.name)).concat((AI.o?.queue || []).map(q => q.model)))];
const aiDo = async (fn, args, msg) => { try { const r = await rpc(fn, args); toast(msg ? t(msg, { n: r }) : t('saved')); await viewAi(); return r; } catch (e) { toast(errText(e), 'err'); } };
function aiAdminWire(v) {
  $('aiAddW').onclick = () => aiAddWorker('');
  $('aiAddQ').onclick = aiQueueDlg;
  if ($('aiTagOn')) $('aiTagOn').onclick = () => aiDo('qb_tag_pause', { p_on: !AI.tags[0].on_ });
  if ($('aiTagClr')) $('aiTagClr').onclick = async () => { if (await ask(t('qb_ai_tag_clr_q', { n: (+$('aiTagClr').dataset.n).toLocaleString() }), { danger: true })) aiDo('qb_tag_clear', {}, 'qb_ai_tag_cleared'); };
  if ($('aiRateOn')) $('aiRateOn').onclick = () => aiDo('qb_rate_pause', { p_on: !AI.rates[0].on_ });
  if ($('aiRateClr')) $('aiRateClr').onclick = async () => { if (await ask(t('qb_rt_clr_q', { n: (+$('aiRateClr').dataset.n).toLocaleString() }), { danger: true })) aiDo('qb_rate_clear', {}, 'qb_ai_tag_cleared'); };
  if ($('aiAuto')) $('aiAuto').onclick = aiAutoDlg;
  v.querySelectorAll('[data-wa]').forEach(b => { b.onclick = async () => {
    const name = b.closest('[data-w]').dataset.w, w = AI.o.workers.find(x => x.name === name), a = b.dataset.wa;
    if (a === 'pause') return aiDo('qb_ai_worker_set', { p_name: name, p_paused: !w.paused, p_settings: null });
    if (a === 'restart') return aiDo('qb_ai_command', { p_worker: name, p_cmd: 'restart', p_arg: null }, 'qb_ai_sent');
    if (a === 'code') return aiAddWorker(name);
    if (a === 'off') { if (await ask(t('qb_ai_off_q', { w: name }), { danger: true })) aiDo('qb_ai_worker_off', { p_name: name }); return; }
    if (a === 'set') { const s = w.settings || {};
      return dlg(`<h2>${esc(t('qb_ai_settings'))} · ${esc(name)}</h2><div class="qb-f2 even">
        <label>${esc(t('qb_ai_s_par'))}<input name="workers" type="number" min="1" max="8" value="${s.workers || ''}" placeholder="3"></label>
        <label>${esc(t('qb_ai_s_hours'))}<input name="hours" value="${esc(s.hours || '')}" placeholder="18-07"></label>
        <label>${esc(t('qb_ai_s_batch'))}<input name="claim_batch" type="number" min="1" max="2000" value="${s.claim_batch || ''}" placeholder="30"></label>
        <label>${esc(t('qb_ai_s_lease'))}<input name="lease_hours" type="number" min="1" max="72" value="${s.lease_hours || ''}" placeholder="6"></label></div>
        <label>${esc(t('qb_ax_ctx'))}<select name="num_ctx">${[['', t('qb_ax_ctx_def')], ...[8192, 12288, 16384, 20480, 24576, 32768].map(n => [n, n.toLocaleString() + (n === 20480 ? ' · ' + t('qb_ax_ctx_rec') : '')])].map(([v, l]) => `<option value="${v}"${String(s.num_ctx || '') === String(v) ? ' selected' : ''}>${esc(l)}</option>`).join('')}</select></label>
        <p class="muted small">${esc(t('qb_ax_ctx_p'))}</p>
        <div class="qb-f2 even"><label>${esc(t('qb_ai_mix'))}<select name="mix">${['both', 'tag', 'check'].map(k => `<option value="${k}"${(s.mix || 'both') === k ? ' selected' : ''}>${esc(t('qb_ai_mix_' + k))}</option>`).join('')}</select></label>
          <label>${esc(t('qb_ai_mix_n'))}<input name="mix_n" type="number" min="1" max="200" value="${s.mix_n || ''}" placeholder="20"></label></div>
        <p class="muted small">${esc(t('qb_ai_mix_p'))}</p>
        <p class="muted small">${esc(t('qb_ai_s_note'))}</p>`, async (f) => {
        const h = f.hours.value.trim(); if (h && !/^([01]\d|2[0-3])-([01]\d|2[0-3])$/.test(h)) throw t('qb_ai_e_hours');
        await rpc('qb_ai_worker_set', { p_name: name, p_paused: null, p_settings: { workers: f.workers.value || null, hours: h || null, claim_batch: f.claim_batch.value || null, lease_hours: f.lease_hours.value || null, num_ctx: f.num_ctx.value || null, mix: f.mix.value === 'both' ? null : f.mix.value, mix_n: f.mix_n.value || null } }); }); }
    if (a === 'model') { const have = (w.info?.models || []).map(m => m.name);
      return dlg(`<h2>${esc(t('qb_ai_models'))} · ${esc(name)}</h2><p class="muted small">${esc(t('qb_ai_m_note'))}</p>
        <label>${esc(t('qb_ai_m_pull'))}<input name="pull" placeholder="qwen3.5:9b"></label>
        ${have.length ? `<label>${esc(t('qb_ai_m_remove'))}<select name="rm"><option value="">—</option>${have.map(m => `<option>${esc(m)}</option>`).join('')}</select></label>` : ''}`, async (f) => {
        const p = f.pull.value.trim(), r = f.rm?.value || '';
        if ((!p && !r) || (p && !/^[A-Za-z0-9._:/-]{1,80}$/.test(p))) throw t('qb_e_fields');
        if (p) await rpc('qb_ai_command', { p_worker: name, p_cmd: 'pull', p_arg: p });
        if (r) await rpc('qb_ai_command', { p_worker: name, p_cmd: 'remove', p_arg: r }); }); }
  }; });
  v.querySelectorAll('[data-qa]').forEach(b => { b.onclick = async () => {
    const m = b.closest('[data-m]').dataset.m, a = b.dataset.qa;
    if (a === 'failed') return aiDo('qb_ai_retry', { p_kind: 'failed', p_model: m, p_max_tokens: null }, 'qb_ai_n_back');
    if (a === 'cancel') { if (await ask(t('qb_ai_cancel_q', { m }), { danger: true })) aiDo('qb_ai_cancel', { p_model: m }, 'qb_ai_n_gone'); return; }
    dlg(`<h2>${esc(t('qb_ai_retry_none'))} · ${esc(m)}</h2><p class="muted small">${esc(t('qb_ai_retry_p'))}</p>
      <label>${esc(t('qb_ai_tokens'))}<input name="tok" type="number" min="1000" max="32000" step="1000" value="20000"></label>`,
      async (f) => { const n = await rpc('qb_ai_retry', { p_kind: 'none', p_model: m, p_max_tokens: +f.tok.value || 20000 }); setTimeout(() => toast(t('qb_ai_n_back', { n })), 50); });
  }; });
}
function aiAddWorker(name) {
  dlg(`<h2>${esc(t(name ? 'qb_ai_newcode' : 'qb_ai_addw'))}</h2><p class="muted small">${esc(t('qb_ai_addw_p'))}</p>
    <label>${esc(t('qb_ai_wname'))}<input name="n" required value="${esc(name)}" placeholder="school-pc"${name ? ' readonly' : ''}></label>`, async (f) => {
    const n = f.n.value.trim().toLowerCase(); if (!/^[a-z0-9-]{2,30}$/.test(n)) throw t('qb_ai_e_name');
    const r = await rpc('qb_ai_worker_add', { p_name: n });
    const d = document.createElement('dialog'); d.className = 'qb-dlg';
    d.innerHTML = `<h2>${esc(t('qb_ai_code_h', { w: r.name }))}</h2><p class="qb-ai-code" id="aiCode">${esc(r.code)}</p>
      <ol class="qb-ai-steps small"><li>${esc(t('qb_ai_step1'))} <a href="${AI_SRC}" target="_blank" rel="noopener">GitHub</a></li>
        <li>${esc(t('qb_ai_step2'))}<pre>python3 qb_bridge.py --setup ${esc(r.code)}</pre></li><li>${esc(t('qb_ai_step3'))}</li></ol><p class="small qb-ai-phone">${esc(t('qb_ai_phone_step'))}</p>
      <p class="muted small">${esc(t('qb_ai_code_until', { d: fmtDateTime(r.until) }))}</p>
      <div class="dlg-actions"><button type="button" class="btn" data-close>${esc(t('qb_ai_done'))}</button></div>`;
    document.body.appendChild(d); d.addEventListener('close', () => d.remove()); d.querySelector('[data-close]').onclick = () => d.close(); setTimeout(() => d.showModal(), 0);
  });
}
function aiAutoDlg() {
  const au = AI.o?.auto || {}, models = aiModels();
  dlg(`<h2>${esc(t('qb_ai_auto'))}</h2><p class="muted small">${esc(t('qb_ai_auto_p'))}</p>
    <label class="qb-ai-cb"><input type="checkbox" name="on"${au.model ? ' checked' : ''}> ${esc(t('qb_ai_auto_onb'))}</label>
    <div class="qb-f2 even"><label>${esc(t('qb_ai_model'))}<input name="model" list="aiML2" value="${esc(au.model || models[0] || '')}" placeholder="qwen3.5:9b"><datalist id="aiML2">${models.map(m => `<option value="${esc(m)}">`).join('')}</datalist></label>
      <label>${esc(t('qb_ai_tokens'))}<input name="tok" type="number" min="1000" max="32000" step="1000" value="${au.tokens || 12000}"></label></div>
    ${'digest' in au ? `<h3 class="qb-ai-h3">${esc(t('qb_ai_dg'))}</h3><p class="muted small">${esc(t('qb_ai_dg_p'))}</p>
      <label class="qb-ai-cb"><input type="checkbox" name="dg"${au.digest ? ' checked' : ''}> ${esc(t('qb_ai_dg_on'))}</label>` : ''}
    ${'watch' in au ? `<h3 class="qb-ai-h3">${esc(t('qb_ai_w'))}</h3><p class="muted small">${esc(t('qb_ai_w_p'))}</p>
      <label class="qb-ai-cb"><input type="checkbox" name="wt"${au.watch ? ' checked' : ''}> ${esc(t('qb_ai_w_on'))}</label>` : ''}
    ${'retry' in au ? `<h3 class="qb-ai-h3">${esc(t('qb_ai_rt'))}</h3><p class="muted small">${esc(t('qb_ai_rt_p'))}</p>
      <label class="qb-ai-cb"><input type="checkbox" name="rt"${au.retry ? ' checked' : ''}> ${esc(t('qb_ai_rt_on'))}</label>` : ''}
    ${'judge' in au ? `<h3 class="qb-ai-h3">${esc(t('qb_ai_jd'))}</h3><p class="muted small">${esc(t('qb_ai_jd_p'))}</p>
      <label class="qb-ai-cb"><input type="checkbox" name="jd"${au.judge ? ' checked' : ''}> ${esc(t('qb_ai_jd_on'))}</label>
      <div class="qb-f2 even"><label>${esc(t('qb_ai_model'))}<input name="jm" list="aiML3" value="${esc(au.judge || models.find(x => x !== au.model) || '')}" placeholder="phi4-reasoning:latest"><datalist id="aiML3">${models.map(m => `<option value="${esc(m)}">`).join('')}</datalist></label>
        <label>${esc(t('qb_ai_tokens'))}<input name="jt" type="number" min="1000" max="32000" step="1000" value="${au.judge_tokens || 16000}"></label></div>
      <label class="qb-ai-cb"><input type="checkbox" name="jb"${au.judge ? '' : ' checked'}> ${esc(t('qb_ai_jd_back'))}</label>` : ''}`, async (f) => {
    const on = f.on.checked, m = f.model.value.trim();
    if (on && !/^[A-Za-z0-9._:/-]{1,80}$/.test(m)) throw t('qb_e_fields');
    await rpc('qb_ai_auto_set', { p_model: on ? m : null, p_tokens: +f.tok.value || 12000 });
    if (f.dg && f.dg.checked !== !!au.digest) await rpc('qb_ai_digest_set', { p_on: f.dg.checked });
    if (f.wt && f.wt.checked !== !!au.watch) await rpc('qb_ai_watch_set', { p_on: f.wt.checked });
    if (f.rt && f.rt.checked !== !!au.retry) await rpc('qb_ai_retry_set', { p_on: f.rt.checked });
    if (f.jd) {
      const jm = f.jm.value.trim();
      if (f.jd.checked && (!/^[A-Za-z0-9._:/-]{1,80}$/.test(jm) || jm.startsWith('web:'))) throw t('qb_e_fields');
      if (f.jd.checked && on && jm === m) throw t('qb_ai_e_same');
      const want = f.jd.checked ? jm : null, tk = +f.jt.value || 16000;
      if (want !== (au.judge || null) || tk !== (au.judge_tokens || 16000) || (want && f.jb.checked)) {
        const r = await rpc('qb_ai_judge_set', { p_model: want, p_tokens: tk, p_backlog: !!(want && f.jb.checked) });
        if (r?.queued) setTimeout(() => toast(t('qb_ai_jd_n', { n: r.queued })), 50);
      }
    }
  });
}
function aiQueueDlg() {
  const bank = AI.o?.bank || {}, models = aiModels(), all = ['ma', 'fiz', 'kim', 'bio', 'en', 'tar', 'geo', 'ona', 'uzb', 'rus', 'huq'].filter(s => bank[s]);
  const TG = !!AI.tags, RT = !!AI.rates;
  const d0 = dlg(`<h2>${esc(t('qb_ai_addq'))}</h2>
    ${TG ? `<fieldset class="qb-ai-kind"><legend>${esc(t('qb_ai_kind'))}</legend>
      <label class="qb-ai-cb"><input type="radio" name="kind" value="check" checked> <span><b>${esc(t('qb_ai_kind_check'))}</b><small class="muted">${esc(t('qb_ai_kind_check_p'))}</small></span></label>
      <label class="qb-ai-cb"><input type="radio" name="kind" value="tag"> <span><b>${esc(t('qb_ai_kind_tag'))}</b><small class="muted">${esc(t('qb_ai_kind_tag_p'))}</small></span></label>
      ${RT ? `<label class="qb-ai-cb"><input type="radio" name="kind" value="rate"> <span><b>${esc(t('qb_rt_kind'))}</b><small class="muted">${esc(t('qb_rt_kind_p'))}</small></span></label>` : ''}</fieldset>` : ''}
    <div class="qb-ai-only-check"><p class="muted small">${esc(t('qb_ai_addq_p'))}</p>
    <label>${esc(t('qb_ai_model'))}<input name="model" list="aiML" required value="${esc(models[0] || '')}" placeholder="qwen3.5:9b"><datalist id="aiML">${models.map(m => `<option value="${esc(m)}">`).join('')}</datalist></label>
    </div><fieldset class="qb-ai-sj"><legend>${esc(t('qb_subject'))}</legend>${all.map(s => `<label class="qb-ai-cb"><input type="checkbox" name="sj" value="${s}"${s === 'ma' ? ' checked' : ''}> ${esc(sName(s))} <small class="muted">${bank[s]}</small></label>`).join('') || `<p class="muted">${esc(t('qb_ai_nor'))}</p>`}</fieldset>
    <div class="qb-ai-only-tag" hidden><label>${esc(t('qb_ai_howmany'))}<select name="tn">${[200, 1000, 5000].map(n => `<option value="${n}">${n.toLocaleString()}</option>`).join('')}<option value="">${esc(t('qb_tg_nall'))}</option></select></label>
      <p class="muted small qb-ai-only-tagn">${esc(t('qb_ai_kind_tag_note'))}</p><p class="muted small qb-ai-only-raten" hidden>${esc(t('qb_rt_note'))}</p></div>
    <div class="qb-ai-only-check"><div class="qb-f2 even"><label>${esc(t('qb_ai_which'))}<select name="st"><option value="ok">${esc(t('qb_ai_w_ok'))}</option><option value="draft">${esc(t('qb_ai_w_draft'))}</option><option value="both">${esc(t('qb_ai_w_both'))}</option></select></label>
      <label>${esc(t('qb_lang'))}<select name="lang"><option value="">${esc(t('qb_l_all'))}</option>${['kaa', 'uz', 'ru', 'en'].map(l => `<option value="${l}">${esc(lName(l))}</option>`).join('')}</select></label>
      <label>${esc(t('qb_ai_howmany'))}<input name="n" type="number" min="1" max="25000" value="300"></label>
      <label>${esc(t('qb_ai_tokens'))}<input name="tok" type="number" min="1000" max="32000" step="1000" value="12000"></label></div>
    <label class="qb-ai-cb"><input type="checkbox" name="redo"> ${esc(t('qb_ai_redo'))}</label>
    <p class="muted small">${esc(t('qb_ai_addq_note'))} ${esc(t('qb_ai_web_note'))}</p></div>`, async (f, d) => {
    const sj = [...d.querySelectorAll('input[name=sj]:checked')].map(x => x.value), m = f.model.value.trim();
    if (RT && f.kind.value === 'rate') {                     // difficulty: qb_rate_add per subject, then switch the rating queue on
      if (!sj.length) throw t('qb_e_fields');
      const n = f.tn.value ? +f.tn.value : null, each = n ? Math.max(1, Math.ceil(n / sj.length)) : null;
      let q = 0, l = 0;
      for (const s of sj) { const r = await rpc('qb_rate_add', { p_subject: s, p_n: each }); q += r.queued; l += r.left; }
      await rpc('qb_rate_pause', { p_on: true });
      setTimeout(() => toast(t('qb_rt_added', { n: q, l })), 50);
      return;
    }
    if (TG && f.kind.value === 'tag') {                      // topic tagging: qb_tag_add per subject, then switch the tag queue on
      if (!sj.length) throw t('qb_e_fields');
      const n = f.tn.value ? +f.tn.value : null, each = n ? Math.max(1, Math.ceil(n / sj.length)) : null;
      let q = 0, a = 0;
      for (const s of sj) { const r = await rpc('qb_tag_add', { p_subject: s, p_n: each }); q += r.queued; a += r.auto; }
      await rpc('qb_tag_pause', { p_on: true });
      setTimeout(() => toast(t('qb_ai_tag_added', { n: q, a })), 50);
      return;
    }
    if (!sj.length || !/^[A-Za-z0-9._:/-]{1,80}$/.test(m)) throw t('qb_e_fields');
    const st = f.st.value === 'both' ? ['ok', 'draft'] : [f.st.value];
    const n = await rpc('qb_ai_queue', { p_model: m, p_subjects: sj, p_status: st, p_lang: f.lang.value || null, p_limit: +f.n.value || 300, p_max_tokens: +f.tok.value || 12000, p_redo: f.redo.checked });
    if (typeof AQX !== 'undefined') AQX.remember(f, d);   // bank-ai-addq.js: the same choices next time
    setTimeout(() => toast(t('qb_ai_n_added', { n })), 50);
  });
  const flip = () => { const kd = TG ? d0.querySelector('input[name=kind]:checked').value : 'check', tag = kd === 'tag' || kd === 'rate';
    d0.querySelector('.qb-ai-only-tagn').hidden = kd === 'rate'; d0.querySelector('.qb-ai-only-raten').hidden = kd !== 'rate';
    d0.querySelectorAll('.qb-ai-only-check').forEach(x => { x.hidden = tag; x.querySelectorAll('input,select').forEach(i => { i.disabled = tag; }); });
    d0.querySelectorAll('.qb-ai-only-tag').forEach(x => { x.hidden = !tag; }); };
  d0.querySelectorAll('input[name=kind]').forEach(r => { r.onchange = flip; });
  if (typeof AQX !== 'undefined') AQX.wire(d0);            // bank-ai-addq.js: who has the model, install, time, last choices
}
function aiOthers(r) {
  const o = (r.others || []).map(x => {
    const v = x.old ? 'qb_ai_jd_old' : x.ok ? 'qb_ai_jd_agree' : x.a == null ? 'qb_ai_jd_none' : 'qb_ai_jd_differ';
    return `<li class="${x.ok ? 'ok' : x.old ? '' : 'bad'}"><b>${esc(t('qb_ai_jd_says', { m: x.model, a: x.a == null ? '—' : (LET[x.a] || '?') }))}</b> · ${esc(t(v))}
      ${x.reply ? `<details class="qb-ai-r"><summary>${esc(t('qb_ai_reason'))}</summary><pre>${esc(x.reply)}</pre></details>` : ''}</li>`; }).join('');
  return (r.pending ? `<p class="small qb-ai-wait">${icon('clock', 14)} ${esc(t('qb_ai_jd_wait'))}</p>` : '') + (o ? `<ul class="qb-ai-oth small">${o}</ul>` : '');
}
function aiCard(r) {
  const changed = r.answer_now !== r.bank_answer, mine = r.model_answer == null ? t('qb_ai_noans', { n: r.tokens || 0 }) : t('qb_ai_pick', { a: LET[r.model_answer] || '?' });
  const act = r.review ? `<div class="qb-a"><span class="badge qb-st ${r.review === 'fix' ? 'fix' : 'ok'}">${esc(t('qb_ai_rv_' + r.review))}</span><button type="button" class="btn sm ghost" data-rv="undo">${esc(t('qb_ai_undo'))}</button></div>`
    : r.agrees === true ? '' : `<textarea class="qb-ai-note" rows="2" maxlength="400" aria-label="${esc(t('qb_sp_note_ph'))}" placeholder="${esc(t('qb_sp_note_ph'))}"></textarea>
       <div class="qb-a"><button type="button" class="btn sm ghost" data-rv="ok">${esc(t('qb_ai_rv_okb'))}</button><button type="button" class="btn sm danger" data-rv="fix">${esc(t('qb_ai_rv_fixb'))}</button></div>`;
  return `<article class="card qb-q qb-ai-c" data-id="${r.id}" data-model="${esc(r.model)}"><p class="qb-meta"><b class="qb-one">${esc(sName(r.subject))}</b><b class="qb-id">№ ${r.id}</b><span class="qb-tag">${r.pos}. ${esc(r.topic)}</span>
      <span class="muted small">${esc(lName(r.lang))} · ${esc(r.model)}${ADMIN ? ` · ${esc(r.worker || '')}` : ''} · ${r.seconds ?? '—'} s · ${esc(fmtDateTime(r.checked_at))}</span>${r.status !== 'ok' ? `<span class="badge qb-st ${r.status}">${esc(t('qb_' + r.status))}</span>` : ''}</p>
    <p class="qb-p">${text(r.prompt)}</p>${r.image ? `<img class="qb-img" src="${esc(r.image)}" alt="">` : ''}
    <ol class="qb-o">${(r.options || []).map((o, i) => `<li class="${i === r.bank_answer ? 'ok' : i === r.model_answer ? 'qb-sp-me' : ''}"><b>${LET[i] || i + 1}</b><span>${QM.html(o)}</span></li>`).join('')}</ol>
    <p class="small">${esc(t('qb_ai_key', { a: LET[r.bank_answer] || '—' }))} · ${esc(mine)}</p>
    ${aiOthers(r)}
    ${changed ? `<p class="qb-fixn">${icon('alert', 15)} ${esc(t('qb_ai_changed', { a: LET[r.answer_now] || '—' }))}</p>` : ''}
    ${r.note && r.status === 'fix' ? `<p class="small muted">${esc(r.note)}</p>` : ''}
    ${r.reply ? `<details class="qb-ai-r"><summary>${esc(t('qb_ai_reason'))}</summary><pre>${esc(r.reply)}</pre></details>` : ''}${act}</article>`;
}
function aiList() {
  const el = $('aiList'); if (!el) return;
  if (AI.kind === 'text') return AIT.render(el, AI.rows, AI.subject);
  el.innerHTML = AI.rows.length ? AI.rows.map(aiCard).join('') + (AI.more ? `<p class="qb-center"><button type="button" class="btn sm ghost" id="aiMore">${esc(t('qb_ai_more'))}</button></p>` : '')
    : `<div class="card">${emptyState('check', t(AI.kind === 'open' ? 'qb_ai_empty_open' : 'qb_ai_empty'))}</div>`;
  const m = $('aiMore');
  if (m) m.onclick = async () => { m.disabled = true;
    try { const more = await rpc('qb_ai_list', { p_kind: AI.kind, p_subject: AI.subject || null, p_limit: 30, p_offset: AI.off });
      AI.rows = AI.rows.concat(more); AI.off += more.length; AI.more = more.length >= 30; aiList(); } catch (e) { toast(errText(e), 'err'); m.disabled = false; } };
  el.querySelectorAll('[data-rv]').forEach(b => { b.onclick = async () => {
    const c = b.closest('.qb-ai-c'), id = +c.dataset.id, model = c.dataset.model, a = b.dataset.rv, note = c.querySelector('.qb-ai-note')?.value.trim() || null;
    c.querySelectorAll('button').forEach(x => { x.disabled = true; });
    try { const r = await rpc('qb_ai_review', { p_id: id, p_model: model, p_action: a, p_note: note });
      AI.rows.filter(x => x.id === id && (x.model === model || a === 'undo' || x.agrees !== true)).forEach(x => { x.review = r.review; if (a === 'fix') x.status = 'fix'; });
      toast(t(a === 'fix' ? 'qb_sp_tofix' : 'saved'));
      if ((AI.kind === 'open' || AI.kind === 'cleared') && a !== 'undo') { const n = AI.rows.length; AI.rows = AI.rows.filter(x => x.id !== id); AI.off = Math.max(0, AI.off - (n - AI.rows.length)); }
      aiList();
    } catch (e) { toast(errText(e), 'err'); c.querySelectorAll('button').forEach(x => { x.disabled = false; }); } }; });
  hydrateIcons(el);
}
