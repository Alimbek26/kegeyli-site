/* Certificate tracker: download the current view as an Excel file (.xlsx), made in the browser.
   Sheet 1: the table as on screen (colours by status, required subjects in bold). Sheet 2: one row per certificate.
   A minimal XLSX writer: an uncompressed ZIP of the few XML parts Excel needs. */
(function () {
  const CRC = (() => { const t = new Uint32Array(256); for (let n = 0; n < 256; n++) { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xEDB88320 ^ (c >>> 1) : c >>> 1; t[n] = c >>> 0; } return t; })();
  const crc32 = (b) => { let c = 0xFFFFFFFF; for (let i = 0; i < b.length; i++) c = CRC[(c ^ b[i]) & 255] ^ (c >>> 8); return (c ^ 0xFFFFFFFF) >>> 0; };
  function zip(files) {   // files: [[name, Uint8Array]]; STORE method
    const enc = new TextEncoder(), parts = [], cd = []; let off = 0;
    const u16 = (v) => [v & 255, (v >>> 8) & 255], u32 = (v) => [v & 255, (v >>> 8) & 255, (v >>> 16) & 255, (v >>> 24) & 255];
    files.forEach(([name, data]) => {
      const nm = enc.encode(name), crc = crc32(data);
      const head = [...u32(0x04034b50), ...u16(20), ...u16(0x0800), ...u16(0), ...u16(0), ...u16(0x21), ...u32(crc), ...u32(data.length), ...u32(data.length), ...u16(nm.length), ...u16(0)];
      parts.push(new Uint8Array(head), nm, data);
      cd.push(new Uint8Array([...u32(0x02014b50), ...u16(20), ...u16(20), ...u16(0x0800), ...u16(0), ...u16(0), ...u16(0x21), ...u32(crc), ...u32(data.length), ...u32(data.length), ...u16(nm.length), ...u16(0), ...u16(0), ...u16(0), ...u16(0), ...u32(0), ...u32(off)]), nm);
      off += head.length + nm.length + data.length;
    });
    const cdLen = cd.reduce((a, x) => a + x.length, 0);
    const end = new Uint8Array([...u32(0x06054b50), ...u16(0), ...u16(0), ...u16(files.length), ...u16(files.length), ...u32(cdLen), ...u32(off), ...u16(0)]);
    return new Blob([...parts, ...cd, end], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' });
  }
  const x = (s) => String(s == null ? '' : s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c])).replace(/[\u0000-\u0008\u000B\u000C\u000E-\u001F]/g, '');
  const colL = (n) => { let s = ''; n++; while (n) { const m = (n - 1) % 26; s = String.fromCharCode(65 + m) + s; n = Math.floor((n - 1) / 26); } return s; };
  // styles: 0 normal · 1 header · 2 title · 3..10 status fills (g b y r o n e x) · 11..18 same + bold (required) · 19 number
  const FILLS = { g: 'C6EFCE', b: 'DDEBF7', y: 'FFF2CC', r: 'FFC7CE', o: 'FCE4D6', n: 'F2F2F2', e: 'F2F2F2', x: 'FFFFFF' };
  const ST = 'gbyrone' + 'x';
  const styles = () => `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
<fonts count="4"><font><sz val="11"/><name val="Calibri"/></font><font><b/><sz val="11"/><color rgb="FFFFFFFF"/><name val="Calibri"/></font><font><b/><sz val="14"/><name val="Calibri"/></font><font><b/><sz val="11"/><name val="Calibri"/></font></fonts>
<fills count="${2 + 1 + ST.length}"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill><fill><patternFill patternType="solid"><fgColor rgb="FF0B5F78"/></patternFill></fill>${[...ST].map(k => `<fill><patternFill patternType="solid"><fgColor rgb="FF${FILLS[k]}"/></patternFill></fill>`).join('')}</fills>
<borders count="2"><border/><border><left style="thin"><color rgb="FFD0D7DE"/></left><right style="thin"><color rgb="FFD0D7DE"/></right><top style="thin"><color rgb="FFD0D7DE"/></top><bottom style="thin"><color rgb="FFD0D7DE"/></bottom></border></borders>
<cellStyleXfs count="1"><xf/></cellStyleXfs><cellXfs count="${3 + ST.length * 2 + 1}"><xf xfId="0"/><xf xfId="0" fontId="1" fillId="2" borderId="1" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center" vertical="center" wrapText="1"/></xf><xf xfId="0" fontId="2" applyFont="1"/>
${[0, 3].map(f => [...ST].map((k, i) => `<xf xfId="0" fontId="${f}" fillId="${3 + i}" borderId="1" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center"/></xf>`).join('')).join('')}
<xf xfId="0" borderId="1" applyBorder="1"/></cellXfs><cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles></styleSheet>`;
  const stIdx = (k, bold) => 3 + ST.indexOf(k) + (bold ? ST.length : 0);
  function sheet(rows, widths, freeze, fEnd) {   // rows: [[{v, s, n}]]
    const cols = widths.map((w, i) => `<col min="${i + 1}" max="${i + 1}" width="${w}" customWidth="1"/>`).join('');
    const data = rows.map((r, ri) => `<row r="${ri + 1}">${r.map((c, ci) => { if (c == null) return ''; const ref = colL(ci) + (ri + 1), st = c.s ? ` s="${c.s}"` : '';
      return c.n != null && String(c.n).trim() !== '' && !isNaN(c.n) ? `<c r="${ref}"${st}><v>${c.n}</v></c>` : `<c r="${ref}"${st} t="inlineStr"><is><t xml:space="preserve">${x(c.v ?? c.n)}</t></is></c>`;   // a score that is not a plain number ("67,5") is written as text, not left out
 }).join('')}</row>`).join('');
    const pane = freeze ? `<sheetViews><sheetView workbookViewId="0"><pane xSplit="${freeze[0]}" ySplit="${freeze[1]}" topLeftCell="${colL(freeze[0])}${freeze[1] + 1}" activePane="bottomRight" state="frozen"/></sheetView></sheetViews>` : '';
    return `<?xml version="1.0" encoding="UTF-8" standalone="yes"?><worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">${pane}<cols>${cols}</cols><sheetData>${data}</sheetData><autoFilter ref="A${freeze ? freeze[1] : 1}:${colL(widths.length - 1)}${fEnd || rows.length}"/></worksheet>`;
  }
  function book(sheets) {
    const enc = new TextEncoder(), f = [];
    const add = (n, s) => f.push([n, enc.encode(s)]);
    add('[Content_Types].xml', `<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>${sheets.map((_, i) => `<Override PartName="/xl/worksheets/sheet${i + 1}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>`).join('')}</Types>`);
    add('_rels/.rels', `<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>`);
    add('xl/workbook.xml', `<?xml version="1.0" encoding="UTF-8" standalone="yes"?><workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets>${sheets.map((s, i) => `<sheet name="${x(s.name.slice(0, 31))}" sheetId="${i + 1}" r:id="rId${i + 1}"/>`).join('')}</sheets><definedNames>${sheets.map((s, i) => `<definedName name="_xlnm._FilterDatabase" localSheetId="${i}" hidden="1">'${x(s.name.slice(0, 31))}'!$A$${s.filterRow}:$${colL(s.widths.length - 1)}$${s.fEnd || s.rows.length}</definedName>`).join('')}</definedNames></workbook>`);
    add('xl/_rels/workbook.xml.rels', `<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">${sheets.map((_, i) => `<Relationship Id="rId${i + 1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet${i + 1}.xml"/>`).join('')}<Relationship Id="rId${sheets.length + 1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/></Relationships>`);
    add('xl/styles.xml', styles());
    sheets.forEach((s, i) => add(`xl/worksheets/sheet${i + 1}.xml`, sheet(s.rows, s.widths, s.freeze, s.fEnd)));
    return zip(f);
  }

  function exportXlsx() {
    const list = SEL.size ? VIS.filter(s => SEL.has(s.i)) : VIS, cols = viewCols(), multi = !!(CUR && CUR.multi), now = CERT.today();
    if (!list.length) return toast(t('ct_none_f'), 'err');
    const title = { v: t('ct_title') + ' · ' + (CUR ? CUR.name : '') + ' · ' + fmtD(localDay()), s: 2 };
    const head = ['№', t('ct_student'), t('ct_class'), t('ct_field')].concat(cols.map(colName), [t('ct_tot'), t('ct_req_done')]).map(v => ({ v, s: 1 }));
    const rows = [[title], [], head];
    list.forEach((s, n) => {
      rows.push([{ n: n + 1 }, { v: s.name }, { v: s.cls }, { v: fieldText(s) }].concat(cols.map(k => {
        const st = s.st[k], cs = s.certs[k] || [], tr = s.tracks[k] || {};
        let v = st === 'g' || st === 'o' ? CERT.label(CERT.best(cs, now)) : st === 'b' ? t('ct_st_registered') + (tr.exam_date ? ' ' + fmtD(tr.exam_date) : '') : st === 'y' ? t('ct_st_preparing') : st === 'r' ? '—' : '';
        if (st === 'o') v += ' (' + t('ct_expired') + ')';
        if (soonCert(s, k)) v += ' ⚠';
        return { v, s: stIdx(st, !!(s.req && s.req[k])) };
      }), [{ n: s.cnt }, { v: s.req ? s.got + '/' + s.need : '' }]));
    });
    rows.push([], [{ v: 'gbyrone'.split('').map(k => t('ct_s_' + k)).join(' · ') + ' · ⚠ ' + t('ct_f_soon') }]);
    const certRows = [[{ v: t('ct_h_cert') + ' · ' + (CUR ? CUR.name : ''), s: 2 }], [],
      ['№', t('ct_student'), t('ct_class'), t('ct_subject'), t('ct_ctype'), t('sp_cert_level'), t('sp_cert_result'), t('sp_cert_no'), t('sc_valid_from'), t('sc_valid_to'), t('ct_state')].map(v => ({ v, s: 1 }))];
    let n = 0;
    list.forEach(s => s.all.slice().sort((a, b) => String(b.from || '').localeCompare(String(a.from || ''))).forEach(c => {
      const r = CROW[c.id] || {}, ok = CERT.valid(c, now), soon = ok && c.valid_to && c.valid_to <= CERT_SOON();
      certRows.push([{ n: ++n }, { v: s.name }, { v: s.cls }, { v: c.subject }, { v: c.type }, { v: c.level || '' }, { n: c.result }, { v: r.cert_number || '' },
        { v: fmtD(c.from) }, { v: fmtD(c.valid_to) }, { v: ok ? (soon ? '⚠ ' + t('ct_f_soon') : t('ct_s_g')) : t('ct_expired'), s: stIdx(ok ? (soon ? 'o' : 'g') : 'n') }]);
    }));
    const blob = book([
      { name: t('ct_title'), rows, widths: [5, 28, 7, 26].concat(cols.map(() => 12), [7, 9]), freeze: [2, 3], filterRow: 3, fEnd: rows.length - 2 },
      { name: t('ct_h_cert'), rows: certRows, widths: [5, 28, 7, 24, 40, 8, 8, 16, 12, 12, 16], freeze: [2, 3], filterRow: 3 }
    ]);
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = ('Sertifikatlar ' + (CUR ? CUR.name : '') + ' ' + localDay()).replace(/[\\/:*?"<>|]+/g, ' ') + '.xlsx';
    document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 4000);
    toast(t('ct_xls_done', { n: list.length }));
  }
  window.CT_XLSX = { book };
  const xb = document.getElementById('xlsBtn'); if (xb) xb.onclick = exportXlsx;   // bank.html uses only CT_XLSX.book
})();
