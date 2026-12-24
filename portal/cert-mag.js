// ===== Illustrated certificates report (cert-mag.html), staff only =====
// Reads the same tables as the tab "Report" (row rules: staff read students and certificates), draws the A4 pages with cert-mag-core.js
// and saves them with the browser's own "Save as PDF". Nothing is uploaded or stored.
const $ = (id) => document.getElementById(id);
(async () => {
  $('mgBack').textContent = '← ' + t('mg_back'); $('mgSave').textContent = t('mg_save'); $('mgHint').textContent = t('mg_hint'); $('mgWait').textContent = t('mg_wait');
  const me = await getMe();
  if (!me) return location.replace('index.html?next=' + encodeURIComponent(location.pathname));
  if (!isStaff(me.profile)) return location.replace('dashboard.html');
  const [st, ce, cl] = await Promise.all([
    fetchAll(() => sb.from('students').select('id, full_name, gender, current_class_id, status, left_on').order('id')),
    fetchAll(() => sb.from('student_exam_certificates').select('id, student_id, subject, scope, cert_type, level, result, valid_from, valid_to').order('id')),
    sb.from('classes').select('id, year_id, name, grade, letter')
  ]);
  const err = st.error || ce.error || cl.error;
  if (err) { $('mgWait').textContent = niceError(err); return; }
  const day = localDay(), R = CMAG.build({ students: st.data, certs: ce.data, classes: cl.data, today: day });
  if (!R.pages.length) { $('mgWait').textContent = t('mg_none'); return; }
  $('sheets').innerHTML = R.pages.join('');
  document.title = 'Sertifikatlar esabatı ' + day;   // becomes the file name of the PDF
  drawChecks(R.checks);
  try { await Promise.all(['400 20px Anton', '400 12px "Fira Sans"', '500 12px "Fira Sans"', '700 12px "Fira Sans"', '400 12px "Fira Sans Condensed"', '700 12px "Fira Sans Condensed"'].map(f => document.fonts.load(f, 'Aaıńǵ'))); } catch { /* the page still works with the spare font */ }
  await Promise.all([...document.images].map(i => (i.complete ? null : new Promise(ok => { i.onload = i.onerror = ok; }))));
  fitPages(); fitScreen(); addEventListener('resize', fitScreen);
  addEventListener('beforeprint', fitPages);
  $('mgSave').disabled = false; $('mgSave').onclick = () => print();
})();
// a page with more rows than usual is made a little smaller instead of being cut off
function fitPages() {
  const z = $('sheets').style.zoom; $('sheets').style.zoom = 1;
  document.querySelectorAll('.pg > .fit').forEach(f => {
    f.style.zoom = 1;
    const pg = f.parentElement, room = pg.querySelector('.ft').offsetTop - f.offsetTop - 6;
    for (let k = 1; f.getBoundingClientRect().height > room && k > .5;) { k -= .02; f.style.zoom = k.toFixed(2); }
  });
  $('sheets').style.zoom = z;
}
function fitScreen() { const w = document.documentElement.clientWidth, a4 = 794; $('sheets').style.zoom = w < a4 + 24 ? Math.max(.3, (w - 16) / a4).toFixed(3) : 1; }
// records in the portal that make the report less exact: shown on the screen only
function drawChecks(c) {
  const li = [];
  if (c.part.length) li.push(t('mg_c_sat', { n: c.part.map(x => x.name).join(', ') }));
  if (c.nodate.length) li.push(t('mg_c_date', { n: c.nodate.map(x => `${x.name} (${x.sub})`).join(', ') }));
  if (c.nores.length) li.push(t('mg_c_res', { n: c.nores.map(x => `${x.name} (${x.sub})`).join(', ') }));
  if (c.nogender) li.push(t('mg_c_gen', { n: c.nogender }));
  $('mgCheck').hidden = !li.length;
  $('mgCheck').innerHTML = `<b>${esc(t('mg_check'))}</b><ul>${li.map(x => `<li>${esc(x)}</li>`).join('')}</ul>`;
}
