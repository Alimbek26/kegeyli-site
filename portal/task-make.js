/* "Make it a task": a button beside a finding (Data check, Indicator tables) that opens a filled-in task (tasks.html, sql/20 + 21; no SQL of its own).
   TKM.load() once → TKM.btn(ref, () => ({title, text})) in the HTML → TKM.wire(box, redraw). The task remembers its finding by the link in its text
   (…#check/<ref> or …#tables/<ref>), so a finding with an open task shows "Task given". ref = letters, digits, . _ - only, never a name. */
const TKM = (function () {
  const RE = /\/portal\/(?:certs\.html#check|reports\.html#tables)\/([\w.-]+)/, HOST = 'https://kegeyliqm.uz/portal/';
  let on = false, page = '', have = {}, items = {}, people = null, me = null;
  async function load(where, user) {
    page = where; me = user;
    try {
      const { data } = await sb.rpc('can_assign_tasks'); on = data === true; if (!on) return;
      const r = await fetchAll(() => sb.from('staff_tasks').select('id, description, status, created_at').eq('status', 'open').order('id'));
      if (r.error) { on = false; return; }
      have = {}; (r.data || []).forEach(x => { const m = RE.exec(x.description || ''); if (m) have[m[1]] = x.id; });
    } catch { on = false; }
  }
  // small = icon only (rows); the words are then in the tooltip
  function btn(ref, make, small) {
    if (!on) return ''; items[ref] = make;
    if (have[ref]) return `<a class="tkm-has" data-tkr="${esc(ref)}" href="tasks.html#t${have[ref]}" title="${esc(t('tkm_has'))}">${icon('check', 14)} ${esc(t('tkm_has'))}</a>`;
    return small ? `<button type="button" class="tkm-ic" data-tkm="${esc(ref)}" title="${esc(t('tkm_btn'))}" aria-label="${esc(t('tkm_btn') + ': ' + make().title)}">${icon('flag', 16)}</button>`
      : `<button type="button" class="btn ghost sm" data-tkm="${esc(ref)}">${icon('flag', 15)} ${esc(t('tkm_btn'))}</button>`;
  }
  function wire(box, redraw) {
    if (box._tkm) return; box._tkm = 1;
    box.addEventListener('click', (e) => { const b = e.target.closest('[data-tkm]'); if (!b) return; e.preventDefault(); e.stopPropagation(); open(b.dataset.tkm, redraw); }, true);
  }
  // the address of a finding: #check/<ref> → its row is brought into sight
  function show(box, hash) {
    const ref = ((hash || location.hash).split('/')[1] || ''); if (!/^[\w.-]+$/.test(ref)) return;
    const el = box.querySelector(`[data-tkm="${CSS.escape(ref)}"], [data-tkr="${CSS.escape(ref)}"]`), row = el && (el.closest('tr, li, section') || el); if (!row) return;
    for (let d = row.closest('details'); d; d = d.parentElement.closest('details')) d.open = true;
    row.classList.add('tkm-hit'); row.scrollIntoView({ block: 'center' }); setTimeout(() => row.classList.remove('tkm-hit'), 4000);
  }
  async function open(ref, redraw) {
    const it = items[ref](), link = HOST + page + '/' + ref, opener = document.activeElement;
    if (!people) { const { data } = await sb.rpc('task_people'); people = (data || []).filter(p => p.id !== me); }
    const d = document.createElement('dialog'); d.className = 'tkm-dlg'; d.setAttribute('aria-labelledby', 'tkmH');
    const day = (n) => localDay(n);
    d.innerHTML = `<form novalidate><header><h2 id="tkmH">${icon('flag', 20)} ${esc(t('tkm_h'))}</h2><button type="button" class="tkm-x" data-x aria-label="${esc(t('cancel'))}">${icon('x', 20)}</button></header>
      <label>${esc(t('tkm_title'))}<input name="ti" maxlength="200" value="${esc(it.title.slice(0, 200))}"></label>
      <label>${esc(t('tkm_text'))}<textarea name="tx" rows="5" maxlength="4500">${esc(it.text.slice(0, 4400))}</textarea></label>
      <fieldset><legend>${esc(t('tkm_who'))}</legend><div class="tkm-seg"><label><input type="radio" name="w" value="me" checked><span>${icon('user', 16)} ${esc(t('tkm_me'))}</span></label><label><input type="radio" name="w" value="o"><span>${icon('users', 16)} ${esc(t('tkm_other'))}</span></label></div>
        <div class="tkm-o" hidden><select name="p" aria-label="${esc(t('tkm_pick'))}"><option value="">${esc(t('tkm_pick'))}</option>${people.map(p => `<option value="${esc(p.id)}">${esc(p.full_name)}${p.job_title || p.subject ? ' · ' + esc(p.job_title || p.subject) : ''}</option>`).join('')}</select><p>${esc(t('tkm_note', { n: people.length }))}</p></div></fieldset>
      <fieldset><legend>${esc(t('tkm_due'))}</legend><div class="tkm-due"><input type="date" name="du" min="${day(0)}" value="${day(7)}" aria-label="${esc(t('tkm_due'))}">${[1, 3, 7, 14].map(n => `<button type="button" class="chip" data-n="${n}" aria-pressed="${n === 7}">${esc(t('tkm_d' + n))}</button>`).join('')}</div></fieldset>
      <p class="tkm-say" role="status"></p><footer><button type="button" class="btn ghost" data-copy>${icon('paste', 16)} ${esc(t('tkm_copy'))}</button><button class="btn" data-go>${icon('check', 16)} ${esc(t('tkm_save'))}</button></footer></form>`;
    document.body.appendChild(d); d.showModal();
    const f = d.querySelector('form'), end = () => { d.close(); d.remove(); if (opener && opener.isConnected) opener.focus({ preventScroll: true }); };
    const say = (x, ok) => { const q = d.querySelector('.tkm-say'); q.textContent = x; q.className = 'tkm-say ' + (ok ? 'ok' : 'err'); };   // a toast would be behind the window
    const chips = () => d.querySelectorAll('[data-n]').forEach(b => b.setAttribute('aria-pressed', day(+b.dataset.n) === f.du.value));
    d.addEventListener('cancel', (e) => { e.preventDefault(); end(); });
    f.addEventListener('change', () => { d.querySelector('.tkm-o').hidden = f.w.value !== 'o'; chips(); });
    d.addEventListener('click', async (e) => {
      const b = e.target.closest('button'); if (!b) return;
      if ('x' in b.dataset) end();
      else if (b.dataset.n) { f.du.value = day(+b.dataset.n); chips(); }
      else if ('copy' in b.dataset) {   // for somebody without an account: no portal link in it
        const s = [t('tkm_hello'), f.ti.value.trim(), f.tx.value.trim(), f.du.value ? t('tkm_until', { d: fmtDate(f.du.value) }) : ''].filter(Boolean).join('\n\n');
        try { await navigator.clipboard.writeText(s); } catch { const a = document.createElement('textarea'); a.value = s; d.appendChild(a); a.select(); document.execCommand('copy'); a.remove(); }
        say(t('tkm_copied'), 1);
      }
    });
    f.addEventListener('submit', async (e) => {
      e.preventDefault(); const ti = f.ti.value.trim(), who = f.w.value === 'me' ? me : f.p.value, go = d.querySelector('[data-go]');
      if (ti.length < 3) { f.ti.focus(); return say(t('tkm_e_title')); }
      if (!who) { f.p.focus(); return say(t('tkm_pick')); }
      if (!f.du.value || f.du.value < day(0)) { f.du.focus(); return say(t('tkm_e_due')); }
      go.disabled = true;
      const { data, error } = await sb.rpc('task_create', { p_title: ti, p_description: `${f.tx.value.trim()}\n\n${t('tkm_place')} ${link}`.trim(), p_category: 'other', p_priority: 'normal', p_due: new Date(f.du.value + 'T17:00:00+05:00').toISOString(), p_requires_file: false, p_files: [], p_assignees: [who], p_parent: null });
      if (error) { go.disabled = false; return say(niceError(error)); }
      have[ref] = data; end(); toast(t('tkm_saved')); redraw();
    });
    f.ti.focus(); f.ti.setSelectionRange(0, 0);
  }
  return { load, btn, wire, show };
})();
