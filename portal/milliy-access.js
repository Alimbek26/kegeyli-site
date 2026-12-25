// Milliy dástúr, part 5 (sql/198), the counsellor's side: who has opened their own page (dastur.html), one-time codes, disconnecting, "see as the student". Loaded BEFORE milliy.js.
// Labels mq_ac_* are in dastur-i18n.js. MACC.rows = null while sql/198 is not run (nothing is shown then). A code is shown once and is never saved in the page.
const MACC = (() => {
  const M = { rows: null };
  M.load = async () => { const { data, error } = await sb.rpc('md_access_list'); M.rows = error ? null : data || []; };
  const of = (id) => (M.rows || []).find(r => r.student_id === id) || {};
  const state = (s) => { const r = of(s.id); return r.linked_at ? `<span class="mq-st came">${esc(t('mq_ac_on'))}</span> <small class="muted">${esc(r.seen_on ? t('mq_ac_seen', { d: fmtDate(r.seen_on) }) : r.account || '')}</small>` : r.code_until ? `<span class="mq-st late">${esc(t('mq_ac_wait', { d: fmtDate(r.code_until) }))}</span>` : s.gmail ? `<span class="mq-st came">${esc(t('mq_ac_ready'))}</span>` : `<span class="mq-st">${esc(t('mq_ac_off'))}</span>`; };
  const btns = (s) => { const r = of(s.id); return r.linked_at ? `<button type="button" class="btn ghost sm" data-ac-cut="${s.id}">${esc(t('mq_ac_cut'))}</button>` : `${s.gmail ? `<button type="button" class="btn sm" data-ac-msg="${s.id}">${icon('send', 14)} ${esc(t('mq_ac_copy'))}</button>` : ''}<button type="button" class="btn ${s.gmail ? 'ghost ' : ''}sm" data-ac-make="${s.id}">${icon('plus', 14)} ${esc(t(r.code_until ? 'mq_ac_again' : 'mq_ac_make'))}</button>`; };
  // the message for the student, Karakalpak and Uzbek
  const copy = async (text) => { try { await navigator.clipboard.writeText(text); toast(t('mq_copied')); } catch (e) { toast(niceError(e), 'err'); } };
  M.open = `Assalawma áleykum!\nÓz betlerińiz tayyar: tapsırmalar, ushırasıwlar, universitetler.\n1. Ash: https://kegeyliqm.uz/dastur\n2. «Google arqalı kiriw» di bas hám dástúr platformasındaǵı Gmail adresińdi tańla.\nBoldı, kod kerek emes. Kirmese, maǵan jaz.\n\nO‘zbekcha: havolani och, “Google” tugmasini bos va dastur platformasidagi Gmail manzilingni tanla.`;
  M.message = (s, code) => `Assalawma áleykum, ${s.full_name.split(/\s+/)[0]}!\nSeniń óz betiń tayyar: tapsırmalar, ushırasıwlar, universitetler.\n1. Ash: https://kegeyliqm.uz/dastur\n2. Google menen kir\n3. Kodtı jaz: ${code}\nKod bir ret, 14 kún isleydi. Onı heshkimge berme.\n\nO‘zbekcha: havolani och, Google bilan kir va kodni yoz. Kod bir marta, 14 kun ishlaydi.`;
  const row = (s) => `<div class="mq-ac" data-ac="${s.id}"><div><b>${esc(s.full_name)}</b><div>${state(s)}</div></div><div class="mq-btns">${btns(s)}</div></div>`;
  function wire(root) {
    root.querySelectorAll('[data-ac-make]').forEach(b => { b.onclick = async () => {
      const s = stu(+b.dataset.acMake), box = b.closest('[data-ac]'); b.disabled = true; const { data, error } = await sb.rpc('md_code_make', { p_student: s.id }); if (error) { toast(errText(error), 'err'); b.disabled = false; return; }
      await M.load(); box.innerHTML = `<div><b>${esc(s.full_name)}</b><div class="mq-ac-code">${esc(data)}</div></div><div class="mq-btns"><button type="button" class="btn sm" data-cpm>${icon('send', 14)} ${esc(t('mq_ac_copy'))}</button></div>`;
      box.querySelector('[data-cpm]').onclick = () => copy(M.message(s, data));
    }; });
    root.querySelectorAll('[data-ac-msg]').forEach(b => { b.onclick = () => copy(M.open); });
    root.querySelectorAll('[data-ac-cut]').forEach(b => { b.onclick = async () => { const s = stu(+b.dataset.acCut); if (!await ask(t('mq_ac_cutq', { n: s.full_name }), { danger: true, ok: t('mq_ac_cut') })) return; const { error } = await sb.rpc('md_unlink', { p_student: s.id }); if (error) return toast(errText(error), 'err'); if ('gmail' in s) s.gmail = null; await M.load(); const box = b.closest('[data-ac]'); box.outerHTML = row(s); wire(root); }; });
  }
  M.button = () => (M.rows ? `<button class="btn ghost" id="aAcc">${icon('lock', 16)} ${esc(t('mq_ac_btn'))}</button>` : '');
  M.mount = () => { if ($('aAcc')) $('aAcc').onclick = open; };
  function open() {
    const d = document.createElement('dialog'); d.className = 'un-dlg mq-dlg'; d.innerHTML = `<div class="un-dlg-h"><h2>${icon('lock', 18)} ${esc(t('mq_ac_btn'))}</h2><button type="button" class="iconbtn" data-x aria-label="${esc(t('mq_leave_ok'))}">${icon('x', 18)}</button></div>${STU.some(s => s.gmail) ? `<p>${esc(t('mq_ac_all'))} <button type="button" class="btn sm" data-ac-msg="0">${icon('send', 14)} ${esc(t('mq_ac_copy'))}</button></p>` : ''}<p class="mq-hint">${icon('flag', 14)} ${esc(t('mq_ac_how'))}</p><p class="muted">${esc(t('mq_ac_priv'))}</p>${STU.filter(s => s.status !== 'left').map(row).join('')}`;
    document.body.appendChild(d); d.showModal(); wire(d); const close = () => { d.close(); d.remove(); route(); }; d.querySelector('[data-x]').onclick = close; d.addEventListener('cancel', (e) => { e.preventDefault(); close(); });
  }
  M.card = (s) => (!M.rows || s.status === 'left' ? '' : `<div class="card" id="acCard"><div class="card-h"><h2>${icon('lock', 18)} ${esc(t('mq_ac_t'))}</h2><a class="btn ghost sm" href="dastur.html?as=${s.id}">${icon('eye', 14)} ${esc(t('mq_ac_as'))}</a></div>${row(s)}</div>`);
  M.wire = () => { if ($('acCard')) wire($('acCard')); };
  return M;
})();
