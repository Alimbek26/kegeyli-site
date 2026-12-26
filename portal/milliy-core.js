// Milliy dastur: plain rules without a page (tested in Node: tests/unit/milliy_core_test.js). Used by milliy.js.
const MDC = (() => {
  // "Qaraqalpaq", "Qaraqalpaq’ " and capitals count as the same name
  const key = (s) => String(s || '').normalize('NFKD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/ı/g, 'i').replace(/[^\p{L} ]/gu, '').replace(/\s+/g, ' ').trim();
  const isoDay = (s) => { const m = /(\d{2})\.(\d{2})\.(\d{4})/.exec(s || ''); return m ? `${m[3]}-${m[2]}-${m[1]}` : null; };
  const pct = (s) => { const m = /^(\d+(?:\.\d+)?)%$/.exec(s || ''); return m ? +m[1] : null; };
  // Text copied from the dashboard of advisor.milliydastur.uz (English version) → [{name, last_on, tests, accuracy, avg_score, courses}]
  function readPlatform(text) {
    const L = String(text || '').split(/[\n\r\t]+/).map(x => x.replace(/\u00a0/g, ' ').trim()).filter(Boolean), low = L.map(x => x.toLowerCase()), out = new Map();
    const at = (name) => { const k = key(name); if (!out.has(k)) out.set(k, { name, last_on: null, tests: null, accuracy: null, avg_score: null, courses: [] }); return out.get(k); };
    // 1) the table: name, #number, accuracy %, average %, tests
    const a = low.findIndex(x => x.startsWith('lessons completion overview')), z = low.findIndex((x, i) => i > a && x === 'task progress');
    if (a >= 0) for (let i = a + 1; i < (z < 0 ? L.length : z) - 3; i++) {
      if (/^#\d+$/.test(L[i]) && pct(L[i + 1]) != null && pct(L[i + 2]) != null && /^\d+$/.test(L[i + 3])) Object.assign(at(L[i - 1]), { accuracy: pct(L[i + 1]), avg_score: pct(L[i + 2]), tests: +L[i + 3] });
    }
    // 2) the cards: "Student name:", name, … courses
    const starts = low.flatMap((x, i) => (/^student name:?$/.test(x) ? [i] : []));
    starts.forEach((s, n) => {
      const end = starts[n + 1] ?? L.length, r = at(L[s + 1]);
      for (let i = s + 2; i < end; i++) {
        if (/^last online:?$/.test(low[i])) { r.last_on = isoDay(L[i + 1]); continue; }
        if (low[i + 1] === 'overall result' && low[i + 3] === 'completed') { r.courses.push({ n: L[i], all: true, r: L[i + 2] }); i += 4; } else
        if (low[i + 1] === 'left to-do' && low[i + 3] === 'completed' && /^\d+$/.test(L[i + 2]) && /^(\d+|all)$/i.test(L[i + 4] || '')) {
          const left = +L[i + 2], done = +L[i + 4]; r.courses.push(Number.isFinite(done) ? { n: L[i], d: done, t: done + left } : { n: L[i], all: true }); i += 4;
        }
      }
    });
    return [...out.values()];
  }
  const LV = (m) => (m === 'came' || m === 'late');
  // attendance of held meetings; an excused absence does not count against the student
  function attendance(marks) { const c = marks.filter(LV).length, all = marks.filter(m => m && m !== 'excused').length; return all ? Math.round(c / all * 100) : null; }
  // newest official score of a kind; a score without a day counts as older than one with a day
  function latest(scores, kind, mock = false) {
    return scores.filter(s => s.kind === kind && !!s.mock === mock).sort((x, y) => (y.on_date || '').localeCompare(x.on_date || '') || String(y.created_at || '').localeCompare(String(x.created_at || '')) || y.id - x.id)[0] || null;
  }
  const addDays = (iso, n) => { const d = new Date(iso + 'T12:00:00Z'); d.setUTCDate(d.getUTCDate() + n); return d.toISOString().slice(0, 10); };
  // what needs the counsellor's attention today: [{k: reason, ids: [...]}], most urgent first. held = the student's held meetings, newest first
  function alerts({ students, held, tasks, progress, today }) {
    const r = { missed2: [], overdue: [], offline: [], nomeet: [], exam: [] };
    students.filter(s => s.status === 'active').forEach(s => {
      const h = held(s.id).filter(x => x.mark), last = h.find(x => LV(x.mark)), p = progress(s.id);
      if (h.length > 1 && h[0].mark === 'absent' && h[1].mark === 'absent') r.missed2.push(s.id);
      if (tasks.some(x => x.student_id === s.id && !x.done_on && x.due_on && x.due_on < today)) r.overdue.push(s.id);
      if (p?.last_on && p.last_on < addDays(today, -30)) r.offline.push(s.id);
      if (!last || last.day < addDays(today, -30)) r.nomeet.push(s.id);
      if ([s.ielts_on, s.sat_on].some(d => d && d >= today && d <= addDays(today, 30))) r.exam.push(s.id);
    });
    return Object.entries(r).filter(([, ids]) => ids.length).map(([k, ids]) => ({ k, ids }));
  }
  /* ---- lessons on the platform: snapshots = rows of md_progress of one student, newest first ---- */
  const KINDS = ['ielts', 'math', 'eng'];
  const kindOf = (n) => { const k = String(n || '').trim().toLowerCase(); return k === 'ielts' ? 'ielts' : k === 'sat math' ? 'math' : k === 'sat english' ? 'eng' : null; };   // mock tests are not a ring
  const course = (p, kind) => (p?.courses || []).find(c => kindOf(c.n) === kind) || null;
  const share = (c) => (!c ? null : c.all ? 100 : c.t ? Math.round(c.d / c.t * 100) : 0);
  // lessons done between two snapshots; a course that became "all" counts the lessons that were left. Never negative.
  function gained(now, then) {
    return (now?.courses || []).reduce((n, c) => { const o = (then?.courses || []).find(x => x.n === c.n); if (!o || o.all) return n + (o ? 0 : c.d || 0); return n + Math.max(0, (c.all ? o.t : c.d) - o.d); }, 0);
  }
  // change over about a week: against the newest copy that is 6 days or older, else the oldest one. null = only one copy so far
  function change(snaps) {
    if (snaps.length < 2) return null;
    const now = snaps[0], edge = addDays(now.taken_on, -6), base = snaps.slice(1).find(s => s.taken_on <= edge) || snaps[snaps.length - 1];
    return { n: gained(now, base), from: base.taken_on };
  }
  // the day since which no lesson was done (only from our own copies), or null when the last copy brought something new
  function still(snaps) { let d = null; for (let i = 1; i < snaps.length && !gained(snaps[0], snaps[i]); i++) d = snaps[i].taken_on; return d; }
  // lessons a week until the exam. exam ielts | sat (sat = both courses the student has). null = no date, date passed, or no lessons known
  function pace(p, exam, day, today) {
    if (!day || day < today) return null;
    const cs = (exam === 'ielts' ? ['ielts'] : ['math', 'eng']).map(k => course(p, k)).filter(Boolean); if (!cs.length) return null;
    const left = cs.reduce((n, c) => n + (c.all ? 0 : c.t - c.d), 0), weeks = Math.max(1, Math.ceil((new Date(day) - new Date(today)) / 6048e5));
    return { left, weeks, per: Math.ceil(left / weeks) };
  }
  // average share of a course over the students who take it
  function groupShare(ps, kind) { const v = ps.map(p => share(course(p, kind))).filter(x => x != null); return { n: v.length, pct: v.length ? Math.round(v.reduce((a, b) => a + b, 0) / v.length) : null }; }
  /* ---- the 100-point rating (sql/196): cards = rows of md_rating of one student ---- */
  const RCATS = ['ielts', 'sat', 'olymp', 'startup', 'exchange', 'volunteer', 'course', 'sport', 'art', 'hack'];
  // points the platform has given; a card counts only when it is approved. null = none yet
  const points = (cards) => { const v = cards.filter(c => c.state === 'approved' && c.points != null); return v.length ? Math.round(v.reduce((n, c) => n + +c.points, 0) * 100) / 100 : null; };
  // what the counsellor has to do for one student: [{k, cat, n?}], most urgent first. scores = the student's official and mock scores
  //   fix = rejected | date = a day that cannot be right | add = a real score but no card | proof = documents missing | send = everything is ready | wait = 30 days in review
  function rateTodo(cards, scores, today) {
    const out = [], by = (c) => cards.find(x => x.category === c);
    cards.forEach(c => {
      const it = c.items || [], miss = it.filter(i => !i.p).length, lim = c.sent_on || today;
      if (c.state === 'rejected') out.push({ k: 'fix', cat: c.category });
      if (c.state !== 'approved' && it.some(i => i.d && i.d > lim)) out.push({ k: 'date', cat: c.category });
      if (['collect', 'rejected'].includes(c.state) && miss) out.push({ k: 'proof', cat: c.category, n: miss });
      if (c.state === 'collect' && it.length && !miss) out.push({ k: 'send', cat: c.category });
      if (c.state === 'review' && c.sent_on && c.sent_on < addDays(today, -30)) out.push({ k: 'wait', cat: c.category, d: c.sent_on });
    });
    ['ielts', 'sat'].forEach(k => { if (!by(k) && latest(scores, k)) out.push({ k: 'add', cat: k }); });
    const o = ['fix', 'date', 'add', 'send', 'proof', 'wait']; return out.sort((a, b) => o.indexOf(a.k) - o.indexOf(b.k));
  }
  // the student's own list "what to do next" (dastur.html): d = answer of md_me(). Dated steps first, the nearest on top; a task the student said is done is not a step
  function mine(d, today) {
    const out = [], soon = (x, n) => x && x >= today && x <= addDays(today, n);
    d.tasks.filter(x => !x.done_on && !x.said_on).forEach(x => out.push({ k: x.due_on && x.due_on < today ? 'late' : 'task', t: x.title, d: x.due_on }));
    d.meetings.filter(m => m.status === 'planned' && soon(m.held_on, 14)).forEach(m => out.push({ k: 'meet', t: m.topic, d: m.held_on, at: m.starts_at }));
    d.apps.filter(a => ['considering', 'preparing'].includes(a.stage) && soon(a.deadline, 45)).forEach(a => out.push({ k: 'app', t: a.name, d: a.deadline, n: (a.checklist || []).filter(x => !x.done).length }));
    [['ielts', 'IELTS'], ['sat', 'SAT']].forEach(([k, n]) => { if (soon(d.me[k + '_on'], 45)) out.push({ k: 'exam', t: n, d: d.me[k + '_on'] }); });
    d.rating.filter(r => ['collect', 'rejected'].includes(r.state)).forEach(r => (r.items || []).filter(i => !i.p).forEach(i => out.push({ k: 'proof', t: i.t })));
    return out.sort((a, b) => (a.d || '9').localeCompare(b.d || '9'));
  }
  return { mine, RCATS, points, rateTodo, KINDS, course, share, gained, change, still, pace, groupShare, key, readPlatform, attendance, latest, alerts, addDays, LV };
})();
if (typeof module !== 'undefined') module.exports = MDC;
