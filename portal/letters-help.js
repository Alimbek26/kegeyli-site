// Recommendation letter helper (sql/209, Edge Function letter-helper). Loaded BEFORE letters.js.
// Teacher answers six questions in their own language → Claude writes the English letter with a translation beside every
// paragraph → the TEACHER approves what it says → a counsellor approves the English → "Open on the letterhead" (letters-docs.js).
// LHP.mount(box, letter, { student, write }) puts a card at the top of the letter's side panel; nothing is shown while sql/209 is
// not run, to anybody but the teacher and the counsellors, or for another kind of letter. Switch: FEATURES.letterHelp.
// Every text from the database or Claude goes through esc(). Labels lh_* (letters-help-i18n.js), styles lh- (letters-help.css).
// API is the only place that talks to the server (the preview page replaces it with LHP.use()).
const LHP = (() => {
  const Q = ['known', 'best', 'story', 'peers', 'people', 'growth'], MUST = ['known', 'best', 'story'];
  const LANGS = ['kaa', 'uz', 'ru', 'en'];
  const rpcx = async (fn, a) => { const { data, error } = await sb.rpc(fn, a); if (error) throw error; return data; };
  let API = {
    get: (id) => rpcx('lh_get', { p_letter: id }),
    save: (id, answers, lang) => rpcx('lh_save', { p_letter: id, p_answers: answers, p_lang: lang }),
    edit: (id, rev, body) => rpcx('lh_edit', { p_letter: id, p_rev: rev, p_body: body }),
    teacherOk: (id, rev) => rpcx('lh_teacher_ok', { p_letter: id, p_rev: rev }),
    check: (id, rev, ok, note) => rpcx('lh_check', { p_letter: id, p_rev: rev, p_ok: ok, p_note: note || null }),
    run: async (id, mode, wish) => {
      const { data: { session } } = await sb.auth.getSession(); if (!session) throw new Error('login');
      const r = await fetch(SUPABASE_URL + '/functions/v1/letter-helper', { method: 'POST',
        headers: { Authorization: 'Bearer ' + session.access_token, apikey: SUPABASE_KEY, 'Content-Type': 'application/json' },
        body: JSON.stringify({ letter: id, mode, wish }) });
      const j = await r.json().catch(() => ({}));
      if (!j.ok) throw new Error(j.reason || 'ai');
      return j;
    }
  };
  const errText = (e) => { const m = String(e?.message || e);
    const k = [['day limit', 'lh_e_day'], ['month limit', 'lh_e_month'], ['busy', 'lh_e_busy'], ['changed meanwhile', 'lh_e_changed'], ['bad length', 'lh_e_length'], ['short reason', 'lt_e_reason'], ['not allowed', 'lt_e_rights']].find(([s]) => m.includes(s));
    return k ? t(k[1]) : null; };
  const stage = (s) => (s.counsel_ok ? 'ready' : s.teacher_ok ? 'counsel' : s.body ? 'teacher' : Object.keys(s.answers || {}).length ? 'answers' : 'none');
  // digits in the letter that the teacher never wrote (a cheap check for invented facts; the class number is known to the school)
  function newNumbers(s, grade) {
    const have = new Set((Object.values(s.answers || {}).join(' ') + ' ' + (grade || '')).match(/\d+/g) || []);
    return [...new Set((s.body || '').match(/\d+/g) || [])].filter((n) => !have.has(n));
  }

  async function mount(box, x, opts) {
    if (!box || (typeof FEATURES !== 'undefined' && !FEATURES.letterHelp) || (x.kind || 'teacher') !== 'teacher') return;
    let s; try { s = await API.get(x.id); } catch { return; }
    if (!s?.role || !s.open || !box.isConnected) return;
    const g = stage(s), me = s.role === 'author';
    if (!me && g === 'none') return;
    const el = document.createElement('div'); el.className = 'lt-panel lh-card';
    el.innerHTML = `<h3 class="lt-h4">${icon('edit', 15)} ${esc(t('lh_h'))}</h3><p class="muted small">${esc(g === 'none' ? t('lh_p') : t('lh_st_' + g))}</p>
      <button type="button" class="btn">${esc(t(g === 'none' ? 'lh_start' : g === 'answers' ? (me ? 'lh_go_on' : 'lh_look') : g === 'counsel' && s.checker ? 'lh_check' : 'lh_look'))}</button>`;
    el.querySelector('button').onclick = () => open(x, { ...opts, onClose: () => { el.remove(); mount(box, x, opts); } });
    box.querySelector('.lh-card')?.remove(); box.prepend(el);
  }

  // host: draw into this element instead of a dialog (preview page)
  async function open(x, opts = {}) {
    let S; try { S = await API.get(x.id); } catch (e) { return toast(errText(e) || niceError(e), 'err'); }
    let view = '', busy = '', timer = 0, chain = Promise.resolve(), dead = false;
    let A = { ...(S.answers || {}) }, lang = S.lang || (LANGS.includes(LANG) ? LANG : 'kaa');
    const host = opts.host, d = host || document.createElement('dialog');
    if (!host) {
      d.className = 'lt-dlg lt-wide lh-dlg'; document.body.appendChild(d);
      d.addEventListener('close', () => { dead = true; d.remove(); opts.onClose?.(); });
      d.addEventListener('cancel', (e) => { e.preventDefault(); shut(); });
    }
    const q = (s) => d.querySelector(s);
    const author = S.role === 'author';
    const dirty = () => author && (JSON.stringify(A) !== JSON.stringify(S.answers || {}) || lang !== (S.lang || lang));
    function store() { clearTimeout(timer); if (!dirty()) return chain;
      const run = async () => { const a = { ...A }, l = lang; const r = await API.save(x.id, a, l); S = { ...r }; mark(t('lh_saved')); };
      const p = chain.then(run, run); chain = p.catch(() => {}); return p; }
    const mark = (m) => { const e = q('#lhSaved'); if (e) e.textContent = m; };
    async function shut() {
      if (busy) return;
      try { await store(); } catch (e) { if (!(await ask(t('lt_as_close_q'), { danger: true, ok: t('lt_as_close_yes') }))) return; }
      if (!host) d.close();
    }

    const steps = () => { const g = stage(S), at = view === 'answers' ? 0 : { none: 0, answers: 0, teacher: 1, counsel: 2, ready: 3 }[g];
      return `<ol class="lt-steps lh-steps">${[1, 2, 3, 4].map((n, i) => `<li class="${i < at ? 'done' : i === at ? 'now' : ''}"${i === at ? ' aria-current="step"' : ''}><span class="lt-dot">${i < at ? icon('check', 12) : n}</span><span class="lt-sl">${esc(t('lh_s' + n))}</span></li>`).join('')}</ol>`; };
    const waiting = () => `<div class="lh-wait" role="status"><span class="lt-spin"></span><div><b>${esc(t(busy === 'back' ? 'lh_working_b' : 'lh_working'))}</b><small class="muted">${esc(t('lh_working_p'))}</small></div></div>`;
    const askBox = (h) => (S.asks?.length ? `<div class="lt-tip lh-asks">${icon('help', 16)}<div><b>${esc(t(h))}</b>${h === 'lh_ask_h' ? `<p>${esc(t('lh_ask_p'))}</p>` : ''}<ul>${S.asks.map((a) => `<li>${esc(a.text)}</li>`).join('')}</ul></div></div>` : '');
    const noteBox = () => (S.note ? `<div class="lt-tip lh-note">${icon('chat', 16)}<div><b>${esc(t('lh_note'))}</b><p>${esc(S.note)}</p></div></div>` : '');

    function answersView() {
      return `${noteBox()}${S.body ? '' : askBox('lh_ask_h')}
        <div class="lh-row"><fieldset><legend>${esc(t('lh_lang'))}</legend><div class="lt-seg">${LANGS.map((l) => `<button type="button" data-lang="${l}" class="${l === lang ? 'on' : ''}" aria-pressed="${l === lang}">${esc(LANG_NAMES[l])}</button>`).join('')}</div></fieldset>
          <fieldset><legend>${esc(t('lh_pron'))} <em>${esc(t('lh_must'))}</em></legend><div class="lt-seg">${['he', 'she'].map((p) => `<button type="button" data-pron="${p}" class="${A.pron === p ? 'on' : ''}" aria-pressed="${A.pron === p}">${esc(t('lh_' + p))}</button>`).join('')}</div>
            <small class="muted">${esc(t('lh_pron_p'))}</small></fieldset></div>
        <ol class="lh-qs">${Q.map((k) => { const hit = !S.body && (S.asks || []).find((a) => a.q === k);
          return `<li class="${hit ? 'hit' : ''}"><label for="lh_${k}">${esc(t('lh_q_' + k))}${MUST.includes(k) ? ` <em>${esc(t('lh_must'))}</em>` : ''}</label>
            ${hit ? `<p class="lh-hit">${esc(hit.text)}</p>` : ''}<textarea id="lh_${k}" data-k="${k}" rows="${k === 'story' ? 5 : 2}" maxlength="2000"${k === 'story' ? ` placeholder="${esc(t('lh_ph_story'))}"` : ''}>${esc(A[k] || '')}</textarea></li>`; }).join('')}</ol>
        <p class="muted small lh-priv">${icon('lock', 14)} <span>${esc(t('lh_name_p'))}</span></p><p class="err" hidden></p>
        <div class="lt-dlg-f">${S.body ? `<button type="button" class="btn ghost" data-a="read">${esc(t('lh_look'))}</button>` : ''}<small class="muted" id="lhSaved" aria-live="polite"></small>
          <button type="button" class="btn" data-a="make">${icon('edit', 15)} ${esc(t(S.body ? 'lh_make2' : 'lh_make'))}</button></div>`;
    }
    function pairs(enFirst) {
      const e = (S.body || '').split(/\n\n+/), b = (S.back || '').split(/\n\n+/), l = S.lang === 'en' ? null : S.lang;
      const en = (p) => `<p class="lh-en" lang="en">${esc(p)}</p>`, bk = (p) => `<p class="lh-back" lang="${l}">${esc(p)}</p>`;
      const head = `<div class="lh-ph"><span>${esc(enFirst || !l ? t('lh_in_en') : LANG_NAMES[l])}</span>${l && S.fresh ? `<span>${esc(enFirst ? LANG_NAMES[l] : t('lh_in_en'))}</span>` : ''}</div>`;
      if (!l || !S.fresh) return `<div class="lh-pairs one">${head}${e.map((p) => `<div class="lh-pair">${en(p)}</div>`).join('')}</div>`;
      const rows = e.length === b.length ? e.map((p, i) => [p, b[i]]) : [[S.body, S.back]];   // different number of paragraphs: whole texts side by side
      return `<div class="lh-pairs">${head}${rows.map(([p, z]) => `<div class="lh-pair">${enFirst ? en(p) + bk(z) : bk(z) + en(p)}</div>`).join('')}</div>`;
    }
    const editBox = () => `<details class="lh-more"><summary>${icon('edit', 14)} ${esc(t('lh_edit'))}</summary><p class="muted small">${esc(t('lh_edit_p'))}</p>
      <textarea id="lhEn" rows="14" lang="en" maxlength="8000" aria-label="${esc(t('lh_edit'))}">${esc(S.body)}</textarea><button type="button" class="btn ghost sm" data-a="edit">${esc(t('lh_edit_save'))}</button></details>`;
    const signs = () => { const w = (at, who) => [at ? fmtDate(at) : '', who].filter(Boolean).join(' · ');
      return `<ul class="lh-signs">${S.teacher_ok ? `<li>${icon('check', 15)} <span><b>${esc(t('lh_t_ok'))}</b> <small>${esc(w(S.teacher_at))}</small></span></li>` : ''}${S.counsel_ok ? `<li>${icon('check', 15)} <span><b>${esc(t('lh_c_ok'))}</b> <small>${esc(w(S.counsel_at, S.counsel_by))}</small></span></li>` : ''}</ul>`; };

    function teacherView() {
      const g = stage(S);
      if (g === 'counsel') return `${signs()}<p class="lh-lead">${esc(t('lh_wait_c'))}</p>${pairs(false)}
        <div class="lt-dlg-f"><button type="button" class="btn ghost" data-a="answers">${icon('arrowLeft', 15)} ${esc(t('lh_to_answers'))}</button></div>`;
      if (g === 'ready') return readyView(false);
      return `${noteBox()}<div class="lh-top"><h3>${esc(t('lh_read_h'))}</h3><p>${esc(t('lh_read_p'))}</p></div>
        ${S.fresh ? '' : `<div class="lt-tip">${icon('alert', 16)}<div><p>${esc(t('lh_old'))}</p><button type="button" class="btn sm" data-a="back">${esc(t('lh_back_go'))}</button></div></div>`}
        ${pairs(false)}${askBox('lh_better')}
        <details class="lh-more"${view === 'change' ? ' open' : ''}><summary>${icon('chat', 14)} ${esc(t('lh_change'))}</summary><label for="lhWish">${esc(t('lh_change_l'))}</label>
          <textarea id="lhWish" rows="3" maxlength="1500" placeholder="${esc(t('lh_change_ph'))}"></textarea><button type="button" class="btn sm" data-a="change">${esc(t('lh_change_go'))}</button></details>
        ${editBox()}<p class="err" hidden></p>
        <div class="lt-dlg-f"><button type="button" class="btn ghost" data-a="answers">${icon('arrowLeft', 15)} ${esc(t('lh_to_answers'))}</button>
          <button type="button" class="btn" data-a="ok"${S.fresh ? '' : ' disabled'}>${icon('check', 15)} ${esc(t('lh_ok'))}</button></div>`;
    }
    const answersList = () => `<details class="lh-more" open><summary>${icon('user', 14)} ${esc(t('lh_answers'))}</summary><dl class="lt-dl">${Q.filter((k) => S.answers?.[k]).map((k) => `<dt>${esc(t('lh_q_' + k))}</dt><dd class="lt-pre">${esc(S.answers[k])}</dd>`).join('')}</dl></details>`;
    function counselView() {
      const g = stage(S), nums = newNumbers(S, parseInt(opts.cls, 10) || '');
      if (g === 'none' || g === 'answers') return `<p class="lh-lead">${esc(t('lh_wait_a'))}</p>`;
      if (g === 'ready') return readyView(true);
      return `${g === 'counsel' ? `<div class="lh-top"><h3>${esc(t('lh_c_h'))}</h3><p>${esc(t('lh_c_p'))}</p></div>${signs()}` : `<p class="lh-lead">${esc(t('lh_wait_t'))}</p>`}
        ${nums.length ? `<div class="lt-tip">${icon('alert', 16)}<div><p>${esc(t('lh_nums', { n: nums.join(', ') }))}</p></div></div>` : ''}
        ${pairs(true)}${answersList()}${editBox()}<p class="err" hidden></p>
        ${g === 'counsel' ? `<details class="lh-more"${view === 'return' ? ' open' : ''}><summary>${icon('reply', 14)} ${esc(t('lh_c_back'))}</summary><label for="lhWhy">${esc(t('lh_c_back_q'))}</label>
          <textarea id="lhWhy" rows="3" maxlength="600"></textarea><button type="button" class="btn ghost sm" data-a="return">${esc(t('lh_c_back'))}</button></details>
          <div class="lt-dlg-f"><button type="button" class="btn" data-a="cok">${icon('check', 15)} ${esc(t('lh_c_go'))}</button></div>` : ''}`;
    }
    function readyView(enFirst) {
      return `${signs()}<p class="lh-lead">${esc(t('lh_ready_p'))}</p>${pairs(enFirst)}
        <ul class="lh-rem"><li>${esc(t('lh_ready_ca'))}</li><li>${esc(t('lh_ready_ai'))}</li></ul>
        <div class="lt-dlg-f">${opts.write ? `<button type="button" class="btn" data-a="write">${icon('file', 15)} ${esc(t('lh_ready_go'))}</button>` : ''}</div>`;
    }
    function draw(top) {
      if (dead) return;
      const body = busy ? waiting() : author && (view === 'answers' || !S.body) ? answersView() : author && !(S.checker && S.teacher_ok && !S.counsel_ok) ? teacherView() : counselView();
      d.innerHTML = `<div class="lt-dlg-h"><h2>${icon('edit', 18)} ${esc(t('lh_h'))}${opts.student ? ` <small>${esc(opts.student)}</small>` : ''}</h2>${host ? '' : `<button type="button" class="iconbtn" data-a="shut" aria-label="${esc(t('cancel'))}">${icon('x', 18)}</button>`}</div>${steps()}${body}`;
      if (top) { if (host) host.scrollIntoView({ block: 'start' }); else d.scrollTop = 0; }
    }
    const fail = (m, el) => { const e = q('.err'); if (e) { e.textContent = m; e.hidden = false; e.scrollIntoView({ block: 'nearest' }); } else toast(m, 'err'); el?.focus(); };
    async function run(mode, wish) {
      busy = mode; draw(true); let msg = '';
      try { await API.run(x.id, mode, wish); } catch (e) { msg = errText(e) || t('lh_e_ai'); }
      try { S = await API.get(x.id); A = { ...(S.answers || {}) }; } catch { /* the old text stays */ }
      busy = ''; if (!msg) view = '';
      draw(true); if (msg) { toast(msg, 'err'); if (wish && q('#lhWish')) q('#lhWish').value = wish; }
    }
    async function step(fn) {
      d.querySelectorAll('button').forEach((b) => { b.disabled = true; });
      try { S = await fn(); view = ''; draw(true); }
      catch (e) { const m = errText(e) || niceError(e); if (/changed meanwhile|translation is old|teacher first/.test(String(e?.message))) { try { S = await API.get(x.id); } catch { /* keep */ } }
        const keep = ['lhWhy', 'lhEn'].map((i) => [i, q('#' + i)?.value]); draw(); keep.forEach(([i, v]) => { if (v && q('#' + i)) q('#' + i).value = v; }); fail(m); }
    }
    const act = {
      shut, read: async () => { await store().catch(() => {}); view = ''; draw(true); }, answers: () => { view = 'answers'; draw(true); },
      make: async () => {
        const miss = MUST.filter((k) => (A[k] || '').trim().length < 3);
        if (!A.pron || miss.length) return fail(t('lh_need') + [...(A.pron ? [] : [t('lh_pron')]), ...miss.map((k) => t('lh_q_' + k))].join(' · '), miss.length ? q('#lh_' + miss[0]) : q('[data-pron]'));
        if (S.body && !(await ask(t('lh_make2_q'), { danger: false }))) return;
        try { await store(); } catch (e) { return fail(errText(e) || niceError(e)); }
        run('draft');
      },
      change: () => { const w = q('#lhWish').value.trim(); if (w.length < 3) return q('#lhWish').focus(); run('change', w); },
      back: () => run('back'),
      edit: () => step(() => API.edit(x.id, S.rev, q('#lhEn').value)),
      ok: () => step(() => API.teacherOk(x.id, S.rev)),
      cok: () => step(() => API.check(x.id, S.rev, true)),
      return: () => { const w = q('#lhWhy').value.trim(); if (w.length < 3) return fail(t('lt_e_reason'), q('#lhWhy')); step(() => API.check(x.id, S.rev, false, w)); },
      write: () => { const text = S.body; if (!host) d.close(); opts.write(text); }
    };
    d.onclick = (e) => {
      const b = e.target.closest('button'); if (!b || busy) return;
      if (b.dataset.lang || b.dataset.pron) {
        if (b.dataset.lang) lang = b.dataset.lang; else A.pron = b.dataset.pron;
        b.parentElement.querySelectorAll('button').forEach((o) => { o.classList.toggle('on', o === b); o.setAttribute('aria-pressed', o === b); });
        clearTimeout(timer); timer = setTimeout(() => store().catch(() => {}), 1200); return;
      }
      if (act[b.dataset.a]) act[b.dataset.a]();
    };
    d.oninput = (e) => { const k = e.target.dataset?.k; if (!k) return; if (e.target.value.trim()) A[k] = e.target.value; else delete A[k]; mark('');
      clearTimeout(timer); timer = setTimeout(() => store().catch(() => mark(t('lt_as_fail'))), 1500); };
    if (author && !S.body) view = 'answers';
    draw(); if (!host) d.showModal();
    return { redraw: draw };
  }
  return { mount, open, use: (api) => { API = { ...API, ...api }; }, stage, newNumbers, Q, MUST };
})();
