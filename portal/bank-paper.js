// Printed papers of the DTM paper tests (bank.html, sql/111): booklets, named answer sheets, keys, seating list. BP.open(kind, data).
// The positions of the answer sheet (BP.L) are shared with the sheet reader: never move a bubble, a black square or the QR code without changing the reader too.
const BP = (() => {
  const L = { W: 210, H: 297, R: 2.35, marks: [[14, 14], [196, 14], [14, 148.5], [196, 148.5], [14, 283], [196, 283]], MS: 7, qr: { x: 161, y: 20, s: 24 }, cols: [25, 82, 139], colW: 46, bx: 13.5, dx: 8.6, top: 86, row: 5.95, gap: 4.6 };
  const PTS = { ona: 1.1, mam: 1.1, tar: 1.1, b1: 3.1, b2: 2.1 }, FIRST = { ona: 1, mam: 11, tar: 21, b1: 31, b2: 61 }, COUNT = { ona: 10, mam: 10, tar: 10, b1: 30, b2: 30 }, ORDER = ['ona', 'mam', 'tar', 'b1', 'b2'], AB = 'ABCD';
  // Papers are in the language of the student, not of the page. Order: uz, kaa, ru
  const W = {
    school: ['Kegeyli tumani ixtisoslashtirilgan maktabi', 'Kegeyli rayonı qánigelestirilgen mektebi', 'Специализированная школа Кегейлийского района'],
    sheet: ['JAVOBLAR VARAQASI', 'JUWAPLAR BETI', 'ЛИСТ ОТВЕТОВ'], book: ['TEST TOPSHIRIQLARI KITOBI', 'TEST TAPSÍRMALARÍ KITABÍ', 'КНИГА ТЕСТОВЫХ ЗАДАНИЙ'], no: ['Kitob raqami', 'Kitap nomeri', 'Номер книги'],
    sub: ['{q} savol · {m} daqiqa', '{q} soraw · {m} minut', 'Вопросов: {q} · {m} минут'], pupil: ['O‘quvchi', 'Oqıwshı', 'Ученик'], cls: ['Sinf', 'Klass', 'Класс'], maj: ['Fanlar majmuasi', 'Pánler kompleksi', 'Комплекс предметов'],
    right: ['To‘g‘ri:', 'Durıs:', 'Верно:'], wrong: ['Noto‘g‘ri:', 'Nadurıs:', 'Неверно:'], fill: ['Doirachani to‘liq bo‘yang. Har bir savolga faqat bitta javob belgilang.', 'Dóńgelekti tolıq boyań. Hár bir sorawǵa tek bir juwap belgileń.', 'Закрашивайте кружок полностью. На вопрос — только один ответ.'],
    m: ['Majburiy fanlar', 'Májbúriy pánler', 'Обязательные'], b1: ['I blok', 'I blok', 'Блок I'], b2: ['II blok', 'II blok', 'Блок II'], pt: ['{n} ball', '{n} ball', '{n} балла'], off: ['bu testda yo‘q', 'bul testte joq', 'нет в тесте'], crt: ['sertifikat bor', 'sertifikat bar', 'есть сертификат'], crs: ['sertifikat', 'sertifikat', 'сертификат'],
    pen: ['Ko‘k yoki qora ruchka ishlating. Varaqni bukmang, qora kvadratlar va QR-kodga yozmang.', 'Kók yamasa qara ruchka isletiń. Betti búklemeń, qara kvadratlar hám QR-kodqa jazbań.', 'Пишите синей или чёрной ручкой. Не сгибайте лист, не пишите на чёрных квадратах и QR-коде.'],
    s1: ['O‘quvchi imzosi', 'Oqıwshı qolı', 'Подпись ученика'], s2: ['Nazoratchi imzosi', 'Baqlawshı qolı', 'Подпись наблюдателя'], page: ['{a}-bet / {b}', '{a}-bet / {b}', 'Стр. {a} / {b}'], qs: ['{a}–{b}-savollar', '{a}–{b}-sorawlar', 'Вопросы {a}–{b}'],
    tot: ['Jami', 'Jámi', 'Всего'], qn: ['Savollar', 'Sorawlar', 'Вопросов'], tm: ['Vaqt', 'Waqıt', 'Время'], mx: ['Eng yuqori ball', 'Eń joqarı ball', 'Макс. балл'], mn: ['{m} daqiqa', '{m} minut', '{m} минут'], rl: ['Qoidalar', 'Qaǵıydalar', 'Правила'], qc: ['{q} savol', '{q} soraw', 'Вопросов: {q}'],
    txt: ['{a}–{b}-savollar uchun matn', '{a}–{b}-sorawlar ushın tekst', 'Текст к вопросам {a}–{b}'], txt1: ['{a}-savol uchun matn', '{a}-soraw ushın tekst', 'Текст к вопросу {a}'],
    tip: ['Tur', 'Túri', 'Тип'], fam: ['Familiyasi', 'Familiyası', 'Фамилия'], nam: ['Ismi', 'Atı', 'Имя'], sig: ['Imzo', 'Qolı', 'Подпись'],
    copy: ['Kitobdan nusxa olish va uni boshqalarga berish taqiqlanadi.', 'Kitaptan nusqa alıw hám onı basqalarǵa beriw qadaǵan etiledi.', 'Копировать книгу и передавать её другим запрещено.'],
    foot: ['Test № {i} · {d} · tayyorlandi: {m}', 'Test № {i} · {d} · tayarlandı: {m}', 'Тест № {i} · {d} · подготовлен: {m}'], end: ['Test tugadi', 'Test tamam boldı', 'Конец теста'],
    own: ['Ismingizni yozing: tekshiruvdan keyin kitob tahlil uchun o‘zingizga qaytariladi.', 'Atıńızdı jazıń: tekseriwden keyin kitap analizlew ushın ózińizge qaytarıladı.', 'Напишите своё имя: после проверки книгу вернут вам для разбора.'],
    ret: ['Tekshiruvdan keyin kitob tahlil uchun o‘zingizga qaytariladi.', 'Tekseriwden keyin kitap analizlew ushın ózińizge qaytarıladı.', 'После проверки книгу вернут вам для разбора.'],
    rules: [['Kitob raqami javoblar varaqangizdagi kitob raqami bilan bir xilligini tekshiring.', 'Savollar soni va sahifalar to‘liqligini tekshiring. Nuqson bo‘lsa, nazoratchiga ayting.', 'Javobni faqat javoblar varaqasiga belgilang: savol raqamidagi doirachani bo‘yang.', 'Hisob-kitob uchun shu kitobdagi bo‘sh joylardan foydalanishingiz mumkin.', 'Telefon, kalkulyator va yozuvlardan foydalanish mumkin emas.', 'Vaqt tugagach, kitob va javoblar varaqasini nazoratchiga topshiring.'],
      ['Kitap nomeri juwaplar betińizdegi kitap nomeri menen birdey ekenin tekseriń.', 'Sorawlar sanı hám betlerdiń tolıqlıǵın tekseriń. Kemshilik bolsa, baqlawshıǵa aytıń.', 'Juwaptı tek juwaplar betine belgileń: soraw nomerindegi dóńgelekti boyań.', 'Esap-sanaq ushın usı kitaptaǵı bos orınlardan paydalanıwıńız múmkin.', 'Telefon, kalkulyator hám jazıwlardan paydalanıwǵa bolmaydı.', 'Waqıt tamam bolǵanda, kitap hám juwaplar betin baqlawshıǵa tapsırıń.'],
      ['Проверьте, что номер книги совпадает с номером на вашем листе ответов.', 'Проверьте число вопросов и страниц. Если есть брак, скажите наблюдателю.', 'Отмечайте ответы только на листе ответов: закрасьте кружок у номера вопроса.', 'Для вычислений можно использовать свободное место в этой книге.', 'Пользоваться телефоном, калькулятором и записями нельзя.', 'Когда время закончится, сдайте книгу и лист ответов наблюдателю.']]
  };
  Object.assign(W, {   // solutions paper (sql/176)
  sol: ['YECHIMLAR', 'SHESHIMLER', 'РЕШЕНИЯ'], ans: ['Javob', 'Juwap', 'Ответ'], solp: ['Har bir savolning to‘g‘ri javobi va qisqa yechimi.', 'Hár bir sorawdıń durıs juwabı hám qısqa sheshimi.', 'Правильный ответ и краткое решение каждого вопроса.'], nosol: ['yechim hali tayyor emas', 'sheshim ele tayar emes', 'решение ещё не готово'], void: ['bekor qilingan: hamma uchun to‘g‘ri', 'biykar etilgen: hámme ushın durıs', 'отменён: засчитан всем']
  });
  const SJ = { ma: ['Matematika', 'Matematika', 'Математика'], fiz: ['Fizika', 'Fizika', 'Физика'], kim: ['Kimyo', 'Ximiya', 'Химия'], bio: ['Biologiya', 'Biologiya', 'Биология'], en: ['Ingliz tili', 'Inglis tili', 'Английский язык'], tar: ['Tarix', 'Tariyx', 'История'], geo: ['Geografiya', 'Geografiya', 'География'],
    ona: ['Ona tili va adabiyot', 'Ana tili hám ádebiyat', 'Родной язык и лит.'], uzb: ['O‘zbek tili', 'Ózbek tili', 'Узбекский язык'], rus: ['Rus tili', 'Rus tili', 'Русский язык'], huq: ['Huquqshunoslik', 'Huqıqtanıw', 'Право'] };
  const MS = { ona: ['Ona tili', 'Ana tili', 'Родной язык'], mam: ['Matematika', 'Matematika', 'Математика'], tar: ['O‘zbekiston tarixi', 'Ózbekstan tariyxı', 'История Узбекистана'] };
  const li = (l) => Math.max(0, ['uz', 'kaa', 'ru'].indexOf(l)), w = (k, l, o = {}) => Object.entries(o).reduce((s, [a, b]) => s.replaceAll(`{${a}}`, b), W[k][li(l)]);
  const sj = (s, l) => SJ[s] ? SJ[s][li(l)] : '', num = (n) => String(Math.round(n * 10) / 10).replace('.', ',');
  const total = (parts) => parts.reduce((s, p) => s + COUNT[p], 0), minutes = (parts) => total(parts) * 2, maxPts = (parts) => parts.reduce((s, p) => s + COUNT[p] * PTS[p], 0);
  let BR = null;   // d.brand of BP.open: { school } for the tests of other schools (dtm.html, sql/116): their school name, no Kegeyli logo
  const sch = (l) => (BR && BR.school) || w('school', l);
  const pack = (b, l) => [b.b1, b.b2].filter(Boolean).map(s => sj(s, l)).join(' + ');

  // cover: a short code of the block subjects (FM = Physics + Maths) and a small QR code with the test and booklet numbers (KQMB-…, never read as an answer sheet)
  const TIP = { ma: 'M', fiz: 'F', kim: 'K', bio: 'B', en: 'E', tar: 'T', geo: 'G', ona: 'O', uzb: 'U', rus: 'R', huq: 'H' };
  const tip = (b) => [b.b1, b.b2].filter(Boolean).map(x => TIP[x] || '').join('');
  const qrSvg = (txt) => { try { const m = QR.matrix(txt, 'M'), n = m.length; let d = ''; m.forEach((r, i) => r.forEach((on, j) => { if (on) d += `M${j} ${i}h1v1h-1z`; })); return `<svg viewBox="-1 -1 ${n + 2} ${n + 2}" aria-hidden="true"><path d="${d}" fill="#000"/></svg>`; } catch { return ''; } };
  const cpOn = () => { try { return localStorage.getItem('kq-bp-cp') === '1'; } catch { return false; } };
  function sheet(o, all, logo) {   // o: { code, booklet, name, class, lang, b1, b2, parts, certs }: parts = what this student sits
    const parts = o.parts || all, off = (p) => w(o.certs?.[p]?.s ? 'crt' : 'off', l);   // a part not in the sheet: certificate, or not in this test
    const N = '#353E81', G = '#B8963E', l = o.lang, mx = QR.matrix(`KQM1-${o.code}-${o.booklet}`, 'Q'), n = mx.length, u = L.qr.s / n; let s = '', pd = '';
    const tx = (x, y, z, v, a = '') => `<text x="${x}" y="${y}" font-size="${z}" ${a}>${esc(String(v))}</text>`, OS = 'font-family="Oswald,Arial Narrow,sans-serif" font-weight="600"';
    // text that must fit a width (mm): made smaller, never cut
    const fit = (x, y, z, v, wd, a) => tx(x, y, Math.min(z, wd / (String(v).length * .53)).toFixed(2), v, a);
    L.marks.forEach(([x, y]) => { s += `<rect x="${x - L.MS / 2}" y="${y - L.MS / 2}" width="${L.MS}" height="${L.MS}" fill="#000"/>`; });
    mx.forEach((r, i) => r.forEach((on, j) => { if (on) pd += `M${(L.qr.x + j * u).toFixed(3)} ${(L.qr.y + i * u).toFixed(3)}h${u.toFixed(3)}v${u.toFixed(3)}h-${u.toFixed(3)}z`; }));
    s += `<path d="${pd}" fill="#000"/>` + tx(173, 47.6, 3, `${o.code} · ${o.booklet}`, 'text-anchor="middle" font-weight="600"') + (logo ? `<image href="${logo}" x="25" y="14" width="32" height="32"/>` : '')
      + fit(61, 20, 3.5, sch(l), 92, `fill="${N}" font-weight="500"`) + tx(61, 31.5, 10.6, w('sheet', l), `${OS} fill="${N}" textLength="${[88.4, 66, 64.2][li(l)]}" lengthAdjust="spacingAndGlyphs"`)   // fixed width: with a spare font the title must not reach the QR code
       + `<path d="M61 35.2H153" stroke="${G}" stroke-width=".5"/>` + tx(61, 40.4, 3.4, w('sub', l, { q: total(parts), m: minutes(parts) }), 'fill="#333"');
    const f = (x, wd, a, v) => `<rect x="${x}" y="51" width="${wd}" height="12" rx="1.6" fill="none" stroke="${N}" stroke-width=".3"/>` + tx(x + 2.2, 54.6, 2.5, a, `fill="${N}"`) + fit(x + 2.2, 60.4, 4.1, v, wd - 4, 'font-weight="600" fill="#111"');
    s += f(25, 66, w('pupil', l), o.name) + f(93, 18, w('cls', l), o.class) + f(113, 50, w('maj', l), pack(o, l) || '—') + f(165, 20, w('no', l), o.booklet)
      + tx(25, 68.6, 2.9, w('right', l), 'fill="#333"') + '<circle cx="38" cy="67.6" r="1.9" fill="#222"/>' + tx(43, 68.6, 2.9, w('wrong', l), 'fill="#333"')
      + [59, 65, 71, 77].map(x => `<circle cx="${x}" cy="67.6" r="1.9" fill="none" stroke="#222" stroke-width=".3"/>`).join('') + '<path d="M57.8 66.4l2.4 2.4m0-2.4l-2.4 2.4M63.9 67.6l.9 1.1 1.6-2.4" stroke="#222" stroke-width=".45" fill="none"/><circle cx="71" cy="67.6" r=".6" fill="#222"/><path d="M77 65.7a1.9 1.9 0 0 1 0 3.8z" fill="#222"/>'
      + fit(83, 68.6, 2.9, w('fill', l), 101, 'fill="#333"');
    const M = ['ona', 'mam', 'tar'], on = [M.some(p => parts.includes(p)), parts.includes('b1'), parts.includes('b2')], GR = '#8b8fa3';
    [[w('m', l), '1,1'], [w('b1', l) + (o.b1 ? ' · ' + sj(o.b1, l) : ''), '3,1'], [w('b2', l) + (o.b2 ? ' · ' + sj(o.b2, l) : ''), '2,1']].forEach(([a, p], c) => {
      const x = L.cols[c];
      s += `<rect x="${x}" y="71.8" width="${L.colW}" height="6.6" rx="1.4" fill="${on[c] ? N : GR}"/>` + fit(x + 2.2, 76.4, 3.6, a, 33, `${OS} fill="#fff"`) + tx(x + L.colW - 2.2, 76.3, on[c] ? 2.8 : 2.3, on[c] ? w('pt', l, { n: p }) : c ? (o.certs?.['b' + c]?.s ? w('crs', l) : w('off', l)) : '', 'fill="#fff" text-anchor="end"');
      for (let g = 0; g < 3; g++) { const y = L.top + g * (10 * L.row + L.gap);
        if (!c) s += tx(x + 2.2, y - 3.6, 2.6, MS[M[g]][li(l)] + (parts.includes(M[g]) ? '' : ' · ' + off(M[g])), `fill="${parts.includes(M[g]) ? N : GR}" font-weight="600"`); else if (g) s += `<path d="M${x} ${y - 4.9}h${L.colW}" stroke="${N}" stroke-width=".18"/>`; }
    });
    for (let i = 0; i < 90; i++) { const c = i / 30 | 0, r = i % 30, y = L.top + r * L.row + (r / 10 | 0) * L.gap, part = c ? ['b1', 'b2'][c - 1] : M[r / 10 | 0], has = parts.includes(part);
      s += tx(L.cols[c] + 7.6, (y + 1.15).toFixed(2), 3.3, i + 1, `text-anchor="end" font-weight="${has ? 600 : 400}" fill="${has ? '#111' : '#9a9daa'}"`);
      for (let k = 0; k < 4; k++) { const x = (L.cols[c] + L.bx + k * L.dx).toFixed(2); s += `<circle cx="${x}" cy="${y.toFixed(2)}" r="${L.R}" fill="none" stroke="${N}" stroke-width=".28"/>` + tx(x, (y + .92).toFixed(2), 2.6, AB[k], 'text-anchor="middle" fill="#7d84b5"'); } }
    s += `<path d="M25 276.4H185" stroke="${G}" stroke-width=".5"/>` + fit(25, 281, 2.7, w('pen', l), 158, 'fill="#333"') + tx(25, 287, 2.9, w('s1', l) + ' ____________________') + tx(185, 287, 2.9, w('s2', l) + ' _________________', 'text-anchor="end"');
    return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 210 297" font-family="Fira Sans,Arial,sans-serif">${s}</svg>`;
  }

  const CSS = `@page{size:A4;margin:0}*{box-sizing:border-box}body{margin:0;background:#8b949c;font:11pt/1.38 "Noto Serif","Times New Roman",serif;color:#000}.pg{width:210mm;height:297mm;background:#fff;margin:6mm auto;position:relative;overflow:hidden;break-after:page}.pg:last-child{break-after:auto}
    .pg svg.full,.pg>svg{display:block;width:210mm;height:297mm}@media print{body{background:#fff}.pg{margin:0}}
    .cv{padding:17mm 22mm;text-align:center}.cv img{width:30mm}.cv h1{font:600 27pt/1.15 Oswald,"Arial Narrow",sans-serif;color:#353E81;margin:4mm 0 1.5mm}.cv .sc{font-size:12.5pt}.cv .tt{font-size:12.5pt;margin:1mm 0 6mm}
    .cvs{display:grid;grid-template-columns:1.9fr 1fr 1fr 1fr;gap:3mm;margin:0 0 7mm}.cvs div{border:.3mm solid #353E81;border-radius:2.2mm;padding:2.2mm 1.5mm 1.8mm;font:9pt "Fira Sans",Arial,sans-serif;color:#353E81;display:flex;flex-direction:column;justify-content:space-between}.cvs b{display:block;font:600 19pt/1.2 Oswald,"Arial Narrow",sans-serif;color:#111;white-space:nowrap}.cvs .no{border-width:.9mm;flex-direction:row;align-items:center;justify-content:center;gap:3mm;text-align:left}.cvs .no b{font-size:30pt;line-height:1.05}.cvs .no svg{width:17mm;height:17mm;flex:none}.cvs .no small{display:block;font:600 9pt "Fira Sans",Arial,sans-serif;color:#353E81}
    .rl{background:#f0f1f8;border-left:1.2mm solid #353E81;border-radius:1.5mm;padding:3.5mm 5mm 1.5mm;text-align:left;margin-bottom:7mm;font-size:10.5pt}.rl h2{font:600 12pt Oswald,"Arial Narrow",sans-serif;color:#353E81;margin:0 0 2mm}
    .fl{display:grid;grid-template-columns:1fr 1fr;gap:3mm}.fl div{border:.3mm solid #353E81;border-radius:1.8mm;height:14mm;padding:1.3mm 2.4mm;text-align:left;font:8.5pt "Fira Sans",Arial,sans-serif;color:#353E81}.fl b{display:block;font:600 13pt/1.5 "Fira Sans",Arial,sans-serif;color:#111;white-space:nowrap;overflow:hidden}
    .cv table{width:100%;border-collapse:collapse;margin-bottom:7mm;text-align:left}.cv td{border-bottom:.2mm solid #999;padding:1.7mm 1mm}.cv td:last-child{text-align:right}.cv tr.sum td{border-bottom:0;border-top:.4mm solid #353E81;font-weight:700}.cv ol{margin:0;padding-left:6mm}.cv li{margin-bottom:1.3mm}.own{position:absolute;left:22mm;right:22mm;bottom:16mm;margin:0;font-weight:700;font-size:10.5pt}.own small{display:block;font-weight:400;font-size:9pt;margin-top:1mm}.end{text-align:center;font:600 12pt Oswald,"Arial Narrow",sans-serif;color:#353E81;border-top:.3mm solid #353E81;padding-top:2mm;margin-top:1mm}
    .hd,.ft{position:absolute;left:14mm;right:14mm;display:flex;justify-content:space-between;font:9.5pt "Fira Sans",Arial,sans-serif;color:#333}.hd{top:9mm;border-bottom:.3mm solid #353E81;padding-bottom:1.5mm}.ft{bottom:8mm}
    .co{position:absolute;top:18mm;bottom:16mm;width:88mm;overflow:hidden}.co.l{left:14mm}.co.r{right:14mm}.rule{position:absolute;top:18mm;bottom:16mm;left:105mm;border-left:.2mm solid #999}
    .sec{font:600 12.5pt/1.2 Oswald,"Arial Narrow",sans-serif;color:#353E81;background:#eceef7;border-left:1.2mm solid #353E81;border-radius:.8mm;margin:0 0 3.6mm;padding:1.5mm 2.5mm;display:flex;justify-content:space-between;align-items:baseline;gap:3mm}.sec small{font:500 8.5pt "Fira Sans",Arial,sans-serif;color:#333;white-space:nowrap}
    .q{display:grid;grid-template-columns:7.5mm minmax(0,1fr);padding-bottom:4.8mm;overflow-wrap:anywhere}.q>b{text-align:left;font-family:"Fira Sans",Arial,sans-serif;font-weight:600;color:#353E81}.q p{margin:0 0 1.6mm;white-space:pre-line}
    .op{display:grid;gap:.7mm 3mm}.op>span{padding-left:5.6mm;text-indent:-5.6mm}.op.c4{grid-template-columns:repeat(4,minmax(0,1fr))}.op.c2{grid-template-columns:repeat(2,minmax(0,1fr))}.qi{display:block;margin:1mm 0 2mm}.px{margin:0 0 1.6mm}.pxh{font:600 9.5pt "Fira Sans",Arial,sans-serif;color:#353E81;border-top:.3mm solid #353E81;padding-top:1.2mm;margin:0 0 1.5mm}.pxe{border-bottom:.2mm solid #999;margin:0 0 3mm}.katex{text-indent:0}.op:has(.katex){row-gap:2mm}.katex{font-size:1.08em}.op i{font-style:normal;font-weight:600;font-family:"Fira Sans",Arial,sans-serif;color:#353E81}
    .ls{padding:16mm 16mm}.ls h1{font:600 18pt Oswald,"Arial Narrow",sans-serif;color:#353E81;margin:0 0 1mm}.ls p{margin:0 0 5mm}.ls table{width:100%;border-collapse:collapse;font:10pt "Fira Sans",Arial,sans-serif}.ls th,.ls td{border:.2mm solid #888;padding:1.3mm 2mm;text-align:left}.ls th{background:#e9ebf5}
    .sl{display:flex;flex-direction:column}.slb{flex:1;min-height:0;overflow:hidden;font:10.5pt/1.4 "Noto Serif","Times New Roman",serif}.slh{font:600 10pt "Fira Sans",Arial,sans-serif;color:#353E81;border-bottom:.3mm solid #353E81;margin-bottom:3mm;padding-bottom:1mm}.slb h3{font:600 11.5pt "Fira Sans",Arial,sans-serif;color:#353E81;margin:3mm 0 1.5mm}.sv{display:flex;gap:2mm;padding:1.4mm 0;border-bottom:.2mm solid #ddd}.sv p{margin:.6mm 0 0}.svn{min-width:7mm}.sva{font-family:"Fira Sans",Arial,sans-serif}.svm{color:#777;font-style:italic}.ky{display:grid;grid-template-columns:repeat(6,1fr);gap:1.2mm 5mm;font:11pt "Fira Sans",Arial,sans-serif}.ky span{border-bottom:.2mm solid #bbb;display:flex;justify-content:space-between}.ky small{color:#555}.ky h3{grid-column:1/-1;font-size:11.5pt;margin:3mm 0 0}
    body.cp{font-size:9.6pt;line-height:1.3}body.cp .q{padding-bottom:3.4mm}body.cp .co{top:16mm;bottom:14mm}body.cp .rule{top:16mm;bottom:14mm}body.cp .sec{font-size:11.5pt;margin-bottom:2.4mm;padding:1mm 2.5mm}
    .mk{position:absolute;right:14mm;bottom:3.5mm;font:7pt "Fira Sans",Arial,sans-serif;color:#777}`;
  // numbers stay on one line: 225 000, 15 %
  const nb = (x) => QM.html(x, { pre: (s) => s.replace(/(\d) (?=\d{3}(?!\d)|%)/g, '$1\u00a0') });   // also draws $formulas$
  const opts = (o) => { const m = Math.max(...o.map(x => QM.len(x))); return `<div class="op ${m <= 6 ? 'c4' : m <= 16 ? 'c2' : ''}">${o.map((x, i) => `<span><i>${AB[i]})</i> ${nb(x)}</span>`).join('')}</div>`; };
  const secName = (p, b, l) => MS[p] ? MS[p][li(l)] : `${w(p, l)} · ${sj(p === 'b1' ? b.b1 : b.b2, l)}`;
  // a booklet: cover, then two columns; every question is measured, so none is split between columns or pages
  // who = the student whose name is printed on the cover (one print job for the whole class), or nothing
  function booklet(doc, b, e, logo, who) {
    const l = b.lang, ps = ORDER.filter(p => (b.parts || e.parts).includes(p)), pages = [], over = [];   // over = questions taller than a whole column: they would be cut off
    const made = e.created_at ? fmtD(new Date(Date.parse(e.created_at) + 5 * 36e5).toISOString().slice(0, 10)) : '';   // Tashkent day
    const add = (cls, html) => { const d = doc.createElement('div'); d.className = 'pg ' + cls; d.innerHTML = html + `<div class="ft"><span>${esc(w('foot', l, { i: e.id, d: fmtD(e.held_on), m: made }))}</span><span class="pn"></span></div>` + (BR && BR.mark ? `<div class="mk">${esc(BR.mark)} · ${esc(e.id)}</div>` : ''); doc.body.appendChild(d); pages.push(d); return d; };
    add('cv', `${logo ? `<img src="${logo}" alt="">` : ''}<h1>${w('book', l)}</h1><div class="sc">${esc(sch(l))}</div><div class="tt">${esc(e.title)} · ${fmtD(e.held_on)}</div>
      <div class="cvs"><div class="no">${qrSvg(`KQMB-${e.id}-${b.no}`)}<span>${esc(w('no', l))}<b>${b.no}</b>${tip(b) ? `<small>${esc(w('tip', l))}: ${tip(b)}</small>` : ''}</span></div><div>${esc(w('qn', l))}<b>${total(ps)}</b></div><div>${esc(w('tm', l))}<b>${esc(w('mn', l, { m: minutes(ps) }))}</b></div><div>${esc(w('mx', l))}<b>${num(maxPts(ps))}</b></div></div>
      <table>${ps.map(p => `<tr><td><b>${esc(secName(p, b, l))}</b></td><td>${esc(w('qs', l, { a: FIRST[p], b: FIRST[p] + COUNT[p] - 1 }))}</td><td>${esc(w('pt', l, { n: num(PTS[p]) }))}</td></tr>`).join('')}${ps.length > 1 ? `<tr class="sum"><td>${esc(w('tot', l))}</td><td>${esc(w('qc', l, { q: total(ps) }))}</td><td>${esc(w('pt', l, { n: num(maxPts(ps)) }))}</td></tr>` : ''}</table>
      <div class="rl"><h2>${esc(w('rl', l))}</h2><ol>${W.rules[li(l)].map(x => `<li>${esc(x)}</li>`).join('')}</ol></div>
      <div class="fl"><div>${esc(w('fam', l))}<b>${who && who.name ? esc(String(who.name).trim().split(/\s+/)[0]) : ''}</b></div><div>${esc(w('nam', l))}<b>${who && who.name ? esc(String(who.name).trim().split(/\s+/).slice(1).join(' ')) : ''}</b></div><div>${esc(w('cls', l))}<b>${who && who.class ? esc(who.class) : ''}</b></div><div>${esc(w('sig', l))}</div></div><p class="own">${esc(w(who && who.name ? 'ret' : 'own', l))}<small>${esc(w('copy', l))}</small></p>`);
    let side = 2, cols = null, col = null;
    const next = () => { if (side > 1) { cols = add('', `<div class="hd"><span>${esc(sch(l))}</span><b>${esc(w('no', l))}: ${b.no}</b></div><div class="co l"></div><div class="rule"></div><div class="co r"></div>`).querySelectorAll('.co'); side = 0; } col = cols[side++]; };
    const put = (html, n) => { const d = doc.createElement('div'); d.innerHTML = html; const els = [...d.children]; els.forEach(x => col.appendChild(x));
      if (col.scrollHeight > col.clientHeight + 1 && col.children.length > els.length) { els.forEach(x => x.remove()); next(); els.forEach(x => col.appendChild(x)); }
      if (n && col.scrollHeight > col.clientHeight + 1) over.push(n); };
    next();
    ps.forEach(p => { const I = b.items.filter(x => x.part === p).sort((x, y) => x.n - y.n); I.forEach((x, i) => {
      let pre = i ? '' : `<div class="sec">${esc(secName(p, b, l))}<small>${FIRST[p]}–${FIRST[p] + COUNT[p] - 1} · ${esc(w('pt', l, { n: num(PTS[p]) }))}</small></div>`;   // the heading never stands alone at the foot of a column
      if (x.xt) {   // a reading text: a heading with the numbers of its questions, then the text paragraph by paragraph (so it may run on into the next column)
        let last = x.n; while (I[last - I[0].n + 1] && I[last - I[0].n + 1].x === x.x && !I[last - I[0].n + 1].xt) last++;
        const P = String(x.xt).split(/\n\s*\n|\n/).filter(s => s.trim());
        P.forEach((s, k) => put((k ? '' : pre + `<div class="pxh">${esc(last > x.n ? w('txt', l, { a: x.n, b: last }) : w('txt1', l, { a: x.n }))}</div>`) + `<p class="px">${nb(s.trim())}</p>` + (k === P.length - 1 ? '<div class="pxe"></div>' : ''), x.n)); pre = '';
      }
      put(pre + `<div class="q"><b>${x.n}.</b><div><p>${nb(x.p)}</p>${x.g ? pic(x.g) : ''}${opts(x.o)}</div></div>`, x.n); }); });
    put(`<div class="end">${esc(w('end', l))}</div>`);
    pages.forEach((d, i) => { d.querySelector('.pn').textContent = w('page', l, { a: i + 1, b: pages.length }); });
    return over;
  }
  // a picture is printed at a size worked out from its own pixels (5 px = 1 mm, at most the column and 55 mm high), known before the page is measured
  const SZ = new Map();
  const pic = (u) => { const [pw, ph] = SZ.get(u) || [400, 240], k = Math.min(80 / (pw / 5), 55 / (ph / 5), 1); return `<img class="qi" src="${esc(u)}" alt="" style="width:${(pw / 5 * k).toFixed(1)}mm;height:${(ph / 5 * k).toFixed(1)}mm">`; };
  const sizes = (bs) => Promise.all([...new Set(bs.flatMap(b => b.items.map(x => x.g).filter(Boolean)))].filter(u => !SZ.has(u)).map(u => new Promise(r => { const i = new Image(); i.onload = () => { SZ.set(u, [i.naturalWidth, i.naturalHeight]); r(); }; i.onerror = r; i.src = u; })));
  const fmtD = (d) => String(d).split('-').reverse().join('.');
  // solutions paper (sql/176): per booklet, every question's right letter (this booklet's order) and Claude's checked explanation
  // (only status ok with the current key: d.xpl.items[q].t). Flagged or missing ones print the letter only. Words in the booklet's language.
  function solutions(doc, d) {
    const e = d.exam, X = (d.xpl && d.xpl.items) || {};
    d.booklets.forEach(b => {
      const l = b.lang; let body = null;
      const page = (first) => { const x = doc.createElement('div'); x.className = 'pg ls sl'; x.innerHTML = (first ? `<h1>${esc(w('sol', l))}: ${esc(w('no', l))} ${b.no}</h1><p>${[e.title, fmtD(e.held_on), pack(b, l)].filter(Boolean).map(esc).join(' · ')}<br>${esc(w('solp', l))}</p>` : `<div class="slh">${esc(w('sol', l))} · ${esc(w('no', l))} ${b.no}</div>`) + '<div class="slb"></div>'; doc.body.appendChild(x); body = x.querySelector('.slb'); };
      const put = (html) => { const t = doc.createElement('div'); t.innerHTML = html; const el = t.firstElementChild; body.appendChild(el);
        if (body.scrollHeight > body.clientHeight + 1 && body.children.length > 1) { el.remove(); page(false); body.appendChild(el); } };
      page(true);
      ORDER.filter(p => (b.parts || e.parts).includes(p)).forEach(p => {
        put(`<h3>${esc(secName(p, b, l))}</h3>`);
        b.items.filter(x => x.part === p).sort((x, y) => x.n - y.n).forEach(x => { const s = X[x.q] || {};
          put(`<div class="sv"><b class="svn">${x.n}.</b><div><span class="sva">${esc(w('ans', l))}: <b>${x.v ? esc(w('void', l)) : AB[x.a]}</b>${x.v ? '' : ' — ' + nb(String(x.o[x.a] ?? ''))}</span>${s.t ? `<p>${nb(s.t)}</p>` : s.w ? `<p class="svm">${esc(w('nosol', l))}</p>` : ''}</div></div>`); });
      });
    });
  }
  function lists(doc, kind, d, tr) {
    const e = d.exam, add = (html) => { const x = doc.createElement('div'); x.className = 'pg ls'; x.innerHTML = html; doc.body.appendChild(x); };
    if (kind === 'keys') d.booklets.forEach(b => add(`<h1>${esc(tr('qb_x_keys'))}: ${b.no}</h1><p>${[e.title, fmtD(e.held_on), pack(b, b.lang), tr('qb_l_' + b.lang), BR && BR.mark ? `${BR.mark} · ${e.id}` : ''].filter(Boolean).map(esc).join(' · ')}<br><b>${esc(tr('qb_x_secret'))}</b><br>${esc(tr('qb_x_keyno'))}</p><div class="ky">${ORDER.filter(p => (b.parts || e.parts).includes(p)).map(p => `<h3>${esc(secName(p, b, b.lang))}</h3>` + b.items.filter(x => x.part === p).sort((x, y) => x.n - y.n).map(x => `<span>${x.n} <b>${x.v ? esc(tr('qb_fx_k_void')) : AB[x.a]}</b><small>№ ${x.q}</small></span>`).join('')).join('')}</div>`));
    else {   // seating list: how long each student writes (a student with certificates sits fewer parts and gets less time)
      const own = (s) => s.parts || e.parts, by = new Map(); d.sheets.forEach(s => { const m = minutes(own(s)); by.set(m, (by.get(m) || 0) + 1); });
      const sum = [...by].sort((a, b) => a[0] - b[0]).map(([m, n]) => tr('qb_x_time1', { m, n })).join(' · ');
      for (let i = 0; i < d.sheets.length; i += 32) add(`<h1>${esc(tr('qb_x_seats'))}</h1><p>${esc(e.title)} · ${fmtD(e.held_on)}<br><b>${esc(sum)}</b></p><table><thead><tr><th>№</th><th>${esc(tr('qb_x_name'))}</th><th>${esc(tr('qb_x_class'))}</th><th>${esc(tr('qb_r_bk'))}</th><th>${esc(tr('qb_x_sheetno'))}</th><th>${esc(tr('qb_x_qs'))}</th><th>${esc(tr('qb_x_min'))}</th><th>${esc(tr('qb_x_sign'))}</th></tr></thead><tbody>${d.sheets.slice(i, i + 32).map(s => `<tr><td>${s.seat}</td><td>${esc(s.name)}</td><td>${esc(s.class)}</td><td><b>${s.booklet}</b></td><td>${s.code}</td><td>${total(own(s))}</td><td><b>${minutes(own(s))}</b></td><td style="width:30mm"></td></tr>`).join('')}</tbody></table>`);
    }
  }
  // preview over the page, with a Print button. kind: booklet (d.one = booklet) | sheets | keys | seats
  async function open(kind, d, tr) {
    const o = document.createElement('dialog'); o.className = 'qb-paper';
    o.innerHTML = `<div class="qb-paper-b"><b></b>${kind === 'booklet' || kind === 'all' ? `<label class="qb-cp"><input type="checkbox" data-cp${cpOn() ? ' checked' : ''}> ${esc(tr('qb_x_compact'))}</label>` : ''}<small class="qb-pgs" data-n></small><button type="button" class="btn" data-p disabled>${esc(tr('qb_x_print'))}</button><button type="button" class="btn ghost" data-c>${esc(tr('qb_x_close'))}</button></div><p class="qb-paper-h">${esc(tr(kind === 'sheets' ? 'qb_x_h_sheets' : kind === 'booklet' ? 'qb_x_h_book' : kind === 'all' ? 'qb_x_h_all' : 'qb_x_h_list'))}<span class="qb-paper-w" role="alert" hidden></span></p><iframe title="${esc(tr('qb_x_print'))}"></iframe>`;
    document.body.appendChild(o); o.addEventListener('close', () => o.remove()); o.querySelector('[data-c]').onclick = () => o.close(); o.showModal();
    BR = d.brand || null; const fr = o.querySelector('iframe'), doc = fr.contentDocument, logo = BR ? (BR.logo || '') : new URL('/files/logo/kegeyli-logo-navy-512.png', location.href).href;
    const cp = o.querySelector('[data-cp]'); if (cp) cp.onchange = () => { try { localStorage.setItem('kq-bp-cp', cp.checked ? '1' : ''); } catch {} o.close(); open(kind, d, tr); };
    const math = QM.has(JSON.stringify(kind === 'booklet' ? d.one.items : kind === 'all' || kind === 'solutions' ? [d.booklets.map(b => b.items), kind === 'solutions' ? d.xpl : null] : []).replace(/\\\\/g, '\\'));   // formulas in this print job
    doc.open(); doc.write(`<!DOCTYPE html><html><head><meta charset="utf-8"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Oswald:wght@600&family=Fira+Sans:wght@400;500;600&family=Noto+Serif:wght@400;600;700&display=swap&subset=cyrillic,cyrillic-ext,latin-ext">${math ? `<link rel="stylesheet" href="${QM.CSS}">` : ''}<style>${CSS}</style></head><body${cp && cp.checked ? ' class="cp"' : ''}></body></html>`); doc.close();
    const name = kind === 'booklet' ? `${d.one.no}` : kind === 'all' ? 'booklets' : kind; doc.title = `${d.exam.title} - ${name}`; o.querySelector('b').textContent = doc.title;
    // fonts first: the pages are measured with them (4 seconds at most, then the spare fonts are used)
    await Promise.race([new Promise(r => setTimeout(r, 4000)), (async () => { await new Promise(r => { const k = doc.querySelector('link'); if (k.sheet) return r(); k.onload = k.onerror = r; }); await Promise.all(['600 20px Oswald', '400 14px "Fira Sans"', '600 14px "Fira Sans"', '400 14px "Noto Serif"', '700 14px "Noto Serif"'].map(f => doc.fonts.load(f, 'Aoáǵıʻя'))); if (math) { await QM.ready(3500); await Promise.all([...doc.querySelectorAll('link')].map(k => k.sheet || new Promise(r => { k.onload = k.onerror = r; }))); await QM.fonts(doc); } })()]).catch(() => {});
    if (kind === 'booklet') await sizes([d.one]); else if (kind === 'all') await sizes(d.booklets);
    const cut = new Map(), note = (no, ns) => { if (ns.length) cut.set(no, ns); };   // booklet number → questions that do not fit
    if (kind === 'booklet') note(d.one.no, booklet(doc, d.one, d.exam, logo));
    else if (kind === 'all') for (const s of d.sheets) {   // one booklet for each student in seat order; every cover starts on a new sheet of paper
      const n0 = doc.querySelectorAll('.pg').length; note(s.booklet, booklet(doc, d.booklets.find(b => b.no === s.booklet), d.exam, logo, s));
      if ((doc.querySelectorAll('.pg').length - n0) % 2) { const x = doc.createElement('div'); x.className = 'pg blank'; doc.body.appendChild(x); }
      await new Promise(r => setTimeout(r)); if (!o.isConnected) return;
    }
    else if (kind === 'sheets') d.sheets.forEach(s => { const x = doc.createElement('div'); x.className = 'pg'; x.innerHTML = sheet(s, d.exam.parts, logo); doc.body.appendChild(x); });
    else if (kind === 'solutions') solutions(doc, d);
    else lists(doc, kind, d, tr);
    await Promise.all([...doc.images].map(i => i.complete || new Promise(r => { i.onload = i.onerror = r; })));
    const p = o.querySelector('[data-p]'); p.disabled = false; p.onclick = () => { fr.contentWindow.focus(); fr.contentWindow.print(); }; o.dataset.ready = doc.querySelectorAll('.pg').length;
    const wn = o.querySelector('.qb-paper-w'); if (wn && cut.size) { wn.textContent = tr('qb_x_cut', { l: [...cut].map(([no, ns]) => `${no}: ${ns.join(', ')}`).join('; ') }); wn.hidden = false; } o.dataset.cut = cut.size;
    const pn = o.querySelector('[data-n]'); if (pn) pn.textContent = tr('qb_x_pages', { n: doc.querySelectorAll('.pg').length });
  }
  return { L, PTS, FIRST, COUNT, ORDER, total, minutes, maxPts, sheet, open, pack, num };
})();
