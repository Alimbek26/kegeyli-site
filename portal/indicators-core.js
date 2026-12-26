/* ===== Key indicators ("Асосий кўрсаткичлар"): the rules of the agency's workbook =====
   Plain JS without a page or database, tested in tests/unit/indicators_test.js. Page: indicators.js (IND), Excel: indicators-xlsx.js.
   Rules (sheet "Йўриқнома" of the workbook, Nov 2026): only graduates, by the school year they left; every pupil counts once in a subject with the
   best result; IELTS "5.5" = 5.5 and lower; SAT "1200 +" = 1200–1390; the numbers of a summary equal its lists; nothing known = said so (warn), never guessed.
   Mother tongue = Karakalpak or Uzbek language and literature, the better one. Needs CERT (cert-core.js) for the subject of a certificate. */
var INC = (function () {
  var C = typeof CERT !== 'undefined' ? CERT : null;
  var SUBJ = ['ma', 'fiz', 'kim', 'bio', 'inf', 'ona', 'tar'], LV = ['A+', 'A', 'B+', 'B', 'C+', 'C'];
  var IE = [5.5, 6, 6.5, 7, 7.5, 8, 8.5, 9], SAT = [0, 1000, 1200, 1400, 1500], CE = ['B1', 'B2', 'C1'];
  var JOB = ['Ишга жойлашган', 'ОТМда ўқийди', 'Тадбиркор (ўз бизнеси / стартапи)', 'Ҳарбий хизматда', 'Банд эмас'];
  var num = function (v) { var n = parseFloat(String(v == null ? '' : v).replace(',', '.')); return isFinite(n) ? n : null; };
  var schoolYear = function (y) { return (y - 1) + '/' + y; };

  /* ---------- names: Karakalpak or Uzbek Latin → Uzbek Cyrillic ---------- */
  var PAIR = { sh: 'ш', ch: 'ч', ya: 'я', yu: 'ю', yo: 'ё', ts: 'ц' }, ONE = { a: 'а', 'á': 'а', b: 'б', c: 'ц', d: 'д', e: 'е', f: 'ф', g: 'г', 'ǵ': 'ғ', 'ġ': 'ғ', h: 'ҳ', x: 'х', 'ı': 'ы', i: 'и', j: 'ж', k: 'к', q: 'қ', l: 'л', m: 'м',
    n: 'н', 'ń': 'н', o: 'о', 'ó': 'о', p: 'п', r: 'р', s: 'с', t: 'т', u: 'у', 'ú': 'у', v: 'в', w: 'в', y: 'й', z: 'з' };
  // spelling as in the school's own tables: Есемуратов but Эрполат (E at the start: surname Е, other names Э), Даулетбаева, Қуанышбаева
  function word(w, first) {
    if (/[а-яёўқғҳ]/i.test(w)) return w;                       // already Cyrillic
    var s = w.normalize('NFC').replace(/[’‘ʻʼ`']/g, "'").replace(/İ/g, 'I'), low = s.toLowerCase().replace(/i̇/g, 'i'), out = '', i = 0;
    if (/^(ul[iı]|uli)$/.test(low)) return 'улы'; if (/^(q[iı]z[iı]|k[iy]z[iy])$/.test(low)) return 'қызы';
    while (i < low.length) {
      var c2 = low.substr(i, 2), c = low[i], prev = low[i - 1];
      if (c2 === "o'") { out += 'ў'; i += 2; continue; } if (c2 === "g'") { out += 'ғ'; i += 2; continue; }
      if (c === 'e' && i === 0 && !first) { out += 'э'; i++; continue; }
      if (c === 'w') { out += /[uú]/.test(prev || '') ? '' : 'у'; i++; continue; }
      if (PAIR[c2]) { out += PAIR[c2]; i += 2; continue; }
      out += ONE[c] != null ? ONE[c] : c === "'" ? '' : c; i++;
    }
    return w[0] !== w[0].toLowerCase() || s[0] !== low[0] ? out[0].toUpperCase() + out.slice(1) : out;
  }
  function cyr(name) { return String(name || '').trim().split(/(\s+|-)/).map(function (p, n) { return /^(\s+|-|)$/.test(p) ? (p === '-' ? p : p ? ' ' : '') : word(p, n === 0); }).join(''); }
  var ABC = 'абвгдеёжзийклмнопрстуфхцчшщъыьэюяўқғҳ', key = function (s) { return s.toLowerCase().split('').map(function (c) { var i = ABC.indexOf(c); return i < 0 ? ' ' : String.fromCharCode(65 + i); }).join(''); };
  var byName = function (a, b) { var x = key(a.name), y = key(b.name); return x < y ? -1 : x > y ? 1 : 0; };

  function subject(c) { var k = C.colOf(c.subject, ''); return /informat|информат/i.test(c.subject || '') ? 'inf' : k === 'kaa' || k === 'uz' ? 'ona' : SUBJ.indexOf(k) >= 0 ? k : null; }
  function kind(c) { var t = c.cert_type || ''; return /ielts/i.test(t) ? 'ielts' : /\bsat\b|scholastic/i.test(t) ? 'sat' : /chet til|чет тил|foreign/i.test(t) ? 'cefr' : /umum|умум|milliy|миллий/i.test(t) ? 'nat' : 'other'; }
  // left_reason: "11A klass, 2025-jılı pitkergen; …; házir: oqıwda" (students.js writes it); an enrolled application also means a university
  function job(s, enrolled) {
    var now = (/házir:\s*([^;]*)/i.exec(s.left_reason || '') || [])[1] || '', n = now.trim().toLowerCase();
    if (/oq[ıi]w/.test(n)) return JOB[1]; if (/jum[ıi]s/.test(n) && !/jum[ıi]ss[ıi]z/.test(n)) return JOB[0]; if (/biznes|isbilermen/.test(n)) return JOB[2]; if (/ásker|asker/.test(n)) return JOB[3];
    if (/bands[ıi]z|jum[ıi]ss[ıi]z|tayarl[ıi]q/.test(n)) return JOB[4]; return enrolled ? JOB[1] : '';
  }

  /* x = { last: 2026, students: graduates [{ id, full_name, father_name, left_on, left_reason }], certs: [{ student_id, cert_type, subject, level, result }],
           enrolled: [student ids], job: { id: { st, org, pos, area, year } } typed on the page, olymp: { year: [4 texts] } }
     → { years: [{ y, label, total, nat, natTot, ielts, ieltsAvg, sat, satAvg, cefr, cefrN, lists: { nat, ielts, sat, cefr }, jobs }], jobs, warn } */
  function build(x) {
    var by = {}, enr = {}, warn = [], typed = x.job || {};
    (x.certs || []).forEach(function (c) { (by[c.student_id] = by[c.student_id] || []).push(c); }); (x.enrolled || []).forEach(function (i) { enr[i] = 1; });
    var zero = function (l) { return l.map(function () { return 0; }); }, years = [], W = { nolevel: [], other: [], job: [], score: [] };
    for (var y = x.last - 3; y <= x.last; y++) (function (y) {
      var G = (x.students || []).filter(function (s) { return +String(s.left_on || '').slice(0, 4) === y; }).map(function (s) { return { s: s, name: cyr([s.full_name, s.father_name].filter(Boolean).join(' ')) }; }).sort(byName);
      var Y = { y: y, label: schoolYear(y), total: G.length, nat: {}, natN: {}, ielts: zero(IE), sat: zero(SAT), cefr: zero(CE), lists: { nat: [], ielts: [], sat: [], cefr: [] }, jobs: [] }, satAll = [];
      SUBJ.forEach(function (k) { Y.nat[k] = zero(LV); Y.natN[k] = 0; });
      G.forEach(function (g) {
        var best = {}, ie = null, sat = null, ce = null;
        (by[g.s.id] || []).forEach(function (c) {
          var k = kind(c), lv = String(c.level || '').trim().toUpperCase().replace('А', 'A').replace('В', 'B').replace('С', 'C');
          if (k === 'nat') { var sj = subject(c), r = LV.indexOf(lv);
            if (!sj) return W.other.push({ name: g.name, y: y, what: c.subject });
            if (r < 0) return W.nolevel.push({ name: g.name, y: y, what: c.subject });
            if (best[sj] == null || r < best[sj]) best[sj] = r; }
          else if (k === 'cefr') { var ci = CE.indexOf(lv === 'C2' ? 'C1' : lv); if (ci < 0) return W.nolevel.push({ name: g.name, y: y, what: c.subject }); if (!ce || ci > ce.i) ce = { i: ci, lang: c.subject }; }
          else if (k === 'ielts') { var b = num(c.result); if (b == null) return W.score.push({ name: g.name, y: y, what: 'IELTS' }); if (ie == null || b > ie) ie = b; }
          else if (k === 'sat') { var t = num(c.result); if (t == null || C.satMath({ scope: 'international', type: 'SAT', subject: c.subject }) || t < 400) return W.score.push({ name: g.name, y: y, what: 'SAT' }); if (sat == null || t > sat) sat = t; }
        });
        var ks = SUBJ.filter(function (k) { return best[k] != null; });
        if (ks.length) { var row = { name: g.name, lv: {} }; ks.forEach(function (k) { row.lv[k] = LV[best[k]]; Y.nat[k][best[k]]++; Y.natN[k]++; }); Y.lists.nat.push(row); }
        if (ie != null) { var i = Math.max(0, IE.reduce(function (p, v, n) { return ie >= v ? n : p; }, 0)); Y.ielts[i]++; Y.lists.ielts.push({ name: g.name, i: i, v: ie }); }
        if (sat != null) { var j = SAT.reduce(function (p, v, n) { return sat >= v ? n : p; }, 0); Y.sat[j]++; satAll.push(sat); Y.lists.sat.push({ name: g.name, i: j, v: sat }); }
        if (ce) { Y.cefr[ce.i]++; Y.lists.cefr.push({ name: g.name, i: ce.i, lang: ce.lang }); }
        var own = typed[g.s.id] || {}, st = own.st || job(g.s, enr[g.s.id]);
        if (!st) W.job.push({ name: g.name, y: y });
        Y.jobs.push({ id: g.s.id, name: g.name, y: y, st: st, typed: !!own.st, org: own.org || '', pos: own.pos || '', area: own.area || '', year: own.year || '' });
      });
      var n = Y.ielts.reduce(function (a, b) { return a + b; }, 0); Y.ieltsN = n; Y.ieltsAvg = n ? Y.ielts.reduce(function (a, b, i) { return a + b * IE[i]; }, 0) / n : null;
      Y.satN = satAll.length; Y.satAvg = satAll.length ? Math.round(satAll.reduce(function (a, b) { return a + b; }, 0) / satAll.length) : null;
      Y.cefrN = Y.cefr[0] + Y.cefr[1] + Y.cefr[2]; years.push(Y);
    })(y);
    return { years: years, warn: W, olymp: x.olymp || {} };
  }

  // the automatic sheet "Кўрсаткичлар", rows 1–13 and 17–23: [text, source, [one value per year]]; null = nothing to divide
  function kpis(o) {
    var Y = o.years, pc = function (a, b) { return b ? Math.round(a / b * 1000) / 10 + '%' : null; }, sum = function (l) { return l.reduce(function (a, b) { return a + b; }, 0); };
    var row = function (t, src, f) { return [t, src, Y.map(f)]; }, all = function (y) { return sum(SUBJ.map(function (k) { return y.natN[k]; })); }, top = function (y) { return sum(SUBJ.map(function (k) { return y.nat[k][0] + y.nat[k][1]; })); };
    var js = function (s) { return function (y) { return y.jobs.filter(function (j) { return j.st === s; }).length; }; };
    return [row('Миллий сертификат: топширилган фан имтиҳонлари, жами', '1-жадвал', all), row('Миллий сертификат: «A+» ва «A» даражалари, жами', '1-жадвал', top), row('Миллий сертификат: «A+» ва «A» даражалари улуши, %', '1-жадвал', function (y) { return pc(top(y), all(y)); }),
      row('IELTS: топширганлар, нафар', '2-жадвал', function (y) { return y.ieltsN; }), row('IELTS: топширганлар улуши (битирувчиларга нисбатан), %', '2-жадвал', function (y) { return pc(y.ieltsN, y.total); }),
      row('IELTS: 7.0 ва юқори натижа, нафар', '2-жадвал', function (y) { return sum(y.ielts.slice(3)); }), row('IELTS: 7.0 ва юқори натижа улуши (топширганларга нисбатан), %', '2-жадвал', function (y) { return pc(sum(y.ielts.slice(3)), y.ieltsN); }),
      row('IELTS: ўртача балл', '2-жадвал', function (y) { return y.ieltsAvg == null ? null : y.ieltsAvg.toFixed(1); }),
      row('SAT: топширганлар, нафар', '3-жадвал', function (y) { return y.satN; }), row('SAT: топширганлар улуши (битирувчиларга нисбатан), %', '3-жадвал', function (y) { return pc(y.satN, y.total); }),
      row('SAT: 1200 ва юқори натижа, нафар', '3-жадвал', function (y) { return sum(y.sat.slice(2)); }), row('SAT: 1200 ва юқори натижа улуши (топширганларга нисбатан), %', '3-жадвал', function (y) { return pc(sum(y.sat.slice(2)), y.satN); }),
      row('SAT: ўртача балл', '3-жадвал', function (y) { return y.satAvg; }),
      row('Рўйхатга киритилган битирувчилар, нафар', '9-жадвал', function (y) { return y.jobs.length; })].concat(JOB.map(function (s) { return row('— ' + s, '9-жадвал', js(s)); }),
      [row('Бандлик даражаси (банд эмаслардан ташқари), %', '9-жадвал', function (y) { return y.jobs.some(function (j) { return !j.st; }) ? null : pc(y.jobs.length - js(JOB[4])(y), y.jobs.length); })]);
  }
  return { build: build, kpis: kpis, cyr: cyr, SUBJ: SUBJ, LV: LV, IE: IE, SAT: SAT, CE: CE, JOB: JOB, schoolYear: schoolYear, use: function (c) { C = c; } };
})();
if (typeof module !== 'undefined') module.exports = INC;
