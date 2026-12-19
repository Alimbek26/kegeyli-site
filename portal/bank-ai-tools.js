// AI check tools that used to need a terminal (bank.html#ai, admins only, sql/144, bridge 2.4). Loaded AFTER bank-ai.js, BEFORE bank.js.
//  * Update: the page reads the bridge file on GitHub (AIX.RAW), works out its sha256 and VERSION / WHATS_NEW; "Update" sends the
//    fixed command `update <sha256>`: the computer installs that exact file only (bridge self_update), else nothing changes.
//  * Free memory: the models Ollama holds (`info.loaded`, bridge 2.4) with a button each → command `unload <model>`;
//    while the computer solves with that model it is paused first (after asking).
//  * Remove results: one computer + model → qb_ai_results_remove (copy kept, reviewed results stay, optional re-check by another
//    model), list of earlier removals with Undo (qb_ai_results_restore).
// bank-ai.js puts AIX.card(w) into every computer card, a #aiRm button on the results card and calls AIX.wire(view) after each draw.
// Labels qb_ax_* (bank-i18n.js), styles qb-ax- (bank.css).
const AIX = {
  RAW: 'https://raw.githubusercontent.com/Alimbek26/kegeyli-site/main/_src/tools/ai-bridge/qb_bridge.py',   // same address as UPDATE_URL in the bridge
  latest: null, at: 0, busy: false,
  // "2.10" > "2.9"; anything that is not a version (web-1.0, 9.9-test) never asks for an update
  newer: (a, b) => { const p = (v) => /^\d+(\.\d+)*$/.test(v || '') ? v.split('.').map(Number) : null, x = p(a), y = p(b);
    if (!x || !y) return false; for (let i = 0; i < Math.max(x.length, y.length); i++) { const d = (x[i] || 0) - (y[i] || 0); if (d) return d > 0; } return false; },
  async check(force) {
    if (AIX.busy || (!force && AIX.latest && Date.now() - AIX.at < 600000)) return AIX.latest;
    AIX.busy = true;
    try {
      const r = await fetch(AIX.RAW + '?t=' + Date.now(), { cache: 'no-store' }); if (!r.ok) throw new Error(r.status);
      const buf = await r.arrayBuffer(), txt = new TextDecoder().decode(buf);
      const sha = [...new Uint8Array(await crypto.subtle.digest('SHA-256', buf))].map(b => b.toString(16).padStart(2, '0')).join('');
      const v = (txt.match(/^VERSION = "([^"]+)"/m) || [])[1], news = (txt.match(/^WHATS_NEW = "([^"]*)"/m) || [])[1] || '';
      AIX.latest = v ? { v, sha, news } : null; AIX.at = Date.now();
    } catch (e) { AIX.latest = AIX.latest || null; } finally { AIX.busy = false; }
    AIX.paintUp();
    return AIX.latest;
  },
  // ---------- computer card ----------
  card(w) {
    const i = w.info || {}, L = Array.isArray(i.loaded) ? i.loaded : null, solving = w.taken > 0 && !w.paused;
    const mem = L ? (L.length ? L.map(m => { const g = m.gb ? Math.round(100 * (m.vram || 0) / m.gb) : 0;
        return `<span class="qb-ax-mm"><b>${esc(m.name)}</b> ${esc(t('qb_ax_mm', { g: m.gb, p: g }))}${m.ctx ? ` · ${esc(t('qb_ail_ctx', { n: (+m.ctx).toLocaleString() }))}` : ''}
          <button type="button" class="btn sm ghost" data-aix="free" data-m="${esc(m.name)}" data-busy="${solving ? 1 : 0}">${icon('x', 13)} ${esc(t('qb_ax_free'))}</button></span>`; }).join('')
        : `<span class="muted">${esc(t('qb_ax_mm0'))}</span>`) : '';
    return `<div class="qb-ax" data-aix-w="${esc(w.name)}">${mem ? `<p class="small qb-ax-mem"><span class="qb-ax-l">${esc(t('qb_ax_inmem'))}</span>${mem}</p>` : ''}
      <p class="small qb-ax-up" data-aix-up="${esc(w.name)}" data-v="${esc(i.version || '')}" hidden></p></div>`;
  },
  paintUp() {
    const L = AIX.latest;
    document.querySelectorAll('[data-aix-up]').forEach(el => {
      const v = el.dataset.v;
      if (!L || !v || !/^\d/.test(v)) { el.hidden = true; return; }
      el.hidden = false;
      if (AIX.newer(L.v, v)) {
        el.className = 'small qb-ax-up new';
        el.innerHTML = `${icon('alert', 14)} <span>${esc(t('qb_ax_new', { v: L.v, h: v }))}</span>
          <button type="button" class="btn sm" data-aix="update">${esc(t('qb_ax_upb'))}</button>`;
      } else {
        el.className = 'small qb-ax-up ok';
        el.innerHTML = `${icon('check', 14)} <span>${esc(t('qb_ax_uptodate', { v }))}</span>`;
      }
      hydrateIcons(el);
      el.querySelectorAll('[data-aix=update]').forEach(b => { b.onclick = () => AIX.updateDlg(el.dataset.aixUp); });
    });
  },
  wire(v) {
    v.querySelectorAll('[data-aix=free]').forEach(b => { b.onclick = () => AIX.free(b.closest('[data-aix-w]').dataset.aixW, b.dataset.m, b.dataset.busy === '1'); });
    if ($('aiRm')) $('aiRm').onclick = () => AIX.removeDlg();
    AIX.paintUp(); AIX.check();
  },
  async free(name, model, busy) {
    if (busy) { if (!(await ask(t('qb_ax_free_q', { m: model, w: name }), { danger: true }))) return;
      try { await rpc('qb_ai_worker_set', { p_name: name, p_paused: true, p_settings: null }); } catch (e) { return toast(errText(e), 'err'); } }
    aiDo('qb_ai_command', { p_worker: name, p_cmd: 'unload', p_arg: model }, 'qb_ax_free_sent');
  },
  // ---------- update ----------
  async updateDlg(name) {
    const L = await AIX.check(true); if (!L) return toast(t('qb_ax_noread'), 'err');
    const ws = (AI.o?.workers || []).filter(w => w.active && !w.web), me = ws.find(w => w.name === name);
    const older = ws.filter(w => w.name !== name && AIX.newer(L.v, w.info?.version));
    const d = dlg(`<h2>${esc(t('qb_ax_up_h', { w: name }))}</h2>
      <div class="qb-ax-vs"><span><small class="muted">${esc(t('qb_ax_now'))}</small><b>${esc(me?.info?.version || '—')}</b></span>${icon('arrowRight', 18)}
        <span><small class="muted">${esc(t('qb_ax_next'))}</small><b>${esc(L.v)}</b></span></div>
      ${L.news ? `<p class="qb-ax-news">${esc(L.news)}</p>` : ''}
      <p class="small muted">${esc(t('qb_ax_up_p'))}</p>
      <p class="small qb-ax-fp">${icon('lock', 13)} ${esc(t('qb_ax_fp'))} <code>${esc(L.sha.slice(0, 16))}…</code></p>
      ${older.length ? `<label class="qb-ai-cb"><input type="checkbox" name="all"> ${esc(t('qb_ax_up_all', { n: older.length, w: older.map(w => w.name).join(', ') }))}</label>` : ''}`,
      async (f) => {
        for (const w of [name, ...(f.all?.checked ? older.map(x => x.name) : [])]) await rpc('qb_ai_command', { p_worker: w, p_cmd: 'update', p_arg: L.sha });
        setTimeout(() => toast(t('qb_ax_up_sent')), 50);
      });
    d.querySelector('[data-ok]').textContent = t('qb_ax_upb');
  },
  // ---------- remove results ----------
  async removeDlg() {
    let S, R;
    try { [S, R] = await Promise.all([rpc('qb_ai_result_sources'), rpc('qb_ai_removals_list')]); } catch (e) { return toast(errText(e), 'err'); }
    const models = aiModels().filter(m => !m.startsWith('web:'));
    const rows = S.map((s, k) => `<label class="qb-ax-src"><input type="radio" name="src" value="${k}"${k === 0 ? ' checked' : ''}>
        <span><span class="qb-ax-n"><b>${esc(s.worker)}</b><span class="qb-tag">${esc(s.model)}</span>${s.active ? '' : `<span class="badge qb-st out">${esc(t('qb_ax_off'))}</span>`}</span>
        <small class="muted">${esc(t('qb_ax_src', { n: s.n, a: s.agree, d: s.differ, x: s.none }))}${s.reviewed ? ' · ' + esc(t('qb_ax_rev', { n: s.reviewed })) : ''} · ${esc(fmtDateTime(s.last))}</small></span></label>`).join('');
    const past = R.map(r => `<li data-rid="${r.id}"><span><b>${esc(r.worker)}</b> · ${esc(r.model)} · ${esc(t('qb_ax_past', { n: r.removed }))}${r.requeued ? ' · ' + esc(t('qb_ax_past_q', { n: r.requeued, m: r.requeue_model })) : ''}
        <small class="muted">${esc(fmtDateTime(r.at))}${r.restored_at ? ' · ' + esc(t('qb_ax_restored', { n: r.restored })) : ''}</small></span>
        ${r.restored_at ? '' : `<button type="button" class="btn sm ghost" data-undo="${r.id}">${esc(t('qb_ai_undo'))}</button>`}</li>`).join('');
    const d = dlg(`<h2>${esc(t('qb_ax_rm_h'))}</h2><p class="muted small">${esc(t('qb_ax_rm_p'))}</p>
      ${S.length ? `<fieldset class="qb-ax-srcs"><legend>${esc(t('qb_ax_which'))}</legend>${rows}</fieldset>
        <label class="qb-ai-cb"><input type="checkbox" name="rq" checked> ${esc(t('qb_ax_rq'))}</label>
        <div class="qb-f2 even"><label>${esc(t('qb_ai_model'))}<select name="rm">${models.map(m => `<option>${esc(m)}</option>`).join('') || '<option value="">—</option>'}</select></label>
          <label>${esc(t('qb_ai_tokens'))}<input name="tok" type="number" min="1000" max="32000" step="1000" value="12000"></label></div>
        <p class="small qb-ax-sum" aria-live="polite"></p>` : `<p class="muted">${esc(t('qb_ai_nor'))}</p>`}
      ${past ? `<h3 class="qb-ai-h3">${esc(t('qb_ax_earlier'))}</h3><ul class="qb-ax-past">${past}</ul>` : ''}`,
      async (f) => {
        if (!S.length) return;
        const s = S[+f.src.value], rq = f.rq.checked && f.rm.value ? f.rm.value : null;
        if (rq === s.model && s.worker) { /* the same model checks again: allowed (e.g. after a fix on the computer) */ }
        if (!(await ask(t('qb_ax_rm_q', { n: s.n - (s.reviewed || 0), w: s.worker, m: s.model }), { danger: true }))) throw t('qb_ax_cancelled');
        const r = await rpc('qb_ai_results_remove', { p_worker: s.worker, p_model: s.model, p_requeue_model: rq, p_max_tokens: +f.tok.value || 12000 });
        setTimeout(() => toast(t('qb_ax_rm_done', { n: r.removed, q: r.requeued, k: r.kept })), 50);
      });
    const ok = d.querySelector('[data-ok]'); ok.textContent = t('qb_ax_rm_b'); ok.classList.add('danger'); if (!S.length) ok.hidden = true;
    const sum = () => { const el = d.querySelector('.qb-ax-sum'); if (!el) return; const f = d.querySelector('form').elements, s = S[+f.src.value];
      f.rm.disabled = f.tok.disabled = !f.rq.checked;
      el.textContent = t(f.rq.checked && f.rm.value ? 'qb_ax_sum_q' : 'qb_ax_sum', { n: s.n - (s.reviewed || 0), k: s.reviewed || 0, m: f.rm.value }); };
    d.addEventListener('change', sum); sum();
    d.querySelectorAll('[data-undo]').forEach(b => { b.onclick = async () => {
      if (!(await ask(t('qb_ax_undo_q')))) return;
      b.disabled = true;
      try { const n = await rpc('qb_ai_results_restore', { p_id: +b.dataset.undo }); toast(t('qb_ax_undone', { n })); d.close(); await viewAi(); }
      catch (e) { toast(errText(e), 'err'); b.disabled = false; } }; });
  }
};
