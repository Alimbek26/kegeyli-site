// Parents page (parents.html, sql/147, no new SQL): admins and class teachers see, class by class, which pupils already have a
// parent account linked, make a code for one pupil (printed slip) or codes for the whole class (parent-staff.js PARCL.open).
// Class teachers see only their own classes (teacher_classes role 'head'); the database still decides every code and list
// (parent_can_code). Labels parent-i18n.js (par_pg_*), styles parent.css (par-pg-).
const $ = (id) => document.getElementById(id);
const rpc = async (name, args) => { const { data, error } = await sb.rpc(name, args); if (error) throw error; return data; };
let ME = null, CLS = [], AT = null, ROWS = [];
const note = (ic, text, extra = '') => { $('view').innerHTML = `<section class="card par-msg">${icon(ic, 30)}<p>${esc(text)}</p>${extra}</section>`; hydrateIcons(); };

(async () => {
  ME = await getMe();
  if (!ME) return location.replace('index.html');
  if (!isStaff(ME.profile) || !requireFeature('parents')) return location.replace('dashboard.html');
  fillUser(ME.profile, ME.user);
  $('nav').innerHTML = navHtml('par_menu', ME.profile);
  const admin = ME.profile.role === 'admin';
  const { data: all, error } = await sb.from('classes').select('id, name, grade, letter, year_id').order('grade').order('letter');
  if (error) return note('alert', niceError(error));
  const yr = (all || []).map(c => c.year_id).sort().pop();
  CLS = (all || []).filter(c => c.year_id === yr);
  if (!admin) {
    const { data: hc } = await sb.from('teacher_classes').select('class_id').eq('profile_id', ME.user.id).eq('role', 'head');
    const mine = (hc || []).map(x => x.class_id); CLS = CLS.filter(c => mine.includes(c.id));
  }
  if (!CLS.length) return note('users', t('par_pg_none'));
  const want = decodeURIComponent((location.hash || '').slice(1));
  AT = (CLS.find(c => c.name === want) || CLS[0]).id;
  draw(); load();
})();

function draw() {
  const c = CLS.find(x => x.id === AT), admin = ME.profile.role === 'admin';
  const linked = ROWS.filter(r => r.links?.length).length;
  $('view').innerHTML = `<section class="card"><div class="card-h"><h2><span class="ic">${icon('family', 18)}</span>${esc(t('par_menu'))}</h2>
      ${admin ? `<a class="btn ghost sm" href="parent.html#links">${esc(t('par_pg_all'))}</a>` : ''}</div>
    <p class="muted small">${esc(t('par_pg_p'))}</p>
    <div class="par-pg-cls" role="group">${CLS.map(x => `<button type="button" class="chip${x.id === AT ? ' on' : ''}" data-c="${esc(x.id)}" aria-pressed="${x.id === AT}">${esc(x.name)}</button>`).join('')}</div></section>
  <section class="card mt"><div class="card-h"><h2>${esc(c.name)}</h2>${ROWS.length ? `<span class="badge">${esc(t('par_pg_n', { n: linked, all: ROWS.length }))}</span>` : ''}
      ${ROWS.length ? `<button type="button" class="btn sm" data-all>${icon('key', 15)} ${esc(t('par_cl_btn'))}</button>` : ''}</div>
    ${ROWS.loading ? '<div class="skel" style="height:120px"></div>' : !ROWS.length ? `<p class="muted">${esc(t('par_pg_empty'))}</p>`
      : `<table class="par-tab par-pg-tab"><tbody>${ROWS.map(r => `<tr><td><a href="student.html?id=${esc(r.id)}">${esc(r.full_name)}</a></td>
        <td>${r.links == null ? '<span class="muted">…</span>' : r.links.length ? r.links.map(l => `<span class="par-pg-ok">${icon('check', 14)} ${esc(l.parent_name || '—')}</span>`).join('<br>') : `<span class="muted">${esc(t('par_pg_nolink'))}</span>`}</td>
        <td class="par-pg-act">${r.code ? `<code>${esc(r.code)}</code> <button type="button" class="btn ghost sm" data-slip="${esc(r.id)}">${esc(t('par_st_print'))}</button>`
          : `<button type="button" class="btn ghost sm" data-one="${esc(r.id)}">${esc(t('par_st_make'))}</button>`}</td></tr>`).join('')}</tbody></table>`}</section>`;
  hydrateIcons();
}
async function load() {
  const at = AT;
  ROWS = []; ROWS.loading = true; draw();
  const { data, error } = await sb.from('students').select('id, full_name, status').eq('current_class_id', AT).eq('status', 'studying').order('full_name');
  if (at !== AT) return;   // another class was chosen meanwhile: never put these pupils under its name
  if (error) return note('alert', niceError(error));
  ROWS = (data || []).map(s => ({ ...s, links: null })); draw();
  for (let i = 0; i < ROWS.length; i += 6) {
    await Promise.all(ROWS.slice(i, i + 6).map(async r => { try { const l = await rpc('parent_links_list', { p_student: r.id }); r.links = Array.isArray(l) ? l : []; } catch (e) { r.links = []; } }));
    if (at !== AT) return; draw();
  }
}
document.addEventListener('click', async (e) => {
  const c = e.target.closest('[data-c]');
  if (c) {   // class ids are numbers (bigint), the button keeps them as text
    const k = CLS.find(x => String(x.id) === c.dataset.c); if (!k) return;
    AT = k.id; history.replaceState(null, '', '#' + encodeURIComponent(k.name)); return load();
  }
  const cls = () => CLS.find(x => x.id === AT)?.name || '';
  if (e.target.closest('[data-all]')) return window.PARCL?.open(ROWS, cls(), load);
  const one = e.target.closest('[data-one]');
  if (one) {
    one.disabled = true; const r = ROWS.find(x => x.id === one.dataset.one);
    try { r.code = await rpc('parent_code_make', { p_student: r.id }); draw(); } catch (x) { one.disabled = false; toast(niceError(x), 'err'); }
    return;
  }
  const sl = e.target.closest('[data-slip]');
  if (sl) { const r = ROWS.find(x => x.id === sl.dataset.slip); window.PARCL?.slip(r.full_name, cls(), r.code); }
});
