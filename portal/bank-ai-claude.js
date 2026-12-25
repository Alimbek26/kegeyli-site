// "Difficulty by Claude" card on bank.html#ai (admins only; sql/172 + 173, Edge Function qb-rate-claude). Loaded AFTER bank-ai.js,
// BEFORE bank.js; uses their helpers ($, rpc, esc, t, ask, toast, errText, icon, dlg, sName). Like the chat card it is ONE element made
// once and moved into #aclSlot after every redraw of the tab, and it reloads itself: every 15 s while work is running, every 60 s
// otherwise, only while it is on the page. The page never talks to the Anthropic API or sees the key: it only calls
// qb_rcl_panel / qb_rcl_start / qb_rcl_stop / qb_rcl_refresh. Prices come from the database (qb_rcl_price); the cost and time in the
// dialog are estimates from the tokens of finished batches (TOK until there are some). Labels qb_acl_* (bank-i18n.js), styles qb-acl- (bank.css).
const ACL = {
  el: null, d: null, err: null, timer: 0,
  TOK: { in: 510, out: 200 },                      // tokens per question before any batch has finished (test of 20 Dec 2026)
  MODELS: ['claude-haiku-5-5', 'claude-sonnet-5-5'],
  slot() { return '<div id="aclSlot"></div>'; },
  mount() {
    const slot = $('aclSlot'); if (!slot) return;
    if (!ACL.el) ACL.build();
    slot.replaceWith(ACL.el);
    if (ACL.d || ACL.err) ACL.draw();
    if (!ACL.at || Date.now() - ACL.at > (ACL.busy() ? 15000 : 60000)) ACL.load();   // back after a while on another tab: its own timer had stopped
  },
  build() {
    const s = document.createElement('section'); s.className = 'card qb-acl'; s.id = 'aclCard'; s.setAttribute('aria-live', 'polite');
    s.innerHTML = '<div class="qb-acl-body"><p class="muted">…</p></div>';
    s.addEventListener('click', (e) => { const b = e.target.closest('[data-acl]'); if (b && !b.disabled) ACL.act(b.dataset.acl, b); });
    ACL.el = s;
  },
  async load() {
    clearTimeout(ACL.timer); ACL.at = Date.now();
    try { ACL.d = await rpc('qb_rcl_panel'); ACL.err = null; } catch (e) { ACL.err = e; }
    ACL.draw(); ACL.sched();
  },
  sched() {
    clearTimeout(ACL.timer);
    if (!ACL.el || !ACL.el.isConnected) return;
    ACL.timer = setTimeout(() => { if (ACL.el.isConnected && !document.hidden) ACL.load(); else ACL.sched(); }, ACL.busy() ? 15000 : 60000);
  },
  // ---------- numbers ----------
  sum(k) { return (ACL.d?.subj || []).reduce((a, s) => a + (s[k] || 0), 0); },
  busy() { const d = ACL.d; return !!d && (d.left_n > 0 || ACL.sum('open') > 0); },
  state() {
    const d = ACL.d; if (!d) return 'idle';
    if (ACL.busy()) return 'run';
    if (d.stop_why === 'cap') return 'cap';
    if (ACL.sum('left_n') === 0 && ACL.sum('rated') > 0) return 'done';
    return 'idle';
  },
  money(x) { x = +x || 0; return '$' + (x > 0 && x < 0.01 ? x.toFixed(4) : x.toFixed(2)); },
  num(n) { return (+n || 0).toLocaleString(); },
  pct(a, b) { return b ? Math.round(100 * a / b) : 0; },
  mName(m) { return m === 'claude-sonnet-5-5' ? 'Sonnet 5.5' : m === 'claude-haiku-5-5' ? 'Haiku 5.5' : m; },
  perQ(model) {                                     // dollars per question for this model
    const p = ACL.d?.prices?.[model]; if (!p) return 0;
    const ti = ACL.d.avg_in || ACL.TOK.in, to = ACL.d.avg_out || ACL.TOK.out;
    return (ti * p.in + to * p.out) / 1e6;
  },
  eta(n) {                                          // one portion of ≤ 5,000 every 5 minutes, then about 20 minutes for Claude
    const min = Math.ceil(n / (ACL.d?.chunk || 5000)) * 5 + 20;
    return min < 90 ? t('qb_acl_eta_min', { n: min }) : t('qb_acl_eta_h', { n: Math.round(min / 6) / 10 });
  },
  when(ts) { try { return new Date(ts).toLocaleString([], { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' }); } catch (e) { return ''; } },
  lastErr() {                                       // the last send from the timer, if it went wrong
    const l = ACL.d?.last; if (!l) return '';
    let body = {}; try { body = JSON.parse(l.body || '{}'); } catch (e) {}
    if (l.err) return l.err;
    if (l.code && l.code !== 200) return body.error || body.reason || ('HTTP ' + l.code);
    if (body.ok === false) return body.error || body.reason || '?';
    return '';
  },
  // ---------- drawing ----------
  draw() {
    if (!ACL.el) return;
    const body = ACL.el.querySelector('.qb-acl-body');
    if (ACL.err && !ACL.d) { body.innerHTML = `${ACL.head('idle')}<p class="qb-acl-warn">${icon('alert', 16)} ${esc(errText(ACL.err))}</p>`; hydrateIcons(body); return; }
    if (!ACL.d) return;
    const d = ACL.d, st = ACL.state();
    const rated = ACL.sum('rated'), open = ACL.sum('open'), left = ACL.sum('left_n'), all = rated + open + left;
    const e = ACL.sum('e'), m = ACL.sum('m'), h = ACL.sum('h'), lv = e + m + h;
    const capPct = Math.min(100, ACL.pct(d.spent, d.cap));
    const err = ACL.lastErr();
    body.innerHTML = `${ACL.head(st)}
      ${st === 'cap' ? `<p class="qb-acl-warn">${icon('alert', 16)} ${esc(t('qb_acl_cap_hit', { c: ACL.money(d.cap) }))}</p>` : ''}
      ${err && st === 'run' ? `<p class="qb-acl-warn">${icon('alert', 16)} ${esc(t('qb_acl_last_err', { e: err }))}</p>` : ''}
      <div class="qb-acl-tiles">
        ${ACL.tile('check', 'qb_acl_t_rated', ACL.num(rated), t('qb_acl_of', { n: ACL.num(all) }), 'ok')}
        ${ACL.tile('clock', 'qb_acl_t_open', ACL.num(open), d.left_n ? t('qb_acl_queue', { n: ACL.num(d.left_n) }) : '', open ? 'run' : '')}
        ${ACL.tile('layers', 'qb_acl_t_left', ACL.num(left), lv ? '' : t('qb_acl_left_p'), '')}
        <div class="qb-acl-tile"><span class="qb-acl-tl">${icon('chart', 14)} ${esc(t('qb_acl_t_spent'))}</span><b>${esc(ACL.money(d.spent))}</b>
          <small class="muted">${esc(t('qb_acl_cap_of', { c: ACL.money(d.cap) }))}</small>
          <i class="qb-acl-cap${capPct >= 90 ? ' hot' : ''}" role="progressbar" aria-valuenow="${capPct}" aria-valuemin="0" aria-valuemax="100"><i style="width:${capPct}%"></i></i></div>
      </div>
      <div class="qb-acl-prog" role="img" aria-label="${esc(t('qb_acl_t_rated'))} ${ACL.pct(rated, all)}%">
        <i class="r" style="width:${ACL.pct(rated, all)}%"></i><i class="o" style="width:${ACL.pct(open, all)}%"></i></div>
      <p class="qb-acl-legend"><span><i class="r"></i>${esc(t('qb_acl_t_rated'))} ${ACL.pct(rated, all)}%</span><span><i class="o"></i>${esc(t('qb_acl_t_open'))}</span><span><i class="l"></i>${esc(t('qb_acl_t_left'))}</span></p>
      ${lv ? ACL.mix(e, m, h, lv) : ''}
      <div class="qb-acl-act">
        <button type="button" class="btn" data-acl="go"${left ? '' : ' disabled'}>${icon('play', 15)} ${esc(t('qb_acl_go'))}</button>
        ${d.left_n ? `<button type="button" class="btn ghost" data-acl="stop">${esc(t('qb_acl_stop'))}</button>` : ''}
        ${open ? `<button type="button" class="btn ghost danger" data-acl="cancel">${esc(t('qb_acl_cancel'))}</button>` : ''}
        <button type="button" class="btn ghost" data-acl="refresh" aria-label="${esc(t('qb_acl_refresh'))}" title="${esc(t('qb_acl_refresh'))}"><svg class="qb-acl-rf" viewBox="0 0 24 24" width="15" height="15" aria-hidden="true"><path d="M21 12a9 9 0 1 1-2.6-6.4M21 4v5h-5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg> <span>${esc(t('qb_acl_refresh'))}</span></button>
      </div>
      ${ACL.subjects()}
      ${ACL.batches()}
      <p class="muted small qb-acl-foot">${icon('lock', 13)} ${esc(t('qb_acl_key_note'))}</p>`;
    hydrateIcons(body);
  },
  head(st) {
    const d = ACL.d;
    return `<div class="qb-acl-h"><span class="qb-acl-logo" aria-hidden="true"><svg viewBox="0 0 24 24" width="22" height="22"><path d="M12 2.5l2.2 6.3 6.3 2.2-6.3 2.2L12 19.5l-2.2-6.3L3.5 11l6.3-2.2z" fill="currentColor"/></svg></span>
      <div class="qb-acl-ht"><h2>${esc(t('qb_acl_title'))}</h2><p class="muted small">${esc(t('qb_acl_p'))}</p></div>
      <span class="qb-acl-pill ${st}"><i></i>${esc(t('qb_acl_st_' + st))}${d && st === 'run' ? ` · ${esc(ACL.mName(d.model))}` : ''}</span></div>`;
  },
  tile(ic, k, big, small, cls) {
    return `<div class="qb-acl-tile ${cls || ''}"><span class="qb-acl-tl">${icon(ic, 14)} ${esc(t(k))}</span><b>${esc(big)}</b>${small ? `<small class="muted">${esc(small)}</small>` : ''}</div>`;
  },
  mix(e, m, h, n) {
    const pe = ACL.pct(e, n), pm = ACL.pct(m, n), ph = 100 - pe - pm;
    return `<div class="qb-acl-mix"><div class="qb-acl-mixh"><b>${esc(t('qb_acl_mix'))}</b><small class="muted">${esc(t('qb_acl_target'))}</small></div>
      <div class="qb-acl-mixbar" role="img" aria-label="${esc(t('qb_acl_easy'))} ${pe}%, ${esc(t('qb_acl_med'))} ${pm}%, ${esc(t('qb_acl_hard'))} ${ph}%">
        <i class="e" style="width:${pe}%"><span>${pe}%</span></i><i class="m" style="width:${pm}%"><span>${pm}%</span></i><i class="h" style="width:${ph}%"><span>${ph}%</span></i>
        <b class="tk" style="left:30%"></b><b class="tk" style="left:80%"></b></div>
      <p class="qb-acl-legend"><span><i class="e"></i>${esc(t('qb_acl_easy'))} ${ACL.num(e)}</span><span><i class="m"></i>${esc(t('qb_acl_med'))} ${ACL.num(m)}</span><span><i class="h"></i>${esc(t('qb_acl_hard'))} ${ACL.num(h)}</span></p></div>`;
  },
  subjects() {
    const S = (ACL.d?.subj || []).filter(s => s.rated + s.open + s.left_n > 0);
    if (!S.length) return '';
    const rows = S.map(s => {
      const all = s.rated + s.open + s.left_n, lv = s.e + s.m + s.h;
      return `<tr><td>${esc(sName(s.subject))}</td>
        <td><span class="qb-acl-mini" title="${ACL.pct(s.rated, all)}%"><i style="width:${ACL.pct(s.rated, all)}%"></i></span> <small>${ACL.num(s.rated)} / ${ACL.num(all)}</small></td>
        <td class="num">${ACL.num(s.left_n)}</td>
        <td>${lv ? `<span class="qb-acl-mini3"><i class="e" style="width:${ACL.pct(s.e, lv)}%"></i><i class="m" style="width:${ACL.pct(s.m, lv)}%"></i><i class="h" style="width:${ACL.pct(s.h, lv)}%"></i></span>` : '<small class="muted">—</small>'}</td></tr>`;
    }).join('');
    return `<details class="qb-acl-det"><summary>${esc(t('qb_acl_subj'))} <small class="muted">${S.length}</small></summary>
      <div class="qb-ai-scroll"><table class="qb-ai-t qb-acl-t no-cards"><thead><tr><th>${esc(t('qb_subject'))}</th><th>${esc(t('qb_acl_t_rated'))}</th><th>${esc(t('qb_acl_t_left'))}</th><th>${esc(t('qb_acl_mix'))}</th></tr></thead>
      <tbody>${rows}</tbody></table></div></details>`;
  },
  batches() {
    const B = ACL.d?.batches || [];
    const li = B.map(b => `<li class="${b.status}"><i class="dot" aria-hidden="true"></i>
        <span class="w">${esc(ACL.when(b.created_at))}</span>
        <span>${esc(t('qb_acl_b_q', { n: ACL.num(b.n) }))} · ${esc(ACL.mName(b.model))}</span>
        <span class="s">${b.status === 'open' ? esc(t('qb_acl_b_open')) : esc(t('qb_acl_b_done', { s: ACL.num(b.saved || 0), f: ACL.num(b.failed || 0) }))}</span>
        <b>${b.status === 'open' ? '…' : esc(ACL.money(b.cost))}</b>
        ${b.note && b.status !== 'open' && !b.saved ? `<small class="qb-acl-note">${esc(b.note)}</small>` : ''}</li>`).join('');
    return `<details class="qb-acl-det"${B.some(b => b.status === 'open') ? ' open' : ''}><summary>${esc(t('qb_acl_batches'))} <small class="muted">${B.length}</small></summary>
      ${B.length ? `<ul class="qb-acl-bl">${li}</ul>` : `<p class="muted small">${esc(t('qb_acl_b_empty'))}</p>`}</details>`;
  },
  // ---------- actions ----------
  async act(k, b) {
    try {
      if (k === 'go') return ACL.startDlg();
      if (k === 'refresh') { b.disabled = true; await rpc('qb_rcl_refresh'); setTimeout(() => ACL.load(), 4000); return ACL.load(); }
      if (k === 'stop') { await rpc('qb_rcl_stop', { p_cancel: false }); toast(t('qb_acl_stopped')); return ACL.load(); }
      if (k === 'cancel') {
        if (!(await ask(t('qb_acl_cancel_q'), { danger: true }))) return;
        await rpc('qb_rcl_stop', { p_cancel: true }); toast(t('qb_acl_cancelled')); setTimeout(() => ACL.load(), 5000); return ACL.load();
      }
    } catch (e) { toast(errText(e), 'err'); ACL.load(); }
  },
  startDlg() {
    const d = ACL.d, S = (d.subj || []).filter(s => s.left_n > 0);
    if (!S.length) return toast(t('qb_acl_d_none'));
    const cur = d.model && d.prices?.[d.model] ? d.model : ACL.MODELS[0];
    const box = dlg(`<h2>${icon('play', 18)} ${esc(t('qb_acl_d_title'))}</h2>
      <fieldset class="qb-acl-sj"><legend>${esc(t('qb_acl_d_subj'))}</legend>
        <label class="qb-acl-chip all"><input type="checkbox" name="all" checked> <span>${esc(t('qb_acl_d_all'))}</span></label>
        ${S.map(s => `<label class="qb-acl-chip"><input type="checkbox" name="sj" value="${esc(s.subject)}" checked> <span>${esc(sName(s.subject))} <small>${ACL.num(s.left_n)}</small></span></label>`).join('')}</fieldset>
      <fieldset class="qb-acl-seg"><legend>${esc(t('qb_acl_d_n'))}</legend>
        ${[500, 2000, 5000].map(n => `<label><input type="radio" name="n" value="${n}"> <span>${ACL.num(n)}</span></label>`).join('')}
        <label><input type="radio" name="n" value="" checked> <span>${esc(t('qb_acl_d_n_all'))}</span></label></fieldset>
      <fieldset class="qb-acl-models"><legend>${esc(t('qb_acl_d_model'))}</legend>
        ${ACL.MODELS.filter(m => d.prices?.[m]).map(m => { const k = m.includes('sonnet') ? 'sonnet' : 'haiku'; return `<label class="qb-acl-model"><input type="radio" name="model" value="${m}"${m === cur ? ' checked' : ''}>
          <span><b>${esc(ACL.mName(m))}${k === 'haiku' ? ` <em>${esc(t('qb_acl_rec'))}</em>` : ''}</b><small class="muted">${esc(t('qb_acl_m_' + k + '_p'))}</small>
          <small class="qb-acl-pq">${esc(t('qb_acl_per1000', { c: ACL.money(ACL.perQ(m) * 1000) }))}</small></span></label>`; }).join('')}</fieldset>
      <label class="qb-acl-capf">${esc(t('qb_acl_d_cap'))} <span class="qb-acl-usd">$<input name="cap" type="number" min="1" max="200" step="1" value="${Math.max(1, Math.round(+d.cap || 10))}"></span></label>
      <p class="muted small">${esc(t('qb_acl_d_cap_p', { s: ACL.money(d.spent) }))}</p>
      <div class="qb-acl-sum" id="aclSum" aria-live="polite"></div>`, async (f) => {
        const sj = [...box.querySelectorAll('input[name=sj]:checked')].map(x => x.value);
        if (!sj.length) throw t('qb_e_fields');
        const all = sj.length === S.length, cap = +f.cap.value;
        if (!(cap >= 1 && cap <= 200)) throw t('qb_acl_e_cap');
        if (cap <= (+d.spent || 0)) throw t('qb_acl_e_cap2', { s: ACL.money(d.spent) });
        const r = await rpc('qb_rcl_start', { p_subjects: all ? null : sj, p_n: f.n.value ? +f.n.value : null, p_model: f.model.value, p_cap: cap });
        setTimeout(() => toast(t('qb_acl_started', { n: ACL.num(r.queued) })), 60);
        setTimeout(() => ACL.load(), 5000);
      });
    box.querySelector('[data-ok]').textContent = t('qb_acl_d_ok');
    const sumUp = () => {
      const f = box.querySelector('form').elements, chosen = new Set([...box.querySelectorAll('input[name=sj]:checked')].map(x => x.value));
      const avail = S.filter(s => chosen.has(s.subject)).reduce((a, s) => a + s.left_n, 0);
      const n = Math.min(f.n.value ? +f.n.value : avail, avail), cost = n * ACL.perQ(f.model.value);
      const left = Math.max(0, (+f.cap.value || 0) - (+d.spent || 0));
      box.querySelector('#aclSum').innerHTML = n ? `<b>${esc(t('qb_acl_d_sum', { n: ACL.num(n), c: ACL.money(cost), h: ACL.eta(n) }))}</b>
        ${cost > left ? `<small class="qb-acl-warn">${esc(t('qb_acl_d_over', { c: ACL.money(left) }))}</small>` : ''}` : `<small class="muted">${esc(t('qb_acl_d_zero'))}</small>`;
      box.querySelector('[data-ok]').disabled = !n;
    };
    const allBox = box.querySelector('input[name=all]');
    allBox.onchange = () => { box.querySelectorAll('input[name=sj]').forEach(x => { x.checked = allBox.checked; }); sumUp(); };
    box.querySelectorAll('input[name=sj]').forEach(x => { x.onchange = () => { allBox.checked = [...box.querySelectorAll('input[name=sj]')].every(y => y.checked); sumUp(); }; });
    box.querySelectorAll('input[name=n], input[name=model]').forEach(x => { x.onchange = sumUp; });
    box.querySelector('input[name=cap]').oninput = sumUp;
    sumUp();
  },
};
