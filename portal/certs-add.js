/* Certificate tracker (certs.html): add an exam certificate with its file straight from a cell.
   Same rules and presets as the student page (student.js, sql/19): class (head) teachers of the student's
   class and admins add certificates; the file goes to R2 (private, purpose 'exam-certs'). */

const CA_TYPES = {
  nat: { type: 'Umumtaʼlim fanini bilish darajasi toʻgʻrisidagi milliy sertifikat', scope: 'national', by: 'Bilim va malakalarni baholash agentligi', years: 3, levels: ['A+', 'A', 'B+', 'B', 'C+', 'C'] },
  lang: { type: 'Chet tilini bilish darajasini aniqlash boʻyicha milliy sertifikat', scope: 'national', by: 'Bilim va malakalarni baholash agentligi', years: 2, levels: ['C1', 'B2', 'B1', 'A2'] },
  ielts: { type: 'IELTS (Academic)', scope: 'international', by: 'British Council', years: 2, levels: ['C2', 'C1', 'B2', 'B1'] },
  sat: { type: 'Digital Scholastic Assessment Test (Digital SAT)', scope: 'international', by: 'College Board (USA)', years: 0, levels: [] },
  other: { type: '', scope: 'national', by: '', years: 0, levels: [] }
};
// matrix column -> [certificate type, subject as written on the certificate]
const CA_COL = {
  ma: ['nat', 'Matematika'], fiz: ['nat', 'Fizika'], kim: ['nat', 'Kimyo'], bio: ['nat', 'Biologiya'], tar: ['nat', 'Tarix'],
  geo: ['nat', 'Geografiya'], kaa: ['nat', 'Qoraqalpoq tili va adabiyoti'], uz: ['nat', 'Ona tili va adabiyot (O‘zb)'],
  ru: ['nat', 'Rus tili va adabiyoti (rus)'], en: ['lang', 'Ingliz tili'], ielts: ['ielts', 'Ingliz tili'], sat: ['sat', 'SAT']
};
let CA_S = null, CA_ROW = null;
const caKind = (r) => Object.keys(CA_TYPES).find(k => k !== 'other' && CA_TYPES[k].type === r.cert_type) || 'other';

(function caDialog() {
  const d = document.createElement('dialog');
  d.id = 'dlgCertAdd'; d.className = 'ca-dlg';
  d.innerHTML = `<form method="dialog" id="fCA" novalidate>
  <div class="ct-dh k-g"><small id="caWho"></small><h2 id="caH">${esc(t('sc_add'))}</h2></div>
  <div class="ct-db ca-grid">
    <div class="span2"><label for="caType">${esc(t('sc_type'))}</label><select id="caType" name="ctype">
      <option value="nat">${esc(t('sp_cert_nat'))}</option><option value="lang">${esc(t('sp_cert_lang'))}</option>
      <option value="ielts">IELTS (Academic)</option><option value="sat">Digital SAT</option><option value="other">${esc(t('sc_other'))}</option></select></div>
    <div class="span2" id="caOtherL" hidden><label for="caOther">${esc(t('sc_type_name'))}</label><input id="caOther" name="cert_type" maxlength="160"></div>
    <div><label for="caSubj">${esc(t('sp_cert_subj'))}</label><input id="caSubj" name="subject" required maxlength="120"></div>
    <div><label for="caLevel">${esc(t('sp_cert_level'))}</label><input id="caLevel" name="level" maxlength="20" list="caLevels"></div>
    <div><label for="caRes">${esc(t('sp_cert_result'))}</label><input id="caRes" name="result" maxlength="20" inputmode="decimal"></div>
    <div><label for="caNo">${esc(t('sp_cert_no'))}</label><input id="caNo" name="cert_number" maxlength="60"></div>
    <div class="span2"><label for="caBy">${esc(t('sc_issued_by'))}</label><input id="caBy" name="issued_by" maxlength="160"></div>
    <div><label for="caFrom">${esc(t('sc_valid_from'))}</label><input id="caFrom" name="valid_from" type="date" required></div>
    <div><label for="caTo">${esc(t('sc_valid_to'))}</label><input id="caTo" name="valid_to" type="date"></div>
    <div class="span2"><label for="caFile">${esc(t('sc_file'))}</label>
      <label class="ca-drop" id="caDrop"><input id="caFile" name="file" type="file" accept=".pdf,.jpg,.jpeg,.png,.webp,application/pdf,image/*">
      <span class="ca-dz">${icon('upload', 22)}<b id="caFileName">${esc(t('ca_pick'))}</b><small>PDF, JPG, PNG · ≤ 20 MB</small><small id="caKeep" hidden>${esc(t('sc_file_keep'))}</small></span></label></div>
    <div class="span2"><label for="caNote">${esc(t('sp_notes'))}</label><input id="caNote" name="note" maxlength="300"></div>
    <datalist id="caLevels"></datalist>
    <p class="ct-err span2" id="caErr" hidden></p>
  </div>
  <div class="ct-df"><span class="grow"></span><button type="button" class="btn ghost" id="caCancel">${esc(t('ct_cancel'))}</button><button type="submit" class="btn" id="caSave">${esc(t('sp_save'))}</button></div>
</form>`;
  document.body.appendChild(d);
  const f = $('fCA');
  const preset = (fill) => {
    const p = CA_TYPES[f.ctype.value];
    $('caOtherL').hidden = f.ctype.value !== 'other';
    $('caLevels').innerHTML = p.levels.map(l => `<option value="${esc(l)}">`).join('');
    if (fill) { f.issued_by.value = p.by; validTo(); }
  };
  const validTo = () => {
    const p = CA_TYPES[f.ctype.value];
    if (!p.years || !f.valid_from.value) return;
    const x = new Date(f.valid_from.value + 'T00:00:00Z');
    x.setUTCFullYear(x.getUTCFullYear() + p.years); x.setUTCDate(x.getUTCDate() - 1);
    f.valid_to.value = x.toISOString().slice(0, 10);
  };
  f.ctype.addEventListener('change', () => { if (!CA_TYPES[f.ctype.value].years) f.valid_to.value = ''; preset(true); });   // SAT has no end date: do not keep the one worked out for the type chosen before
  f.valid_from.addEventListener('change', () => { if (!CA_ROW) validTo(); });
  f.file.addEventListener('change', () => { const x = f.file.files[0]; $('caFileName').textContent = x ? x.name : t('ca_pick'); $('caDrop').classList.toggle('on', !!x); });
  $('caCancel').onclick = () => d.close();
  window.openCertAdd = (s, k, row) => {
    CA_S = s; CA_ROW = row || null; f.reset(); $('caErr').hidden = true; $('caFileName').textContent = t('ca_pick'); $('caDrop').classList.remove('on');
    $('caH').textContent = t(row ? 'sc_edit' : 'sc_add'); $('caKeep').hidden = !(row && (row.file_id || row.file_key));
    if (row) {
      f.ctype.value = caKind(row); preset(false);
      ['cert_type', 'subject', 'level', 'result', 'cert_number', 'issued_by', 'valid_from', 'valid_to', 'note'].forEach(n => { f[n].value = row[n] || ''; });
    } else {
    const [ty, subj] = CA_COL[k] || ['other', ''];
    f.ctype.value = ty; f.subject.value = subj; preset(true);
    }
    $('caWho').textContent = s.name + ' · ' + s.cls;
    d.showModal(); f.valid_from.focus();
  };
  f.addEventListener('submit', async (e) => {
    e.preventDefault();
    const err = (m) => { $('caErr').textContent = m; $('caErr').hidden = false; };
    if (!f.subject.value.trim() || !f.valid_from.value) return err(t('ca_need'));
    if (f.ctype.value === 'other' && !f.cert_type.value.trim()) return err(t('ca_need'));
    if (f.valid_to.value && f.valid_to.value < f.valid_from.value) return err(t('sc_bad_dates'));
    const file = f.file.files[0];
    if (file && file.size > 20 * 1024 * 1024) return err(t('file_too_big', { x: file.name }));
    const p = CA_TYPES[f.ctype.value], val = (n) => f[n].value.trim() || null;
    const row = { student_id: CA_S.id, cert_type: f.ctype.value === 'other' ? val('cert_type') : p.type,
      scope: f.ctype.value === 'other' && CA_ROW && caKind(CA_ROW) === 'other' ? CA_ROW.scope || p.scope : p.scope,   // an international record with another type name stays international
      subject: val('subject'), level: val('level'), result: val('result'), cert_number: val('cert_number'),
      issued_by: val('issued_by'), valid_from: val('valid_from'), valid_to: val('valid_to'), note: val('note') };
    $('caSave').disabled = true; $('caErr').hidden = true;
    let up = null;
    try {
      if (file) { up = await r2Upload(file, { purpose: 'exam-certs', name: file.name }); row.file_id = up.id; }
      const ed = CA_ROW;
      if (ed) delete row.student_id;
      const { error } = ed ? await sb.from('student_exam_certificates').update(row).eq('id', ed.id) : await sb.from('student_exam_certificates').insert(row);
      if (error) throw error;
      if (up && ed && ed.file_id) filesApi({ action: 'delete', id: ed.file_id }).catch(() => {});   // replaced file
      d.close(); toast(t('sp_saved')); openClass(CUR.id);
    } catch (x) {
      if (up) filesApi({ action: 'delete', id: up.id }).catch(() => {});
      err(niceError(x));
    } finally { $('caSave').disabled = false; }
  });
})();

// called by cellDialog (certs.js): "Add certificate" button and file links
function bindCertAdd(s, k) {
  const b = $('cadd');
  if (b) b.onclick = () => { $('dlg').close(); openCertAdd(s, k); };
  $('dlg').querySelectorAll('[data-cedit]').forEach(x => { x.onclick = () => { $('dlg').close(); openCertAdd(s, k, CROW[x.dataset.cedit]); }; });
  $('dlg').querySelectorAll('[data-cdel]').forEach(x => { x.onclick = () => { $('dlg').close(); delCert(+x.dataset.cdel); }; });
  $('dlg').querySelectorAll('[data-cfile]').forEach(x => {
    x.onclick = async () => {
      const w = window.open('', '_blank'); x.disabled = true;
      try { const j = await filesApi({ action: 'cert-download', cert_id: Number(x.dataset.cfile) }); if (w) w.location.href = j.url; else location.href = j.url; }
      catch (e) { if (w) w.close(); toast(t('sp_cert_pdf_err'), 'err'); }
      finally { x.disabled = false; }
    };
  });
}
