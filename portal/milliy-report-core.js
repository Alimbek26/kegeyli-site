// Milliy dástúr, part 4: the counsellor's report as plain data (no page, tested in Node: tests/unit/milliy_report_test.js). Always in Uzbek, whatever language the portal has.
// MRC.build(d, period, today) → blocks [{h} | {p, b?, c?} | {t: {head, rows, w, a}} | {sign}], drawn by milliy-report.js as a page and as Word.
// period: 2026-12 | 2026 | 2026/2027 (1 Sep – 31 Aug). Every sentence is chosen by the numbers and must stay true for any data.
const MRC = (() => {
  const C = typeof MDC !== 'undefined' ? MDC : require('./milliy-core.js');
  const MON = ['yanvar', 'fevral', 'mart', 'aprel', 'may', 'iyun', 'iyul', 'avgust', 'sentabr', 'oktabr', 'noyabr', 'dekabr'];
  const STAGE = { considering: 'Ko‘rib chiqilmoqda', preparing: 'Hujjat tayyorlanmoqda', submitted: 'Topshirildi', interview: 'Suhbat', offer: 'Taklif olindi', conditional: 'Shartli taklif', waitlist: 'Kutish ro‘yxatida', rejected: 'Rad etildi', withdrawn: 'Bekor qilindi', enrolled: 'O‘qishga kirdi' };
  const FORM = { group: 'Guruh', one: 'Yakka', online: 'Onlayn', parents: 'Ota-onalar bilan' };
  const day = (s) => (s ? `${s.slice(8, 10)}.${s.slice(5, 7)}.${s.slice(0, 4)}` : '—');
  // created_at is a moment in UTC; the school's day is five hours ahead
  const local = (ts) => (ts ? new Date(new Date(ts).getTime() + 5 * 36e5).toISOString().slice(0, 10) : null);
  function range(p) {
    if (/^\d{4}-\d{2}$/.test(p)) { const [y, m] = p.split('-').map(Number), last = new Date(Date.UTC(y, m, 0)).getUTCDate(); return { from: `${p}-01`, to: `${p}-${last}`, name: `${y}-yil ${MON[m - 1]} oyi`, next: 'Keyingi oy rejasi' }; }
    if (/^\d{4}\/\d{4}$/.test(p)) { const [a, b] = p.split('/'); return { from: `${a}-09-01`, to: `${b}-08-31`, name: `${a}–${b}-o‘quv yili`, next: 'Keyingi davr rejasi' }; }
    return { from: `${p}-01-01`, to: `${p}-12-31`, name: `${p}-yil`, next: 'Keyingi yil rejasi' };
  }
  // the periods that can be chosen: from the first record to today, newest first
  function periods(first, today) {
    const y0 = +first.slice(0, 4), y1 = +today.slice(0, 4), m1 = +today.slice(5, 7), out = { month: [], school: [], year: [] };
    for (let y = y1; y >= y0; y--) { out.year.push(String(y)); for (let m = y === y1 ? m1 : 12; m >= (y === y0 ? +first.slice(5, 7) : 1); m--) out.month.push(`${y}-${String(m).padStart(2, '0')}`); }
    const s = (d) => +d.slice(0, 4) - (+d.slice(5, 7) < 9 ? 1 : 0); for (let y = s(today); y >= s(first); y--) out.school.push(`${y}/${y + 1}`);
    return out;
  }
  // everything the report counts; end = the last day it may speak about
  function numbers(d, period, today) {
    const r = range(period), end = r.to < today ? r.to : today, inR = (x) => !!x && x >= r.from && x <= end;
    const held = d.meets.filter(m => m.status === 'held' && inR(m.held_on)).sort((a, b) => a.held_on.localeCompare(b.held_on) || a.id - b.id), ids = new Set(held.map(m => m.id)), att = d.att.filter(a => ids.has(a.meeting_id));
    const people = d.students.filter(s => s.status === 'active' || att.some(a => a.student_id === s.id)).sort((a, b) => a.full_name.localeCompare(b.full_name)), has = new Set(people.map(s => s.id));
    const batches = Object.values(d.tasks.filter(x => has.has(x.student_id) && (local(x.created_at) || r.from) <= end && (!x.done_on || x.done_on >= r.from)).reduce((o, x) => { (o[x.batch] ||= []).push(x); return o; }, {}))
      .sort((a, b) => (a[0].due_on || '9').localeCompare(b[0].due_on || '9'));
    const tk = batches.flat(), done = (x) => !!x.done_on && x.done_on <= end;
    const apps = (d.apps || []).filter(a => has.has(a.student_id)), rate = (d.rating || []).filter(x => has.has(x.student_id));
    const st = people.map(s => {
      const sc = d.scores.filter(x => x.student_id === s.id && (!x.on_date || x.on_date <= end)), v = (k) => { const x = C.latest(sc, k); return x ? +x.score : null; };
      const p = d.prog.filter(x => x.student_id === s.id && x.taken_on <= end).sort((a, b) => b.taken_on.localeCompare(a.taken_on))[0] || null;
      return { s, ielts: v('ielts'), sat: v('sat'), gpa: v('gpa'), p, att: C.attendance(att.filter(a => a.student_id === s.id).map(a => a.mark)), pts: C.points(rate.filter(x => x.student_id === s.id)) };
    });
    return { r, end, held, att, people, batches, tk, st, apps, rate, doneN: tk.filter(done).length, lateN: tk.filter(x => !done(x) && x.due_on && x.due_on < end).length, done, share: C.attendance(att.map(a => a.mark)), sent: apps.filter(a => inR(a.submitted_on)).length, won: apps.filter(a => ['offer', 'conditional', 'enrolled'].includes(a.stage)) };
  }
  const n1 = (v) => (v == null ? '—' : String(v)), pc = (v) => (v == null ? '—' : v + '%');
  function build(d, period, today) {
    const N = numbers(d, period, today), { r, end, held, people, st, apps, rate } = N, B = [];
    const name = (id) => d.students.find(s => s.id === id)?.full_name || '—', uni = (id) => d.unis?.[id]?.name || '—';
    B.push({ p: '“Prezident iqtidorli farzandlari” Milliy dasturi bo‘yicha', b: true, c: true }, { p: 'maslahatchi hisoboti', b: true, c: true }, { p: `Davr: ${r.name}${end < r.to ? ` (${day(end)} holatiga)` : ''}`, c: true });
    B.push({ h: 'Umumiy ko‘rsatkichlar' });
    const forms = Object.keys(FORM).map(k => [FORM[k].toLowerCase(), held.filter(m => m.form === k).length]).filter(x => x[1]).map(x => `${x[0]} – ${x[1]}`).join(', ');
    const rows = [['Biriktirilgan o‘quvchilar soni', people.length], [`O‘tkazilgan uchrashuvlar${forms ? ` (${forms})` : ''}`, held.length], ['Uchrashuvlarda qatnashish', pc(N.share)], ['Vazifalar: jami / bajarildi / muddati o‘tgan', `${N.tk.length} / ${N.doneN} / ${N.lateN}`]];
    const best = (k) => { const v = st.map(x => x[k]).filter(x => x != null); return v.length ? `${v.length} o‘quvchi, eng yuqori ${Math.max(...v)}` : 'yo‘q'; };
    rows.push(['IELTS natijasi borlar', best('ielts')], ['SAT natijasi borlar', best('sat')]);
    if (d.apps) rows.push(['Universitet arizalari: jami / shu davrda topshirildi / taklif olindi', `${apps.length} / ${N.sent} / ${N.won.length}`]);
    if (d.rating) rows.push(['Dastur reytingi: tasdiqlandi / tekshiruvda / rad etildi', `${['approved', 'review', 'rejected'].map(k => rate.filter(x => x.state === k).length).join(' / ')}`]);
    B.push({ t: { head: ['Ko‘rsatkich', 'Soni'], rows: rows.map(x => x.map(String)), w: [68, 32], a: ['left', 'center'] } });
    if (d.notes?.done) B.push({ h: 'Bajarilgan ishlar' }, { p: d.notes.done });
    B.push({ h: 'O‘quvchilar natijalari' });
    const pr = (x, k) => pc(C.share(C.course(x.p, k)));
    B.push(people.length ? { t: { head: ['№', 'F.I.Sh.', 'Sinf', 'IELTS', 'SAT', 'O‘rtacha baho', 'Darslar: IELTS / Mat. / Ingl.', 'Qatnashish', 'Reyting balli'], rows: st.map((x, i) => [String(i + 1), x.s.full_name, n1(x.s.grade), n1(x.ielts), n1(x.sat), n1(x.gpa), `${pr(x, 'ielts')} / ${pr(x, 'math')} / ${pr(x, 'eng')}`, pc(x.att), n1(x.pts)]), w: [5, 25, 6, 8, 7, 10, 17, 13, 9], a: ['center', 'left', ...Array(7).fill('center')] } } : { p: 'Ro‘yxatda o‘quvchi yo‘q.' });
    B.push({ h: 'Uchrashuvlar' }, held.length ? { t: { head: ['Sana', 'Shakli', 'Mavzu', 'Qatnashdi'], rows: held.map(m => { const l = N.att.filter(a => a.meeting_id === m.id); return [day(m.held_on), FORM[m.form], m.topic, `${l.filter(a => C.LV(a.mark)).length} / ${l.length}`]; }), w: [14, 18, 52, 16], a: ['center', 'left', 'left', 'center'] } } : { p: 'Bu davrda uchrashuv qayd etilmagan.' });
    B.push({ h: 'Vazifalar' }, N.batches.length ? { t: { head: ['Vazifa', 'Muddati', 'Bajardi'], rows: N.batches.map(b => [b[0].title, day(b[0].due_on), `${b.filter(N.done).length} / ${b.length}`]), w: [66, 17, 17], a: ['left', 'center', 'center'] } } : { p: 'Bu davrda vazifa qayd etilmagan.' });
    if (apps.length) B.push({ h: 'Universitet arizalari' }, { t: { head: ['O‘quvchi', 'Universitet', 'Holati', 'Muddati'], rows: apps.slice().sort((a, b) => name(a.student_id).localeCompare(name(b.student_id)) || (a.deadline || '9').localeCompare(b.deadline || '9')).map(a => [name(a.student_id), uni(a.university_id), STAGE[a.stage] || a.stage, day(a.deadline)]), w: [30, 34, 21, 15], a: ['left', 'left', 'left', 'center'] } });
    if (apps.length || rate.length) B.push({ p: `Arizalar va reyting holati ${day(today)} kuniga ko‘rsatilgan.`, s: true });
    if (d.notes?.problems) B.push({ h: 'Muammolar va takliflar' }, { p: d.notes.problems });
    if (d.notes?.plans) B.push({ h: r.next }, { p: d.notes.plans });
    B.push({ sign: ['Maslahatchi', d.me || ''], on: day(today) });
    return B;
  }
  return { range, periods, numbers, build, day };
})();
if (typeof module !== 'undefined') module.exports = MRC;
