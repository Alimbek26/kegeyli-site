// Certificates in the paper tests (bank.html, sql/113). Loaded after cert-core.js and dtm-core.js, before bank-tests.js.
// The points of a certificate come ONLY from dtm-core.js (the same rules as the DTM tab of the certificates page); the test keeps a frozen copy.
const BC = (() => {
  const ID = { b1: 'b1', b2: 'b2', ona: 'ona', ma: 'mam', tar: 'tar' }, have = new Map();   // class id → students with their certificates
  const day = () => { let v = ''; try { v = localStorage.getItem('dtm-adm') || ''; } catch {} return /^\d{4}-\d{2}-\d{2}$/.test(v) && v >= localDay() ? v : DTM.admissionDate(localDay()); };
  async function load(classes) {
    const want = classes.filter(c => !have.has(c)); if (!want.length) return;
    const st = await fetchAll(() => sb.from('students').select('id, current_class_id').in('current_class_id', want).eq('status', 'studying').order('id')); if (st.error) throw st.error;
    const ids = st.data.map(s => s.id), by = {}; st.data.forEach(s => { by[s.id] = { id: s.id, cls: s.current_class_id, plan: {}, certs: {} }; });
    for (let i = 0; i < ids.length; i += 100) {
      const part = ids.slice(i, i + 100), [p, c] = await Promise.all([sb.from('cert_plans').select('student_id, block1, block2, native').in('student_id', part),
        sb.from('student_exam_certificates').select('student_id, subject, scope, cert_type, level, result, valid_to').in('student_id', part)]);
      if (p.error || c.error) throw p.error || c.error;
      (p.data || []).forEach(x => { if (by[x.student_id]) by[x.student_id].plan = x; });
      (c.data || []).forEach(x => { const col = CERT.colOf(x.subject, x.cert_type), s = by[x.student_id]; if (!col || !s) return;
        const z = { col, subject: x.subject, scope: x.scope, type: x.cert_type, level: x.level, result: x.result, valid_to: x.valid_to }; if (CERT.kind(z) === 'sat') return; (s.certs[col] = s.certs[col] || []).push(z); });
    }
    want.forEach(c => have.set(c, Object.values(by).filter(s => s.cls === c)));
  }
  // what qx_check / qx_make need. mode: all = every certificate replaces the test; full = only full points, a part-points one sits the test
  function build(classes, parts, lang, mode) {
    if (mode === 'none') return null;
    const out = {}, on = day();
    classes.flatMap(c => have.get(c) || []).forEach(s => {
      // the mother tongue counts in the language of the test; without a field only the compulsory subjects are looked at ('huq' has no certificate)
      const r = DTM.calc({ certs: s.certs }, on, { block1: s.plan.block1 || 'huq', block2: s.plan.block2 || 'huq', native: lang || s.plan.native || 'kaa' }), o = {};
      r.places.forEach(p => { const k = ID[p.id]; if (!parts.includes(k) || !(p.pts > 0)) return; const v = String(p.cert.result || ''), l = [CERT.kind(p.cert) === 'ielts' ? 'IELTS' : p.cert.level, v].filter(Boolean).join(' · ');
        o[k] = { p: p.pts, s: mode === 'all' || p.full, l }; });
      if (Object.keys(o).length) out[s.id] = o;
    });
    return out;
  }
  // points of a sheet: its test, its certificates, both. A part with a refused certificate counts by the test
  const of = (s) => Object.values(s.certs || {}).reduce((z, c) => z + (c.s ? +c.p : 0), 0);
  return { load, build, day, of };
})();
