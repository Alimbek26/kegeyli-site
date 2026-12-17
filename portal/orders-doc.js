// Orders on paper (orders.html, sql/103): the order and the parents' applications, always in Karakalpak, as PDF and as Word.
// One list of blocks (order(), application()) is drawn twice: toPdf() (pdf-lib + fontkit + Liberation Serif) and toWord() (docx-write.js),
// so both say the same. Pages are A4; the QR box (qr.js) opens kegeyliqm.uz/verify/order/?c=CODE.
// Used by orders.js: ORD.order(o, opt), ORD.application(o, pupil, parents), ORD.toPdf(blocks, title), ORD.toWord(blocks, title).
const ORD = (() => {
  const PDFLIB = 'https://cdn.jsdelivr.net/npm/pdf-lib@1.17.1/+esm', FONTKIT = 'https://cdn.jsdelivr.net/npm/@pdf-lib/fontkit@1.1.1/+esm';
  const FD = '/files/fonts/liberation-serif/LiberationSerif-', URLV = 'https://kegeyliqm.uz/verify/order/?c=';
  const NAVY = '343E82', GOLD = 'B89226', GREY = '4A4E5F', LINE = 'B9BDD2';
  const NB = '\u00a0', MON = ['yanvar', 'fevral', 'mart', 'aprel', 'may', 'iyun', 'iyul', 'avgust', 'sentyabr', 'oktyabr', 'noyabr', 'dekabr'];
  const fmtCode = (c) => String(c || '').replace(/(.{4})(?=.)/g, '$1-');
  const dmy = (d) => String(d || '').slice(0, 10).split('-').reverse().join('.');
  const day = (d) => { const [y, m, x] = String(d).slice(0, 10).split('-').map(Number); return `${y}-jıl${NB}${x}-${MON[m - 1]}`; };   // 2026-jıl 30-noyabr
  const front = (s) => { const v = (String(s).toLowerCase().match(/[aáeıioóuú]/g) || []).pop(); return 'áeióú'.includes(v || ''); };
  // month + "from" as it is written in Karakalpak (checked against the school's own posts)
  const ABL = ['dan', 'dan', 'tan', 'den', 'dan', 'nan', 'den', 'tan', 'den', 'den', 'den', 'den'];
  const from = (d) => day(d) + ABL[+String(d).slice(5, 7) - 1];
  const to_ = (n) => n + (/[ptkqsfxchv]$/i.test(n) ? (front(n) ? 'ke' : 'qa') : front(n) ? 'ge' : 'ǵa');   // Uteniyazovqa, Nizamatdinovaǵa
  // "Sarsenbaev Daniyar", "Nurnazar Uteniyazov", "Feruza Nizamatdinova Usnatdinovna" → D. Sarsenbaev, N. Uteniyazov, F. Nizamatdinova:
  // the records have both orders, so the surname is found by its ending (else the first word); a patronymic is never the first name
  const init = (n) => {
    const w = String(n || '').trim().split(/\s+/).filter(Boolean), k = Math.max(0, w.findIndex(x => /(ov|ev|yov|ova|eva|yova|in|ina|skiy|skaya)$/i.test(x) && x.length > 4));
    const g = w.find((x, i) => i !== k && !/(ovich|evich|ovna|evna|ulı|uli|qızı|qizi)$/i.test(x));
    return g ? `${g[0]}.${NB}${w[k]}` : w[k] || '';
  };
  const b = (t) => ({ t, b: true });
  const TRACK = { exact: 'anıq pánler', natural: 'tábiyiy pánler' };   // orders made before sql/104 have no track: they said exact
  const track = (o) => TRACK[o.data.track] || TRACK.exact;

  // opt: { director, deputy, parents: { pupilId: 'A. Atası / B. Anası' } } — the parents' names only go on the paper
  function order(o, opt = {}) {
    const ps = o.data.pupils, many = ps.length > 1, to = o.to, done = o.effective < o.date;
    const olds = [...new Map(ps.map(p => [p.from, p.head])).entries()], toHead = o.data.to_head;
    const heads = [...olds.map(([, h]) => h), toHead].filter(Boolean).map(init);
    const days = [...new Set(ps.map(p => p.applied || ''))].sort();   // one empty date → a place to write it by hand
    const applied = days[0] ? days.map(day).join(', ') : `20___-jıl «____» ____________`;
    const ack = [['Direktordıń oqıw isleri boyınsha orınbasarı', opt.deputy || ''], ...olds.map(([c, h]) => [`${c} klass basshısı`, init(h)]), [`${to} klass basshısı`, init(toHead)],
      ...ps.map(p => [`${init(p.name)} — ata-anası (nızamlı wákili)`, opt.parents?.[p.id] || ''])];
    const items = [
      [`Tómende kórsetilgen ${many ? 'oqıwshılar' : 'oqıwshı'} ${track(o)} baǵdarı boyınsha `, b(from(o.effective)), ` baslap parallel klasqa ${done ? 'ótkerilgen dep esaplansın' : 'ótkerilsin'}:`],
      [`Klass basshıları ${heads.length ? [...new Set(heads)].join(', ') + ' ' : ''}úsh kún ishinde klass jurnalına hám oqıwshılar háreketi dápterine tiyisli jazıwlardı kirgizsin.`],
      [`${many ? 'Oqıwshılardıń' : 'Oqıwshınıń'} bahaları hám ózlestiriwi haqqındaǵı maǵlıwmatlar ${to} klass basshısına tapsırılsın.`],
      [`Elektron sistemadaǵı (ERP) ${many ? 'oqıwshılardıń' : 'oqıwshınıń'} klası haqqındaǵı maǵlıwmat jańalansın.`],
      [`Buyrıqtıń orınlanıwın qadaǵalaw direktordıń oqıw isleri boyınsha orınbasarı${opt.deputy ? ' ' + to_(opt.deputy) : 'na'} júklensin.`]
    ];
    return [{ head: 1 }, { bar: [day(o.date), `№ ${o.no}`, 'Kegeyli qalası'] }, { h1: 'BUYRÍQ' }, { mid: `${many ? 'Oqıwshılardı' : 'Oqıwshını'} parallel klasqa ótkeriw haqqında`, bold: 1 },
      { p: [`Xalıq bilimlendiriw ministriniń 2015-jıl 2-iyundaǵı 13-mh-sanlı buyrıǵı menen tastıyıqlanǵan (dizim №${NB}2684, 2015-jıl 17-iyun) «Oqıwshılardı klastan klasqa hám bir ulıwma orta bilim beriw mákemesinen basqasına ótkeriw tártibi haqqında»ǵı Rejeniń 7–10-bántlerine muwapıq, ata-ananıń arzası tiykarında hám jańa klastaǵı oqıwshılar sanı 24 ten aspaytuǵının (Ministrler Kabinetiniń 2022-jıl 5-maydaǵı 233-sanlı qararı menen tastıyıqlanǵan Rejeniń 28-bánti) esapqa alıp`], indent: 1 },
      { mid: 'BUYÍRAMAN:', bold: 1, navy: 1 }, { item: items[0], n: 1 },
      { table: { w: [5, 41, 16, 16, 22], head: ['№', 'Oqıwshınıń F.A.Á.', done ? 'Burınǵı klası' : 'Házirgi klası', 'Jańa klası', 'Ótkeriw sánesi'], rows: ps.map((p, i) => [i + 1 + '', p.name, p.from, to, dmy(o.effective)]) } },
      ...items.slice(1).map((r, i) => ({ item: r, n: i + 2 })),
      { p: [b('Tiykar: '), `${many ? 'ata-analardıń (nızamlı wákilleriniń)' : 'ata-ananıń (nızamlı wákiliniń)'} ${applied} sánedegi ${many ? 'arzaları' : 'arzası'}.`] },
      { sign: ['Mektep direktorı', opt.director || ''] }, { left: 'Buyrıq penen tanıstı:', rest: 60 + 21 * ack.length },   // rest: the list and the QR box stay together, also when there are many pupils
      { table: { w: [5, 42, 25, 17, 11], head: ['№', 'Lawazımı', 'Atı, familiyası', 'Qolı', 'Sáne'], rows: ack.map((r, i) => [i + 1 + '', r[0], r[1], '', '']), keep: 1 } },
      { qr: { code: o.code, no: o.no, date: dmy(o.date) } }];
  }
  function application(o, p, parent, director) {
    const line = '_'.repeat(80);
    return [{ right: [`Kegeyli rayonı qánigelestirilgen mektebi direktorı${director ? ' ' + to_(director) : 'na'}`] }, { right: [parent ? b(parent) : '______________________________'] },
      { right: ['(ata-anası yamasa nızamlı wákili)'], small: 1 }, { right: ['Mánzili: _______________________'] }, { right: ['Telefon: _______________________'] }, { gap: 34 }, { h1: 'ARZA' },
      { p: [`Perzentim, ${p.from} klass oqıwshısı `, b(p.name), ` ${track(o)} baǵdarı boyınsha parallel `, b(`${o.to} klasqa`), ` ${from(o.effective)} baslap ótkeriliwin sorayman.`], indent: 1, loose: 1 },
      { p: [b('Sebebi:')] }, { p: [line], loose: 1 }, { p: [line], loose: 1 }, { p: [line], loose: 1 }, { gap: 30 },
      { bar: ['20___-jıl «____» ____________', '', 'Qolı: ____________________'] }];
  }

  /* ---------- PDF ---------- */
  let _t = null;
  async function tools() {
    if (_t) return _t;
    const get = (u) => fetch(u).then(r => { if (!r.ok) throw new Error('HTTP ' + r.status + ' ' + u); return r.arrayBuffer(); });
    const [lib, fk, r, bo, logo] = await Promise.all([import(PDFLIB), import(FONTKIT), get(FD + 'Regular.ttf'), get(FD + 'Bold.ttf'), get('/files/logo/kegeyli-logo-512.png')]);
    return (_t = { lib, fk: fk.default || fk, r, b: bo, logo });
  }
  const runs = (x) => (Array.isArray(x) ? x : [x]).map(y => (typeof y === 'string' ? { t: y } : y));
  async function toPdf(docs, title) {   // docs = one list of blocks per paper, each starts on a new page
    const T = await tools(), doc = await T.lib.PDFDocument.create();
    doc.registerFontkit(T.fk); doc.setTitle(title); doc.setAuthor('Kegeyli rayonı qánigelestirilgen mektebi'); doc.setCreator('Kegeyli QM portal'); doc.setProducer('Kegeyli QM portal'); doc.setLanguage('kaa');
    const R = await doc.embedFont(T.r, { subset: true }), B = await doc.embedFont(T.b, { subset: true }), logo = await doc.embedPng(T.logo);
    const C = (h) => T.lib.rgb(...[0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16) / 255)), ink = C('000000'), navy = C(NAVY), grey = C(GREY);
    const W = 595.28, H = 841.89, X = 70.9, XR = W - 42.5, TW = XR - X, LOW = 34, S = 12;
    let pg, y;
    const add = () => { pg = doc.addPage([W, H]); y = H - 40; }, need = (h) => { if (y - h < LOW) add(); };
    const put = (t, x, yy, size = S, f = R, color = ink) => { if (t) pg.drawText(t, { x, y: yy, size, font: f, color }); };
    const wid = (t, f, size) => f.widthOfTextAtSize(t, size), center = (t, yy, size, f, color, x = X, w = TW) => put(t, x + (w - wid(t, f, size)) / 2, yy, size, f, color);
    const spaced = (t, yy, size, f, color, tr, x = X, w = TW) => { const full = [...t].reduce((a, c) => a + wid(c, f, size) + tr, -tr); let cx = x + (w - full) / 2; for (const c of t) { if (c.trim()) put(c, cx, yy, size, f, color); cx += wid(c, f, size) + tr; } };
    const box = (x, yy, w, h, o) => pg.drawRectangle({ x, y: yy, width: w, height: h, ...o });
    function wrap(rs, width, size, first = 0) {   // words keep their own font; a break is possible only at ordinary spaces
      const words = []; let glue = false;
      runs(rs).forEach(r => r.t.split(/( +)/).forEach(tk => { if (!tk) return; if (/^ +$/.test(tk)) { glue = false; return; } const part = { t: tk, f: r.b ? B : R };
        if (glue) words[words.length - 1].push(part); else words.push([part]); glue = true; }));
      const sp = wid(' ', R, size), ww = (w) => w.reduce((a, p) => a + wid(p.t, p.f, size), 0), out = []; let cur = [], cw = first;
      words.forEach(w => { const n = ww(w); if (cur.length && cw + sp + n > width) { out.push({ ws: cur, w: cw }); cur = []; cw = 0; } cw += (cur.length ? sp : 0) + n; cur.push(w); });
      if (cur.length) out.push({ ws: cur, w: cw, last: true });
      return { out, sp, ww };
    }
    function text(rs, { x = X, w = TW, size = S, lh = 1.2, first = 0, just = true, after = 4, color = ink } = {}) {
      const { out, sp, ww } = wrap(rs, w, size, first);
      out.forEach((l, i) => { need(size * lh); y -= size * lh; const extra = just && !l.last && l.ws.length > 1 ? (w - l.w) / (l.ws.length - 1) : 0; let cx = x + (i ? 0 : first);
        l.ws.forEach(wd => { wd.forEach(p => { put(p.t, cx, y, size, p.f, color); cx += wid(p.t, p.f, size); }); cx += sp + extra; }); });
      y -= after;
    }
    function table({ w, head, rows }) {
      const cols = w.map(p => p / 100 * TW), size = 10.5, pad = 5, line = { borderColor: C(LINE), borderWidth: 0.6 };
      const row = (cells, hd) => { const ls = cells.map((t, i) => wrap([{ t: String(t || ' '), b: hd }], cols[i] - 2 * pad, size).out), h = Math.max(hd ? 17 : 20.5, Math.max(...ls.map(l => l.length)) * size * 1.12 + 8);
        need(h); let cx = X; y -= h;
        cells.forEach((t, i) => { box(cx, y, cols[i], h, hd ? { color: navy, ...line } : line); const n = ls[i].length;
          ls[i].forEach((l, k) => { const s = l.ws.map(q => q.map(p => p.t).join('')).join(' '), f = hd ? B : R, tx = hd || !i ? cx + (cols[i] - wid(s, f, size)) / 2 : cx + pad; put(s, tx, y + h / 2 + (n / 2 - k - 1) * size * 1.12 + 3, size, f, hd ? C('FFFFFF') : ink); }); cx += cols[i]; }); };
      row(head, true); rows.forEach(r => row(r)); y -= 5;
    }
    for (const blocks of docs) {
      add();
      for (const k of blocks) {
        if (k.head) {
          pg.drawImage(logo, { x: X, y: y - 82, width: 82, height: 82 });
          const x = X + 94, w = TW - 94;
          spaced('QARAQALPAQSTAN RESPUBLIKASÍ', y - 10, 10, R, grey, 2, x, w); spaced('KEGEYLI RAYONÍ', y - 29, 17, B, navy, 0.8, x, w); spaced('QÁNIGELESTIRILGEN MEKTEBI', y - 48, 17, B, navy, 0.8, x, w);
          box(x, y - 57, w, 1.1, { color: C(GOLD) });
          center('230500, Qaraqalpaqstan Respublikası, Kegeyli qalası, Kegeyli Gúzarı, 9-úy', y - 69, 9, R, grey, x, w); center('Tel.: +998 90 654 33 98   |   ixm013@piima.uz   |   www.kegeyliqm.uz', y - 80, 9, R, grey, x, w);
          box(X, y - 91, TW, 2.2, { color: navy }); box(X, y - 94, TW, 0.7, { color: navy }); y -= 98;
        } else if (k.bar) { need(24); y -= 18; put(k.bar[0], X, y); center(k.bar[1], y, S, R, ink); put(k.bar[2], XR - wid(k.bar[2], R, S), y); y -= 6; }
        else if (k.h1) { need(32); y -= 26; spaced(k.h1, y, 20, B, navy, 5); y -= 4; }
        else if (k.mid) { need(22); y -= 16; if (k.navy) spaced(k.mid, y, S, B, navy, 2); else center(k.mid, y, 13, B, ink); y -= 7; }
        else if (k.item) { need(16); const y0 = y, p0 = pg; text(k.item, { x: X + 21, w: TW - 21 }); p0.drawText(k.n + '.', { x: X, y: y0 - S * 1.2, size: S, font: B, color: navy }); }
        else if (k.p) text(k.p, { first: k.indent ? 28 : 0, lh: k.loose ? 1.65 : 1.2, after: k.loose ? 6 : 4 });
        else if (k.right) text(k.right, { x: X + 235, w: TW - 235, size: k.small ? 9 : S, just: false, color: k.small ? grey : ink });
        else if (k.left) { need(k.rest || 50); y -= 14; put(k.left, X, y, S, B, navy); y -= 6; }
        else if (k.gap) y -= k.gap;
        else if (k.table) table(k.table);
        else if (k.sign) { need(52); y -= 26; put(k.sign[0], X, y, S, B); put(k.sign[1], XR - wid(k.sign[1], B, S), y, S, B); box(X + TW * .33, y - 3, TW * .32, 0.8, { color: ink }); center('(qolı)', y - 13, 9, R, grey, X + TW * .33, TW * .32); put('M.O.', X, y - 14, 10, R, grey); y -= 17; }
        else if (k.qr) {
          const h = 50; if (y - h < 20) add();   // the box stands at the foot of the last page
          const y0 = 20, m = QR.matrix(URLV + k.qr.code, 'M'), n = m.length, c = h / n;
          for (let r = 0; r < n; r++) for (let q = 0; q < n; q++) if (m[r][q]) box(X + q * c, y0 + (n - 1 - r) * c, c + .05, c + .05, { color: ink });
          put('Buyrıqtı tekseriw', X + h + 10, y0 + 39, 9.5, B, navy); put('QR kodtı skanerleń yamasa kegeyliqm.uz/verify/order betinde kodtı jazıń.', X + h + 10, y0 + 26, 9, R, grey);
          put(`Kod: ${fmtCode(k.qr.code)}`, X + h + 10, y0 + 13, 9.5, B, ink); put(`Buyrıq № ${k.qr.no}, ${k.qr.date}`, X + h + 10, y0 + 1, 9, R, grey);
        }
      }
    }
    return doc.save();
  }

  /* ---------- Word ---------- */
  const x = (s) => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const wr = (rs, { size = 12, color = '', bold = false, sp = 0 } = {}) => runs(rs).map(r => `<w:r><w:rPr>${r.b || bold ? '<w:b/>' : ''}${color ? `<w:color w:val="${color}"/>` : ''}${sp ? `<w:spacing w:val="${sp}"/>` : ''}<w:sz w:val="${size * 2}"/><w:szCs w:val="${size * 2}"/></w:rPr>${
    String(r.t).split('\t').map((t, i) => `${i ? '<w:tab/>' : ''}<w:t xml:space="preserve">${x(t)}</w:t>`).join('')}</w:r>`).join('');
  const wp = (inner, { j = 'left', before = 0, after = 60, line = 252, ind = '', bdr = '', tabs = '', keep = false, brk = false } = {}) =>
    `<w:p><w:pPr>${keep ? '<w:keepNext/>' : ''}${brk ? '<w:pageBreakBefore/>' : ''}${bdr}${tabs}<w:spacing w:before="${before}" w:after="${after}" w:line="${line}" w:lineRule="auto"/>${ind}<w:jc w:val="${j}"/></w:pPr>${inner}</w:p>`;
  const pic = (rid, name, cm, id) => { const e = Math.round(cm * 360000); return `<w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="${e}" cy="${e}"/><wp:docPr id="${id}" name="${name}" descr="${name}"/><a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:nvPicPr><pic:cNvPr id="${id}" name="${name}"/><pic:cNvPicPr/></pic:nvPicPr><pic:blipFill><a:blip r:embed="${rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill><pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="${e}" cy="${e}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r>`; };
  const TWX = 9637;
  const side = (n, o) => ['top', 'left', 'bottom', 'right'].map(s => { const v = o[s] ?? o.all; return `<w:${s} ${v ? `w:val="single" w:sz="${v.sz || 4}" w:space="0" w:color="${v.c}"` : 'w:val="nil"'}/>`; }).join('');
  const tc = (w, inner, { b: bd = {}, fill = '' } = {}) => `<w:tc><w:tcPr><w:tcW w:w="${w}" w:type="dxa"/><w:tcBorders>${side(0, bd)}</w:tcBorders>${fill ? `<w:shd w:val="clear" w:color="auto" w:fill="${fill}"/>` : ''}<w:vAlign w:val="center"/></w:tcPr>${inner}</w:tc>`;
  const tbl = (ws, rows, mar = 90) => `<w:tbl><w:tblPr><w:tblW w:w="${ws.reduce((a, c) => a + c, 0)}" w:type="dxa"/><w:tblLayout w:type="fixed"/><w:tblCellMar><w:left w:w="${mar}" w:type="dxa"/><w:right w:w="${mar}" w:type="dxa"/></w:tblCellMar></w:tblPr><w:tblGrid>${ws.map(w => `<w:gridCol w:w="${w}"/>`).join('')}</w:tblGrid>${rows.join('')}</w:tbl>`;
  const tr = (cells, h = 0, hd = false) => `<w:tr><w:trPr><w:cantSplit/>${h ? `<w:trHeight w:val="${h}"/>` : ''}${hd ? '<w:tblHeader/>' : ''}</w:trPr>${cells.join('')}</w:tr>`;
  // an empty line of an exact height in points (Word needs a paragraph between two tables)
  const gap = (pt, keep = false) => `<w:p><w:pPr>${keep ? '<w:keepNext/>' : ''}<w:spacing w:before="0" w:after="0" w:line="${Math.round(pt * 20)}" w:lineRule="exact"/><w:rPr><w:sz w:val="2"/></w:rPr></w:pPr></w:p>`;
  const thin = gap(5);
  function qrPng(code) {
    const m = QR.matrix(URLV + code, 'M'), k = 10, q = 2, n = (m.length + 2 * q) * k, c = document.createElement('canvas'); c.width = c.height = n;
    const g = c.getContext('2d'); g.fillStyle = '#fff'; g.fillRect(0, 0, n, n); g.fillStyle = '#000';
    m.forEach((r, i) => r.forEach((v, j) => v && g.fillRect((j + q) * k, (i + q) * k, k, k)));
    return Uint8Array.from(atob(c.toDataURL('image/png').split(',')[1]), ch => ch.charCodeAt(0));
  }
  async function toWord(docs, title) {
    const images = {}, out = []; let pid = 1;
    for (const [di, blocks] of docs.entries()) {
      let brk = di > 0;
      for (const k of blocks) {
        const br = brk; brk = false;
        if (k.head) {
          if (!images.rIdL) images.rIdL = new Uint8Array(await (await fetch('/files/logo/kegeyli-logo-512.png')).arrayBuffer());
          const m = { j: 'center', after: 0, line: 240 };
          out.push(tbl([1900, 7737], [tr([tc(1900, wp(pic('rIdL', 'Logo', 2.9, pid++), { after: 0, line: 240 })), tc(7737, wp(wr('QARAQALPAQSTAN RESPUBLIKASÍ', { size: 10, color: GREY, sp: 40 }), m) + wp(wr('KEGEYLI RAYONÍ', { size: 17, color: NAVY, bold: true, sp: 16 }), m)
            + wp(wr('QÁNIGELESTIRILGEN MEKTEBI', { size: 17, color: NAVY, bold: true, sp: 16 }), { ...m, after: 80, bdr: `<w:pBdr><w:bottom w:val="single" w:sz="8" w:space="4" w:color="${GOLD}"/></w:pBdr>` })
            + wp(wr('230500, Qaraqalpaqstan Respublikası, Kegeyli qalası, Kegeyli Gúzarı, 9-úy', { size: 9, color: GREY }), m) + wp(wr('Tel.: +998 90 654 33 98   |   ixm013@piima.uz   |   www.kegeyliqm.uz', { size: 9, color: GREY }), m))])], 0),
            wp('', { after: 120, line: 80, bdr: `<w:pBdr><w:bottom w:val="thickThinSmallGap" w:sz="18" w:space="1" w:color="${NAVY}"/></w:pBdr>` }));
        } else if (k.bar) out.push(wp(wr(`${k.bar[0]}\t${k.bar[1]}\t${k.bar[2]}`), { tabs: `<w:tabs><w:tab w:val="center" w:pos="${Math.round(TWX / 2)}"/><w:tab w:val="right" w:pos="${TWX}"/></w:tabs>` }));
        else if (k.h1) out.push(wp(wr(k.h1, { size: 20, bold: true, color: NAVY, sp: 100 }), { j: 'center', before: 160, after: 40, keep: true }));
        else if (k.mid) out.push(wp(wr(k.mid, { size: k.navy ? 12 : 13, bold: true, color: k.navy ? NAVY : '', sp: k.navy ? 40 : 0 }), { j: 'center', before: 40, after: 100, keep: true }));
        else if (k.item) out.push(wp(wr({ t: `${k.n}.\t`, b: true }, { color: NAVY }) + wr(k.item), { j: 'both', ind: '<w:ind w:left="425" w:hanging="425"/>', tabs: '<w:tabs><w:tab w:val="left" w:pos="425"/></w:tabs>' }));
        else if (k.p) out.push(wp(wr(k.p), { j: 'both', ind: k.indent ? '<w:ind w:firstLine="567"/>' : '', line: k.loose ? 340 : 252, after: k.loose ? 100 : 60 }));
        else if (k.right) out.push(wp(wr(k.right, { size: k.small ? 9 : 12, color: k.small ? GREY : '' }), { ind: '<w:ind w:left="4700"/>', brk: br }));
        else if (k.left) out.push(wp(wr(k.left, { bold: true, color: NAVY }), { before: 120, after: 70, keep: true }));
        else if (k.gap) out.push(gap(k.gap));
        else if (k.table) {
          const ws = k.table.w.map(p => Math.round(p / 100 * TWX)), ln = { all: { c: LINE } };
          out.push(tbl(ws, [tr(k.table.head.map((t, i) => tc(ws[i], wp(wr(t, { size: 10.5, bold: true, color: 'FFFFFF' }), { j: 'center', after: 10, before: 10, line: 240, keep: !!k.table.keep }), { b: ln, fill: NAVY })), 0, true),
            ...k.table.rows.map(r => tr(r.map((t, i) => tc(ws[i], wp(wr(t, { size: 10.5 }), { j: i ? 'left' : 'center', after: 0, line: 240, keep: !!k.table.keep }), { b: ln })), 380))]), k.table.keep ? '' : thin);
        } else if (k.sign) out.push(gap(16), tbl([3100, 3337, 3200], [tr([tc(3100, wp(wr(k.sign[0], { bold: true }), { after: 0 })), tc(3337, wp('', { after: 0 }), { b: { bottom: { c: '000000', sz: 6 } } }), tc(3200, wp(wr(k.sign[1], { bold: true }), { j: 'right', after: 0 }))]),
          tr([tc(3100, wp(wr('M.O.', { size: 10, color: GREY }), { after: 0 })), tc(3337, wp(wr('(qolı)', { size: 9, color: GREY }), { j: 'center', after: 0 })), tc(3200, wp('', { after: 0 }))])], 0), thin);
        else if (k.qr) { images.rIdQ = qrPng(k.qr.code); const m = { after: 0, line: 240 };
          out.push(gap(10, true), tbl([1300, 8337], [tr([tc(1300, wp(pic('rIdQ', 'QR', 1.8, pid++), { ...m })), tc(8337, wp(wr('Buyrıqtı tekseriw', { size: 9.5, bold: true, color: NAVY }), m) + wp(wr('QR kodtı skanerleń yamasa kegeyliqm.uz/verify/order betinde kodtı jazıń.', { size: 9, color: GREY }), m)
            + wp(wr(`Kod: ${fmtCode(k.qr.code)}`, { size: 9.5, bold: true }), m) + wp(wr(`Buyrıq № ${k.qr.no}, ${k.qr.date}`, { size: 9, color: GREY }), m))])], 0), thin); }
      }
    }
    return makeDocx({ size: 12, title, images, margins: { top: 700, bottom: 560 }, blocks: out.map(xml => ({ xml })) });
  }
  return { order, application, toPdf, toWord, fmtCode, dmy, init, from, day, URLV };
})();
if (typeof module !== 'undefined') module.exports = ORD;
