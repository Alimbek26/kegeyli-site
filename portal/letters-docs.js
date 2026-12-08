// Letter desk, part 2 (sql/51): write documents in the portal on the school letterhead, then the usual QR stamp.
// Kinds: teacher letter, counsellor letter (both: free text), transcript (grades table → GPA), school report (form).
// Drafts live in uni_letter_drafts (only the writer and the counsellor read them), signatures in letter_signatures.
// PDFs are made in the browser with pdf-lib + fontkit and Liberation Serif (Times New Roman look, has ǵ ń ı ú).
// Used by letters.js: LD.openWriter(letter, { onPdf(file) }), LD.KINDS. Labels lt_w_* in letters-i18n.js.
const LD = (() => {
  const PDFLIB = 'https://cdn.jsdelivr.net/npm/pdf-lib@1.17.1/+esm';
  const FONTKIT = 'https://cdn.jsdelivr.net/npm/@pdf-lib/fontkit@1.1.1/+esm';
  const FONTS = { r: '/files/fonts/liberation-serif/LiberationSerif-Regular.ttf', b: '/files/fonts/liberation-serif/LiberationSerif-Bold.ttf',
    i: '/files/fonts/liberation-serif/LiberationSerif-Italic.ttf' };
  const SCHOOL = {
    en: 'KEGEYLI DISTRICT SPECIALIZED SCHOOL', name: 'Kegeyli District Specialized School', kaa: 'Kegeyli rayonı qánigelestirilgen mektebi',
    address: '9 Kegeyli Gúzari, Kegeyli town, Republic of Karakalpakstan, Uzbekistan, 230500',
    contacts: 'ixm013@piima.uz  ·  www.kegeyliqm.uz  ·  +998 90 654 33 98',
    director: 'Feruza Nizamatdinova', profile: 'kegeyliqm.uz/school-profile/'
  };
  const KINDS = ['teacher', 'counselor', 'transcript', 'school_report'];
  const SUBJECTS = ['Mathematics', 'Physics', 'Chemistry', 'Biology', 'English', 'Karakalpak language & literature', 'Uzbek language',
    'Russian language', 'History', 'Geography', 'Computer science', 'Physical education'];
  const PTS = { 5: 4, 4: 3, 3: 2, 2: 0 };   // same rule as the website GPA calculator (abroad/gpa/)
  const RATINGS = ['nobasis', 'below', 'average', 'good', 'verygood', 'excellent', 'outstanding', 'topfew'];
  const RATING_EN = { nobasis: 'No basis', below: 'Below average', average: 'Average', good: 'Good', verygood: 'Very good',
    excellent: 'Excellent (top 10%)', outstanding: 'Outstanding (top 5%)', topfew: 'One of the top few I have encountered' };
  const RIGOR = ['most', 'very', 'demanding', 'average', 'less'];
  const RIGOR_EN = { most: 'Most demanding', very: 'Very demanding', demanding: 'Demanding', average: 'Average', less: 'Less than average' };
  const RATE_ROWS = ['academic', 'extra', 'character', 'overall'];
  const RATE_EN = { academic: 'Academic achievement', extra: 'Extracurricular accomplishments', character: 'Personal qualities and character', overall: 'Overall' };
  const esc2 = (s) => esc(s == null ? '' : s);
  const $q = (root, s) => root.querySelector(s);

  /* ---------- GPA ---------- */
  function gpa(rows, years) {
    const per = {}, all = [];
    years.forEach(y => {
      const g = rows.map(r => +r.g?.[y]).filter(v => v >= 2 && v <= 5);
      per[y] = g.length ? { avg: g.reduce((a, b) => a + b, 0) / g.length, gpa: g.reduce((a, b) => a + PTS[b], 0) / g.length, n: g.length } : null;
      all.push(...g);
    });
    return { per, all: all.length ? { avg: all.reduce((a, b) => a + b, 0) / all.length, gpa: all.reduce((a, b) => a + PTS[b], 0) / all.length, n: all.length } : null };
  }
  const f2 = (v) => (v == null ? '—' : v.toFixed(2));

  /* ---------- PDF tools ---------- */
  let _lib = null, _bytes = null;
  async function tools() {
    if (!_lib) {
      const [lib, fk] = await Promise.all([import(PDFLIB), import(FONTKIT)]);
      _lib = { ...lib, fontkit: fk.default || fk };
    }
    if (!_bytes) {
      const get = (u) => fetch(u).then(r => { if (!r.ok) throw new Error('HTTP ' + r.status + ' ' + u); return r.arrayBuffer(); });
      const [r, b, i, logo] = await Promise.all([get(FONTS.r), get(FONTS.b), get(FONTS.i), get('/logo-512.png')]);
      _bytes = { r, b, i, logo };
    }
    return _lib;
  }
  async function newDoc(title) {
    const L = await tools();
    const doc = await L.PDFDocument.create();
    doc.registerFontkit(L.fontkit);
    const F = { r: await doc.embedFont(_bytes.r, { subset: true }), b: await doc.embedFont(_bytes.b, { subset: true }), i: await doc.embedFont(_bytes.i, { subset: true }) };
    const logo = await doc.embedPng(_bytes.logo);
    doc.setTitle(title); doc.setAuthor(SCHOOL.name); doc.setCreator('Kegeyli QM portal'); doc.setProducer('Kegeyli QM portal');
    const C = { teal: L.rgb(0.043, 0.373, 0.471), gold: L.rgb(0.949, 0.694, 0.204), ink: L.rgb(0.08, 0.1, 0.12), grey: L.rgb(0.38, 0.42, 0.45), line: L.rgb(0.8, 0.85, 0.87), rgb: L.rgb };
    const W = 595.28, H = 841.89, M = 62, BOTTOM = 112;   // A4; bottom kept free for the page line and the QR box
    let page = null, y = 0;
    const P = {
      doc, F, C, W, H, M,
      get page() { return page; }, get y() { return y; }, set y(v) { y = v; },
      head() {   // letterhead on page 1, a slim header on the next pages
        page = doc.addPage([W, H]);
        if (doc.getPageCount() === 1) {
          page.drawImage(logo, { x: M, y: H - 46 - 58, width: 58, height: 58 });
          const tx = M + 72;
          page.drawText(SCHOOL.en, { x: tx, y: H - 62, size: 14.5, font: F.b, color: C.teal });
          page.drawText(SCHOOL.kaa, { x: tx, y: H - 77, size: 10.5, font: F.i, color: C.ink });
          page.drawText(SCHOOL.address, { x: tx, y: H - 91, size: 8.6, font: F.r, color: C.grey });
          page.drawText(SCHOOL.contacts, { x: tx, y: H - 102, size: 8.6, font: F.r, color: C.grey });
          page.drawRectangle({ x: M, y: H - 116, width: W - 2 * M, height: 1.6, color: C.teal });
          page.drawRectangle({ x: M, y: H - 119.5, width: W - 2 * M, height: 0.8, color: C.gold });
          y = H - 146;
        } else {
          page.drawText(SCHOOL.name, { x: M, y: H - 40, size: 8.5, font: F.b, color: C.teal });
          page.drawRectangle({ x: M, y: H - 46, width: W - 2 * M, height: 0.7, color: C.line });
          y = H - 70;
        }
      },
      need(h) { if (y - h < BOTTOM) P.head(); },
      lines(text, font, size, width) {   // word wrap; keeps empty lines
        const out = [];
        String(text || '').split('\n').forEach(par => {
          const words = par.split(/\s+/).filter(Boolean); let cur = '';
          if (!words.length) { out.push(''); return; }
          words.forEach(w => {
            const t = cur ? cur + ' ' + w : w;
            if (font.widthOfTextAtSize(t, size) <= width || !cur) cur = t; else { out.push(cur); cur = w; }
          });
          out.push(cur);
        });
        return out;
      },
      text(text, { font = F.r, size = 11.5, lh = 1.38, color = C.ink, x = M, width = W - 2 * M, gap = 0 } = {}) {
        P.lines(text, font, size, width).forEach(l => {
          P.need(size * lh); y -= size * lh;
          if (l) page.drawText(l, { x, y, size, font, color });
        });
        y -= gap;
      },
      paragraphs(body, opt = {}) {   // blank line = new paragraph
        String(body || '').replace(/\r/g, '').split(/\n\s*\n/).map(s => s.trim()).filter(Boolean).forEach(p => P.text(p, { gap: 7, ...opt }));
      },
      async signature(sig, name, title, x = M) {
        if (sig?.image) {
          try {
            const png = await doc.embedPng(sig.image);
            const s = Math.min(150 / png.width, 46 / png.height);
            P.need(52); page.drawImage(png, { x, y: y - 46, width: png.width * s, height: png.height * s }); y -= 48;
          } catch (e) { console.warn('signature', e); y -= 30; }
        } else { P.need(34); y -= 30; page.drawRectangle({ x, y: y + 2, width: 150, height: 0.6, color: C.grey }); }
        P.text(name || '', { font: F.b, size: 11.5, x, width: W - M - x });
        if (title) P.text(title, { size: 10.5, x, width: W - M - x, color: C.grey });
        P.text(SCHOOL.name, { size: 10.5, x, width: W - M - x, color: C.grey });
      },
      async save() { return doc.save(); }
    };
    P.head();
    return P;
  }
  const dateEn = (d = new Date()) => d.toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric' });

  /* ---------- the three PDFs ---------- */
  async function letterPdf(v, sig) {
    const P = await newDoc(v.re || 'Letter of recommendation');
    P.text(v.date || dateEn(), { gap: 10 });
    if (v.to) P.text(v.to, { gap: 10 });
    if (v.re) P.text(v.re, { font: P.F.b, gap: 12 });
    P.paragraphs(v.body);
    P.text(v.closing || 'Sincerely,', { gap: 2 });
    await P.signature(v.useSig ? sig : null, v.name, v.title);
    return P.save();
  }
  async function transcriptPdf(v, sig) {
    const P = await newDoc('Official transcript — ' + v.student);
    const { F, C, M, W } = P;
    P.text('OFFICIAL TRANSCRIPT OF ACADEMIC RECORD', { font: F.b, size: 15, color: C.teal, gap: 8 });
    const info = [['Student', v.student], ['Class', v.cls], ['Enrolled', v.enrolled], ['Expected graduation', v.grad], ['Date issued', v.date || dateEn()]].filter(r => r[1]);
    info.forEach(([k, val]) => { P.need(16); P.y -= 15; P.page.drawText(k, { x: M, y: P.y, size: 10.5, font: F.r, color: C.grey }); P.page.drawText(String(val), { x: M + 130, y: P.y, size: 10.5, font: F.b, color: C.ink }); });
    P.y -= 16;
    const years = v.years, colW = 64, nameW = W - 2 * M - colW * years.length;
    const row = (cells, font, fill) => {
      P.need(20); P.y -= 19;
      if (fill) P.page.drawRectangle({ x: M, y: P.y - 5, width: W - 2 * M, height: 19, color: fill });
      P.page.drawText(cells[0], { x: M + 6, y: P.y, size: 10.5, font, color: C.ink });
      cells.slice(1).forEach((c, i) => { const tw = font.widthOfTextAtSize(c, 10.5); P.page.drawText(c, { x: M + nameW + i * colW + (colW - tw) / 2, y: P.y, size: 10.5, font, color: C.ink }); });
      P.page.drawRectangle({ x: M, y: P.y - 5, width: W - 2 * M, height: 0.5, color: C.line });
    };
    row(['Subject', ...years.map(y => 'Grade ' + y)], F.b, C.rgb(0.9, 0.95, 0.96));
    v.rows.filter(r => r.s && years.some(y => r.g?.[y])).forEach((r, i) => row([r.s, ...years.map(y => r.g?.[y] ? String(r.g[y]) : '—')], F.r, i % 2 ? C.rgb(0.975, 0.98, 0.985) : null));
    const g = gpa(v.rows, years);
    row(['Average (5-point scale)', ...years.map(y => f2(g.per[y]?.avg))], F.b, C.rgb(0.99, 0.95, 0.86));
    row(['GPA (4.0 scale)', ...years.map(y => f2(g.per[y]?.gpa))], F.b, C.rgb(0.99, 0.95, 0.86));
    P.y -= 14;
    P.text(`Cumulative: ${f2(g.all?.avg)} / 5   ·   GPA ${f2(g.all?.gpa)} / 4.0`, { font: F.b, size: 12, color: C.teal, gap: 6 });
    P.text('Grading scale: 5 = Excellent (A, 4.0); 4 = Good (B, 3.0); 3 = Satisfactory (C, 2.0); 2 = Fail (F, 0.0). Grades are final yearly grades. The school does not weight grades and does not rank students.', { size: 9.5, color: C.grey, gap: 4 });
    if (v.note) P.text(v.note, { size: 10, gap: 4 });
    P.text('School profile: ' + SCHOOL.profile, { size: 9.5, color: C.grey, gap: 10 });
    P.need(120);
    const top = P.y;
    await P.signature(v.useSig ? sig : null, v.name, v.title, M);
    const left = P.y; P.y = top;
    await P.signature(null, SCHOOL.director, 'Director', M + 215);
    P.y = Math.min(left, P.y);
    P.page.drawEllipse({ x: W - M - 34, y: top - 40, xScale: 34, yScale: 34, borderColor: C.line, borderWidth: 0.8, borderDashArray: [3, 3] });
    P.page.drawText('School seal', { x: W - M - 55, y: top - 43, size: 8, font: F.i, color: C.grey });
    return P.save();
  }
  async function reportPdf(v, sig) {
    const P = await newDoc('School report — ' + v.student);
    const { F, C, M, W } = P;
    P.text('SCHOOL REPORT', { font: F.b, size: 15, color: C.teal, gap: 2 });
    P.text(`for ${v.student}${v.cls ? ', class ' + v.cls : ''}  ·  ${v.date || dateEn()}`, { size: 10.5, color: C.grey, gap: 10 });
    const kv = (k, val) => { if (!val) return; const ls = P.lines(String(val), F.r, 10.5, W - 2 * M - 190); P.need(15 * ls.length + 4);
      P.y -= 15; P.page.drawText(k, { x: M, y: P.y, size: 10.5, font: F.b, color: C.ink });
      ls.forEach((l, i) => { if (i) P.y -= 15; P.page.drawText(l, { x: M + 190, y: P.y, size: 10.5, font: F.r, color: C.ink }); }); P.y -= 4; };
    kv('Graduating class size', v.size);
    kv('Curriculum', v.curriculum);
    kv('Grading scale', v.scale);
    kv('Cumulative GPA', v.gpa);
    kv('Class rank', v.rank || 'The school does not rank students');
    kv('Course rigor', v.rigor ? RIGOR_EN[v.rigor] + ' (compared with other students at our school)' : '');
    kv('School profile', SCHOOL.profile);
    P.y -= 8;
    P.text('Ratings compared with other students at our school', { font: F.b, size: 11.5, color: C.teal, gap: 2 });
    RATE_ROWS.forEach(k => kv(RATE_EN[k], RATING_EN[v.rate?.[k]] || '—'));
    if (v.comments) { P.y -= 6; P.text('Comments', { font: F.b, size: 11.5, color: C.teal, gap: 2 }); P.paragraphs(v.comments, { size: 11 }); }
    P.y -= 6;
    await P.signature(v.useSig ? sig : null, v.name, v.title);
    return P.save();
  }

  /* ---------- the writer window ---------- */
  async function openWriter(x, { onPdf, student, cls, teacherName, teacherJob, outline, apps }) {
    const kind = x.kind || 'teacher';
    const [dr, sg] = await Promise.all([
      sb.from('uni_letter_drafts').select('*').eq('letter_id', x.id).maybeSingle(),
      sb.from('letter_signatures').select('*').eq('profile_id', ME.user.id).maybeSingle()
    ]);
    if (dr.error && !/does not exist|not found/i.test(dr.error.message || '')) toast(niceError(dr.error), 'err');
    let SIG = sg.data || null;
    const D = dr.data?.data || {}, body0 = dr.data?.body;
    const myName = teacherName || ME.profile.full_name || '';
    const years = D.years || [9, 10, 11];
    const unis = (apps || []).map(a => a.uni).join(', ') || x.universities || '';
    const d = document.createElement('dialog');
    d.className = 'lt-dlg lt-wide lt-writer';
    const sigBox = `<div class="lt-sig"><span class="lt-sig-img" id="wsImg">${SIG?.image ? `<img src="${esc2(SIG.image)}" alt="">` : `<small>${esc(t('lt_w_nosig'))}</small>`}</span>
      <button type="button" class="btn ghost sm" id="wsEdit">${icon('edit', 14)} ${esc(t(SIG ? 'lt_w_sig_change' : 'lt_w_sig_add'))}</button>
      <label class="lt-check sm"><input type="checkbox" id="wsUse" ${SIG && D.useSig !== false ? 'checked' : ''}> <span>${esc(t('lt_w_sig_use'))}</span></label></div>`;
    const signer = `<div class="lt-w2"><label class="lt-lbl">${esc(t('lt_w_name'))}<input id="wName" value="${esc2(D.name || myName)}"></label>
      <label class="lt-lbl">${esc(t('lt_w_title'))}<input id="wTitle" value="${esc2(D.title || SIG?.title || teacherJob || '')}" placeholder="Mathematics teacher"></label></div>${sigBox}`;
    let form = '';
    if (kind === 'teacher' || kind === 'counselor') {
      form = `<label class="lt-lbl">${esc(t('lt_w_to'))}<input id="wTo" value="${esc2(D.to ?? 'To the Admissions Committee')}"></label>
        <label class="lt-lbl">${esc(t('lt_w_re'))}<input id="wRe" value="${esc2(D.re ?? ('Letter of recommendation for ' + student))}"></label>
        <label class="lt-lbl">${esc(t('lt_w_body'))} <small class="muted" id="wCount"></small><textarea id="wBody" rows="16">${esc2(body0 ?? outline ?? '')}</textarea></label>
        <p class="muted small">${esc(t('lt_w_body_tip'))}</p>
        <label class="lt-lbl">${esc(t('lt_w_closing'))}<input id="wClose" value="${esc2(D.closing || 'Sincerely,')}"></label>${signer}`;
    } else if (kind === 'transcript') {
      const rows = D.rows || SUBJECTS.map(s => ({ s, g: {} }));
      form = `<div class="lt-w2"><label class="lt-lbl">${esc(t('lt_student'))}<input id="wStu" value="${esc2(D.student || student)}"></label>
          <label class="lt-lbl">${esc(t('lt_class'))}<input id="wCls" value="${esc2(D.cls || cls || '')}"></label>
          <label class="lt-lbl">${esc(t('lt_w_enrolled'))}<input id="wEnr" value="${esc2(D.enrolled || '')}" placeholder="September 2022"></label>
          <label class="lt-lbl">${esc(t('lt_w_grad'))}<input id="wGrad" value="${esc2(D.grad || '')}" placeholder="June 2027"></label></div>
        <p class="lt-tip">${icon('star', 15)} ${esc(t('lt_w_grades_tip'))}</p>
        <div class="lt-tr-wrap"><table class="lt-tr" id="wTr"><thead><tr><th>${esc(t('lt_w_subject'))}</th>${years.map(y => `<th>${y}</th>`).join('')}<th></th></tr></thead><tbody></tbody>
          <tfoot><tr><th>${esc(t('lt_w_avg'))}</th>${years.map(y => `<td data-avg="${y}"></td>`).join('')}<td></td></tr>
          <tr><th>GPA 4.0</th>${years.map(y => `<td data-gpa="${y}"></td>`).join('')}<td></td></tr></tfoot></table></div>
        <div class="lt-tr-foot"><button type="button" class="btn ghost sm" id="wAddRow">${icon('plus', 14)} ${esc(t('lt_w_add_subject'))}</button><b id="wGpa"></b></div>
        <label class="lt-lbl">${esc(t('lt_w_note'))}<input id="wNote" value="${esc2(D.note || '')}" maxlength="300"></label>${signer}`;
      d._rows = rows;
    } else {
      form = `<div class="lt-w2"><label class="lt-lbl">${esc(t('lt_w_size'))}<input id="wSize" inputmode="numeric" value="${esc2(D.size || '')}" placeholder="48"></label>
          <label class="lt-lbl">${esc(t('lt_w_gpa'))}<input id="wGpaIn" value="${esc2(D.gpa || '')}" placeholder="3.85 / 4.0"></label>
          <label class="lt-lbl">${esc(t('lt_w_rank'))}<input id="wRank" value="${esc2(D.rank || '')}" placeholder="${esc(t('lt_w_rank_ph'))}"></label>
          <label class="lt-lbl">${esc(t('lt_w_rigor'))}<select id="wRigor"><option value="">—</option>${RIGOR.map(k => `<option value="${k}" ${D.rigor === k ? 'selected' : ''}>${esc(RIGOR_EN[k])}</option>`).join('')}</select></label></div>
        <label class="lt-lbl">${esc(t('lt_w_curriculum'))}<textarea id="wCur" rows="2">${esc2(D.curriculum || 'National curriculum of the Republic of Uzbekistan with advanced Mathematics, Physics, Chemistry, Biology and English (specialized school for exact and natural sciences). Grades 5–11.')}</textarea></label>
        <label class="lt-lbl">${esc(t('lt_w_scale'))}<input id="wScale" value="${esc2(D.scale || '5-point scale: 5 excellent, 4 good, 3 satisfactory, 2 fail. Converted GPA: 5 = 4.0, 4 = 3.0, 3 = 2.0, 2 = 0.0.')}"></label>
        <h3 class="lt-h4">${icon('star', 15)} ${esc(t('lt_w_ratings'))}</h3>
        <div class="lt-rates">${RATE_ROWS.map(k => `<label class="lt-lbl">${esc(t('lt_w_r_' + k))}<select data-rate="${k}"><option value="">—</option>${RATINGS.map(r => `<option value="${r}" ${D.rate?.[k] === r ? 'selected' : ''}>${esc(RATING_EN[r])}</option>`).join('')}</select></label>`).join('')}</div>
        <label class="lt-lbl">${esc(t('lt_w_comments'))}<textarea id="wCom" rows="6">${esc2(body0 || '')}</textarea></label>${signer}`;
    }
    d.innerHTML = `<form novalidate>
      <div class="lt-dlg-h"><h2>${icon('edit', 18)} ${esc(t('lt_w_h_' + kind))}</h2><button type="button" class="iconbtn" data-close aria-label="${esc(t('cancel'))}">${icon('x', 18)}</button></div>
      <p class="muted small">${icon('lock', 13)} ${esc(t('lt_w_private'))}</p>
      ${form}
      <p class="err" hidden></p>
      <div class="lt-dlg-f"><button type="button" class="btn ghost" id="wSave">${icon('check', 15)} ${esc(t('lt_w_save'))}</button>
        <button type="submit" class="btn" id="wMake">${icon('shield', 15)} ${esc(t('lt_w_make'))}</button></div></form>`;
    document.body.appendChild(d);
    d.addEventListener('close', () => d.remove());
    d.addEventListener('click', (e) => { if (e.target.closest('[data-close]')) d.close(); });
    d.showModal();
    const q = (s) => $q(d, s), err = q('.err');

    // transcript table
    const drawRows = () => {
      const tb = q('#wTr tbody'); if (!tb) return;
      tb.innerHTML = d._rows.map((r, i) => `<tr><td><input data-s="${i}" value="${esc2(r.s)}"></td>${years.map(y => `<td><select data-g="${i}" data-y="${y}"><option value=""></option>${[5, 4, 3, 2].map(v => `<option ${+r.g?.[y] === v ? 'selected' : ''}>${v}</option>`).join('')}</select></td>`).join('')}
        <td><button type="button" class="iconbtn sm" data-del="${i}" aria-label="${esc(t('delete'))}">${icon('x', 14)}</button></td></tr>`).join('');
      tb.querySelectorAll('[data-s]').forEach(el => el.oninput = () => { d._rows[+el.dataset.s].s = el.value; });
      tb.querySelectorAll('[data-g]').forEach(el => el.onchange = () => { const r = d._rows[+el.dataset.g]; r.g = r.g || {}; if (el.value) r.g[el.dataset.y] = +el.value; else delete r.g[el.dataset.y]; sums(); });
      tb.querySelectorAll('[data-del]').forEach(el => el.onclick = () => { d._rows.splice(+el.dataset.del, 1); drawRows(); });
      sums();
    };
    const sums = () => {
      const g = gpa(d._rows, years);
      years.forEach(y => { q(`[data-avg="${y}"]`).textContent = f2(g.per[y]?.avg); q(`[data-gpa="${y}"]`).textContent = f2(g.per[y]?.gpa); });
      q('#wGpa').textContent = g.all ? `${t('lt_w_cum')}: ${f2(g.all.avg)} / 5 · GPA ${f2(g.all.gpa)} / 4.0` : '';
    };
    if (kind === 'transcript') { drawRows(); q('#wAddRow').onclick = () => { d._rows.push({ s: '', g: {} }); drawRows(); d.querySelector('#wTr tbody tr:last-child input').focus(); }; }
    if (q('#wBody')) { const cnt = () => { const n = (q('#wBody').value.match(/\S+/g) || []).length; q('#wCount').textContent = `· ${n} ${t('lt_w_words')}${n > 650 ? ' — ' + t('lt_w_long') : ''}`; }; q('#wBody').oninput = cnt; cnt(); }

    // signature
    q('#wsEdit').onclick = async () => {
      const r = await signatureDlg(SIG);
      if (!r) return;
      SIG = r; q('#wsImg').innerHTML = `<img src="${esc2(r.image)}" alt="">`; q('#wsUse').checked = true;
      q('#wsEdit').innerHTML = `${icon('edit', 14)} ${esc(t('lt_w_sig_change'))}`;
    };

    const values = () => {
      const v = { date: dateEn(), name: q('#wName').value.trim(), title: q('#wTitle').value.trim(), useSig: q('#wsUse').checked && !!SIG };
      if (kind === 'teacher' || kind === 'counselor') Object.assign(v, { to: q('#wTo').value.trim(), re: q('#wRe').value.trim(), body: q('#wBody').value, closing: q('#wClose').value.trim() });
      else if (kind === 'transcript') Object.assign(v, { student: q('#wStu').value.trim(), cls: q('#wCls').value.trim(), enrolled: q('#wEnr').value.trim(), grad: q('#wGrad').value.trim(),
        note: q('#wNote').value.trim(), years, rows: d._rows.map(r => ({ s: r.s.trim(), g: r.g || {} })).filter(r => r.s) });
      else Object.assign(v, { student, cls, size: q('#wSize').value.trim(), gpa: q('#wGpaIn').value.trim(), rank: q('#wRank').value.trim(), rigor: q('#wRigor').value,
        curriculum: q('#wCur').value.trim(), scale: q('#wScale').value.trim(), comments: q('#wCom').value,
        rate: Object.fromEntries([...d.querySelectorAll('[data-rate]')].map(s => [s.dataset.rate, s.value]).filter(([, r]) => r)) });
      return v;
    };
    const save = async () => {
      const v = values(), body = v.body ?? v.comments ?? null;
      const data = { ...v }; delete data.body; delete data.comments; delete data.date;
      const { error } = await sb.from('uni_letter_drafts').upsert({ letter_id: x.id, body, data }, { onConflict: 'letter_id' });
      if (error) throw error;
      return v;
    };
    const showErr = (m) => { err.textContent = m; err.hidden = !m; };
    q('#wSave').onclick = async (e) => { const b = e.currentTarget; b.disabled = true; try { await save(); toast(t('lt_w_saved')); } catch (er) { showErr(niceError(er)); } b.disabled = false; };
    q('form').onsubmit = async (e) => {
      e.preventDefault(); showErr('');
      const b = q('#wMake'), v = values();
      if ((kind === 'teacher' || kind === 'counselor') && (v.body.match(/\S+/g) || []).length < 40) return showErr(t('lt_w_short'));
      if (kind === 'transcript' && !gpa(v.rows, years).all) return showErr(t('lt_w_nogrades'));
      if (!v.name) return showErr(t('lt_w_noname'));
      b.disabled = true; b.innerHTML = `<span class="lt-spin"></span> ${esc(t('lt_stamping'))}`;
      try {
        await save().catch(() => {});   // the PDF is still made if the draft cannot be saved
        const bytes = await (kind === 'transcript' ? transcriptPdf(v, SIG) : kind === 'school_report' ? reportPdf(v, SIG) : letterPdf(v, SIG));
        d.close();
        onPdf(new File([bytes], `letter-${x.id}.pdf`, { type: 'application/pdf' }));
      } catch (er) { console.warn(er); showErr(t('lt_w_pdf_err')); b.disabled = false; b.innerHTML = `${icon('shield', 15)} ${esc(t('lt_w_make'))}`; }
    };
  }

  // draw with a finger/mouse or upload a picture; saved as a small PNG for this person only
  function signatureDlg(old) {
    return new Promise((resolve) => {
      const d = document.createElement('dialog'); d.className = 'lt-dlg';
      d.innerHTML = `<form novalidate><div class="lt-dlg-h"><h2>${icon('edit', 18)} ${esc(t('lt_w_sig_h'))}</h2><button type="button" class="iconbtn" data-x aria-label="${esc(t('cancel'))}">${icon('x', 18)}</button></div>
        <p class="muted small">${esc(t('lt_w_sig_tip'))}</p>
        <canvas class="lt-pad" width="600" height="200"></canvas>
        <div class="lt-btns lt-btns-sm"><button type="button" class="btn ghost sm" id="sgClear">${icon('trash', 14)} ${esc(t('lt_w_sig_clear'))}</button>
          <label class="btn ghost sm">${icon('upload', 14)} ${esc(t('lt_w_sig_upload'))}<input type="file" accept="image/png,image/jpeg" hidden id="sgFile"></label></div>
        <label class="lt-lbl">${esc(t('lt_w_title'))}<input id="sgTitle" value="${esc2(old?.title || '')}" placeholder="Mathematics teacher"></label>
        <p class="err" hidden></p>
        <div class="lt-dlg-f"><span></span><button type="submit" class="btn">${icon('check', 15)} ${esc(t('save'))}</button></div></form>`;
      document.body.appendChild(d); d.showModal();
      const cv = d.querySelector('canvas'), cx = cv.getContext('2d');
      let drawn = false, down = false, last = null;
      cx.lineWidth = 3.2; cx.lineCap = 'round'; cx.lineJoin = 'round'; cx.strokeStyle = '#13233a';
      const pos = (e) => { const r = cv.getBoundingClientRect(); return [(e.clientX - r.left) * cv.width / r.width, (e.clientY - r.top) * cv.height / r.height]; };
      cv.addEventListener('pointerdown', (e) => { down = true; last = pos(e); cv.setPointerCapture(e.pointerId); });
      cv.addEventListener('pointermove', (e) => { if (!down) return; const p = pos(e); cx.beginPath(); cx.moveTo(...last); cx.lineTo(...p); cx.stroke(); last = p; drawn = true; });
      cv.addEventListener('pointerup', () => { down = false; });
      const load = (src) => { const im = new Image(); im.onload = () => { cx.clearRect(0, 0, cv.width, cv.height); const s = Math.min(cv.width / im.width, cv.height / im.height); cx.drawImage(im, (cv.width - im.width * s) / 2, (cv.height - im.height * s) / 2, im.width * s, im.height * s); drawn = true; }; im.src = src; };
      if (old?.image) load(old.image);
      d.querySelector('#sgClear').onclick = () => { cx.clearRect(0, 0, cv.width, cv.height); drawn = false; };
      d.querySelector('#sgFile').onchange = (e) => { const f = e.target.files[0]; if (!f) return; const r = new FileReader(); r.onload = () => load(r.result); r.readAsDataURL(f); };
      const end = (v) => { d.close(); d.remove(); resolve(v); };
      d.querySelector('[data-x]').onclick = () => end(null);
      d.addEventListener('cancel', (e) => { e.preventDefault(); end(null); });
      d.querySelector('form').onsubmit = async (e) => {
        e.preventDefault();
        const er = d.querySelector('.err');
        if (!drawn) { er.textContent = t('lt_w_sig_empty'); er.hidden = false; return; }
        const image = cv.toDataURL('image/png'), title = d.querySelector('#sgTitle').value.trim() || null;
        const { error } = await sb.from('letter_signatures').upsert({ profile_id: ME.user.id, image, title }, { onConflict: 'profile_id' });
        if (error) { er.textContent = niceError(error); er.hidden = false; return; }
        end({ image, title });
      };
    });
  }

  return { openWriter, KINDS, SCHOOL, gpa, letterPdf, transcriptPdf, reportPdf };
})();
