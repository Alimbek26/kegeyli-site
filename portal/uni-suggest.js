// "Suggest universities" (sql/187, Edge Function uni-suggest): one card used by the student page tab "Match" (student-match.js) and match.html (match.js).
// A page puts USG.slot({student}) (school student, uuid) or USG.slot({gm}) (record of a guest) into its HTML and calls USG.mount(onAdded) after drawing;
// the card keeps its own state per student, so the page may redraw as often as it likes. onAdded runs after universities were added.
// Reads us_home, writes us_add; the database chooses the candidates, the function drops everything that was not a candidate. Text only through esc().
// Labels uni-suggest-i18n.js (usg_), un_sj_*/un_co_* (uni-i18n.js), um_f_*/ec_* (essay-i18n.js); styles uni-suggest.css (us-).
const USG = (function () {
  const SUBJ = ['it', 'eng', 'sci', 'med', 'biz', 'law', 'hum', 'soc', 'art', 'agr', 'edu'], FITS = ['safety', 'match', 'reach', 'unknown'];
  const MODELS = [['claude-haiku-5-5', 'ec_m_haiku'], ['claude-sonnet-5-5', 'ec_m_sonnet']], LANGS = ['kaa', 'en', 'uz', 'ru'];
  const CO = { 'south korea': 'kr', turkey: 'tr', 'türkiye': 'tr', kazakhstan: 'kz', china: 'cn', hungary: 'hu', india: 'in', japan: 'jp', germany: 'de', italy: 'it', bulgaria: 'bg', kyrgyzstan: 'kg',
    'saudi arabia': 'sa', 'united arab emirates': 'ae', 'hong kong': 'hk', qatar: 'qa', lithuania: 'lt', estonia: 'ee', azerbaijan: 'az', 'united states': 'us', uzbekistan: 'uz' };
  const ST = new Map(); let added = null, busyKey = null;
  const country = (c) => { const k = CO[String(c || '').trim().toLowerCase()] || (/^o.?zbeki?st/i.test(c || '') ? 'uz' : null); return k ? t('un_co_' + k) : String(c || ''); };
  const day = (d) => String(d).split('-').reverse().join('.');
  const money = (n, cur) => Number(n).toLocaleString('ru-RU') + ' ' + (cur || '');
  const args = (s) => ({ p_student: s.student || null, p_gm: s.gm || null });

  function slot({ student, gm }) {
    const key = student ? 's' + student : 'g' + gm;
    if (!ST.has(key)) ST.set(key, { key, student, gm, open: false, form: true, H: null, err: null, p: { subjects: [], countries: [], scholarship: 'any' }, sel: new Set(), lang: LANG, model: MODELS[0][0] });
    return `<section class="us" data-us="${esc(key)}"></section>`;
  }
  function mount(onAdded) { added = onAdded; document.querySelectorAll('[data-us]').forEach(el => draw(el.dataset.us)); }
  async function load(s) {
    try { const { data, error } = await sb.rpc('us_home', args(s)); if (error) throw error; s.H = data; s.err = null; } catch (e) { s.err = e; }
    if (s.H?.last?.result && !s.seen) { s.seen = 1; s.form = false; const p = s.H.last.prefs; if (p) s.p = { subjects: p.subjects || [], countries: p.countries || [], scholarship: p.scholarship || 'any' }; }
    draw(s.key);
  }
  // the same rules as us_pool() in the database: change both
  const fits = (s, u, skip) => { const p = s.p, H = s.H, x = skip || {};
    return !(H.have || []).includes(u.id) && (x.f || !p.subjects.length || p.subjects.some(k => (u.subjects || []).includes(k))) && (x.c || !p.countries.length || p.countries.includes(u.country))
      && (p.scholarship === 'any' || u.scholarship === 'full' || (p.scholarship === 'some' && u.scholarship === 'partial')) && ((H.grade || 11) < 11 || !u.deadline || u.deadline >= H.today); };

  function draw(key) {
    const s = ST.get(key), el = document.querySelector(`[data-us="${CSS.escape(key)}"]`); if (!s || !el) return;
    // keep the focus on the pressed chip after a redraw
    const foc = el.contains(document.activeElement) ? document.activeElement.dataset : null, fk = foc && (foc.usF ? `[data-us-f="${foc.usF}"]` : foc.usC ? `[data-us-c="${CSS.escape(foc.usC)}"]` : foc.usG ? `[data-us-g="${foc.usG}"]` : foc.usT ? `[data-us-t="${foc.usT}"]` : null);
    el.classList.toggle('open', s.open);
    el.innerHTML = `<div class="us-top"><span class="us-ic">${icon('compass', 24)}</span><div><h3>${esc(t('usg_title'))}</h3><p>${esc(t('usg_sub'))}</p></div>
        <button type="button" class="btn${s.open ? ' ghost sm' : ''}" data-us-a="toggle" aria-expanded="${s.open}">${esc(t(s.open ? 'usg_close' : 'usg_open'))}</button></div>${s.open ? body(s) : ''}`;
    hydrateIcons(el); if (fk) el.querySelector(fk)?.focus({ preventScroll: true });
  }
  function body(s) {
    if (s.err) return `<div class="us-b">${emptyState('alert', niceError(s.err))}<p class="ec-c"><button type="button" class="btn sm" data-us-a="retry">${esc(t('usg_retry'))}</button></p></div>`;
    if (!s.H) return `<div class="us-b"><div class="skel" style="height:180px;border-radius:12px"></div></div>`;
    if (busyKey === s.key) return `<div class="us-b"><div class="us-wait" role="status"><span class="ec-spin" aria-hidden="true"></span><div><b>${esc(t('usg_working'))}</b><small class="muted">${esc(t('ec_working_p'))}</small></div></div>
      <div class="us-grid" aria-hidden="true">${'<div class="us-card skel"></div>'.repeat(4)}</div></div>`;
    return `<div class="us-b">${s.form ? form(s) : ''}${s.H.last?.result && !s.form ? result(s) : ''}</div>`;
  }
  const chip = (a, v, label, on, n) => `<button type="button" class="us-chip${on ? ' on' : ''}" data-us-${a}="${esc(v)}" aria-pressed="${on}"${n === 0 && !on ? ' disabled' : ''}>${esc(label)}${n == null ? '' : ` <small>${n}</small>`}</button>`;
  function form(s) {
    const U = s.H.unis || [], p = s.p, n = U.filter(u => fits(s, u)).length;
    const cs = [...new Set(U.map(u => u.country))].map(c => [c, country(c), U.filter(u => u.country === c && fits(s, u, { c: 1 })).length]).sort((a, b) => b[2] - a[2] || a[1].localeCompare(b[1]));
    return `<div class="us-form">
      <fieldset><legend>${esc(t('usg_field'))} <small>${esc(t('usg_field_p'))}</small></legend><div class="us-chips">${chip('f', '*', t('usg_any_f'), !p.subjects.length)}${SUBJ.map(k => chip('f', k, t('un_sj_' + k), p.subjects.includes(k))).join('')}</div></fieldset>
      <fieldset><legend>${esc(t('usg_country'))} <small>${esc(t('usg_country_p'))}</small></legend><div class="us-chips">${chip('c', '*', t('usg_any_c'), !p.countries.length)}${cs.map(([c, l, k]) => chip('c', c, l, p.countries.includes(c), k)).join('')}</div></fieldset>
      <fieldset><legend>${esc(t('usg_schol'))}</legend><div class="us-seg">${['any', 'some', 'full'].map(k => chip('g', k, t('usg_g_' + k), p.scholarship === k)).join('')}</div></fieldset>
      <div class="us-opts"><label>${esc(t('usg_lang'))}<select data-us-s="lang">${LANGS.map(l => `<option value="${l}"${l === s.lang ? ' selected' : ''}>${esc(t('ec_l_' + l))}</option>`).join('')}</select></label>
        <label>${esc(t('ec_model'))}<select data-us-s="model">${MODELS.map(([v, k]) => `<option value="${v}"${v === s.model ? ' selected' : ''}>${esc(t(k))}</option>`).join('')}</select></label></div>
      <div class="us-foot"><p class="us-count${n ? '' : ' none'}" aria-live="polite">${n ? `<b>${n}</b> ${esc(t('usg_n'))}` : esc(t('usg_n0'))}</p>
        <div class="us-go">${s.H.last?.result ? `<button type="button" class="btn ghost" data-us-a="back">${esc(t('usg_see'))}</button>` : ''}<button type="button" class="btn" data-us-a="go"${n && s.H.day_left > 0 ? '' : ' disabled'}>${icon('star', 16)} ${esc(t('usg_go'))}</button></div></div>
      <p class="us-left">${esc(t(s.H.day_left > 0 ? 'um_left' : 'ec_r_day', { n: s.H.day_left }))}</p></div>`;
  }
  function result(s) {
    const r = s.H.last.result, by = new Map((s.H.unis || []).map(u => [u.id, u])), have = new Set(s.H.have || []);
    const P = r.picks.filter(x => by.has(x.id)), free = P.filter(x => !have.has(x.id)), n = (f) => P.filter(x => x.fit === f).length;
    [...s.sel].forEach(id => { if (!free.some(x => x.id === id)) s.sel.delete(id); });
    const w = [s.p.subjects.map(k => t('un_sj_' + k)).join(', ') || t('usg_any_f'), s.p.countries.map(country).join(', ') || t('usg_any_c'), s.p.scholarship === 'any' ? '' : t('usg_schol') + ': ' + t('usg_g_' + s.p.scholarship).toLowerCase()].filter(Boolean);
    return `<div class="us-res"><div class="us-rh"><div><h4>${esc(t('usg_result'))}</h4><p class="us-wish">${w.map(x => `<span>${esc(x)}</span>`).join('')}</p></div>
        <button type="button" class="btn sm ghost" data-us-a="form">${icon('filter', 14)} ${esc(t('usg_change'))}</button></div>
      <div class="us-mix" role="img" aria-label="${esc(FITS.filter(n).map(f => t('um_f_' + f) + ' ' + n(f)).join(', '))}">${FITS.filter(n).map(f => `<span class="f-${f}" style="flex:${n(f)}"></span>`).join('')}</div>
      <ul class="us-leg">${FITS.filter(n).map(f => `<li class="f-${f}"><i></i>${esc(t('um_f_' + f))} <b>${n(f)}</b></li>`).join('')}</ul>
      ${r.summary ? `<p class="us-sum">${esc(r.summary)}</p>` : ''}
      <div class="us-grid">${P.map(x => card(s, x, by.get(x.id), have.has(x.id))).join('')}</div>
      ${r.missing?.length ? `<div class="us-tip">${icon('flag', 16)}<div><b>${esc(t('usg_missing'))}</b><ul>${r.missing.map(m => `<li>${esc(m)}</li>`).join('')}</ul></div></div>` : ''}
      <p class="us-left">${esc(t('usg_note'))}</p>
      <div class="us-bar">${free.length ? `<button type="button" class="us-link" data-us-a="all">${esc(t(s.sel.size === free.length ? 'usg_clear' : 'usg_all'))}</button>` : ''}
        <button type="button" class="btn ghost" data-us-a="more"${s.H.day_left > 0 ? '' : ' disabled'}>${esc(t('usg_more'))}</button>
        ${free.length ? `<button type="button" class="btn" data-us-a="add"${s.sel.size ? '' : ' disabled'}>${icon(s.sel.size ? 'plus' : 'check', 16)} ${esc(s.sel.size ? t('usg_add', { n: s.sel.size }) : t('usg_pick'))}</button>` : ''}</div></div>`;
  }
  function card(s, x, u, have) {
    const on = s.sel.has(x.id), facts = [u.ielts_min ? 'IELTS ' + u.ielts_min : '', u.sat_min ? 'SAT ' + u.sat_min : '', u.scholarship === 'full' || u.scholarship === 'partial' ? t('usg_s_' + u.scholarship) : '',
      u.cost_year ? t('usg_cost', { n: money(u.cost_year, u.cost_currency) }) : '', u.deadline ? t('um_deadline', { d: day(u.deadline) }) : ''].filter(Boolean);
    return `<article class="us-card f-${esc(x.fit)}${on ? ' on' : ''}${have ? ' have' : ''}"><label class="us-ch">${have ? `<span class="us-ok">${icon('check', 14)}</span>` : `<input type="checkbox" data-us-t="${x.id}"${on ? ' checked' : ''}>`}
        <span><b>${esc(u.name)}</b><small>${esc([country(u.country), u.city].filter(Boolean).join(' · '))}</small></span><em>${esc(t('um_f_' + x.fit))}</em></label>
      ${x.why ? `<p>${esc(x.why)}</p>` : ''}${x.check ? `<p class="us-check">${icon('alert', 14)}<span>${esc(x.check)}</span></p>` : ''}
      ${facts.length ? `<ul class="us-facts">${facts.map(f => `<li>${esc(f)}</li>`).join('')}</ul>` : ''}
      <div class="us-cf">${have ? `<b class="us-in">${esc(t('usg_have'))}</b>` : ''}${x.basis === 'general' ? `<span title="${esc(t('usg_general_p'))}">${esc(t('usg_general'))}</span>` : ''}${u.website ? `<a href="${esc(u.website)}" target="_blank" rel="noopener">${esc(t('usg_site'))} ↗</a>` : ''}</div></article>`;
  }

  async function go(s, more) {
    if (busyKey) return;
    const { data: { session } } = await sb.auth.getSession(); if (!session) return;
    busyKey = s.key; draw(s.key); let res = {}, status = 0;
    try {
      const r = await fetch(SUPABASE_URL + '/functions/v1/uni-suggest', { method: 'POST', headers: { Authorization: 'Bearer ' + session.access_token, apikey: SUPABASE_KEY, 'Content-Type': 'application/json' },
        body: JSON.stringify({ ...(s.gm ? { guest: true, student: s.gm } : { student: s.student }), prefs: { ...s.p, more: !!more }, lang: s.lang, model: s.model }) });
      status = r.status; res = await r.json().catch(() => ({}));
    } catch (e) { res = { ok: false }; }
    busyKey = null; if (res.ok) { s.sel.clear(); s.form = false; s.seen = 1; }
    await load(s); if (res.ok && added) await added(s);   // the page shows how many runs are left
    if (!res.ok) return toast(t({ 'day limit': 'ec_r_day', 'month limit': 'ec_r_month', busy: 'ec_r_busy', 'no universities': 'usg_e_none', 'not allowed': s.gm ? 'gm_r_off' : 'ec_r_not' }[res.reason] || 'usg_e_ai'), 'err');
    document.querySelector(`[data-us="${CSS.escape(s.key)}"] .us-res`)?.scrollIntoView({ block: 'start', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
  }
  async function add(s, btn) {
    btn.disabled = true;
    const { data, error } = await sb.rpc('us_add', { p_run: s.H.last.id, p_ids: [...s.sel] });
    if (error) { btn.disabled = false; return toast(/too many/.test(error.message) && s.gm ? t('gm_e_many') : niceError(error), 'err'); }
    s.sel.clear(); toast(t('usg_added', { n: data })); await load(s); if (added) await added(s);
  }
  const of = (e) => { const el = e.target.closest('[data-us]'); return el && ST.get(el.dataset.us); };
  const flip = (a, v, max) => { const i = a.indexOf(v); if (i >= 0) a.splice(i, 1); else { if (max && a.length >= max) a.shift(); a.push(v); } };
  document.addEventListener('click', (e) => {
    const s = of(e), b = e.target.closest('button'); if (!s || !b) return; const d = b.dataset, r = () => draw(s.key);
    if (d.usF) { if (d.usF === '*') s.p.subjects = []; else flip(s.p.subjects, d.usF, 3); return r(); }
    if (d.usC) { if (d.usC === '*') s.p.countries = []; else flip(s.p.countries, d.usC); return r(); }
    if (d.usG) { s.p.scholarship = d.usG; return r(); }
    const a = d.usA; if (!a) return;
    if (a === 'toggle') { s.open = !s.open; r(); if (s.open && !s.H) load(s); return; }
    if (a === 'retry') { s.err = null; r(); return load(s); }
    if (a === 'form' || a === 'back') { s.form = a === 'form'; return r(); }
    if (a === 'go') return go(s); if (a === 'more') return go(s, true); if (a === 'add') return add(s, b);
    if (a === 'all') { const have = new Set(s.H.have), ids = new Set(s.H.unis.map(u => u.id)), f = s.H.last.result.picks.filter(x => !have.has(x.id) && ids.has(x.id)); if (s.sel.size === f.length) s.sel.clear(); else f.forEach(x => s.sel.add(x.id)); r(); }
  });
  document.addEventListener('change', (e) => { const s = of(e); if (!s) return; const d = e.target.dataset;
    if (d.usT) { if (e.target.checked) s.sel.add(+d.usT); else s.sel.delete(+d.usT); draw(s.key); } else if (d.usS) s[d.usS] = e.target.value; });
  return { slot, mount };
})();
