// Admin panel → "Page use" (admin.html#use, administrators only, sql/148): how often each portal page was opened in the last
// 7 / 30 / 90 days, per role, and which menu pages nobody opened. No person is stored (pu_counts has only day, page, role, count).
// Labels in i18n.js (au_*), styles in style.css (au-). Loaded before admin.js, opened by showTab.
const AUS = (() => {
  let DAYS = 30, busy = false;
  const ROLES = ['admin', 'teacher', 'student', 'parent'];
  // page name → menu label, read from the menu links of this page (#nav), else the file name
  const label = (page) => {
    const a = document.querySelector(`#nav a[href^="${CSS.escape(page)}.html"]`);
    return a?.querySelector('span')?.textContent.trim() || page;
  };
  async function open() {
    const box = document.getElementById('useBox'); if (!box || busy) return;
    busy = true; box.innerHTML = '<div class="card skel" style="height:160px"></div>';
    const { data, error } = await sb.rpc('pu_stats', { p_days: DAYS });
    busy = false;
    if (error) { box.innerHTML = `<section class="card"><p class="muted">${esc(/pu_stats|does not exist|schema cache/.test(error.message || '') ? t('au_not_run') : niceError(error))}</p></section>`; return; }
    const by = {};
    (data || []).forEach(r => { const p = by[r.page] || (by[r.page] = { page: r.page, all: 0, last: null }); p[r.role] = (p[r.role] || 0) + Number(r.opens); p.all += Number(r.opens); if (!p.last || r.last_day > p.last) p.last = r.last_day; });
    const rows = Object.values(by).sort((a, b) => b.all - a.all);
    const menu = [...new Set([...document.querySelectorAll('#nav > a[href]')].map(a => a.getAttribute('href').split(/[?#]/)[0].replace(/\.html$/, '')))];
    const never = menu.filter(p => !by[p]);
    const max = rows[0]?.all || 1;
    box.innerHTML = `<section class="card"><div class="card-h"><h2>${esc(t('au_h'))}</h2>
        <div class="au-days" role="group">${[7, 30, 90].map(d => `<button type="button" class="chip${d === DAYS ? ' on' : ''}" data-au="${d}" aria-pressed="${d === DAYS}">${esc(t('au_days', { n: d }))}</button>`).join('')}</div></div>
      <p class="muted small">${esc(t('au_p'))}</p>
      ${rows.length ? `<table class="au-tab"><thead><tr><th>${esc(t('au_page'))}</th><th>${esc(t('au_all'))}</th>${ROLES.map(r => `<th>${esc(t('au_r_' + r))}</th>`).join('')}<th>${esc(t('au_last'))}</th></tr></thead><tbody>
        ${rows.map(r => `<tr><td><span class="au-bar" style="--w:${Math.max(3, Math.round(100 * r.all / max))}%"></span><span>${esc(label(r.page))}</span></td><td><b>${r.all}</b></td>${ROLES.map(x => `<td>${r[x] || ''}</td>`).join('')}<td class="muted small">${esc(fmtDate(new Date(r.last + 'T00:00:00')))}</td></tr>`).join('')}</tbody></table>`
        : `<p class="muted">${esc(t('au_empty'))}</p>`}</section>
      ${never.length && rows.length ? `<section class="card mt"><h3>${esc(t('au_never', { n: DAYS }))}</h3><p>${never.map(p => `<span class="chip">${esc(label(p))}</span>`).join(' ')}</p><p class="muted small">${esc(t('au_never_p'))}</p></section>` : ''}`;
  }
  document.addEventListener('click', (e) => { const b = e.target.closest('[data-au]'); if (b) { DAYS = +b.dataset.au; open(); } });
  return { open };
})();
