// Student portfolio PDF (pdf-lib, the school letterhead of letters-docs.js). Contents = the snapshot of portfolio_issue() (sql/93).
// PFP.make(snap, {lang, code, issued, photo}) → bytes and pages. photo = JPEG bytes (PFP.photo(url)); snap.photo without them = an empty 3×4 frame. Without a code it is a preview: "DRAFT" across the page, no QR code.
const PFP = (() => {
  const VERIFY = 'https://kegeyliqm.uz/verify/portfolio/?c=';
  const LI = { kaa: 0, en: 1, uz: 2, ru: 3 };
  const W = {
    title: ['PORTFOLIO', 'STUDENT PORTFOLIO', 'O‘QUVCHI PORTFOLIOSI', 'ПОРТФОЛИО УЧЕНИКА'],
    cls: ['{c} klass', 'Class {c}', '{c} sinf', '{c} класс'],
    languages: ['Tiller', 'Languages', 'Tillar', 'Языки'], skills: ['Kónlikpeler', 'Skills', 'Ko‘nikmalar', 'Навыки'],
    exams: ['Imtixan sertifikatları', 'Exams and certificates', 'Imtihon sertifikatlari', 'Экзамены и сертификаты'],
    school: ['Mektep sertifikatları', 'School certificates', 'Maktab sertifikatlari', 'Школьные сертификаты'],
    now: ['házirge shekem', 'present', 'hozirgacha', 'наст. время'], hours: ['háptesine {n} saat', '{n} h/week', 'haftasiga {n} soat', '{n} ч/нед.'],
    legend: ['Mektep tastıyıqlaǵan', 'Confirmed by the school', 'Maktab tasdiqlagan', 'Подтверждено школой'],
    photo: ['Súwret 3×4', 'Photo 3×4', 'Rasm 3×4', 'Фото 3×4'],
    draft: ['ÚLGI', 'DRAFT', 'NAMUNA', 'ЧЕРНОВИК'],
    v1: ['TEKSERILETUǴÍN HÚJJET', 'VERIFIABLE DOCUMENT', 'TEKSHIRILADIGAN HUJJAT', 'ПРОВЕРЯЕМЫЙ ДОКУМЕНТ'],
    v2: ['QR kodtı skanerleń yamasa ashıń:', 'Scan the QR code or open', 'QR kodni skanerlang yoki oching:', 'Отсканируйте QR-код или откройте'],
    code: ['Kod', 'Code', 'Kod', 'Код'], page: ['{i}/{n}-bet', 'page {i}/{n}', '{i}/{n}-bet', 'стр. {i}/{n}'], issued: ['Berilgen sánesi', 'Issued', 'Berilgan sana', 'Дата'],
    nat: ['Milliy sertifikat', 'National certificate', 'Milliy sertifikat', 'Национальный сертификат'],
    natl: ['Til biliw boyınsha milliy sertifikat', 'National language certificate', 'Til bilish bo‘yicha milliy sertifikat', 'Национальный языковой сертификат']
  };
  const MON = { kaa: ['yan', 'fev', 'mar', 'apr', 'may', 'iyn', 'iyl', 'avg', 'sen', 'okt', 'noy', 'dek'], en: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'],
    uz: ['yan', 'fev', 'mar', 'apr', 'may', 'iyn', 'iyl', 'avg', 'sen', 'okt', 'noy', 'dek'], ru: ['янв', 'фев', 'мар', 'апр', 'май', 'июн', 'июл', 'авг', 'сен', 'окт', 'ноя', 'дек'] };
  const SUBJ = { 'Biologiya': ['Biologiya', 'Biology', 'Biologiya', 'Биология'], 'Fizika': ['Fizika', 'Physics', 'Fizika', 'Физика'], 'Geografiya': ['Geografiya', 'Geography', 'Geografiya', 'География'],
    'Ingliz tili': ['Inglis tili', 'English', 'Ingliz tili', 'Английский язык'], 'Kimyo': ['Ximiya', 'Chemistry', 'Kimyo', 'Химия'], 'Matematika': ['Matematika', 'Mathematics', 'Matematika', 'Математика'],
    'Ona tili va adabiyot (O‘zb)': ['Ózbek tili hám ádebiyatı', 'Uzbek language and literature', 'O‘zbek tili va adabiyoti', 'Узбекский язык и литература'],
    'Qoraqalpoq tili va adabiyoti': ['Qaraqalpaq tili hám ádebiyatı', 'Karakalpak language and literature', 'Qoraqalpoq tili va adabiyoti', 'Каракалпакский язык и литература'],
    'Rus tili va adabiyoti (rus)': ['Rus tili hám ádebiyatı', 'Russian language and literature', 'Rus tili va adabiyoti', 'Русский язык и литература'],
    'Tarix': ['Tariyx', 'History', 'Tarix', 'История'], 'Turk tili': ['Túrk tili', 'Turkish', 'Turk tili', 'Турецкий язык'] };
  const w = (lang, k, v) => { let s = W[k][LI[lang]]; for (const x in v || {}) s = s.split('{' + x + '}').join(v[x]); return s; };
  const lab = (key, lang) => (TR[key] ? TR[key][lang] ?? TR[key].en : key);   // page labels in the language of the PDF
  const subject = (s, lang) => (SUBJ[s] ? SUBJ[s][LI[lang]] : s || '');
  // short name of an exam certificate: the database keeps the long official Uzbek names
  function examType(x, lang) {
    const s = x.type || '';
    return /SAT/.test(s) ? 'SAT' : /IELTS/.test(s) ? 'IELTS' : /Chet tili/i.test(s) ? w(lang, 'natl') : /milliy/i.test(s) ? w(lang, 'nat') : s;
  }
  function examTitle(x, lang) { const ty = examType(x, lang); return ty === x.subject || !x.subject || ty === 'SAT' || ty === 'IELTS' ? ty || x.subject : `${subject(x.subject, lang)} · ${ty}`; }
  const examScore = (x) => [x.level, x.result].filter(Boolean).join(' · ');
  const my = (d, lang) => { const m = String(d || '').match(/^(\d{4})-(\d{2})/); return m ? `${MON[lang][+m[2] - 1]} ${m[1]}` : ''; };
  const ONE_DATE = ['olympiad', 'book'];
  function period(x, lang) {
    const a = my(x.start_on, lang), b = my(x.end_on, lang);
    if (ONE_DATE.includes(x.kind)) return a;
    if (!a) return b;
    return a === b ? a : `${a} – ${b || w(lang, 'now')}`;
  }
  // second line of an entry; "org" of a book is its author
  const meta = (x, lang) => [x.role, x.kind === 'book' ? null : x.org, x.subject, x.level && lab('po_l_' + x.level, lang), x.hours_week && w(lang, 'hours', { n: +x.hours_week })].filter(Boolean).join('  ·  ');

  // The website's photo as a 3:4 JPEG (the PDF cannot hold WebP). "no-store": the copy the <img> left in the cache has no CORS header.
  const _photos = {};
  function photo(url) {
    return _photos[url] ??= (async () => {
      const r = await fetch(url, { cache: 'no-store' }); if (!r.ok) throw new Error('photo HTTP ' + r.status);
      const im = await createImageBitmap(await r.blob()), k = Math.min(im.width / 3, im.height / 4), c = document.createElement('canvas');
      c.width = 600; c.height = 800;
      c.getContext('2d').drawImage(im, (im.width - k * 3) / 2, (im.height - k * 4) / 2, k * 3, k * 4, 0, 0, 600, 800);
      const b = await new Promise(ok => c.toBlob(ok, 'image/jpeg', 0.88));
      return new Uint8Array(await b.arrayBuffer());
    })().catch(e => { delete _photos[url]; throw e; });
  }

  async function make(snap, { lang = 'en', code = null, issued = null, photo: pic = null } = {}) {
    const name = nameCase(snap.student);
    const P = await LD.newDoc(`${w(lang, 'title')}: ${name}`, lang);
    const { F, C, M, H } = P, RIGHT = P.W - M, A = snap.about || {};
    const tick = C.rgb(0.09, 0.5, 0.24);
    const seal = (x, y, r = 4.4) => {   // round green mark with a tick
      P.page.drawEllipse({ x, y, xScale: r, yScale: r, color: tick });
      P.page.drawLine({ start: { x: x - r * 0.48, y: y - r * 0.02 }, end: { x: x - r * 0.1, y: y - r * 0.42 }, thickness: r * 0.28, color: C.rgb(1, 1, 1) });
      P.page.drawLine({ start: { x: x - r * 0.1, y: y - r * 0.42 }, end: { x: x + r * 0.52, y: y + r * 0.4 }, thickness: r * 0.28, color: C.rgb(1, 1, 1) });
    };
    // who
    // photo 30 × 40 mm on the right; the text runs beside it and takes the full width again below it
    const PW = 85, PH = 113.4, py = P.y - PH, side = RIGHT - PW - 18 - M;
    if (snap.photo) {
      if (pic) P.page.drawImage(await P.doc.embedJpg(pic), { x: RIGHT - PW, y: py, width: PW, height: PH });
      else {
        const s = w(lang, 'photo');
        P.page.drawRectangle({ x: RIGHT - PW, y: py, width: PW, height: PH, color: C.rgb(0.975, 0.98, 0.985), borderColor: C.grey, borderWidth: 0.7, borderDashArray: [3, 3] });
        P.page.drawText(s, { x: RIGHT - PW + (PW - F.r.widthOfTextAtSize(s, 9)) / 2, y: py + PH / 2 - 3, size: 9, font: F.r, color: C.grey });
      }
    }
    const roomAt = (y) => (snap.photo && P.doc.getPageCount() === 1 && y > py - 4 ? side : RIGHT - M);
    const flow = (text, size, gap) => String(text).replace(/\r/g, '').split(/\n+/).map(s => s.trim()).filter(Boolean).forEach(par => {
      let rest = par;
      while (rest) { const l = P.lines(rest, F.r, size, roomAt(P.y))[0]; P.need(size * 1.38); P.y -= size * 1.38; P.page.drawText(l, { x: M, y: P.y, size, font: F.r, color: C.ink }); rest = rest.split(/\s+/).slice(l.split(' ').length).join(' '); }
      P.y -= gap;
    });
    const room = snap.photo ? side : RIGHT - M;
    P.text(w(lang, 'title'), { font: F.b, size: 9, color: C.teal, gap: 1, width: room });
    P.text(name, { font: F.b, size: 23, lh: 1.15, gap: 3, width: room });
    if (A.headline) P.text(A.headline, { font: F.i, size: 12.5, color: C.teal, gap: 3, width: room });
    P.text([snap.cls && w(lang, 'cls', { c: snap.cls }), A.email].filter(Boolean).join('   ·   '), { size: 10.5, color: C.grey, gap: 4, width: room });
    if (A.about) { P.y -= 3; flow(A.about, 11, 5); }
    const pair = (k, v) => {
      if (!v) return;
      const kw = F.b.widthOfTextAtSize(k + ':  ', 10.5), ls = P.lines(v, F.r, 10.5, roomAt(P.y) - kw);
      ls.forEach((l, i) => { P.need(15); P.y -= 15; if (!i) P.page.drawText(k + ':', { x: M, y: P.y, size: 10.5, font: F.b, color: C.ink }); P.page.drawText(l, { x: M + kw, y: P.y, size: 10.5, font: F.r, color: C.ink }); });
    };
    pair(w(lang, 'languages'), A.languages); pair(w(lang, 'skills'), A.skills);
    if (snap.photo && P.doc.getPageCount() === 1) P.y = Math.min(P.y, py - 2);

    // one entry: dates in the left column, text on the right, the school's mark after the title
    const COL = 104, TX = M + COL, TW = RIGHT - TX;
    const section = (h, first) => {
      P.y -= 12; P.need(24 + first); P.y -= 14;
      const t = (lang === 'kaa' ? h.replace(/ı/g, 'Í') : h).toLocaleUpperCase(lang === 'ru' ? 'ru' : 'en');
      P.page.drawText(t, { x: M, y: P.y, size: 10, font: F.b, color: C.teal });
      const tw = F.b.widthOfTextAtSize(t, 10);
      P.page.drawRectangle({ x: M + tw + 8, y: P.y + 3, width: Math.max(0, RIGHT - M - tw - 8), height: 0.8, color: C.gold });
      P.y -= 5;
    };
    const measure = (e) => {
      const tl = P.lines(e.title, F.b, 11.5, TW - 16), ml = e.meta ? P.lines(e.meta, F.r, 10, TW) : [], dl = e.text ? P.lines(e.text, F.r, 10.5, TW) : [];
      return { tl, ml, dl, h: tl.length * 15 + ml.length * 13 + dl.length * 14 + (e.url ? 13 : 0) + 6 };
    };
    const entry = (e, m) => {
      P.need(m.h);
      m.tl.forEach((l, i) => {
        P.y -= 15; P.page.drawText(l, { x: TX, y: P.y, size: 11.5, font: F.b, color: C.ink });
        if (!i && e.date) P.page.drawText(e.date, { x: M, y: P.y, size: 9.5, font: F.r, color: C.grey });
        if (i === m.tl.length - 1 && e.ok) seal(TX + F.b.widthOfTextAtSize(l, 11.5) + 10, P.y + 4);
      });
      m.ml.forEach(l => { P.y -= 13; P.page.drawText(l, { x: TX, y: P.y, size: 10, font: F.r, color: C.grey }); });
      m.dl.forEach(l => { P.y -= 14; P.page.drawText(l, { x: TX, y: P.y, size: 10.5, font: F.r, color: C.ink }); });
      if (e.url) { let u = e.url.replace(/^https?:\/\//i, ''); while (u.length > 12 && F.r.widthOfTextAtSize(u, 9.5) > TW) u = u.slice(0, -2); P.y -= 13; P.page.drawText(u, { x: TX, y: P.y, size: 9.5, font: F.r, color: C.teal }); }
      P.y -= 6;
    };
    const block = (h, list) => { if (!list.length) return; const ms = list.map(measure); section(h, ms[0].h); list.forEach((e, i) => entry(e, ms[i])); };

    block(w(lang, 'exams'), snap.exams.map(x => ({ title: [examTitle(x, lang), examScore(x)].filter(Boolean).join(' – '), date: my(x.date, lang), ok: x.ok })));
    const by = (k) => snap.items.filter(x => x.kind === k);
    PFC.KINDS.filter(k => k !== 'book').forEach(k => {
      block(lab('po_k_' + k, lang), by(k).map(x => ({ title: [x.title, x.result].filter(Boolean).join(' – '), date: period(x, lang), meta: meta(x, lang), text: x.description, url: x.link_url, ok: x.ok })));
      if (k === 'olympiad') block(w(lang, 'school'), snap.school.map(x => ({ title: x.reason, date: my(x.date, lang), ok: true })));
    });
    block(lab('po_k_book', lang), by('book').map(x => ({ title: [x.title, x.org].filter(Boolean).join(' – '), date: period(x, lang), text: x.description }))
      .concat(snap.books.map(x => ({ title: [x.title, x.author].filter(Boolean).join(' – '), date: my(x.date, lang) }))));

    // page line, the meaning of the mark, QR box
    const pages = P.doc.getPages(), n = pages.length, v = VERIFY.replace('https://', '').replace('?c=', '').replace(/\/$/, '');
    pages.forEach((p, i) => {
      const line = [P.X.name, name, w(lang, 'page', { i: i + 1, n })].concat(code ? [`${v}  ${PFC.fmtCode(code)}`] : []).join('  ·  ');
      let s = 7; while (s > 4.5 && F.r.widthOfTextAtSize(line, s) > P.W - 40) s -= 0.2;
      p.drawText(line, { x: (P.W - F.r.widthOfTextAtSize(line, s)) / 2, y: 12, size: s, font: F.r, color: C.grey });
      if (!code) {
        const L = P.lib, d = w(lang, 'draft'), ds = 96, dw = F.b.widthOfTextAtSize(d, ds), k = Math.SQRT1_2;
        p.drawText(d, { x: P.W / 2 - dw * k / 2, y: H / 2 - dw * k / 2, size: ds, font: F.b, color: C.teal, opacity: 0.07, rotate: L.degrees(45) });
      }
    });
    const last = pages[n - 1];
    if (snap.exams.some(x => x.ok) || snap.items.some(x => x.ok) || snap.school.length) {
      const pg = P.page; seal(M + 5, 45); pg.drawText(w(lang, 'legend'), { x: M + 15, y: 42, size: 9.5, font: F.r, color: C.ink });
    }
    if (issued) last.drawText(`${w(lang, 'issued')}: ${issued.split('-').reverse().join('.')}`, { x: M, y: 28, size: 9.5, font: F.r, color: C.grey });
    if (code) {
      const bw = 218, bh = 76, x0 = RIGHT - bw, y0 = 24;
      last.drawRectangle({ x: x0, y: y0, width: bw, height: bh, color: C.rgb(1, 1, 1), borderColor: C.teal, borderWidth: 0.9 });
      last.drawRectangle({ x: x0, y: y0, width: 3.2, height: bh, color: C.gold });
      const mx = QR.matrix(VERIFY + code, 'M'), N = mx.length, qs = 62, c = qs / N, qx = x0 + 10, qy = y0 + (bh - qs) / 2;
      for (let r = 0; r < N; r++) for (let q = 0; q < N; q++) if (mx[r][q]) last.drawRectangle({ x: qx + q * c, y: qy + (N - 1 - r) * c, width: c + 0.05, height: c + 0.05, color: C.ink });
      const tx = qx + qs + 10, put = (s, y, size, font, color) => { let z = size; while (z > 5 && font.widthOfTextAtSize(s, z) > x0 + bw - tx - 5) z -= 0.2; last.drawText(s, { x: tx, y: y0 + y, size: z, font, color }); };
      put(w(lang, 'v1'), bh - 17, 8.2, F.b, C.teal);
      put(w(lang, 'v2'), bh - 32, 7.6, F.r, C.grey);
      put(v, bh - 43, 8.2, F.b, C.ink);
      put(`${w(lang, 'code')}: ${PFC.fmtCode(code)}`, bh - 60, 9, F.b, C.ink);
    }
    return { bytes: await P.save(), pages: n };
  }
  return { make, photo, examTitle, examScore, period, meta, subject, VERIFY };
})();
