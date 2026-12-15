// Invented class for ejournal.html?demo=1 (training and tests). Everything lives in memory; nothing is sent anywhere.
window.EJ_DEMO = (() => {
  const iso = (d) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
  const names = ['Testov Aybek', 'Úlgibaev Dáwlet', 'Mısalova Aygúl', 'Sınaqbaeva Dilnaz', 'Nusqaev Islam', 'Úlgisheva Gúlnaz', 'Testbaeva Juldız', 'Sınaqov Murat', 'Mısalov Nurlan', 'Nusqaeva Perizat', 'Testova Ráno', 'Úlgiev Salamat', 'Sınaqova Tamara', 'Mısalbaev Azat', 'Nusqabaeva Zuxra'];
  const topics = ['Linear equations', 'Systems of equations', 'Graph of a function', 'Quadratic equations', 'Discriminant', 'Vieta’s theorem', 'Inequalities', 'Term test', 'Absolute value', 'Powers and roots', 'Review', 'Geometric progressions'];
  const js = [[1, '9-A', 9, 'Algebra', 0], [2, '9-A', 9, 'Geometry', 0], [3, '9-B', 9, 'Algebra', 1], [4, '10-A', 10, 'Algebra', 0], [5, '11-B', 11, 'Geometry', 2]].map(([id, cls, degree, subject, group]) => ({ id, cls, degree, subject, group }));
  const today = new Date(), days = [];
  for (let d = new Date(today), n = 0; n < 12; d.setDate(d.getDate() - 1)) { if (d.getDay() && d.getDay() % 2 === today.getDay() % 2 || iso(d) === iso(today)) { days.unshift(iso(d)); n++; } }
  const data = {};
  js.forEach(j => {
    const students = names.map((name, i) => ({ id: j.id * 100 + i, name })).filter((s, i) => !j.group || i % 2 === j.group - 1);
    const lessons = days.map((date, i) => {
      const big = i === 7, marks = {};
      students.forEach((s, k) => { if (i === 11 || (i === 10 && k > 8)) return; const r = (k * 7 + i * 5 + j.id) % 23; marks[s.id] = r === 4 ? 'N' : r === 9 ? 'S' : String(big ? 24 + r % 17 : 6 + r % 5); });
      return { id: j.id * 1000 + i, date, no: 1 + i % 6, term: 2, code: big ? '4' : '1', type: big ? 'ChSB' : 'Oddiy dars', max: big ? 40 : 10, topic: topics[i], hw: 'Ex. ' + (112 + i * 3), cw: 'Practice', open: i >= 9 || big, marks };
    });
    data[j.id] = { journal: { id: j.id, cls: j.cls, subject: j.subject, group: j.group }, students, lessons, today: iso(today) };
  });
  const copy = (x) => JSON.parse(JSON.stringify(x));
  return async (path, b) => {
    await new Promise(r => setTimeout(r, 250));
    if (path === '/journals') return { name: 'Testova Amina', journals: copy(js) };
    if (path === '/journal') { if (!data[b.id]) throw { code: 'not_own' }; return copy(data[b.id]); }
    if (path === '/now') return { add: [], plan: [] };
    if (path === '/save') {
      const d = data[b.journal], l = d.lessons.find(x => x.id === b.lesson);
      b.marks.forEach(m => { if (m.v) l.marks[m.s] = m.v; else delete l.marks[m.s]; });
      return { conflict: [], failed: [], why: null, data: copy(d) };
    }
    return {};
  };
})();
