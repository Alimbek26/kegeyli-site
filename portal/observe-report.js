// Lesson observations, part 2: the monthly report for the director (maǵlıwmatnama), on the school letterhead.
// One set of numbers (build) feeds three outputs: the preview on the page, a Word file (docx-write.js) and a PDF
// (pdf-lib + fontkit + Liberation Serif, the same fonts as the letter desk). Times New Roman look, A4.
const OR = (() => {
  const PDFLIB = 'https://cdn.jsdelivr.net/npm/pdf-lib@1.17.1/+esm';
  const FONTKIT = 'https://cdn.jsdelivr.net/npm/@pdf-lib/fontkit@1.1.1/+esm';
  const FONTS = ['/files/fonts/liberation-serif/LiberationSerif-Regular.ttf', '/files/fonts/liberation-serif/LiberationSerif-Bold.ttf', '/files/fonts/liberation-serif/LiberationSerif-Italic.ttf'];
  const CONTACTS = 'ixm013@piima.uz  ·  www.kegeyliqm.uz  ·  +998 90 654 33 98';
  const S = { month: localDay().slice(0, 7), obs: '', from: '', to: '' };
  const store = (k, v) => { try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v); } catch {} return null; };

  function period() {
    if (S.from && S.to) return [S.from, S.to];
    const days = OP.monthDays(S.month); return [days[0], days[days.length - 1]];
  }
  function build() {
    const [a, b] = period();
    const O = OBS.filter(o => !o._queued && o.observed_on >= a && o.observed_on <= b && (!S.obs || o.observer_id === S.obs));
    const teachers = TEACHERS.filter(x => x.kind !== 'leader');
    const seen = [...new Set(O.map(o => o.teacher_slug))].sort((x, y) => tName(x).localeCompare(tName(y)));
    const per = seen.map(slug => { const L2 = O.filter(o => o.teacher_slug === slug);
      return { slug, name: tName(slug), subj: tch(slug)?.subject || L2[0]?.subject || '', n: L2.length, avg: mean(L2.map(avg).filter(isNum)),
        dom: RUBRIC.map(([, ids]) => mean(L2.map(o => domAvg(o, ids)).filter(isNum))) }; });
    const dom = RUBRIC.map(([d, ids]) => ({ d, v: mean(O.map(o => domAvg(o, ids)).filter(isNum)) }));
    const ind = IDS.map(id => ({ id, v: indAvg(O, id) })).filter(x => isNum(x.v)).sort((x, y) => y.v - x.v);
    const types = TYPES.map(k => [k, O.filter(o => o.visit_type === k).length]).filter(([, n]) => n);
    return { a, b, O, teachers, seen, per, dom, ind, best: ind.slice(0, 3), worst: ind.slice(-3).reverse(), types, steps: stepStats(O),
      avg: mean(O.map(avg).filter(isNum)), tot: mean(O.map(totAvg).filter(isNum)), self: O.filter(o => SELF[o.id]).length,
      disc: O.filter(o => o.discussed).length, missing: teachers.filter(x => !seen.includes(x.slug)).map(x => nameCase(x.full_name)),
      low: per.filter(p => isNum(p.avg) && p.avg < 2.5) };
  }
  const periodText = (R) => (S.from && S.to ? `${fmtD(R.a)} – ${fmtD(R.b)}` : OP.monthName(S.month));
  // a first draft of the conclusions, written from the numbers; the observer edits it
  function draft(R) {
    if (!R.O.length) return '';
    const lines = [t('ob_r_d1', { n: R.O.length, k: R.seen.length, m: R.teachers.length, a: f1(R.avg), l: lvOf(R.avg) ? t('ob_lv' + lvOf(R.avg)) : '—' })];
    if (R.best.length) lines.push(t('ob_r_d2', { x: R.best.map(x => t('ob_i_' + x.id)).join(', ') }));
    if (R.worst.length) lines.push(t('ob_r_d3', { x: R.worst.map(x => t('ob_i_' + x.id)).join(', ') }));
    if (R.steps.pct != null) lines.push(t('ob_r_d4', { n: R.steps.pct }));
    const rec = [];
    if (R.worst[0]) rec.push(t('ob_r_rec1', { x: t('ob_i_' + R.worst[0].id) }));
    if (R.low.length) rec.push(t('ob_r_rec2', { x: R.low.map(p => p.name).join(', ') }));
    if (R.missing.length) rec.push(t('ob_r_rec3', { n: R.missing.length }));
    if (R.disc < R.O.length) rec.push(t('ob_r_rec4', { n: R.O.length - R.disc }));
    if (rec.length) lines.push('', t('ob_r_recs') + ':', ...rec.map((r, i) => `${i + 1}) ${r}`));
    return lines.join('\n');
  }

  /* ---------- page ---------- */
  function viewReport() {
    const R = build();
    const key = 'ob-rep-' + (S.from && S.to ? S.from + '_' + S.to : S.month) + (S.obs || '');
    const saved = JSON.parse(store('ob-rep-sign') || '{}');
    const sign = { n: saved.n ?? (ME.profile.full_name || ''), p: saved.p ?? t('ob_r_pos_def') };
    const concl = store(key) ?? draft(R);
    const obsIds = [...new Set(OBS.map(o => o.observer_id).filter(Boolean))];
    $('view').innerHTML = `<div class="card ob-card ob-rep-c no-print">
      <div class="ob-grid">
        <div><label for="rM">${esc(t('ob_r_month'))}</label><input id="rM" type="month" value="${esc(S.month)}"></div>
        <div><label for="rA">${esc(t('ob_r_from'))}</label><input id="rA" type="date" value="${esc(S.from)}"></div>
        <div><label for="rB">${esc(t('ob_r_to'))}</label><input id="rB" type="date" value="${esc(S.to)}"></div>
        <div><label for="rO">${esc(t('ob_observer'))}</label><select id="rO"><option value="">${esc(t('ob_all_observers'))}</option>${obsIds.map(i => `<option value="${esc(i)}" ${S.obs === i ? 'selected' : ''}>${esc(nameOf(i))}</option>`).join('')}</select></div>
        <div><label for="rSn">${esc(t('ob_r_signer'))}</label><input id="rSn" maxlength="80" value="${esc(sign.n)}"></div>
        <div><label for="rSp">${esc(t('ob_r_pos'))}</label><input id="rSp" maxlength="120" value="${esc(sign.p)}"></div>
      </div>
      <label for="rC" class="mt">${esc(t('ob_r_concl'))}</label><textarea id="rC" rows="8" maxlength="5000">${esc(concl)}</textarea>
      <div class="ob-acts"><button type="button" class="btn sm ghost" id="rDraft">${icon('edit', 15)} ${esc(t('ob_r_redraft'))}</button>
        <span class="ob-grow"></span>
        <button type="button" class="btn sm" id="rDocx">${icon('download', 15)} Word</button><button type="button" class="btn sm" id="rPdf">${icon('download', 15)} PDF</button>
        <button type="button" class="btn sm ghost" id="rPrint">${icon('file', 15)} ${esc(t('ob_r_print'))}</button></div></div>
    <div class="ob-paper" id="obPaper">${paper(R, concl, sign)}</div>`;
    const redo = () => { viewReport(); };
    $('rM').onchange = (e) => { S.month = e.target.value || S.month; S.from = ''; S.to = ''; redo(); };
    $('rA').onchange = (e) => { S.from = e.target.value; if (S.to) redo(); };
    $('rB').onchange = (e) => { S.to = e.target.value; if (S.from) redo(); };
    $('rO').onchange = (e) => { S.obs = e.target.value; redo(); };
    const sig = () => { const v = { n: $('rSn').value.trim(), p: $('rSp').value.trim() }; store('ob-rep-sign', JSON.stringify(v)); return v; };
    const show = () => { $('obPaper').innerHTML = paper(R, $('rC').value, sig()); };   // a new signer must not freeze the drafted conclusions
    const live = () => { store(key, $('rC').value); show(); };
    $('rC').oninput = live; $('rSn').oninput = show; $('rSp').oninput = show;
    $('rDraft').onclick = () => { $('rC').value = draft(R); live(); };
    $('rPrint').onclick = () => window.print();
    $('rDocx').onclick = () => busy($('rDocx'), async () => downloadBlob(await docx(R, $('rC').value, sig()), fileName('docx')));
    $('rPdf').onclick = () => busy($('rPdf'), async () => downloadBlob(new Blob([await pdf(R, $('rC').value, sig())], { type: 'application/pdf' }), fileName('pdf')));
  }
  async function busy(btn, fn) { btn.disabled = true; try { await fn(); } catch (e) { console.error(e); toast(niceError(e), 'err'); } finally { btn.disabled = false; } }
  const fileName = (ext) => `${t('ob_r_file')}-${S.from && S.to ? S.from + '_' + S.to : S.month}.${ext}`;

  // rows of the main table, shared by the three outputs
  const head = () => ['№', t('ob_f_teacher'), t('ob_f_subject'), t('ob_r_visits'), t('ob_r_avg'), 'A', 'B', 'C', 'D'];
  const rowsOf = (R) => R.per.map((p, i) => [String(i + 1), p.name, p.subj, String(p.n), f1(p.avg), ...p.dom.map(f1)]);
  const summary = (R) => [[t('ob_n_obs'), String(R.O.length)], [t('ob_t_seen'), `${R.seen.length} / ${R.teachers.length}`], [t('ob_avg'), `${f1(R.avg)}${lvOf(R.avg) ? ' (' + t('ob_lv' + lvOf(R.avg)) + ')' : ''}`],
    [t('ob_tot'), isNum(R.tot) ? Math.round(R.tot) + '%' : '—'], [t('ob_r_types'), R.types.map(([k, n]) => `${t('ob_type_' + k)}: ${n}`).join('; ') || '—'],
    [t('ob_steps_done'), R.steps.pct == null ? '—' : `${R.steps.pct}% (${t('ob_st_done')} ${R.steps.done}, ${t('ob_st_partly')} ${R.steps.partly}, ${t('ob_st_not_yet')} ${R.steps.not_yet})`],
    [t('ob_r_disc'), `${R.disc} / ${R.O.length}`], [t('ob_r_self'), `${R.self} / ${R.O.length}`]];
  const signDate = () => fmtD(localDay());

  function paper(R, concl, sign) {
    return `<div class="ob-lh"><img src="/logo-80.png" alt=""><div><b>${esc(t('ob_sch_name'))}</b><small>${esc(t('ob_sch_addr'))}</small><small>${esc(CONTACTS)}</small></div></div>
      <h2 class="ob-r-title">${esc(t('ob_r_title'))}</h2><p class="ob-r-sub">${esc(periodText(R))}${S.obs ? ' · ' + esc(nameOf(S.obs)) : ''}</p>
      ${R.O.length ? `<h3>1. ${esc(t('ob_r_s1'))}</h3><table class="ob-r-kv">${summary(R).map(([k, v]) => `<tr><td>${esc(k)}</td><td>${esc(v)}</td></tr>`).join('')}</table>
      <h3>2. ${esc(t('ob_r_s2'))}</h3><div class="ob-scroll"><table class="ob-r-t"><thead><tr>${head().map(h => `<th>${esc(h)}</th>`).join('')}</tr></thead><tbody>${rowsOf(R).map(r => `<tr>${r.map((c, i) => `<td class="${i >= 3 ? 'n' : ''}">${esc(c)}</td>`).join('')}</tr>`).join('')}</tbody></table></div>
      <p class="ob-r-small">A — ${esc(t('ob_d_A'))}; B — ${esc(t('ob_d_B'))}; C — ${esc(t('ob_d_C'))}; D — ${esc(t('ob_d_D'))}.</p>
      <h3>3. ${esc(t('ob_r_s3'))}</h3><table class="ob-r-kv">${R.dom.map(x => `<tr><td>${x.d}. ${esc(t('ob_d_' + x.d))}</td><td>${f1(x.v)}</td></tr>`).join('')}</table>
      <p><b>${esc(t('ob_r_best'))}:</b> ${R.best.map(x => `${esc(t('ob_i_' + x.id))} (${f1(x.v)})`).join('; ') || '—'}</p>
      <p><b>${esc(t('ob_r_worst'))}:</b> ${R.worst.map(x => `${esc(t('ob_i_' + x.id))} (${f1(x.v)})`).join('; ') || '—'}</p>
      <h3>4. ${esc(t('ob_r_s4'))}</h3><p>${R.missing.length ? esc(R.missing.join(', ')) : esc(t('ob_r_all_seen'))}</p>` : `<p class="muted">${esc(t('ob_r_empty'))}</p>`}
      ${concl.trim() ? `<h3>${R.O.length ? '5. ' : ''}${esc(t('ob_r_concl'))}</h3><p class="ob-pre">${esc(concl.trim())}</p>` : ''}
      <div class="ob-r-sign"><span>${esc(sign.p || '')}</span><span class="ob-r-line"></span><span>${esc(sign.n || '')}</span></div><p class="ob-r-small">${esc(signDate())}</p>`;
  }

  /* ---------- Word ---------- */
  let LOGO = null;
  const logoBytes = async () => LOGO || (LOGO = new Uint8Array(await (await fetch('/logo-512.png')).arrayBuffer()));
  async function docx(R, concl, sign) {
    const H = (txt) => ({ p: [{ t: txt, b: true }], size: 13, before: 10, after: 4 });
    const blocks = [{ letterhead: { png: await logoBytes(), lines: [[{ t: t('ob_sch_name'), b: true, size: 14, color: '0B5F78' }], [{ t: t('ob_sch_addr'), size: 10, color: '555555' }], [{ t: CONTACTS, size: 10, color: '555555' }]] } },
      { p: [{ t: t('ob_r_title').toUpperCase(), b: true }], size: 14, align: 'center', after: 2 },
      { p: periodText(R) + (S.obs ? ' · ' + nameOf(S.obs) : ''), align: 'center', size: 12, after: 12 }];
    if (R.O.length) {
      blocks.push(H('1. ' + t('ob_r_s1')), { table: { widths: [4200, 5400], rows: summary(R), size: 11 } });
      blocks.push(H('2. ' + t('ob_r_s2')), { table: { widths: [450, 2700, 1500, 800, 900, 820, 820, 820, 820], head: head(), rows: rowsOf(R), size: 10.5, align: ['center', 'left', 'left', 'center', 'center', 'center', 'center', 'center', 'center'] } });
      blocks.push({ p: `A — ${t('ob_d_A')}; B — ${t('ob_d_B')}; C — ${t('ob_d_C')}; D — ${t('ob_d_D')}.`, size: 10, color: '555555' });
      blocks.push(H('3. ' + t('ob_r_s3')), { table: { widths: [7600, 2000], rows: R.dom.map(x => [`${x.d}. ${t('ob_d_' + x.d)}`, f1(x.v)]), size: 11, align: ['left', 'center'] } });
      blocks.push({ p: [{ t: t('ob_r_best') + ': ', b: true }, R.best.map(x => `${t('ob_i_' + x.id)} (${f1(x.v)})`).join('; ') || '—'], align: 'both' });
      blocks.push({ p: [{ t: t('ob_r_worst') + ': ', b: true }, R.worst.map(x => `${t('ob_i_' + x.id)} (${f1(x.v)})`).join('; ') || '—'], align: 'both' });
      blocks.push(H('4. ' + t('ob_r_s4')), { p: R.missing.length ? R.missing.join(', ') : t('ob_r_all_seen'), align: 'both' });
    } else blocks.push({ p: t('ob_r_empty') });
    if (concl.trim()) { blocks.push(H((R.O.length ? '5. ' : '') + t('ob_r_concl'))); concl.trim().split('\n').forEach(l => blocks.push({ p: l, align: 'both', after: 2, indent: l && !/^\d\)/.test(l) ? 567 : 0 })); }
    blocks.push({ p: '', after: 18 }, { table: { widths: [4300, 2300, 3000], rows: [[sign.p || '', '____________', sign.n || '']], size: 12 } }, { p: signDate(), size: 11, color: '555555' });
    return makeDocx({ blocks, title: t('ob_r_title'), font: 'Times New Roman', size: 12 });
  }

  /* ---------- PDF ---------- */
  let LIB = null, BYTES = null;
  async function pdf(R, concl, sign) {
    if (!LIB) { const [lib, fk] = await Promise.all([import(PDFLIB), import(FONTKIT)]); LIB = { ...lib, fontkit: fk.default || fk }; }
    if (!BYTES) BYTES = await Promise.all(FONTS.map(u => fetch(u).then(r => r.arrayBuffer())));
    const doc = await LIB.PDFDocument.create(); doc.registerFontkit(LIB.fontkit);
    const Fr = await doc.embedFont(BYTES[0], { subset: true }), Fb = await doc.embedFont(BYTES[1], { subset: true }), Fi = await doc.embedFont(BYTES[2], { subset: true });
    const logo = await doc.embedPng(await logoBytes());
    doc.setTitle(t('ob_r_title') + ' — ' + periodText(R)); doc.setCreator('Kegeyli QM portal');
    const teal = LIB.rgb(0.043, 0.373, 0.471), gold = LIB.rgb(0.949, 0.694, 0.204), ink = LIB.rgb(0.08, 0.1, 0.12), grey = LIB.rgb(0.38, 0.42, 0.45), line = LIB.rgb(0.6, 0.65, 0.67), shade = LIB.rgb(0.9, 0.95, 0.96);
    const W = 595.28, H = 841.89, ML = 70, MR = 45, CW = W - ML - MR;
    let page, y;
    const newPage = (first) => { page = doc.addPage([W, H]);
      if (first) {
        page.drawImage(logo, { x: ML, y: H - 104, width: 58, height: 58 });
        page.drawText(t('ob_sch_name'), { x: ML + 72, y: H - 64, size: 13.5, font: Fb, color: teal });
        page.drawText(t('ob_sch_addr'), { x: ML + 72, y: H - 80, size: 9, font: Fr, color: grey });
        page.drawText(CONTACTS, { x: ML + 72, y: H - 92, size: 9, font: Fr, color: grey });
        page.drawRectangle({ x: ML, y: H - 114, width: CW, height: 1.6, color: teal }); page.drawRectangle({ x: ML, y: H - 117.5, width: CW, height: 0.8, color: gold });
        y = H - 140;
      } else { page.drawText(t('ob_sch_name') + ' · ' + t('ob_r_title'), { x: ML, y: H - 36, size: 8.5, font: Fb, color: teal }); y = H - 60; }
      page.drawText(String(doc.getPageCount()), { x: W / 2 - 3, y: 26, size: 9, font: Fr, color: grey }); };
    const need = (h) => { if (y - h < 50) newPage(false); };
    const wrap = (txt, font, size, width) => { const out = []; String(txt || '').split('\n').forEach(par => { const ws = par.split(/\s+/).filter(Boolean); let cur = ''; if (!ws.length) { out.push(''); return; }
      ws.forEach(w => { const tt = cur ? cur + ' ' + w : w; if (font.widthOfTextAtSize(tt, size) <= width || !cur) cur = tt; else { out.push(cur); cur = w; } }); out.push(cur); }); return out; };
    const text = (txt, { font = Fr, size = 11.5, color = ink, x = ML, width = CW, gap = 2, align = 'left' } = {}) => {
      wrap(txt, font, size, width).forEach(l => { need(size * 1.4); y -= size * 1.4;
        const lx = align === 'center' ? x + (width - font.widthOfTextAtSize(l, size)) / 2 : x; if (l) page.drawText(l, { x: lx, y, size, font, color }); }); y -= gap; };
    const heading = (s) => { need(34); y -= 8; text(s, { font: Fb, size: 12.5, color: teal, gap: 4 }); };
    const table = (widths, rows, { headRow = null, size = 10, align = [] } = {}) => {
      const scale = CW / widths.reduce((a, b) => a + b, 0), ws = widths.map(w => w * scale);
      const drawRow = (cells, isHead) => {
        const lines = cells.map((c, i) => wrap(c, isHead ? Fb : Fr, size, ws[i] - 8));
        const h = Math.max(...lines.map(l => l.length)) * size * 1.3 + 7;
        need(h); let x = ML;
        if (isHead) page.drawRectangle({ x: ML, y: y - h, width: CW, height: h, color: shade });
        lines.forEach((ls, i) => {
          page.drawRectangle({ x, y: y - h, width: ws[i], height: h, borderColor: line, borderWidth: 0.6 });
          ls.forEach((l, k) => { const f = isHead ? Fb : Fr, tw = f.widthOfTextAtSize(l, size), a = isHead ? 'center' : (align[i] || 'left');
            page.drawText(l, { x: a === 'center' ? x + (ws[i] - tw) / 2 : x + 4, y: y - 4 - size - k * size * 1.3 + 1, size, font: f, color: ink }); });
          x += ws[i];
        });
        y -= h;
      };
      if (headRow) drawRow(headRow, true);
      rows.forEach(r => drawRow(r, false));
      y -= 6;
    };
    newPage(true);
    text(t('ob_r_title').toUpperCase(), { font: Fb, size: 14, align: 'center', gap: 0 });
    text(periodText(R) + (S.obs ? ' · ' + nameOf(S.obs) : ''), { size: 11.5, align: 'center', color: grey, gap: 8 });
    if (R.O.length) {
      heading('1. ' + t('ob_r_s1')); table([42, 58], summary(R), { size: 10.5 });
      heading('2. ' + t('ob_r_s2')); table([4.5, 27, 15, 8, 9, 8.2, 8.2, 8.2, 8.2], rowsOf(R), { headRow: head(), size: 9.5, align: ['center', 'left', 'left', 'center', 'center', 'center', 'center', 'center', 'center'] });
      text(`A — ${t('ob_d_A')}; B — ${t('ob_d_B')}; C — ${t('ob_d_C')}; D — ${t('ob_d_D')}.`, { size: 9, color: grey });
      heading('3. ' + t('ob_r_s3')); table([78, 22], R.dom.map(x => [`${x.d}. ${t('ob_d_' + x.d)}`, f1(x.v)]), { size: 10.5, align: ['left', 'center'] });
      text(`${t('ob_r_best')}: ${R.best.map(x => `${t('ob_i_' + x.id)} (${f1(x.v)})`).join('; ') || '—'}`, { size: 11 });
      text(`${t('ob_r_worst')}: ${R.worst.map(x => `${t('ob_i_' + x.id)} (${f1(x.v)})`).join('; ') || '—'}`, { size: 11 });
      heading('4. ' + t('ob_r_s4')); text(R.missing.length ? R.missing.join(', ') : t('ob_r_all_seen'), { size: 11 });
    } else text(t('ob_r_empty'));
    if (concl.trim()) { heading((R.O.length ? '5. ' : '') + t('ob_r_concl')); text(concl.trim(), { size: 11.5 }); }
    need(70); y -= 34;
    page.drawText(sign.p || '', { x: ML, y, size: 11.5, font: Fr, color: ink });
    page.drawRectangle({ x: ML + CW * 0.5, y: y - 2, width: 90, height: 0.7, color: ink });
    const sn = sign.n || ''; page.drawText(sn, { x: ML + CW - Fb.widthOfTextAtSize(sn, 11.5), y, size: 11.5, font: Fb, color: ink });
    y -= 18; page.drawText(signDate(), { x: ML, y, size: 10, font: Fi, color: grey });
    return doc.save();
  }

  return { viewReport, build, draft, docx };
})();
