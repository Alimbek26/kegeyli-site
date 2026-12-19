// AI check as a Home Screen app (bank.html#ai, manifest ai.webmanifest, icons app/ai-*.png from _src/tools/ai_icon.py).
// Loaded BEFORE bank-ai.js. Labels qb_aa_* in bank-i18n.js, styles qb-aa- in bank.css. Local saves: qb-aa-hide (card closed).
// - registers the portal service worker (sw.js), so the installed app opens fast and shows the last copy on a weak connection
// - a card in the AI tab: "Put it on the Home Screen" (one tap where the browser offers it, the steps on iPhone/iPad) and, for admins,
//   "Use this phone as a worker" (ai-worker.html)
// - the number of questions waiting for review on the app icon (setAppBadge: installed app on iPhone/iPad, Chrome, Edge)
// Notices to the phone go through the portal's Telegram bot (qb_ai_watch, sql/133); nothing here sends anything.
const QAA = (() => {
  const ua = navigator.userAgent || '';
  const IOS = /iPad|iPhone|iPod/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1);
  const store = (k, v) => { try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v); } catch {} return null; };
  const standalone = () => (window.matchMedia && matchMedia('(display-mode: standalone)').matches) || navigator.standalone === true;
  let prompt = null, dlg = null;
  if (standalone()) document.documentElement.classList.add('qb-aa-standalone');
  if ('serviceWorker' in navigator && /^https?:$/.test(location.protocol)) window.addEventListener('load', () => { navigator.serviceWorker.register('sw.js', { scope: './' }).catch(() => {}); });
  window.addEventListener('beforeinstallprompt', (e) => { e.preventDefault(); prompt = e; redraw(); });
  window.addEventListener('appinstalled', () => { prompt = null; if (dlg && dlg.open) dlg.close(); redraw(); if (typeof toast === 'function') toast(t('qb_aa_done')); });
  document.addEventListener('click', (e) => {
    if (e.target.closest('[data-aa-open]')) { e.preventDefault(); open(); }
    else if (e.target.closest('[data-aa-hide]')) { store('qb-aa-hide', '1'); redraw(); }
  });
  const SHARE = '<svg class="qb-aa-ic" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 15V3m0 0L8 7m4-4 4 4"/><path d="M7 11H6a2 2 0 0 0-2 2v6a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-6a2 2 0 0 0-2-2h-1"/></svg>';
  const PLUS = '<svg class="qb-aa-ic" viewBox="0 0 24 24" aria-hidden="true"><rect x="4" y="4" width="16" height="16" rx="4"/><path d="M12 8.5v7M8.5 12h7"/></svg>';

  // the card at the top of the AI tab; admin = also the phone-worker link
  function card(admin) {
    const inst = !standalone() && store('qb-aa-hide') !== '1';
    if (!inst && !admin) return '';
    return `<section class="card qb-aa" id="qbAa">${inst ? `<div class="qb-aa-row"><img src="app/ai-icon-192.png" width="44" height="44" alt="">
        <p><b>${esc(t('qb_aa_name'))}</b><span>${esc(t('qb_aa_promo'))}</span></p>
        <button type="button" class="btn sm" data-aa-open>${esc(t('qb_aa_go'))}</button>
        <button type="button" class="qb-aa-x" data-aa-hide aria-label="${esc(t('qb_aa_later'))}">${icon('x', 16)}</button></div>` : ''}
      ${admin ? `<p class="small qb-aa-w">${icon('tool', 15)} <span>${esc(t('qb_aa_worker'))}</span> <a href="ai-worker.html">${esc(t('qb_aa_worker_go'))}</a></p>` : ''}</section>`;
  }
  function redraw() { const box = document.getElementById('qbAa'); if (box) { const tmp = document.createElement('div'); tmp.innerHTML = card(!!box.querySelector('.qb-aa-w')); box.replaceWith(tmp.firstElementChild || document.createComment('')); if (typeof hydrateIcons === 'function') hydrateIcons(document.getElementById('view') || document.body); } if (dlg && dlg.open) draw(); }

  const steps = () => (IOS
    ? `<ol class="qb-aa-steps"><li>${esc(t('qb_aa_i1'))} ${SHARE}</li><li>${esc(t('qb_aa_i2'))} ${PLUS}</li><li>${esc(t('qb_aa_i3'))}</li></ol>`
    : `<ol class="qb-aa-steps"><li>${esc(t('qb_aa_a1'))}</li><li>${esc(t('qb_aa_a2'))}</li></ol>`);
  function draw() {
    dlg.innerHTML = `<div class="qb-aa-hero"><button type="button" class="qb-aa-x" data-close aria-label="${esc(t('cancel'))}">${icon('x', 18)}</button>
        <img src="app/ai-icon-192.png" width="80" height="80" alt=""><h2>${esc(t('qb_aa_name'))}</h2><p>${esc(t('qb_aa_lead'))}</p></div>
      <div class="qb-aa-body"><ul class="qb-aa-feats"><li><b>${esc(t('qb_aa_f1'))}</b><span>${esc(t('qb_aa_f1d'))}</span></li>
          <li><b>${esc(t('qb_aa_f2'))}</b><span>${esc(t('qb_aa_f2d'))}</span></li><li><b>${esc(t('qb_aa_f3'))}</b><span>${esc(t('qb_aa_f3d'))}</span> <a href="profile.html#notify">${esc(t('qb_aa_f3l'))}</a></li></ul>
        ${prompt ? '' : `<h3>${esc(t('qb_aa_how'))}</h3>${steps()}`}
        <div class="dlg-actions">${prompt ? `<button type="button" class="btn" id="qbAaGo">${esc(t('qb_aa_go'))}</button>` : ''}<button type="button" class="btn ghost" data-close>${esc(t('qb_aa_later'))}</button></div></div>`;
    const go = document.getElementById('qbAaGo');
    if (go) go.onclick = async () => { const p = prompt; if (!p) return; go.disabled = true; try { p.prompt(); const r = await p.userChoice; if (r && r.outcome === 'accepted') { prompt = null; dlg.close(); } } catch {} go.disabled = false; };
    if (typeof hydrateIcons === 'function') hydrateIcons(dlg);
  }
  function open() {
    if (dlg) dlg.remove();
    dlg = document.createElement('dialog'); dlg.className = 'qb-dlg qb-aa-dlg'; document.body.appendChild(dlg);
    dlg.addEventListener('click', (e) => { if (e.target === dlg || e.target.closest('[data-close]')) dlg.close(); });
    dlg.addEventListener('close', () => { dlg.remove(); dlg = null; });
    draw(); dlg.showModal();
  }
  // the number on the app icon: questions waiting for review (open) in the subjects this person sees
  function badge(n) { try { if (!navigator.setAppBadge) return; if (n > 0) navigator.setAppBadge(n); else navigator.clearAppBadge(); } catch {} }
  return { card, open, badge, standalone, IOS };
})();
