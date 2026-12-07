// ===== DTM points from certificates (portal/certs.html, tab "DTM") =====
// The admission test has 189 points: 1st subject 30 questions × 3.1 = 93, 2nd subject 30 × 2.1 = 63,
// compulsory block (mother tongue, maths, history) 10 × 1.1 = 11 each.
// A certificate replaces the test in its subject (2026 admission rules):
//   · national subject certificate: 65 points or more = the full points; 46–64.9 = score ÷ 65 × the full points
//   · foreign language (national or international): B2 or higher = the full points; B1 = 75 % of them
//     (IELTS 5.5+ counts as B2, 4.0–5.0 as B1)
// RULES holds every number, so a change in the rules is one edit here.
// A certificate counts wherever its subject is in the test (e.g. maths as 1st subject and as compulsory maths).
// Needs CERT (cert-core.js). Also loads in Node for the tests.
var DTM = (function () {
  var C = typeof CERT !== 'undefined' ? CERT : require('./cert-core.js');
  var RULES = { year: 2026, b1: 93, b2: 63, m: 11, total: 189, full: 65, low: 46, langB1: 0.75, ieltsB2: 5.5, ieltsB1: 4 };
  // lowest score of each national level: used only when a certificate has a level but no score
  var NAT_LOW = { 'A+': 70, 'A': 65, 'B+': 60, 'B': 55, 'C+': 50, 'C': 46 };
  var LANG_LV = { C2: 1, C1: 1, B2: 1, B1: 'B1' };
  var r2 = function (x) { return Math.round(x * 100) / 100; };

  // Share of the full points one certificate gives: { f: 0..1, est: true when guessed from the level, why }
  // null = this certificate gives no DTM points (SAT, unknown kind)
  function share(c) {
    var k = C.kind(c), lv = String(c.level || '').toUpperCase().trim(), v = parseFloat(String(c.result || '').replace(',', '.'));
    if (k === 'sat') return null;
    if (LANG_LV[lv] !== undefined) return { f: LANG_LV[lv] === 'B1' ? RULES.langB1 : 1, why: LANG_LV[lv] === 'B1' ? 'b1' : 'full' };
    if (k === 'ielts' || k === 'other') {
      if (isNaN(v) || v > 9) return null;   // not an IELTS band and no CEFR level: cannot tell
      return v >= RULES.ieltsB2 ? { f: 1, why: 'full' } : v >= RULES.ieltsB1 ? { f: RULES.langB1, why: 'b1' } : { f: 0, why: 'low' };
    }
    var est = false;
    if (isNaN(v)) { if (NAT_LOW[lv] === undefined) return null; v = NAT_LOW[lv]; est = true; }
    if (v >= RULES.full) return { f: 1, why: 'full', est: est };
    if (v >= RULES.low) return { f: v / RULES.full, why: 'part', score: v, est: est };
    return { f: 0, why: 'low', score: v };
  }

  // Best points for one place in the test, counting only certificates still valid on the admission date
  function place(st, col, max, onDate) {
    var out = { col: col, max: max, pts: 0, cert: null, sh: null, lost: null, unknown: 0 };
    if (!col) { out.nocert = true; return out; }   // e.g. law: no certificate exam exists
    var now = C.today();
    (st.certs[col] || []).forEach(function (c) {
      var sh = share(c); if (!sh) { out.unknown++; return; }
      var p = r2(sh.f * max);
      if (C.valid(c, onDate)) { if (p > out.pts || (!out.cert && p === out.pts)) { out.pts = p; out.cert = c; out.sh = sh; } }
      else if (C.valid(c, now) && (!out.lost || p > out.lost.pts)) out.lost = { cert: c, pts: p };   // valid today, expired by admission
    });
    if (out.lost && out.lost.pts <= out.pts) out.lost = null;
    out.full = out.pts >= max - 0.005;
    return out;
  }

  // One student: null when no field is chosen yet
  function calc(st, onDate, plan) {
    plan = plan || st.plan;
    if (!plan || !plan.block1 || !plan.block2) return null;
    var nat = plan.native || 'kaa';
    var colOfBlock = function (b) { var c = C.BLOCK_COL[b]; return c === 'ONA' ? nat : (c || null); };
    var P = [
      { id: 'b1', block: plan.block1, col: colOfBlock(plan.block1), max: RULES.b1 },
      { id: 'b2', block: plan.block2, col: colOfBlock(plan.block2), max: RULES.b2 },
      { id: 'ona', col: nat, max: RULES.m },
      { id: 'ma', col: 'ma', max: RULES.m },
      { id: 'tar', col: 'tar', max: RULES.m }
    ].map(function (p) { var r = place(st, p.col, p.max, onDate); r.id = p.id; r.block = p.block; return r; });
    var sure = r2(P.reduce(function (a, p) { return a + p.pts; }, 0));
    // what would add the most: a missing certificate, a higher score, B1 → B2, renewing one that expires first
    var tips = P.filter(function (p) { return !p.full; }).map(function (p) {
      var gain = r2(p.max - p.pts), kind = p.nocert ? 'test' : p.lost ? 'renew' : !p.cert ? 'none' : p.sh.why === 'b1' ? 'b1' : 'raise';
      return { id: p.id, col: p.col, block: p.block, gain: gain, kind: kind, score: p.sh && p.sh.score };
    }).sort(function (a, b) { return b.gain - a.gain; });
    return { places: P, sure: sure, open: r2(RULES.total - sure), est: P.some(function (p) { return p.sh && p.sh.est; }),
             lost: P.filter(function (p) { return p.lost; }), tips: tips };
  }

  // Other fields: guaranteed points with the same certificates for each pair of block subjects
  function alternatives(st, pairs, onDate) {
    var nat = (st.plan && st.plan.native) || 'kaa';
    return (pairs || []).map(function (p) {
      var r = calc(st, onDate, { block1: p[0], block2: p[1], native: nat });
      return { a: p[0], b: p[1], sure: r ? r.sure : 0 };
    }).filter(function (x) { return !(st.plan && x.a === st.plan.block1 && x.b === st.plan.block2); })
      .sort(function (x, y) { return y.sure - x.sure; });
  }

  // Default admission date: 1 July of the coming admission (from August on, next year's)
  function admissionDate(now) {
    var d = now ? new Date(now + 'T00:00:00') : new Date(), y = d.getFullYear() + (d.getMonth() >= 7 ? 1 : 0);
    return y + '-07-01';
  }
  return { RULES: RULES, share: share, place: place, calc: calc, alternatives: alternatives, admissionDate: admissionDate };
})();
if (typeof module !== 'undefined') module.exports = DTM;
