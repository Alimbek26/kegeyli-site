/* ===== Certificates sent in by students: what the student's window (cert-send.js) and the approvals page (approvals.js) share =====
   Needs certs-import.js (parseCert, addYears, loads pdf.js) and config.js. The database checks every value again (cu_fields in sql/205). */
const CUP = (() => {
  const KINDS = ['nat', 'lang', 'ielts', 'sat'], MAX = 10 * 1048576;
  // value stored in the portal → label key
  const SUBJ = {
    nat: { 'Matematika': 'ma', 'Fizika': 'fiz', 'Kimyo': 'kim', 'Biologiya': 'bio', 'Tarix': 'tar', 'Geografiya': 'geo', 'Informatika': 'inf', 'Qoraqalpoq tili va adabiyoti': 'kaa', 'Ona tili va adabiyot (O‘zb)': 'uz', 'Rus tili va adabiyoti (rus)': 'ru' },
    lang: { 'Ingliz tili': 'en', 'Turk tili': 'tr', 'Nemis tili': 'de', 'Fransuz tili': 'fr' }
  };
  const LEVELS = { nat: ['A+', 'A', 'B+', 'B', 'C+', 'C'], lang: ['C1', 'B2', 'B1', 'A2'], ielts: [], sat: [] };
  const YEARS = { nat: 3, lang: 2, ielts: 2, sat: 0 };
  const SCALE = [['A+', 70], ['A', 65], ['B+', 60], ['B', 55], ['C+', 50], ['C', 46]];   // as in _src/natcert.py
  const num = (v) => parseFloat(String(v ?? '').replace(',', '.'));
  const subjName = (v) => { const k = SUBJ.nat[v] || SUBJ.lang[v]; return k ? t('cu_s_' + k) : v; };
  const ieltsLevel = (r) => { const b = num(r); return b >= 8.5 ? 'C2' : b >= 7 ? 'C1' : b >= 5.5 ? 'B2' : b >= 4 ? 'B1' : ''; };
  // the level that this score normally has, when it is not the chosen one
  function offScale(d) {
    if (d.kind !== 'nat' || !d.level || !isFinite(num(d.result))) return '';
    const l = (SCALE.find(x => num(d.result) >= x[1]) || [''])[0]; return l && l !== d.level ? l : '';
  }
  function problem(d) {   // the first thing that is missing or impossible: [error key, field]
    const r = num(d.result), has = String(d.result || '').trim() !== '';
    if (!KINDS.includes(d.kind)) return ['cu_e_kind', 'kind'];
    if ((d.kind === 'nat' || d.kind === 'lang') && !d.subject) return ['cu_e_subject', 'subject'];
    if ((d.kind === 'nat' || d.kind === 'lang') && !d.level) return ['cu_e_level', 'level'];
    if ((d.kind === 'ielts' || d.kind === 'sat') && !has) return ['cu_e_result', 'result'];
    if (has && (!/^\d{1,4}([.,]\d{1,2})?$/.test(String(d.result).trim()) || (d.kind === 'ielts' && (r > 9 || r * 2 % 1)) || (d.kind === 'sat' && (r < 400 || r > 1600 || r % 10)) || ((d.kind === 'nat' || d.kind === 'lang') && r > 100))) return ['cu_e_result', 'result'];
    if (!d.from || d.from > localDay() || d.from < '2015-01-01') return ['cu_e_date', 'from'];
    if (d.to && d.to < d.from) return ['cu_e_date', 'to'];
    return null;
  }
  const payload = (d) => ({ kind: d.kind, subject: d.subject, level: d.kind === 'ielts' ? ieltsLevel(d.result) : d.kind === 'sat' ? '' : d.level, result: d.result, number: d.number, from: d.from, to: d.to });
  const title = (d) => [d.kind === 'ielts' ? 'IELTS' : d.kind === 'sat' ? 'SAT' : subjName(d.subject), d.kind === 'ielts' || d.kind === 'sat' ? d.result : d.level].filter(Boolean).join(' ');
  function why(e) {   // an error from the database or the files function in words
    const m = String(e && e.message || e);
    const k = { 'cu: kind': 'cu_e_kind', 'cu: subject': 'cu_e_subject', 'cu: level': 'cu_e_level', 'cu: result': 'cu_e_result', 'cu: date': 'cu_e_date', 'cu: too many': 'cu_e_many', 'cu: file': 'cu_e_file', 'cu: not allowed': 'cu_e_no',
      'cu: duplicate': 'ap_e_dup', 'cu: gone': 'ap_e_gone', 'cu: already answered': 'ap_e_gone', 'cu: account': 'ap_unlinked', 'cu: attach': 'ap_changed', 'cu: write the reason': 'ap_e_reason',
      'certificate upload not allowed': 'cu_e_day', 'file too large': 'cu_e_big', 'certificate:': 'cu_e_type' };
    const hit = Object.keys(k).find(x => m.includes(x)); return hit ? t(k[hit]) : niceError(e);
  }
  // pages of a PDF as pictures (pdf.js draws them: nothing inside the PDF can run)
  async function drawPdf(bytes, box, width, pages = 3) {
    await pdfLib();
    const doc = await _pdfjs.getDocument({ data: bytes.slice(0), isEvalSupported: false }).promise;
    for (let p = 1; p <= Math.min(doc.numPages, pages); p++) {
      const page = await doc.getPage(p), v0 = page.getViewport({ scale: 1 }), v = page.getViewport({ scale: width / v0.width });
      const c = document.createElement('canvas'); c.width = Math.round(v.width); c.height = Math.round(v.height); c.className = 'cu-page';
      await page.render({ canvasContext: c.getContext('2d'), viewport: v }).promise; box.append(c);
    }
    return doc.numPages;
  }
  async function pdfLib() { if (!_pdfjs) { _pdfjs = await import(PDFJS + 'pdf.min.mjs'); _pdfjs.GlobalWorkerOptions.workerSrc = PDFJS + 'pdf.worker.min.mjs'; } }
  async function readPdf(bytes) {   // what the certificate says; null when it cannot be read (a scan)
    const r = parseCert(await pdfText(bytes)); return r.fam && r.from ? r : null;
  }
  // a photo: upright, at most 2400 px, saved again as JPEG. This also removes the place and phone model that a camera writes into the file.
  async function photo(file, turn = 0) {
    const im = await createImageBitmap(file, { imageOrientation: 'from-image' }), k = Math.min(1, 2400 / Math.max(im.width, im.height)), w = Math.round(im.width * k), h = Math.round(im.height * k), side = turn % 2;
    const c = document.createElement('canvas'); c.width = side ? h : w; c.height = side ? w : h;
    const g = c.getContext('2d'); g.fillStyle = '#fff'; g.fillRect(0, 0, c.width, c.height); g.translate(c.width / 2, c.height / 2); g.rotate(turn * Math.PI / 2); g.drawImage(im, -w / 2, -h / 2, w, h);
    const small = Math.max(im.width, im.height) < 1000; im.close();
    const blob = await new Promise(ok => c.toBlob(ok, 'image/jpeg', .86)); if (!blob) throw new Error('photo');
    return { file: new File([blob], (file.name || 'photo').replace(/\.[^.]*$/, '') + '.jpg', { type: 'image/jpeg' }), small };
  }
  // the form: the same fields for the student and the administrator. `d` is changed in place, `on` is called after each change.
  function form(box, d, on) {
    const opt = Object.keys(SUBJ[d.kind] || {}), odd = d.subject && opt.length && !opt.includes(d.subject), lv = LEVELS[d.kind] || [], sat = d.kind === 'sat', l0 = (k) => `<small>${esc(t(k))}</small>`;
    box.innerHTML = `<fieldset class="cu-kinds" data-f="kind"><legend>${esc(t('cu_kind'))}</legend>${KINDS.map(k => `<label><input type="radio" name="cuKind" value="${k}"${k === d.kind ? ' checked' : ''}><span>${esc(t('cu_k_' + k))}</span></label>`).join('')}</fieldset>
      ${opt.length ? `<label class="cu-f wide" data-f="subject"><span>${esc(t(d.kind === 'lang' ? 'cu_langs' : 'cu_subject'))}</span><select name="subject"><option value="">${esc(t('cu_pick'))}</option>${opt.map(s => `<option value="${esc(s)}"${s === d.subject ? ' selected' : ''}>${esc(subjName(s))}</option>`).join('')}${odd ? `<option selected>${esc(d.subject)}</option>` : ''}</select></label>` : ''}
      ${lv.length ? `<fieldset class="cu-lv" data-f="level"><legend>${esc(t('cu_level'))}</legend>${(d.level && !lv.includes(d.level) ? [d.level, ...lv] : lv).map(l => `<label><input type="radio" name="cuLevel" value="${esc(l)}"${l === d.level ? ' checked' : ''}><span>${esc(l)}</span></label>`).join('')}</fieldset>` : ''}
      <label class="cu-f" data-f="result"><span>${esc(t('cu_result'))} ${lv.length ? l0('cu_opt') : ''}</span><input name="result" inputmode="decimal" autocomplete="off" maxlength="7" placeholder="${{ nat: '66.5', lang: '55', ielts: '6.5', sat: '1250' }[d.kind] || ''}" value="${esc(d.result || '')}"></label>
      <label class="cu-f" data-f="number"><span>${esc(t('cu_number'))} ${l0('cu_opt')}</span><input name="number" autocomplete="off" autocapitalize="characters" maxlength="40" value="${esc(d.number || '')}"></label>
      <label class="cu-f${sat ? ' wide' : ''}" data-f="from"><span>${esc(t(sat ? 'cu_from_sat' : 'cu_from'))}</span><input type="date" name="from" min="2015-01-01" max="${localDay()}" value="${esc(d.from || '')}"></label>
      ${sat ? '' : `<label class="cu-f" data-f="to"><span>${esc(t('cu_to'))} ${l0('cu_opt')}</span><input type="date" name="to" value="${esc(d.to || '')}"></label>`}
      <p class="cu-scale" hidden></p>`;
    const scale = () => { const l = offScale(d), p = box.querySelector('.cu-scale'); p.hidden = !l; if (l) p.textContent = t('cu_scale', { r: d.result, l }); };
    scale();
    box.onchange = box.oninput = (e) => {
      const el = e.target, k = { cuKind: 'kind', cuLevel: 'level' }[el.name] || el.name; if (!k || (el.type === 'radio' && e.type === 'input')) return;
      if (k === 'kind') {
        d.kind = el.value; d.level = ''; d.subject = d.kind === 'ielts' || d.kind === 'lang' ? 'Ingliz tili' : d.kind === 'sat' ? 'SAT' : '';
        d.to = addYears(d.from, YEARS[d.kind]); form(box, d, on); box.querySelector('[name=cuKind]:checked')?.focus(); return on(k);
      }
      d[k] = el.value.trim();
      if (k === 'from' && e.type === 'change' && d.from) { const to = box.querySelector('[name=to]'); if (to) { d.to = addYears(d.from, YEARS[d.kind]); to.value = d.to; } }
      el.closest('[data-f]')?.classList.remove('bad'); scale(); on(k);
    };
  }
  function mark(box, f) { const el = box.querySelector(`[data-f="${f}"]`); if (el) { el.classList.add('bad'); el.scrollIntoView({ block: 'center', behavior: 'smooth' }); el.querySelector('input, select')?.focus({ preventScroll: true }); } }
  return { KINDS, MAX, form, mark, problem, payload, title, subjName, why, drawPdf, readPdf, photo, num, offScale };
})();
