// ===== Teachers (portal list) =====
// Facts come from the website (data/teachers.json, made by the site build); which teachers have portal accounts from
// the database table "teachers" (sql/14-teachers.sql). Every approved member can open this page.
const $ = (id) => document.getElementById(id);
const L4 = (a) => (Array.isArray(a) ? a[{ kaa: 0, en: 1, uz: 2, ru: 3 }[LANG]] : a);
let ME = null, TD = null, LINKED = {}, TECH = [];

(async () => {
  ME = await getMe();
  if (!ME) return location.replace('index.html?next=' + encodeURIComponent(location.pathname + location.search));
  if (!isMember(ME.profile)) return location.replace('dashboard.html');
  fillUser(ME.profile, ME.user);
  $('nav').innerHTML = navHtml('te_title', ME.profile);
  hydrateIcons();
  const [d, tq, ts] = await Promise.all([
    fetch('data/teachers.json', { cache: 'no-cache' }).then(r => r.ok ? r.json() : null).catch(() => null),
    sb.from('teachers').select('slug, profile_id'),
    sb.rpc('tech_staff')   // technical and service staff from Eduerp (sql/17): name and position only
  ]);
  TECH = (ts && ts.data) || [];
  if (!d) { $('grid').innerHTML = emptyState('x', t('something_wrong')); return; }
  TD = d; (tq.data || []).forEach(r => { LINKED[r.slug] = !!r.profile_id; });
  const subj = [...new Map(TD.teachers.map(x => [x.sk, L4(x.subj)])).entries()].sort((a, b) => a[1].localeCompare(b[1]));
  $('fSubj').innerHTML = `<option value="">${esc(t('te_all_subj'))}</option>` + subj.map(([k, v]) => `<option value="${esc(k)}">${esc(v)}</option>`).join('');
  const cats = [...new Map(TD.teachers.filter(x => x.ck).map(x => [x.ck, L4(x.cat)])).entries()];
  const order = ['high', 'first', 'second', 'spec'];
  cats.sort((a, b) => order.indexOf(a[0]) - order.indexOf(b[0]));
  $('fCat').innerHTML = `<option value="">${esc(t('te_all_cat'))}</option>` + cats.map(([k, v]) => `<option value="${esc(k)}">${esc(v)}</option>`).join('');
  const p = new URLSearchParams(location.search);
  $('q').value = p.get('q') || ''; $('fSubj').value = p.get('s') || ''; $('fCat').value = p.get('c') || ''; $('fHead').checked = p.get('h') === '1';
  ['q', 'fSubj', 'fCat', 'fHead'].forEach(id => $(id).addEventListener(id === 'q' ? 'input' : 'change', render));
  render();
})();

function nameColor(n) { let h = 0; for (const ch of n || '') h = (h * 31 + ch.charCodeAt(0)) % 360; return `hsl(${h} 45% 40%)`; }
function adminCard(x) {
  const href = x.teacher ? 'teacher.html?s=' + x.teacher : 'teacher.html?a=' + x.slug;
  return `<a class="card te-card te-lead lv${x.lv}" href="${esc(href)}" style="--cc:${esc(x.col)}">
    <span class="te-ph" style="--c:${nameColor(x.cy)}">${x.ph ? `<img src="/${esc(x.ph)}" alt="" loading="lazy">` : esc(initials(L4(x.n)))}</span>
    <span class="te-info"><b>${esc(L4(x.n))}</b><span class="te-role">${esc(L4(x.rn))}</span>
      <span class="te-tags">${x.extra.map(e => `<span class="te-tag">${icon('globe', 13)} ${esc(L4(e))}</span>`).join('')}
      ${x.teacher ? `<span class="te-tag head">${icon('book', 13)} ${esc(t('te_also_teaches'))}</span>` : ''}
      ${ME.profile.role === 'admin' && LINKED[x.slug] ? `<span class="te-tag acc" title="${esc(t('te_account'))}">${icon('check', 13)}</span>` : ''}</span></span></a>`;
}
function render() {
  const q = $('q').value.trim(), s = $('fSubj').value, c = $('fCat').value, h = $('fHead').checked;
  const list = TD.teachers.filter(x => (!s || x.sk === s) && (!c || x.ck === c) && (!h || x.head.length)
    && (!q || nameMatches(normName(x.n.join(' ') + ' ' + x.cy + ' ' + x.subj.join(' ')), q)))
    .sort((a, b) => L4(a.subj).localeCompare(L4(b.subj)) || L4(a.n).localeCompare(L4(b.n)));
  const u = new URLSearchParams(); if (q) u.set('q', q); if (s) u.set('s', s); if (c) u.set('c', c); if (h) u.set('h', '1');
  history.replaceState(null, '', location.pathname + (u.toString() ? '?' + u : ''));
  $('count').textContent = '· ' + t('te_n', { n: list.length });
  // administration: hidden when filtering by subject / category / class teacher
  const ad = (TD.leaders || []).filter(x => !s && !c && !h && (!q || nameMatches(normName(x.n.join(' ') + ' ' + x.cy + ' ' + x.rn.join(' ')), q)));
  $('adminSec').hidden = !ad.length;
  $('adminCount').textContent = '· ' + t('te_admin_n', { n: ad.length });
  const lvl = [0, 1, 2].map(v => ad.filter(x => x.lv === v)).filter(g => g.length);
  $('adminGrid').innerHTML = lvl.map(g => `<div class="te-orgrow">${g.map(adminCard).join('')}</div>`).join('');
  renderTech(q, s || c || h);
  if (!list.length) { $('grid').innerHTML = `<div class="card">${emptyState('search', t('te_none'))}</div>`; return; }   // (administration above still shows)
  $('grid').innerHTML = list.map(x => `<a class="card te-card" href="teacher.html?s=${esc(x.slug)}" style="--cc:${esc(x.col)}">
      <span class="te-ph" style="--c:${nameColor(x.cy)}">${x.ph ? `<img src="/${esc(x.ph)}" alt="" loading="lazy">` : esc(initials(L4(x.n)))}</span>
      <span class="te-info"><b>${esc(L4(x.n))}</b><small>${esc(L4(x.subj))}</small>
        ${x.cat ? `<span class="te-cat">${esc(L4(x.cat))}</span>` : ''}
        <span class="te-tags">${x.head.map(cl => `<span class="te-tag head">${icon('users', 13)} ${esc(t('te_head_of', { c: cl }))}</span>`).join('')}
        ${x.lpw ? `<span class="te-tag">${icon('clock', 13)} ${esc(t('te_per_week', { n: x.lpw }))}</span>` : ''}
        ${x.ach.length ? `<span class="te-tag gold">${icon('award', 13)} ${x.ach.length}</span>` : ''}
        ${ME.profile.role === 'admin' && LINKED[x.slug] ? `<span class="te-tag acc" title="${esc(t('te_account'))}">${icon('check', 13)}</span>` : ''}</span></span>
    </a>`).join('');
}

// Technical staff (sql/17): everyone in Eduerp without a website profile. Hidden when filtering by subject / category / class teacher.
const techPos = (x) => (x.positions || []).map(p => [p.position, p.subject].filter(Boolean).join(' · ')).join(' / ');
function renderTech(q, filtered) {
  const xs = filtered ? [] : TECH.filter(x => !q || nameMatches(normName(x.full_name + ' ' + techPos(x)), q))
    .sort((a, b) => techPos(a).localeCompare(techPos(b)) || a.full_name.localeCompare(b.full_name));
  $('techSec').hidden = !xs.length;
  $('techCount').textContent = '· ' + t('te_admin_n', { n: xs.length });
  $('techGrid').innerHTML = xs.map(x => { const n = nameCase(x.full_name); return `<a class="card te-card" href="worker.html?id=${esc(x.id)}" style="--cc:#5b6b73">
      <span class="te-ph" style="--c:${nameColor(n)}">${esc(initials(n))}</span>
      <span class="te-info"><b>${esc(n)}</b><small>${esc(techPos(x) || '—')}</small></span></a>`; }).join('');
}
