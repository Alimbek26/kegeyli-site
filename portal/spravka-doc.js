// Maǵlıwmatnama on paper (spravka.html, sql/109): "studies here" or "works here", in Karakalpak or Uzbek. Drawn as PDF and Word by orders-doc.js (ORD), same letterhead.
// SPD.blocks(paper) = the list of blocks; a paper without a number is a preview (JOBA / LOYIHA, no QR code). The words avoid case endings on names and on typed text.
const SPD = (() => {
  const URLV = 'https://kegeyliqm.uz/verify/spravka/?c=', b = (t) => ({ t, b: true });
  const UZM = ['yanvar', 'fevral', 'mart', 'aprel', 'may', 'iyun', 'iyul', 'avgust', 'sentabr', 'oktabr', 'noyabr', 'dekabr'];
  const uzDay = (d) => { const [y, m, x] = String(d).slice(0, 10).split('-').map(Number); return `${y}-yil\u00a0${x}-${UZM[m - 1]}`; };
  const W = {
    kaa: { h: 'MAǴLÍWMATNAMA', at: 'Kegeyli rayonı', day: ORD.day, kind: { student: 'oqıwı haqqında', staff: 'jumıs ornı haqqında' }, born: 'tuwılǵan sánesi:',
      student: (d) => ['haqıyqatında da Kegeyli rayonı qánigelestirilgen mektebinde ', `${d.year}-oqıw jılında `, b(`${d.cls} klasında`), ' oqıytuǵını haqqında berildi.'],
      staff: (d) => ['haqıyqatında da Kegeyli rayonı qánigelestirilgen mektebinde ', b(d.job), ' lawazımında isleytuǵını haqqında berildi.'],
      begin: 'Usı maǵlıwmatnama ', since: { student: 'Mektepke qabıl etilgen sánesi: ', staff: 'Jumısqa qabıl etilgen sánesi: ' },
      place: 'Usınılatuǵın orın: ', any: 'Maǵlıwmatnama talap etilgen orınǵa usınıw ushın berildi.',
      lines: ['Kegeyli rayonı qánigelestirilgen', 'mektebiniń direktorı'], hand: '(qolı)', draft: 'JOBA: nomer berilmegen, kúshke iye emes',
      qr: { h: 'Maǵlıwmatnamanı tekseriw', p: 'QR kodtı skanerleń yamasa kegeyliqm.uz/verify/spravka betinde kodtı jazıń.', ref: 'Maǵlıwmatnama № ' } },
    uz: { h: 'MA’LUMOTNOMA', at: 'Kegeyli tumani', day: uzDay, kind: { student: 'o‘qishi haqida', staff: 'ish joyi haqida' }, born: 'tug‘ilgan sanasi:',
      student: (d) => ['haqiqatan ham Kegeyli tumani ixtisoslashtirilgan maktabida ', `${d.year}-o‘quv yilida `, b(`${d.cls} sinfida`), ' o‘qishi haqida berildi.'],
      staff: (d) => ['haqiqatan ham Kegeyli tumani ixtisoslashtirilgan maktabida ', b(d.job), ' lavozimida ishlashi haqida berildi.'],
      begin: 'Ushbu ma’lumotnoma ', since: { student: 'Maktabga qabul qilingan sanasi: ', staff: 'Ishga qabul qilingan sanasi: ' },
      place: 'Taqdim etiladigan joy: ', any: 'Ma’lumotnoma talab qilingan joyga taqdim etish uchun berildi.',
      lines: ['Kegeyli tumani ixtisoslashtirilgan', 'maktabi direktori'], hand: '(imzo)', draft: 'LOYIHA: raqam berilmagan, kuchga ega emas',
      qr: { h: 'Ma’lumotnomani tekshirish', p: 'QR kodni skanerlang yoki kegeyliqm.uz/verify/spravka sahifasida kodni yozing.', ref: 'Ma’lumotnoma № ' } }
  };
  // o: { kind, no, day, code, data: { name, birth, cls, year, job, since, place, lang, director } }
  function blocks(o) {
    const d = o.data, w = W[d.lang], dmy = ORD.dmy;
    return [{ head: 1 }, { gap: 18 }, { h1: w.h }, { mid: w.kind[o.kind], bold: 1 }, { bar: [dmy(o.day), `№ ${o.no || '______'}`, w.at] }, { gap: 16 },
      { p: [w.begin, b(d.name), ` (${w.born} ${w.day(d.birth)}) `, ...w[o.kind](d)], indent: 1, loose: 1 },
      ...(d.since ? [{ p: [w.since[o.kind], b(w.day(d.since))], indent: 1, loose: 1 }] : []),
      { p: d.place ? [w.place, d.place] : [w.any], indent: 1, loose: 1 }, { gap: 26 },
      { sign: ORD.sig(d.director || ''), lines: w.lines, hand: w.hand },
      o.no && o.code ? { qr: { ...w.qr, url: URLV, code: o.code, ref: `${w.qr.ref}${o.no}, ${dmy(o.day)}` } } : { foot: w.draft }];
  }
  /* ---------- names and jobs from the records ---------- */
  // the staff list is written in capitals: "MÍSALOVA AYGÚL O‘KTAMOVNA" → "Mısalova Aygúl O‘ktamovna"; "ULI / QIZI" stay small. Í in capitals is ı in Karakalpak words.
  const nice = (s) => String(s || '').trim().split(/\s+/).map(w => (w !== w.toUpperCase() ? w : w.split('-').map(x => { const l = x.replace(/Í/g, 'ı').replace(/I/g, 'i').toLowerCase(); return /^(ul[iı][‘’']?|q[iı]z[iı]|o[‘’']?g[‘’']?li)$/.test(l) ? l : x.charAt(0) + l.slice(1); }).join('-'))).join(' ');
  // the patronymic is in its own field; a field that does not look like one is only shown, never added
  const isPatr = (f) => /(ulı|uli|qızı|qizi|o[‘’']?g[‘’']?li|vich|vna)$/i.test(String(f || '').trim());
  const fullName = (p) => { const n = nice(p.name), f = String(p.father || '').trim(); return isPatr(f) && !n.toLowerCase().includes(f.toLowerCase()) ? `${n} ${nice(f)}` : n; };
  const JOBS = { 'Qorovul': 'qarawıl', 'Laborant': 'laborant', 'Bosh hisobchi': 'bas buxgalter', 'Kutubxonachi': 'kitapxanashı', 'Ruhshunos': 'psixolog', 'Chilangar-santexnik': 'slesar-santexnik', 'Kadrlar bo‘yicha mutaxassis': 'kadrlar boyınsha qánige' };
  const small = (s) => (s ? s[0].toLowerCase() + s.slice(1) : '');
  // the job as it goes on the paper; an unknown Karakalpak word stays empty for the person to type
  const job = (p, lang) => {
    const uz = [...new Set((p.jobs || []).map(j => j.job.trim()))];
    if (lang === 'uz') return uz.map(small).join(', ');
    if (p.position) return small(p.position);
    if (p.subject) return `${small(p.subject)} pániniń muǵallimi`;
    const l = uz.map(j => JOBS[j]); return l.length && l.every(Boolean) ? l.join(', ') : '';
  };
  return { blocks, fullName, isPatr, nice, job, URLV };
})();
if (typeof module !== 'undefined') module.exports = SPD;
