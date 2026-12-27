/* ===== School profile for universities: numbers and layout =====
   Plain JS without a page or database, tested in tests/unit/school_profile_test.js. Page: schoolprofile.js.
   SPC.numbers(raw)          → M: every number of the profile (totals only, never a name)
   SPC.checks(M, F)          → [{ k, s: ok | warn | miss, n… }]: what is ready, what a person must look at
   SPC.layout(M, F, o)       → { pages: [{ w, h, ops }], scale, over }: ONE list of drawing steps for the preview (SVG) and the PDF
   Nothing is guessed: a number that is not known is left out of the paper and named in checks(). The paper is always English. */
var SPC = (function () {
  var SUBJ = [   // key, name on the paper, name in the timetable, names in the PIIMA journal
    ['math', 'Mathematics', 'Matematika', ['matematika', 'algebra', 'geometriya']], ['phys', 'Physics', 'Fizika', ['fizika']], ['chem', 'Chemistry', 'Ximiya', ['kimyo', 'ximiya']],
    ['bio', 'Biology', 'Biologiya', ['biologiya']], ['cs', 'Computer science', 'Informatika', ['informatika']], ['en', 'English', 'Inglis til', ['ingliz tili']],
    ['kaa', 'Karakalpak language and literature', 'Ana til', ['ona tili', 'adabiyot']], ['uz', 'Uzbek language', 'Ozbek til', ['ozbek tili davlat tili', 'ozbek tili']],
    ['ru', 'Russian language', 'Russ til', ['rus tili']], ['hist', 'History', 'Tariyx', ['jahon tarixi', 'ozbekiston tarixi', 'qoraqalpogiston tarixi', 'tarix']],
    ['geo', 'Geography', 'Geografiya', ['geografiya']], ['tech', 'Technology', 'Texnologiya', []], ['art', 'Art', 'ART', []], ['pe', 'Physical education', 'Dene tarbiya', []],
    ['mil', 'Pre-conscription training', 'JSHSHT', []], ['char', 'Character education', 'Tarbiya', []], ['car', 'Career guidance', 'Kelajak soati', []]];
  var NAT = [['ma', 'Mathematics'], ['fiz', 'Physics'], ['kim', 'Chemistry'], ['bio', 'Biology'], ['tar', 'History'], ['kaa', 'Karakalpak language and literature'], ['uz', 'Uzbek language and literature'], ['ru', 'Russian language and literature'], ['geo', 'Geography']];
  var LV = ['A+', 'A', 'B+', 'B', 'C+', 'C'];
  var num = function (v) { var s = String(v == null ? '' : v).trim().replace(',', '.'); return /^\d+(\.\d+)?$/.test(s) ? +s : null; };
  var sum = function (l) { return l.reduce(function (a, b) { return a + b; }, 0); };
  var median = function (l) { var s = l.slice().sort(function (a, b) { return a - b; }), n = s.length; return n ? (s[(n - 1) >> 1] + s[n >> 1]) / 2 : null; };
  var jnorm = function (x) { return String(x || '').toLowerCase().replace(/[ʻʼ'‘’`]/g, '').replace(/[^a-z0-9 ]+/g, ' ').replace(/\s+/g, ' ').trim(); };
  var jkey = function (s) { var n = jnorm(s), r = SUBJ.filter(function (x) { return x[3].indexOf(n) >= 0; })[0]; return r ? r[0] : null; };
  var to5 = function (x) { return x >= 8.5 ? 5 : x >= 7 ? 4 : x >= 5 ? 3 : 2; };   // the same bands as the transcripts (letters-batch.js)
  function natCol(s) { s = String(s || '').toLowerCase(); return /qoraqalpoq|qaraqalpaq/.test(s) ? 'kaa' : /tarix/.test(s) ? 'tar' : /rus tili/.test(s) ? 'ru' : /o.?zb/.test(s) ? 'uz' : /kimyo/.test(s) ? 'kim' : /fizika/.test(s) ? 'fiz' : /biolog/.test(s) ? 'bio' : /geograf/.test(s) ? 'geo' : /matem/.test(s) ? 'ma' : null; }

  // weekly lessons of grades 9–11; classes with the same week share a column
  function courses(tt) {
    var cols = [], C = (tt && tt.classes) || {};
    [9, 10, 11].forEach(function (g) {
      Object.keys(C).filter(function (c) { return c.split('-')[0] === String(g); }).sort().forEach(function (c) {
        var h = {}, days = Object.keys(C[c]);
        days.forEach(function (d) { Object.keys(C[c][d]).forEach(function (n) {
          var names = C[c][d][n].map(function (x) { return x[0]; }).filter(function (x, i, a) { return a.indexOf(x) === i; });
          names.forEach(function (s) { var r = SUBJ.filter(function (q) { return q[2] === s; })[0], k = r ? r[0] : '?' + s; h[k] = (h[k] || 0) + 1 / names.length; }); }); });
        var sig = JSON.stringify(Object.keys(h).sort().map(function (k) { return [k, h[k]]; }));
        var same = cols.filter(function (x) { return x.g === g && x.sig === sig; })[0];
        if (same) same.cls.push(c.split('-')[1]); else cols.push({ g: g, cls: [c.split('-')[1]], h: h, sig: sig, total: sum(Object.keys(h).map(function (k) { return h[k]; })), sci: (h.chem || 0) + (h.bio || 0) >= 8 });
      });
    });
    cols.forEach(function (c) { delete c.sig; });
    return cols;
  }

  // raw = { base, students:[{status, class_id, left_on}], classes:[{id,name,grade}], teachers: n, tt, certs:[{student_id, cert_type, scope, subject, level, result}], enrolled: { year: n },
  //         journal: [{ student, subject, grade, max }] | null, asof }
  function numbers(raw) {
    var b = raw.base || {}, now = (raw.students || []).filter(function (s) { return s.status === 'studying'; }), gr = {}, cl = {};
    (raw.classes || []).forEach(function (c) { cl[c.id] = c; });
    var used = {}; now.forEach(function (s) { var c = cl[s.current_class_id]; if (c) { gr[c.grade] = (gr[c.grade] || 0) + 1; used[c.id] = 1; } });
    var M = { asof: raw.asof || b.asof, students: now.length, grades: gr, classes: Object.keys(used).length, teachers: raw.teachers || null, courses: courses(raw.tt), days: raw.tt && raw.tt.classes ? Math.max.apply(null, Object.keys(raw.tt.classes).map(function (c) { return Object.keys(raw.tt.classes[c]).length; }).concat(0)) : null };

    var ie = {}, sat = {}, nat = {}, cefr = {}, skipped = 0;
    (raw.certs || []).forEach(function (c) {
      var t = String(c.cert_type || '').toLowerCase(), n = num(c.result), id = c.student_id, lv = String(c.level || '').trim().toUpperCase().replace('А', 'A').replace('В', 'B').replace('С', 'C');
      if (/ielts/.test(t)) { if (n == null || n > 9) return skipped++; ie[id] = Math.max(ie[id] || 0, n); }
      else if (/\bsat\b|scholastic/.test(t)) { if (n == null || n < 400 || n > 1600 || /matem|math/i.test(c.subject || '')) return skipped++; sat[id] = Math.max(sat[id] || 0, n); }
      else if (/^chet til/.test(t)) { if (!/ingliz/i.test(c.subject || '')) return; var r = ['B1', 'B2', 'C1'].indexOf(lv === 'C2' ? 'C1' : lv); if (r < 0) return skipped++; cefr[id] = Math.max(cefr[id] == null ? -1 : cefr[id], r); }
      else if (/^umumta/.test(t)) { var k = natCol(c.subject), i = LV.indexOf(lv); if (!k || i < 0) return skipped++; var key = k + '|' + id; nat[key] = nat[key] == null ? i : Math.min(nat[key], i); }
    });
    var vals = function (o) { return Object.keys(o).map(function (k) { return o[k]; }).sort(function (a, b) { return a - b; }); };
    var pack = function (l, bins) { return { n: l.length, lo: l[0], hi: l[l.length - 1], med: median(l), bins: bins.map(function (x) { return [x[0], l.filter(function (v) { return v >= x[1] && v <= x[2]; }).length]; }) }; };
    var il = vals(ie), sl = vals(sat);
    M.ielts = il.length ? pack(il, [['below 5.5', 0, 5.4], ['5.5', 5.5, 5.5], ['6.0', 6, 6], ['6.5', 6.5, 6.5], ['7.0', 7, 7], ['7.5', 7.5, 7.5], ['8.0+', 8, 9]].filter(function (x) { return !/below|\+/.test(x[0]) || il.some(function (v) { return v >= x[1] && v <= x[2]; }); })) : null;
    M.sat = sl.length ? pack(sl, [['below 1000', 400, 990], ['1000–1190', 1000, 1190], ['1200–1390', 1200, 1390], ['1400–1600', 1400, 1600]]) : null;
    var cv = vals(cefr); M.cefr = cv.length ? { n: cv.length, B1: cv.filter(function (x) { return x === 0; }).length, B2: cv.filter(function (x) { return x === 1; }).length, C1: cv.filter(function (x) { return x === 2; }).length } : null;
    M.nat = NAT.map(function (s) { var v = LV.map(function () { return 0; }); Object.keys(nat).forEach(function (k) { if (k.split('|')[0] === s[0]) v[nat[k]]++; }); return [s[1]].concat(v); }).filter(function (r) { return sum(r.slice(1)) > 0; });
    M.natPeople = Object.keys(nat).map(function (k) { return k.split('|')[1]; }).filter(function (x, i, a) { return a.indexOf(x) === i; }).length;
    M.skipped = skipped;

    // grade 11: average of each student and subject this year, 10-point journal → 5-point grade
    M.journal = null;
    if (raw.journal && raw.journal.length) {
      var acc = {}; raw.journal.forEach(function (m) { var k = jkey(m.subject), v = num(m.grade); if (!k || v == null || !(m.max > 0)) return; var o = acc[k + '|' + m.student] = acc[k + '|' + m.student] || { s: 0, n: 0 }; o.s += v * 10 / m.max; o.n++; });
      var J = {}; Object.keys(acc).forEach(function (k) { var o = acc[k]; if (o.n < 3) return; var s = k.split('|')[0]; (J[s] = J[s] || [0, 0, 0, 0])[5 - to5(o.s / o.n)]++; });
      var rows = SUBJ.filter(function (s) { return J[s[0]]; }).map(function (s) { return [s[1]].concat(J[s[0]]); });
      if (rows.length) M.journal = rows;
    }
    M.grads = (b.grads || []).slice(-4); M.enrolled = raw.enrolled || {}; M.offers = b.offers || []; M.offersN = b.offers_n; M.offersPeople = b.offers_people; M.offersYears = b.offers_years || [];
    M.chsb = b.chsb || null; M.olymp = b.olymp || []; M.cal = { from: b.from_, to: b.to, terms: b.terms };
    return M;
  }

  // what a person may write; the first values are the ones of the published profile
  function defaults(base) {
    var b = base || {}, c = b.contact || {};
    return { year: b.year || '', ceeb: '', ceeb_note: 'Application under review', size: 'A4', address: c.address ? c.address.replace(/, 230500$/, ', Uzbekistan, 230500') : '', phone: c.phone || '', email: c.email || '', web: 'kegeyliqm.uz', director: b.director || '', counselor: b.adviser || '', counselor_role: 'School Counselor',
      about: 'A **state (public) specialized school** for exact and natural sciences, founded in 2022, serving grades 5–11. It is governed by the **Agency for Specialized Educational Institutions**, which also runs Uzbekistan’s Presidential schools. The school is in Kegeyli, a rural district of the Republic of Karakalpakstan. Since January 2026 it has been an official IELTS Registration Point in partnership with the British Council.',
      admission: 'Students enter through **competitive entrance examinations** held by the Agency for grades 5 and 7. Tuition is free.',
      curriculum: 'National curriculum of Uzbekistan with extended hours in mathematics and science. All courses in a class are compulsory. The school does not offer AP or IB courses and does not weight grades.',
      graduation: 'Uzbekistan has **11 years** of general schooling; grade 11 is the final year. Graduates receive the State certificate (attestat) of general secondary education.',
      rank: 'The school does not rank students.', off: {}, grads: {} };
  }
  var gradRow = function (F, g) { var o = (F.grads || {})[g.y] || {}; return { y: g.y, n: o.n != null ? o.n : g.n, uni: o.uni != null ? o.uni : g.uni, col: o.col != null ? o.col : g.col, to: g.to || [], fields: g.fields || [] }; };
  function gradYears(M, F) {
    var l = M.grads.map(function (g) { return gradRow(F, g); }), have = {}; l.forEach(function (g) { have[g.y] = 1; });
    Object.keys(F.grads || {}).forEach(function (y) { if (!have[y] && F.grads[y].n) l.push(gradRow(F, { y: +y, n: 0, uni: 0, col: 0 })); });
    return l.sort(function (a, b) { return a.y - b.y; }).slice(-4);
  }

  function checks(M, F) {
    var out = [], add = function (k, s, x) { out.push(Object.assign({ k: k, s: s }, x || {})); }, first = +String(F.year).slice(0, 4);
    if (/^\d{6}$/.test(F.ceeb || '')) add('ceeb', 'ok'); else add(F.ceeb ? 'ceebbad' : 'ceeb', 'warn');
    ['about', 'admission', 'curriculum', 'graduation', 'counselor', 'email'].forEach(function (k) { if (!String(F[k] || '').trim()) add('text', 'miss', { f: k }); });
    add('students', M.students ? 'ok' : 'miss', { n: M.students, c: M.classes });
    add('courses', M.courses.length ? 'ok' : 'miss', { n: M.courses.length });
    if (!F.off.journal) add('journal', M.journal ? 'ok' : 'miss', { n: M.journal ? sum(M.journal[0].slice(1)) : 0 });
    if (!F.off.nat) add('nat', M.nat.length ? 'ok' : 'miss', { n: sum(M.nat.map(function (r) { return sum(r.slice(1)); })) });
    if (!F.off.tests) add('tests', M.ielts || M.sat ? 'ok' : 'miss', { n: M.ielts ? M.ielts.n : 0, c: M.sat ? M.sat.n : 0 });
    if (M.skipped) add('skipped', 'warn', { n: M.skipped });
    if (!F.off.grads) {
      var G = gradYears(M, F), last = G[G.length - 1];
      if (first && (!last || last.y < first)) add('gradmiss', 'miss', { y: first });
      else if (last) add('grads', 'ok', { y: last.y, n: last.n });
      G.forEach(function (g) { if (g.uni + g.col > g.n) add('gradsum', 'miss', { y: g.y }); });
      if (last && M.enrolled[last.y] && M.enrolled[last.y] !== last.uni) add('graddiff', 'warn', { y: last.y, n: last.uni, c: M.enrolled[last.y] });
    }
    return out;
  }

  /* ---------- layout ---------- */
  var C = { teal: '#0b5f78', deep: '#083e4f', red: '#a3202c', gold: '#e2a01f', ink: '#16252c', soft: '#51636b', line: '#cfdce0', pale: '#eef4f6', white: '#ffffff', b5: '#0b5f78', b4: '#5fa3b5', b3: '#e2a01f', b2: '#a3202c', mist: '#c9dfe5' };
  var MON = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
  var day = function (d) { var p = String(d || '').slice(0, 10).split('-'); return p.length === 3 ? +p[2] + ' ' + MON[+p[1] - 1] + ' ' + p[0] : ''; };
  var VIDEO = ['Meet our school (1:25)', 'kegeyliqm.uz/school-profile'];   // the same video as VIDEO in _src/school_profile.py: change both
  var SIZE = { A4: [595.28, 841.89], Letter: [612, 792] };
  function layout(M, F, o) {
    var got = [0, 1].map(function (n) { for (var s = 1.22; ; s -= 0.02) { var r = draw(M, F, o, s); if (!r.over[n] || s < 0.85) return { page: r.pages[n], over: r.over[n], scale: Math.round(s * 100) / 100 }; } });
    return { pages: got.map(function (g) { return g.page; }), over: Math.max(got[0].over, got[1].over), scale: got.map(function (g) { return g.scale; }) };
  }
  function draw(M, F, o, S) {
    var W = SIZE[F.size === 'Letter' ? 'Letter' : 'A4'][0], H = SIZE[F.size === 'Letter' ? 'Letter' : 'A4'][1], X = 38, IW = W - 2 * X, FOOT = H - 34, measure = o.measure, pages = [], P = null, over = [0, 0];
    var page = function () { P = { w: W, h: H, ops: [] }; pages.push(P); };
    var rect = function (x, y, w, h, c) { if (w > 0 && h > 0) P.ops.push(['r', x, y, w, h, c]); };
    var txt = function (x, y, s, f, z, c, al) { P.ops.push(['t', x, y, String(s), f || 'r', z, c || C.ink, al || 'l']); };
    var body = 8.6 * S, small = 7.2 * S;
    // text with **bold** parts, word wrap; y = top, gives the bottom
    function para(x, y, w, s, z, c, lh) {
      z = z || body; lh = lh || 1.36; var bold = false, words = [];
      String(s || '').split(/(\*\*)/).forEach(function (p) { if (p === '**') { bold = !bold; return; } p.split(/(\s+)/).forEach(function (q) { if (!q) return; if (/^\s+$/.test(q)) words.push(null); else words.push([q, bold ? 'b' : 'r']); }); });
      var line = [], lw = 0, sp = measure(' ', 'r', z), group = [], flushLine = function () { if (!line.length) return; y += z * lh; var cx = x, run = null; line.forEach(function (g) { if (run) cx += sp; run = 1; g.forEach(function (q) { txt(cx, y - z * (lh - 1) / 2 - z * 0.18, q[0], q[1], z, c); cx += measure(q[0], q[1], z); }); }); line = []; lw = 0; };
      var put = function () { if (!group.length) return; var gw = sum(group.map(function (q) { return measure(q[0], q[1], z); })); if (line.length && lw + sp + gw > w) flushLine(); lw += (line.length ? sp : 0) + gw; line.push(group); group = []; };
      words.forEach(function (q) { if (q) group.push(q); else put(); }); put(); flushLine();
      return y;
    }
    var head = function (x, y, w, s) { y += 11.5 * S; txt(x, y, s, 'c', 12.2 * S, C.teal); rect(x, y + 4 * S, w, 0.8, C.teal); return y + 8.5 * S; };
    var fit = function (s, f, z, w) { while (measure(s, f, z) > w && z > 5) z -= 0.15; return z; };
    // cols: [{ t, w (share), a }]; rows: arrays; opt: { tot: last row bold, z }
    function table(x, y, w, cols, rows, opt) {
      opt = opt || {}; var z = opt.z || 8.2 * S, rh = opt.rh || z * 1.62, all = sum(cols.map(function (c) { return c.w; })), xs = [], cx = x;
      cols.forEach(function (c) { var cw = c.w / all * w; xs.push([cx, cw]); cx += cw; });
      var cell = function (i, yy, s, f, zz, c) { var a = cols[i].a || 'l', px = a === 'r' ? xs[i][0] + xs[i][1] - (i === cols.length - 1 ? 0 : 3) : a === 'c' ? xs[i][0] + xs[i][1] / 2 : xs[i][0]; txt(px, yy, s, f, fit(s, f, zz, xs[i][1] - 3), c, a); };
      if (opt.over) { opt.over.forEach(function (g) { var a = xs[g[0]][0], e = xs[g[1]][0] + xs[g[1]][1]; txt((a + e) / 2, y + rh * 0.68, g[2], 'b', fit(g[2], 'b', z * 0.92, e - a + 1), C.teal, 'c'); rect(a + 3, y + rh * 0.93, e - a - 6, 0.5, C.line); }); y += rh * 0.95; }
      cols.forEach(function (c, i) { cell(i, y + rh * 0.68, c.t, 'b', z * 0.92, C.soft); }); y += rh; rect(x, y - rh * 0.05, w, 0.7, C.soft);
      var split = function (s, w, f) { s = String(s); if (measure(s, f, z) <= w * 1.06) return [s]; var a = '', q = s.split(' '); while (q.length && measure((a + ' ' + q[0]).trim(), f, z) <= w) a = (a + ' ' + q.shift()).trim(); return a && q.length ? [a, q.join(' ')] : [s]; };
      rows.forEach(function (r, n) { var last = opt.tot && n === rows.length - 1, two = r.map(function (v, i) { return v === '' || v == null ? [] : split(v, xs[i][1] - 5, last || opt.b === i ? 'b' : 'r'); }), more = two.some(function (q) { return q.length > 1; }) ? z * 1.2 : 0;
        if (last) rect(x, y, w, 0.7, C.soft); two.forEach(function (q, i) { q.forEach(function (v, l) { cell(i, y + rh * 0.7 + l * z * 1.2, v, last || (opt.b === i) ? 'b' : 'r', z, v === '–' ? C.line : C.ink); }); }); y += rh + more; if (!last && n < rows.length - (opt.tot ? 2 : 1)) rect(x, y, w, 0.4, C.line); });
      return y + 2 * S;
    }
    // bars with the number on top
    function bars(x, y, w, h, bins, c, label) {
      var mx = Math.max.apply(null, bins.map(function (b) { return b[1]; }).concat(1)), bw = w / bins.length, z = 7.4 * S;
      bins.forEach(function (b, i) { var bh = (h - z * 1.4) * b[1] / mx, bx = x + i * bw + bw * 0.14; rect(bx, y + h - bh, bw * 0.72, bh, c); txt(x + i * bw + bw / 2, y + h - bh - 2.6 * S, b[1], 'b', z * 1.08, b[1] ? C.ink : C.soft, 'c'); txt(x + i * bw + bw / 2, y + h + z * 1.25, b[0], 'r', fit(b[0], 'r', z, bw - 2), C.soft, 'c'); });
      rect(x, y + h, w, 0.7, C.soft); if (label) txt(x + w / 2, y + h + z * 2.6, label, 'r', z, C.soft, 'c'); return y + h + z * (label ? 3 : 1.9);
    }
    var stripe = function (x, y, w, h, v, cs) { var all = sum(v), cx = x; v.forEach(function (n, i) { var bw = w * n / all; rect(cx, y, bw - (bw > 2 ? 0.8 : 0), h, cs[i]); if (bw > 13) txt(cx + bw / 2, y + h * 0.73, n, 'b', h * 0.68, i === 1 || i === 2 ? C.ink : C.white, 'c'); cx += bw; }); };
    var legend = function (x, y, items, z) { items.forEach(function (q) { rect(x, y - z * 0.72, z * 0.8, z * 0.8, q[1]); txt(x + z * 1.15, y, q[0], 'r', z, C.soft); x += z * 1.15 + measure(q[0], 'r', z) + z * 1.3; }); };
    var foot = function (n) { rect(X, FOOT, IW, 0.5, C.line); txt(X, FOOT + 11, 'Kegeyli District Specialized School  ·  School Profile ' + F.year + (M.asof ? '  ·  figures as of ' + day(M.asof) : ''), 'r', 6.9, C.soft); txt(W - X, FOOT + 11, n + ' / 2', 'b', 6.9, C.soft, 'r'); };
    var sizeCheck = function (y) { var i = pages.length - 1; over[i] = Math.max(over[i], Math.round(y - (FOOT - 6))); };
    var gap = 9 * S, off = F.off || {};

    /* ----- page 1 ----- */
    page(); var HH = 122;
    rect(0, 0, W, HH, C.deep); var pw = HH * 1.62; P.ops.push(['i', 'photo', W - pw, 0, pw, HH]); rect(W - pw - 3, 0, 3, HH, C.gold);
    P.ops.push(['i', 'logo', X, 25, 50, 50]); var tx = X + 63, tw = W - pw - tx - 14;
    txt(tx, 36, 'SCHOOL PROFILE ' + F.year, 'b', 8.4, C.gold); var nz = Math.min(23, fit('Specialized School', 'c', 23, tw)); txt(tx, 58, 'Kegeyli District', 'c', nz, C.white); txt(tx, 58 + nz * 1.02, 'Specialized School', 'c', nz, C.white);
    txt(X, 97, 'Kegeyli rayonı qánigelestirilgen mektebi', 'r', 8.2, C.mist); txt(X, 109, fitText(F.address, 7.4, W - pw - X - 14), 'r', 7.4, C.mist);
    function fitText(s, z, w) { s = String(s || ''); if (measure(s, 'r', z) <= w) return s; while (s && measure(s + '…', 'r', z) > w) s = s.slice(0, -1); return s + '…'; }
    // line of contacts + code
    var y = HH; rect(0, y, W, 24, C.pale); txt(X, y + 15.4, 'CEEB / College Board code', 'r', 8, C.soft); var cw0 = measure('CEEB / College Board code', 'r', 8) + 6;
    txt(X + cw0, y + 15.6, /^\d{6}$/.test(F.ceeb || '') ? F.ceeb : F.ceeb_note || '—', 'b', 8.8, C.red); txt(W - X, y + 15.4, [F.web, F.email, F.phone].filter(Boolean).join('   ·   '), 'r', 8, C.ink, 'r'); y += 24 + 6 * S;
    // facts
    var senior = M.grades[11], facts = [[M.students, 'students, grades 5–11'], [senior, 'in the Class of ' + (+String(F.year).slice(0, 4) + 1)], [M.classes, 'classes'], [M.classes ? Math.round(M.students / M.classes) : null, 'students per class'], [M.teachers, 'teachers'], [M.teachers ? Math.round(M.students / M.teachers) + ' : 1' : null, 'students per teacher']].filter(function (f) { return f[0]; });
    var fw = IW / Math.max(1, facts.length), fz = 21 * S; facts.forEach(function (f, i) { if (i) rect(X + i * fw - 7, y + 5 * S, 0.6, 30 * S, C.line); txt(X + i * fw, y + 20 * S, f[0], 'c', fz, C.teal); txt(X + i * fw, y + 32 * S, f[1], 'r', fit(f[1], 'r', 7.5 * S, fw - 12), C.soft); }); y += 47 * S;
    // two columns
    var lw = IW * 0.42, rx = X + lw + 20, rw = IW - lw - 20, top = y, l = y, r = y;
    if (F.about) { l = head(X, l, lw, 'The school'); l = para(X, l, lw, F.about) + gap * 0.7; }
    if (F.admission) { l = head(X, l, lw, 'Admission'); l = para(X, l, lw, F.admission) + gap * 0.7; }
    var cal = M.cal.from ? 'School year ' + day(M.cal.from) + ' – ' + day(M.cal.to) + (M.cal.terms ? ', ' + ({ 4: 'four' }[M.cal.terms] || M.cal.terms) + ' terms' : '') + '; ' + (M.days === 5 ? 'classes Monday–Friday, ' : M.days === 6 ? 'classes Monday–Saturday, ' : '') + '45-minute lessons.' : '';
    if (F.graduation || cal) { l = head(X, l, lw, 'Calendar and graduation'); l = para(X, l, lw, [cal, F.graduation].filter(Boolean).join(' ')) + gap * 0.7; }
    l = head(X, l, lw, 'Grading scale');
    l = table(X, l, lw, [{ t: 'Grade', w: 12 }, { t: 'Meaning', w: 40 }, { t: 'US (approx.)', w: 22, a: 'c' }, { t: 'GPA', w: 12, a: 'r' }], [['5', 'Excellent', 'A', '4.0'], ['4', 'Good', 'B', '3.0'], ['3', 'Satisfactory', 'C', '2.0'], ['2', 'Unsatisfactory (fail)', 'F', '0.0']], { b: 0 });
    l = para(X, l, lw, [F.rank, 'US equivalents are for guidance.'].filter(Boolean).join(' '), small, C.soft) + gap * 0.5;
    r = head(rx, r, rw, 'Curriculum, grades 9–11'); if (F.curriculum) r = para(rx, r, rw, F.curriculum) + 4 * S;
    if (M.courses.length) {
      var K = M.courses, keys = SUBJ.filter(function (s) { return K.some(function (c) { return c.h[s[0]]; }); }).map(function (s) { return [s[0], s[1]]; });
      K.forEach(function (c) { Object.keys(c.h).forEach(function (k) { if (k[0] === '?' && !keys.some(function (q) { return q[0] === k; })) keys.push([k, k.slice(1)]); }); });
      var f1 = function (v) { return v ? String(Math.round(v * 10) / 10) : '–'; }, ov = []; [9, 10, 11].forEach(function (g) { var ix = K.map(function (c, i) { return c.g === g ? i + 1 : 0; }).filter(Boolean); if (ix.length) ov.push([ix[0], ix[ix.length - 1], 'Grade ' + g]); });
      r = table(rx, r, rw, [{ t: 'Lessons per week, by class', w: 58 }].concat(K.map(function (c) { return { t: c.cls.join(', '), w: K.filter(function (q) { return q.g === c.g; }).length > 1 ? 13 : 16, a: 'c' }; })), keys.map(function (k) { return [k[1]].concat(K.map(function (c) { return f1(c.h[k[0]]); })); }).concat([['Total'].concat(K.map(function (c) { return f1(c.total); }))]), { tot: true, over: ov });
      var sci = K.filter(function (c) { return c.sci; }); if (sci.length && sci.length < K.length) r = para(rx, r, rw, (sci.length > 1 ? 'Classes ' : 'Class ') + sci.map(function (c) { return c.g + '-' + c.cls.join(', '); }).join(' and ') + (sci.length > 1 ? ' follow' : ' follows') + ' a chemistry and biology program; the other classes follow a mathematics and physics program.', small, C.soft);
    }
    y = Math.max(l, r + gap * 0.5);
    if (!off.journal && M.journal) {
      y = head(X, y, IW, 'Grade distribution, Class of ' + (+String(F.year).slice(0, 4) + 1)); var jr = M.journal, half = Math.ceil(jr.length / 2), cw = (IW - 24) / 2, bh = 10.5 * S, jt = y + 2 * S;
      jr.forEach(function (q, i) { var cx = X + (i < half ? 0 : cw + 24), yy = jt + (i % half) * bh * 1.36, nw = cw * 0.38, nm = q[0].replace(' and literature', ''); txt(cx, yy + bh * 0.76, nm, 'r', fit(nm, 'r', 7.8 * S, nw - 4), C.ink); stripe(cx + nw, yy, cw - nw, bh, q.slice(1), [C.b5, C.b4, C.b3, C.b2]); });
      y = jt + half * bh * 1.36 + 7 * S; legend(X, y, [['5', C.b5], ['4', C.b4], ['3', C.b3], ['2', C.b2]], small); txt(X + 92 * S, y, 'Number of students by grade, ' + F.year + ' to date; journal averages (10-point) converted to the 5-point scale.', 'r', fit('Number of students by grade, ' + F.year + ' to date; journal averages (10-point) converted to the 5-point scale.', 'r', small, IW - 92 * S), C.soft); y += 5 * S;
    }
    // contact and, for a saved version, the QR code of its public check (o.code, o.qr = QR.matrix); o.ghost = its place in the preview
    var y1 = y, cy = FOOT - 71, Q = 52, qx = W - X - Q, who = F.counselor + (F.counselor_role ? ', ' + F.counselor_role : ''); rect(X, cy, 2.4, 61, C.gold); txt(X + 10, cy + 10, 'Contact for universities', 'c', 11, C.teal); txt(X + 10, cy + 23, who, 'b', 8.6, C.ink);
    txt(X + 10, cy + 35, [F.email, F.phone, F.web].filter(Boolean).join('  ·  '), 'r', 8.4, C.ink); if (F.director) txt(X + 10, cy + 47, 'Director: ' + F.director, 'r', 8.4, C.ink);
    // the video: a link in the PDF to the page that shows it (never to YouTube: papers already sent then lead to a newer video too)
    var vy = cy + (F.director ? 59 : 47), vt = 'Video: ' + VIDEO[0], vu = '  ·  ' + VIDEO[1]; txt(X + 10, vy, vt, 'b', 8.4, C.teal); txt(X + 10 + measure(vt, 'b', 8.4), vy, vu, 'r', 8.4, C.teal); P.ops.push(['a', X + 8, vy - 8.6, measure(vt, 'b', 8.4) + measure(vu, 'r', 8.4) + 4, 12, 'https://' + VIDEO[1] + '/']);
    if (o.code && o.qr) {
      var mx = o.qr('https://kegeyliqm.uz/en/verify/profile/?c=' + o.code, 'M'), u = Q / mx.length;
      mx.forEach(function (row, r) { for (var c = 0; c < row.length; c++) { if (!row[c]) continue; var n = c; while (n < row.length && row[n]) n++; rect(qx + c * u, cy - 1 + r * u, (n - c) * u, u + 0.03, C.ink); c = n; } });
      txt(qx - 10, cy + 20, 'Scan to check this profile', 'b', 8.2, C.ink, 'r'); txt(qx - 10, cy + 31, 'or type the code at kegeyliqm.uz/en/verify', 'r', 7.2, C.soft, 'r'); txt(qx - 10, cy + 43, o.code.replace(/(.{4})(?=.)/g, '$1-'), 'b', 8.6, C.teal, 'r');
    } else if (o.ghost) { rect(qx, cy - 1, Q, Q, C.pale); txt(qx + Q / 2, cy + 28, 'QR', 'b', 13, C.b4, 'c'); }
    sizeCheck(y1 + 8 + 57); foot(1);

    /* ----- page 2 ----- */
    page(); rect(0, 0, W, 30, C.deep); rect(0, 30, W, 2.4, C.gold); txt(X, 19.5, 'Kegeyli District Specialized School', 'c', 12, C.white); txt(W - X, 19.5, 'Results and destinations', 'r', 8.6, C.mist, 'r'); y = 32 + 9 * S;
    var c2 = (IW - 26) / 2, x2 = X + c2 + 26;
    if (!off.tests && (M.sat || M.ielts)) {
      var both = M.sat && M.ielts, w1 = both ? c2 : IW, a1 = y, a2 = y, bhh = 58 * S;
      if (M.sat) { a1 = head(X, y, w1, 'SAT'); a1 = para(X, a1, w1, '**' + M.sat.n + ' students** tested. Total ' + M.sat.lo + '–' + M.sat.hi + ', median **' + Math.round(M.sat.med) + '**.') + 5 * S; a1 = bars(X, a1, w1, bhh, M.sat.bins, C.teal); }
      var xI = both ? x2 : X; if (M.ielts) { a2 = head(xI, y, w1, 'IELTS Academic'); a2 = para(xI, a2, w1, '**' + M.ielts.n + ' students** tested. Overall band ' + M.ielts.lo.toFixed(1) + '–' + M.ielts.hi.toFixed(1) + ', median **' + M.ielts.med.toFixed(1) + '**.') + 5 * S; a2 = bars(xI, a2, w1, bhh, M.ielts.bins, C.teal); }
      y = para(X, Math.max(a1, a2), IW, 'Best score of each current student and graduate who took the test, to date.' + (M.cefr ? ' In addition, ' + M.cefr.n + ' students hold a national CEFR certificate in English: ' + [['C1', M.cefr.C1], ['B2', M.cefr.B2], ['B1', M.cefr.B1]].filter(function (q) { return q[1]; }).map(function (q) { return q[0] + ' ' + q[1]; }).join(', ') + '.' : ''), small, C.soft) + gap * 0.7;
    }
    if (!off.nat && M.nat.length) {
      var rows = M.nat.map(function (q) { return [q[0]].concat(q.slice(1).map(function (v) { return v || '–'; }), [sum(q.slice(1))]); }), tot = ['Total'].concat([1, 2, 3, 4, 5, 6].map(function (i) { return sum(M.nat.map(function (q) { return q[i]; })); })); tot.push(sum(tot.slice(1)));
      y = head(X, y, IW, 'National subject certificates'); y = para(X, y, IW, 'State examinations set and marked outside the school and used in university admission. A+ is 70 points or more, A 65, B+ 60, B 55, C+ 50, C 46; below 46 no certificate is given. **' + M.natPeople + ' students** hold at least one; the best result in each subject is counted.') + 2 * S;
      y = table(X, y, IW, [{ t: 'Subject', w: 50 }].concat(LV.map(function (v) { return { t: v, w: 11, a: 'c' }; }), [{ t: 'Total', w: 12, a: 'r' }]), rows.concat([tot]), { tot: true }) + gap * 0.6;
    }
    var G = off.grads ? [] : gradYears(M, F), last = G[G.length - 1], b1 = y, b2 = y;
    if (G.length) {
      b1 = head(X, b1, c2, 'Graduates'); var ts = ['n', 'uni', 'col'].map(function (k) { return sum(G.map(function (g) { return g[k]; })); }), pc = function (g) { return g[0] ? Math.round((g[1] + g[2]) / g[0] * 100) + '%' : ''; };
      b1 = table(X, b1, c2, [{ t: 'Class of', w: 18 }, { t: 'Graduates', w: 20, a: 'r' }, { t: 'University', w: 20, a: 'r' }, { t: 'College', w: 16, a: 'r' }, { t: 'Continuing', w: 20, a: 'r' }], G.map(function (g) { return [g.y, g.n, g.uni, g.col || '–', pc([g.n, g.uni, g.col])]; }).concat(G.length > 1 ? [['Total'].concat(ts, [pc(ts)])] : []), { tot: G.length > 1, b: 0 });
      b1 = para(X, b1, c2, 'Enrolled in the autumn after graduation.', small, C.soft) + gap * 0.5;
      if (last.to.length) { var tn = last.to.slice(0, 6), rest = last.to.slice(6); b2 = head(x2, b2, c2, 'Where the Class of ' + last.y + ' went'); b2 = table(x2, b2, c2, [{ t: 'University', w: 78 }, { t: 'Students', w: 18, a: 'r' }], tn.concat(rest.length ? [[rest.length + ' other institutions', sum(rest.map(function (q) { return q[1]; }))]] : [])) + gap * 0.4; }
      y = Math.max(b1, b2) + 2 * S;
    }
    if (!off.offers && M.offers.length) {
      y = head(X, y, IW, 'Offers from universities abroad'); y = para(X, y, IW, M.offersN + ' offers to ' + M.offersPeople + ' students of the Class of ' + M.offersYears.join(', ') + '.', small, C.soft) + 1 * S;
      y = table(X, y, IW, [{ t: 'University', w: 44 }, { t: 'Country', w: 12 }, { t: 'Program', w: 46 }, { t: 'Offer', w: 36 }], M.offers.map(function (q) { return [q[0], q[1].replace('United Kingdom', 'UK'), (q[2] || '–').replace(/programme/g, 'program').replace('Foundation (Business and Social Sciences)', 'Foundation'), q[3]]; }), { z: 7.6 * S }) + gap * 0.5;
    }
    var hasC = !off.chsb && M.chsb && M.chsb.rows.length, hasO = !off.olymp && M.olymp.length, d1 = y, d2 = y, wA = hasC && hasO ? c2 : IW, xO = hasC && hasO ? x2 : X;
    if (hasC) { d1 = head(X, y, wA, 'External assessment, grade 11'); d1 = table(X, d1, wA, [{ t: M.chsb.y, w: 30 }, { t: 'Students', w: 18, a: 'r' }, { t: '5', w: 9, a: 'r' }, { t: '4', w: 9, a: 'r' }, { t: '3', w: 9, a: 'r' }, { t: '2', w: 9, a: 'r' }], M.chsb.rows.map(function (q) { return [q[0]].concat(q.slice(1).map(function (v) { return v || '–'; })); })); d1 = para(X, d1, wA, 'State assessment (ChSB), set and marked outside the school.', small, C.soft); }
    if (hasO) { d2 = head(xO, y, wA, 'Olympiads'); M.olymp.slice(0, 5).forEach(function (q) { d2 = para(xO, d2, wA, q[0] + ': **' + q[1] + '**' + (q[2] ? ', ' + q[2] : ''), 8 * S, C.ink, 1.3) + 1.6 * S; }); }
    y = Math.max(d1, d2); sizeCheck(y + 2); foot(2);
    return { pages: pages, over: over };
  }
  return { numbers: numbers, defaults: defaults, checks: checks, layout: layout, gradYears: gradYears, courses: courses, SUBJ: SUBJ, C: C };
})();
if (typeof module !== 'undefined') module.exports = SPC;
