// "Other schools" (guests.html, admins only): accounts of guests from other schools in one place. The list itself is viewGuests() in bank-guests.js;
// labels qb_g_* (bank-i18n.js) + gx_* (dtm-i18n.js), styles bank.css. The old address bank.html#guests is sent here.
const $ = (id) => document.getElementById(id);
const rpc = async (name, args) => { const { data, error } = await sb.rpc(name, args); if (error) throw error; return data || []; };
const sName = (s) => t('qb_s_' + s);
function errText(e) {
  const m = String(e?.message || e || ''), map = [['only an admin', 'qb_e_rights'], ['permission denied', 'qb_e_rights'], ['does not exist', 'qb_e_setup'], ['Could not find the function', 'qb_e_setup']];
  const hit = map.find(([k]) => m.includes(k)); return hit ? t(hit[1]) : niceError(e);
}
function dlg(html, save) {
  const d = document.createElement('dialog'); d.className = 'qb-dlg';
  d.innerHTML = `<form method="dialog" novalidate>${html}<p class="ask-err" hidden></p><div class="dlg-actions"><button type="button" class="btn ghost" data-close>${esc(t('cancel'))}</button><button class="btn" data-ok>${esc(t('save'))}</button></div></form>`;
  document.body.appendChild(d); d.addEventListener('close', () => d.remove());
  d.addEventListener('click', (e) => { if (e.target.closest('[data-close]')) d.close(); });
  d.querySelector('form').onsubmit = async (e) => {
    e.preventDefault(); const b = d.querySelector('[data-ok]'), er = d.querySelector('.ask-err'); b.disabled = true; er.hidden = true;
    try { await save(d.querySelector('form').elements, d); d.close(); toast(t('saved')); await refresh(); } catch (x) { er.textContent = typeof x === 'string' ? x : errText(x); er.hidden = false; b.disabled = false; }
  };
  d.showModal(); hydrateIcons(d); return d;
}
async function refresh() {
  try { await viewGuests(); } catch (e) { $('view').innerHTML = `<div class="card">${emptyState('users', errText(e))}</div>`; }
  hydrateIcons($('view'));
}
(async () => {
  const me = await getMe();
  if (!me) return location.replace('index.html?next=' + encodeURIComponent(location.pathname));
  if (me.profile?.role !== 'admin' || !requireFeature('bank')) return location.replace('dashboard.html');
  fillUser(me.profile, me.user); $('nav').innerHTML = navHtml('gst_title', me.profile); $('sub').textContent = t('qb_g_sub');
  refresh();
})();
