/* ===== Illustrated certificates report: the pages (used by cert-mag.html) =====
   CMAG.build({ students, certs, classes, today, pub, pages, qr }) -> { pages: [html], stats, checks }.
   pub = the public version for the website (_src/certpdf.py): only what the page certificates/ already shows about a student, so without
   "next steps" and without the ranking of everybody by score. CMAG.fromMatrix() makes the input from cert_matrix(). Plain JS: no page, no database, tested in Node.
   Every number, name, list, headline and suggestion is worked out from the data here; the sentences are templates in Karakalpak.
   Rules that decide the wording: see "headline" comments. Colours, sizes and layout: cert-mag.css. */
var CMAG = (function (CERT) {
  'use strict';
  const NIGHT = '#161B40', NAVY = '#343D7F', GOLD = '#F0B429';
  const LC = { 'A+': GOLD, A: '#F7D47C', 'B+': NAVY, B: '#5D68B8', 'C+': '#9AA3DA', C: '#CDD2EE', C2: GOLD, C1: GOLD, B2: NAVY, B1: '#9AA3DA', '': '#5D68B8' };   // on white
  const LN = { 'A+': GOLD, A: '#F7D47C', 'B+': '#FFFFFF', B: '#AEB7F0', 'C+': '#7580CF', C: '#4A55A3', C2: GOLD, C1: GOLD, B2: '#FFFFFF', B1: '#7580CF', '': '#FFFFFF' };   // on the dark pages
  const LT = { 'A+': NIGHT, A: NIGHT, 'B+': '#fff', B: '#fff', 'C+': NIGHT, C: NIGHT, C2: NIGHT, C1: NIGHT, B2: '#fff', B1: NIGHT, '': '#fff' };
  const RK = { 'A+': 0, C2: 0, C1: 0, A: 1, 'B+': 2, B2: 2, B: 3, '': 3, 'C+': 4, B1: 4, C: 5 };
  const NL = ['A+', 'A', 'B+', 'B', 'C+', 'C'], FL = ['C2', 'C1', 'B2', 'B1'];
  const DS = { 'A+': '70 hám joqarı', A: '65–69,99', 'B+': '60–64,99', B: '55–59,99', 'C+': '50–54,99', C: '46–49,99' };
  const MON = ['yan', 'fev', 'mar', 'apr', 'may', 'iyun', 'iyul', 'avg', 'sen', 'okt', 'noy', 'dek'];
  const MONL = ['yanvar', 'fevral', 'mart', 'aprel', 'may', 'iyun', 'iyul', 'avgust', 'sentyabr', 'oktyabr', 'noyabr', 'dekabr'];
  const MONIN = ['yanvarda', 'fevralda', 'martta', 'aprelde', 'mayda', 'iyunde', 'iyulde', 'avgustta', 'sentyabrde', 'oktyabrde', 'noyabrde', 'dekabrde'];
  const NW = { 2: 'eki', 3: 'úsh', 4: 'tórt', 5: 'bes', 6: 'altı', 7: 'jeti', 8: 'segiz' };
  // subject: [name, "from the subject"]
  const SUB = { ma: ['Matematika', 'matematikadan'], fiz: ['Fizika', 'fizikadan'], kim: ['Ximiya', 'ximiyadan'], bio: ['Biologiya', 'biologiyadan'], tar: ['Tariyx', 'tariyxtan'],
    geo: ['Geografiya', 'geografiyadan'], kaa: ['Qaraqalpaq tili', 'qaraqalpaq tilinen'], uz: ['Ózbek tili', 'ózbek tilinen'], ru: ['Rus tili', 'rus tilinen'] };
  const EN = 'Inglis tili (CEFR)';
  const FROM = { [EN]: 'inglis tilinen', IELTS: 'IELTS ten', SAT: 'SAT tan', 'Túrk tili (CEFR)': 'túrk tilinen' };
  Object.values(SUB).forEach(([n, f]) => { FROM[n] = f; });

  const esc = (v) => String(v ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const up = (s) => s.replace(/ı/g, 'Í').replace(/i/g, 'I').toUpperCase();
  const cap = (s) => (s[0] === 'i' ? 'I' : s[0].toUpperCase()) + s.slice(1);
  const num = (x) => String(x).replace('.', ',');
  const r1 = (x) => Math.round(x * 10) / 10;
  const pc = (a, b) => (b ? num(r1(100 * a / b).toFixed(1)) : '0') + '%';
  const dm = (d) => (d ? d.split('-').reverse().join('.') : '–');
  const day = (d) => `${+d.slice(8)}-${MONL[+d.slice(5, 7) - 1]}`;
  const uniq = (a) => [...new Set(a)];
  const join = (a) => (a.length < 2 ? a.join('') : a.slice(0, -1).join(', ') + ' hám ' + a[a.length - 1]);
  const swap = (n) => { const i = n.indexOf(' '); return i < 0 ? n : n.slice(i + 1) + ' ' + n.slice(0, i); };   // "Surname Name" -> "Name Surname"
  const groupBy = (a, f) => { const m = new Map(); a.forEach(x => { const k = f(x); if (!m.has(k)) m.set(k, []); m.get(k).push(x); }); return m; };
  // "98 i", "19 ı", "26 sı": the ending depends on the last word of the number when it is read aloud
  function nOf(n) {
    const u = n % 10, d = n % 100;
    if (n === 0) return 'i';
    if (u) return ['', 'i', 'si', 'i', 'i', 'i', 'sı', 'si', 'i', 'ı'][u];
    if (d) return { 10: 'ı', 20: 'sı', 30: 'ı', 40: 'ı', 50: 'i', 60: 'ı', 70: 'i', 80: 'i', 90: 'ı' }[d];
    return 'i';
  }
  const nI = (n) => `${n} ${nOf(n)}`;                                                   // 98 i
  const nIn = (n) => `${n} ${nOf(n)}n${/ı$/.test(nOf(n)) ? 'da' : 'de'}`;               // 98 inde

  const star = (x, y, r, fill, extra = '', rot = 0, k = .72) => {
    const p = [];
    for (let i = 0; i < 16; i++) { const q = i % 2 ? r * k : r, a = (rot + 22.5 * i) * Math.PI / 180; p.push((x + q * Math.sin(a)).toFixed(2) + ',' + (y - q * Math.cos(a)).toFixed(2)); }
    return `<polygon points="${p.join(' ')}" fill="${fill}" ${extra}/>`;
  };
  const badge = (l) => (l ? `<i class="bd" style="background:${LC[l] || LC['']};color:${LT[l] || '#fff'}">${esc(l)}</i>` : '<i class="bd nb">–</i>');
  const ED = ' contenteditable="plaintext-only" spellcheck="false"';   // words can be corrected on the page before saving
  const head = (t, lead) => `<h1${ED}>${esc(up(t))}</h1><p class="lead"${ED}>${esc(lead)}</p>`;
  const note = (t) => `<p class="note"${ED}>${esc(t)}</p>`;

  function prepare({ students, certs, classes, today }) {
    const year = classes.map(c => c.year_id).sort().pop();
    const cls = classes.filter(c => c.year_id === year).sort((a, b) => a.grade - b.grade || String(a.letter).localeCompare(String(b.letter)));
    const byId = {}; classes.forEach(c => { byId[c.id] = c; });
    const S = [], all = {};
    students.forEach(s => {
      const c = byId[s.current_class_id];
      const o = { id: s.id, name: s.full_name, cls: c ? c.name : '', grade: c ? c.grade : 0, g: s.gender, cur: s.status === 'studying' && !!c, status: s.status, left: s.left_on, certs: [] };
      all[s.id] = o; if (o.cur) S.push(o);
    });
    const R = [], old = [];
    certs.forEach(c => {
      const st = all[c.student_id]; if (!st) return;
      const k = { col: CERT.colOf(c.subject, c.cert_type), scope: c.scope, type: c.cert_type, subject: c.subject }, kd = CERT.kind(k);
      const foreign = kd === 'nat' && /chet til/i.test(c.cert_type || '');
      const sub = kd === 'sat' ? 'SAT' : kd === 'ielts' ? 'IELTS' : foreign ? (k.col === 'en' ? EN : /turk/i.test(c.subject) ? 'Túrk tili (CEFR)' : c.subject + ' (CEFR)') : (SUB[k.col] || [c.subject])[0];
      let res = c.result == null ? '' : String(c.result).trim(); if (kd === 'ielts' && res && !/[.,]/.test(res)) res += '.0';
      const r = { st, name: st.name, cls: st.cls, sub, col: k.col, nat: kd === 'nat' && !foreign, foreign, lv: kd === 'sat' ? '' : c.level || '', res, score: parseFloat(res.replace(',', '.')) || 0,
        a: c.valid_from || '', b: c.valid_to || '', exp: !!c.valid_to && c.valid_to < today, part: kd === 'sat' && CERT.satMath(k) };   // part = the record holds only the Maths half of a SAT
      if (st.cur) { R.push(r); st.certs.push(r); } else old.push(r);
    });
    S.sort((a, b) => a.name.localeCompare(b.name));
    S.forEach(s => s.certs.sort((a, b) => a.a.localeCompare(b.a)));
    return { S, R, old, cls: cls.map(c => ({ name: c.name, grade: c.grade, list: S.filter(s => s.cls === c.name) })).filter(c => c.list.length), today };
  }
  const val = (r) => (r.res ? num(r.res) + (r.part ? ' M' : '') : '–');

  function build(data) {
    const { S, R, old, cls, today } = prepare(data);
    const pub = !!data.pub, PART = 'M — SAT tıń tek matematika bólimi (800 balldan)' + (pub ? '.' : ': ulıwma ball portalǵa ele kirgizilmegen.');
    const P = [], T = S.length, N = R.length, H = S.filter(s => s.certs.length), NS = H.length;
    const FOOT = 'Kegeyli rayonı qánigelestirilgen mektebi';
    const page = (body, c = '', foot = true) => { P.push(`<section class="pg ${c}">${foot === false ? body : `<div class="fit">${body}</div><div class="ft"><span>${FOOT}</span><b>${P.length + 1}</b></div>`}</section>`); };
    const cnt = (f) => R.filter(f).length;
    const best = (l) => l.slice().sort((a, b) => (a.part - b.part) || b.score - a.score)[0];
    const top = R.filter(r => r.nat && (r.lv === 'A+' || r.lv === 'A'));
    const natN = cnt(r => r.nat), sy = +today.slice(5, 7) >= 9 ? +today.slice(0, 4) : +today.slice(0, 4) - 1;
    const long = `${today.slice(0, 4)}-jıl ${day(today)}`;
    const checks = {
      part: R.filter(r => r.part).map(r => ({ name: r.name, res: r.res })),
      nodate: R.filter(r => !r.a).map(r => ({ name: r.name, sub: r.sub })),
      nores: R.filter(r => !r.res).map(r => ({ name: r.name, sub: r.sub })),
      nogender: S.filter(s => !/^(fe)?male$/.test(s.g || '')).length
    };
    const stats = { T, N, NS, all: N + old.length, top: top.length };
    if (!N) return { pages: [], stats, checks };

    /* 1 · cover: one star = one certificate, better levels nearer the middle */
    {
      const o = R.slice().sort((a, b) => (RK[a.lv] ?? 3) - (RK[b.lv] ?? 3) || b.score - a.score);
      const st = Math.min(6.32, 90 / Math.sqrt(N + 18)); let g = '';
      o.forEach((r, i) => {
        const d = st * Math.sqrt(i + 18), a = 137.508 * i * Math.PI / 180;
        g += star(105 + d * Math.cos(a), 133 + d * Math.sin(a), [4.6, 4.2, 3.6, 3.2, 2.8, 2.5][RK[r.lv] ?? 3] * st / 6.32, LN[r.lv] || '#fff', '', 137.508 * i);
      });
      page(`<svg class="full" viewBox="0 0 210 297"><defs><radialGradient id="gl"><stop offset="0" stop-color="#3F4AA0"/><stop offset=".55" stop-color="#262E68"/><stop offset="1" stop-color="${NIGHT}"/></radialGradient></defs><circle cx="105" cy="133" r="128" fill="url(#gl)"/>${g}</svg>
<img class="cmark" src="/files/logo/kegeyli-mark-white-1024.png" alt=""><div class="ctop"><img src="/files/logo/kegeyli-logo-white-512.png" alt=""><div><b>KEGEYLI RAYONÍ<br>QÁNIGELESTIRILGEN MEKTEBI</b><span>Kegeyli District Specialized School</span></div></div>
<div class="ct"><h1${ED}>SERTIFIKATLAR<br>ESABATÍ</h1><p${ED}><b>Hár bir juldız — oqıwshılarımızdıń bir sertifikatı.</b> Dárejesi qansha joqarı bolsa, orayǵa sonsha jaqın. ${long}.</p></div>`, 'night cover', false);
    }

    /* 2 · main numbers on the school letterhead */
    {
      const kinds = [[natN, 'pánler boyınsha milliy sertifikat']].concat([...groupBy(R.filter(r => r.foreign), r => r.sub)].map(([k, l]) => [l.length, `${FROM[k] || k + ' boyınsha'} milliy sertifikat (CEFR)`]),
        [[cnt(r => r.sub === 'IELTS'), 'IELTS'], [cnt(r => r.sub === 'SAT'), 'SAT']]).filter(k => k[0]);
      const grad = groupBy(old.filter(r => r.st.status === 'graduated'), r => (r.st.left || '').slice(0, 4)), former = old.filter(r => r.st.status === 'former').length, other = old.length - former - old.filter(r => r.st.status === 'graduated').length;
      const ys = [...grad.keys()].filter(Boolean).sort().reverse(), nd = (grad.get('') || []).length;
      const seg = [[N, 'házirgi oqıwshılar']].concat(ys.slice(0, 3).map(y => [grad.get(y).length, `${y}-jıl pitkeriwshileri`]));
      const rest = ys.slice(3).reduce((s, y) => s + grad.get(y).length, 0) + nd; if (rest) seg.push([rest, 'basqa jıllardıń pitkeriwshileri']);
      if (former) seg.push([former, 'pitkeriwshiler hám basqa mektepke ótkenler']);   // the public data does not tell them apart
      if (other) seg.push([other, 'basqa mektepke ótkenler']);
      const col = [NAVY, '#9AA3DA', '#CDD2EE', GOLD, '#F7D47C', '#D9DDF0'];
      const mg = Math.max(...cls.map(c => c.grade)), last = S.filter(s => s.grade === mg), exp = R.filter(r => r.exp);
      page(`<div class="lh"><img src="/logo-512.png" alt=""><div><b>KEGEYLI RAYONÍ QÁNIGELESTIRILGEN MEKTEBI</b><span>Qaraqalpaqstan Respublikası, Kegeyli qalası, Kegeyli Gúzarı, 9-úy, 230500</span><span>ixm013@piima.uz · www.kegeyliqm.uz · +998 90 654 33 98</span></div></div>
<div class="g2"><div class="big"><b>${N}</b><span>sertifikat</span></div><div class="gt"><p class="lead"${ED}>Mektebimizde ${T} oqıwshı bilim aladı. Olardıń ${nIn(NS)} keminde bir milliy yamasa xalıqaralıq sertifikat bar.</p><p${ED}>Sertifikatlardıń ${join(kinds.map(([n, l]) => `${nI(n)} ${l}`))}.</p></div></div>
<div class="al"><h2>Mektep ashılǵannan beri: ${N + old.length} sertifikat</h2><div class="ab">${seg.map(([n], i) => `<div style="flex:${n};background:${col[i]};color:${i ? NIGHT : '#fff'}">${n / (N + old.length) > .06 ? `<b>${n}</b>` : ''}</div>`).join('')}</div><div class="ak">${seg.map(([n, l], i) => `<span><i style="background:${col[i]}"></i>${l}${n / (N + old.length) > .06 ? '' : ` (${n})`}</span>`).join('')}</div></div>
<div class="ph"><img src="/photos/school.jpg" alt=""></div>
<div class="st"><div><b>${pc(NS, T)}</b><span>oqıwshılardıń sertifikatı bar</span></div><div><b>${last.filter(s => s.certs.length).length} / ${last.length}</b><span>${mg}-klass oqıwshısında sertifikat bar</span></div><div><b>${top.length}</b><span>A+ hám A dárejeli sertifikat</span></div><div><b>${cnt(r => r.a >= sy + '-09-01')}</b><span>sertifikat usı oqıw jılında alınǵan</span></div></div>
${note(`Maǵlıwmatlar mektep portalınan ${today.slice(0, 4)}-jıl ${+today.slice(8)}-${MONIN[mI(today)]} alındı. Bir oqıwshıda bir neshe sertifikat bolıwı múmkin, hámmesi esapqa alınǵan. ${exp.length ? `${exp.length} sertifikattıń múddeti ótken, qalǵan ${N - exp.length} sertifikat kúshinde. ` : ''}Kelesi betlerde tek házirgi oqıwshılardıń ${N} sertifikatı kórsetilgen.`)}`, 'glance');
    }

    /* 3 · every student is a star */
    {
      const ry = Math.min(10.7, 178 / cls.length), sx = Math.min(5.05, 130 / Math.max(...cls.map(c => c.list.length))); let g = '', y = 6, pg = null;
      cls.forEach(c => {
        const h = c.list.filter(s => s.certs.length).length, n = c.list.length;
        if (c.grade >= 8 && pg !== null && c.grade !== pg) y += 3.4; pg = c.grade;
        g += `<text x="0" y="${y + 2}" class="cl">${esc(c.name)}</text>`;
        for (let i = 0; i < n; i++) g += star(19 + i * sx, y, 2.35 * sx / 5.05, i < h ? GOLD : '#2F3872');
        g += `<text x="152" y="${y + 2}" text-anchor="end" class="cn" fill="${h ? '#fff' : '#7F89CE'}">${h} / ${n}</text><text x="174" y="${y + 2}" text-anchor="end" class="cp" fill="${h ? GOLD : '#7F89CE'}">${Math.round(100 * h / n)}%</text>`;
        y += ry;
      });
      const gr = uniq(cls.map(c => c.grade)).sort((a, b) => b - a), rate = (k) => { const l = S.filter(s => s.grade === k); return [l.filter(s => s.certs.length).length, l.length]; };
      const young = gr.filter(k => k <= 7), none = young.length > 1 && young.every(k => !rate(k)[0]);
      page(head(`${T} oqıwshı, ${NS} altın juldız`, 'Hár bir juldız — bir oqıwshı. Altın juldız — sertifikatı bar oqıwshı.') + `<svg class="ch" viewBox="0 0 174 ${y.toFixed(0)}">${g}</svg>`
        + `<div class="tri">${gr.filter(k => k >= 8).slice(0, 4).map(k => `<div><b>${pc(...rate(k))}</b>${k}-klasslarda</div>`).join('')}</div>` + (none ? note(`${Math.min(...young)}–${Math.max(...young)}-klass oqıwshılarınan sertifikat ele talap etilmeydi.`) : ''), 'night');
    }

    /* 4 · subjects */
    const subs = [...groupBy(R, r => r.sub)].map(([k, l]) => ({ k, l, n: l.length, nat: l[0].nat, foreign: l[0].foreign })).sort((a, b) => b.n - a.n);
    const natS = subs.filter(s => s.nat), forS = subs.filter(s => s.foreign);
    {
      const area = subs.map(s => ({ k: s.k === 'IELTS' || s.k === EN ? 'Inglis tili' : s.k, n: s.n })).reduce((m, x) => { m[x.k] = (m[x.k] || 0) + x.n; return m; }, {});
      const [a, b] = Object.entries(area).filter(x => x[0] !== 'SAT').sort((x, y) => y[1] - x[1]);   // headline: the two biggest subjects
      const fr = (k) => (k === 'Inglis tili' ? 'inglis tilinen' : FROM[k] || k + ' boyınsha');
      const wi = ([k, n]) => `${fr(k)} ${n}${k === 'Inglis tili' && R.some(r => r.sub === 'IELTS') ? ' (IELTS penen birge)' : ''}`;
      const W = 122 / Math.max(...natS.concat(forS).map(s => s.n), 1), st = Math.min(15.4, 108 / Math.max(natS.length, 1)), bh = st * .747;
      const bar = (s, ls, y) => {
        let x = 38, o = `<text x="0" y="${(y + bh * .64).toFixed(1)}" class="sl">${esc(s.k.replace(' (CEFR)', ''))}</text>`;
        ls.concat(s.l.some(r => !ls.includes(r.lv)) ? [''] : []).forEach(l => {
          const n = s.l.filter(r => (l ? r.lv === l : !ls.includes(r.lv))).length; if (!n) return; const w = n * W;
          o += `<rect x="${(x + .25).toFixed(2)}" y="${y}" width="${Math.max(w - .5, .3).toFixed(2)}" height="${bh.toFixed(1)}" fill="${LC[l]}"/>` + (w > 1.8 ? `<text x="${(x + w / 2).toFixed(2)}" y="${(y + bh * .66).toFixed(1)}" text-anchor="middle" class="bn"${w < 4 ? ' style="font-size:3.3px"' : ''} fill="${LT[l]}">${n}</text>` : ''); x += w;
        });
        return o + `<text x="${(x + 3).toFixed(1)}" y="${(y + bh * .75).toFixed(1)}" class="bt">${s.n}</text>`;
      };
      const leg = (ls) => ls.map(l => `<span>${badge(l)}</span>`).join('');
      const usedF = FL.filter(l => forS.some(s => s.l.some(r => r.lv === l)));
      const t = natS.concat(forS).map(s => { const m = best(s.l); return `<tr><td>${esc(s.k)}</td><td>${s.n}</td><td>${uniq(s.l.map(r => r.st.id)).length}</td><td>${val(m)}</td><td>${esc(m.name)}</td></tr>`; }).join('');
      page(head(b ? `${a[0]} hám ${b[0][0].toLowerCase() + b[0].slice(1)} alda` : `${a[0]} alda`, b ? `${N} sertifikattıń ${nI(a[1] + b[1])} usı eki pánnen alınǵan: ${wi(a)}, ${wi(b)}.` : `${cap(wi(a))} sertifikat.`)
        + (natS.length ? `<div class="leg"><b>Pánler boyınsha milliy sertifikat</b>${leg(NL)}</div><svg class="ch" viewBox="0 0 174 ${(st * natS.length - 3).toFixed(0)}">${natS.map((s, i) => bar(s, NL, i * st)).join('')}</svg>` : '')
        + (forS.length ? `<div class="leg" style="margin-top:7mm"><b>${forS.length > 1 ? 'Shet tillerinen' : cap(FROM[forS[0].k] || 'shet tilinen')} milliy sertifikat (CEFR)</b>${leg(usedF)}</div><svg class="ch" viewBox="0 0 174 ${(st * forS.length - 3).toFixed(0)}">${forS.map((s, i) => bar(s, FL, i * st)).join('')}</svg>` : '')
        + `<table class="t sm"><tr><th>Pán</th><th>Sertifikat</th><th>Oqıwshı</th><th>Eń joqarı ball</th><th>Kim alǵan</th></tr>${t}</table>`);
    }

    /* 5 · pyramid of levels */
    if (natN) {
      const nl = NL.map(l => cnt(r => r.nat && r.lv === l)), rows = (w) => nl.reduce((a, n) => a + Math.max(1, Math.ceil(n / w)), 0);
      const w = [17, 22, 28, 36, 48, 64].find(x => rows(x) * 170 / x <= 118) || 80, q = 17 / w;   // more certificates: smaller stars, longer rows
      let g = '', y = 8;
      NL.forEach((l, li) => {
        const n = nl[li], k = Math.max(1, Math.ceil(n / w)), y0 = y;
        for (let j = 0; j < k; j++) { const m = Math.floor((n + j) / k); for (let i = 0; i < m; i++) g += star(92 + (i - (m - 1) / 2) * 7.5 * q, y, 3.65 * q, LN[l]); y += 10 * q; }
        const ym = (y0 + y - 10 * q) / 2, c = l === 'C' ? '#7580CF' : LN[l];
        g += `<text x="0" y="${ym + 4.6}" class="pl" fill="${c}">${l}</text><text x="174" y="${ym + 4}" text-anchor="end" class="pn">${n}</text>`; y += 12.5;
      });
      const hi = cnt(r => r.nat && NL.indexOf(r.lv) >= 0 && NL.indexOf(r.lv) < 4);
      page(head('Dárejeler shıńı', `Pánler boyınsha ${natN} milliy sertifikat. ${top.length ? `Shıńda — A+ hám A alǵan ${top.length} nátiyje.` : ''}`) + `<svg class="ch" style="margin-top:6mm" viewBox="0 0 174 ${y.toFixed(0)}">${g}</svg><div class="sc">${NL.map(l => `<div><b style="color:${l === 'C' ? '#7580CF' : LN[l]}">${l}</b><span>${DS[l]}</span></div>`).join('')}</div>`
        + note(`Astındaǵı sanlar — dárejege sáykes ball. B hám onnan joqarı dáreje alǵanlar: ${hi} sertifikat (${pc(hi, natN)}).`), 'night');
    }

    /* 6 · months: the last 14 */
    {
      const ym = (k) => { const x = +today.slice(0, 4) * 12 + +today.slice(5, 7) - 1 - k; return `${Math.floor(x / 12)}-${String(x % 12 + 1).padStart(2, '0')}`; };
      const mk = Array.from({ length: 14 }, (_, i) => ym(13 - i)), nm = (m) => cnt(r => r.a.slice(0, 7) === m), cs = mk.map(nm), mx = Math.max(...cs, 1);
      const sv = Math.min(4.05, 122 / mx), bx = 12.4, base = Math.max(70, 16 + mx * sv); let g = '', yr = '';
      mk.forEach((m, i) => {
        const x = 6 + i * bx, l = R.filter(r => r.a.slice(0, 7) === m).sort((a, b) => (RK[b.lv] ?? 3) - (RK[a.lv] ?? 3));
        l.forEach((r, j) => { g += star(x, base - 4 - j * sv, 1.95 * sv / 4.05, LC[r.lv] || LC['']); });
        if (l.length) g += `<text x="${x}" y="${(base - 6 - l.length * sv).toFixed(1)}" text-anchor="middle" class="mv">${l.length}</text>`;
        g += `<text x="${x}" y="${base + 5.5}" text-anchor="middle" class="ml">${MON[+m.slice(5) - 1]}</text>`;
        if (m.slice(0, 4) !== yr) { yr = m.slice(0, 4); g += `<text x="${x - 3}" y="${base + 11}" class="my">${yr}</text>`; }
      });
      g += `<line x1="0" x2="174" y1="${base}" y2="${base}" stroke="#B9BFE3" stroke-width=".3"/>`;
      const w3 = cs.map((_, i) => (i > 1 ? cs[i] + cs[i - 1] + cs[i - 2] : 0)), l3 = w3[13], strong = l3 > 0 && l3 === Math.max(...w3);   // headline: "most productive" only when it is true
      const im = cs.indexOf(mx), rest = N - cs.reduce((a, b) => a + b, 0), days = [...groupBy(R.filter(r => r.a.slice(0, 7) >= mk[0]), r => r.a)].sort((a, b) => b[1].length - a[1].length || b[0].localeCompare(a[0])).slice(0, 4);
      const subj = (l) => { const q = [...groupBy(l, r => r.sub.replace(' (CEFR)', ''))].sort((a, b) => b[1].length - a[1].length).map(x => (/^(IELTS|SAT)$/.test(x[0]) ? x[0] : x[0][0].toLowerCase() + x[0].slice(1))); return q.slice(0, 3).join(', ') + (q.length > 3 ? ' h.t.b.' : ''); };
      const mi = (m) => +m.slice(5) - 1;
      if (im >= 0) page(head(strong ?'Sońǵı úsh ay — eń ónimli dáwir' : 'Sertifikatlar aylar boyınsha', `${cap(MONL[mi(mk[11])])}, ${MONL[mi(mk[12])]} hám ${MONIN[mi(mk[13])]} ${l3} sertifikat alındı. Bir ayda eń kóp nátiyje ${mk[im].slice(0, 4)}-jıl ${MONL[mi(mk[im])]} ayında boldı: ${mx}.`)
        + `<svg class="ch" style="margin-top:4mm" viewBox="0 0 174 ${(base + 12).toFixed(0)}">${g}</svg><div class="ses"><h2>Eń kóp sertifikat bergen kúnler</h2>${days.map(([d, l]) => `<div><b>${l.length}</b><span>${day(d)} ${d.slice(0, 4)}<br>${esc(subj(l))}</span></div>`).join('')}</div>`
        + note(`Sertifikat berilgen sáne boyınsha.${rest ? ` Bunnan burın alınǵan yamasa sánesi kórsetilmegen ${rest} sertifikat grafikke kirmedi.` : ''}`));
    }

    /* 7 · the newest certificates: the last day with at least 5, otherwise the last 24 */
    {
      const dated = R.filter(r => r.a), dd = [...groupBy(dated, r => r.a)].filter(x => x[1].length >= 5).sort((a, b) => b[0].localeCompare(a[0]))[0];
      const near = dd && (Date.parse(today) - Date.parse(dd[0])) / 864e5 <= 60;
      let l = near ? dd[1] : dated.slice().sort((a, b) => b.a.localeCompare(a.a)).slice(0, 24); const n = l.length;
      const so = [...groupBy(l, r => r.sub)].sort((a, b) => b[1].length - a[1].length), ord = so.map(x => x[0]);
      l = l.slice().sort((a, b) => ord.indexOf(a.sub) - ord.indexOf(b.sub) || b.score - a.score);
      const first = uniq(l.filter(r => !r.st.certs.some(c => !c.a || c.a < r.a)).map(r => r.st.id)).length;
      const lead = cap(so.map(([k, x]) => `${FROM[k] || k + ' boyınsha'} ${x.length}`).join(', ')) + '.' + (first ? ` ${first} oqıwshı ushın bul — birinshi sertifikat.` : '');
      if (n) page(head(near ? `${day(dd[0])}: ${n} jańa sertifikat` : `Sońǵı ${n} sertifikat`, lead)
        + `<div class="nw">${l.slice(0, 32).map(r => `<div><svg viewBox="-12 -12 24 24">${star(0, 0, 11.6, LC[r.lv] || LC[''])}<text y="2.9" text-anchor="middle" fill="${LT[r.lv] || '#fff'}">${esc(r.lv || r.sub)}</text></svg><div><b>${esc(r.name)}</b><span>${esc(r.cls)} · ${esc(r.sub.replace(' (CEFR)', ''))}</span><em>${val(r)}</em></div></div>`).join('')}</div>` + (n > 32 ? note(`Taǵı ${n - 32} sertifikat tolıq dizimde.`) : ''));
    }

    /* 8 · best results */
    if (top.length) {
      const tp = top.slice().sort((a, b) => b.score - a.score), ap = tp.filter(r => r.lv === 'A+'), bigs = (ap.length ? ap : tp).slice(0, 8), more = tp.filter(r => !bigs.includes(r));
      const two = [...groupBy(ap, r => r.st.id)].map(x => x[1]).filter(l => uniq(l.map(r => r.sub)).length > 1), k = two.length ? uniq(two.map(l => uniq(l.map(r => r.sub)).length)) : [];
      const lead = ap.length ? `A+ dárejesin alǵan ${ap.length} nátiyje.${two.length && two.length <= 3 ? ` ${join(two.map(l => swap(l[0].name)))} bul shıńǵa ${k.length === 1 ? NW[k[0]] : 'bir neshe'} pánnen shıqtı.` : ''}` : `A dárejesin alǵan ${tp.length} nátiyje.`;
      page(head('Altın nátiyjeler', lead) + `<div class="gold">${bigs.map((r, i) => `<div><svg viewBox="-12 -12 24 24">${star(0, 0, 11.6, GOLD)}<text y="3.4" text-anchor="middle">${i + 1}</text></svg><b>${esc(r.name)}</b><span>${esc(r.cls)} · ${esc(r.sub)}</span><em>${val(r)}</em></div>`).join('')}</div>`
        + (more.length ? `<h2>${more.every(r => r.lv === 'A') ? 'A dárejesi' : 'A+ hám A dárejesi'}</h2><table class="t dk">${more.slice(0, 18).map((r, i) => `<tr><td>${bigs.length + i + 1}</td><td><b>${esc(r.name)}</b></td><td>${esc(r.cls)}</td><td>${esc(r.sub)}</td><td>${badge(r.lv)}</td><td class="n">${val(r)}</td></tr>`).join('')}</table>` : '')
        + (more.length > 18 ? note(`Taǵı ${more.length - 18} nátiyje tolıq dizimde.`) : ''), 'night');
    }

    /* 9 · retakes */
    {
      const pairs = [];
      H.forEach(s => groupBy(s.certs.filter(r => r.a && r.score && !r.part), r => r.sub).forEach((v, k) => { if (v.length > 1) pairs.push({ s, k, v, d: v[v.length - 1].score - v[0].score }); }));
      if (pairs.length >= 3) {
        const imp = pairs.filter(p => p.d > 0), nat = pairs.filter(p => p.v[0].nat && p.d > 0);
        const ms = [...groupBy(nat, p => p.k)].sort((a, b) => b[1].length - a[1].length)[0];
        const b12 = pairs.filter(p => p.v[0].foreign && p.v[0].lv === 'B1' && /^(B2|C)/.test(p.v[p.v.length - 1].lv)).sort((a, b) => b.d - a.d);
        const sat = pairs.filter(p => p.k === 'SAT' && p.d > 0).sort((a, b) => b.d - a.d)[0], bg = nat.slice().sort((a, b) => b.d - a.d)[0];
        let chart = '';
        if (ms) {
          const ser = ms[1].slice().sort((a, b) => b.d - a.d).slice(0, 4), pts = ser.flatMap(p => p.v), t0 = Date.parse(pts.map(r => r.a).sort()[0].slice(0, 7) + '-01'), t1 = Math.max(Date.parse(pts.map(r => r.a).sort().pop()), t0 + 90 * 864e5);
          const hi = Math.max(78, ...pts.map(r => r.score + 3)), X = (d) => 14 + (Date.parse(d) - t0) / (t1 - t0) * 104, Y = (v) => 104 - (v - 45) / (hi - 45) * 100, C4 = [NAVY, '#C8860D', '#8A4B9E', '#5D68B8']; let g = '';
          [[70, hi, 'A+'], [65, 70, 'A'], [60, 65, 'B+'], [55, 60, 'B'], [50, 55, 'C+'], [46, 50, 'C']].forEach(([a, b, l]) => { g += `<rect x="0" y="${(Y(b) + .2).toFixed(1)}" width="128" height="${(Y(a) - Y(b) - .4).toFixed(1)}" fill="${l[0] === 'A' ? '#FDF3D9' : '#EEF0F9'}"/><text x="2" y="${((Y(a) + Y(b)) / 2 + 1.6).toFixed(1)}" class="bl">${l}</text>`; });
          const span = (t1 - t0) / 864e5 / 30.4, step = Math.max(1, Math.ceil(span / 6)), d0 = new Date(t0);
          for (let i = 0, py = ''; ; i += step) { const d = new Date(Date.UTC(d0.getUTCFullYear(), d0.getUTCMonth() + i, 1)); if (+d > t1) break; const y = String(d.getUTCFullYear()); g += `<text x="${X(d.toISOString().slice(0, 10)).toFixed(1)}" y="109" class="ml">${MON[d.getUTCMonth()]}${y !== py ? ' ' + y : ''}</text>`; py = y; }
          const lab = ser.map((p, i) => ({ p, c: C4[i], y: Y(p.v[p.v.length - 1].score) })).sort((a, b) => a.y - b.y);
          lab.forEach((l, i) => { l.y = Math.max(l.y, i ? lab[i - 1].y + 10 : 4); }); const ov = lab[lab.length - 1].y - 100; if (ov > 0) for (let i = lab.length - 1, lim = 100; i >= 0; i--, lim -= 10) lab[i].y = Math.min(lab[i].y, lim);
          lab.forEach(({ p, c, y }) => {
            const e = p.v[p.v.length - 1], pt = (r) => `${X(r.a).toFixed(1)},${Y(r.score).toFixed(1)}`;
            g += `<polyline points="${p.v.map(pt).join(' ')}" fill="none" stroke="${c}" stroke-width="1" stroke-linejoin="round"/><line x1="${(X(e.a) + 3).toFixed(1)}" y1="${Y(e.score).toFixed(1)}" x2="130" y2="${(y - .5).toFixed(1)}" stroke="${c}" stroke-width=".3"/>` + p.v.map(r => star(X(r.a), Y(r.score), 2.5, c, 'stroke="#fff" stroke-width=".5"')).join('')
              + `<text x="131" y="${y.toFixed(1)}" class="nm" fill="${NIGHT}">${esc(swap(p.s.name))}</text><text x="131" y="${(y + 4.4).toFixed(1)}" class="nv">${val(p.v[0])} → ${val(e)}</text>`;
          });
          chart = `<h3 class="h3">${cap(FROM[ms[0]] || ms[0])} ósiw, ball</h3><svg class="ch" viewBox="0 0 174 111">${g}</svg>`;
        }
        const box = sat ? `<h2>SAT: eń úlken ósiw</h2><b>+${sat.d}</b><p${ED}>${esc(swap(sat.s.name))} (${esc(sat.s.cls)}) ${sat.v[0].a.slice(0, 4)}-jıl ${MONIN[mI(sat.v[0].a)]} ${sat.v[0].res}, ${sat.v[sat.v.length - 1].a.slice(0, 4)}-jıl ${MONIN[mI(sat.v[sat.v.length - 1].a)]} ${sat.v[sat.v.length - 1].res} ball aldı.</p>`
          : bg ? `<h2>Eń úlken ósiw</h2><b>+${num(r1(bg.d))}</b><p${ED}>${esc(swap(bg.s.name))} (${esc(bg.s.cls)}) ${esc(FROM[bg.k] || bg.k)} ${day(bg.v[0].a)} ${bg.v[0].a.slice(0, 4)}: ${val(bg.v[0])}, ${day(bg.v[bg.v.length - 1].a)} ${bg.v[bg.v.length - 1].a.slice(0, 4)}: ${val(bg.v[bg.v.length - 1])} ball.</p>` : '';
        page(head(imp.length * 2 > pairs.length ? 'Qayta tapsırıw nátiyje beredi' : 'Qayta tapsırıw nátiyjeleri', `Bir pánnen eki hám onnan kóp sertifikat alǵan ${pairs.length} jaǵdaydıń ${nIn(imp.length)} sońǵı ball birinshisinen joqarı.`) + chart
          + `<div class="two"><div>${b12.length ? `<h2>B1 den B2 ge ótken ${b12.length} oqıwshı</h2><ul class="ul">${b12.slice(0, 9).map(p => `<li><b>${esc(p.s.name)}</b><span>${esc(p.s.cls)}</span><em>${val(p.v[0])} → ${val(p.v[p.v.length - 1])}</em></li>`).join('')}</ul>` : ''}</div><div class="sat">${box}</div></div>`);
      }
    }

    /* 10 · international certificates */
    {
      const il = R.filter(r => r.sub === 'IELTS').sort((a, b) => b.score - a.score || a.exp - b.exp), sl = R.filter(r => r.sub === 'SAT').sort((a, b) => a.part - b.part || b.score - a.score), en = R.filter(r => r.sub === EN).sort((a, b) => b.score - a.score).slice(0, 5);
      const hb = (rs, hi) => {
        let o = '', y = 0;
        rs.slice(0, 6).forEach(r => {
          const w = 96 * r.score / hi, f = !r.part && r.score === rs[0].score ? GOLD : '#7580CF';
          o += `<text x="0" y="${y + 4.6}" class="hn">${esc(r.name)}${r.exp ? ' *' : ''}</text><text x="0" y="${y + 9}" class="hc">${esc(r.cls)}${r.a ? ` · ${MON[mI(r.a)]} ${r.a.slice(0, 4)}` : ''}</text><rect x="50" y="${y + .6}" width="${w.toFixed(1)}" height="9" fill="${f}"/><text x="${(53 + w).toFixed(1)}" y="${y + 8.3}" class="hv">${val(r)}</text>`; y += 14.5;
        });
        return `<svg class="ch" viewBox="0 0 174 ${y - 3}">${o}</svg>`;
      };
      const full = sl.filter(r => !r.part);
      if (il.length + sl.length) page(head('Dúnyaǵa ashılǵan esik', `${join([[il.length, 'IELTS'], [sl.length, 'SAT']].filter(x => x[0]).map(x => x.join(' ')))} nátiyjesi shet el universitetlerine jol ashadı. Eń joqarısı: ${join([il[0] && `IELTS ${val(il[0])}`, full[0] && `SAT ${val(full[0])}`].filter(Boolean))}.`)
        + (il.length ? '<h2 class="in">IELTS Academic</h2>' + hb(il, 9) : '') + (sl.length ? '<h2 class="in">Digital SAT</h2>' + hb(sl, 1600) : '')
        + (en.length ? `<h2 class="in">Inglis tili (CEFR): eń joqarı ball</h2><div class="en">${en.map(r => `<div><b>${val(r)}</b><span>${esc(r.name)}<br>${esc(r.cls)} · ${esc(r.lv)}</span></div>`).join('')}</div>` : '')
        + note([il.some(r => r.exp) ? '* IELTS sertifikatınıń múddeti ótken: ol 2 jıl ámel etedi.' : '', sl.some(r => r.part) ? PART : ''].filter(Boolean).join(' ')), 'night');
    }

    /* 11 · students with three subjects and more, girls and boys */
    {
      const key = (r) => (r.sub === EN ? 'Inglis tili' : r.sub.replace(' (CEFR)', '')), nk = (s) => uniq(s.certs.map(key)).length;
      const order = ['Matematika', 'Fizika', 'Ximiya', 'Biologiya', 'Tariyx', 'Geografiya', 'Qaraqalpaq tili', 'Ózbek tili', 'Rus tili', 'Inglis tili', 'IELTS', 'SAT'], used = uniq(R.map(key)), cols = order.filter(k => used.includes(k)).concat(used.filter(k => !order.includes(k)));
      const pw = (s) => s.certs.reduce((a, r) => a + 6 - (RK[r.lv] ?? 3), 0), ms = H.filter(s => nk(s) >= 3).sort((a, b) => nk(b) - nk(a) || pw(b) - pw(a)), show = ms.slice(0, 12);
      const cx = (i) => 58 + i * 108 / Math.max(cols.length - 1, 1); let g = cols.map((c, i) => `<text transform="translate(${(cx(i) + 1.2).toFixed(1)},25) rotate(-55)" class="ch1">${esc(c)}</text>`).join(''), y = 34;
      show.forEach(s => {
        const b = {}; s.certs.forEach(r => { const k = key(r); if (!b[k] || best([b[k], r]) === r) b[k] = r; }); const ix = cols.map((c, i) => (b[c] ? i : -1)).filter(i => i >= 0);
        g += `<text x="0" y="${(y + .4).toFixed(1)}" class="nm">${esc(s.name)}</text><text x="0" y="${(y + 4.6).toFixed(1)}" class="nv">${esc(s.cls)}</text><line x1="${cx(ix[0])}" x2="${cx(ix[ix.length - 1])}" y1="${y}" y2="${y}" stroke="#B9BFE3" stroke-width=".5"/>`;
        cols.forEach((c, i) => { const r = b[c]; g += r ? star(cx(i), y, 5.3, LC[r.lv] || LC[''], '', 0, .78) + `<text x="${cx(i)}" y="${(y + 1.2).toFixed(1)}" text-anchor="middle" class="stt" fill="${LT[r.lv] || '#fff'}">${/IELTS|SAT/.test(c) ? val(r) : esc(r.lv || val(r))}</text>` : `<circle cx="${cx(i)}" cy="${y}" r=".6" fill="#CDD2EE"/>`; });
        y += 14.4;
      });
      const gs = [['female', 'qızdan'], ['male', 'uldan']].map(([k, w]) => { const l = S.filter(s => s.g === k); return { n: l.filter(s => s.certs.length).length, t: l.length, w }; }), okG = gs[0].t && gs[1].t && checks.nogender <= T * .02;
      const eq = okG && Math.abs(gs[0].n / gs[0].t - gs[1].n / gs[1].t) < .05;   // headline: "side by side" only within 5 points
      const lead1 = ms.length && ms.filter(s => nk(s) === nk(ms[0]));
      if (ms.length) page(head(`Kóp qırlı ${ms.length} oqıwshı`, `Úsh hám onnan kóp baǵdar boyınsha sertifikatı bar oqıwshılar.${nk(ms[0]) > 3 && lead1.length <= 3 ? ` ${join(lead1.map(s => swap(s.name)))} — ${NW[nk(ms[0])] || nk(ms[0])} baǵdar boyınsha.` : ''}`) + `<svg class="ch" viewBox="0 0 174 ${(y - 5).toFixed(0)}">${g}</svg>`
        + (okG ? `<div class="gen"><h2>${eq ? 'Qızlar hám ullar teń qádem taslaydı' : 'Qızlar hám ullar'}</h2>${gs.map(x => `<div><b>${x.n}</b><span>${x.t} ${x.w}<br>${pc(x.n, x.t)}</span></div>`).join('')}</div>` : '')
        + note('Hár pánnen eń joqarı nátiyje kórsetilgen.' + (ms.length > 12 ? ` Dizimde birinshi 12 oqıwshı.` : '') + (show.some(s => s.certs.some(r => r.part)) ? ' ' + PART : '')));
    }

    /* 12 · next steps: fixed rules, only those that apply (staff only) */
    if (!pub) {
      const A = [], gr = uniq(cls.map(c => c.grade)).sort((a, b) => b - a), seniors = cls.filter(c => gr.slice(0, 2).includes(c.grade)), no = seniors.map(c => [c.name, c.list.filter(s => !s.certs.length).length]).filter(x => x[1]), nn = no.reduce((a, x) => a + x[1], 0);
      if (nn) A.push([nn, 'oqıwshıda ele sertifikat joq', `${Math.min(...seniors.map(c => c.grade))}–${Math.max(...seniors.map(c => c.grade))}-klasslarda ${seniors.reduce((a, c) => a + c.list.length, 0)} oqıwshı bar. Sertifikatı joqlar: ${no.map(x => `${x[0]}: ${x[1]}`).join(', ')}.`, 'Hár biri menen jeke sóylesip, bir pán hám imtixan sánesin tańlaw.']);
      const nine = cls.filter(c => c.grade === gr[2]).map(c => ({ c, h: c.list.filter(s => s.certs.length).length })).sort((a, b) => a.h / a.c.list.length - b.h / b.c.list.length)[0];
      if (nine && nine.h < nine.c.list.length) { const o = cls.filter(c => c.grade === gr[2] && c !== nine.c); A.push([nine.c.list.length - nine.h, nine.h ? `oqıwshı ${nine.c.name} klassta ele sertifikat almaǵan` : `oqıwshı ${nine.c.name} klassta, sertifikat joq`, o.length ? `Parallel klasslarda sertifikatı barlar: ${o.map(c => `${c.name}: ${c.list.filter(s => s.certs.length).length}`).join(', ')}.` : '', `${nine.c.name} klass ushın tayarlıq toparın ashıw.`]); }
      const eng = H.map(s => s.certs.filter(r => r.sub === EN || r.sub === 'IELTS')).filter(l => l.length && l.every(r => r.lv === 'B1')).length, moved = H.filter(s => { const l = s.certs.filter(r => r.sub === EN); return l.some(r => r.lv === 'B1') && l.some(r => /^(B2|C)/.test(r.lv)); }).length;
      if (eng) A.push([eng, 'oqıwshınıń inglis tili B1 dárejesinde', moved ? `${moved} oqıwshı B1 den B2 ge ótip úlgerdi, demek bul maqset qoldan keledi.` : 'Kelesi maqset — B2 dárejesi.', 'B2 ge tayarlıq toparı hám kelesi imtixan.']);
      const cn = Object.keys(SUB).map(k => ({ k, n: cnt(r => r.nat && r.col === k) })), zero = cn.filter(x => !x.n), low = cn.filter(x => x.n).sort((a, b) => a.n - b.n)[0];
      if (low && (low.n < 10 || zero.length)) A.push([low.n, `sertifikat ${SUB[low.k][1]} alınǵan, bul az`, zero.length ? `${cap(join(zero.map(x => SUB[x.k][1])))} házirgi oqıwshılarda sertifikat joq.` : 'Bul — pánler arasında eń az kórsetkish.', zero.concat(low).some(x => /kim|bio/.test(x.k)) ? 'Medicina baǵdarın tańlaǵan oqıwshılardan baslaw.' : 'Usı pándi tańlaǵan oqıwshılardan baslaw.']);
      const near = uniq(H.flatMap(s => [...groupBy(s.certs.filter(r => r.nat), r => r.sub).values()].map(best).filter(r => r.lv === 'C+' && r.score >= 54).map(r => r.name))).sort();
      if (near.length) A.push([near.length, 'oqıwshı B dárejesine bir ballday jetpey qaldı', near.slice(0, 10).join(', ') + (near.length > 10 ? ` hám taǵı ${near.length - 10}` : '') + '.', 'Qayta tapsırıwdı usınıw: 55 ball — B dárejesi.']);
      if (A.length) page(head('Kelesi qádemler', `Sanlar qay jerde ósiw múmkinligin de kórsetedi. Tómende — ${NW[A.length] || A.length} baǵdar hám usınıslar.`)
        + `<div class="nx">${A.map(([a, t, d, u]) => `<div><b>${a}</b><div><h2${ED}>${esc(t)}</h2><p${ED}>${esc(d)}</p><p class="us"><i>Usınıs</i><span${ED}>${esc(u)}</span></p></div></div>`).join('')}</div>`);
    }

    /* full list by class (row heights are fixed in the CSS, so the pages can be filled by counting) */
    const LIM = 243, HR = 5.05, QH = 14.6;   // QH = least height of a student with a QR code: smaller codes do not scan well from paper
    const QRL = pub && data.pages && data.qr, urlOf = s => (QRL && data.pages[s.name + '|' + s.cls]) || '', cols = QRL ? 8 : 7;
    {
      const pgs = []; let cur = '', h = 0, k = 0; const flush = () => { pgs.push(cur); cur = ''; h = 0; };
      cls.slice().sort((a, b) => b.grade - a.grade).forEach(c => {
        const ss = c.list.filter(s => s.certs.length); let first = true;
        ss.forEach(s => {
          const v = s.certs.slice().sort((a, b) => a.sub.localeCompare(b.sub) || a.a.localeCompare(b.a)), rh = Math.max(HR, urlOf(s) ? QH / v.length : 0), need = v.length * rh + (first ? 11.5 + (ss.length > 1 ? 2 * HR : 0) : 0);
          if (h && h + need > LIM - (pgs.length ? 0 : 14)) flush();
          if (first || !h) { cur += `<tr class="ch"><td colspan="${cols}"><b>${esc(c.name)}</b> ${first ? `${ss.length} oqıwshı, ${ss.reduce((a, x) => a + x.certs.length, 0)} sertifikat` : '(dawamı)'}</td></tr>`; h += 11.5; }
          first = false; k++;
          v.forEach((r, j) => { cur += `<tr class="${j ? '' : 'f'}"${rh > HR ? ` style="height:${rh.toFixed(2)}mm"` : ''}>${j ? '' : `<td rowspan="${v.length}" class="i">${k}</td><td rowspan="${v.length}" class="nmc">${esc(s.name)}</td>`}<td>${esc(r.sub)}</td><td>${badge(r.lv)}</td><td class="n">${val(r)}</td><td class="d">${dm(r.a)}</td><td class="d">${dm(r.b)}${r.exp ? ' *' : ''}</td>${QRL && !j ? `<td rowspan="${v.length}" class="qr">${urlOf(s) ? `<a href="${esc(urlOf(s))}">${data.qr.svg(urlOf(s), { ecl: 'M', border: 2, dark: '#161B40' })}</a>` : ''}</td>` : ''}</tr>`; h += rh; });
        });
      });
      flush();
      const hd = '<tr class="hd"><th></th><th>Oqıwshı</th><th>Pán / sertifikat</th><th>Dáreje</th><th class="n">Ball</th><th class="d">Berilgen</th><th class="d">Múddeti</th>' + (QRL ? '<th class="qr">Tekseriw</th>' : '') + '</tr>';
      pgs.forEach((b, i) => page((i ? '<div class="rh">Tolıq dizim: klasslar boyınsha</div>' : head('Tolıq dizim: klasslar boyınsha', `${NS} oqıwshı hám olardıń ${N} sertifikatı.${QRL ? ' QR kod oqıwshınıń mektep saytındaǵı betin ashadı: sertifikatların sol jerde tekseriw múmkin.' : ''}`)) + `<table class="ls${QRL ? ' wq' : ''}">${hd}${b}</table>`
        + (/ \*<|\d M</.test(b) ? note([/ \*</.test(b) ? '* Sertifikattıń múddeti ótken.' : '', /\d M</.test(b) ? PART : ''].filter(Boolean).join(' ')) : ''), 'list'));
    }
    /* full list by subject, two columns (staff only: it ranks everybody) */
    if (!pub) {
      const cs = []; let cur = '', h = 0; const lim = () => LIM + 6 - (cs.length < 2 ? 8.8 : 0);
      natS.concat(forS, subs.filter(s => !s.nat && !s.foreign)).forEach(s => {
        const v = s.l.slice().sort((a, b) => a.part - b.part || b.score - a.score);
        v.forEach((r, i) => {
          const need = HR + (i ? 0 : 12 + 2 * HR); let nw = false;
          if (h + need > lim()) { cs.push(cur); cur = ''; h = 0; nw = true; }
          if (!i || nw) { cur += `<div class="sh"><b>${esc(s.k)}</b><span>${i ? 'dawamı' : v.length + ' sertifikat'}</span></div>`; h += 12; }
          cur += `<div class="sr"><i>${i + 1}</i><b>${esc(r.name)}</b><span>${esc(r.cls)}</span>${r.lv ? badge(r.lv) : '<i class="bd"></i>'}<em>${val(r)}</em></div>`; h += HR;
        });
      });
      cs.push(cur);
      for (let i = 0; i < cs.length; i += 2) page((i ? '<div class="rh">Tolıq dizim: pánler boyınsha</div>' : head('Tolıq dizim: pánler boyınsha', 'Hár bir pán ishinde sertifikatlar ball boyınsha, joqarıdan tómenge.')) + `<div class="cc"><div>${cs[i]}</div><div>${cs[i + 1] || ''}</div></div>`, 'list');
    }
    page(`<img class="bimg" src="/photos/school.jpg" alt=""><div class="bk"><img src="/files/logo/kegeyli-logo-white-1024.png" alt=""><h1${ED}>HÁR BIR SERTIFIKAT —<br>JAŃA MÚMKINSHILIK</h1><p>Qaraqalpaqstan Respublikası, Kegeyli qalası,<br>Kegeyli Gúzarı, 9-úy, 230500</p><p>www.kegeyliqm.uz · ixm013@piima.uz · +998 90 654 33 98</p></div>`, 'night back', false);
    return { pages: P, stats, checks };
  }
  // cert_matrix() (public, sql/28-31) -> the input of build(); former students come without names, gender is not public
  function fromMatrix(m) {
    const names = [...new Set(m.s.map(r => r[1]))], classes = names.map((n, i) => ({ id: i + 1, year_id: 'now', name: n, grade: parseInt(n, 10) || 0, letter: n.split('-')[1] || '' }));
    const students = m.s.map((r, i) => ({ id: i, full_name: r[0], current_class_id: names.indexOf(r[1]) + 1, status: 'studying' })).concat({ id: 'old', full_name: '', status: 'former' });
    const certs = m.c.map(r => ({ student_id: r[0], subject: r[1], scope: r[2], cert_type: r[3], level: r[4], result: r[5], valid_to: r[6], valid_from: r[7] }))
      .concat((m.h || []).map(r => ({ student_id: 'old', subject: r[0], scope: r[1], cert_type: r[2], level: r[3], valid_from: r[4] })));
    return { classes, students, certs };
  }
  // in the page: a sheet with more rows than usual is made a little smaller instead of being cut off
  function fit(doc) {
    doc.querySelectorAll('.pg > .fit').forEach(f => {
      f.style.zoom = 1;
      const room = f.parentElement.querySelector('.ft').offsetTop - f.offsetTop - 6;
      for (let k = 1; f.getBoundingClientRect().height > room && k > .5;) { k -= .02; f.style.zoom = k.toFixed(2); }
    });
  }
  const mI = (d) => +d.slice(5, 7) - 1;
  return { build, prepare, fromMatrix, fit, nI, nIn };
})(typeof CERT !== 'undefined' ? CERT : require('./cert-core.js'));
if (typeof module !== 'undefined') module.exports = CMAG;
