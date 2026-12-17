// Small .docx (Word) writer, no libraries: paragraphs, tables, one picture (logo), A4, Times New Roman.
// Usage: makeDocx({ font: 'Times New Roman', size: 12, blocks: [...] }) → Blob. Then downloadBlob(blob, 'name.docx').
// Blocks:
//   { p: 'text' | [{ t, b, i, size, color }], align: 'left'|'center'|'right'|'both', b, size, color, before, after, indent }
//   { table: { widths: [twips...], head: ['..'], rows: [['..']], size, align: ['left', 'right', ...] } }
//   { letterhead: { png: Uint8Array, lines: [[runs]...] } }   (logo left, text right, double rule under it)
//   { rule: true }   { pageBreak: true }
//   { xml: '<w:p>…</w:p>' } ready-made Word XML (orders-doc.js); pictures for it: option images: { rIdX: Uint8Array (png) }
// option footer: ready Word XML at the foot of every page (its pictures come from images too); option margins: { top, right, bottom, left } in twips
// Sizes in points; widths in twips (1 cm = 567). Text is escaped here.
(function () {
  const enc = new TextEncoder();
  const CRC = (() => { const t = new Uint32Array(256); for (let n = 0; n < 256; n++) { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xEDB88320 ^ (c >>> 1) : c >>> 1; t[n] = c >>> 0; } return t; })();
  const crc32 = (b) => { let c = 0xFFFFFFFF; for (let i = 0; i < b.length; i++) c = CRC[(c ^ b[i]) & 255] ^ (c >>> 8); return (c ^ 0xFFFFFFFF) >>> 0; };
  const x = (s) => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]))
    .replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/g, '');

  function zip(files) {   // stored entries; files = [[name, Uint8Array | string]]
    const parts = [], central = []; let off = 0;
    for (const [name, body] of files) {
      const nm = enc.encode(name), data = typeof body === 'string' ? enc.encode(body) : body, crc = crc32(data);
      const h = new DataView(new ArrayBuffer(30));
      h.setUint32(0, 0x04034b50, true); h.setUint16(4, 20, true); h.setUint16(6, 0x0800, true);
      h.setUint32(14, crc, true); h.setUint32(18, data.length, true); h.setUint32(22, data.length, true); h.setUint16(26, nm.length, true);
      parts.push(new Uint8Array(h.buffer), nm, data);
      const c = new DataView(new ArrayBuffer(46));
      c.setUint32(0, 0x02014b50, true); c.setUint16(4, 20, true); c.setUint16(6, 20, true); c.setUint16(8, 0x0800, true);
      c.setUint32(16, crc, true); c.setUint32(20, data.length, true); c.setUint32(24, data.length, true); c.setUint16(28, nm.length, true);
      c.setUint32(42, off, true);
      central.push(new Uint8Array(c.buffer), nm);
      off += 30 + nm.length + data.length;
    }
    const size = central.reduce((s, p) => s + p.length, 0);
    const e = new DataView(new ArrayBuffer(22));
    e.setUint32(0, 0x06054b50, true); e.setUint16(8, files.length, true); e.setUint16(10, files.length, true);
    e.setUint32(12, size, true); e.setUint32(16, off, true);
    return new Blob([...parts, ...central, new Uint8Array(e.buffer)], { type: 'application/vnd.openxmlformats-officedocument.wordprocessingml.document' });
  }

  const hp = (pt) => Math.round(pt * 2);   // Word sizes are half-points
  function run(r, base) {
    const o = typeof r === 'string' ? { t: r } : r;
    const pr = [o.b ?? base.b ? '<w:b/>' : '', o.i ? '<w:i/>' : '', (o.size || base.size) ? `<w:sz w:val="${hp(o.size || base.size)}"/><w:szCs w:val="${hp(o.size || base.size)}"/>` : '',
      (o.color || base.color) ? `<w:color w:val="${(o.color || base.color).replace('#', '')}"/>` : ''].join('');
    return String(o.t ?? '').split('\n').map((line, k) => `<w:r>${pr ? `<w:rPr>${pr}</w:rPr>` : ''}${k ? '<w:br/>' : ''}<w:t xml:space="preserve">${x(line)}</w:t></w:r>`).join('');
  }
  function para(b, extraPPr = '') {
    const runs = Array.isArray(b.p) ? b.p : [b.p ?? ''];
    const ppr = `<w:pPr>${extraPPr}<w:spacing w:before="${Math.round((b.before ?? 0) * 20)}" w:after="${Math.round((b.after ?? 6) * 20)}" w:line="${Math.round((b.line ?? 1.15) * 240)}" w:lineRule="auto"/>${b.indent ? `<w:ind w:firstLine="${b.indent}"/>` : ''}${b.align ? `<w:jc w:val="${b.align === 'both' ? 'both' : b.align}"/>` : ''}</w:pPr>`;
    return `<w:p>${ppr}${runs.map(r => run(r, b)).join('')}</w:p>`;
  }
  const cellBorders = '<w:tcBorders><w:top w:val="single" w:sz="4" w:color="808080"/><w:left w:val="single" w:sz="4" w:color="808080"/><w:bottom w:val="single" w:sz="4" w:color="808080"/><w:right w:val="single" w:sz="4" w:color="808080"/></w:tcBorders>';
  function table(tb) {
    const W = tb.widths, size = tb.size || 11;
    const cell = (v, i, head) => `<w:tc><w:tcPr><w:tcW w:w="${W[i]}" w:type="dxa"/>${cellBorders}${head ? '<w:shd w:val="clear" w:color="auto" w:fill="E6F2F5"/>' : ''}<w:vAlign w:val="center"/></w:tcPr>`
      + para({ p: [{ t: v, b: head }], size, after: 0, before: 0, line: 1, align: head ? 'center' : (tb.align?.[i] || 'left') }) + '</w:tc>';
    const row = (cells, head) => `<w:tr>${head ? '<w:trPr><w:tblHeader/></w:trPr>' : ''}${cells.map((v, i) => cell(v, i, head)).join('')}</w:tr>`;
    return `<w:tbl><w:tblPr><w:tblW w:w="${W.reduce((a, b) => a + b, 0)}" w:type="dxa"/><w:tblLayout w:type="fixed"/><w:tblCellMar><w:top w:w="40" w:type="dxa"/><w:left w:w="80" w:type="dxa"/><w:bottom w:w="40" w:type="dxa"/><w:right w:w="80" w:type="dxa"/></w:tblCellMar></w:tblPr>`
      + `<w:tblGrid>${W.map(w => `<w:gridCol w:w="${w}"/>`).join('')}</w:tblGrid>${tb.head ? row(tb.head, true) : ''}${tb.rows.map(r => row(r, false)).join('')}</w:tbl>` + para({ p: '', after: 4 });
  }
  function picture(cx, cy) {   // cm → EMU
    const ex = Math.round(cx * 360000), ey = Math.round(cy * 360000);
    return `<w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="${ex}" cy="${ey}"/><wp:docPr id="1" name="Logo"/>`
      + '<a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
      + '<pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:nvPicPr><pic:cNvPr id="1" name="logo.png"/><pic:cNvPicPr/></pic:nvPicPr>'
      + '<pic:blipFill><a:blip r:embed="rIdLogo"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
      + `<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="${ex}" cy="${ey}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r>`;
  }
  function letterhead(lh) {
    const none = '<w:tcBorders><w:top w:val="nil"/><w:left w:val="nil"/><w:bottom w:val="nil"/><w:right w:val="nil"/></w:tcBorders>';
    const text = lh.lines.map(l => para({ p: l, after: 0, line: 1.05 })).join('');
    return `<w:tbl><w:tblPr><w:tblW w:w="9638" w:type="dxa"/><w:tblLayout w:type="fixed"/></w:tblPr><w:tblGrid><w:gridCol w:w="1500"/><w:gridCol w:w="8138"/></w:tblGrid><w:tr>`
      + `<w:tc><w:tcPr><w:tcW w:w="1500" w:type="dxa"/>${none}<w:vAlign w:val="center"/></w:tcPr><w:p><w:pPr><w:spacing w:after="0"/></w:pPr>${lh.png ? picture(2.2, 2.2) : ''}</w:p></w:tc>`
      + `<w:tc><w:tcPr><w:tcW w:w="8138" w:type="dxa"/>${none}<w:vAlign w:val="center"/></w:tcPr>${text}</w:tc></w:tr></w:tbl>`
      + '<w:p><w:pPr><w:pBdr><w:bottom w:val="double" w:sz="6" w:space="1" w:color="0B5F78"/></w:pBdr><w:spacing w:after="240"/></w:pPr></w:p>';
  }

  window.makeDocx = function ({ font = 'Times New Roman', size = 12, blocks = [], title = '', images = {}, margins = null, footer = null }) {
    let png = null;
    const body = blocks.map(b => {
      if (b.letterhead) { png = b.letterhead.png || null; return letterhead(b.letterhead); }
      if (b.xml) return b.xml;
      if (b.table) return table(b.table);
      if (b.rule) return '<w:p><w:pPr><w:pBdr><w:bottom w:val="single" w:sz="4" w:space="1" w:color="999999"/></w:pBdr><w:spacing w:after="120"/></w:pPr></w:p>';
      if (b.pageBreak) return '<w:p><w:r><w:br w:type="page"/></w:r></w:p>';
      return para(b);
    }).join('');
    const doc = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
      + '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing">'
      + `<w:body>${body}<w:sectPr>${footer ? '<w:footerReference w:type="default" r:id="rIdFooter"/>' : ''}<w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="${margins?.top ?? 1134}" w:right="${margins?.right ?? 851}" w:bottom="${margins?.bottom ?? 1134}" w:left="${margins?.left ?? 1418}" w:header="567" w:footer="${footer ? 340 : 567}" w:gutter="0"/></w:sectPr></w:body></w:document>`;
    const styles = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
      + `<w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="${x(font)}" w:hAnsi="${x(font)}" w:cs="${x(font)}" w:eastAsia="${x(font)}"/><w:sz w:val="${hp(size)}"/><w:szCs w:val="${hp(size)}"/><w:lang w:val="uz-Latn-UZ"/></w:rPr></w:rPrDefault>`
      + '<w:pPrDefault><w:pPr><w:spacing w:after="120" w:line="276" w:lineRule="auto"/></w:pPr></w:pPrDefault></w:docDefaults>'
      + '<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/></w:style></w:styles>';
    const files = [
      ['[Content_Types].xml', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        + '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Default Extension="png" ContentType="image/png"/>'
        + '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
        + '<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>'
        + (footer ? '<Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/>' : '')
        + '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/></Types>'],
      ['_rels/.rels', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        + '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
        + '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/></Relationships>'],
      ['docProps/core.xml', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/">'
        + `<dc:title>${x(title)}</dc:title><dc:creator>Kegeyli QM portal</dc:creator></cp:coreProperties>`],
      ['word/_rels/document.xml.rels', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        + '<Relationship Id="rIdStyles" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
        + (png ? '<Relationship Id="rIdLogo" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/logo.png"/>' : '')
        + (footer ? '<Relationship Id="rIdFooter" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" Target="footer1.xml"/>' : '')
        + Object.keys(images).map(id => `<Relationship Id="${id}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/${id}.png"/>`).join('') + '</Relationships>'],
      ['word/styles.xml', styles],
      ['word/document.xml', doc]
    ];
    if (footer) files.push(['word/footer1.xml', `<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:ftr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing">${footer}</w:ftr>`],
      ['word/_rels/footer1.xml.rels', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        + Object.keys(images).filter(id => footer.includes(`"${id}"`)).map(id => `<Relationship Id="${id}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/${id}.png"/>`).join('') + '</Relationships>']);
    if (png) files.push(['word/media/logo.png', png]);
    Object.entries(images).forEach(([id, b]) => files.push([`word/media/${id}.png`, b]));
    return zip(files);
  };
  window.downloadBlob = function (blob, name) {
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob); a.download = name;
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 4000);
  };
})();
