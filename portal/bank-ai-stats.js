// Statistics of the AI check (bank.html#ai, admins only, sql/131 qb_ai_stats). Loaded AFTER bank-ai.js, BEFORE bank.js; uses their helpers.
// bank-ai.js puts a closed <details id="aiStatsD"> under the results card; opening it calls AIS.mount() (open state in localStorage kq-ai-stats).
// The numbers are kept for 5 minutes, so the 30-second refresh of the tab redraws from the saved copy. Labels qb_ais_* (bank-i18n.js), styles qb-ais- (bank.css).
// "Money saved" is an estimate made here: prices in AI_PRICES (Anthropic's price page, checked 19 Dec 2026); input tokens are guessed
// from the length of the question (AI_CHARS_PER_TOKEN) plus the instructions (AI_PROMPT_TOKENS); output = the tokens the local model wrote.
const AI_PRICES = {
  sonnet: { name: 'Claude Sonnet 5.5', i: 2, o: 10 },
  haiku: { name: 'Claude Haiku 5.5', i: 0.10, o: 0.50 },
  opus: { name: 'Claude Opus 5.5', i: 4, o: 20 }
};
const AI_PRICES_CHECKED = '2026-12-19', AI_CHARS_PER_TOKEN = 3, AI_PROMPT_TOKENS = 300;
const AIS = {
  open() { try { return localStorage.getItem('kq-ai-stats') === '1'; } catch (e) { return false; } },
  html() { return `<details class="card qb-ais-d" id="aiStatsD"${AIS.open() ? ' open' : ''}><summary><h2>${esc(t('qb_ais_title'))}</h2><small class="muted">${esc(t('qb_ais_sum'))}</small></summary><div id="aiStats"></div></details>`; },
  wire() { const d = document.getElementById('aiStatsD'); if (!d) return;
    d.ontoggle = () => { try { localStorage.setItem('kq-ai-stats', d.open ? '1' : '0'); } catch (e) {} if (d.open) AIS.mount(document.getElementById('aiStats')); };
    if (d.open) AIS.mount(document.getElementById('aiStats')); },
  days: 14, data: null, at: 0, busy: false,
  price() { let p = {}; try { p = JSON.parse(localStorage.getItem('kq-ai-price') || '{}'); } catch (e) {} return { m: AI_PRICES[p.m] ? p.m : 'sonnet', batch: !!p.batch }; },
  setPrice(p) { try { localStorage.setItem('kq-ai-price', JSON.stringify(p)); } catch (e) {} },
  async mount(el) {
    if (!el) return;
    if (AIS.data) AIS.draw(el);
    else el.innerHTML = `<p class="muted">${esc(t('loading'))}</p>`;
    if (AIS.busy || (AIS.data && Date.now() - AIS.at < 300000)) return;
    AIS.busy = true;
    try { AIS.data = await rpc('qb_ai_stats', { p_days: AIS.days }); AIS.at = Date.now(); }
    catch (e) { if (!AIS.data) el.innerHTML = `<p class="muted">${esc(errText(e))}</p>`; return; }
    finally { AIS.busy = false; }
    const now = document.getElementById('aiStats'); if (now) AIS.draw(now);
  },
  draw(el) {
    const s = AIS.data, pr = AIS.price();
    el.innerHTML = `<div class="qb-ai-h"><p class="muted small qb-ais-upd">${esc(t('qb_ais_upd', { d: fmtDateTime(s.now) }))}</p>
        <label class="qb-ais-days">${esc(t('qb_ais_days'))} <select id="aisDays">${[7, 14, 30].map(d => `<option value="${d}"${d === AIS.days ? ' selected' : ''}>${d}</option>`).join('')}</select></label></div>
      ${aisProgress(s)}
      <div class="qb-ais-grid">${aisMoney(s, pr)}${aisLimits(s)}</div>
      <h3 class="qb-ais-h3">${esc(t('qb_ais_speed'))}</h3>${aisSpeed(s)}
      <h3 class="qb-ais-h3">${esc(t('qb_ais_tl'))}</h3>${aisTimeline(s)}`;
    el.querySelector('#aisDays').onchange = (e) => { AIS.days = +e.target.value; AIS.at = 0; AIS.mount(el); };
    const pm = el.querySelector('#aisPm'), pb = el.querySelector('#aisPb');
    const keep = () => { AIS.setPrice({ m: pm.value, batch: pb.checked }); AIS.draw(el); };
    pm.onchange = keep; pb.onchange = keep;
  }
};
const aisN = (n) => Number(n || 0).toLocaleString(LANG === 'en' ? 'en-US' : 'ru-RU');
const aisDay = (d) => { const x = new Date(d + 'T00:00:00'); return `${x.getDate()} ${monShort(x.getMonth())}`; };
const aisUp = (n, step) => Math.ceil(n / step) * step;
const aisUsd = (v) => v >= 100 ? '$' + aisN(Math.round(v)) : v >= 1 ? '$' + v.toFixed(2) : v >= 0.01 ? '$' + v.toFixed(3) : '$' + v.toFixed(4);

function aisProgress(s) {
  const p = s.progress || {}, D = s.daily || [], max = Math.max(1, ...D.map(d => d.n));
  const pct = p.usable ? Math.round(100 * p.checked / p.usable) : 0, left = Math.max(0, (p.usable || 0) - (p.checked || 0));
  const last7 = D.slice(-7), pace = last7.length ? last7.reduce((a, d) => a + d.n, 0) / last7.length : 0;
  const today = D.length ? D[D.length - 1].n : 0, step = Math.max(1, Math.ceil(D.length / 7));
  const bars = D.map((d, i) => { const h = (x) => (100 * x / max).toFixed(1);
    return `<div class="qb-ais-bar" title="${esc(aisDay(d.day) + ': ' + t('qb_ais_bar_t', { n: d.n, a: d.agree, d: d.differ, x: d.none }))}">
      <div class="qb-ais-col"><i class="x" style="height:${h(d.none)}%"></i><i class="d" style="height:${h(d.differ)}%"></i><i class="a" style="height:${h(d.agree)}%"></i></div>
      <small>${i % step === (D.length - 1) % step ? esc(aisDay(d.day)) : ''}</small></div>`; }).join('');
  return `<div class="qb-ais-tiles">
      <div><b>${aisN(today)}</b><small>${esc(t('qb_ais_today'))}</small></div>
      <div><b>${aisN(p.checked)} / ${aisN(p.usable)}</b><small>${esc(t('qb_ais_checked'))}</small><i class="qb-sp-bar" aria-hidden="true"><i style="width:${pct}%"></i></i></div>
      <div><b>${aisN(left)}</b><small>${esc(t('qb_ais_left'))}</small></div>
      <div><b>${pace >= 1 ? (left ? '≈ ' + aisN(Math.ceil(left / pace)) : '0') : '—'}</b><small>${esc(t('qb_ais_eta', { n: aisN(Math.round(pace)) }))}</small></div></div>
    <div class="qb-ais-chart" role="img" aria-label="${esc(t('qb_ais_chart', { n: D.length }))}">${bars}</div>
    <p class="qb-ais-key small muted"><span><i class="a"></i>${esc(t('qb_ai_k_agree'))}</span><span><i class="d"></i>${esc(t('qb_ai_k_differ'))}</span><span><i class="x"></i>${esc(t('qb_ai_k_none'))}</span></p>`;
}

function aisMoney(s, pr) {
  const c = s.cost || {}, P = AI_PRICES[pr.m], k = pr.batch ? 0.5 : 1;
  const cost = (n, chars, out) => k * ((chars / AI_CHARS_PER_TOKEN + n * AI_PROMPT_TOKENS) * P.i + out * P.o) / 1e6;
  const all = cost(c.n || 0, c.in_chars || 0, c.out_tokens || 0), days = cost(c.n_days || 0, c.in_days || 0, c.out_days || 0);
  return `<section class="qb-ais-box qb-ais-money"><h3>${esc(t('qb_ais_money'))}</h3>
    <p class="qb-ais-big">≈ ${aisUsd(all)}</p>
    <p class="small">${esc(t('qb_ais_money_p', { n: aisN(c.n), d: AIS.days, v: aisUsd(days) }))}${c.n ? ' ' + esc(t('qb_ais_per_q', { v: aisUsd(all / c.n) })) : ''}</p>
    <div class="qb-ais-pr"><label>${esc(t('qb_ais_pmodel'))} <select id="aisPm">${Object.entries(AI_PRICES).map(([id, x]) => `<option value="${id}"${id === pr.m ? ' selected' : ''}>${esc(x.name)} · $${x.i}/$${x.o}</option>`).join('')}</select></label>
      <label class="qb-ai-cb"><input type="checkbox" id="aisPb"${pr.batch ? ' checked' : ''}> ${esc(t('qb_ais_batch'))}</label></div>
    <p class="muted small">${esc(t('qb_ais_money_n', { d: fmtDate(AI_PRICES_CHECKED) }))}</p></section>`;
}

// thinking limit: raise when 1 in 10 or more stop at the limit; lower when 95 % of answers use less than 60 % of it
function aisAdvice(m) {
  if ((m.answered || 0) + (m.hit || 0) < 10) return { k: 'few', txt: t('qb_ais_l_few') };
  const lim = m.limit || 0, rate = m.n ? m.hit / m.n : 0;
  if (lim && rate >= 0.1) return { k: 'up', txt: t('qb_ais_l_up', { n: aisN(Math.min(32000, aisUp(lim * 1.5, 1000))) }) };
  if (lim && m.p95 && m.p95 < lim * 0.6 && rate < 0.03) return { k: 'down', txt: t('qb_ais_l_down', { n: aisN(Math.max(4000, aisUp(m.p95 * 1.25, 1000))) }) };
  return { k: 'ok', txt: t('qb_ais_l_ok') };
}
function aisLimits(s) {
  const M = s.models || [];
  const rows = M.map(m => { const a = aisAdvice(m), rate = m.n ? Math.round(100 * m.hit / m.n) : 0;
    return `<div class="qb-ais-lim"><p><b>${esc(m.model)}</b> <span class="muted small">${esc(t('qb_ais_l_lim', { n: aisN(m.limit) }))}</span></p>
      <p class="small">${esc(t('qb_ais_l_hit', { h: aisN(m.hit), n: aisN(m.n), p: rate }))}</p>
      ${m.p50 ? `<p class="small">${esc(t('qb_ais_l_use', { a: aisN(m.p50), b: aisN(m.p90), c: aisN(m.max) }))}</p>` : ''}
      <p class="qb-ais-adv ${a.k}">${esc(a.txt)}</p></div>`; }).join('');
  return `<section class="qb-ais-box"><h3>${esc(t('qb_ais_limit'))}</h3>${rows || `<p class="muted">${esc(t('qb_ai_nor'))}</p>`}
    <p class="muted small">${esc(t('qb_ais_l_note'))}</p></section>`;
}

function aisSpeed(s) {
  const W = s.workers || [];
  if (!W.length) return `<p class="muted">${esc(t('qb_ai_nom'))}</p>`;
  const per = (w) => w.busy_h > 0 && w.n_days ? aisN(Math.round(w.n_days / w.busy_h)) : '—';
  return `<div class="qb-ai-scroll"><table class="qb-ais-t"><thead><tr><th>${esc(t('qb_ais_c'))}</th><th>${esc(t('qb_ais_c_n', { d: AIS.days }))}</th><th>${esc(t('qb_ai_secs'))}</th>
      <th>${esc(t('qb_ais_c_tok'))}</th><th>${esc(t('qb_ai_toks'))}</th><th>${esc(t('qb_ais_c_ph'))}</th><th>${esc(t('qb_ais_c_on'))}</th><th>${esc(t('qb_ai_k_agree'))}</th></tr></thead><tbody>
    ${W.map(w => `<tr><td><b>${esc(w.name)}</b>${w.active ? '' : ` <small class="muted">${esc(t('qb_ais_gone'))}</small>`}</td><td>${aisN(w.n_days)} <small class="muted">/ ${aisN(w.n)}</small></td>
      <td>${w.secs ?? '—'}</td><td>${w.tok ? aisN(w.tok) : '—'}${w.tok_p90 ? ` <small class="muted">(90%: ${aisN(w.tok_p90)})</small>` : ''}</td><td>${w.tok_s ?? '—'}</td><td>${per(w)}</td>
      <td>${w.on_h || 0} / ${w.busy_h || 0}</td><td>${w.agree_pct != null ? w.agree_pct + '%' : '—'}</td></tr>`).join('')}</tbody></table></div>
    <p class="muted small">${esc(t('qb_ais_speed_n'))}</p>`;
}

function aisTimeline(s) {
  const T = s.timeline || [];
  if (!T.length) return `<p class="muted">${esc(t('qb_ai_nom'))}</p>`;
  const show = Math.min(AIS.days, 14);
  const bar = (str) => { let out = '', i = 0;
    while (i < str.length) { const c = str[i]; let j = i; while (j < str.length && str[j] === c) j++;
      if (c !== '0') out += `<rect x="${i}" y="0" width="${j - i}" height="10" class="${c === '2' ? 'w' : 'o'}"/>`; i = j; }
    return `<svg viewBox="0 0 144 10" preserveAspectRatio="none" aria-hidden="true"><rect x="0" y="4.5" width="144" height="1" class="z"/>${out}</svg>`; };
  const hrs = (str, set) => [...str].filter(c => set.includes(c)).length / 6;
  const axis = `<div class="qb-ais-row qb-ais-axis"><span></span><div>${[0, 6, 12, 18, 24].map(h => `<small style="left:${(100 * h / 24).toFixed(2)}%">${String(h).padStart(2, '0')}:00</small>`).join('')}</div><span></span></div>`;
  return T.map(w => `<div class="qb-ais-tl"><p><b>${esc(w.name)}</b></p>${axis}
    ${(w.days || []).slice(0, show).map(d => `<div class="qb-ais-row"><small>${esc(aisDay(d.day))}</small><div>${bar(d.s || '')}</div>
      <small class="muted">${esc(t('qb_ais_tl_h', { o: hrs(d.s || '', '12').toFixed(1).replace('.0', ''), w: hrs(d.s || '', '2').toFixed(1).replace('.0', '') }))}</small></div>`).join('')}</div>`).join('')
    + `<p class="qb-ais-key small muted"><span><i class="o"></i>${esc(t('qb_ais_tl_on'))}</span><span><i class="w"></i>${esc(t('qb_ais_tl_w'))}</span></p>
    <p class="muted small">${esc(t('qb_ais_tl_n'))}</p>`;
}
