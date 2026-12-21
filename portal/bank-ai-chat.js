// Chat with the school's own model (bank.html#chat, own tab since 21 Dec 2026, admins only; sql/164, bridge 2.8+). Loaded AFTER bank-ai.js, BEFORE bank.js; uses their helpers
// ($, rpc, esc, t, ask, toast, errText, icon, AI). The card is ONE element made once and moved into #achSlot after every redraw of the tab,
// so the 30-second refresh never wipes what is being typed. Open/closed in localStorage kq-ai-chat, model + thinking in kq-ai-chat-m.
// The page asks qb_ai_chat_list every 1.2 s while an answer is being written, every 5 s otherwise, and only while the card is open
// (that call also tells the computer that somebody is watching, so it asks for new messages often). Text is shown only through esc().
// Since sql/166: the model may answer with [[do …]] lines (fixed list in ACT) → a card with a button that runs it with the admin's own
// rights (only after the press); #12345 in an answer opens that question (qb_one) in a small window. Quick questions = QUICK.
// Labels qb_ach_* (bank-i18n.js), styles qb-ach- (bank.css).
const ACH = {
  el: null, rows: [], timer: 0, busy: false, sending: false,
  pref() { try { return JSON.parse(localStorage.getItem('kq-ai-chat-m') || '{}'); } catch (e) { return {}; } },
  setPref(p) { try { localStorage.setItem('kq-ai-chat-m', JSON.stringify({ ...ACH.pref(), ...p })); } catch (e) {} },
  isOpen() { try { return localStorage.getItem('kq-ai-chat') !== '0'; } catch (e) { return true; } },
  models() {
    const ws = (AI.o?.workers || []).filter(w => w.active && !w.web);
    return [...new Set(ws.flatMap(w => (w.info?.models || []).map(m => m.name)).filter(m => m && !m.startsWith('web:')))];
  },
  online() { return (AI.o?.workers || []).some(w => w.active && !w.web && w.online); },
  slot() { return '<div id="achSlot"></div>'; },
  mount() {
    const slot = $('achSlot'); if (!slot) return;
    if (!ACH.el) ACH.build();
    slot.replaceWith(ACH.el);
    ACH.head(); ACH.tick(0);
  },
  build() {
    const d = document.createElement('details'); d.className = 'card qb-ach'; d.id = 'achCard'; d.open = ACH.isOpen();
    d.innerHTML = `<summary><h2>${icon('chat', 18)} ${esc(t('qb_ach_title'))}</h2><small class="muted" id="achState"></small></summary>
      <p class="muted small">${esc(t('qb_ach_p'))}</p>
      <div class="qb-ach-log" id="achLog" aria-live="polite"></div>
      <div class="qb-ach-quick" id="achQ">${QUICK.map((k, i) => `<button type="button" class="chip" data-quick="${i}">${esc(t(k))}</button>`).join('')}</div>
      <form class="qb-ach-f" id="achF" novalidate>
        <textarea id="achT" rows="2" maxlength="4000" placeholder="${esc(t('qb_ach_ph'))}" aria-label="${esc(t('qb_ach_ph'))}"></textarea>
        <div class="qb-ach-bar"><select id="achM" aria-label="${esc(t('qb_ai_model'))}"></select>
          <label class="qb-ach-th"><input type="checkbox" id="achTh"> ${esc(t('qb_ach_think'))}</label>
          <span class="qb-ach-sp"></span>
          <button type="button" class="btn sm ghost" id="achClr">${esc(t('qb_ach_clear'))}</button>
          <button type="button" class="btn sm ghost danger" id="achStop" hidden>${esc(t('qb_ach_stop'))}</button>
          <button class="btn sm" id="achGo">${esc(t('qb_ach_send'))}</button></div>
      </form>`;
    ACH.el = d;
    d.addEventListener('toggle', () => { try { localStorage.setItem('kq-ai-chat', d.open ? '1' : '0'); } catch (e) {} if (d.open) ACH.tick(0); });
    const f = d.querySelector('#achF'), ta = d.querySelector('#achT');
    d.querySelectorAll('[data-quick]').forEach(b => { b.onclick = () => { ta.value = t(QUICK[+b.dataset.quick] + '_q'); ACH.send(); }; });
    d.querySelector('#achLog').addEventListener('click', (e) => {
      const q = e.target.closest('[data-q]'); if (q) return ACH.showQ(+q.dataset.q);
      const a = e.target.closest('[data-act]'); if (a) return ACH.runAct(a);
    });
    f.onsubmit = (e) => { e.preventDefault(); ACH.send(); };
    ta.addEventListener('keydown', (e) => { if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) { e.preventDefault(); ACH.send(); } });
    d.querySelector('#achM').onchange = (e) => ACH.setPref({ m: e.target.value });
    d.querySelector('#achTh').onchange = (e) => ACH.setPref({ th: e.target.checked });
    d.querySelector('#achStop').onclick = async () => { try { await rpc('qb_ai_chat_stop', {}); ACH.tick(0); } catch (x) { toast(errText(x), 'err'); } };
    d.querySelector('#achClr').onclick = async () => {
      if (!ACH.rows.length || !(await ask(t('qb_ach_clear_q'), { danger: true }))) return;
      try { await rpc('qb_ai_chat_clear', {}); ACH.rows = []; ACH.draw(); } catch (x) { toast(errText(x), 'err'); }
    };
  },
  head() {   // models and the computer's state: redrawn with the tab
    if (!ACH.el) return;
    const ms = ACH.models(), p = ACH.pref(), sel = ACH.el.querySelector('#achM'), cur = sel.value || p.m;
    sel.innerHTML = ms.length ? ms.map(m => `<option value="${esc(m)}"${m === cur ? ' selected' : ''}>${esc(m)}</option>`).join('') : `<option value="">—</option>`;
    ACH.el.querySelector('#achTh').checked = !!p.th;
    const on = ACH.online();
    const st = ACH.el.querySelector('#achState'); st.textContent = t(on ? 'qb_ach_on' : 'qb_ach_off'); st.className = 'muted ' + (on ? 'qb-ach-on' : 'qb-ach-offc');
  },
  live() { return ACH.rows.some(r => r.status === 'waiting' || r.status === 'working'); },
  tick(ms) {
    clearTimeout(ACH.timer);
    ACH.timer = setTimeout(async () => {
      if (!ACH.el || !document.body.contains(ACH.el) || !ACH.el.open) return;   // card gone or closed: stop asking
      if (!document.hidden && !ACH.busy) {
        ACH.busy = true;
        try { ACH.rows = await rpc('qb_ai_chat_list', {}); ACH.draw(); } catch (e) { /* keep the last copy */ } finally { ACH.busy = false; }
      }
      ACH.tick(ACH.live() ? 1200 : 5000);
    }, ms);
  },
  async send() {
    const ta = ACH.el.querySelector('#achT'), text = ta.value.trim(), m = ACH.el.querySelector('#achM').value;
    if (!text || ACH.sending || ACH.live()) return;
    if (!m) return toast(t('qb_ach_nomodel'), 'err');
    ACH.sending = true; ACH.el.querySelector('#achGo').disabled = true;
    try { await rpc('qb_ai_chat_send', { p_text: text, p_model: m, p_think: ACH.el.querySelector('#achTh').checked }); ta.value = ''; ACH.tick(0); }
    catch (e) { toast(/still answering/.test(String(e?.message || e)) ? t('qb_ach_busy') : errText(e), 'err'); }
    finally { ACH.sending = false; ACH.el.querySelector('#achGo').disabled = false; ta.focus(); }
  },
  draw() {
    const log = ACH.el.querySelector('#achLog'), near = log.scrollHeight - log.scrollTop - log.clientHeight < 60;
    log.innerHTML = ACH.rows.length ? ACH.rows.map(r => {
      const tm = r.created_at ? `<time>${new Date(r.created_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}</time>` : '';
      if (r.role === 'user') return `<div class="qb-ach-m me"><p>${ACH.fmt(r.content, null)}</p><small class="muted">${tm}</small></div>`;
      const st = r.status, body = r.content ? `<p>${ACH.fmt(r.content, st === 'done' ? r.id : null)}</p>` : '';
      const note = st === 'waiting' ? t('qb_ach_wait') : st === 'working' && !r.content ? t(r.think ? 'qb_ach_thinking' : 'qb_ach_starting')
        : st === 'failed' ? t(r.error === 'no computer' || r.error === 'computer went quiet' ? 'qb_ach_nopc' : 'qb_ach_err', { e: r.error || '' })
        : st === 'stopped' ? t('qb_ach_stopped') : '';
      const meta = (st === 'done' ? `${esc(r.model || '')}${r.seconds != null ? ' · ' + esc(t('qb_ach_secs', { s: Math.round(r.seconds) })) : ''}` : esc(r.model || '')) + (tm ? ' · ' + tm : '');
      return `<div class="qb-ach-m ai${st === 'failed' ? ' bad' : ''}">${body}${note ? `<p class="qb-ach-note">${st === 'waiting' || st === 'working' ? '<span class="qb-ach-dots"></span>' : ''}${esc(note)}</p>` : ''}<small class="muted">${meta}</small></div>`;
    }).join('') : `<p class="muted small qb-ach-empty">${esc(t('qb_ach_empty'))}</p>`;
    if (near || ACH.live()) log.scrollTop = log.scrollHeight;
    const busy = ACH.live();
    ACH.el.querySelector('#achStop').hidden = !busy;
    ACH.el.querySelector('#achGo').disabled = busy || ACH.sending;
  },
  // text → safe HTML: everything escaped first, then #123 → a question button, [[do …]] → an action card (only in finished answers)
  fmt(txt, msgId) {
    let n = 0;
    return esc(txt).split('\n').map(line => {
      const m = msgId != null && line.trim().match(/^\[\[do ([a-z_]+)((?: [A-Za-z0-9._:-]+){0,2})\]\]$/);
      if (m) { const a = ACH.parse(m[1], m[2].trim().split(' ').filter(Boolean)); const key = msgId + ':' + (n++);
        return a ? ACH.card(a, key) : `<code>${line}</code>`; }
      return line.replace(/#(\d{2,7})\b/g, (x, id) => `<button type="button" class="qb-ach-qn" data-q="${id}">#${id}</button>`);
    }).join('\n');
  },
  done() { try { return new Set(JSON.parse(localStorage.getItem('kq-ai-chat-done') || '[]')); } catch (e) { return new Set(); } },
  parse(k, a) {   // only these actions exist; anything else stays text
    const SJ = ['ma', 'fiz', 'kim', 'bio', 'en', 'tar', 'geo', 'ona', 'uzb', 'rus', 'huq'], sub = (x) => x === 'all' ? 'all' : SJ.includes(x) ? x : null;
    const num = (x) => x === 'all' ? 'all' : /^\d{1,5}$/.test(x || '') && +x > 0 ? +x : null;
    if (k === 'tag_add' || k === 'check_add') { const s = sub(a[0]), n = num(a[1] || 'all'); return s && n && !(k === 'check_add' && n === 'all') ? { k, s, n } : null; }
    if (['tag_start', 'tag_stop', 'tag_clear', 'check_cancel', 'retry_none'].includes(k) && !a.length) return { k };
    if (k === 'pause' || k === 'resume') return (AI.o?.workers || []).some(w => w.active && w.name === a[0]) ? { k, w: a[0] } : null;
    if (k === 'open' && ['open', 'differ', 'none', 'text'].includes(a[0])) return { k, l: a[0] };
    return null;
  },
  card(a, key) {
    const sj = a.s === 'all' ? t('qb_tg_alls') : a.s ? sName(a.s) : '', n = a.n === 'all' ? t('qb_tg_nall') : a.n;
    const what = t('qb_ach_a_' + a.k, { s: sj, n, w: a.w || '', l: a.l ? t(a.l === 'text' ? 'qb_at_k' : 'qb_ai_k_' + a.l) : '' });
    const did = ACH.done().has(key);
    return `<span class="qb-ach-act${did ? ' did' : ''}">${icon(did ? 'check' : 'tool', 15)}<span>${esc(what)}</span>${did ? `<small>${esc(t('qb_ach_did'))}</small>`
      : `<button type="button" class="btn sm" data-act='${esc(JSON.stringify({ ...a, key }))}'>${esc(t(a.k === 'open' ? 'qb_ach_go' : 'qb_ach_run'))}</button>`}</span>`;
  },
  async runAct(b) {
    let a; try { a = JSON.parse(b.dataset.act); } catch (e) { return; }
    if (['tag_clear', 'check_cancel'].includes(a.k) && !(await ask(t('qb_ach_sure'), { danger: true }))) return;
    b.disabled = true;
    try {
      const Q = AI.o?.queue || [], ms = ACH.models(), m = ms.find(x => /qwen/.test(x)) || ms[0];
      let msg = t('saved');
      if (a.k === 'tag_add') { const r = await rpc('qb_tag_add', { p_subject: a.s === 'all' ? null : a.s, p_n: a.n === 'all' ? null : a.n }); await rpc('qb_tag_pause', { p_on: true }); msg = t('qb_ai_tag_added', { n: r.queued, a: r.auto }); }
      else if (a.k === 'tag_start' || a.k === 'tag_stop') await rpc('qb_tag_pause', { p_on: a.k === 'tag_start' });
      else if (a.k === 'tag_clear') { const n = await rpc('qb_tag_clear', {}); msg = t('qb_ai_tag_cleared', { n }); }
      else if (a.k === 'check_add') { if (!m) throw t('qb_ach_nomodel');
        const sj = a.s === 'all' ? Object.keys(AI.o?.bank || {}) : [a.s];
        const n = await rpc('qb_ai_queue', { p_model: m, p_subjects: sj, p_status: ['ok'], p_lang: null, p_limit: a.n, p_max_tokens: 12000, p_redo: false }); msg = t('qb_ai_n_added', { n }); }
      else if (a.k === 'check_cancel') { for (const q of Q) await rpc('qb_ai_cancel', { p_model: q.model }); }
      else if (a.k === 'retry_none') { for (const mm of (Q.length ? Q.map(q => q.model) : [m]).filter(Boolean)) await rpc('qb_ai_retry', { p_kind: 'none', p_model: mm, p_max_tokens: 20000 }); }
      else if (a.k === 'pause' || a.k === 'resume') await rpc('qb_ai_worker_set', { p_name: a.w, p_paused: a.k === 'pause', p_settings: null });
      else if (a.k === 'open') { AI.kind = a.l; if (location.hash !== '#ai') { location.hash = '#ai'; return; } await viewAi(); const L = $('aiList'); if (L) L.scrollIntoView({ behavior: 'smooth', block: 'start' }); return; }
      const d = ACH.done(); d.add(a.key); try { localStorage.setItem('kq-ai-chat-done', JSON.stringify([...d].slice(-300))); } catch (e) {}
      toast(msg); ACH.draw(); rpc('qb_ai_overview').then(o => { AI.o = o; ACH.head(); }).catch(() => {});   // the chat has its own tab #chat since 21 Dec 2026
    } catch (e) { b.disabled = false; toast(typeof e === 'string' ? e : errText(e), 'err'); }
  },
  async showQ(id) {
    let q; try { q = (await rpc('qb_one', { p_id: id }))[0]; } catch (e) { return toast(errText(e), 'err'); }
    if (!q) return toast(t('qb_ach_noq', { n: id }), 'err');
    const d = document.createElement('dialog'); d.className = 'qb-dlg qb-ach-qd';
    const h = (x) => (typeof QM !== 'undefined' ? QM.html(x || '', { br: 1 }) : esc(x || ''));
    d.innerHTML = `<form method="dialog"><h2>№ ${q.id} · ${esc(sName(q.subject))} · ${esc(lName(q.lang))}</h2>
      <p class="muted small">${esc(q.pos + '. ' + q.place)}${q.topic ? ' · ' + esc(q.topic) : ''} · <span class="badge qb-st ${esc(q.status)}">${esc(t('qb_' + q.status))}</span></p>
      ${q.note ? `<p class="qb-note small">${esc(q.note)}</p>` : ''}
      <div class="qb-ach-qp">${h(q.prompt)}</div>${q.image ? `<img class="qb-ach-qi" src="${esc(q.image)}" alt="">` : ''}
      <ol class="qb-o">${(q.options || []).map((o, i) => `<li class="${i === q.answer ? 'ok' : ''}"><b>${'ABCD'[i]}</b><span>${h(o)}</span>${i === q.answer ? icon('check', 15) : ''}</li>`).join('')}</ol>
      <div class="dlg-actions"><button type="button" class="btn ghost" data-close>${esc(t('cancel'))}</button>
        ${q.status !== 'fix' ? `<button type="button" class="btn ghost danger" data-st="fix">${esc(t('qb_ach_tofix'))}</button>` : ''}
        ${q.status !== 'ok' && q.answer != null ? `<button type="button" class="btn" data-st="ok">${esc(t('qb_ach_approve'))}</button>` : ''}</div></form>`;
    document.body.appendChild(d); d.addEventListener('close', () => d.remove());
    d.addEventListener('click', async (e) => {
      if (e.target.closest('[data-close]')) return d.close();
      const b = e.target.closest('[data-st]'); if (!b) return;
      b.disabled = true;
      try { await rpc('qb_set', { p_ids: [q.id], p_status: b.dataset.st, ...(b.dataset.st === 'fix' ? { p_note: t('qb_ach_fixnote') } : {}) }); toast(t('saved')); d.close(); }
      catch (x) { b.disabled = false; toast(errText(x), 'err'); }
    });
    d.showModal(); hydrateIcons(d);
  }
};
const QUICK = ['qb_ach_k1', 'qb_ach_k2', 'qb_ach_k3', 'qb_ach_k4', 'qb_ach_k5'];
