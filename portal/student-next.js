/* Student page (student.html), tab "Keyingi qádem" (next step), grades 9–11: the goal, how close it is, three tasks for this week.
   Rules only in next-core.js (NXC); points from the DTM tab (SDM.data in student-dtm.js); grades from the PIIMA journal copy
   (RLS decides who sees them). Only reads: a task disappears by itself when the portal gets the certificate, result or grade.
   Labels nx_* in next-i18n.js, styles student-next.css (nx-). */
const NXT = (function () {
  let ready = null, forId = null, X = null;
  const n1 = (n) => (Math.round(n * 10) / 10).toString();
  const show = () => typeof FEATURES !== 'undefined' && FEATURES.nextstep && typeof SDM !== 'undefined' && SDM.show(classById(S.current_class_id));
  function reset() { ready = null; forId = null; X = null; }

  async function grades() {
    if (!FEATURES.journal) return [];
    const p = await sb.from('pj_students').select('piima_id, class_id, group_no').eq('student_id', S.id);
    const me = (p.data || [])[0]; if (!me) return [];
    const j = await sb.from('pj_journals').select('id, subject, group_no').eq('class_id', me.class_id);
    const js = (j.data || []).filter(x => !x.group_no || !me.group_no || x.group_no === me.group_no); if (!js.length) return [];
    const [l, m] = await Promise.all([
      fetchAll(() => sb.from('pj_lessons').select('id, journal_id, date, max_score').in('journal_id', js.map(x => x.id)).order('id')),
      fetchAll(() => sb.from('pj_marks').select('lesson_id, grade').eq('piima_student_id', me.piima_id).order('lesson_id'))]);
    if (l.error || m.error) return [];
    const subj = Object.fromEntries(js.map(x => [x.id, x.subject])), les = Object.fromEntries((l.data || []).map(x => [x.id, x]));
    return (m.data || []).map(x => { const q = les[x.lesson_id], g = parseFloat(String(x.grade ?? '').replace(',', '.')); return q && isFinite(g) ? { subject: subj[q.journal_id], date: q.date, ten: g * 10 / (q.max_score || 10) } : null; }).filter(Boolean);
  }
  async function load() {
    forId = S.id;
    const [d, tr, gr, gm, marks, unis] = await Promise.all([SDM.data(),
      sb.from('cert_tracks').select('subject, status, exam_date').eq('student_id', S.id),
      sb.from('cert_groups').select('id, subject, title, active').eq('active', true),
      sb.from('cert_group_members').select('group_id').eq('student_id', S.id),
      grades().catch(() => []), UGL.load(S.id)]);
    const near = DTM.admissionDate(localDay()), cls = classById(S.current_class_id), r = d.plan ? DTM.calc(d.st, near, d.plan) : null;
    const go = NXC.applyDate(near, cls.grade), sc = UGL.scores(d.st.certs);
    X = { d, r, go, unis, sc, grade: cls.grade, marks: marks.length,
      // certificates that will have run out when a 9th or 10th grader applies
      early: cls.grade < 11 && r ? r.places.filter((p, i, a) => p.cert && p.cert.valid_to && p.cert.valid_to < go && a.findIndex(q => q.col === p.col) === i).map(p => d.colName(p.col)) : [],
      out: NXC.build({ today: localDay(), saved: d.saved, r, target: d.target, certs: d.st.certs, tracks: tr.data || [], groups: gr.data || [], mine: (gm.data || []).map(x => x.group_id), trend: NXC.trend(marks),
        grade: cls.grade, unis: unis || [], scores: { ielts: sc.ielts.v, sat: sc.sat.v } }) };
  }

  // journal subjects with exactly one meaning are shown in the reader's language; the rest as PIIMA writes them (Algebra, Jahon tarixi…)
  const JS = { 'Matematika': 'ma', 'Fizika': 'fiz', 'Kimyo': 'kim', 'Biologiya': 'bio', 'Geografiya': 'geo', 'Ingliz tili': 'en', 'Rus tili': 'ru' };
  const sName = (k) => k.subject ? (JS[k.subject] ? X.d.colName(JS[k.subject]) : k.subject) : k.col ? X.d.colName(k.col) : '';
  const IC = { field: 'compass', exam: 'calendar', result: 'upload', ends: 'clock', expired: 'clock', renew: 'clock', none: 'award', raise: 'up', b1: 'up', low: 'book', drop: 'chart', talk: 'chat', apply: 'globe', take: 'award', lift: 'up' };
  const site = '/' + ({ kaa: '', en: 'en/', uz: 'uz/', ru: 'ru/' }[LANG] || '');
  // the sentence of a task, why it matters and its one button
  function words(k) {
    const s = sName(k), v = { s, n: k.n, g: k.gain != null ? n1(k.gain) : '', d: k.date ? fmtDate(k.date + 'T00:00:00') : '', v: k.score, a: k.now, b: k.before, x: k.test === 'sat' ? 'SAT' : 'IELTS', u: k.uni, m: k.need };
    let why = t('nx_' + k.kind + '_d', v);
    if ((k.cert || k.test) && k.group) why += ' ' + t(k.member ? 'nx_in_group' : 'nx_group', { t: k.group.title });
    const talk = own || isAdmin() ? { href: 'counsel.html', l: 'nx_b_talk' } : null;
    const b = k.kind === 'talk' ? talk : k.apply ? { href: 'universities.html', l: 'nx_b_apps' } : k.test ? (k.group && !k.member ? { href: site + 'certificates/groups/', l: 'nx_b_group' } : null) : k.kind === 'field' ? { go: 'dtm', l: 'nx_b_field' } : k.grade ? { go: 'journal', l: 'nx_b_journal' }
      : k.kind === 'ends' ? { go: 'ach', l: 'nx_b_cert' } : k.cert && k.group && !k.member ? { href: site + 'certificates/groups/', l: 'nx_b_group' } : { go: 'dtm', l: 'nx_b_points' };
    const chip = k.kind === 'lift' ? `${k.now} → ${k.need}` : k.kind === 'take' ? `${v.x} ${k.need}` : k.kind === 'exam' || k.apply ? t(k.n ? 'nx_in' : 'nx_today', v) : k.kind === 'ends' ? t('nx_left', v) : k.cert ? t('nx_plus', v) : k.kind === 'drop' ? `${k.before} → ${k.now}` : k.kind === 'low' ? String(k.now) : '';
    return { h: t('nx_' + k.kind, v), why, b, chip };
  }
  const btn = (b) => !b ? '' : b.go ? `<button type="button" class="btn" data-go="${b.go}">${esc(t(b.l))} ${icon('arrowRight', 16)}</button>`
    : `<a class="btn" href="${esc(b.href)}"${b.href[0] === '/' ? ' target="_blank" rel="noopener"' : ''}>${esc(t(b.l))} ${icon('arrowRight', 16)}</a>`;

  function hero() {
    const { d, r, out } = X, first = S.full_name.split(' ')[1] || S.full_name;
    if (!r) return `<section class="nx-hero nx-start"><span class="nx-comp">${icon('compass', 44)}</span><div><h2>${esc(t('nx_start', { n: first }))}</h2><p>${esc(t('nx_start_d'))}</p></div></section>`;
    const R = 52, L0 = 2 * Math.PI * R, done = r.sure >= d.target;
    const stops = r.places.map(p => `<li class="${p.full ? 'full' : p.pts > 0 ? 'part' : 'open'}"><i>${p.full ? icon('check', 16) : p.pts > 0 ? icon('star', 14) : ''}</i><span><em>${esc(t(p.id === 'b1' ? 'sdm_b1' : p.id === 'b2' ? 'sdm_b2' : p.id === 'ona' ? 'sdm_native' : 'sdm_m'))}</em><b>${esc(p.block ? d.blockName(p.block) : d.colName(p.col))}</b></span><small>${esc(n1(p.pts))} / ${p.max}</small></li>`).join('');
    return `<section class="nx-hero"><div class="nx-top">
      <div class="nx-ring" role="img" aria-label="${esc(t('nx_ring', { a: n1(r.sure), b: d.target }))}"><svg viewBox="0 0 120 120"><circle cx="60" cy="60" r="${R}"/>${out.pct ? `<circle class="on" cx="60" cy="60" r="${R}" stroke-dasharray="${L0 * out.pct / 100} ${L0}"/>` : ''}</svg><b>${out.pct}<small>%</small></b></div>
      <div class="nx-goal"><p>${esc(t(d.saved ? 'nx_goal' : 'nx_goal_try'))}</p><h2>${esc(d.blockName(d.plan.block1))} + ${esc(d.blockName(d.plan.block2))}</h2>
        <p class="nx-pts">${done ? esc(t('nx_done', { a: n1(r.sure), b: d.target })) : esc(t('nx_ring', { a: n1(r.sure), b: d.target }))}</p>
        <button type="button" class="nx-set" data-go="dtm">${icon('sliders', 15)} ${esc(t('nx_set'))}</button></div></div>
      <ol class="nx-path">${stops}</ol></section>`;
  }
  function html() {
    const { out, early, go } = X, w = out.tasks.map(words);
    const tasks = out.tasks.map((k, i) => `<li class="nx-task k-${k.grade ? 'grade' : k.cert ? 'cert' : k.kind}"><span class="nx-no">${i + 1}</span>
      <div class="nx-tx"><h3>${icon(IC[k.kind], 19)} ${esc(w[i].h)}</h3><p>${esc(w[i].why)}</p></div>${w[i].chip ? `<span class="nx-chip">${esc(w[i].chip)}</span>` : ''}${btn(w[i].b)}</li>`).join('');
    const later = out.later.map(k => { const x = words(k); return `<li>${icon(IC[k.kind], 17)}<span>${esc(x.h)}</span>${x.chip ? `<small>${esc(x.chip)}</small>` : ''}</li>`; }).join('');
    const good = out.good.map(g => `<li>${icon(g.kind === 'up' ? 'up' : 'check', 17)}<span>${esc(t('nx_good_' + g.kind, { s: sName(g) }))}</span>${g.kind === 'up' ? `<small>${g.before} → ${g.now}</small>` : ''}</li>`).join('');
    return hero() + `<div class="nx-h"><h2>${esc(t('nx_week'))}</h2><p>${esc(t(own ? 'nx_week_d' : 'nx_week_staff'))}</p></div><ol class="nx-tasks">${tasks}</ol>` + UGL.html(X.unis, X.sc, X.grade) +
      (early.length ? `<p class="nx-early">${icon('alert', 17)} <span>${esc(t('nx_early', { s: early.join(', '), y: go.slice(0, 4) }))}</span></p>` : '') +
      (later || good ? `<div class="nx-two">${good ? `<section class="card"><h3>${esc(t('nx_good'))}</h3><ul class="nx-list good">${good}</ul></section>` : ''}${later ? `<section class="card"><h3>${esc(t('nx_later'))}</h3><ul class="nx-list">${later}</ul></section>` : ''}</div>` : '') +
      `<p class="muted small nx-foot">${esc(t(X.marks ? 'nx_foot' : 'nx_foot_nograde'))}</p>`;
  }
  function pane() {
    setTimeout(async () => {
      const box = document.getElementById('nxBox'); if (!box) return;
      try {
        if (forId !== S.id || !ready) ready = load();
        await ready;
        if (document.getElementById('nxBox') !== box) return;
        const paint = () => { box.innerHTML = html(); };
        paint(); box.onclick = (e) => { if (e.target.closest('[data-ugl]')) UGL.edit(S.id, X.unis, async () => { await load(); paint(); box.querySelector('.ugl-h')?.scrollIntoView({ block: 'center' }); }); };
      } catch (e) { ready = null; box.innerHTML = `<div class="card">${emptyState('alert', niceError(e))}</div>`; }
    });
    // the DTM tab lets a student change the field or the target: always work it out again when this tab is opened
    ready = null;
    return `<div id="nxBox" class="nx"><div class="card skel" style="height:240px"></div></div>`;
  }
  /* ---------- the same steps on the dashboard (dash-next.js): small ring + three lines, each line opens its place ---------- */
  async function card() {
    ready = load(); await ready;
    const { d, r, out } = X, R = 34, L0 = 2 * Math.PI * R, me = 'student.html#';
    const ring = r ? `<span class="nxd-ring" role="img" aria-label="${out.pct}%"><svg viewBox="0 0 80 80"><circle cx="40" cy="40" r="${R}"/>${out.pct ? `<circle class="on" cx="40" cy="40" r="${R}" stroke-dasharray="${L0 * out.pct / 100} ${L0}"/>` : ''}</svg><b>${out.pct}<small>%</small></b></span>`
      : `<span class="nxd-comp">${icon('compass', 34)}</span>`;
    const goal = r ? `<small>${esc(t(d.saved ? 'nx_goal' : 'nx_goal_try'))}</small><b>${esc(d.blockName(d.plan.block1))} + ${esc(d.blockName(d.plan.block2))}</b><span>${esc(t(r.sure >= d.target ? 'nx_done' : 'nx_ring', { a: n1(r.sure), b: d.target }))}</span>`
      : `<b>${esc(t('nx_start', { n: S.full_name.split(' ')[1] || S.full_name }))}</b><span>${esc(t('nx_start_d'))}</span>`;
    const rows = out.tasks.map((k, i) => {
      const w = words(k), b = w.b, out1 = b && b.href && b.href[0] === '/';
      return `<li class="nxd-row k-${k.grade ? 'grade' : k.cert ? 'cert' : k.kind}"><a href="${esc(!b ? me + 'next' : b.go ? me + b.go : b.href)}"${out1 ? ' target="_blank" rel="noopener"' : ''}><span class="nxd-no">${i + 1}</span>
        <span class="nxd-tx"><b>${esc(w.h)}</b>${i ? '' : `<small>${esc(w.why)}</small>`}</span>${w.chip ? `<span class="nx-chip">${esc(w.chip)}</span>` : ''}${icon('arrowRight', 17)}</a></li>`;
    }).join('');
    return `<a class="nxd-goal" href="${me}next">${ring}<span class="nxd-gt">${goal}</span></a>
      <div class="nxd-main"><div class="nxd-h"><h2>${esc(t('nx_week'))}</h2><a href="${me}next">${esc(t('nx_all'))} ${icon('arrowRight', 15)}</a></div><ol>${rows}</ol></div>`;
  }
  return { show, pane, card, reset };
})();
