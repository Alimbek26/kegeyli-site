// ===== Technical staff ("Xızmetkerler" menu) =====
// Everyone in Eduerp's staff list without a website profile (rpc tech_staff, sql/17): name and position only.
// Each card opens worker.html?id=<Eduerp person id>. Every approved member can open this page.
const $ = (id) => document.getElementById(id);
let ME = null, TECH = [];
const techPos = (x) => (x.positions || []).map(p => [p.position, p.subject].filter(Boolean).join(' · ')).join(' / ');
function nameColor(n) { let h = 0; for (const ch of n || '') h = (h * 31 + ch.charCodeAt(0)) % 360; return `hsl(${h} 45% 40%)`; }

(async () => {
  ME = await getMe();
  if (!ME) return location.replace('index.html?next=' + encodeURIComponent(location.pathname + location.search));
  if (!isMember(ME.profile)) return location.replace('dashboard.html');
  fillUser(ME.profile, ME.user);
  $('nav').innerHTML = navHtml('wk_menu', ME.profile);
  hydrateIcons();
  const r = await sb.rpc('tech_staff');
  if (r.error) { $('grid').innerHTML = `<div class="card">${emptyState('x', niceError(r.error))}</div>`; return; }
  TECH = r.data || [];
  $('q').value = new URLSearchParams(location.search).get('q') || '';
  $('q').addEventListener('input', render);
  render();
})();

function render() {
  const q = $('q').value.trim();
  history.replaceState(null, '', location.pathname + (q ? '?q=' + encodeURIComponent(q) : ''));
  const xs = TECH.filter(x => !q || nameMatches(normName(x.full_name + ' ' + techPos(x)), q))
    .sort((a, b) => techPos(a).localeCompare(techPos(b)) || a.full_name.localeCompare(b.full_name));
  $('count').textContent = '· ' + t('te_admin_n', { n: xs.length });
  if (!xs.length) { $('grid').innerHTML = `<div class="card">${emptyState('search', t('te_none'))}</div>`; return; }
  $('grid').innerHTML = xs.map(x => { const n = nameCase(x.full_name); return `<a class="card te-card" href="worker.html?id=${esc(x.id)}" style="--cc:#5b6b73">
      <span class="te-ph" style="--c:${nameColor(n)}">${esc(initials(n))}</span>
      <span class="te-info"><b>${esc(n)}</b><small>${esc(techPos(x) || '—')}</small></span></a>`; }).join('');
}
