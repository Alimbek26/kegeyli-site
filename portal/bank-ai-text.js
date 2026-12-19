// Broken-question finder (sql/137): filter "Text problems" in the AI check tab (bank.html#ai). Loaded BEFORE bank-ai.js, uses the
// helpers of bank.js (rpc, t, esc, text, sName, lName, LET, F, QM). Labels qb_at_*, styles qb-at-.
// The rules live only in the database (qb_text_problems); the page reads qb_text_counts / qb_text_list and writes qb_text_ok.
const AIT = {
  CODES: ['page_no', 'dup_opt', 'empty_opt', 'key', 'dollar', 'sup', 'chars', 'short'],
  n: {}, fine: false,
  total() { return Object.values(AIT.n).reduce((a, x) => a + x, 0); },
  async counts() { try { AIT.n = (await rpc('qb_text_counts')) || {}; } catch { AIT.n = {}; } return AIT.n; },
  load(subject, off) { return rpc('qb_text_list', { p_kind: AIT.fine ? 'fine' : 'open', p_subject: subject || null, p_limit: 30, p_offset: off || 0 }); },
  card(r) {
    const codes = (r.codes || []).filter(c => AIT.CODES.includes(c));
    const ai = r.ai_none ? `<p class="qb-at-ai">${icon('alert', 15)} ${esc(t('qb_at_ai_none'))}</p>` : r.ai_differ ? `<p class="qb-at-ai soft">${esc(t('qb_at_ai_differ'))}</p>` : '';
    return `<article class="card qb-q qb-at-c" data-id="${r.id}"><p class="qb-meta"><b class="qb-one">${esc(sName(r.subject))}</b><b class="qb-id">№ ${r.id}</b><span class="qb-tag">${r.pos}. ${esc(r.topic)}</span>
        <span class="muted small">${esc(lName(r.lang))}</span>${r.status !== 'ok' ? `<span class="badge qb-st ${r.status}">${esc(t('qb_' + r.status))}</span>` : ''}</p>
      <ul class="qb-at-why">${codes.map(c => `<li><b>${esc(t('qb_at_c_' + c))}</b> <span class="muted">${esc(t('qb_at_h_' + c))}</span></li>`).join('')}</ul>${ai}
      <p class="qb-p">${text(r.prompt)}</p>${r.image ? `<img class="qb-img" src="${esc(r.image)}" alt="">` : ''}
      <ol class="qb-o">${(r.options || []).map((o, i) => `<li class="${i === r.answer ? 'ok' : ''}"><b>${LET[i] || i + 1}</b><span>${QM.html(o)}</span></li>`).join('')}</ol>
      <div class="qb-a"><button type="button" class="btn sm" data-at="edit">${icon('edit', 14)} ${esc(t('qb_at_edit'))}</button>
        ${AIT.fine ? `<button type="button" class="btn sm ghost" data-at="undo">${esc(t('qb_ai_undo'))}</button>` : `<button type="button" class="btn sm ghost" data-at="ok">${esc(t('qb_at_ok'))}</button>`}</div></article>`;
  },
  // fills #aiList; rows = first page from viewAi
  render(el, rows, subject) {
    let list = rows || [], more = list.length >= 30;
    const head = `<div class="qb-at-h"><p class="muted small">${esc(t('qb_at_p'))}</p><label class="qb-ai-cb"><input type="checkbox" id="atFine"${AIT.fine ? ' checked' : ''}> ${esc(t('qb_at_fine'))}</label></div>`;
    const draw = () => {
      el.innerHTML = head + (list.length ? list.map(AIT.card).join('') + (more ? `<p class="qb-center"><button type="button" class="btn sm ghost" id="atMore">${esc(t('qb_ai_more'))}</button></p>` : '')
        : `<div class="card">${emptyState('check', t(AIT.fine ? 'qb_ai_empty' : 'qb_at_empty'))}</div>`);
      $('atFine').onchange = (e) => { AIT.fine = e.target.checked; viewAi().catch(fail); };
      const m = $('atMore');
      if (m) m.onclick = async () => { m.disabled = true;
        try { const x = await AIT.load(subject, list.length); list = list.concat(x); more = x.length >= 30; draw(); } catch (e) { toast(errText(e), 'err'); m.disabled = false; } };
      el.querySelectorAll('[data-at]').forEach(b => { b.onclick = async () => {
        const id = +b.closest('.qb-at-c').dataset.id, r = list.find(x => x.id === id), a = b.dataset.at;
        if (a === 'edit') {   // the question in the bank's own list and editor, found by its number
          F = { ...F, subject: r.subject, level: r.level || F.level, lang: '', status: '', topic: 0, q: String(r.id) };
          location.hash = ''; return;
        }
        b.disabled = true;
        try { await rpc('qb_text_ok', { p_id: id, p_undo: a === 'undo' }); toast(t('saved'));
          list = list.filter(x => x.id !== id); if (r && AIT.n[r.subject] != null) AIT.n[r.subject] = Math.max(0, AIT.n[r.subject] + (a === 'undo' ? 1 : -1));
          draw(); const c = document.querySelector('[data-k="text"] small'); if (c) c.textContent = AIT.total();
        } catch (e) { toast(errText(e), 'err'); b.disabled = false; } }; });
      hydrateIcons(el);
    };
    draw();
  }
};
