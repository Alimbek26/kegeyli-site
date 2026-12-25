// ===== Technical staff profile (worker.html?id=<Eduerp person id>) =====
// Opened from the "Tex xızmetkerleri" section of teachers.html. Every member sees the name and position (rpc tech_staff,
// sql/17). The administrator also sees the full Eduerp record (table staff_records, administrator only).
const $ = (id) => document.getElementById(id);
let ME = null, SR = null;
const isAdmin = () => ME.profile.role === 'admin';
const fact = (label, value, ic) => `<div class="sp-fact">${ic ? `<span class="ic">${icon(ic, 18)}</span>` : ''}<div><small>${esc(label)}</small><b>${value}</b></div></div>`;
const telHref = (p) => 'tel:' + String(p).replace(/[^\d+]/g, '');
const back = () => `<p class="rsback"><a href="workers.html">← ${esc(t('te_tech_h'))}</a></p>`;

(async () => {
  ME = await getMe();
  if (!ME) return location.replace('index.html?next=' + encodeURIComponent(location.pathname + location.search));
  if (!isMember(ME.profile)) return location.replace('dashboard.html');
  fillUser(ME.profile, ME.user);
  $('nav').innerHTML = navHtml('wk_menu', ME.profile); hydrateIcons();
  const id = +new URLSearchParams(location.search).get('id');
  const [ts, r] = await Promise.all([
    sb.rpc('tech_staff'),
    isAdmin() && id ? sb.from('staff_records').select('*').eq('eduerp_person_id', id).maybeSingle() : Promise.resolve({ data: null })
  ]);
  if (ts.error) { $('box').innerHTML = back() + `<div class="card">${emptyState('alert', niceError(ts.error))}</div>`; hydrateIcons(); return; }   // a failed request is not "no such person"
  const W = ((ts && ts.data) || []).find(x => +x.id === id);
  if (!W) { $('box').innerHTML = back() + `<div class="card">${emptyState('search', t('te_not_found'))}</div>`; hydrateIcons(); return; }
  SR = r && r.data;
  const name = nameCase(W.full_name);
  document.title = name + ' · ' + t('portal');
  const pos = (W.positions || []);
  const chips = pos.map(p => `<span class="sp-chip">${icon('flag', 15)} ${esc([p.position, p.subject].filter(Boolean).join(' · '))}</span>`).join('') || `<span class="sp-chip">${icon('flag', 15)} —</span>`;
  const facts = [
    fact(t('wk_role'), pos.length ? pos.map(p => esc([p.position, p.subject].filter(Boolean).join(' · '))).join('<br>') : '—', 'flag'),
    fact(t('wk_work'), esc(pos.map(p => p.employment).filter(Boolean).join(' / ') || '—'), 'clock')
  ].join('');
  $('box').innerHTML = back() + `<section class="card sp-hero"><span class="te-ph" style="--c:hsl(${[...name].reduce((h, c) => (h * 31 + c.charCodeAt(0)) % 360, 0)} 45% 40%);--cc:#5b6b73">${esc(initials(name))}</span>
      <div class="sp-id"><small class="muted">${esc(t('te_tech_h'))}</small><h1>${esc(name)}</h1><div class="sp-meta">${chips}</div></div></section>
    <div class="card"><div class="sp-facts">${facts}</div></div>
    ${staffCard()}`;
  hydrateIcons();
})();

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
