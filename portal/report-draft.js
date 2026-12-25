// Report drafts with Claude (sql/178, Edge Function essay-coach action "report"). Loaded BEFORE reports.js.
// RDX.check() → may this person draft (counsellors + admins, ec_can); RDX.open(cb) shows the dialog: kind, period, test,
// language, model → shows the numbers Claude will get (rd_preview, numbers only, never names) → writes the draft →
// cb({title, blocks}) puts it into the report editor. Labels rd_* (report-draft-i18n.js), styles rdx- (reports.css).
const RDX = (() => {
  let ME = null, busy = false;
  const KINDS = ['counsel', 'career', 'indicators', 'qx'];
  const LANGS = [['kaa', 'Qaraqalpaqsha'], ['uz', 'O‘zbekcha'], ['ru', 'Русский'], ['en', 'English']];
  const MODELS = [['claude-sonnet-5-5', 'rd_m_sonnet'], ['claude-haiku-5-5', 'rd_m_haiku']];
  const F = { kind: 'counsel', from: '', to: '', exam: '', lang: 'kaa', model: 'claude-sonnet-5-5', period: 'month' };
  try { Object.assign(F, JSON.parse(localStorage.getItem('rdx-f') || '{}')); } catch (e) { /* ignore */ }
  const keep = () => { try { localStorage.setItem('rdx-f', JSON.stringify({ kind: F.kind, lang: F.lang, model: F.model, period: F.period })); } catch (e) { /* ignore */ } };

  async function check() {
    const { data, error } = await sb.rpc('rd_me');
    ME = !error && data?.ok ? data : null;
    return !!ME;
  }
  // period presets → from / to (school year starts 1 September)
  function range(p) {
    const now = new Date(), y = now.getFullYear(), m = now.getMonth();
    const d = (yy, mm, dd) => yy + '-' + String(mm + 1).padStart(2, '0') + '-' + String(dd).padStart(2, '0');
    const last = (yy, mm) => new Date(yy, mm + 1, 0).getDate();
    if (p === 'month') return [d(y, m, 1), localDay()];
    if (p === 'prev') { const yy = m ? y : y - 1, mm = m ? m - 1 : 11; return [d(yy, mm, 1), d(yy, mm, last(yy, mm))]; }
    if (p === 'year') return [d(m >= 8 ? y : y - 1, 8, 1), localDay()];
    return [F.from || d(y, m, 1), F.to || localDay()];
  }
  function chip(attr, val, on, text) {
    return `<button type="button" class="rdx-chip${on ? ' on' : ''}" data-${attr}="${esc(val)}" aria-pressed="${on}">${esc(text)}</button>`;
  }
  // the numbers as a readable list (keys in words where we know them)
  function factsHtml(o, depth = 0) {
    if (o == null || typeof o !== 'object') return esc(String(o));
    const ent = Array.isArray(o) ? o.map((v, i) => [String(i + 1), v]) : Object.entries(o);
    if (!ent.length) return `<i class="muted">${esc(t('rd_none'))}</i>`;
    return `<ul class="rdx-f${depth ? '' : ' top'}">${ent.map(([k, v]) => `<li><b>${esc(t('rd_k_' + k) !== 'rd_k_' + k ? t('rd_k_' + k) : k.replace(/_/g, ' '))}</b>${v != null && typeof v === 'object' ? factsHtml(v, depth + 1) : ': ' + esc(String(v))}</li>`).join('')}</ul>`;
  }

  function open(onDone) {
    if (!ME) return;
    const d = document.createElement('dialog');
    d.className = 'rdx';
    document.body.appendChild(d);
    let facts = null, sec = 0, timer = null;
    const close = () => { clearInterval(timer); d.close(); d.remove(); };
    const draw = () => {
      const [f, to] = F.period === 'custom' ? [F.from || range('month')[0], F.to || localDay()] : range(F.period);
      F.from = f; F.to = to;
      const ex = ME.exams || [];
      d.innerHTML = `<form method="dialog" class="rdx-in" onsubmit="return false">
        <div class="rdx-head"><span class="rdx-ic">${icon('star', 20)}</span><div><h2>${esc(t('rd_title'))}</h2>
          <p class="muted small">${esc(t('rd_sub'))}</p></div><button type="button" class="iconbtn" data-x title="${esc(t('rd_close'))}">${icon('x', 18)}</button></div>
        <div class="rdx-sec"><div class="rdx-lab">${esc(t('rd_kind'))}</div>
          <div class="rdx-kinds">${KINDS.map(k => `<button type="button" class="rdx-kind${F.kind === k ? ' on' : ''}" data-kind="${k}" aria-pressed="${F.kind === k}">
            <b>${esc(t('rd_k_' + k + '_t'))}</b><span>${esc(t('rd_k_' + k + '_d'))}</span></button>`).join('')}</div></div>
        ${F.kind === 'qx' ? `<div class="rdx-sec"><label class="rdx-lab" for="rdxEx">${esc(t('rd_exam'))}</label>
          ${ex.length ? `<select id="rdxEx"><option value="">${esc(t('rd_exam_pick'))}</option>${ex.map(e => `<option value="${e.id}" ${String(F.exam) === String(e.id) ? 'selected' : ''}>${esc(e.title)}${e.held_on ? ' · ' + esc(e.held_on) : ''} · ${esc(t('rd_exam_n', { n: e.results }))}</option>`).join('')}</select>`
            : `<p class="muted small">${esc(t('rd_exam_none'))}</p>`}</div>`
        : `<div class="rdx-sec"><div class="rdx-lab">${esc(t('rd_period'))}</div>
          <div class="rdx-chips">${['month', 'prev', 'year', 'custom'].map(p => chip('period', p, F.period === p, t('rd_p_' + p))).join('')}</div>
          ${F.period === 'custom' ? `<div class="rdx-dates"><input type="date" id="rdxFrom" aria-label="${esc(t('rd_k_period_from'))}" value="${esc(f)}"><span>—</span><input type="date" id="rdxTo" aria-label="${esc(t('rd_k_period_to'))}" value="${esc(to)}"></div>`
            : `<p class="muted small rdx-when">${esc(f)} — ${esc(to)}</p>`}</div>`}
        <div class="rdx-row">
          <div class="rdx-sec"><div class="rdx-lab">${esc(t('rd_lang'))}</div><div class="rdx-chips">${LANGS.map(([k, n]) => chip('lang', k, F.lang === k, n)).join('')}</div></div>
          <div class="rdx-sec"><div class="rdx-lab">${esc(t('rd_model'))}</div><div class="rdx-chips">${MODELS.map(([k, n]) => chip('model', k, F.model === k, t(n))).join('')}</div></div>
        </div>
        <details class="rdx-see" ${facts ? 'open' : ''}><summary>${icon('eye', 15)} ${esc(t('rd_see'))}</summary>
          <p class="muted small">${esc(t('rd_see_p'))}</p><div class="rdx-facts">${facts ? factsHtml(facts) : `<span class="muted small">${esc(t('rd_loading'))}</span>`}</div></details>
        <div class="rdx-foot"><span class="muted small">${busy ? esc(t('rd_working', { s: sec })) : esc(t('rd_left', { n: ME.day_left }))}</span>
          <button type="button" class="btn" data-go ${busy || (F.kind === 'qx' && !F.exam) || !ME.day_left ? 'disabled' : ''}>${busy ? '<span class="rdx-spin"></span>' : icon('star', 16)} ${esc(t(busy ? 'rd_writing' : 'rd_go'))}</button></div>
      </form>`;
    };
    const loadFacts = async () => {
      facts = null;
      if (F.kind === 'qx' && !F.exam) return;
      const want = JSON.stringify([F.kind, F.from, F.to, F.exam]);
      const { data, error } = await sb.rpc('rd_preview', { p_kind: F.kind, p_from: F.kind === 'qx' ? null : F.from, p_to: F.kind === 'qx' ? null : F.to, p_exam: F.kind === 'qx' ? +F.exam : null });
      if (want !== JSON.stringify([F.kind, F.from, F.to, F.exam]) || !d.open) return;
      facts = error ? { error: niceError(error) } : data;
      const box = d.querySelector('.rdx-facts'); if (box) box.innerHTML = factsHtml(facts);
    };
    const redraw = () => { draw(); loadFacts(); };
    d.addEventListener('click', async (e) => {
      if (e.target === d || e.target.closest('[data-x]')) { if (!busy) close(); return; }
      const k = e.target.closest('[data-kind]'); if (k && !busy) { F.kind = k.dataset.kind; keep(); return redraw(); }
      const p = e.target.closest('[data-period]'); if (p && !busy) { F.period = p.dataset.period; keep(); return redraw(); }
      const l = e.target.closest('[data-lang]'); if (l && !busy) { F.lang = l.dataset.lang; keep(); return draw(); }
      const m = e.target.closest('[data-model]'); if (m && !busy) { F.model = m.dataset.model; keep(); return draw(); }
      if (e.target.closest('[data-go]') && !busy) {
        const { data: { session } } = await sb.auth.getSession(); if (!session) return toast(t('rd_e_login'), 'err');
        busy = true; sec = 0; draw();
        timer = setInterval(() => { sec++; const s = d.querySelector('.rdx-foot .muted'); if (s) s.textContent = t('rd_working', { s: sec }); }, 1000);
        let res = null, status = 0;
        try {
          const r = await fetch(SUPABASE_URL + '/functions/v1/essay-coach', { method: 'POST',
            headers: { Authorization: 'Bearer ' + session.access_token, apikey: SUPABASE_KEY, 'Content-Type': 'application/json' },
            body: JSON.stringify({ action: 'report', kind: F.kind, from: F.kind === 'qx' ? null : F.from, to: F.kind === 'qx' ? null : F.to,
              exam: F.kind === 'qx' ? +F.exam : null, lang: F.lang, model: F.model }) });
          status = r.status; res = await r.json().catch(() => ({}));
        } catch (err) { res = { ok: false, reason: 'ai' }; }
        clearInterval(timer); busy = false;
        await check();
        if (res?.ok && res.result?.blocks?.length) { close(); onDone(res.result); return; }
        draw(); loadFacts();
        toast(t(status === 404 && !res?.reason ? 'rd_e_fn' : ({ 'day limit': 'rd_e_day', 'month limit': 'rd_e_month', busy: 'rd_e_busy', 'not allowed': 'rd_e_not', 'no test': 'rd_exam_pick', login: 'rd_e_login' }[res?.reason] || 'rd_e_ai')), 'err');
      }
    });
    d.addEventListener('change', (e) => {
      if (e.target.id === 'rdxEx') { F.exam = e.target.value; redraw(); }
      if (e.target.id === 'rdxFrom' || e.target.id === 'rdxTo') { F.from = d.querySelector('#rdxFrom').value; F.to = d.querySelector('#rdxTo').value; loadFacts(); }
    });
    d.addEventListener('cancel', (e) => { e.preventDefault(); if (!busy) close(); });
    redraw();
    d.showModal();
  }
  return { check, open, _F: F, _facts: (o) => factsHtml(o) };
})();
