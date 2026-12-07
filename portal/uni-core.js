// ===== University matching (portal/certs.html, tab "Universities") =====
// Data: portal/data/uni-2026.json, made by _src/unis.py from two official files of the testing agency
// (Bilim va malakalarni baholash agentligi): the 2026 pass scores (data.egov.uz, dataset 4-007-0006) and the
// 2026/2027 "Fanlar majmuasi" (1st and 2nd subject of every direction).
// For a student, every direction is scored with ITS OWN two subjects and the student's real certificates
// (dtm-core.js), then compared with last year's grant and contract pass scores.
// Needs CERT (cert-core.js) and DTM (dtm-core.js). Also loads in Node for the tests.
var UNI = (function () {
  var D = typeof DTM !== 'undefined' ? DTM : require('./dtm-core.js');
  var FORMS = ['Kunduzgi', 'Kechki', 'Masofaviy', 'Dual', 'Boshqa'];
  var LANGS = ['O‘zbek', 'Rus', 'Qoraqalpoq', 'Ingliz', 'Boshqa'];
  var NOCALC = { kasb: 1, oth: 1 };   // creative exam or another language-and-literature: points can't be counted

  /* data = { year, u: [[name, region]], d: [[u, code, name, form, lang, gN, cN, gS, cS, s1, s2]] } -> rows */
  function rows(data) {
    return data.d.map(function (r, i) {
      return { i: i, u: r[0], uni: data.u[r[0]][0], region: data.u[r[0]][1], code: r[1], name: r[2], form: r[3], lang: r[4],
               gN: r[5], cN: r[6], g: r[7] || null, c: r[8] || null, s1: r[9], s2: r[10] };
    });
  }
  // the student's certificate points for one pair of subjects (cached per pair); null when it can't be counted
  function pairPoints(st, s1, s2, onDate, cache) {
    if (!s1 || !s2 || NOCALC[s1] || NOCALC[s2]) return null;
    var k = s1 + '|' + s2;
    if (cache && k in cache) return cache[k];
    var nat = (st.plan && st.plan.native) || 'kaa';
    var b = function (x) { return x === 'kaa' && nat === 'kaa' ? 'ona' : x; };   // Karakalpak language = mother tongue here
    var r = D.calc(st, onDate, { block1: b(s1), block2: b(s2), native: nat });
    if (cache) cache[k] = r;
    return r;
  }
  /* One direction for one student.
     pts: the points to compare (certificates only, or a target the student aims for); test: points still open on the test.
     Status per kind (grant / contract): 'ok' = enough already · 'test' = reachable with the test (need = points to get)
     · 'no' = not reachable even with a perfect test · null = no places of that kind. */
  function judge(row, pts, test) {
    var one = function (places, score) {
      if (!places || !score) return null;
      if (pts >= score) return { st: 'ok', need: 0, margin: Math.round((pts - score) * 10) / 10 };
      var need = Math.round((score - pts) * 10) / 10;
      return { st: pts + test >= score ? 'test' : 'no', need: need };
    };
    return { g: one(row.gN, row.g), c: one(row.cN, row.c) };
  }
  /* All directions for a student. opts: { onDate, base: 'sure' | 'target' | number, target, form, lang, region, field: 'mine' | 'all' }
     Returns [{ row, r (dtm), pts, j: judge, mine }] */
  function match(st, all, opts) {
    opts = opts || {};
    var cache = {}, out = [], plan = st.plan || {};
    all.forEach(function (row) {
      if (opts.form !== undefined && opts.form !== null && row.form !== opts.form) return;
      if (opts.lang !== undefined && opts.lang !== null && row.lang !== opts.lang) return;
      if (opts.region && row.region !== opts.region) return;
      var r = pairPoints(st, row.s1, row.s2, opts.onDate, cache); if (!r) return;
      var mine = !!(plan.block1 && sameBlock(row.s1, plan.block1, plan.native) && sameBlock(row.s2, plan.block2, plan.native));
      if (opts.field === 'mine' && !mine) return;
      var pts = typeof opts.base === 'number' ? opts.base : opts.base === 'target' && opts.target ? Math.max(r.sure, opts.target) : r.sure;
      out.push({ row: row, r: r, pts: pts, mine: mine, j: judge(row, pts, typeof opts.base === 'number' ? 0 : r.test) });
    });
    return out;
  }
  function sameBlock(x, b, nat) { return x === b || (x === 'kaa' && b === 'ona' && (nat || 'kaa') === 'kaa'); }
  // order: grant already enough (best margin first), grant with the test (smallest need), contract the same way
  function rank(list) {
    var key = function (m) {
      var g = m.j.g, c = m.j.c;
      if (g && g.st === 'ok') return [0, -(m.row.g || 0)];
      if (g && g.st === 'test') return [1, g.need];
      if (c && c.st === 'ok') return [2, -(m.row.c || 0)];
      if (c && c.st === 'test') return [3, c.need];
      return [4, (g ? g.need : 0) + (c ? c.need : 0)];
    };
    return list.map(function (m) { return [key(m), m]; }).sort(function (a, b) { return a[0][0] - b[0][0] || a[0][1] - b[0][1] || a[1].row.uni.localeCompare(b[1].row.uni); })
      .map(function (x) { return x[1]; });
  }
  // counts for a student: { gOk, gTest, cOk, cTest } over a matched list
  function counts(list) {
    var n = { gOk: 0, gTest: 0, cOk: 0, cTest: 0 };
    list.forEach(function (m) {
      if (m.j.g && m.j.g.st === 'ok') n.gOk++; else if (m.j.g && m.j.g.st === 'test') n.gTest++;
      if (m.j.c && m.j.c.st === 'ok') n.cOk++; else if (m.j.c && m.j.c.st === 'test') n.cTest++;
    });
    return n;
  }
  return { FORMS: FORMS, LANGS: LANGS, rows: rows, pairPoints: pairPoints, judge: judge, match: match, rank: rank, counts: counts, sameBlock: sameBlock };
})();
if (typeof module !== 'undefined') module.exports = UNI;
