// ===== Certificate tracker: shared rules =====
// Used by the website page certificates/ (inlined by _src/certmatrix.py) and by the portal page certs.html.
// One place decides which subjects a student needs and what colour every cell gets.
var CERT = (function () {
  // Matrix columns: subjects with a certificate exam
  var COLS = ['ma', 'en', 'fiz', 'kim', 'bio', 'tar', 'geo', 'kaa', 'uz', 'ru', 'ielts', 'sat'];
  // International certificates, shown for information: never required, never red.
  // IELTS also counts in the English column; SAT does not count as Maths for DTM.
  var EXTRA = { ielts: 1, sat: 1 };
  var LANGS = ['kaa', 'uz', 'ru'];
  // DTM block subject -> matrix column ('ona' = the student's mother tongue; law has no certificate exam)
  var BLOCK_COL = { ma: 'ma', fiz: 'fiz', kim: 'kim', bio: 'bio', en: 'en', tar: 'tar', geo: 'geo', uzb: 'uz', rus: 'ru', huq: null, ona: 'ONA' };
  var BLOCKS = ['ma', 'fiz', 'kim', 'bio', 'en', 'tar', 'geo', 'ona', 'uzb', 'rus', 'huq'];

  // Certificate subject as written by EduERP or by a teacher -> column
  function colOf(subject, certType) {
    var s = ((subject || '') + ' ' + (certType || '')).toLowerCase();
    if (/qoraqalpoq|qaraqalpaq|қорақалпоқ|каракалпак/.test(s)) return 'kaa';
    if (/ingliz|english|ielts|английск|inglis/.test(s)) return 'en';
    if (/tarix|tariyx|history|истори/.test(s)) return 'tar';
    if (/o[‘'`ʻ’]?zb|ózbek|узбек|ўзбек/.test(s)) return 'uz';
    if (/rus tili|russ|русск/.test(s)) return 'ru';
    if (/kimyo|ximiya|chem|хими/.test(s)) return 'kim';
    if (/fizika|physics|физик/.test(s)) return 'fiz';
    if (/biolog|биолог/.test(s)) return 'bio';
    if (/geograf|географ/.test(s)) return 'geo';
    if (/matem|math|математ|\bsat\b/.test(s)) return 'ma';
    return null;
  }
  var RANK = { 'A+': 6, 'A': 5, 'B+': 4, 'B': 3, 'C+': 2, 'C': 1, 'C2': 7, 'C1': 6, 'B2': 4, 'B1': 3 };
  function today() { var d = new Date(); return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2); }
  function isIntl(c) { return c.scope === 'international'; }
  function kind(c) { // nat | ielts | sat | other
    if (!isIntl(c)) return 'nat';
    var t = (c.type || '').toLowerCase();
    return /ielts/.test(t) ? 'ielts' : /sat/.test(t) ? 'sat' : c.col === 'en' ? 'ielts' : c.col === 'ma' ? 'sat' : 'other';
  }
  // A SAT record copied from EduERP is filed under Maths and holds only the Math section score (200–800), not the total (400–1600).
  function satMath(c) { return kind(c) === 'sat' && /matem|math|математ/i.test(c.subject || ''); }
  function label(c) {
    var k = kind(c);
    return k === 'ielts' ? 'IELTS ' + c.result : k === 'sat' ? (satMath(c) ? 'SAT Math ' : 'SAT ') + c.result : (c.level || c.result || '✓');
  }
  function valid(c, now) { return !c.valid_to || c.valid_to >= now; }
  function best(list, now) {
    return list.slice().sort(function (a, b) {
      var sa = kind(a) === 'sat', sb = kind(b) === 'sat';   // SAT: a total beats a Math-only record, then the higher score; the EduERP "level" means nothing there
      if (sa && sb) return (valid(a, now) - valid(b, now)) || (satMath(b) - satMath(a)) || (parseFloat(a.result) || 0) - (parseFloat(b.result) || 0);
      return (valid(a, now) - valid(b, now)) || ((RANK[a.level] || 0) - (RANK[b.level] || 0)) || (parseFloat(a.result) || 0) - (parseFloat(b.result) || 0);
    }).pop();
  }
  // Which columns the student needs: the two blocks + mother tongue + Maths + History. null = no field chosen yet.
  function required(plan) {
    if (!plan || (!plan.block1 && !plan.block2)) return null;
    var nat = plan.native || 'kaa', r = {};
    [plan.block1, plan.block2].forEach(function (b) { var c = BLOCK_COL[b]; if (c === 'ONA') c = nat; if (c) r[c] = 1; });
    r[nat] = 1; r.ma = 1; r.tar = 1;
    return r;
  }
  /* Cell status
     g = valid certificate · o = only expired ones · b = registered for an exam · y = preparing
     r = needed, nothing yet · n = not needed (field chosen, other subject) · e = not yet (grades 5–7, no field)
     x = optional international certificate, none */
  function cell(st, col, now) {
    var cs = st.certs[col] || [], tr = st.tracks[col] || {};
    if (cs.some(function (c) { return valid(c, now); })) return 'g';
    var inGroup = (st.groups[col] || []).length > 0;
    if (EXTRA[col]) return inGroup ? 'y' : cs.length ? 'o' : 'x';
    var need = st.req ? !!st.req[col] : st.grade >= 8;
    if (tr.status === 'registered') return 'b';
    if (tr.status === 'preparing' || inGroup) return 'y';
    if (cs.length) return 'o';
    if (st.req) return need ? 'r' : 'n';
    return need ? 'r' : 'e';
  }
  /* raw = { s: [[name, class, block1, block2, native]], c: [[i, subject, scope, type, level, result, valid_to]], t: [[i, subject, status, exam_date, teacher, helped]] }
     students may also carry an id (portal). Returns enriched students. */
  function build(raw, now) {
    now = now || today();
    var S = raw.s.map(function (r, i) {
      var plan = { block1: r[2], block2: r[3], native: r[4] };
      return { i: i, id: r[5], name: r[0], cls: r[1], grade: parseInt(r[1], 10) || 0, plan: plan, req: required(plan), certs: {}, tracks: {}, all: [], groups: {} };
    });
    raw.c.forEach(function (r) {
      var st = S[r[0]]; if (!st) return;
      var c = { col: colOf(r[1], r[3]), subject: r[1], scope: r[2], type: r[3], level: r[4], result: r[5], valid_to: r[6], from: r[7] || null, id: r[8] || null, file: !!r[9], teacher: r[10] || null };
      if (!c.col) return;
      var add = function (k) { (st.certs[k] = st.certs[k] || []).push(c); };
      var kd = kind(c);
      if (kd === 'ielts') { add('en'); add('ielts'); }
      else if (kd === 'sat') add('sat');
      else add(c.col);
      st.all.push(c);
    });
    // preparation groups (sql/30): g = [subject, title, teacher, tutor, days, start, end, place, room, centre, address, map, starts, ends, exam, note]
    var G = (raw.g || []).map(function (r, i) {
      return { i: i, id: r[16], subject: r[0], title: r[1], teacher: r[2], tutor: r[3], days: r[4] || [], start: r[5], end: r[6], place: r[7],
               room: r[8], centre: r[9], address: r[10], map: r[11], starts: r[12], ends: r[13], exam: r[14], note: r[15], members: [] };
    });
    (raw.m || []).forEach(function (r) {
      var st = S[r[0]], g = G[r[1]]; if (!st || !g) return;
      g.members.push(st.i); g.joined = g.joined || {}; g.joined[st.i] = r[2] || null;
      (st.groups[g.subject] = st.groups[g.subject] || []).push(g);
    });
    S.groups = G;
    // certificates of former students, no names (sql/31): [subject, scope, type, level, issue date]
    S.hist = (raw.h || []).map(function (r) { var c = { col: colOf(r[0], r[2]), subject: r[0], scope: r[1], type: r[2], level: r[3], from: r[4] }; c.kind = kind(c); return c; });
    raw.t.forEach(function (r) {
      var st = S[r[0]]; if (!st) return;
      st.tracks[r[1]] = { status: r[2], exam_date: r[3], teacher: r[4], helped: r[5] };
    });
    S.forEach(function (st) {
      st.st = {}; st.cnt = 0; st.score = 0; st.need = 0; st.got = 0;
      COLS.forEach(function (k) {
        var s = cell(st, k, now); st.st[k] = s;
        if (s === 'g' && k !== 'ielts') { st.cnt++; st.score += RANK[best(st.certs[k], now).level] || 1; }
        if (st.req && st.req[k]) { st.need++; if (s === 'g') st.got++; }
      });
    });
    return S;
  }
  // "Mon/Wed/Fri 15:00–16:30" from a group, with day names supplied by the page
  function schedule(g, dayNames) {
    var d = (g.days || []).slice().sort().map(function (n) { return dayNames[n - 1]; }).join(', ');
    var t = g.start ? String(g.start).slice(0, 5) + (g.end ? '–' + String(g.end).slice(0, 5) : '') : '';
    return [d, t].filter(Boolean).join(' · ');
  }
  return { schedule: schedule, COLS: COLS, EXTRA: EXTRA, LANGS: LANGS, BLOCKS: BLOCKS, BLOCK_COL: BLOCK_COL, colOf: colOf, label: label, kind: kind, satMath: satMath, valid: valid,
           best: best, required: required, cell: cell, build: build, today: today, RANK: RANK };
})();
if (typeof module !== 'undefined') module.exports = CERT;
