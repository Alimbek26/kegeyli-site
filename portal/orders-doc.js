// Orders on paper (orders.html, sql/103 and 105): the orders and the parents' applications, always in Karakalpak, as PDF and as Word.
// Letterhead (17 Dec 2026, agreed with the owner): state emblem in the middle (at most 20 mm), Uzbek left, Karakalpak right, no school logo beside it
// (the school may use the emblem: Cabinet decision 233, item 2). Margins 30/15/20/20 mm, Times 12, line spacing 1.2 (office-work handbook).
// One list of blocks (order(), textOrder(), application()) is drawn twice: toPdf() (pdf-lib + fontkit + Liberation Serif) and toWord() (docx-write.js),
// so both say the same. Pages are A4; the QR box (qr.js) opens kegeyliqm.uz/verify/order/?c=CODE.
// Used by orders.js: ORD.order(o, opt), ORD.application(o, pupil, parents), ORD.toPdf(blocks, title), ORD.toWord(blocks, title).
const ORD = (() => {
  const PDFLIB = 'https://cdn.jsdelivr.net/npm/pdf-lib@1.17.1/+esm', FONTKIT = 'https://cdn.jsdelivr.net/npm/@pdf-lib/fontkit@1.1.1/+esm';
  const FD = '/files/fonts/liberation-serif/LiberationSerif-', URLV = 'https://kegeyliqm.uz/verify/order/?c=';
  const NAVY = '1F3864', GREY = '4A4E5F', LINE = 'B9BDD2';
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
  // F.U.Nizamatdinova: for the signature, with the patronymic when the record has it
  const sig = (n) => { const a = init(n), p = String(n || '').trim().split(/\s+/).find(x => /(ovich|evich|ovna|evna)$/i.test(x)); return p && a.includes(NB) ? `${a.split(NB)[0]}${p[0]}.${a.split(NB)[1]}` : a.replace(NB, ''); };
  const HEAD = [[['O‘ZBEKISTON RESPUBLIKASI', 'TA’LIM VA ILM-FAN VAZIRLIGI', 'HUZURIDAGI IXTISOSLASHTIRILGAN', 'TA’LIM MUASSASALARI AGENTLIGI', 'TIZIMIDAGI'], ['KEGEYLI TUMANI', 'IXTISOSLASHTIRILGAN MAKTABI']],
    [['ÓZBEKSTAN RESPUBLIKASÍ', 'BILIMLENDIRIW HÁM ILIM-PÁN', 'MINISTRLIGI JANÍNDAǴÍ', 'QÁNIGELESTIRILGEN BILIMLENDIRIW', 'MÁKEMELERI AGENTLIGINE QARASLÍ'], ['KEGEYLI RAYONÍ', 'QÁNIGELESTIRILGEN MEKTEBI']]];
  const ADDR = ['230500, Qaraqalpaqstan Respublikası, Kegeyli rayonı, Kegeyli gúzarı kóshesi, 9-úy', 'Tel.: +998 90 654 33 98   |   E-mail: ixm013@piima.uz   |   Veb-sayt: www.kegeyliqm.uz'], EMBLEM = '/files/gerb/gerb-uz.png';
  const SIGN = ['Kegeyli rayonı qánigelestirilgen', 'mektebiniń direktorı'];
  const HAND = '(qolı)';
  // the words beside the QR code: an order has these, another paper (spravka-doc.js) brings its own: { url, h, p, ref }
  const qrText = (q) => ({ url: URLV, h: 'Buyrıqtı tekseriw', p: 'QR kodtı skanerleń yamasa kegeyliqm.uz/verify/order betinde kodtı jazıń.', ref: `Buyrıq № ${q.no}, ${q.date}`, ...q });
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
    return [{ head: 1, tight: 1 }, { h1: 'BUYRÍQ' }, { bar: [dmy(o.date), `№ ${o.no}`, 'Kegeyli rayonı'] }, { mid: `${many ? 'Oqıwshılardı' : 'Oqıwshını'} parallel klasqa ótkeriw haqqında`, bold: 1 },
      { p: [`Xalıq bilimlendiriw ministriniń 2015-jıl 2-iyundaǵı 13-mh-sanlı buyrıǵı menen tastıyıqlanǵan (dizim №${NB}2684, 2015-jıl 17-iyun) «Oqıwshılardı klastan klasqa hám bir ulıwma orta bilim beriw mákemesinen basqasına ótkeriw tártibi haqqında»ǵı Rejeniń 7–10-bántlerine muwapıq, ata-ananıń arzası tiykarında hám jańa klastaǵı oqıwshılar sanı 24 ten aspaytuǵının (Ministrler Kabinetiniń 2022-jıl 5-maydaǵı 233-sanlı qararı menen tastıyıqlanǵan Rejeniń 28-bánti) esapqa alıp`], indent: 1 },
      { mid: 'BUYÍRAMAN:', bold: 1, navy: 1 }, { item: items[0], n: 1 },
      { table: { w: [5, 41, 16, 16, 22], head: ['№', 'Oqıwshınıń F.A.Á.', done ? 'Burınǵı klası' : 'Házirgi klası', 'Jańa klası', 'Ótkeriw sánesi'], rows: ps.map((p, i) => [i + 1 + '', p.name, p.from, to, dmy(o.effective)]) } },
      ...items.slice(1).map((r, i) => ({ item: r, n: i + 2 })),
      { p: [b('Tiykar: '), `${many ? 'ata-analardıń (nızamlı wákilleriniń)' : 'ata-ananıń (nızamlı wákiliniń)'} ${applied} sánedegi ${many ? 'arzaları' : 'arzası'}.`] },
      { sign: opt.sign || opt.director || '' }, { left: 'Buyrıq penen tanıstı:', rest: 42 + 17 * ack.length },   // rest: the list and the QR box stay together, also when there are many pupils
      { table: { w: [5, 42, 25, 17, 11], head: ['№', 'Lawazımı', 'Atı, familiyası', 'Qolı', 'Sáne'], rows: ack.map((r, i) => [i + 1 + '', r[0], r[1], '', '']), keep: 1 } },
      { qr: { code: o.code, no: o.no, date: dmy(o.date) } }];
  }
  // every other kind (sql/105): the words come from the order itself; without a number it is a draft print (no QR code)
  function textOrder(o, opt = {}) {
    const d = o.data, out = [{ head: 1 }, { h1: 'BUYRÍQ' }, { bar: [o.date ? dmy(o.date) : '____.____.20___', `№ ${o.no || '______'}`, 'Kegeyli rayonı'] }, { mid: d.title, bold: 1 }];
    const para = (t) => String(t).split(/[\n\v\u2028]/).map(x => x.trim()).filter(Boolean);
    const tab = d.rows?.length ? [{ table: { w: [6, ...(d.widths || d.head.map(() => 100 / d.head.length)).map(w => w * .94)], head: ['№', ...d.head], rows: d.rows.map((r, i) => [i + 1 + '', ...r]) } }] : [];
    if (d.intro) para(d.intro).forEach((t, i, a) => out.push({ p: [i === a.length - 1 ? t.replace(/[\s,;:.]+$/, '') + ',' : t], indent: 1 }));
    out.push({ mid: 'BUYÍRAMAN:', bold: 1, navy: 1 });
    // the table stands under the point that speaks of it ("tómende / tómendegi"), else after the last point
    const at = Math.max(0, d.points.findIndex(t => /tómende/i.test(t))), last = d.points.some(t => /tómende/i.test(t)) ? at : d.points.length - 1;
    d.points.forEach((t, i) => { const [a, ...more] = para(t); out.push({ item: [a], n: i + 1 }); more.forEach(m => { const x = m.replace(/^[-–—•]\s*/, ''); out.push(x === m ? { p: [m] } : { dash: [x] }); }); if (i === last) out.push(...tab); });
    if (d.basis) para(d.basis).forEach((t, i) => out.push({ p: i ? [t] : [b('Tiykar: '), t], top: !i }));   // one block a line: a line break inside a block spoils the PDF
    out.push({ sign: opt.sign || '' });
    if (d.ack?.length) out.push({ left: 'Buyrıq penen tanıstı:', rest: Math.min(420, 60 + 21 * d.ack.length) },
      { table: { w: [5, 42, 25, 17, 11], head: ['№', 'Lawazımı', 'Atı, familiyası', 'Qolı', 'Sáne'], rows: d.ack.map((r, i) => [i + 1 + '', r[0], init(r[1]), '', '']), keep: 1 } });
    out.push(o.no && o.code ? { qr: { code: o.code, no: o.no, date: dmy(o.date) } } : { foot: 'JOBA: nomer berilmegen, kúshke iye emes' });
    return out;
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
    const [lib, fk, r, bo, logo] = await Promise.all([import(PDFLIB), import(FONTKIT), get(FD + 'Regular.ttf'), get(FD + 'Bold.ttf'), get(EMBLEM)]);
    return (_t = { lib, fk: fk.default || fk, r, b: bo, logo });
  }
  const runs = (x) => (Array.isArray(x) ? x : [x]).map(y => (typeof y === 'string' ? { t: y } : y));
  async function toPdf(docs, title) {   // docs = one list of blocks per paper, each starts on a new page
    const T = await tools(), doc = await T.lib.PDFDocument.create();
    doc.registerFontkit(T.fk); doc.setTitle(title); doc.setAuthor('Kegeyli rayonı qánigelestirilgen mektebi'); doc.setCreator('Kegeyli QM portal'); doc.setProducer('Kegeyli QM portal'); doc.setLanguage('kaa');
    const R = await doc.embedFont(T.r, { subset: true }), B = await doc.embedFont(T.b, { subset: true }), logo = await doc.embedPng(T.logo);
    const C = (h) => T.lib.rgb(...[0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16) / 255)), ink = C('000000'), navy = C(NAVY), grey = C(GREY);
    const W = 595.28, H = 841.89, X = 85, XR = W - 42.5, TW = XR - X, LOW = 57, S = 12;
    let pg, y, LH = 1.38;   // 1.2 lines in Word = 1.38 of the letter size; a class transfer is set at single spacing to stay on one page
    const add = () => { pg = doc.addPage([W, H]); y = H - 57; }, need = (h) => { if (y - h < LOW) add(); };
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
    function text(rs, { x = X, w = TW, size = S, lh = LH, first = 0, just = true, after = 4, color = ink } = {}) {
      const { out, sp, ww } = wrap(rs, w, size, first);
      out.forEach((l, i) => { need(size * lh); y -= size * lh; const extra = just && !l.last && l.ws.length > 1 ? (w - l.w) / (l.ws.length - 1) : 0; let cx = x + (i ? 0 : first);
        l.ws.forEach(wd => { wd.forEach(p => { put(p.t, cx, y, size, p.f, color); cx += wid(p.t, p.f, size); }); cx += sp + extra; }); });
      y -= after;
    }
    function table({ w, head, rows }) {
      const cols = w.map(p => p / 100 * TW), size = 10.5, pad = 5, line = { borderColor: C(LINE), borderWidth: 0.6 };
      const row = (cells, hd, again) => { const ls = cells.map((t, i) => wrap([{ t: String(t || ' '), b: hd }], cols[i] - 2 * pad, size).out), h = Math.max(hd || LH < 1.3 ? 17 : 20.5, Math.max(...ls.map(l => l.length)) * size * 1.12 + (LH < 1.3 ? 5 : 8));
        if (y - h < LOW) { add(); if (!hd && !again) row(head, true); } let cx = X; y -= h;
        cells.forEach((t, i) => { box(cx, y, cols[i], h, hd ? { color: navy, ...line } : line); const n = ls[i].length;
          ls[i].forEach((l, k) => { const s = l.ws.map(q => q.map(p => p.t).join('')).join(' '), f = hd ? B : R, tx = hd || !i ? cx + (cols[i] - wid(s, f, size)) / 2 : cx + pad; put(s, tx, y + h / 2 + (n / 2 - k - 1) * size * 1.12 + 3, size, f, hd ? C('FFFFFF') : ink); }); cx += cols[i]; }); };
      row(head, true); rows.forEach(r => row(r)); y -= 5;
    }
    for (const blocks of docs) {
      add();
      for (const k of blocks) {
        if (k.head) {
          LH = k.tight ? 1.17 : 1.38; if (k.tight) y += 14.5;   // a class transfer: single spacing and 15 mm at the top, so that two pupils fit one page
          const iw = 54.8, ih = 56.3, cw = (TW - 70) / 2;   // the emblem: 19.3 x 19.9 mm
          pg.drawImage(logo, { x: X + (TW - iw) / 2, y: y - ih, width: iw, height: ih });
          HEAD.forEach(([small, big], i) => { const x = i ? XR - cw : X; let yy = y - 8; small.forEach(t => { center(t, yy, 10, R, navy, x, cw); yy -= 11.5; }); yy -= 3; big.forEach(t => { center(t, yy, 11, B, navy, x, cw); yy -= 12.6; }); });
          box(X, y - 90, TW, 0.7, { color: navy }); box(X, y - 93, TW, 1.8, { color: navy });
          center(ADDR[0], y - 105, 10, R, ink); center(ADDR[1], y - 116.5, 10, R, ink); y -= 120;
        } else if (k.bar) { need(24); y -= 18; put(k.bar[0], X, y); center(k.bar[1], y, S, R, ink); put(k.bar[2], XR - wid(k.bar[2], R, S), y); y -= 6; }
        else if (k.h1) { need(32); y -= 26; spaced(k.h1, y, 16, B, ink, 3); y -= 4; }
        else if (k.mid) { if (k.navy) { need(40); y -= 16; center(k.mid, y, S, B, ink); y -= 5; } else { const ls = wrap([b(k.mid)], TW - 40, S).out; need(ls.length * 16 + 30); y -= 6; ls.forEach(l => { y -= 15; center(l.ws.map(q => q.map(p => p.t).join('')).join(' '), y, S, B, ink); }); y -= 7; } }
        else if (k.dash) { need(S * LH); const y0 = y, p0 = pg; text(k.dash, { x: X + 39, w: TW - 39 }); p0.drawText('–', { x: X + 25, y: y0 - S * LH, size: S, font: R, color: ink }); }
        else if (k.foot) center(k.foot, 30, 9, R, grey);
        else if (k.item) { need(S * LH); const y0 = y, p0 = pg; text(k.item, { x: X + 21, w: TW - 21 }); p0.drawText(k.n + '.', { x: X, y: y0 - S * LH, size: S, font: R, color: ink }); }
        else if (k.p) { if (k.top) y -= 4; text(k.p, { first: k.indent ? 35.4 : 0, lh: k.loose ? 1.65 : LH, after: k.loose ? 6 : 4 }); }
        else if (k.right) text(k.right, { x: X + 235, w: TW - 235, size: k.small ? 9 : S, just: false, color: k.small ? grey : ink });
        else if (k.left) { need(k.rest || 50); y -= 14; put(k.left, X, y, S, B, ink); y -= 6; }
        else if (k.gap) y -= k.gap;
        else if (k.table) table(k.table);
        else if (k.sign) { need(62); y -= 22; const [l1, l2] = k.lines || SIGN; put(l1, X, y, S, B); y -= 14; put(l2, X, y, S, B); put(k.sign, XR - wid(k.sign, B, S), y, S, B); box(X + TW * .43, y - 3, TW * .27, 0.8, { color: ink }); center(k.hand || HAND, y - 12, 9, R, grey, X + TW * .43, TW * .27); put('M.O.', X, y - 13, 10, R, grey); y -= 16; }
        else if (k.qr) {
          const h = 46; if (y - h < 26) add();   // the box stands at the foot of the last page
          const q0 = qrText(k.qr), y0 = 23, m = QR.matrix(q0.url + q0.code, 'M'), n = m.length, c = h / n;
          for (let r = 0; r < n; r++) for (let q = 0; q < n; q++) if (m[r][q]) box(X + q * c, y0 + (n - 1 - r) * c, c + .05, c + .05, { color: ink });
          put(q0.h, X + h + 10, y0 + 36, 9.5, B, navy); put(q0.p, X + h + 10, y0 + 24, 9, R, grey);
          put(`Kod: ${fmtCode(k.qr.code)}`, X + h + 10, y0 + 12, 9.5, B, ink); put(q0.ref, X + h + 10, y0 + 1, 9, R, grey);
        }
      }
    }
    return doc.save();
  }

  /* ---------- Word ---------- */
  const x = (s) => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c])).replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/g, '');   // a control character (pasted text) makes Word refuse the file
  let LHW = 288;   // 1.2 lines; 252 for a class transfer
  const wr = (rs, { size = 12, color = '', bold = false, sp = 0 } = {}) => runs(rs).map(r => `<w:r><w:rPr>${r.b || bold ? '<w:b/>' : ''}${color ? `<w:color w:val="${color}"/>` : ''}${sp ? `<w:spacing w:val="${sp}"/>` : ''}<w:sz w:val="${size * 2}"/><w:szCs w:val="${size * 2}"/></w:rPr>${
    String(r.t).split('\t').map((t, i) => `${i ? '<w:tab/>' : ''}<w:t xml:space="preserve">${x(t)}</w:t>`).join('')}</w:r>`).join('');
  const wp = (inner, { j = 'left', before = 0, after = 60, line = LHW, ind = '', bdr = '', tabs = '', keep = false, brk = false } = {}) =>
    `<w:p><w:pPr>${keep ? '<w:keepNext/>' : ''}${brk ? '<w:pageBreakBefore/>' : ''}${bdr}${tabs}<w:spacing w:before="${before}" w:after="${after}" w:line="${line}" w:lineRule="auto"/>${ind}<w:jc w:val="${j}"/></w:pPr>${inner}</w:p>`;
  const pic = (rid, name, cm, id, hcm = cm) => { const e = Math.round(cm * 360000), eh = Math.round(hcm * 360000); return `<w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="${e}" cy="${eh}"/><wp:docPr id="${id}" name="${name}" descr="${name}"/><a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:nvPicPr><pic:cNvPr id="${id}" name="${name}"/><pic:cNvPicPr/></pic:nvPicPr><pic:blipFill><a:blip r:embed="${rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill><pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="${e}" cy="${eh}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r>`; };
  const TWX = 9355;
  const side = (n, o) => ['top', 'left', 'bottom', 'right'].map(s => { const v = o[s] ?? o.all; return `<w:${s} ${v ? `w:val="single" w:sz="${v.sz || 4}" w:space="0" w:color="${v.c}"` : 'w:val="nil"'}/>`; }).join('');
  const tc = (w, inner, { b: bd = {}, fill = '' } = {}) => `<w:tc><w:tcPr><w:tcW w:w="${w}" w:type="dxa"/><w:tcBorders>${side(0, bd)}</w:tcBorders>${fill ? `<w:shd w:val="clear" w:color="auto" w:fill="${fill}"/>` : ''}<w:vAlign w:val="center"/></w:tcPr>${inner}</w:tc>`;
  const tbl = (ws, rows, mar = 90) => `<w:tbl><w:tblPr><w:tblW w:w="${ws.reduce((a, c) => a + c, 0)}" w:type="dxa"/><w:tblLayout w:type="fixed"/><w:tblCellMar><w:left w:w="${mar}" w:type="dxa"/><w:right w:w="${mar}" w:type="dxa"/></w:tblCellMar></w:tblPr><w:tblGrid>${ws.map(w => `<w:gridCol w:w="${w}"/>`).join('')}</w:tblGrid>${rows.join('')}</w:tbl>`;
  const tr = (cells, h = 0, hd = false) => `<w:tr><w:trPr><w:cantSplit/>${h ? `<w:trHeight w:val="${h}"/>` : ''}${hd ? '<w:tblHeader/>' : ''}</w:trPr>${cells.join('')}</w:tr>`;
  // an empty line of an exact height in points (Word needs a paragraph between two tables)
  const gap = (pt, keep = false) => `<w:p><w:pPr>${keep ? '<w:keepNext/>' : ''}<w:spacing w:before="0" w:after="0" w:line="${Math.round(pt * 20)}" w:lineRule="exact"/><w:rPr><w:sz w:val="2"/></w:rPr></w:pPr></w:p>`;
  const thin = gap(5);
  function qrPng(link) {
    const m = QR.matrix(link, 'M'), k = 10, q = 2, n = (m.length + 2 * q) * k, c = document.createElement('canvas'); c.width = c.height = n;
    const g = c.getContext('2d'); g.fillStyle = '#fff'; g.fillRect(0, 0, n, n); g.fillStyle = '#000';
    m.forEach((r, i) => r.forEach((v, j) => v && g.fillRect((j + q) * k, (i + q) * k, k, k)));
    return Uint8Array.from(atob(c.toDataURL('image/png').split(',')[1]), ch => ch.charCodeAt(0));
  }
  async function toWord(docs, title) {
    const images = {}, out = []; let pid = 1, foot = null;   // the QR box is the page footer, so it never jumps to a page of its own
    for (const [di, blocks] of docs.entries()) {
      let brk = di > 0;
      for (const k of blocks) {
        const br = brk; brk = false;
        if (k.head) {
          LHW = k.tight ? 252 : 288;
          if (!images.rIdL) images.rIdL = new Uint8Array(await (await fetch(EMBLEM)).arrayBuffer());
          const m = { j: 'center', after: 0, line: 240 }, col = ([small, big]) => small.map((t, i) => wp(wr(t, { size: 10, color: NAVY }), { ...m, after: i === small.length - 1 ? 60 : 0 })).join('') + big.map(t => wp(wr(t, { size: 11, color: NAVY, bold: true }), m)).join('');
          out.push(tbl([3977, 1401, 3977], [tr([tc(3977, col(HEAD[0])), tc(1401, wp(pic('rIdL', 'Gerb', 1.93, pid++, 1.985), m)), tc(3977, col(HEAD[1]))]).replace(/<w:vAlign w:val="center"\/>/g, '<w:vAlign w:val="top"/>')], 40),
            wp('', { after: 60, line: 80, bdr: `<w:pBdr><w:bottom w:val="thinThickSmallGap" w:sz="18" w:space="1" w:color="${NAVY}"/></w:pBdr>` }), ...ADDR.map(t => wp(wr(t, { size: 10 }), m)));
        } else if (k.bar) out.push(wp(wr(`${k.bar[0]}\t${k.bar[1]}\t${k.bar[2]}`), { tabs: `<w:tabs><w:tab w:val="center" w:pos="${Math.round(TWX / 2)}"/><w:tab w:val="right" w:pos="${TWX}"/></w:tabs>` }));
        else if (k.h1) out.push(wp(wr(k.h1, { size: 16, bold: true, sp: 60 }), { j: 'center', before: LHW === 252 ? 120 : 200, after: 80, keep: true }));
        else if (k.mid) out.push(wp(wr(k.mid, { size: 12, bold: true }), { j: 'center', before: k.navy ? 40 : 120, after: 100, keep: true }));
        else if (k.dash) out.push(wp(wr(`–\t`) + wr(k.dash), { j: 'both', ind: '<w:ind w:left="780" w:hanging="280"/>', tabs: '<w:tabs><w:tab w:val="left" w:pos="780"/></w:tabs>' }));
        else if (k.foot) out.push(wp(wr(k.foot, { size: 9, color: GREY }), { j: 'center', before: 240 }));
        else if (k.item) out.push(wp(wr(`${k.n}.\t`) + wr(k.item), { j: 'both', ind: '<w:ind w:left="425" w:hanging="425"/>', tabs: '<w:tabs><w:tab w:val="left" w:pos="425"/></w:tabs>' }));
        else if (k.p) out.push(wp(wr(k.p), { j: 'both', ind: k.indent ? '<w:ind w:firstLine="709"/>' : '', line: k.loose ? 340 : LHW, before: k.top ? 120 : 0, after: k.loose ? 100 : 60 }));
        else if (k.right) out.push(wp(wr(k.right, { size: k.small ? 9 : 12, color: k.small ? GREY : '' }), { ind: '<w:ind w:left="4500"/>', brk: br }));
        else if (k.left) out.push(wp(wr(k.left, { bold: true }), { before: LHW === 252 ? 0 : 120, after: 50, keep: true, line: 240 }));
        else if (k.gap) out.push(gap(k.gap));
        else if (k.table) {
          const ws = k.table.w.map(p => Math.round(p / 100 * TWX)), ln = { all: { c: LINE } };
          out.push(tbl(ws, [tr(k.table.head.map((t, i) => tc(ws[i], wp(wr(t, { size: 10.5, bold: true, color: 'FFFFFF' }), { j: 'center', after: 10, before: 10, line: 240, keep: !!k.table.keep }), { b: ln, fill: NAVY })), 0, true),
            ...k.table.rows.map(r => tr(r.map((t, i) => tc(ws[i], wp(wr(t, { size: 10.5 }), { j: i ? 'left' : 'center', after: 0, line: 240, keep: !!k.table.keep }), { b: ln })), LHW === 252 ? 320 : 380))]), k.table.keep ? '' : thin);
        } else if (k.sign) out.push(gap(LHW === 252 ? 5 : 16), tbl([4100, 2555, 2700], [tr([tc(4100, (k.lines || SIGN).map(t => wp(wr(t, { bold: true }), { after: 0, line: 240, keep: true })).join('')), tc(2555, wp('', { after: 0 }), { b: { bottom: { c: '000000', sz: 6 } } }), tc(2700, wp(wr(k.sign, { bold: true }), { j: 'right', after: 0, line: 240 }))]).replace(/<w:vAlign w:val="center"\/>/g, '<w:vAlign w:val="bottom"/>'),
          tr([tc(4100, wp(wr('M.O.', { size: 10, color: GREY }), { after: 0 })), tc(2555, wp(wr(k.hand || HAND, { size: 9, color: GREY }), { j: 'center', after: 0 })), tc(2700, wp('', { after: 0 }))])], 0), thin);
        else if (k.qr) { const q0 = qrText(k.qr); images.rIdQ = qrPng(q0.url + q0.code); const m = { after: 0, line: 240 };
          foot = (tbl([1300, 8055], [tr([tc(1300, wp(pic('rIdQ', 'QR', 1.65, pid++), { ...m })), tc(8055, wp(wr(q0.h, { size: 9.5, bold: true, color: NAVY }), m) + wp(wr(q0.p, { size: 9, color: GREY }), m)
            + wp(wr(`Kod: ${fmtCode(k.qr.code)}`, { size: 9.5, bold: true }), m) + wp(wr(q0.ref, { size: 9, color: GREY }), m))])], 0) + gap(1)); }
      }
    }
    return makeDocx({ size: 12, title, images, margins: { top: docs.some(d => d[0].tight) ? 850 : 1134, bottom: 1134, left: 1701, right: 850 }, footer: foot, blocks: out.map(xml => ({ xml })) });
  }
  return { order, textOrder, application, sig, toPdf, toWord, fmtCode, dmy, init, from, day, URLV };
})();
if (typeof module !== 'undefined') module.exports = ORD;
