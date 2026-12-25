// Letter desk, part 3 (no new SQL: uses sql/45 + sql/51). Loaded after letters.js and letters-docs.js.
//   LB.fromExcel()  counsellor: a class's yearly grades from one Excel file → a transcript (draft + optional PDF with QR) for each student
//   LB.bundle(sid)  counsellor: all issued documents of one student joined into one PDF, with a contents page
//   LB.ics(list)    teacher: letter deadlines as a calendar file (.ics) for the phone
// Labels lt_b_* / lt_x_* / lt_ics_* in letters-i18n.js, styles lt-b* / lt-x* in letters.css.
const LB = (() => {
  const XLSXJS = 'https://cdn.jsdelivr.net/npm/xlsx@0.18.5/dist/xlsx.full.min.js';
  const YEARS = [9, 10, 11];
  const ORDER = { transcript: 0, school_report: 1, counselor: 2, teacher: 3 };
  const KIND_L = {
    en: { teacher: 'Teacher recommendation', counselor: 'Counsellor recommendation', transcript: 'Official transcript', school_report: 'School report' },
    uz: { teacher: 'O‘qituvchi tavsiyanomasi', counselor: 'Maslahatchi tavsiyanomasi', transcript: 'Rasmiy ma’lumotnoma (baholar)', school_report: 'Maktab hisoboti' },
    ru: { teacher: 'Рекомендация учителя', counselor: 'Рекомендация консультанта', transcript: 'Официальная выписка (оценки)', school_report: 'Отчёт школы' }
  };
  const COVER = {
    en: { h: 'APPLICATION DOCUMENTS', student: 'Student', cls: 'Class', date: 'Date', n: 'No.', doc: 'Document', no: 'Number', code: 'Check code', pages: 'Pages',
      note: 'Each document keeps its own QR code. Scan it, or open kegeyliqm.uz/verify/letter and type the check code, to confirm that it is genuine.' },
    uz: { h: 'HUJJATLAR TO‘PLAMI', student: 'O‘quvchi', cls: 'Sinf', date: 'Sana', n: '№', doc: 'Hujjat', no: 'Raqam', code: 'Tekshiruv kodi', pages: 'Sahifalar',
      note: 'Har bir hujjatning o‘z QR kodi bor. Uni skanerlang yoki kegeyliqm.uz/verify/letter sahifasida kodni kiriting — hujjat haqiqiyligi tasdiqlanadi.' },
    ru: { h: 'ПАКЕТ ДОКУМЕНТОВ', student: 'Ученик', cls: 'Класс', date: 'Дата', n: '№', doc: 'Документ', no: 'Номер', code: 'Код проверки', pages: 'Страницы',
      note: 'У каждого документа свой QR-код. Отсканируйте его или введите код на kegeyliqm.uz/verify/letter, чтобы подтвердить подлинность.' }
  };
  const fmtC = (c) => String(c || '').replace(/(.{4})(?=.)/g, '$1-');
  const busyBtn = (b, on, label) => { b.disabled = on; if (on) b.innerHTML = `<span class="lt-spin"></span> ${esc(label)}`; };

  /* ---------------- Excel → transcripts ---------------- */
  async function loadXlsx() {
    if (!window.XLSX) await new Promise((ok, no) => { const s = document.createElement('script'); s.src = XLSXJS; s.onload = ok; s.onerror = no; document.head.appendChild(s); });
  }
  // header "Mathematics 10" → { s: 'Mathematics', y: 10 }
  const colOf = (h) => { const m = String(h || '').trim().match(/^(.*?)[\s\-_,]*(9|10|11)(?:\s*-?\s*(?:sinf|klass|class|grade|класс))?$/i); return m && m[1].trim() ? { s: m[1].trim(), y: +m[2] } : null; };
  function parseSheet(rows) {
    const head = rows[0] || [], cols = head.map(colOf);
    return rows.slice(1).filter(r => String(r[0] || '').trim()).map(r => {
      const subj = {};
      cols.forEach((c, i) => { if (!c) return; const v = parseInt(String(r[i] ?? '').replace(',', '.'), 10); if (v >= 2 && v <= 5) { (subj[c.s] = subj[c.s] || {})[c.y] = v; } });
      const order = [...new Set(cols.filter(Boolean).map(c => c.s))];
      return { name: String(r[0]).trim(), rows: order.filter(s => subj[s]).map(s => ({ s, g: subj[s] })) };
    });
  }
  function fromExcel() {
    const classes = Object.values(LCLS).filter(c => c.grade >= 9 && Object.values(STUDENTS).some(s => s.current_class_id === c.id && s.status === 'studying'))
      .sort((a, b) => b.grade - a.grade || a.name.localeCompare(b.name));
    const me = TEACH[ME.user.id] || {};
    const gradY = (new Date().getMonth() >= 8 ? new Date().getFullYear() + 1 : new Date().getFullYear());
    const d = dlg(`<form novalidate class="lt-bx">
      <div class="lt-dlg-h"><h2>${icon('upload', 18)} ${esc(t('lt_b_h'))}</h2><button type="button" class="iconbtn" data-close aria-label="${esc(t('cancel'))}">${icon('x', 18)}</button></div>
      <ol class="lt-bsteps"><li><b>1</b><span>${esc(t('lt_b_s1'))}</span></li><li><b>2</b><span>${esc(t('lt_b_s2'))}</span></li><li><b>3</b><span>${esc(t('lt_b_s3'))}</span></li></ol>
      <div class="lt-w2">
        <label class="lt-lbl">${esc(t('lt_class'))}<select id="bCls">${classes.map(c => `<option value="${c.id}">${esc(c.name)}</option>`).join('')}</select></label>
        <label class="lt-lbl">${esc(t('lt_l_lang'))}<select id="bLang"><option value="en">English</option><option value="uz">O‘zbekcha</option><option value="ru">Русский</option></select></label>
      </div>
      <div class="lt-btns lt-btns-sm"><button type="button" class="btn ghost sm" id="bTpl">${icon('download', 14)} ${esc(t('lt_b_tpl'))}</button>
        ${typeof FEATURES !== 'undefined' && FEATURES.journal ? `<button type="button" class="btn ghost sm" id="bTplJ">${icon('book', 14)} ${esc(t('lt_b_tplj'))}</button>` : ''}</div>
      ${typeof FEATURES !== 'undefined' && FEATURES.journal ? `<p class="muted small lt-b-jnote" id="bJNote">${esc(t('lt_b_jnote'))}</p>` : ''}
      <label class="lt-drop" id="bDrop">${icon('upload', 26)}<b>${esc(t('lt_b_drop'))}</b><small>${esc(t('lt_b_drop_tip'))}</small><input type="file" accept=".xlsx,.xls,.csv" hidden id="bFile"></label>
      <div id="bPrev"></div>
      <div id="bOpts" hidden>
        <div class="lt-w2">
          <label class="lt-lbl">${esc(t('lt_w_enrolled'))}<input id="bEnr" placeholder="September 2022"></label>
          <label class="lt-lbl">${esc(t('lt_w_grad'))}<input id="bGrad" value="June ${gradY}"></label>
          <label class="lt-lbl">${esc(t('lt_w_name'))}<input id="bName" value="${esc(me.full_name || ME.profile.full_name || '')}"></label>
          <label class="lt-lbl">${esc(t('lt_w_title'))}<input id="bTitle" value="${esc(me.job_title || 'College counsellor')}"></label>
        </div>
        <label class="lt-check"><input type="checkbox" id="bPdf" checked> <span>${esc(t('lt_b_pdf'))}</span></label>
      </div>
      <div id="bLog"></div>
      <p class="err" hidden></p>
      <div class="lt-dlg-f"><span></span><button type="submit" class="btn" id="bGo" disabled>${icon('check', 15)} ${esc(t('lt_b_go', { n: 0 }))}</button></div></form>`, 'lt-wide');
    const q = (s) => d.querySelector(s), err = q('.err');
    let PLAN = [];
    const cls = () => LCLS[q('#bCls').value];
    // a 9th or 10th grade class graduates later; a date typed by hand stays
    let gradAuto = q('#bGrad').value;
    const setGrad = () => { if (q('#bGrad').value !== gradAuto) return; gradAuto = q('#bGrad').value = `June ${gradY + Math.max(11 - (cls()?.grade || 11), 0)}`; };
    q('#bCls').onchange = setGrad; setGrad();
    const kids = () => Object.values(STUDENTS).filter(s => s.current_class_id === +q('#bCls').value && s.status === 'studying').sort((a, b) => a.full_name.localeCompare(b.full_name));
    q('#bTpl').onclick = () => {
      const subj = LD.SUBJ[q('#bLang').value];
      const head = [t('lt_student'), ...subj.flatMap(s => YEARS.map(y => `${s} ${y}`))];
      downloadXlsx(`transcripts-${cls()?.name || 'class'}.xlsx`, [{ name: cls()?.name || 'Class', rows: [head, ...kids().map(s => [nameCase(s.full_name)])], widths: [32, ...head.slice(1).map(() => 9)] }]);
    };
    // the same template, with this school year's column filled from the PIIMA journal copy (journal.html, sql/86)
    if (q('#bTplJ')) q('#bTplJ').onclick = async () => {
      const b = q('#bTplJ'), was = b.innerHTML; busyBtn(b, true, t('lt_saving'));
      try {
        const c = cls(), lang = q('#bLang').value, subj = LD.SUBJ[lang];
        const g = await journalYear(c);
        const y = c.grade, list = kids();
        const head = [t('lt_student'), ...subj.flatMap(s => YEARS.map(yy => `${s} ${yy}`))];
        let filled = 0;
        const rows = list.map(st => {
          const mine = g[st.id] || {};
          if (Object.keys(mine).length) filled++;
          return [nameCase(st.full_name), ...subj.flatMap((_, i) => YEARS.map(yy => (yy === y && mine[i] ? mine[i] : '')))];
        });
        downloadXlsx(`transcripts-${c.name}-journal.xlsx`, [{ name: c.name, rows: [head, ...rows], widths: [32, ...head.slice(1).map(() => 9)] }]);
        toast(t('lt_b_tplj_ok', { n: filled, m: list.length, y }), filled ? 'ok' : 'err');
      } catch (e) { console.warn(e); toast(errText(e), 'err'); }
      b.disabled = false; b.innerHTML = was;
    };
    const read = async (f) => {
      err.hidden = true;
      try {
        await loadXlsx();
        // CSV: read as UTF-8 text (as bytes SheetJS would take it for Latin-1 and break ú, ǵ, ń)
        const wb = /\.csv$/i.test(f.name) ? XLSX.read((await f.text()).replace(/^\uFEFF/, ''), { type: 'string' }) : XLSX.read(await f.arrayBuffer(), { type: 'array' });
        const rows = XLSX.utils.sheet_to_json(wb.Sheets[wb.SheetNames[0]], { header: 1, defval: '', raw: false });
        const all = Object.values(STUDENTS).filter(s => s.status === 'studying'), mine = kids();
        PLAN = parseSheet(rows).map(r => {
          const k = normName(r.name);
          const st = mine.find(s => normName(s.full_name) === k) || all.find(s => normName(s.full_name) === k);
          const g = LD.gpa(r.rows, YEARS);
          return { ...r, st, g };
        });
        drawPlan();
      } catch (e) { console.warn(e); err.textContent = t('lt_b_bad'); err.hidden = false; }
    };
    const drawPlan = () => {
      const ok = PLAN.filter(p => p.st && p.g.all);
      q('#bPrev').innerHTML = PLAN.length ? `<div class="lt-table-wrap card"><table class="lt-table"><thead><tr><th>${esc(t('lt_student'))}</th><th>${esc(t('lt_class'))}</th><th>${esc(t('lt_b_grades'))}</th><th>GPA</th><th></th></tr></thead><tbody>
        ${PLAN.map(p => `<tr class="${p.st && p.g.all ? '' : 'lt-b-skip'}"><td><b>${esc(p.st ? nameCase(p.st.full_name) : p.name)}</b></td><td>${esc(p.st ? sClass(p.st.id) : '')}</td>
          <td>${p.g.all?.n || 0}</td><td>${esc(LD.f2(p.g.all?.gpa))}</td><td>${!p.st ? `<span class="lt-pill lt-p-declined">${esc(t('lt_b_nomatch'))}</span>` : !p.g.all ? `<span class="lt-pill lt-p-requested">${esc(t('lt_b_nogr'))}</span>` : icon('check', 16)}</td></tr>`).join('')}
        </tbody></table></div>` : `<p class="muted">${esc(t('lt_b_empty'))}</p>`;
      q('#bOpts').hidden = !ok.length;
      q('#bGo').disabled = !ok.length; q('#bGo').innerHTML = `${icon('check', 15)} ${esc(t('lt_b_go', { n: ok.length }))}`;
    };
    q('#bFile').onchange = (e) => { const f = e.target.files[0]; e.target.value = ''; if (f) read(f); };
    const drop = q('#bDrop');
    drop.addEventListener('dragover', (e) => { e.preventDefault(); drop.classList.add('over'); });
    drop.addEventListener('dragleave', () => drop.classList.remove('over'));
    drop.addEventListener('drop', (e) => { e.preventDefault(); drop.classList.remove('over'); const f = e.dataTransfer.files[0]; if (f) read(f); });
    q('form').onsubmit = async (e) => {
      e.preventDefault();
      const go = q('#bGo'), ok = PLAN.filter(p => p.st && p.g.all), makePdf = q('#bPdf').checked, lang = q('#bLang').value;
      if (!ok.length) return;
      busyBtn(go, true, t('lt_saving'));
      const sig = makePdf ? (await sb.from('letter_signatures').select('*').eq('profile_id', ME.user.id).maybeSingle()).data : null;
      const log = q('#bLog'); log.innerHTML = `<div class="lt-bar"><i id="bBar"></i></div><ul class="lt-blog"></ul>`;
      const ul = log.querySelector('ul'); let done = 0, fails = 0;
      for (const p of ok) {
        const li = document.createElement('li'); li.innerHTML = `<span class="lt-spin"></span> ${esc(nameCase(p.st.full_name))}`; ul.appendChild(li);
        try {
          await oneTranscript(p, { lang, sig, makePdf, enrolled: q('#bEnr').value.trim(), grad: q('#bGrad').value.trim(), name: q('#bName').value.trim(), title: q('#bTitle').value.trim() });
          li.innerHTML = `${icon('check', 14)} ${esc(nameCase(p.st.full_name))} <small>GPA ${esc(LD.f2(p.g.all.gpa))}</small>`; li.className = 'ok';
        } catch (er) { console.warn(er); fails++; li.innerHTML = `${icon('x', 14)} ${esc(nameCase(p.st.full_name))} <small>${esc(errText(er))}</small>`; li.className = 'bad'; }
        done++; q('#bBar').style.width = Math.round(100 * done / ok.length) + '%';
      }
      go.disabled = false; go.innerHTML = `${icon('check', 15)} ${esc(t('lt_b_done'))}`; go.onclick = () => d.close();
      toast(t(fails ? 'lt_b_some' : 'lt_b_ok', { n: done - fails }), fails ? 'err' : 'ok');
      await reload();
    };
  }
  // This school year's grades from the journal copy: { student id: { subject index in LD.SUBJ: 2..5 } }.
  // Average of all grades of the year on the 10-point scale (grade × 10 / lesson max), then the portal's bands:
  // ≥ 8.5 → 5, ≥ 7 → 4, ≥ 5 → 3, otherwise 2. PIIMA subjects → transcript subjects through JSUBJ (index in LD.SUBJ).
  const JSUBJ = [['matematika', 'algebra', 'geometriya'], ['fizika'], ['kimyo', 'ximiya'], ['biologiya'], ['ingliz tili'],
    ['ona tili', 'adabiyot', 'qoraqalpoq tili', 'qoraqalpoq tili va adabiyoti'], ['ozbek tili davlat tili', 'ozbek tili'], ['rus tili'],
    ['jahon tarixi', 'ozbekiston tarixi', 'qoraqalpogiston tarixi', 'tarix'], ['geografiya'], ['informatika'], ['jismoniy tarbiya']];
  const jnorm = (x) => String(x || '').toLowerCase().replace(/[ʻʼ'‘’`]/g, '').replace(/[^a-z0-9 ]+/g, ' ').replace(/\s+/g, ' ').trim();
  const jidx = (subject) => JSUBJ.findIndex(list => list.includes(jnorm(subject)));
  const to5 = (x) => x >= 8.5 ? 5 : x >= 7 ? 4 : x >= 5 ? 3 : 2;
  async function journalYear(c) {
    const [ps, js] = await Promise.all([sb.from('pj_students').select('piima_id, student_id').eq('class_id', c.id),
                                        sb.from('pj_journals').select('id, subject, assessed').eq('class_id', c.id)]);
    if (ps.error) throw ps.error; if (js.error) throw js.error;
    const who = {}; (ps.data || []).forEach(p => { if (p.student_id) who[p.piima_id] = p.student_id; });
    const jsub = {}; (js.data || []).forEach(j => { const i = jidx(j.subject); if (j.assessed !== false && i >= 0) jsub[j.id] = i; });
    const jids = Object.keys(jsub).map(Number);
    if (!jids.length) return {};
    const ls = await fetchAll(() => sb.from('pj_lessons').select('id, journal_id, max_score').in('journal_id', jids));
    if (ls.error) throw ls.error;
    const les = {}; (ls.data || []).forEach(l => { les[l.id] = l; });
    const ids = Object.keys(les).map(Number), sum = {};
    for (let i = 0; i < ids.length; i += 150) {
      const m = await fetchAll(() => sb.from('pj_marks').select('lesson_id, piima_student_id, grade, absent').in('lesson_id', ids.slice(i, i + 150)));
      if (m.error) throw m.error;
      (m.data || []).forEach(x => {
        const sid = who[x.piima_student_id], l = les[x.lesson_id], v = parseFloat(String(x.grade ?? '').replace(',', '.'));
        if (!sid || !l || x.absent || !Number.isFinite(v)) return;
        const k = sid + '|' + jsub[l.journal_id], o = (sum[k] ||= { s: 0, n: 0 });
        o.s += v * 10 / (l.max_score || 10); o.n++;
      });
    }
    const out = {};
    Object.entries(sum).forEach(([k, o]) => { const [sid, i] = k.split('|'); if (o.n >= 3) (out[sid] ||= {})[i] = to5(o.s / o.n); });
    return out;
  }

  // one student: find or open their transcript request, save the grades as its draft, then (optional) PDF + QR
  async function oneTranscript(p, o) {
    let x = LETTERS.filter(l => l.student_id === p.st.id && (l.kind || 'teacher') === 'transcript' && l.status !== 'declined' && !l.revoked_at)
      .sort((a, b) => b.id - a.id)[0];
    if (!x) {
      const { data, error } = await sb.from('uni_letters').insert({ student_id: p.st.id, teacher_id: ME.user.id, kind: 'transcript' }).select('*').single();
      if (error) throw error;
      x = data; LETTERS.unshift(x);
    }
    if (x.status === 'requested') { const { error } = await sb.from('uni_letters').update({ status: 'accepted' }).eq('id', x.id); if (error) throw error; }
    const v = { lang: o.lang, student: nameCase(p.st.full_name), cls: sClass(p.st.id), enrolled: o.enrolled, grad: o.grad, note: '', years: YEARS, rows: p.rows,
      name: o.name, title: o.title, useSig: !!o.sig };
    const { error } = await sb.from('uni_letter_drafts').upsert({ letter_id: x.id, body: null, data: v }, { onConflict: 'letter_id' });
    if (error) throw error;
    if (!o.makePdf) return;
    const bytes = await LD.transcriptPdf(v, o.sig);
    const info = await rpc('letter_issue', { p_id: x.id });
    const out = await stampLetter(bytes.buffer || bytes, { ...info, kind: 'transcript' }, 'br');
    const f = new File([out.bytes], `${info.no}.pdf`, { type: 'application/pdf' });
    const up = await r2Upload(f, { purpose: 'uni-letter', name: f.name });
    const old = await rpc('letter_attach', { p_id: x.id, p_file: 'r2:' + up.id, p_sha: out.sha, p_pages: out.pages });
    if (old && isR2(old)) filesApi({ action: 'delete', id: old.slice(3) }).catch(() => {});
  }

  /* ---------------- one PDF with all documents of a student ---------------- */
  const issued = (sid) => LETTERS.filter(l => l.student_id === sid && l.letter_file && l.verify_code && !l.revoked_at)
    .sort((a, b) => (ORDER[a.kind || 'teacher'] - ORDER[b.kind || 'teacher']) || a.id - b.id);
  function bundle(sid) {
    const docs = issued(sid);
    const d = dlg(`<form novalidate>
      <div class="lt-dlg-h"><h2>${icon('file', 18)} ${esc(t('lt_x_h'))}</h2><button type="button" class="iconbtn" data-close aria-label="${esc(t('cancel'))}">${icon('x', 18)}</button></div>
      <p class="muted">${esc(sName(sid))}${sClass(sid) ? ' · ' + esc(sClass(sid)) : ''} — ${esc(t('lt_x_tip'))}</p>
      ${docs.length ? `<ul class="lt-xlist">${docs.map(l => `<li><label class="lt-check"><input type="checkbox" data-x="${l.id}" checked> <span>${kindTag(l, true)} <b>${esc(tName(l.teacher_id))}</b>
          <small>${esc(l.letter_no)} · ${esc(l.file_pages || 1)} ${esc(t('lt_pages').toLowerCase())}</small></span></label></li>`).join('')}</ul>
        <div class="lt-w2"><label class="lt-lbl">${esc(t('lt_l_lang'))}<select id="xLang"><option value="en">English</option><option value="uz">O‘zbekcha</option><option value="ru">Русский</option></select></label></div>
        <label class="lt-check"><input type="checkbox" id="xCover" checked> <span>${esc(t('lt_x_cover'))}</span></label>`
      : emptyState('file', t('lt_x_none'))}
      <div id="xLog"></div><p class="err" hidden></p>
      <div class="lt-dlg-f"><span></span><button type="submit" class="btn" id="xGo" ${docs.length ? '' : 'disabled'}>${icon('download', 15)} ${esc(t('lt_x_go'))}</button></div></form>`);
    const q = (s) => d.querySelector(s);
    q('form').onsubmit = async (e) => {
      e.preventDefault();
      const pick = docs.filter(l => q(`[data-x="${l.id}"]`)?.checked);
      if (!pick.length) return;
      const go = q('#xGo'); busyBtn(go, true, t('lt_x_making'));
      const lang = q('#xLang').value, cover = q('#xCover').checked, fails = [];
      try {
        const L = await LD.tools();
        const parts = [];
        for (const l of pick) {
          try {
            const url = await signedUrl(l.letter_file);
            const r = await fetch(url); if (!r.ok) throw new Error('HTTP ' + r.status);
            parts.push({ l, doc: await L.PDFDocument.load(await r.arrayBuffer(), { updateMetadata: false }) });
          } catch (er) { console.warn(er); fails.push(l); }
        }
        if (!parts.length) throw new Error('none');
        const C = COVER[lang], K = KIND_L[lang];
        let out;
        if (cover) {
          const P = await LD.newDoc(C.h + ' — ' + sName(sid), lang), { F, M, W } = P;
          P.text(C.h, { font: F.b, size: 16, color: P.C.teal, gap: 8 });
          [[C.student, sName(sid)], [C.cls, sClass(sid)], [C.date, LD.dateL(lang)]].filter(r => r[1]).forEach(([k, v]) => {
            P.y -= 16; P.page.drawText(k, { x: M, y: P.y, size: 11, font: F.r, color: P.C.grey }); P.page.drawText(String(v), { x: M + 120, y: P.y, size: 11, font: F.b, color: P.C.ink }); });
          P.y -= 22;
          const colX = [M, M + 24, M + 222, M + 322, M + 424, W - M];
          // shorten a cell that would run into the next column
          const fit = (txt, font, w) => { let v = String(txt); if (font.widthOfTextAtSize(v, 9.5) <= w) return v; while (v.length > 3 && font.widthOfTextAtSize(v + '…', 9.5) > w) v = v.slice(0, -1); return v + '…'; };
          const row = (cells, font, fill) => { P.need(20); P.y -= 19; if (fill) P.page.drawRectangle({ x: M, y: P.y - 5, width: W - 2 * M, height: 19, color: fill });
            cells.forEach((c, i) => P.page.drawText(fit(c, font, colX[i + 1] - colX[i] - 8), { x: colX[i] + 4, y: P.y, size: 9.5, font, color: P.C.ink })); };
          row([C.n, C.doc, C.no, C.code, C.pages], F.b, P.C.rgb(0.9, 0.95, 0.96));
          let pg = 2;
          parts.forEach(({ l, doc }, i) => { const n = doc.getPageCount();
            row([i + 1, K[l.kind || 'teacher'] + (l.kind === 'teacher' || !l.kind ? ' — ' + tName(l.teacher_id) : ''), l.letter_no, fmtC(l.verify_code), n > 1 ? `${pg}–${pg + n - 1}` : String(pg)], F.r, i % 2 ? P.C.rgb(0.975, 0.98, 0.985) : null);
            pg += n; });
          P.y -= 16;
          P.text(C.note, { size: 10, color: P.C.grey });
          out = P.doc;
        } else out = await L.PDFDocument.create();
        for (const { doc } of parts) { const pages = await out.copyPages(doc, doc.getPageIndices()); pages.forEach(p => out.addPage(p)); }
        const bytes = await out.save();
        const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([bytes], { type: 'application/pdf' }));
        a.download = `${sName(sid).replace(/[^\p{L}\p{N} _.-]+/gu, '')} - documents.pdf`; document.body.appendChild(a); a.click(); a.remove();
        setTimeout(() => URL.revokeObjectURL(a.href), 30000);
        toast(t('lt_x_ok', { n: parts.length }));
      } catch (er) { console.warn(er); if (!fails.length) toast(t('lt_w_pdf_err'), 'err'); }
      go.disabled = false; go.innerHTML = `${icon('download', 15)} ${esc(t('lt_x_go'))}`;
      // documents that could not be loaded: offer each one alone
      q('#xLog').innerHTML = fails.length ? `<div class="lt-tip">${icon('alert', 15)} <span>${esc(t('lt_x_fail'))}<br>${fails.map(l => `<button type="button" class="btn ghost sm" data-dl="${l.id}">${icon('download', 13)} ${esc(l.letter_no)}</button>`).join(' ')}</span></div>` : '';
      q('#xLog').querySelectorAll('[data-dl]').forEach(b => b.onclick = async () => { const l = LETTERS.find(z => z.id === +b.dataset.dl); const u = await signedUrl(l.letter_file, `${l.letter_no}.pdf`); if (u) window.open(u, '_blank', 'noopener'); });
    };
  }

  /* ---------------- calendar file ---------------- */
  function ics(list) {
    const pad = (n) => String(n).padStart(2, '0');
    const day = (iso) => iso.replace(/-/g, '');
    const next = (iso) => { const d = new Date(iso + 'T00:00:00'); d.setDate(d.getDate() + 1); return d.getFullYear() + pad(d.getMonth() + 1) + pad(d.getDate()); };
    const txt = (s) => String(s || '').replace(/\\/g, '\\\\').replace(/[,;]/g, (c) => '\\' + c).replace(/\n/g, '\\n');
    const now = new Date(), stamp = `${now.getUTCFullYear()}${pad(now.getUTCMonth() + 1)}${pad(now.getUTCDate())}T${pad(now.getUTCHours())}${pad(now.getUTCMinutes())}00Z`;
    const base = location.href.replace(/[#?].*$/, '');
    const ev = list.filter(x => x.due_date).map(x => ['BEGIN:VEVENT', `UID:kqm-letter-${x.id}@kegeyliqm.uz`, `DTSTAMP:${stamp}`,
      `DTSTART;VALUE=DATE:${day(x.due_date)}`, `DTEND;VALUE=DATE:${next(x.due_date)}`,
      `SUMMARY:${txt('✉ ' + t('lt_kind_' + (x.kind || 'teacher')) + ': ' + sName(x.student_id))}`,
      `DESCRIPTION:${txt([x.universities, base + '#l' + x.id].filter(Boolean).join('\n'))}`, `URL:${base}#l${x.id}`,
      'BEGIN:VALARM', 'ACTION:DISPLAY', 'TRIGGER:-P3D', `DESCRIPTION:${txt(t('lt_ics_alarm'))}`, 'END:VALARM',
      'BEGIN:VALARM', 'ACTION:DISPLAY', 'TRIGGER:-PT15H', `DESCRIPTION:${txt(t('lt_ics_alarm'))}`, 'END:VALARM', 'END:VEVENT'].join('\r\n'));
    const body = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//Kegeyli QM//Letter desk//EN', 'CALSCALE:GREGORIAN', 'METHOD:PUBLISH',
      `X-WR-CALNAME:${txt(t('lt_title'))}`, ...ev, 'END:VCALENDAR'].join('\r\n');
    const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([body], { type: 'text/calendar;charset=utf-8' }));
    a.download = 'letter-deadlines.ics'; document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 30000);
    toast(t('lt_ics_ok', { n: ev.length }));
  }

  return { fromExcel, bundle, ics, issued, _jidx: jidx, _to5: to5 };
})();
