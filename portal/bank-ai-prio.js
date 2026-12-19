// Order of the AI queue (bank.html#ai, admins only, sql/138 qb_ai_upcoming_stats). Loaded AFTER bank-ai.js, BEFORE bank.js.
// bank-ai.js puts <div id="aiUp"> at the end of the Queue card and calls AIP.mount(); one line about the coming tests and one about the
// waiting work by priority (1 coming test, 2 approved compulsory, 3 approved, 4 draft compulsory, 5 other). Kept 2 minutes, so the
// 30-second refresh of the tab redraws from the saved copy. Labels qb_aip_* (bank-i18n.js), styles qb-aip- (bank.css).
const AIP = {
  data: null, at: 0, busy: false,
  async mount(el) {
    if (!el) return;
    if (AIP.data) AIP.draw(el);
    if (AIP.busy || (AIP.data && Date.now() - AIP.at < 120000)) return;
    AIP.busy = true;
    try { AIP.data = await rpc('qb_ai_upcoming_stats'); AIP.at = Date.now(); } catch (e) { return; } finally { AIP.busy = false; }
    const now = document.getElementById('aiUp'); if (now) AIP.draw(now);
  },
  draw(el) {
    const d = AIP.data || {}, w = d.waiting || {}, total = [1, 2, 3, 4, 5].reduce((a, k) => a + (w[k] || 0), 0);
    const tests = d.tests ? `<p class="qb-aip-t ${d.checked >= d.questions ? 'ok' : 'todo'}">${icon(d.checked >= d.questions ? 'check' : 'clock', 15)}
        <span>${esc(t('qb_aip_tests', { t: d.tests, c: d.checked, q: d.questions }))}${d.open ? ` · <b>${esc(t('qb_aip_open', { n: d.open }))}</b>` : ''}</span></p>`
      : `<p class="muted small qb-aip-none">${esc(t('qb_aip_none'))}</p>`;
    const order = total ? `<p class="small muted qb-aip-o">${esc(t('qb_aip_order'))} ${[1, 2, 3, 4, 5].filter(k => w[k]).map(k =>
      `<span class="qb-aip-chip p${k}">${esc(t('qb_aip_p' + k))}: <b>${w[k]}</b></span>`).join(' ')}</p>` : '';
    el.innerHTML = tests + order;
  }
};
