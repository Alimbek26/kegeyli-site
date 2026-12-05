// ===== Staff records from Eduerp (portal, administrator only) =====
// Every person in Eduerp's staff list (table staff_records, filled from Eduerp). People with a portal profile link to it;
// the others (technical and service staff, part-timers) open their record here (staff.html?id=<Eduerp person id>).
const $ = (id) => document.getElementById(id);
const L4 = (a) => (Array.isArray(a) ? a[{ kaa: 0, en: 1, uz: 2, ru: 3 }[LANG]] : a);
let ME = null, ROWS = [], TD = null, SR = null;
const isAdmin = () => ME.profile.role === 'admin';
const fact = (label, value, ic) => `<div class="sp-fact">${ic ? `<span class="ic">${icon(ic, 18)}</span>` : ''}<div><small>${esc(label)}</small><b>${value}</b></div></div>`;
const telHref = (p) => 'tel:' + String(p).replace(/[^\d+]/g, '');

(async () => {
  ME = await getMe();
  if (!ME) return location.replace('index.html?next=' + encodeURIComponent(location.pathname + location.search));
  fillUser(ME.profile, ME.user);
  $('nav').innerHTML = navHtml('sf_title', ME.profile); hydrateIcons();
  if (!isAdmin()) { $('box').innerHTML = `<div class="card">${emptyState('lock', t('sp_no_access'))}</div>`; return; }
  const [r, d] = await Promise.all([
    sb.from('staff_records').select('*').order('full_name'),
    fetch('data/teachers.json', { cache: 'no-cache' }).then(x => x.ok ? x.json() : null).catch(() => null)
  ]);
  if (r.error) { $('box').innerHTML = `<div class="card">${emptyState('x', niceError(r.error))}</div>`; return; }
  ROWS = r.data || []; TD = d;
  const id = new URLSearchParams(location.search).get('id');
  if (id) return showOne(+id);
  showList();
})();

function profileHref(slug) {
  if (!slug) return '';
  const L = TD && (TD.leaders || []).find(x => x.slug === slug);
  if (L) return L.teacher ? 'teacher.html?s=' + L.teacher : 'teacher.html?a=' + slug;
  return 'teacher.html?s=' + slug;
}
const posText = (R) => (R.positions || []).map(p => [p.position, p.subject].filter(Boolean).join(' · ')).filter(Boolean).join(' / ');

function showList() {
  $('box').innerHTML = `<div class="card te-bar"><div class="search grow"><span data-icon="search" data-size="16"></span><input id="q" type="search" autocomplete="off" placeholder="${esc(t('te_search'))}"></div>
    <select id="fLink"><option value="">${esc(t('sf_all'))}</option><option value="1">${esc(t('sf_linked'))}</option><option value="0">${esc(t('sf_unlinked'))}</option></select></div>
    <div class="card"><div class="table-wrap"><table class="sp-certs" id="tbl"></table></div><p class="muted small">${esc(t('sp_idn_lock'))} · Eduerp</p></div>`;
  hydrateIcons();
  const draw = () => {
    const q = $('q').value.toLowerCase().trim(), f = $('fLink').value;
    const xs = ROWS.filter(R => (!q || (R.full_name + ' ' + posText(R)).toLowerCase().includes(q)) && (f === '' || (f === '1') === !!R.teacher_slug));
    $('tbl').innerHTML = `<thead><tr><th>${esc(t('sp_full_name'))} <small class="muted">${xs.length}</small></th><th>${esc(t('te_pos'))}</th><th>${esc(t('sp_phone'))}</th><th>${esc(t('sp_birth'))}</th><th></th></tr></thead><tbody>` +
      xs.map(R => {
        const href = R.teacher_slug ? profileHref(R.teacher_slug) : 'staff.html?id=' + R.eduerp_person_id;
        return `<tr><td><a href="${esc(href)}"><b>${esc(nameCase(R.full_name))}</b></a></td><td>${esc(posText(R) || '—')}<small class="muted">${esc((R.positions || []).map(p => p.employment).filter(Boolean).join(' / '))}</small></td>
          <td>${R.phone ? `<a href="${esc(telHref(R.phone))}">${esc(R.phone)}</a>` : '—'}</td><td>${R.birth_date ? esc(fmtDate(R.birth_date)) : '—'}</td>
          <td>${R.teacher_slug ? `<span class="badge st-studying">${esc(t('sf_profile'))}</span>` : `<span class="badge">${esc(t('sf_record'))}</span>`}</td></tr>`;
      }).join('') + '</tbody>';
  };
  $('q').addEventListener('input', draw); $('fLink').addEventListener('change', draw); draw();
}

function showOne(id) {
  SR = ROWS.find(R => R.eduerp_person_id === id);
  if (!SR) { $('box').innerHTML = `<div class="card">${emptyState('search', t('te_not_found'))}</div>`; return; }
  document.title = nameCase(SR.full_name) + ' · ' + t('portal');
  const link = SR.teacher_slug ? `<a class="btn sm" href="${esc(profileHref(SR.teacher_slug))}">${icon('user', 15)} ${esc(t('sf_profile'))}</a>` : '';
  $('box').innerHTML = `<p class="rsback"><a href="staff.html">← ${esc(t('sf_title'))}</a></p>
    <section class="card sp-hero"><div class="sp-id"><h1>${esc(nameCase(SR.full_name))}</h1><div class="sp-meta"><span class="sp-chip">${icon('flag', 15)} ${esc(posText(SR) || '—')}</span></div><div class="sp-acts">${link}</div></div></section>
    ${staffCard()}`;
  hydrateIcons();
}

function staffCard() {
  if (!isAdmin() || !SR) return '';
  const R = SR, d = (x) => x || '—';
  const pos = (R.positions || []).map(p => [p.position, p.subject, p.employment].filter(Boolean).join(' · ')).filter(Boolean);
  const doc = R.document ? [R.document.type, [R.document.series, R.document.number].filter(Boolean).join(' '), R.document.issued ? t('sr_doc_issued', { d: R.document.issued }) : '', R.document.expires ? t('sr_doc_until', { d: R.document.expires }) : ''].filter(Boolean).join(' · ') : '';
  const facts = [
    pos.length ? fact(t('te_pos'), pos.map(esc).join('<br>'), 'flag') : '',
    fact(t('sp_birth'), R.birth_date ? esc(fmtDate(R.birth_date)) : '—', 'calendar'),
    fact(t('sp_gender'), esc(d(R.gender)), 'user'),
    fact(t('sp_nat'), esc([R.nationality, R.citizenship].filter(Boolean).join(' · ') || '—'), 'flag'),
    fact(t('sp_birth_place'), esc(d(R.birth_place)), 'pin'),
    fact(t('sp_live_place'), esc(d(R.live_place)), 'home'),
    fact(t('sp_phone'), R.phone ? `<a href="${esc(telHref(R.phone))}">${esc(R.phone)}</a>` : '—', 'send'),
    fact(t('sp_pinfl'), `<code>${esc(d(R.pinfl))}</code>`, 'key'),
    fact(t('sp_inn'), `<code>${esc(d(R.inn))}</code>`, 'key'),
    fact(t('sp_doc'), esc(doc || '—'), 'paste'),
    fact(t('sp_disabled'), R.is_disabled ? esc(t('yes')) : esc(t('no')), 'shield')
  ].join('');
  const list = (arr, fn) => (arr && arr.length) ? `<ul class="sp-hlist">${arr.map(fn).join('')}</ul>` : `<p class="muted">—</p>`;
  const dipl = list(R.diplomas, x => `<li><b>${esc(x.institution_name || '—')}</b><div class="small">${esc([x.edu_type_name, x.degree_name, x.speciality_name, x.speciality_code].filter(Boolean).join(' · '))}</div>
    <small class="muted">${esc([x.edu_starting_date && (x.edu_starting_date + ' — ' + (x.edu_finishing_date || '')), x.edu_form_name, (x.diploma_serial || x.diploma_number) ? t('sr_diploma') + ' ' + [x.diploma_serial, x.diploma_number].filter(Boolean).join(' ') : '', x.diploma_given_date, x.status_name].filter(Boolean).join(' · '))}</small></li>`);
  const qual = list(R.qual_categories, x => `<li><b>${esc(x.qualificationcategoryname || '—')}</b>${x.schoolsubjectname ? ' · ' + esc(x.schoolsubjectname) : ''}
    <small class="muted"> ${esc([x.startdate && (x.startdate + ' — ' + (x.isindefinitely ? '∞' : (x.enddate || ''))), x.totalball ? t('sr_ball', { n: x.totalball }) : '', x.givenorganization, x.statusname].filter(Boolean).join(' · '))}</small></li>`);
  const cert = list(R.certificates, x => `<li><b>${esc(x.edustudycertificatetypename || '—')}</b>${x.edustudycertificatetypeleveltablename ? ` <span class="badge st-studying">${esc(x.edustudycertificatetypeleveltablename)}</span>` : ''}${x.result ? ' · ' + esc(x.result) : ''}
    <small class="muted"> ${esc([x.schoolsubjectname, x.givenorganization, [x.documentseries, x.documentnumber].filter(Boolean).join(' '), x.startdate && (x.startdate + ' — ' + (x.enddate || '')), x.statusname].filter(Boolean).join(' · '))}</small></li>`);
  const rel = (R.relatives || []).length ? `<h3>${icon('users', 16)} ${esc(t('sr_relatives'))}</h3>` + list(R.relatives, x => `<li><b>${esc(x.name || '—')}</b> <small class="muted">${esc([x.relation, x.birth_date].filter(Boolean).join(' · '))}</small><div>${esc(t('sp_pinfl'))}: <code>${esc(x.pinfl || '—')}</code></div></li>`) : '';
  return `<div class="card sp-idn"><div class="sp-lock">${icon('shield', 16)} ${esc(t('sp_idn_lock'))}</div>
    <div class="card-h"><h2><span class="ic">${icon('key', 18)}</span>${esc(t('sr_card'))}</h2><small class="muted">Eduerp · ${esc(fmtDate(R.synced_at))}</small></div>
    <div class="sp-facts">${facts}</div>
    <h3>${icon('grad', 16)} ${esc(t('sr_diplomas'))}</h3>${dipl}
    <h3>${icon('star', 16)} ${esc(t('sr_quals'))}</h3>${qual}
    <h3>${icon('award', 16)} ${esc(t('sp_certs'))}</h3>${cert}
    ${rel}</div>`;
}
