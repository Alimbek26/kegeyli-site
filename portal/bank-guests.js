// Page "Other schools" (guests.html, admins only; sql/116, 182, 186): teachers of other schools who make DTM tests on dtm.html and counsellors who use the
// university match on match.html. Approving somebody who signed up on match.html switches the match on at once.
// Approve an account (it gets the free trial booklets once), block it, add booklets after a payment, see what they made. Helpers ($, rpc, dlg, errText, refresh) are in guests.js.
async function viewGuests() {
  const R = await rpc('gx_admin'), S = R.settings || {}, A = R.accounts || [], link = new URL('dtm.html', location.href).href, mlink = new URL('match.html', location.href).href;
  const wait = A.filter(a => a.status === 'waiting').length;
  $('view').innerHTML = `<div class="card"><h2>${esc(t('qb_g_list', { n: A.length }))}${wait ? ` <span class="qb-tag">${esc(t('qb_g_wait_n', { n: wait }))}</span>` : ''}</h2>
      ${A.length ? A.map(a => `<div class="qb-grow" data-g="${esc(a.id)}"><div><b>${esc(a.full_name)}</b> <span class="qb-tag qb-g-${esc(a.status)}">${esc(t('qb_g_st_' + a.status))}</span> <span class="qb-tag">${esc(t(a.match_asked ? 'qb_g_k_match' : 'qb_g_k_dtm'))}</span>
          <small class="muted">${esc([a.school, a.region, a.phone, a.email].filter(Boolean).join(' · '))}</small>
          <small class="muted">${esc(t('qb_g_nums', { c: a.credits, t: a.tests, u: a.used, p: Number(a.paid || 0).toLocaleString('ru-RU') }))} · ${esc(fmtDateTime(a.created_at))}</small>${a.note ? `<small><i>${esc(a.note)}</i></small>` : ''}
          ${a.match_on != null ? `<small class="muted"><span class="qb-tag${a.match_on ? ' qb-g-approved' : ''}">${esc(t(a.match_on ? 'qb_g_match_on' : 'qb_g_match_off'))}</span>${a.match_on || a.match_students ? ' ' + esc(t('qb_g_match_n', { s: a.match_students || 0, r: a.match_runs || 0, c: Number(a.match_cost || 0).toFixed(2) })) : ''}</small>` : ''}</div>
        <div class="qb-gacts">${a.status !== 'approved' ? `<button type="button" class="btn sm" data-a="approved">${esc(t('qb_g_ok'))}</button>` : `<button type="button" class="btn sm" data-a="topup">${esc(t('qb_g_add'))}</button>`}
          ${a.status === 'approved' && a.match_on != null ? `<button type="button" class="btn sm ghost" data-a="match">${esc(t(a.match_on ? 'qb_g_match_stop' : 'qb_g_match_go'))}</button>` : ''}
          <button type="button" class="btn sm ghost" data-a="hist">${esc(t('qb_g_hist'))}</button>${a.status !== 'blocked' ? `<button type="button" class="btn sm ghost danger" data-a="blocked">${esc(t('qb_g_block'))}</button>` : ''}</div></div>`).join('')
      : `<p class="muted">${esc(t('qb_g_none'))}</p>`}</div>
    <div class="card"><h2>${esc(t('qb_g_links'))}</h2><h3>${esc(t('qb_g_match'))}</h3><p class="muted">${esc(t('qb_g_match_p'))}</p>
      <p class="qb-glink"><a href="${esc(mlink)}" target="_blank" rel="noopener">${esc(mlink)}</a> <button type="button" class="btn sm ghost" id="gCopyM">${esc(t('qb_g_copy'))}</button></p>
      <h3 style="margin-top:22px">${esc(t('qb_g_h'))}</h3><p class="muted">${esc(t('qb_g_p'))}</p>
      <p class="qb-glink"><a href="${esc(link)}" target="_blank" rel="noopener">${esc(link)}</a> <button type="button" class="btn sm ghost" id="gCopy">${esc(t('qb_g_copy'))}</button></p></div>
    <details class="card qb-gs"><summary><b>${esc(t('qb_g_dset'))}</b></summary>
      <form id="gSet" class="qb-gset" novalidate><label>${esc(t('qb_g_trial'))}<input name="tr" type="number" min="0" max="1000" value="${esc(S.trial || '0')}"></label>
        <label>${esc(t('qb_g_day'))}<input name="pd" type="number" min="1" max="100" value="${esc(S.per_day || '5')}"></label><label>${esc(t('qb_g_max'))}<input name="mx" type="number" min="1" max="300" value="${esc(S.max_copies || '200')}"></label>
        <label>${esc(t('qb_g_maxv'))}<input name="mv" type="number" min="1" max="6" value="${esc(S.max_versions || '3')}"><small class="muted">${esc(t('qb_g_maxv_p'))}</small></label>
        <label>${esc(t('qb_g_minv'))}<input name="mn" type="number" min="1" max="100" value="${esc(S.min_per_version || '10')}"><small class="muted">${esc(t('qb_g_minv_p'))}</small></label>
        <label class="wide">${esc(t('qb_g_pay'))}<textarea name="pt" rows="3" maxlength="1000" placeholder="${esc(t('qb_g_pay_ph'))}">${esc(S.pay_text || '')}</textarea><small class="muted">${esc(t('qb_g_pay_p'))}</small></label>
        <button class="btn">${esc(t('save'))}</button></form></details>`;
  $('gCopy').onclick = () => navigator.clipboard?.writeText(link).then(() => toast(t('qb_g_copied')));
  $('gCopyM').onclick = () => navigator.clipboard?.writeText(mlink).then(() => toast(t('qb_g_copied')));
  $('gSet').onsubmit = async (e) => { e.preventDefault(); const f = e.target.elements;
    try { await rpc('gx_admin_settings', { p_trial: +f.tr.value, p_per_day: +f.pd.value, p_max_copies: +f.mx.value, p_pay_text: f.pt.value, p_max_versions: +f.mv.value, p_min_per_version: +f.mn.value }); toast(t('saved')); } catch (x) { toast(errText(x), 'err'); } };
  $('view').querySelectorAll('[data-a]').forEach(b => { b.onclick = async () => {
    const a = A.find(x => x.id === b.closest('[data-g]').dataset.g), k = b.dataset.a;
    if (k === 'approved') { if (await ask(t(a.match_asked && a.status === 'waiting' ? 'qb_g_ok_qm' : 'qb_g_ok_q', { n: a.full_name, s: a.school, b: S.trial || 0 }))) { try { await rpc('gx_admin_set', { p_profile: a.id, p_status: 'approved' }); toast(t('saved')); refresh(); } catch (x) { toast(errText(x), 'err'); } } return; }
    if (k === 'blocked') { if (await ask(t('qb_g_block_q', { n: a.full_name }), { danger: true })) { try { await rpc('gx_admin_set', { p_profile: a.id, p_status: 'blocked' }); refresh(); } catch (x) { toast(errText(x), 'err'); } } return; }
    if (k === 'match') { if (a.match_on || await ask(t('qb_g_match_q', { n: a.full_name, s: a.school }))) { try { await rpc('gx_match_set', { p_profile: a.id, p_on: !a.match_on }); toast(t('saved')); refresh(); } catch (x) { toast(errText(x), 'err'); } } return; }
    if (k === 'topup') return dlg(`<h2>${esc(t('qb_g_add'))}</h2><p class="muted">${esc(a.full_name)} · ${esc(a.school)} · ${esc(t('qb_g_have', { n: a.credits }))}</p>
        <label>${esc(t('qb_g_books'))}<input name="bk" type="number" min="1" max="10000" required></label><label>${esc(t('qb_g_sum'))}<input name="am" type="number" min="0" step="1000" inputmode="numeric"></label>
        <label>${esc(t('qb_g_note'))}<input name="nt" maxlength="300" placeholder="${esc(t('qb_g_note_ph'))}"></label>`,
      async (f) => { if (!(+f.bk.value > 0)) throw t('qb_e_fields'); await rpc('gx_admin_topup', { p_profile: a.id, p_booklets: Math.floor(+f.bk.value), p_amount: f.am.value === '' ? 0 : Math.floor(+f.am.value), p_note: f.nt.value || null }); });
    let H; try { H = await rpc('gx_admin_history', { p_profile: a.id }); } catch (x) { return toast(errText(x), 'err'); }
    const d = dlg(`<h2>${esc(a.full_name)}</h2><p class="muted">${esc(a.school)}</p><h3>${esc(t('qb_g_tests'))}</h3>${H.tests.length ? H.tests.map(x => `<div class="qb-gh"><span>№ G${x.id} · ${esc(x.title)} · ${esc(fmtDate(x.held_on))} · ${esc(x.parts.map(p => p[0] === 'b' ? sName(x[p]) : t('qb_rs_' + p)).join(', '))} · ${x.copies}</span><button type="button" class="btn sm ghost" data-gt="${x.id}">${esc(t('qb_x_keys'))}</button></div>`).join('') : `<p class="muted">—</p>`}
      <h3>${esc(t('qb_g_moves'))}</h3>${H.ledger.map(l => `<div class="qb-gh"><span><b>${l.delta > 0 ? '+' : ''}${l.delta}</b> · ${esc(t('gx_k_' + l.kind))}${l.amount ? ` · ${Number(l.amount).toLocaleString('ru-RU')} so‘m` : ''}${l.note ? ` · ${esc(l.note)}` : ''}</span><small class="muted">${esc(fmtDateTime(l.at))}${l.by ? ' · ' + esc(l.by) : ''}</small></div>`).join('')}`, async () => {});
    d.querySelector('[data-ok]').hidden = true;
    d.querySelectorAll('[data-gt]').forEach(x => { x.onclick = async () => { try { await BP.open('keys', await rpc('gx_get', { p_id: +x.dataset.gt }), t); } catch (y) { toast(errText(y), 'err'); } }; });
  }; });
}
