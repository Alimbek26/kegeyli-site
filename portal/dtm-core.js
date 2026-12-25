// ===== DTM points from certificates (portal/certs.html, tab "DTM") =====
// The admission test has 189 points: 1st subject 30 questions × 3.1 = 93, 2nd subject 30 × 2.1 = 63,
// compulsory block (mother tongue, maths, history) 10 × 1.1 = 11 each.
// A certificate replaces the test in its subject (2026 admission rules):
//   · national subject certificate: 65 points or more = the full points; 46–64.9 = score ÷ 65 × the full points
//   · compulsory subjects (mother tongue, maths, history): any valid certificate (C and up) = the full 11
//   · foreign language (national or international): B2 or higher = the full points; B1 = 75 % of them
//     (IELTS 5.5+ counts as B2, 4.0–5.0 as B1)
// RULES holds every number, so a change in the rules is one edit here.
// A certificate counts wherever its subject is in the test (e.g. maths as 1st subject and as compulsory maths).
// A place that has certificate points keeps them; the test is counted only where there are none.
// Needs CERT (cert-core.js). Also loads in Node for the tests.
var DTM = (function () {
  var C = typeof CERT !== 'undefined' ? CERT : require('./cert-core.js');
  var RULES = { year: 2026, b1: 93, b2: 63, m: 11, total: 189, full: 65, low: 46, langB1: 0.75, ieltsB2: 5.5, ieltsB1: 4,
                mAnyFull: true,   // compulsory: any valid certificate gives the full points
                q: { b1: 30, b2: 30, m: 10 }, perQ: { b1: 3.1, b2: 2.1, m: 1.1 } };
  var qOf = function (p) { return p.id === 'b1' || p.id === 'b2' ? p.id : 'm'; };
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
  function place(st, col, max, onDate, compulsory) {
    var out = { col: col, max: max, pts: 0, cert: null, sh: null, lost: null, unknown: 0 };
    if (!col) { out.nocert = true; return out; }   // e.g. law: no certificate exam exists
    var now = C.today();
    (st.certs[col] || []).forEach(function (c) {
      var sh = share(c); if (!sh) { out.unknown++; return; }
      if (compulsory && RULES.mAnyFull && sh.f > 0) sh = { f: 1, why: 'full', est: sh.est, any: sh.f < 1 };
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
    var colOfBlock = function (b) { var c = C.BLOCK_COL[b]; if (c === undefined && C.COLS.indexOf(b) >= 0) c = b; return c === 'ONA' ? nat : (c || null); };
    var P = [
      { id: 'b1', block: plan.block1, col: colOfBlock(plan.block1), max: RULES.b1 },
      { id: 'b2', block: plan.block2, col: colOfBlock(plan.block2), max: RULES.b2 },
      { id: 'ona', col: nat, max: RULES.m },
      { id: 'ma', col: 'ma', max: RULES.m },
      { id: 'tar', col: 'tar', max: RULES.m }
    ].map(function (p) { var r = place(st, p.col, p.max, onDate, p.id === 'ona' || p.id === 'ma' || p.id === 'tar'); r.id = p.id; r.block = p.block; return r; });
    var sure = r2(P.reduce(function (a, p) { return a + p.pts; }, 0));
    // what would add the most: a missing certificate, a higher score, B1 → B2, renewing one that expires first
    var tips = P.filter(function (p) { return !p.full; }).map(function (p) {
      var gain = r2(p.max - p.pts), kind = p.nocert ? 'test' : p.lost ? 'renew' : !p.cert || (p.sh.why === 'low' && p.sh.score === undefined) ? 'none' : p.sh.why === 'b1' ? 'b1' : 'raise';
      return { id: p.id, col: p.col, block: p.block, gain: gain, kind: kind, score: p.sh && p.sh.score };
    }).sort(function (a, b) { return b.gain - a.gain; });
    var test = r2(P.filter(function (p) { return p.pts === 0; }).reduce(function (a, p) { return a + p.max; }, 0));
    return { places: P, sure: sure, open: r2(RULES.total - sure), test: test, est: P.some(function (p) { return p.sh && p.sh.est; }),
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

  // Reaching a target: how much of the remaining test is needed, and the fewest correct answers that would do it
  // (highest-value questions first). Only places without certificate points are on the test.
  function toTarget(r, target) {
    var need = r2(target - r.sure);
    if (need <= 0) return { reached: true, need: 0, answers: [], n: 0 };
    var left = need, n = 0, answers = [];
    r.places.filter(function (p) { return p.pts === 0; })
      .map(function (p) { var k = qOf(p); return { p: p, v: RULES.perQ[k], of: RULES.q[k] }; })
      .sort(function (a, b) { return b.v - a.v; })
      .forEach(function (x) {
        if (left <= 0.001) return;
        var k = Math.min(x.of, Math.ceil(left / x.v - 1e-9));
        left = r2(left - k * x.v); n += k;
        answers.push({ id: x.p.id, col: x.p.col, block: x.p.block, n: k, of: x.of });
      });
    return { reached: false, need: need, answers: answers, n: n, pct: r.test ? Math.min(100, Math.ceil(need / r.test * 100)) : null, impossible: left > 0.001 };
  }
  // "What if": the same student with another field and/or one more certificate { col, level, result, lang, ielts }
  // Text typed by a person: "62", "B+", "B2" or (English) "6.5" -> the certificate's fields
  function parseWhat(col, txt) {
    var v = String(txt || '').trim().toUpperCase().replace(',', '.');
    if (!v) return null;
    if (/^(A2|B1|B2|C1|C2)$/.test(v)) return col === 'en' ? { col: col, level: v, lang: true } : null;   // CEFR levels exist only for the foreign language
    if (/^(A\+|A|B\+|B|C\+|C)$/.test(v)) return { col: col, level: v };
    var n = parseFloat(v); if (isNaN(n) || n < 0 || n > 100) return null;
    if (col === 'en' && n <= 9) return { col: col, result: n, ielts: true };
    return { col: col, result: n };
  }
  function whatIf(st, onDate, plan, extra) {
    var copy = { plan: st.plan, certs: {} };
    Object.keys(st.certs).forEach(function (k) { copy.certs[k] = st.certs[k].slice(); });
    if (extra && extra.col) {
      var c = { col: extra.col, subject: '', scope: extra.ielts ? 'international' : 'national', type: extra.ielts ? 'IELTS' : extra.lang ? 'Chet tili' : '',
                level: extra.level || '', result: extra.result == null ? '' : String(extra.result), valid_to: null };
      (copy.certs[extra.col] = copy.certs[extra.col] || []).push(c);
    }
    return calc(copy, onDate, plan || st.plan);
  }
  // Across many students: which subject's certificates would add the most points (tests left out: no exam)
  function gains(list) {
    var by = {};
    list.forEach(function (x) {
      var seen = {};   // a student counts once per subject, even when it is both a block and compulsory
      x.r.tips.forEach(function (tp) {
        if (tp.kind === 'test') return;
        var g = by[tp.col] = by[tp.col] || { col: tp.col, pts: 0, n: 0, none: 0, raise: 0 };
        g.pts = r2(g.pts + tp.gain);
        if (seen[tp.col]) return;
        seen[tp.col] = 1; g.n++; if (tp.kind === 'none' || tp.kind === 'renew') g.none++; else g.raise++;
      });
    });
    return Object.keys(by).map(function (k) { return by[k]; }).sort(function (a, b) { return b.pts - a.pts; });
  }

  // Forecast: if each certificate still missing (or low) came out at the student's mock-test level.
  // pct = { col: percent of the mock maximum } — read like a certificate score (65+ = full, 46–64.9 = part).
  function forecast(r, pct) {
    var extra = 0, lines = [];
    r.places.forEach(function (p) {
      var v = pct && p.col ? pct[p.col] : undefined; if (p.full || v === undefined || v === null || isNaN(v)) return;
      var comp = p.id === 'ona' || p.id === 'ma' || p.id === 'tar';
      var f = v >= RULES.full || (comp && RULES.mAnyFull && v >= RULES.low) ? 1 : v >= RULES.low ? v / RULES.full : 0, to = r2(f * p.max);
      if (to > p.pts) { extra = r2(extra + to - p.pts); lines.push({ id: p.id, col: p.col, block: p.block, pct: v, from: p.pts, to: to }); }
    });
    return { sure: r.sure, total: r2(r.sure + extra), extra: extra, lines: lines };
  }

  // Default admission date: 1 July of the coming admission (from August on, next year's)
  function admissionDate(now) {
    var d = now ? new Date(now + 'T00:00:00') : new Date(), y = d.getFullYear() + (d.getMonth() >= 7 ? 1 : 0);
    return y + '-07-01';
  }
  return { RULES: RULES, share: share, place: place, calc: calc, alternatives: alternatives, admissionDate: admissionDate,
           toTarget: toTarget, forecast: forecast, whatIf: whatIf, parseWhat: parseWhat, gains: gains };
})();
if (typeof module !== 'undefined') module.exports = DTM;
