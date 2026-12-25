// Student page (student.html), tab "Essay" (loaded BEFORE student.js, which awaits ECO.check() in load()): the essay coach (sql/174, Edge Function portal/functions/essay-coach).
// Only counsellors (cns_staff) and admins: ec_me() decides, the answer is kept in sessionStorage 'kq-ec' so the tab can be
// drawn at once (student.js awaits ECO.check() before the first draw). Feature switch FEATURES.essay.
// The page reads no table: ec_me / ec_apps / ec_list / ec_get / ec_delete / ec_set. The check itself goes through the Edge
// Function (the API key never reaches the browser). The model's text is shown only through esc().
// Unsent form (essay, question, limit) is kept in localStorage 'ec-draft-<student id>' until a check succeeds.
// Labels ec_* (essay-i18n.js), styles ec- (essay.css).
const ECO = (function () {
  const KEY = 'kq-ec', SC = ['prompt', 'story', 'structure', 'voice', 'language'], LANGS = ['en', 'kaa', 'uz', 'ru'];
  const MODELS = [['claude-haiku-5-5', 'ec_m_haiku'], ['claude-sonnet-5-5', 'ec_m_sonnet']];
  let ME_EC = null, LIST = null, APPS = [], forId = null, CUR = null, err = null, busy = false, working = 0, timer = null;
  let F = { app: '', prompt: '', limit: '', essay: '', lang: 'en', model: '' };

  const on = () => typeof FEATURES !== 'undefined' && FEATURES.essay === true;
  function can() { try { return sessionStorage.getItem(KEY) === '1'; } catch (e) { return false; } }
  // asked once per tab (cheap); a missing sql/174 simply means "no tab"
  async function check() {
    if (!on()) return false;
    try { const { data, error } = await sb.rpc('ec_me'); if (error) throw error; ME_EC = data; sessionStorage.setItem(KEY, data && data.can ? '1' : '0'); }
    catch (e) { try { sessionStorage.setItem(KEY, '0'); } catch (x) { /* private mode */ } }
    return can();
  }
  function show() { return on() && can(); }
  function reset() { LIST = null; APPS = []; forId = null; CUR = null; err = null; }

  const words = (s) => (String(s || '').trim().match(/\S+/g) || []).length;
  const when = (x) => { try { return new Date(x).toLocaleString('ru-RU', { timeZone: 'Asia/Tashkent', day: '2-digit', month: '2-digit', year: 'numeric', hour: '2-digit', minute: '2-digit' }); } catch (e) { return ''; } };
  const sum = (s) => s ? SC.reduce((a, k) => a + (+s[k] || 0), 0) : null;
  const usd = (x) => (Math.round((+x || 0) * 100) / 100).toFixed(2);
  const draftKey = () => 'ec-draft-' + S.id;
  function loadDraft() { try { const d = JSON.parse(localStorage.getItem(draftKey()) || 'null'); if (d) F = { ...F, ...d }; } catch (e) { /* none */ } }
  function saveDraft() { try { localStorage.setItem(draftKey(), JSON.stringify({ app: F.app, prompt: F.prompt, limit: F.limit, essay: F.essay, lang: F.lang })); } catch (e) { /* full */ } }
  function dropDraft() { try { localStorage.removeItem(draftKey()); } catch (e) { /* none */ } }

  function pane() {
    if (forId === S.id && LIST) setTimeout(draw, 0);
    else load();
    return `<div id="eco" class="ec"><div class="card skel" style="height:220px"></div></div>`;
  }
  async function load() {
    if (busy) return; busy = true; forId = S.id; F = { app: '', prompt: '', limit: '', essay: '', lang: 'en', model: '' }; loadDraft();
    try {
      const [l, a, m] = await Promise.all([sb.rpc('ec_list', { p_student: S.id }), sb.rpc('ec_apps', { p_student: S.id }), sb.rpc('ec_me')]);
      if (l.error) throw l.error; if (a.error) throw a.error; if (m.error) throw m.error;
      LIST = l.data || []; APPS = a.data || []; ME_EC = m.data; err = null;
    } catch (e) { err = e; LIST = null; }
    busy = false; if (location.hash === '#essay') draw();
  }
  async function refresh() {
    const [l, m] = await Promise.all([sb.rpc('ec_list', { p_student: S.id }), sb.rpc('ec_me')]);
    if (!l.error) LIST = l.data || []; if (!m.error) ME_EC = m.data;
  }

  function draw() {
    const box = document.getElementById('eco'); if (!box) return;
    if (err) { box.innerHTML = `<div class="card">${emptyState('alert', niceError(err))}<p class="ec-c"><button type="button" class="btn sm" data-ec="retry">${esc(t('jr_retry'))}</button></p></div>`; hydrateIcons(box); return; }
    if (!LIST) return;
    if (ME_EC && !ME_EC.can) { box.innerHTML = `<div class="card">${emptyState('lock', t('ec_r_not'))}</div>`; hydrateIcons(box); return; }
    box.innerHTML = CUR ? review(CUR) : home();
    hydrateIcons(box);
    if (!CUR) count();
  }

  // ---------- home: the form + earlier checks ----------
  function chip(group, val, label, cur) { return `<button type="button" class="ec-chip${val === cur ? ' on' : ''}" data-ec-${group}="${esc(val)}" aria-pressed="${val === cur}">${esc(label)}</button>`; }
  function home() {
    const m = ME_EC || {}, model = F.model || m.model || MODELS[0][0];
    const left = m.can ? `<p class="ec-left small muted">${esc(t('ec_left', { n: m.day_left ?? '—', a: usd(m.month_spent), b: usd(m.month_usd) }))}</p>` : '';
    return `<section class="card ec-hero"><span class="ec-hi">${icon('edit', 22)}</span><div><h3>${esc(t('ec_title'))}</h3><p class="muted">${esc(t('ec_sub'))}</p>
        <p class="ec-priv small">${icon('lock', 14)} ${esc(t('ec_private'))}</p></div></section>
      <section class="card ec-form" id="ecForm"><h3>${esc(t('ec_new'))}</h3>
        <div class="ec-row">
          <label class="ec-f"><span>${esc(t('ec_app'))}</span><select id="ecApp"><option value="">${esc(t('ec_app_none'))}</option>
            ${APPS.map(a => `<option value="${a.id}"${String(a.id) === String(F.app) ? ' selected' : ''}>${esc(a.uni + (a.program ? ' · ' + a.program : ''))}</option>`).join('')}</select></label>
          <label class="ec-f ec-lim"><span>${esc(t('ec_limit'))}</span><input id="ecLimit" type="number" min="50" max="3000" step="10" inputmode="numeric" value="${esc(F.limit)}" placeholder="650"></label>
        </div>
        <label class="ec-f"><span>${esc(t('ec_prompt'))}</span><textarea id="ecPrompt" rows="2" maxlength="2000" placeholder="${esc(t('ec_prompt_ph'))}">${esc(F.prompt)}</textarea></label>
        <label class="ec-f"><span>${esc(t('ec_essay'))}</span><textarea id="ecEssay" rows="12" maxlength="20000" placeholder="${esc(t('ec_essay_ph'))}">${esc(F.essay)}</textarea></label>
        <p class="ec-count" id="ecCount" aria-live="polite"></p>
        <div class="ec-row ec-opts">
          <div><span class="ec-lab">${esc(t('ec_lang'))}</span><div class="ec-chips" role="group">${LANGS.map(l => chip('lang', l, t('ec_l_' + l), F.lang)).join('')}</div></div>
          <div><span class="ec-lab">${esc(t('ec_model'))}</span><div class="ec-chips" role="group">${MODELS.map(([v, k]) => chip('model', v, t(k), model)).join('')}</div></div>
        </div>
        <div class="ec-go" id="ecGo">${working ? workingHtml() : `<button type="button" class="btn" data-ec="go">${icon('send', 16)} ${esc(t('ec_go'))}</button>`}${left}</div>
      </section>
      <section class="card"><h3>${esc(t('ec_history'))}</h3>${LIST.length ? `<ol class="ec-list">${LIST.map(item).join('')}</ol>` : emptyState('edit', t('ec_none'))}</section>
      ${m.admin ? settings(m) : ''}`;
  }
  function workingHtml() { return `<div class="ec-wait"><span class="ec-spin" aria-hidden="true"></span><div><b>${esc(t('ec_working'))}</b><small class="muted">${esc(t('ec_working_p'))} <span id="ecSec">${working}</span> s</small></div></div>`; }
  function prevOf(id) {
    const i = LIST.findIndex(x => x.id === id), me = LIST[i]; if (!me) return null;
    return LIST.slice(i + 1).find(x => x.status === 'done' && x.scores && ((me.prompt && x.prompt === me.prompt) || (me.uni && x.uni === me.uni))) || null;
  }
  function delta(a, b) { if (a == null || b == null || a === b) return ''; const d = a - b; return `<span class="ec-d ${d > 0 ? 'up' : 'dn'}">${d > 0 ? '+' : '−'}${Math.abs(d)}</span>`; }
  function item(x) {
    const tot = sum(x.scores), p = prevOf(x.id);
    return `<li><button type="button" class="ec-item" data-ec-open="${x.id}">
      <span class="ec-score ${x.status === 'done' ? band(tot) : 'off'}">${x.status === 'done' ? `<b>${tot}</b><small>/25</small>` : icon(x.status === 'failed' ? 'alert' : 'clock', 16)}</span>
      <span class="ec-it"><b>${esc(x.uni || x.prompt || t('ec_essay_h'))}</b>
        <small class="muted">${esc(when(x.created_at))} · ${esc(x.author || '—')} · ${esc(t('ec_words', { n: x.words }))}${x.status === 'failed' ? ' · ' + esc(t('ec_failed')) : ''}</small>
        ${x.status === 'done' ? `<span class="ec-mini">${SC.map(k => `<i style="--v:${(+x.scores[k] || 0) * 20}%" title="${esc(t('ec_s_' + k))}: ${x.scores[k]}"></i>`).join('')}</span>` : ''}</span>
      ${p ? delta(tot, sum(p.scores)) : ''}${icon('chevRight', 16)}</button></li>`;
  }
  const band = (tot) => tot >= 20 ? 'g5' : tot >= 15 ? 'g4' : tot >= 10 ? 'g3' : 'g2';
  function settings(m) {
    return `<details class="card ec-set"><summary>${icon('sliders', 16)} ${esc(t('ec_set'))}</summary><div class="ec-row">
      <label class="ec-f"><span>${esc(t('ec_set_model'))}</span><select id="ecSModel">${MODELS.map(([v, k]) => `<option value="${v}"${v === m.model ? ' selected' : ''}>${esc(t(k))}</option>`).join('')}</select></label>
      <label class="ec-f"><span>${esc(t('ec_set_day'))}</span><input id="ecSDay" type="number" min="1" max="500" value="${m.day_n}"></label>
      <label class="ec-f"><span>${esc(t('ec_set_month'))}</span><input id="ecSMonth" type="number" min="1" max="100" step="1" value="${m.month_usd}"></label>
      </div><p><button type="button" class="btn sm" data-ec="set">${esc(t('ec_save'))}</button></p></details>`;
  }
  function count() {
    const el = document.getElementById('ecCount'); if (!el) return;
    const n = words(F.essay), lim = +F.limit || 0, over = lim && n > lim ? n - lim : 0;
    el.innerHTML = `${esc(t('ec_words', { n }))}${lim ? ` / ${lim}` : ''}${over ? ` · <b class="ec-over">${esc(t('ec_over', { n: over }))}</b>` : ''}`;
    if (lim) el.insertAdjacentHTML('beforeend', `<span class="ec-bar"><i class="${over ? 'over' : ''}" style="width:${Math.min(100, n * 100 / lim)}%"></i></span>`);
  }

  // ---------- one check ----------
  function marked(essay, notes) {
    const low = essay.toLowerCase(), spans = [];
    notes.forEach((n, i) => {
      const q = (n.quote || '').trim(); if (q.length < 3) return;
      let at = essay.indexOf(q); if (at < 0) at = low.indexOf(q.toLowerCase());
      if (at >= 0 && !spans.some(s => at < s.b && at + q.length > s.a)) spans.push({ a: at, b: at + q.length, n: i + 1 });
    });
    spans.sort((x, y) => x.a - y.a);
    let html = '', pos = 0;
    const txt = (s) => esc(s).replace(/\n/g, '<br>');
    spans.forEach(s => { html += txt(essay.slice(pos, s.a)) + `<mark class="ec-mk" id="ecM${s.n}"><sup>${s.n}</sup>${txt(essay.slice(s.a, s.b))}</mark>`; pos = s.b; });
    return { html: html + txt(essay.slice(pos)), found: new Set(spans.map(s => s.n)) };
  }
  function review(r) {
    const f = r.feedback || {}, s = f.scores || {}, tot = sum(f.scores), prev = prevOf(r.id), ps = prev && prev.scores;
    const head = `<p class="ec-c-l"><button type="button" class="btn ghost sm" data-ec="back">${icon('arrowLeft', 15)} ${esc(t('ec_back'))}</button></p>`;
    const meta = [r.uni, when(r.created_at), r.author, t('ec_words', { n: r.words }) + (r.word_limit ? ' / ' + r.word_limit : ''), r.model.replace('claude-', '')].filter(Boolean).map(esc).join(' · ');
    if (r.status !== 'done') return head + `<div class="card">${emptyState('alert', r.status === 'failed' ? t('ec_r_ai') : t('ec_working'))}<p class="small muted ec-c">${esc(meta)}</p>
      <p class="ec-c"><button type="button" class="btn sm" data-ec="redraft">${esc(t('ec_redraft'))}</button> <button type="button" class="btn ghost sm" data-ec="del">${icon('trash', 15)} ${esc(t('ec_del'))}</button></p></div>`;
    const mk = marked(r.essay || '', f.notes || []);
    return head + `<section class="card ec-sum">
        <div class="ec-ring ${band(tot)}" style="--p:${tot * 4}"><b>${tot}</b><small>/25</small></div>
        <div class="ec-sum-t"><span class="ec-fit ${esc(f.fit)}">${icon(f.fit === 'yes' ? 'check' : f.fit === 'no' ? 'x' : 'alert', 14)} ${esc(t('ec_fit_' + f.fit))}</span>
          <p class="ec-over-t">${esc(f.overall)}</p>${f.fit_note ? `<p class="small muted">${esc(f.fit_note)}</p>` : ''}
          ${r.prompt ? `<p class="small ec-q">${icon('help', 14)} ${esc(r.prompt)}</p>` : ''}<p class="small muted">${meta}</p></div>
        <div class="ec-bars">${SC.map(k => `<div class="ec-sc"><span>${esc(t('ec_s_' + k))}</span><span class="ec-bar"><i class="${band(s[k] * 5)}" style="width:${s[k] * 20}%"></i></span><b>${s[k]}</b>${ps ? delta(s[k], +ps[k]) : ''}</div>`).join('')}
          ${ps ? `<small class="muted">${esc(t('ec_vs'))}</small>` : ''}</div>
      </section>
      <div class="ec-cols">
        <section class="card ec-good"><h3>${icon('check', 18)} ${esc(t('ec_strengths'))}</h3><ul>${(f.strengths || []).map(x => `<li>${esc(x)}</li>`).join('')}</ul></section>
        <section class="card ec-fix"><h3>${icon('flag', 18)} ${esc(t('ec_priorities'))}</h3><ol>${(f.priorities || []).map(p => `<li><b>${esc(p.title)}</b>${p.why ? `<p>${esc(p.why)}</p>` : ''}${p.how ? `<p class="ec-how"><span>${esc(t('ec_how'))}:</span> ${esc(p.how)}</p>` : ''}</li>`).join('')}</ol></section>
      </div>
      <section class="card ec-text"><h3>${icon('notebook', 18)} ${esc(t('ec_notes'))}</h3><div class="ec-two">
        <div class="ec-essay" lang="en">${mk.html}</div>
        <ol class="ec-notes">${(f.notes || []).map((n, i) => `<li${mk.found.has(i + 1) ? ` data-ec-mk="${i + 1}"` : ''}><span class="ec-n">${i + 1}</span><div>${n.quote ? `<q>${esc(n.quote)}</q>` : ''}<p>${esc(n.comment)}</p></div></li>`).join('')}</ol></div></section>
      ${(f.questions || []).length ? `<section class="card ec-qs"><h3>${icon('help', 18)} ${esc(t('ec_questions'))}</h3><ol>${f.questions.map(q => `<li>${esc(q)}</li>`).join('')}</ol></section>` : ''}
      <p class="ec-acts"><button type="button" class="btn" data-ec="copy">${icon('paste', 15)} ${esc(t('ec_copy'))}</button>
        <button type="button" class="btn ghost" data-ec="redraft">${icon('edit', 15)} ${esc(t('ec_redraft'))}</button>
        <button type="button" class="btn ghost" data-ec="print">${icon('file', 15)} ${esc(t('ec_print'))}</button>
        <button type="button" class="btn ghost danger" data-ec="del">${icon('trash', 15)} ${esc(t('ec_del'))}</button></p>`;
  }
  // plain text for Telegram (labels in the page's language, feedback in its own)
  function plain(r) {
    const f = r.feedback, s = f.scores, L2 = [];
    L2.push(t('ec_title') + (r.uni ? ' — ' + r.uni : ''), t('ec_total', { n: sum(s) }) + ' · ' + t('ec_fit_' + f.fit), '', f.overall, '');
    L2.push(SC.map(k => `${t('ec_s_' + k)}: ${s[k]}/5`).join('\n'), '');
    if (f.strengths.length) L2.push(t('ec_strengths') + ':', ...f.strengths.map(x => '• ' + x), '');
    if (f.priorities.length) L2.push(t('ec_priorities') + ':', ...f.priorities.map((p, i) => `${i + 1}. ${p.title}${p.why ? ' — ' + p.why : ''}${p.how ? '\n   → ' + p.how : ''}`), '');
    if (f.notes.length) L2.push(t('ec_notes') + ':', ...f.notes.map((n, i) => `${i + 1}. ${n.quote ? '“' + n.quote + '” — ' : ''}${n.comment}`), '');
    if (f.questions.length) L2.push(t('ec_questions') + ':', ...f.questions.map(q => '? ' + q));
    return L2.join('\n').trim();
  }
  function printIt(r) {
    const w = window.open('', '_blank'); if (!w) return;
    const body = esc(plain(r)).replace(/\n/g, '<br>'), essay = esc(r.essay).replace(/\n/g, '<br>');
    w.document.write(`<!DOCTYPE html><html><head><meta charset="utf-8"><title>${esc(t('ec_title'))}</title><style>body{font:12pt/1.45 Georgia,serif;max-width:720px;margin:24px auto;padding:0 16px;color:#111}h2{font-size:14pt;margin:24px 0 8px}</style></head>
      <body><h1 style="font-size:16pt">${esc(S.full_name)}</h1><p>${body}</p><h2>${esc(t('ec_essay_h'))}</h2><p>${essay}</p></body></html>`);
    w.document.close(); w.focus(); setTimeout(() => w.print(), 300);
  }

  // ---------- actions ----------
  async function open(id) {
    const { data, error } = await sb.rpc('ec_get', { p_id: id });
    if (error || !data) return toast(error ? niceError(error) : t('something_wrong'), 'err');
    CUR = data; draw(); window.scrollTo({ top: document.getElementById('eco').offsetTop - 70, behavior: 'smooth' });
  }
  async function go() {
    if (working) return;
    if (F.essay.trim().length < 50) return toast(t('ec_short'), 'err');
    const { data: { session } } = await sb.auth.getSession(); if (!session) return toast(t('ec_r_not'), 'err');
    working = 1; draw(); const t0 = Date.now(), sent = F.essay;
    timer = setInterval(() => { working = Math.max(1, Math.round((Date.now() - t0) / 1000)); const e = document.getElementById('ecSec'); if (e) e.textContent = working; }, 1000);
    let res = null, status = 0;
    try {
      const r = await fetch(SUPABASE_URL + '/functions/v1/essay-coach', { method: 'POST',
        headers: { Authorization: 'Bearer ' + session.access_token, apikey: SUPABASE_KEY, 'Content-Type': 'application/json' },
        body: JSON.stringify({ student: S.id, app: F.app ? +F.app : null, prompt: F.prompt, limit: F.limit ? +F.limit : null, essay: F.essay, lang: F.lang, model: F.model || ME_EC?.model }) });
      status = r.status; res = await r.json().catch(() => ({}));
    } catch (e) { res = { ok: false, reason: 'ai' }; }
    clearInterval(timer); working = 0;
    if (status === 404 && !res.reason) { draw(); return toast(t('ec_r_fn'), 'err'); }
    await refresh();
    if (res.ok) { if (F.essay === sent) { dropDraft(); F.essay = ''; } return open(res.id); }   // text changed while Claude was reading stays
    draw();
    toast(t({ 'day limit': 'ec_r_day', 'month limit': 'ec_r_month', busy: 'ec_r_busy', 'essay too short': 'ec_short', 'not allowed': 'ec_r_not' }[res.reason] || 'ec_r_ai'), 'err');
  }
  function redraft(r) {
    F = { app: r.application_id ? String(r.application_id) : '', prompt: r.prompt || '', limit: r.word_limit ? String(r.word_limit) : '', essay: r.essay || '', lang: r.lang || 'en', model: F.model };
    saveDraft(); CUR = null; draw();
    const e = document.getElementById('ecEssay'); if (e) { e.scrollIntoView({ behavior: 'smooth', block: 'center' }); e.focus({ preventScroll: true }); }
  }

  document.addEventListener('click', async (e) => {
    if (!e.target.closest('#eco')) return;
    const o = e.target.closest('[data-ec-open]'); if (o) return open(+o.dataset.ecOpen);
    const lg = e.target.closest('[data-ec-lang]'); if (lg) { F.lang = lg.dataset.ecLang; saveDraft(); document.querySelectorAll('[data-ec-lang]').forEach(b => { const x = b === lg; b.classList.toggle('on', x); b.setAttribute('aria-pressed', x); }); return; }
    const md = e.target.closest('[data-ec-model]'); if (md) { F.model = md.dataset.ecModel; document.querySelectorAll('[data-ec-model]').forEach(b => { const x = b === md; b.classList.toggle('on', x); b.setAttribute('aria-pressed', x); }); return; }
    const nm = e.target.closest('[data-ec-mk]'); if (nm) { const m = document.getElementById('ecM' + nm.dataset.ecMk); if (m) { m.scrollIntoView({ behavior: 'smooth', block: 'center' }); m.classList.add('flash'); setTimeout(() => m.classList.remove('flash'), 1200); } return; }
    const b = e.target.closest('[data-ec]'); if (!b) return;
    const a = b.dataset.ec;
    if (a === 'retry') { forId = null; return load(); }
    if (a === 'go') return go();
    if (a === 'back') { CUR = null; return draw(); }
    if (a === 'redraft' && CUR) return redraft(CUR);
    if (a === 'print' && CUR) return printIt(CUR);
    if (a === 'copy' && CUR) { try { await navigator.clipboard.writeText(plain(CUR)); toast(t('ec_copied')); } catch (x) { toast(t('something_wrong'), 'err'); } return; }
    if (a === 'del' && CUR) {
      if (!(await ask(t('ec_del_q'), { danger: true, ok: t('ec_del') }))) return;
      const { data, error } = await sb.rpc('ec_delete', { p_id: CUR.id });
      if (error || !data) return toast(error ? niceError(error) : t('something_wrong'), 'err');
      CUR = null; await refresh(); return draw();
    }
    if (a === 'set') {
      const { data, error } = await sb.rpc('ec_set', { p_model: document.getElementById('ecSModel').value, p_day: +document.getElementById('ecSDay').value || null, p_month: +document.getElementById('ecSMonth').value || null });
      if (error) return toast(niceError(error), 'err');
      ME_EC = data; toast(t('ec_saved')); return draw();
    }
  });
  document.addEventListener('input', (e) => {
    const id = e.target.id; if (!['ecApp', 'ecLimit', 'ecPrompt', 'ecEssay'].includes(id)) return;
    F[{ ecApp: 'app', ecLimit: 'limit', ecPrompt: 'prompt', ecEssay: 'essay' }[id]] = e.target.value;
    saveDraft(); if (id === 'ecEssay' || id === 'ecLimit') count();
  });
  document.addEventListener('change', (e) => { if (e.target.id === 'ecApp') { F.app = e.target.value; saveDraft(); } });

  return { check, show, reset, pane, _me: () => ME_EC, _test: { marked, plain, words } };
})();
