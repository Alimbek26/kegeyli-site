/* Dashboard card "My sections" (Dec 2026, step 2 of the portal plan; no SQL).
   The menu groups of THIS account as big tiles, each with its pages one tap away.
   Built only from the links already in #nav (navHtml / teacherNav), so roles, switches and the
   teacher extras (orders, question bank) stay in one place. Groups and colours = NAV_GROUPS + [data-g] in style.css.
   Re-drawn when the menu changes (ordAccess / qbAccess add links later) and when the waiting numbers change (kq-menu-n).
   Prefix dhb-, labels dhb_* in i18n.js. */
var DHB = (function () {
  const box = () => document.getElementById('hubCard');
  const href = (a) => a.getAttribute('href');
  const page = (h) => h.split(/[?#]/)[0];
  let last = '';

  function draw() {
    const el = box(), nav = document.getElementById('nav');
    if (!el || !nav) return;
    const who = (typeof CURRENT_PROFILE !== 'undefined' && CURRENT_PROFILE) || {};
    const links = [...nav.querySelectorAll(':scope > a')].filter(a => page(href(a)) !== 'dashboard.html');
    const groups = navGroups(links).filter(g => g.key && g.links.length);
    if (!groups.length) { el.hidden = true; return; }
    const num = (a) => (typeof menuN === 'function' ? menuN(a) : 0) || 0;
    const name = (a) => (a.querySelector('span')?.textContent || '').trim();
    const html = `<div class="card-h"><h2><span class="ic">${icon('layers', 18)}</span> ${esc(t('dhb_title'))}</h2></div>
      <div class="dhb-grid">${groups.map(g => {
        const n = g.links.reduce((s, a) => s + num(a), 0);
        return `<section class="dhb-tile" data-g="${esc(g.key)}">
          <h3><i class="dhb-gi">${icon(g.ic, 18)}</i><span>${esc(t(g.key))}</span>${n ? `<b class="dhb-n" title="${esc(t('mn_wait', { n }))}">${n > 99 ? '99+' : n}</b>` : ''}</h3>
          <ul>${g.links.map(a => {
            const k = num(a);
            return `<li><a href="${esc(href(a))}">${a.querySelector('svg') ? a.querySelector('svg').outerHTML : ''}<span>${esc(name(a))}</span>${k ? `<b class="dhb-k">${k > 99 ? '99+' : k}</b>` : ''}</a></li>`;
          }).join('')}</ul></section>`;
      }).join('')}</div>`;
    if (html === last) return;
    last = html; el.innerHTML = html; el.hidden = false;
  }

  function start() {
    const nav = document.getElementById('nav');
    if (!nav || !box()) return;
    const go = () => { try { draw(); } catch (e) { console.warn('sections card', e); } };
    new MutationObserver(() => { if (nav.querySelector(':scope > a')) go(); }).observe(nav, { childList: true });
    document.addEventListener('kq-menu-n', go);
    if (nav.querySelector(':scope > a')) go();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
  return { draw };
})();
