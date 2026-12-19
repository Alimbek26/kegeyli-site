// Live view of each computer while it solves (bank.html#ai, admins only, sql/142 qb_ai_live_get, bridge 2.2). Loaded AFTER bank-ai.js, BEFORE bank.js.
// bank-ai.js puts <div class="qb-ail" data-ail="<computer>" hidden> in every computer card and calls AIL.mount() after each draw.
// Every second while the tab is open and the page is seen, AIL asks qb_ai_live_get (which also tells the computers somebody is watching,
// so they report every second instead of every 5 s). It shows per job: question, model, thinking or writing, a bar of tokens used out of
// the limit (the limit, not the answer: nobody knows in advance how long the model thinks), speed, the last lines it wrote; and the
// computer's memory (RAM, swap, the model in graphics memory, load). Text from the model goes through esc() only.
// Labels qb_ail_* (bank-i18n.js), styles qb-ail- (bank.css).
const AIL = {
  data: null, busy: false, timer: 0, fails: 0, swap: {},
  mount() {
    AIL.paint();
    if (!AIL.timer) { AIL.timer = setInterval(AIL.tick, 1000); AIL.tick(); }
  },
  async tick() {
    if (location.hash !== '#ai' || document.hidden || AIL.busy || !document.querySelector('[data-ail]')) return;
    AIL.busy = true;
    try { AIL.data = await rpc('qb_ai_live_get'); AIL.fails = 0; }
    catch (e) { if (++AIL.fails >= 5) { clearInterval(AIL.timer); AIL.timer = 0; } return; }   // sql/142 not run, or no rights
    finally { AIL.busy = false; }
    AIL.paint();
  },
  mmss: (s) => { s = Math.max(0, Math.round(s || 0)); return Math.floor(s / 60) + ':' + String(s % 60).padStart(2, '0'); },
  // swap that grew during the last 30 s = the memory is full (the problem of 19 Dec 2026)
  swapUp(name, v, now) {
    const h = (AIL.swap[name] = (AIL.swap[name] || []).filter(x => now - x.t < 30000));
    if (v != null) h.push({ t: now, v });
    return h.length > 1 && v - Math.min(...h.map(x => x.v)) >= 0.05;
  },
  job(j, subj) {
    const max = +j.max || 0, tok = +j.tok || 0, p = max ? Math.min(100, Math.round(100 * tok / max)) : 0, near = p >= 85;
    const speed = j.secs > 0 ? Math.round(10 * tok / j.secs) / 10 : 0;
    const left = speed > 0 && max > tok ? AIL.mmss((max - tok) / speed) : '';
    return `<div class="qb-ail-j">
      <p class="qb-ail-h"><i class="qb-ail-dot" aria-hidden="true"></i><b>${esc(t('qb_ail_now'))}</b>
        <span>${esc(t('qb_ail_q', { n: j.q }))}${subj ? ' · ' + esc(sName(subj)) : ''}</span>
        <span class="qb-tag">${esc(j.m || '')}</span>
        <span class="qb-ail-ph ${j.phase === 'write' ? 'write' : 'think'}">${esc(t(j.phase === 'write' ? 'qb_ail_write' : 'qb_ail_think'))}</span>
        <span class="qb-ail-tm">${AIL.mmss(j.secs)}</span></p>
      <div class="qb-ail-bar${near ? ' near' : ''}" role="progressbar" aria-valuemin="0" aria-valuemax="${max}" aria-valuenow="${tok}" aria-label="${esc(t('qb_ail_tok', { n: tok, m: max }))}"><i style="width:${p}%"></i></div>
      <p class="small muted qb-ail-n"><span>${esc(t('qb_ail_tok', { n: tok.toLocaleString(), m: max.toLocaleString() }))} · ${esc(t('qb_ail_pct', { p }))}</span>
        <span>${speed ? esc(speed + ' ' + t('qb_ai_toks')) : ''}${left ? ' · ' + esc(t('qb_ail_left', { t: left })) : ''}</span></p>
      ${near ? `<p class="small qb-ail-warn">${esc(t('qb_ail_near'))}</p>` : ''}
      ${j.tail ? `<pre class="qb-ail-tail" aria-label="${esc(t('qb_ail_tail'))}">${esc(String(j.tail).length >= 690 ? String(j.tail).replace(/^\S*\s/, '…') : String(j.tail))   /* the bridge keeps the last 700 signs: drop the cut word */}</pre>` : ''}</div>`;
  },
  sys(name, s, now) {
    if (!s) return '';
    const up = AIL.swapUp(name, s.swap, now), rp = s.ram && s.used != null ? Math.min(100, Math.round(100 * s.used / s.ram)) : null;
    const parts = [];
    if (rp != null) parts.push(`<span class="qb-ail-ram${rp >= 90 ? ' full' : ''}">${esc(t('qb_ail_ram', { u: s.used, t: s.ram }))}
      <i class="qb-ail-mini" aria-hidden="true"><i style="width:${rp}%"></i></i></span>`);
    if (s.swap != null) parts.push(`<span class="${up ? 'qb-ail-bad' : s.swap >= 1 ? 'qb-ail-so' : ''}">${esc(t(up ? 'qb_ail_swapup' : 'qb_ail_swap', { n: s.swap }))}</span>`);
    (s.models || []).forEach(m => { const g = m.gb ? Math.round(100 * (m.vram || 0) / m.gb) : 0;
      parts.push(`<span class="${g < 100 ? 'qb-ail-so' : ''}">${esc(t('qb_ail_gpu', { m: m.name, g: m.gb, p: g }))}</span>`);
      if (m.ctx) parts.push(`<span class="${m.ctx < 8192 ? 'qb-ail-bad' : ''}">${esc(t('qb_ail_ctx', { n: (+m.ctx).toLocaleString() }))}</span>`); });   // 4096 = the question gets pushed out (bridge < 2.3)
    if (s.load != null) parts.push(`<span>${esc(t('qb_ail_load', { n: s.load, c: s.cpus || '?' }))}</span>`);
    return parts.length ? `<p class="small qb-ail-sys">${parts.join('')}</p>` : '';
  },
  paint() {
    const d = AIL.data; if (!d) return;
    const now = Date.parse(d.now) || Date.now();
    document.querySelectorAll('[data-ail]').forEach(el => {
      const w = (d.workers || []).find(x => x.name === el.dataset.ail), L = w && w.live, age = w && w.at ? (now - Date.parse(w.at)) / 1000 : 1e9;
      if (!L || !Array.isArray(L.jobs) || !L.jobs.length || age > 30) { el.hidden = true; el.innerHTML = ''; return; }
      const keep = el.querySelector('.qb-ail-tail'), was = keep ? keep.scrollTop : 0, atEnd = !keep || keep.scrollTop + keep.clientHeight >= keep.scrollHeight - 8;
      el.innerHTML = L.jobs.map(j => AIL.job(j, (d.subjects || {})[String(j.q)])).join('') + AIL.sys(w.name, L.sys, now)
        + (age > 8 ? `<p class="small muted qb-ail-old">${esc(t('qb_ail_old', { n: Math.round(age) }))}</p>` : '');
      el.hidden = false;
      el.querySelectorAll('.qb-ail-tail').forEach(p => { p.scrollTop = atEnd ? p.scrollHeight : was; });   // follow the writing unless scrolled up
    });
  }
};
