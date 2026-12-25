/* Key indicators: the grids of indicators-sheets.js as one .xlsx file (Times New Roman, merged heads, A4 landscape, one sheet per table).
   Uses the ZIP writer of certs-xlsx.js (CT_XLSX.zip). Numbers stay numbers, so the file can be used in formulas. */
var INX = (function () {
  var x = function (s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }).replace(/[\u0000-\u0008\u000B\u000C\u000E-\u001F]/g, ''); };
  var col = function (n) { var s = ''; n++; while (n) { var m = (n - 1) % 26; s = String.fromCharCode(65 + m) + s; n = Math.floor((n - 1) / 26); } return s; };
  var K = { td: 1, th: 2, title: 3, name: 4, sum: 5, bad: 6, no: 7, sign: 8, group: 9 }, H = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>', M = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main';
  var al = function (h) { return '<alignment horizontal="' + h + '" vertical="center" wrapText="1"/>'; }, xf = function (font, fill, border, h) { return '<xf xfId="0" fontId="' + font + '" fillId="' + fill + '" borderId="' + border + '" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1">' + al(h) + '</xf>'; };
  var styles = H + '<styleSheet xmlns="' + M + '"><fonts count="3"><font><sz val="11"/><name val="Times New Roman"/></font><font><b/><sz val="11"/><name val="Times New Roman"/></font><font><b/><sz val="14"/><name val="Times New Roman"/></font></fonts>' +
    '<fills count="5"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill>' + ['FFE6F2F5', 'FFF2F2F2', 'FFFFC7CE'].map(function (c) { return '<fill><patternFill patternType="solid"><fgColor rgb="' + c + '"/></patternFill></fill>'; }).join('') + '</fills>' +
    '<borders count="2"><border/><border>' + ['left', 'right', 'top', 'bottom'].map(function (b) { return '<' + b + ' style="thin"><color rgb="FF000000"/></' + b + '>'; }).join('') + '</border></borders><cellStyleXfs count="1"><xf/></cellStyleXfs><cellXfs count="10"><xf xfId="0" fontId="0" applyFont="1"/>' +
    [xf(0, 0, 1, 'center'), xf(1, 2, 1, 'center'), xf(2, 0, 0, 'center'), xf(0, 0, 1, 'left'), xf(1, 3, 1, 'center'), xf(0, 4, 1, 'center'), xf(1, 0, 0, 'right'), xf(1, 0, 0, 'left'), xf(1, 3, 1, 'left')].join('') + '</cellXfs><cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles></styleSheet>';
  // places the cells with their spans: [{ r, c, cell }] + merged ranges; covered cells keep the border of the merged one
  function place(s) {
    var used = {}, out = [], merges = [];
    s.rows.forEach(function (row, r) { var c = 0; row.forEach(function (q) { while (used[r + '|' + c]) c++;
      for (var i = 0; i < q.r; i++) for (var j = 0; j < q.c; j++) { used[(r + i) + '|' + (c + j)] = 1; out.push({ r: r + i, c: c + j, q: q, main: !i && !j }); }
      if (q.r > 1 || q.c > 1) merges.push(col(c) + (r + 1) + ':' + col(c + q.c - 1) + (r + q.r)); c += q.c; }); });
    return { cells: out, merges: merges };
  }
  function sheet(s) {
    var p = place(s), by = {}; p.cells.forEach(function (z) { (by[z.r] = by[z.r] || []).push(z); });
    var data = s.rows.map(function (_, r) { var l = (by[r] || []).sort(function (a, b) { return a.c - b.c; }), ht = l.some(function (z) { return z.q.k === 'title'; }) ? 40 : l.some(function (z) { return z.q.k === 'th' && String(z.q.v).length > 14; }) ? 32 : 0;
      return '<row r="' + (r + 1) + '"' + (ht ? ' ht="' + ht + '" customHeight="1"' : '') + '>' + l.map(function (z) { var ref = col(z.c) + (r + 1), st = ' s="' + (K[z.q.k] || 1) + '"', v = z.main ? z.q.v : '';
        return v === '' || v == null ? '<c r="' + ref + '"' + st + '/>' : typeof v === 'number' ? '<c r="' + ref + '"' + st + '><v>' + v + '</v></c>' : '<c r="' + ref + '"' + st + ' t="inlineStr"><is><t xml:space="preserve">' + x(v) + '</t></is></c>'; }).join('') + '</row>'; }).join('');
    return H + '<worksheet xmlns="' + M + '"><sheetPr><pageSetUpPr fitToPage="1"/></sheetPr><cols>' + s.widths.map(function (w, i) { return '<col min="' + (i + 1) + '" max="' + (i + 1) + '" width="' + w + '" customWidth="1"/>'; }).join('') + '</cols><sheetData>' + data + '</sheetData>' +
      (p.merges.length ? '<mergeCells count="' + p.merges.length + '">' + p.merges.map(function (m) { return '<mergeCell ref="' + m + '"/>'; }).join('') + '</mergeCells>' : '') + '<pageMargins left="0.4" right="0.4" top="0.5" bottom="0.5" header="0.2" footer="0.2"/><pageSetup paperSize="9" orientation="landscape" fitToWidth="1" fitToHeight="0"/></worksheet>';
  }
  function book(sheets) {
    var enc = new TextEncoder(), f = [], add = function (n, s) { f.push([n, enc.encode(s)]); }, R = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships', P = 'http://schemas.openxmlformats.org/package/2006/', T = 'application/vnd.openxmlformats-officedocument.spreadsheetml.';
    add('[Content_Types].xml', H + '<Types xmlns="' + P + 'content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="' + T + 'sheet.main+xml"/><Override PartName="/xl/styles.xml" ContentType="' + T + 'styles+xml"/>' +
      sheets.map(function (_, i) { return '<Override PartName="/xl/worksheets/sheet' + (i + 1) + '.xml" ContentType="' + T + 'worksheet+xml"/>'; }).join('') + '</Types>');
    add('_rels/.rels', H + '<Relationships xmlns="' + P + 'relationships"><Relationship Id="rId1" Type="' + R + '/officeDocument" Target="xl/workbook.xml"/></Relationships>');
    add('xl/workbook.xml', H + '<workbook xmlns="' + M + '" xmlns:r="' + R + '"><sheets>' + sheets.map(function (s, i) { return '<sheet name="' + x(s.name.slice(0, 31)) + '" sheetId="' + (i + 1) + '" r:id="rId' + (i + 1) + '"/>'; }).join('') + '</sheets></workbook>');
    add('xl/_rels/workbook.xml.rels', H + '<Relationships xmlns="' + P + 'relationships">' + sheets.map(function (_, i) { return '<Relationship Id="rId' + (i + 1) + '" Type="' + R + '/worksheet" Target="worksheets/sheet' + (i + 1) + '.xml"/>'; }).join('') + '<Relationship Id="rId' + (sheets.length + 1) + '" Type="' + R + '/styles" Target="styles.xml"/></Relationships>');
    add('xl/styles.xml', styles); sheets.forEach(function (s, i) { add('xl/worksheets/sheet' + (i + 1) + '.xml', sheet(s)); });
    return CT_XLSX.zip(f);
  }
  return { book: book, place: place };
})();
if (typeof module !== 'undefined') module.exports = INX;
