// Lesson observations as an installable app: "Install app" button and sheet, the portal service worker (sw.js),
// the number on the app icon. Labels ob_app_* in observe-i18n.js, styles oa- in observe.css. Loaded before observe.js.
// Install is one tap where the browser offers it (Chrome, Edge, Samsung Internet); on iPhone/iPad and in other
// browsers the sheet shows the steps instead, because those browsers do not let a page start the install.
const OA = (() => {
  const ua = navigator.userAgent || '';
  const IOS = /iPad|iPhone|iPod/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1);
  const store = (k, v) => { try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v); } catch {} return null; };
  const standalone = () => (window.matchMedia && matchMedia('(display-mode: standalone)').matches) || navigator.standalone === true;
  const installed = () => standalone() || store('ob-app-installed') === '1';
  let prompt = null, dlg = null;
  const el = (id) => document.getElementById(id);
  const SHARE = '<svg class="oa-ic" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 15V3m0 0L8 7m4-4 4 4"/><path d="M7 11H6a2 2 0 0 0-2 2v6a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-6a2 2 0 0 0-2-2h-1"/></svg>';
  const PLUS = '<svg class="oa-ic" viewBox="0 0 24 24" aria-hidden="true"><rect x="4" y="4" width="16" height="16" rx="4"/><path d="M12 8.5v7M8.5 12h7"/></svg>';

  if (standalone()) document.documentElement.classList.add('oa-standalone');
  if ('serviceWorker' in navigator && /^https?:$/.test(location.protocol)) window.addEventListener('load', () => { navigator.serviceWorker.register('sw.js', { scope: './' }).catch(() => {}); });
  window.addEventListener('beforeinstallprompt', (e) => { e.preventDefault(); prompt = e; store('ob-app-installed', '0'); refresh(); });
  window.addEventListener('appinstalled', () => { prompt = null; store('ob-app-installed', '1'); if (dlg && dlg.open) dlg.close(); refresh(); if (typeof toast === 'function') toast(t('ob_app_done')); });
  document.addEventListener('click', (e) => {
    if (e.target.closest('[data-oa-open]')) { e.preventDefault(); open(); }
    else if (e.target.closest('[data-oa-hide]')) { store('ob-app-hide', '1'); promo(); }
  });

  // the button in the page header (nothing inside the installed app)
  const button = () => (installed() ? '' : `<button type="button" class="btn sm ghost oa-btn" data-oa-open>${icon('download', 16)} <span>${esc(t('ob_app_btn'))}</span></button>`);
  // one-time card under the title
  function promo() {
    const box = el('obApp'); if (!box) return;
    const show = !installed() && store('ob-app-hide') !== '1';
    box.hidden = !show;
    box.innerHTML = show ? `<img src="app/icon-192.png" width="44" height="44" alt=""><p><b>${esc(t('ob_app_name'))}</b><span>${esc(t('ob_app_promo'))}</span></p>
      <button type="button" class="btn sm" data-oa-open>${esc(t('ob_app_go'))}</button><button type="button" class="oa-x" data-oa-hide aria-label="${esc(t('ob_app_later'))}">${icon('x', 16)}</button>` : '';
  }
  function refresh() { promo(); document.querySelectorAll('.oa-btn').forEach(b => { b.hidden = installed(); }); if (dlg && dlg.open) draw(); }

  const pic = (d) => `<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${d}</svg>`;
  const PICS = { phone: '<rect x="7" y="2" width="10" height="20" rx="2.5"/><path d="M11 18h2"/>',
    nowifi: '<path d="M2 8.8a15 15 0 0 1 4.2-2.7M10.7 5a15 15 0 0 1 11.3 3.8M5 12.5a10 10 0 0 1 3.4-2M16.9 11.1a10 10 0 0 1 2.1 1.4M8.5 16a5 5 0 0 1 7 0M12 19.5h.01M3 3l18 18"/>',
    bolt: '<path d="M13 2 4 14h7l-1 8 9-12h-7z"/>' };
  const feats = () => [['phone', 'ob_app_f1', 'ob_app_f1d'], ['nowifi', 'ob_app_f2', 'ob_app_f2d'], ['bolt', 'ob_app_f3', 'ob_app_f3d']]
    .map(([i, a, b]) => `<li><span class="oa-fi">${pic(PICS[i])}</span><p><b>${esc(t(a))}</b><span>${esc(t(b))}</span></p></li>`).join('');
  const steps = () => (IOS
    ? `<ol class="oa-steps"><li>${esc(t('ob_app_i1'))} ${SHARE}</li><li>${esc(t('ob_app_i2'))} ${PLUS}</li><li>${esc(t('ob_app_i3'))}</li></ol>`
    : `<ol class="oa-steps"><li>${esc(t('ob_app_a1'))}</li><li>${esc(t('ob_app_a2'))}</li></ol><p class="small muted oa-note">${esc(t('ob_app_a3'))}</p>`);
  function draw() {
    dlg.innerHTML = `<div class="oa-hero"><button type="button" class="oa-x" data-close aria-label="${esc(t('cancel'))}">${icon('x', 18)}</button>
        <img src="app/icon-192.png" width="84" height="84" alt=""><h2>${esc(t('ob_app_name'))}</h2><p>${esc(t('ob_app_lead'))}</p></div>
      <div class="oa-body"><ul class="oa-feats">${feats()}</ul>
        ${prompt ? '' : `<h3 class="ob-h3">${esc(t('ob_app_how'))}</h3>${steps()}`}
        <div class="oa-acts">${prompt ? `<button type="button" class="btn oa-go" id="oaGo">${icon('download', 18)} ${esc(t('ob_app_go'))}</button>`
          : `<button type="button" class="btn ghost" id="oaCopy">${esc(t('ob_app_copy'))}</button>`}<button type="button" class="btn ghost" data-close>${esc(t('ob_app_later'))}</button></div></div>`;
    const go = el('oaGo'), cp = el('oaCopy');
    if (go) go.onclick = async () => { const p = prompt; if (!p) return; go.disabled = true; try { p.prompt(); const r = await p.userChoice; if (r && r.outcome === 'accepted') { prompt = null; store('ob-app-installed', '1'); dlg.close(); refresh(); } } catch {} go.disabled = false; };
    if (cp) cp.onclick = async () => { const u = location.origin + location.pathname; try { await navigator.clipboard.writeText(u); toast(t('ob_app_copied')); } catch { window.prompt('', u); } };
  }
  function open() {
    if (dlg) dlg.remove();
    dlg = document.createElement('dialog'); dlg.className = 'ob-dlg oa-dlg'; document.body.appendChild(dlg);
    dlg.addEventListener('click', (e) => { if (e.target === dlg || e.target.closest('[data-close]')) dlg.close(); });
    dlg.addEventListener('close', () => { dlg.remove(); dlg = null; });
    draw(); dlg.showModal();
  }
  // the number on the app icon: today's planned visits + observations waiting to be sent (where the device supports it)
  function badge(n) { try { if (!navigator.setAppBadge) return; if (n > 0) navigator.setAppBadge(n); else navigator.clearAppBadge(); } catch {} }

  return { button, promo, open, badge, standalone, IOS, has: () => !!prompt };
})();
