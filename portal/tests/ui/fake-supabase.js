// Stand-in for supabase-js used ONLY by tests/ui/check_pages.py (no network, sample data from sample.json).
(function () {
  const D = window.__DATA, ROLE = window.__ROLE || 'admin';
  const ME = { id: { admin: '00000000-0000-0000-0000-0000000000a1', student: '00000000-0000-0000-0000-0000000000d1' }[ROLE] || '00000000-0000-0000-0000-0000000000c1',
    full_name: { admin: 'Alimbek Jumamuratov', student: 'Testova Aygúl' }[ROLE] || 'Muǵallimova Gúlnara', role: ROLE, class_name: ROLE === 'student' ? '5-A' : null };
  Object.assign(ME, window.__ME_EXTRA || {});   // per-test profile columns (check_profile.py)
  const people = [ME, { id: '00000000-0000-0000-0000-0000000000c2', full_name: 'Oqıtıwshıev Bekbol', role: 'teacher' },
    { id: '00000000-0000-0000-0000-0000000000c3', full_name: 'Ustazova Zarina', role: 'teacher' }];
  const extra = (D.student_accounts || []);
  const tables = { ...D, profiles: [ME].concat(extra), people };
  function builder(name) {
    let rows = (tables[name] || []).slice(), single = false, err = null, inserted = null;
    // the database fills search_key; here records.js (loaded by now) does the same job
    if (name === 'students') rows = rows.map(r => ({ ...r, search_key: r.search_key || (typeof normName === 'function' ? normName(r.full_name) : r.full_name) }));
    if (!(name in tables)) err = { code: 'PGRST205', message: 'not found' };
    if (window.__TERR && window.__TERR[name]) err = window.__TERR[name];   // per-test failing table (check_journal.py)
    const b = {
      select() { return b; }, order() { return b; },
      eq(c, v) {
        if (c.includes('.')) {   // filter on an embedded table, e.g. students.status with students!inner(status)
          const [rel, col] = c.split('.'), key = rel.replace(/s$/, '') + '_id';
          rows = rows.filter(r => { const o = (tables[rel] || []).find(x => x.id === r[key]); return o && String(o[col]) === String(v); });
        } else rows = rows.filter(r => String(r[c]) === String(v));
        return b;
      },
      in(c, vs) { rows = rows.filter(r => vs.map(String).includes(String(r[c]))); return b; },
      range(a, z) { rows = rows.slice(a, z + 1); return b; },
      maybeSingle() { single = true; return b; }, single() { single = true; return b; },
      update(v) { window.__WRITES = (window.__WRITES || []).concat([{ name, op: 'update', v }]); return b; },
      upsert(v) { window.__WRITES = (window.__WRITES || []).concat([{ name, op: 'upsert', v }]); return b; },
      insert(v) { window.__WRITES = (window.__WRITES || []).concat([{ name, op: 'insert', v }]); inserted = Array.isArray(v) ? v : [{ id: 9000 + (window.__WRITES.length), ...v }]; return b; },
      delete() { window.__WRITES = (window.__WRITES || []).concat([{ name, op: 'delete' }]); return b; },
      then(ok, bad) { if (inserted) rows = inserted; return Promise.resolve(err ? { data: null, error: err } : { data: single ? rows[0] || null : rows, error: null, count: rows.length }).then(ok, bad); }
    };
    // Any other query method (limit, gte, not, …) is accepted and ignored
    const P = new Proxy(b, { get: (o, k) => (k in o ? o[k] : () => P) });
    for (const k of ['select', 'order', 'eq', 'in', 'range', 'maybeSingle', 'single', 'update', 'upsert', 'insert', 'delete']) { const f = b[k]; b[k] = (...a) => { f(...a); return P; }; }
    return P;
  }
  function rpc(name, a) {
    if (name === 'people') return builder('people');   // set-returning function: filters chain like a table
    if (name === 'reg_get_code') return Promise.resolve({ data: 'TestCode', error: null });
    let data = null;
    if (name === 'new_academic_year') {
      const cur = D.academic_years.find(y => y.is_current);
      const cls = D.classes.filter(c => c.year_id === cur.id).sort((x, y) => x.grade - y.grade || x.letter.localeCompare(y.letter));
      const n = (c) => D.students.filter(s => s.current_class_id === c.id && s.status === 'studying').length;
      const plan = cls.map(c => ({ from: c.name, to: c.grade >= 11 ? null : (c.grade + 1) + '-' + c.letter, students: n(c) }))
        .concat(cls.filter(c => c.grade === 5).map(c => ({ from: null, to: '5-' + c.letter, students: 0 })));
      data = { from_year: cur.id, to_year: a.p_year, applied: a.p_apply, classes: plan,
        graduates: cls.filter(c => c.grade >= 11).reduce((s, c) => s + n(c), 0) };
    } else if (name === 'admit_students') {
      data = { added: a.p_rows.map((r, i) => ({ row: i + 1, name: r.full_name, code: 'KQM-2026-' + String(384 + i).padStart(4, '0') })), skipped: [], errors: [] };
    } else if (name === 'move_students' || name === 'set_students_status') data = a.p_ids.length;
    else if (name === 'link_student_account') { tables.students.forEach(s => { if (s.profile_id === a.p_profile) s.profile_id = null; if (s.id === a.p_student) s.profile_id = a.p_profile; }); }
    else if (name === 'task_names') data = (D.names || []).filter(x => a.ids.includes(x.id));
    else if (name === 'my_student_id') data = (tables.students.find(x => x.profile_id === ME.id) || {}).id || null;
    else if (name === 'uni_school_history') data = [{ applied: 3, offers: 2, enrolled: 1, last_year: 2026 }];
    else if (name === 'uni_recommenders') data = [{ id: '00000000-0000-0000-0000-0000000000c1', full_name: 'Muǵallimova Gúlnara', subject: 'Matematika' }, { id: '00000000-0000-0000-0000-0000000000a1', full_name: 'Alimbek Jumamuratov', job_title: 'Maslahatshı' }];
    else if (window.__RPCFN && window.__RPCFN[name]) { const r = window.__RPCFN[name](a); if (r && r.__error) { window.__RPC = (window.__RPC || []).concat([{ name, a }]); return Promise.resolve({ data: null, error: r.__error }); } data = r; }   // per-test answers (check_chat.py)
    window.__RPC = (window.__RPC || []).concat([{ name, a }]);
    return Promise.resolve({ data, error: null });
  }
  window.supabase = { createClient: () => ({
    auth: { getSession: async () => ({ data: { session: { user: { id: ME.id, email: 'x@kegeyliqm.uz', ...(window.__USER_EXTRA || {}) } } } }), signOut: async () => ({}),
      signInWithPassword: async (v) => { window.__PWTRY = (window.__PWTRY || 0) + 1; return v.password === (window.__PW || 'test-password') ? { data: { user: { id: ME.id } }, error: null } : { data: { user: null }, error: { message: 'Invalid login credentials', status: 400 } }; },
      getUser: async () => ({ data: { user: { id: ME.id, email: 'x@kegeyliqm.uz', ...(window.__USER_EXTRA || {}) } } }),
      updateUser: async (v) => { window.__RPC = (window.__RPC || []).concat([{ name: 'auth.updateUser', a: v }]); return { data: {}, error: null }; } },
    from: builder, rpc,
    storage: { from: () => ({ createSignedUrls: async () => ({ data: [] }), createSignedUrl: async () => ({ data: { signedUrl: '#' } }) }) }
  }) };
})();
