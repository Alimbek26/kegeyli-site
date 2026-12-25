// Certificate report of ONE student as a PDF, drawn in the visitor's browser (student pages classes/<class>/<student>/, _src/stucerts.py).
// CONE.make(d) -> bytes · CONE.download(d, file) saves them. d = { lang: kaa|en|uz|ru, name, cls, url, photo, today, certs: [{ title, type, level, score, from, to, ok }] }
// It may show only what the public page shows: never a personal code, a certificate number or an original file. It is a list that points to the
// school's website, not a school document: no signature, no stamp, no words that certify anything. The url goes into the QR code.
// Fonts: Anton and Fira Sans (OFL), files/fonts/fira-anton/. Needs qr.js (loaded here).
window.CONE = (function () {
  'use strict';
  const PDFLIB = 'https://cdn.jsdelivr.net/npm/pdf-lib@1.17.1/+esm', FONTKIT = 'https://cdn.jsdelivr.net/npm/@pdf-lib/fontkit@1.1.1/+esm';
  const FD = '/files/fonts/fira-anton/', LOGO = '/files/logo/kegeyli-logo-white-512.png';
  const CONTACTS = 'www.kegeyliqm.uz   ·   ixm013@piima.uz   ·   +998 90 654 33 98';
  const TX = {
    kaa: { school: 'KEGEYLI RAYONÍ QÁNIGELESTIRILGEN MEKTEBI', address: 'Qaraqalpaqstan Respublikası, Kegeyli qalası, Kegeyli Gúzarı, 9-úy, 230500', title: 'SERTIFIKATLAR ESABATÍ', cls: '{c} klass oqıwshısı',
      n: 'jaramlı sertifikat', best: 'eń joqarı nátiyje', subj: 'pán', c1: 'Pán', c2: 'Ball', c3: 'Berilgen', c4: 'Múddeti', noend: 'sheklenbegen', exp: 'múddeti ótken',
      qh: 'MEKTEP SAYTÍNDA TEKSERIŃ', qt: 'QR kodtı telefon kamerası menen skanerleń: oqıwshınıń mektep saytındaǵı beti ashıladı. Onda sertifikatlardıń házirgi dizimi kórsetilgen.',
      note: 'Esabat mektep portalındaǵı maǵlıwmatlardan avtomat túrde dúzilgen ({d}). Ol sertifikatlardıń ornın baspaydı.', page: '{a} / {b}' },
    en: { school: 'KEGEYLI DISTRICT SPECIALIZED SCHOOL', address: '9 Kegeyli Gúzari, Kegeyli town, Republic of Karakalpakstan, Uzbekistan, 230500', title: 'CERTIFICATE REPORT', cls: 'Student of class {c}',
      n: 'valid certificates', n1: 'valid certificate', best: 'best result', subj: 'subjects', subj1: 'subject', c1: 'Subject', c2: 'Score', c3: 'Issued', c4: 'Valid until', noend: 'no limit', exp: 'expired',
      qh: 'CHECK IT ON THE SCHOOL WEBSITE', qt: 'Scan the QR code with a phone camera to open this student’s page on the school website. It shows the current list of certificates.',
      note: 'Made automatically from the records of the school portal on {d}. This report does not replace the certificates themselves.', page: '{a} / {b}' },
    uz: { school: 'KEGEYLI TUMANI IXTISOSLASHTIRILGAN MAKTABI', address: 'Qoraqalpog‘iston Respublikasi, Kegeyli shahri, Kegeyli guzari, 9-uy, 230500', title: 'SERTIFIKATLAR HISOBOTI', cls: '{c} sinf o‘quvchisi',
      n: 'amaldagi sertifikat', best: 'eng yuqori natija', subj: 'fan', c1: 'Fan', c2: 'Ball', c3: 'Berilgan', c4: 'Muddati', noend: 'cheklanmagan', exp: 'muddati o‘tgan',
      qh: 'MAKTAB SAYTIDA TEKSHIRING', qt: 'QR kodni telefon kamerasi bilan skanerlang: o‘quvchining maktab saytidagi sahifasi ochiladi. Unda sertifikatlarning hozirgi ro‘yxati ko‘rsatilgan.',
      note: 'Hisobot maktab portalidagi ma’lumotlardan avtomatik tarzda tuzilgan ({d}). U sertifikatlarning o‘rnini bosmaydi.', page: '{a} / {b}' },
    ru: { school: 'КЕГЕЙЛИЙСКАЯ РАЙОННАЯ СПЕЦИАЛИЗИРОВАННАЯ ШКОЛА', address: 'Республика Каракалпакстан, г. Кегейли, Кегейли гузары, дом 9, 230500', title: 'ОТЧЁТ О СЕРТИФИКАТАХ', cls: 'Класс {c}',
      nf: ['действующий сертификат', 'действующих сертификата', 'действующих сертификатов'], best: 'лучший результат', subjf: ['предмет', 'предмета', 'предметов'], c1: 'Предмет', c2: 'Балл', c3: 'Выдан', c4: 'Действует до', noend: 'без срока', exp: 'истёк',
      qh: 'ПРОВЕРЬТЕ НА САЙТЕ ШКОЛЫ', qt: 'Отсканируйте QR-код камерой телефона: откроется страница ученика на сайте школы с текущим списком сертификатов.',
      note: 'Отчёт составлен автоматически по данным портала школы ({d}). Он не заменяет сами сертификаты.', page: '{a} / {b}' }
  };
  const LV = { 'A+': ['#F0B429', 0], A: ['#F7D47C', 0], C2: ['#F0B429', 0], C1: ['#F0B429', 0], 'B+': ['#343D7F', 1], B2: ['#343D7F', 1], B: ['#5D68B8', 1], 'C+': ['#9AA3DA', 0], B1: ['#9AA3DA', 0], C: ['#CDD2EE', 0] };   // same colours as the big report
  const fill = (s, o) => String(s).replace(/\{(\w+)\}/g, (_, k) => o[k]);
  const dm = (d) => (d ? String(d).slice(0, 10).split('-').reverse().join('.') : '–');
  let _lib = null;
  const get = async (u) => { const r = await fetch(u); if (!r.ok) throw new Error(u + ' HTTP ' + r.status); return new Uint8Array(await r.arrayBuffer()); };
  function lib() {
    return _lib ??= (async () => {
      const qr = window.QR ? null : new Promise((ok, no) => { const s = document.createElement('script'); s.charset = 'utf-8'; s.src = '/portal/qr.js'; s.onload = ok; s.onerror = no; document.head.append(s); });
      const [L, fk, anton, r, b, x, logo] = await Promise.all([import(PDFLIB), import(FONTKIT), get(FD + 'Anton-Regular.ttf'), get(FD + 'FiraSans-Regular.ttf'), get(FD + 'FiraSans-Bold.ttf'), get(FD + 'FiraSansCondensed-ExtraBold.ttf'), get(LOGO), qr]);
      return { L, fk: fk.default || fk, anton, r, b, x, logo };
    })().catch(e => { _lib = null; throw e; });
  }
  // the page's photo as a 3:4 JPEG (a PDF cannot hold WebP); "no-store": the copy the <img> left in the cache has no CORS header
  async function photo(url) {
    const r = await fetch(url, { cache: 'no-store' }); if (!r.ok) throw new Error('photo HTTP ' + r.status);
    const im = await createImageBitmap(await r.blob()), k = Math.min(im.width / 3, im.height / 4), c = document.createElement('canvas'); c.width = 480; c.height = 640;
    c.getContext('2d').drawImage(im, (im.width - k * 3) / 2, (im.height - k * 4) / 2, k * 3, k * 4, 0, 0, 480, 640);
    return new Uint8Array(await (await new Promise(ok => c.toBlob(ok, 'image/jpeg', .88))).arrayBuffer());
  }
  const starPath = (r, k = .72) => { let s = ''; for (let i = 0; i < 16; i++) { const q = i % 2 ? r * k : r, a = Math.PI / 8 * i; s += (i ? 'L' : 'M') + (q * Math.sin(a)).toFixed(2) + ' ' + (-q * Math.cos(a)).toFixed(2); } return s + 'Z'; };

  async function make(d) {
    const t = TX[d.lang] || TX.en, K = await lib(), { L } = K, doc = await L.PDFDocument.create(); doc.registerFontkit(K.fk);
    const emb = (b) => doc.embedFont(b, { subset: true, features: { liga: false } });
    const F = { h: await emb(d.lang === 'ru' ? K.x : K.anton), r: await emb(K.r), b: await emb(K.b) }, logo = await doc.embedPng(K.logo);
    const pic = d.photo ? await photo(d.photo).then(b => doc.embedJpg(b)).catch(() => null) : null;   // no photo: the report is still made
    const col = (h) => L.rgb(parseInt(h.slice(1, 3), 16) / 255, parseInt(h.slice(3, 5), 16) / 255, parseInt(h.slice(5, 7), 16) / 255);
    const NIGHT = col('#161B40'), NAVY = col('#343D7F'), GOLD = col('#F0B429'), GREY = col('#5A6190'), LINE = col('#D9DDF0'), PALE = col('#EEF0F9'), WHITE = col('#FFFFFF'), INK = col('#1B2050');
    const W = 595.28, H = 841.89, M = 46, R = W - M, BAND = 112, ROW = 41, FOOT = 168;
    doc.setTitle(d.name + ' — ' + t.title); doc.setAuthor('Kegeyli QM'); doc.setLanguage(d.lang); doc.setCreator('kegeyliqm.uz'); doc.setProducer('kegeyliqm.uz');
    let pg, y;
    const fit = (s, f, size, w) => Math.min(size, w / f.widthOfTextAtSize(s, 1));
    const T = (s, x, yy, size, f = F.r, color = INK) => pg.drawText(String(s), { x, y: yy, size, font: f, color });
    const RT = (s, x, yy, size, f, color) => T(s, x - f.widthOfTextAtSize(String(s), size), yy, size, f, color);
    const CT = (s, x, yy, size, f, color) => T(s, x - f.widthOfTextAtSize(String(s), size) / 2, yy, size, f, color);
    const star = (x, yy, r, color, opacity = 1) => pg.drawSvgPath(starPath(r), { x, y: yy, color, opacity });
    const wrap = (s, f, size, w) => { const o = []; let c = ''; s.split(' ').forEach(q => { const n = c ? c + ' ' + q : q; if (c && f.widthOfTextAtSize(n, size) > w) { o.push(c); c = q; } else c = n; }); o.push(c); return o; };
    const cx = { score: R - 176, from: R - 88, to: R };
    const heads = () => { T(t.c1, M + 48, y, 8.5, F.r, GREY); RT(t.c2, cx.score, y, 8.5, F.r, GREY); RT(t.c3, cx.from, y, 8.5, F.r, GREY); RT(t.c4, cx.to, y, 8.5, F.r, GREY); y -= 8; };
    const first = () => {   // letterhead
      pg = doc.addPage([W, H]);
      pg.drawRectangle({ x: 0, y: H - BAND, width: W, height: BAND, color: NIGHT });
      for (let i = 0; i < 3; i++) for (let j = 0; j < 14; j++) star(M + 6 + j * 39 + (i % 2 ? 19.5 : 0), H - 18 - i * 38, 6, NAVY, .38);
      pg.drawRectangle({ x: 0, y: H - BAND - 3.5, width: W, height: 3.5, color: GOLD });
      pg.drawImage(logo, { x: M, y: H - BAND + 22, width: 68, height: 68 });
      const x = M + 84, w = (pic ? R - 104 : R) - x;
      T(t.school, x, H - 52, fit(t.school, F.h, 17.5, w), F.h, WHITE);
      T(t.address, x, H - 70, fit(t.address, F.r, 8.4, w), F.r, col('#D5DAF6')); T(CONTACTS, x, H - 83, fit(CONTACTS, F.r, 8.4, w), F.r, col('#D5DAF6'));
      if (pic) { pg.drawRectangle({ x: R - 91, y: H - BAND - 86, width: 91, height: 120, color: WHITE, borderColor: LINE, borderWidth: .6 }); pg.drawImage(pic, { x: R - 87.5, y: H - BAND - 82, width: 84, height: 112 }); }
      const nw = (pic ? R - 108 : R) - M;
      T(t.title, M, H - BAND - 36, 12.5, F.h, col('#B97F06'));
      T(d.name, M, H - BAND - 70, fit(d.name, F.h, 30, nw), F.h, NAVY);
      T(fill(t.cls, { c: d.cls }), M, H - BAND - 89, 11.5, F.r, GREY);
      // three numbers
      const ok = d.certs.filter(c => c.ok), sj = new Set(ok.map(c => c.title)).size, top = H - BAND - 108, cw = (R - M - 20) / 3;
      const ru = (f, n) => f[n % 10 === 1 && n % 100 !== 11 ? 0 : n % 10 > 1 && n % 10 < 5 && (n % 100 < 12 || n % 100 > 14) ? 1 : 2];
      [[ok.length, t.nf ? ru(t.nf, ok.length) : ok.length === 1 && t.n1 || t.n], [d.best || '–', t.best + (d.bestOf ? ' · ' + d.bestOf : '')], [sj, t.subjf ? ru(t.subjf, sj) : sj === 1 && t.subj1 || t.subj]].forEach(([n, l], i) => {
        const x0 = M + i * (cw + 10);
        pg.drawRectangle({ x: x0, y: top - 58, width: cw, height: 58, color: PALE }); pg.drawRectangle({ x: x0, y: top - 58, width: 3, height: 58, color: GOLD });
        T(n, x0 + 15, top - 33, 24, F.h, NAVY); T(l, x0 + 15, top - 48, fit(l, F.r, 9.2, cw - 24), F.r, GREY);
      });
      y = top - 84; heads();
    };
    const next = () => { pg = doc.addPage([W, H]); T(d.name, M, H - 44, 13, F.h, NAVY); RT(t.title, R, H - 44, 9, F.h, GREY); pg.drawRectangle({ x: M, y: H - 54, width: R - M, height: 1.2, color: GOLD }); y = H - 78; heads(); };
    first();
    d.certs.forEach((c) => {
      if (y - ROW < FOOT) next();
      pg.drawRectangle({ x: M, y: y - .5, width: R - M, height: .5, color: LINE });
      const m = y - ROW / 2, s = LV[c.level] || ['#5D68B8', 1], g = !c.ok;
      star(M + 18, m, 17, g ? LINE : col(s[0]));
      const lb = c.level || '★'; if (c.level) CT(lb, M + 18, m - 4.2, 12, F.b, g ? GREY : s[1] ? WHITE : NIGHT); else star(M + 18, m, 6, g ? GREY : WHITE);
      const tw = cx.score - 44 - (M + 48);
      T(c.title, M + 48, m + 2.5, fit(c.title, F.b, 12.5, tw), F.b, g ? GREY : INK); T(c.type, M + 48, m - 10, fit(c.type, F.r, 8.4, tw), F.r, GREY);
      RT(c.score || '–', cx.score, m - 5.5, 15.5, F.h, g ? GREY : NAVY);
      RT(dm(c.from), cx.from, m - 3.5, 10.5, F.r, g ? GREY : INK);
      if (g) { RT(dm(c.to), cx.to, m + 1.5, 10.5, F.r, GREY); RT(t.exp, cx.to, m - 9.5, 8, F.r, GREY); } else RT(c.to ? dm(c.to) : t.noend, cx.to, m - 3.5, 10.5, F.r, INK);
      y -= ROW;
    });
    pg.drawRectangle({ x: M, y: y - .5, width: R - M, height: .5, color: LINE });
    // QR box at the bottom of the last page: the code is about 32 mm wide, dark on white with its quiet zone
    const by = 52, bh = 104; pg.drawRectangle({ x: M, y: by, width: R - M, height: bh, color: PALE });
    const q = QR.matrix(d.url, 'M'), qs = 92, mod = qs / (q.length + 6); pg.drawRectangle({ x: M + 6, y: by + 6, width: qs, height: qs, color: WHITE });
    let p = ''; q.forEach((r, i) => r.forEach((v, j) => { if (v) p += `M${j} ${i}h1v1h-1z`; }));
    pg.drawSvgPath(p, { x: M + 6 + 3 * mod, y: by + 6 + qs - 3 * mod, scale: mod, color: NIGHT });
    const qx = M + qs + 24, qw = R - qx - 14; let qy = by + bh - 27;
    T(t.qh, qx, qy, fit(t.qh, F.h, 14, qw), F.h, NAVY); qy -= 17;
    wrap(t.qt, F.r, 9.6, qw).forEach(l => { T(l, qx, qy, 9.6, F.r, INK); qy -= 13; });
    const u = d.url.replace(/^https:\/\//, ''), us = fit(u, F.b, 9.2, qw); qy -= 3; T(u, qx, qy, us, F.b, NAVY);
    const link = (x, yy, w, h) => { const a = doc.context.register(doc.context.obj({ Type: 'Annot', Subtype: 'Link', Rect: [x, yy, x + w, yy + h], Border: [0, 0, 0], A: { Type: 'Action', S: 'URI', URI: L.PDFString.of(d.url) } })); pg.node.addAnnot(a); };
    link(M + 6, by + 6, qs, qs); link(qx, qy - 3, F.b.widthOfTextAtSize(u, us), 13);
    const nt = fill(t.note, { d: dm(d.today) }); T(nt, M, 32, fit(nt, F.r, 8.2, R - M - 40), F.r, GREY);
    const P = doc.getPages(); if (P.length > 1) P.forEach((x, i) => { pg = x; RT(fill(t.page, { a: i + 1, b: P.length }), R, 32, 8.2, F.r, GREY); });
    return doc.save();
  }
  async function download(d, file) {
    const u = URL.createObjectURL(new Blob([await make(d)], { type: 'application/pdf' })), a = document.createElement('a');
    a.href = u; a.download = file; document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(u), 60000);
  }
  return { make, download, TX };
})();
