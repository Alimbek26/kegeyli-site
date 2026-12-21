// "Add work" helper for the AI check (bank.html#ai, admins only, no SQL). Loaded AFTER bank-ai.js; aiQueueDlg calls AQX.wire(dialog)
// and AQX.remember(form) after a job is added. Labels qb_aq_* (bank-i18n.js), styles qb-aq- (bank.css).
//  1. Under the model box: which switched-on computer has the model, and why a computer cannot take it (off, paused, Ollama off, no model).
//  2. "Install" asks that computer to download the model (the fixed `pull` command of sql/129, same name check as the Models dialog).
//  3. A warning when no computer that is on and not paused has the model (the job would only wait).
//  4. About how long the job takes: questions × measured seconds per question (qb_ai_stats, 14 days) shared by the computers that have it.
//  5. The last choices (model, subjects, which, language, how many, thinking) come back next time (localStorage qb-aq-last).
const AQX = (() => {
  const KEY = 'qb-aq-last', NAME = /^[A-Za-z0-9._:/-]{1,80}$/;
  let stats = null, statsAt = 0;
  const last = () => { try { return JSON.parse(localStorage.getItem(KEY) || 'null'); } catch { return null; } };
  const loadStats = async () => {
    if (stats && Date.now() - statsAt < 3e5) return stats;
    try { stats = await rpc('qb_ai_stats', { p_days: 14 }); statsAt = Date.now(); } catch { stats = null; }
    return stats;
  };
  const W = () => (AI.o?.workers || []).filter(w => w.active);
  const has = (w, m) => (w.info?.models || []).some(x => x.name === m);
  // why a computer cannot work right now ('' = it can)
  const why = (w) => !w.online ? 'off' : w.paused ? 'paused' : (!w.web && w.info?.ollama === false) ? 'noollama' : '';
  const pulling = (w, m) => (w.commands || []).some(c => c.cmd === 'pull' && c.arg === m && (c.status === 'waiting' || c.status === 'sent'));
  const asked = new Set();
  const dur = (s) => { s = Math.max(60, Math.round(s)); const h = Math.floor(s / 3600), mi = Math.round((s % 3600) / 60);
    return h ? t('qb_aq_hm', { h, m: mi }) : t('qb_aq_m', { m: mi }); };
  // the model to start with: the last one if a computer still has it (or nobody has any), else the one most computers have, else the automatic model
  function pick(models) {
    const l = last()?.m;
    if (l && (models.includes(l) || !models.length)) return l;
    const n = {}; W().forEach(w => (w.info?.models || []).forEach(x => { if (!x.name.startsWith('web:')) n[x.name] = (n[x.name] || 0) + 1; }));
    const best = Object.keys(n).sort((a, b) => n[b] - n[a])[0];
    return best || models[0] || AI.o?.auto?.model || '';
  }
  function rows(m) {
    const web = m.startsWith('web:');
    return W().filter(w => !!w.web === web).map(w => {
      const h = has(w, m), y = why(w), p = !h && (pulling(w, m) || asked.has(w.name + '|' + m));
      const st = h ? (y || 'ready') : p ? 'pulling' : y === 'noollama' ? 'noollama' : 'missing';
      const btn = st === 'missing' && !web && NAME.test(m) ? `<button type="button" class="btn sm ghost" data-aq-pull="${esc(w.name)}">${icon('download', 14)} ${esc(t('qb_aq_install'))}</button>` : '';
      const note = st === 'missing' && y ? ` · ${esc(t('qb_aq_w_' + y))}` : '';
      return `<li class="qb-aq-r ${st}"><i class="qb-ai-dot ${st === 'ready' ? 'online' : st === 'pulling' ? 'paused' : 'offline'}" aria-hidden="true"></i>
        <b>${esc(w.name)}</b><span class="muted">${esc(t('qb_aq_s_' + st))}${note}</span>${btn}</li>`;
    }).join('');
  }
  // empty model list: one line per computer saying what is missing
  function empty() {
    const r = W().filter(w => !w.web).map(w => {
      const y = why(w), n = (w.info?.models || []).length;
      const k = y === 'off' ? 'off' : y === 'noollama' ? 'noollama' : !n ? 'nomodels' : y === 'paused' ? 'paused' : '';
      return k ? `<li class="qb-aq-r missing"><i class="qb-ai-dot offline" aria-hidden="true"></i><b>${esc(w.name)}</b><span class="muted">${esc(t('qb_aq_e_' + k))}</span></li>` : '';
    }).join('');
    return `<p class="qb-aq-warn">${icon('alert', 15)} ${esc(t('qb_aq_none'))}</p>${r ? `<ul class="qb-aq-l">${r}</ul>` : ''}<p class="muted small">${esc(t('qb_aq_none_how'))}</p>`;
  }
  function estimate(d, m) {
    const f = d.querySelector('form').elements, bank = AI.o?.bank || {};
    const sj = [...d.querySelectorAll('input[name=sj]:checked')].map(x => x.value);
    if (!m || !sj.length) return '';
    const inBank = sj.reduce((a, s) => a + (+bank[s] || 0), 0), n = Math.min(+f.n.value || 300, inBank);
    const q = (AI.o?.queue || []).find(x => x.model === m), ahead = q ? q.waiting + q.taken : 0;
    const ws = W().filter(w => has(w, m)), on = ws.filter(w => !why(w)), use = on.length ? on : ws;
    if (!use.length || !n) return '';
    const S = stats || {}, ms = (S.models || []).find(x => x.model === m)?.secs;
    let rate = 0, known = true;
    use.forEach(w => { const s = (S.workers || []).find(x => x.name === w.name)?.secs || ms;
      if (!s) { known = false; return; } rate += (+w.settings?.workers || 1) / s; });
    const who = use.map(w => w.name).join(', ');
    if (!rate || !known) return `<p class="muted small qb-aq-t">${icon('clock', 14)} ${esc(t('qb_aq_t_unknown', { n }))}</p>`;
    return `<p class="small qb-aq-t">${icon('clock', 14)} ${esc(t(on.length ? 'qb_aq_t' : 'qb_aq_t_off', { n, d: dur((n + ahead) / rate), w: who }))}${ahead ? ` <span class="muted">${esc(t('qb_aq_ahead', { n: ahead }))}</span>` : ''}</p>`;
  }
  function draw(d) {
    const box = d.querySelector('.qb-aq'); if (!box) return;
    const m = d.querySelector('input[name=model]').value.trim();
    const all = aiModels();
    if (!all.length && !m) { box.innerHTML = empty(); hydrateIcons(box); return; }
    if (!m) { box.innerHTML = ''; return; }
    const r = rows(m), ready = W().some(w => has(w, m) && !why(w));
    box.innerHTML = (r ? `<ul class="qb-aq-l">${r}</ul>` : '') + (ready ? '' : `<p class="qb-aq-warn">${icon('alert', 15)} ${esc(t(W().some(w => has(w, m)) ? 'qb_aq_wait' : 'qb_aq_nobody'))}</p>`) + estimate(d, m);
    hydrateIcons(box);
    box.querySelectorAll('[data-aq-pull]').forEach(b => { b.onclick = async () => {
      const w = b.dataset.aqPull; b.disabled = true;
      try { await rpc('qb_ai_command', { p_worker: w, p_cmd: 'pull', p_arg: m }); asked.add(w + '|' + m); toast(t('qb_aq_pull_ok', { m, w })); draw(d); }
      catch (e) { toast(errText(e), 'err'); b.disabled = false; } }; });
  }
  function wire(d) {
    const inp = d.querySelector('input[name=model]'); if (!inp) return;
    const box = document.createElement('div'); box.className = 'qb-aq'; box.setAttribute('aria-live', 'polite');
    inp.closest('label').after(box);
    // datalist: computer models first, then the automatic model and the last one used, so a name can be picked even when nobody has it yet
    const dl = d.querySelector('#aiML'), have = aiModels(), extra = [AI.o?.auto?.model, last()?.m].filter(x => x && !have.includes(x));
    if (dl) dl.innerHTML = [...have, ...new Set(extra)].map(x => `<option value="${esc(x)}">`).join('');
    inp.value = pick(have);
    const l = last();
    if (l) {
      if (Array.isArray(l.sj) && l.sj.length) d.querySelectorAll('input[name=sj]').forEach(c => { c.checked = l.sj.includes(c.value); });
      const f = d.querySelector('form').elements;
      if (l.st && f.st) f.st.value = l.st; if (l.lang != null && f.lang) f.lang.value = l.lang;
      if (l.n && f.n) f.n.value = l.n; if (l.tok && f.tok) f.tok.value = l.tok;
    }
    let tm = 0; const go = () => { clearTimeout(tm); tm = setTimeout(() => draw(d), 150); };
    inp.addEventListener('input', go); inp.addEventListener('change', go);
    d.querySelectorAll('input[name=sj], input[name=n]').forEach(x => x.addEventListener('input', go));
    d.querySelectorAll('input[name=sj]').forEach(x => x.addEventListener('change', go));
    draw(d); loadStats().then(() => { if (d.open) draw(d); });
  }
  function remember(f, d) {
    try { localStorage.setItem(KEY, JSON.stringify({ m: f.model.value.trim(), sj: [...d.querySelectorAll('input[name=sj]:checked')].map(x => x.value),
      st: f.st.value, lang: f.lang.value, n: +f.n.value || 300, tok: +f.tok.value || 12000 })); } catch {}
  }
  return { wire, remember, _pick: pick };
})();
