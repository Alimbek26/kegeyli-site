// Chat with the school's own model (bank.html#ai, admins only; sql/164, bridge 2.8+). Loaded AFTER bank-ai.js, BEFORE bank.js; uses their helpers
// ($, rpc, esc, t, ask, toast, errText, icon, AI). The card is ONE element made once and moved into #achSlot after every redraw of the tab,
// so the 30-second refresh never wipes what is being typed. Open/closed in localStorage kq-ai-chat, model + thinking in kq-ai-chat-m.
// The page asks qb_ai_chat_list every 1.2 s while an answer is being written, every 5 s otherwise, and only while the card is open
// (that call also tells the computer that somebody is watching, so it asks for new messages often). Text is shown only through esc().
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
      if (r.role === 'user') return `<div class="qb-ach-m me"><p>${esc(r.content)}</p></div>`;
      const st = r.status, body = r.content ? `<p>${esc(r.content)}</p>` : '';
      const note = st === 'waiting' ? t('qb_ach_wait') : st === 'working' && !r.content ? t(r.think ? 'qb_ach_thinking' : 'qb_ach_starting')
        : st === 'failed' ? t(r.error === 'no computer' || r.error === 'computer went quiet' ? 'qb_ach_nopc' : 'qb_ach_err', { e: r.error || '' })
        : st === 'stopped' ? t('qb_ach_stopped') : '';
      const meta = st === 'done' ? `${esc(r.model || '')}${r.seconds != null ? ' · ' + esc(t('qb_ach_secs', { s: Math.round(r.seconds) })) : ''}` : esc(r.model || '');
      return `<div class="qb-ach-m ai${st === 'failed' ? ' bad' : ''}">${body}${note ? `<p class="qb-ach-note">${st === 'waiting' || st === 'working' ? '<span class="qb-ach-dots"></span>' : ''}${esc(note)}</p>` : ''}<small class="muted">${meta}</small></div>`;
    }).join('') : `<p class="muted small qb-ach-empty">${esc(t('qb_ach_empty'))}</p>`;
    if (near || ACH.live()) log.scrollTop = log.scrollHeight;
    const busy = ACH.live();
    ACH.el.querySelector('#achStop').hidden = !busy;
    ACH.el.querySelector('#achGo').disabled = busy || ACH.sending;
  }
};
