// Student page (student.html), tab "Match": Claude sorts the student's university applications into safety / match / reach
// (sql/175, Edge Function essay-coach with action "match"). Same people and switch rules as the essay coach: shown when
// ECO.show() (counsellors + admins) and FEATURES.essay. Loaded BEFORE student.js, after student-essay.js.
// The page reads only um_home / um_apply. Claude only PROPOSES: a person saves a category to the tracker (um_apply).
// What Claude saw is shown on the page ("What Claude sees"), the same facts that were sent. Text only through esc().
// Labels um_* (essay-i18n.js), styles um- (essay.css).
const UMX = (function () {
  const FIT = { safety: 'g5', match: 'g4', reach: 'g3', unknown: 'off' };
  const MODELS = [['claude-haiku-5-5', 'ec_m_haiku'], ['claude-sonnet-5-5', 'ec_m_sonnet']], LANGS = ['en', 'kaa', 'uz', 'ru'];
  let H = null, forId = null, err = null, busy = false, working = 0, timer = null, lang = null, model = null;

  function show() { return typeof ECO !== 'undefined' && ECO.show(); }
  function reset() { H = null; forId = null; err = null; }
  function pane() {
    if (forId === S.id && H) setTimeout(draw, 0); else load();
    return `<div id="umx" class="ec"><div class="card skel" style="height:200px"></div></div>`;
  }
  async function load() {
    if (busy) return; busy = true; forId = S.id;
    try { const { data, error } = await sb.rpc('um_home', { p_student: S.id }); if (error) throw error; H = data; err = null; }
    catch (e) { err = e; H = null; }
    busy = false; if (location.hash === '#match') draw();
  }
  const when = (x) => { try { return new Date(x).toLocaleString('ru-RU', { timeZone: 'Asia/Tashkent', day: '2-digit', month: '2-digit', year: 'numeric', hour: '2-digit', minute: '2-digit' }); } catch (e) { return ''; } };
  const day = (d) => d ? String(d).split('-').reverse().join('.') : '';
  const fitChip = (f) => `<span class="um-fit ${FIT[f] || 'off'}">${esc(t('um_f_' + (FIT[f] ? f : 'unknown')))}</span>`;

  function draw() {
    const box = document.getElementById('umx'); if (!box) return;
    if (err) { box.innerHTML = `<div class="card">${emptyState('alert', niceError(err))}<p class="ec-c"><button type="button" class="btn sm" data-um="retry">${esc(t('jr_retry'))}</button></p></div>`; hydrateIcons(box); return; }
    if (!H) return;
    const f = H.facts || {}, apps = f.applications || [], last = H.last, res = last && last.result;
    if (!lang) lang = (last && last.lang) || (LANG === 'kaa' || LANG === 'uz' || LANG === 'ru' ? LANG : 'en');
    const chip = (g, v, label, cur) => `<button type="button" class="ec-chip${v === cur ? ' on' : ''}" data-um-${g}="${esc(v)}" aria-pressed="${v === cur}">${esc(label)}</button>`;
    const cur = model || (typeof ECO !== 'undefined' && ECO._me && ECO._me()?.model) || MODELS[0][0];
    box.innerHTML = `<section class="card ec-hero"><span class="ec-hi">${icon('compass', 22)}</span><div><h3>${esc(t('um_title'))}</h3><p class="muted">${esc(t('um_sub'))}</p>
        <p class="ec-priv small">${icon('lock', 14)} ${esc(t('um_private'))}</p></div></section>
      ${facts(f)}
      ${USG.slot({ student: S.id })}
      <section class="card ec-form"><div class="ec-row ec-opts">
          <div><span class="ec-lab">${esc(t('ec_lang'))}</span><div class="ec-chips">${LANGS.map(l => chip('lang', l, t('ec_l_' + l), lang)).join('')}</div></div>
          <div><span class="ec-lab">${esc(t('ec_model'))}</span><div class="ec-chips">${MODELS.map(([v, k]) => chip('model', v, t(k), cur)).join('')}</div></div></div>
        <div class="ec-go">${working ? `<div class="ec-wait"><span class="ec-spin" aria-hidden="true"></span><div><b>${esc(t('um_working'))}</b><small class="muted">${esc(t('ec_working_p'))} <span id="umSec">${working}</span> s</small></div></div>`
          : apps.length ? `<button type="button" class="btn" data-um="go">${icon('compass', 16)} ${esc(t(res ? 'um_again' : 'um_go'))}</button>` : ''}
          ${apps.length ? `<p class="ec-left small muted">${esc(t('um_left', { n: H.day_left }))}</p>` : `<p class="muted">${esc(t('um_noapps'))}</p>`}</div></section>
      ${res ? result(res, last, apps) : ''}`;
    hydrateIcons(box); USG.mount(async () => { forId = null; await load(); });
  }
  // exactly what Claude gets
  function facts(f) {
    const certs = f.certificates || [], avg = f.averages || [], apps = f.applications || [];
    return `<details class="card um-facts"${(H.last ? '' : ' open')}><summary>${icon('eye', 16)} ${esc(t('um_sees'))}
        <small class="muted">${esc(t('um_sees_n', { a: certs.length, b: apps.length }))}</small></summary>
      <div class="um-grid">
        <div><h4>${esc(t('um_certs'))}</h4>${certs.length ? `<ul class="um-tags">${certs.map(c => `<li>${esc([c.type, c.subject, c.level, c.result].filter(Boolean).join(' · '))}</li>`).join('')}</ul>` : `<p class="muted small">${esc(t('um_none'))}</p>`}</div>
        <div><h4>${esc(t('um_avgs'))}</h4>${avg.length ? `<ul class="um-avg">${avg.slice(0, 12).map(a => `<li><span>${esc(a.subject)}</span><span class="ec-bar"><i class="${a.avg10 >= 8.5 ? 'g5' : a.avg10 >= 7 ? '' : a.avg10 >= 5 ? 'g3' : 'g2'}" style="width:${a.avg10 * 10}%"></i></span><b>${a.avg10}</b></li>`).join('')}</ul>` : `<p class="muted small">${esc(t('um_none'))}</p>`}</div>
      </div>
      <h4>${esc(t('um_apps'))}</h4>${apps.length ? `<ul class="um-reqs">${apps.map(a => { const r = a.requirements || {};
        return `<li><b>${esc(a.university)}</b> <small class="muted">${esc([a.country, a.program, a.deadline ? day(a.deadline) : ''].filter(Boolean).join(' · '))}</small>
          <small>${esc([r.ielts_min ? 'IELTS ' + r.ielts_min : '', r.sat_min ? 'SAT ' + r.sat_min : '', r.tests || ''].filter(Boolean).join(' · ') || t('um_noreq'))}</small></li>`; }).join('')}</ul>` : `<p class="muted small">${esc(t('um_noapps'))}</p>`}
    </details>`;
  }
  function result(res, last, apps) {
    const byId = new Map(apps.map(a => [a.id, a])), n = { safety: 0, match: 0, reach: 0, unknown: 0 };
    res.apps.forEach(x => { n[x.fit in n ? x.fit : 'unknown']++; });
    const diff = res.apps.filter(x => byId.has(x.id) && x.fit !== 'unknown' && byId.get(x.id).now_category !== x.fit);
    return `<section class="card um-sum"><div class="um-mix">${['safety', 'match', 'reach', 'unknown'].map(k => `<div class="um-m ${FIT[k]}"><b>${n[k]}</b><span>${esc(t('um_f_' + k))}</span></div>`).join('')}</div>
        <p class="ec-over-t">${esc(res.summary)}</p>${res.profile ? `<p class="small muted">${icon('user', 14)} ${esc(res.profile)}</p>` : ''}
        <p class="small muted">${esc([when(last.created_at), last.author, last.model.replace('claude-', '')].filter(Boolean).join(' · '))}</p>
        ${diff.length ? `<p><button type="button" class="btn sm" data-um="all">${icon('check', 15)} ${esc(t('um_save_all', { n: diff.length }))}</button></p>` : ''}</section>
      <ol class="um-list">${res.apps.map(x => { const a = byId.get(x.id);
        const gone = !a, same = a && a.now_category === x.fit;
        return `<li class="card um-app">
          <div class="um-h"><div><b>${esc(a ? a.university : t('um_gone'))}</b><small class="muted">${esc(a ? [a.country, a.program, a.deadline ? t('um_deadline', { d: day(a.deadline) }) : ''].filter(Boolean).join(' · ') : '')}</small></div>${fitChip(x.fit)}</div>
          ${x.why ? `<p>${esc(x.why)}</p>` : ''}
          ${x.missing.length ? `<ul class="um-miss">${x.missing.map(m => `<li>${icon('alert', 13)} ${esc(m)}</li>`).join('')}</ul>` : ''}
          ${x.next ? `<p class="ec-how"><span>${esc(t('ec_how'))}:</span> ${esc(x.next)}</p>` : ''}
          ${gone ? '' : `<div class="um-act"><small class="muted">${esc(t('um_now'))}: ${a.now_category ? fitChip(a.now_category) : esc(t('um_unset'))}</small>
            ${x.fit !== 'unknown' && !same ? `<button type="button" class="btn ghost sm" data-um-save="${x.id}" data-cat="${x.fit}">${icon('check', 14)} ${esc(t('um_save'))}</button>` : ''}</div>`}
        </li>`; }).join('')}</ol>
      ${res.gaps.length ? `<section class="card ec-qs"><h3>${icon('flag', 18)} ${esc(t('um_gaps'))}</h3><ol>${res.gaps.map(g => `<li>${esc(g)}</li>`).join('')}</ol></section>` : ''}`;
  }

  async function go() {
    if (working) return;
    const { data: { session } } = await sb.auth.getSession(); if (!session) return;
    working = 1; draw(); const t0 = Date.now();
    timer = setInterval(() => { working = Math.max(1, Math.round((Date.now() - t0) / 1000)); const e = document.getElementById('umSec'); if (e) e.textContent = working; }, 1000);
    let res = {}, status = 0;
    try {
      const r = await fetch(SUPABASE_URL + '/functions/v1/essay-coach', { method: 'POST',
        headers: { Authorization: 'Bearer ' + session.access_token, apikey: SUPABASE_KEY, 'Content-Type': 'application/json' },
        body: JSON.stringify({ action: 'match', student: S.id, lang, model }) });
      status = r.status; res = await r.json().catch(() => ({}));
    } catch (e) { res = { ok: false, reason: 'ai' }; }
    clearInterval(timer); working = 0;
    if (status === 404 && !res.reason) { draw(); return toast(t('ec_r_fn'), 'err'); }
    forId = null; await load();
    if (!res.ok) toast(t({ 'day limit': 'ec_r_day', 'month limit': 'ec_r_month', busy: 'ec_r_busy', 'no applications': 'um_noapps', 'not allowed': 'ec_r_not' }[res.reason] || 'ec_r_ai'), 'err');
  }
  async function save(ids) {
    let bad = null;
    for (const [id, cat] of ids) {
      const { error } = await sb.rpc('um_apply', { p_app: id, p_category: cat });
      if (error) { bad = error; break; }
    }
    forId = null; await load(); if (bad) toast(niceError(bad), 'err'); else toast(t('ec_saved'));
  }

  document.addEventListener('click', (e) => {
    if (!e.target.closest('#umx')) return;
    const lg = e.target.closest('[data-um-lang]'); if (lg) { lang = lg.dataset.umLang; return draw(); }
    const md = e.target.closest('[data-um-model]'); if (md) { model = md.dataset.umModel; return draw(); }
    const sv = e.target.closest('[data-um-save]'); if (sv) return save([[+sv.dataset.umSave, sv.dataset.cat]]);
    const b = e.target.closest('[data-um]'); if (!b) return;
    if (b.dataset.um === 'retry') { forId = null; return load(); }
    if (b.dataset.um === 'go') return go();
    if (b.dataset.um === 'all' && H?.last?.result) {
      const now = new Map((H.facts.applications || []).map(a => [a.id, a.now_category]));
      return save(H.last.result.apps.filter(x => now.has(x.id) && x.fit !== 'unknown' && now.get(x.id) !== x.fit).map(x => [x.id, x.fit]));
    }
  });
  return { show, reset, pane };
})();
