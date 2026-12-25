/* ===== "Keyingi qádem" (next step): the rules =====
   Plain JS without a page or database, tested in tests/unit/next_test.js. Page: student-next.js (NXT).
   Turns what the portal already knows about ONE student into at most three tasks for this week, the most urgent first.
   The points come from dtm-core.js (DTM.calc), never worked out again here. */
var NXC = (function () {
  var WIN = 30, MIN = 3, DROP = 1, LOW = 6, SOON = 90;
  var ms = function (d) { return Date.parse(String(d).slice(0, 10) + 'T00:00:00Z'); };
  var days = function (a, b) { return Math.round((ms(b) - ms(a)) / 864e5); };
  var r1 = function (x) { return Math.round(x * 10) / 10; };

  /* marks: [{ subject, date, ten }] (grades on the 10-point scale). Compares the last 30 days with the time before.
     Counted back from the newest grade, not from today: after a holiday nothing changes by itself. At least 3 grades on both sides. */
  function trend(marks) {
    var by = {}, last = '';
    (marks || []).forEach(function (m) { if (m.ten == null || isNaN(m.ten)) return; (by[m.subject] = by[m.subject] || []).push(m); if (m.date > last) last = m.date; });
    return Object.keys(by).map(function (s) {
      var a = [], b = [];
      by[s].forEach(function (m) { (days(m.date, last) < WIN ? a : b).push(m.ten); });
      var avg = function (l) { return l.reduce(function (x, y) { return x + y; }, 0) / l.length; };
      return a.length < MIN ? null : { subject: s, now: r1(avg(a)), before: b.length >= MIN ? r1(avg(b)) : null, d: b.length >= MIN ? avg(a) - avg(b) : 0 };
    }).filter(Boolean);
  }

  /* x = { today, saved, r (DTM.calc or null), target, certs: { col: [cert] }, tracks: [{ subject, status, exam_date }],
           groups: [{ id, subject, title }], mine: [group ids], trend: trend() }
     → { pct, tasks (≤ 3), later, good } ; task = { kind, key, w, …values for its sentence } */
  function build(x) {
    var T = [], good = [], r = x.r, used = {};
    var group = function (col) { return (x.groups || []).filter(function (g) { return g.subject === col; })[0] || null; };
    var valid = function (col) { return ((x.certs || {})[col] || []).some(function (c) { return !c.valid_to || c.valid_to >= x.today; }); };
    if (!x.saved) T.push({ kind: 'field', key: 'field', w: 90 });

    (x.tracks || []).forEach(function (t) {
      if (t.status !== 'registered' || !t.exam_date) return;
      var n = days(x.today, t.exam_date);
      if (n >= 0 && n <= 45) { used[t.subject] = 1; T.push({ kind: 'exam', key: 'exam:' + t.subject, col: t.subject, date: t.exam_date, n: n, w: n <= 14 ? 100 - n / 10 : 80 }); }
      else if (n < 0 && n >= -60) { used[t.subject] = 1; T.push({ kind: 'result', key: 'result:' + t.subject, col: t.subject, date: t.exam_date, w: 70 }); }
    });
    // the last valid certificate of a subject runs out within 90 days
    Object.keys(x.certs || {}).forEach(function (col) {
      if (used[col] || !valid(col)) return;
      var ends = x.certs[col].map(function (c) { return c.valid_to || '9999-12-31'; }).sort(), e = ends[ends.length - 1];
      if (e <= '9999' && days(x.today, e) <= SOON) { used[col] = 1; T.push({ kind: 'ends', key: 'ends:' + col, col: col, date: e, n: days(x.today, e), w: 85 }); }
    });
    // certificates that add the most points to the chosen field; one task per subject (it may count twice: block + compulsory)
    var gain = {};
    if (r) r.tips.forEach(function (p) { if (p.kind !== 'test' && !used[p.col]) { var g = gain[p.col] = gain[p.col] || { col: p.col, kind: p.kind, score: p.score, gain: 0 }; g.gain = r1(g.gain + p.gain); } });
    Object.keys(gain).forEach(function (col) {
      var g = gain[col], old = !valid(col) && ((x.certs || {})[col] || []).map(function (c) { return c.valid_to; }).sort().pop(), gr = group(col);
      T.push({ kind: g.kind === 'none' && old ? 'expired' : g.kind, key: 'cert:' + col, cert: true, col: col, gain: g.gain, score: g.score, date: old || null,
        group: gr, member: !!gr && (x.mine || []).indexOf(gr.id) >= 0, w: 40 + Math.min(30, g.gain / 3) + (old ? 20 : 0) + (g.kind === 'renew' ? 12 : 0) - (r.sure >= x.target ? 25 : 0) });   // goal reached: less urgent
    });
    (x.trend || []).forEach(function (s) {
      if (s.now < LOW) T.push({ kind: 'low', key: 'grade:' + s.subject, grade: true, subject: s.subject, now: s.now, w: 66 });
      else if (s.before != null && s.d <= -DROP) T.push({ kind: 'drop', key: 'grade:' + s.subject, grade: true, subject: s.subject, now: s.now, before: s.before, w: 50 + Math.min(20, -s.d * 10) });
      else if (s.before != null && s.d >= DROP) good.push({ kind: 'up', subject: s.subject, now: s.now, before: s.before, d: s.d });
    });
    if (r) r.places.forEach(function (p) { if (p.full && !good.some(function (g) { return g.col === p.col; })) good.push({ kind: 'full', col: p.col, d: p.max / 100 }); });

    T.sort(function (a, b) { return b.w - a.w || (a.key < b.key ? -1 : 1); });
    // three tasks, not three times the same: at most two certificates and two school subjects while something else is waiting
    var pick = [], rest = [], n = { cert: 0, grade: 0 };
    T.forEach(function (t) {
      var k = t.cert ? 'cert' : t.grade ? 'grade' : '';
      if (pick.length < 3 && (!k || n[k] < 2)) { pick.push(t); if (k) n[k]++; } else rest.push(t);
    });
    while (pick.length < 3 && rest.length) pick.push(rest.shift());
    if (pick.length < 3) pick.push({ kind: 'talk', key: 'talk', w: 10 });
    good.sort(function (a, b) { return b.d - a.d; });
    return { pct: r && x.target ? Math.max(0, Math.min(100, Math.floor(r.sure / x.target * 100))) : null, tasks: pick, later: rest.slice(0, 4), good: good.slice(0, 3) };
  }
  // the 1 July on which this student applies (grade 11 = the coming one)
  function applyDate(nearest, grade) { return (+nearest.slice(0, 4) + Math.max(0, 11 - grade)) + nearest.slice(4); }
  return { trend: trend, build: build, applyDate: applyDate, days: days };
})();
if (typeof module !== 'undefined') module.exports = NXC;
