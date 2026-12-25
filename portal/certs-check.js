/* ===== Certificate tracker · Data check (certs.html, tab "Data check") =====
   One screen with everything that is missing or looks wrong, for the whole school, each with a way to fix it. */

let CC = null;
async function ccLoad() {
  const [st, pl, ce, tr, gr, gm, te, lf] = await Promise.all([
    fetchAll(() => sb.from('students').select('id, full_name, current_class_id').eq('status', 'studying').order('id')),
    fetchAll(() => sb.from('cert_plans').select('student_id, block1, block2').order('student_id')),
    fetchAll(() => sb.from('student_exam_certificates').select('id, student_id, cert_type, subject, level, result, valid_from, valid_to, file_id, file_key, eduerp_id, cert_number').order('id')),
    fetchAll(() => sb.from('cert_tracks').select('student_id, subject, status, exam_date, teacher_slug').order('student_id')),
    sb.from('cert_groups').select('*').order('title'),
    fetchAll(() => sb.from('cert_group_members').select('group_id, student_id').order('group_id')),
    sb.from('teachers').select('slug, full_name, profile_id').order('full_name'),
    ADMIN ? fetchAll(() => sb.from('students').select('id, full_name').in('status', ['graduated', 'transferred']).order('id')) : { data: [] }
  ]);
  const err = st.error || pl.error || ce.error || tr.error || gr.error || gm.error || lf.error;
  if (err) throw err;
  const stu = {}; (st.data || []).forEach(s => { stu[s.id] = { ...s, cls: (CLSBY[s.current_class_id] || {}).name || '', grade: (CLSBY[s.current_class_id] || {}).grade || 0 }; });
  const left = {}; (lf.data || []).forEach(s => { left[s.id] = s; });
  CC = { stu, left, leftNoFile: (ce.data || []).filter(c => left[c.student_id] && !c.file_id && !c.file_key), plans: pl.data || [], certs: (ce.data || []).filter(c => stu[c.student_id]), tracks: (tr.data || []).filter(x => stu[x.student_id]),
    groups: gr.data || [], mem: gm.data || [], teachers: te.data || [] };
  return CC;
}
function ccChecks() {
  const { stu, plans, certs, tracks, groups, mem, teachers } = CC, today = localDay(), soon = localDay(30);
  const hasPlan = new Set(plans.filter(p => p.block1 || p.block2).map(p => p.student_id));
  const S = (id) => stu[id] || {};
  const nmS = (id) => `${S(id).full_name} · ${S(id).cls}`;
  const out = [];
  // 1. 10–11 graders without a field
  const nf = Object.values(stu).filter(s => s.grade >= 10 && !hasPlan.has(s.id)).sort((a, b) => a.cls.localeCompare(b.cls, undefined, { numeric: true }) || a.full_name.localeCompare(b.full_name));
  const byC = {}; nf.forEach(s => { (byC[s.current_class_id] = byC[s.current_class_id] || []).push(s); });
  out.push({ id: 'nofield', sev: 'hi', ic: 'flag', n: nf.length, items: Object.entries(byC).map(([cid, l]) => ({ t: t('cc_cls_n', { c: l[0].cls, n: l.length }), s: l.map(x => x.full_name).join(', '), act: 'cls', v: cid, f: 'nofield' })) });
  // 2. registered exams already past: add the result
  const past = tracks.filter(x => x.status === 'registered' && x.exam_date && x.exam_date < today);
  out.push({ id: 'pastexam', sev: 'hi', ic: 'calendar', items: past.map(x => ({ t: nmS(x.student_id), s: colName(x.subject) + ' · ' + fmtD(x.exam_date), act: 'cls', v: S(x.student_id).current_class_id })) });
  // 3. certificates without a file
  const nofile = certs.filter(c => !c.file_id && !c.file_key);
  out.push({ id: 'nofile', sev: 'mid', ic: 'file', items: nofile.map(c => ({ t: nmS(c.student_id), s: [c.subject, c.level, fmtD(c.valid_from)].filter(Boolean).join(' · '), act: 'cls', v: S(c.student_id).current_class_id })) });
  if (ADMIN) out.push({ id: 'nofileleft', sev: 'mid', ic: 'file', items: CC.leftNoFile.map(c => ({ t: CC.left[c.student_id].full_name, s: [c.subject, c.level, fmtD(c.valid_from)].filter(Boolean).join(' · '), act: 'stu', v: c.student_id })) });
  // 4. possible duplicates
  const seen = {}, dup = [];
  certs.forEach(c => { const k = c.student_id + '|' + (c.subject || '').slice(0, 5).toLowerCase() + '|' + c.valid_from; if (seen[k]) dup.push(c); else seen[k] = c; });
  out.push({ id: 'dup', sev: 'mid', ic: 'paste', items: dup.map(c => ({ t: nmS(c.student_id), s: [c.subject, c.level, fmtD(c.valid_from)].filter(Boolean).join(' · '), act: 'cls', v: S(c.student_id).current_class_id })) });
  // 5. expiring within 30 days; IELTS earlier (90 days), a retake must be booked and paid. No end date written: two years after the test
  const ielts = (c) => /ielts/i.test(c.cert_type || ''), end = (c) => c.valid_to || addYears(c.valid_from, 2), soonI = localDay(90);
  const exI = certs.filter(c => ielts(c) && end(c) >= today && end(c) <= soonI);
  out.push({ id: 'ielts', sev: 'mid', ic: 'clock', items: exI.map(c => ({ t: nmS(c.student_id), s: ['IELTS ' + (c.result || c.level || ''), fmtD(end(c))].join(' · '), act: 'cls', v: S(c.student_id).current_class_id })) });
  const exp = certs.filter(c => !ielts(c) && c.valid_to && c.valid_to >= today && c.valid_to <= soon);
  out.push({ id: 'expiring', sev: 'mid', ic: 'clock', items: exp.map(c => ({ t: nmS(c.student_id), s: [c.subject, c.level].filter(Boolean).join(' · ') + ' · ' + fmtD(c.valid_to), act: 'cls', v: S(c.student_id).current_class_id })) });
  // 6. groups missing a time, a place or a teacher; groups with nobody
  const cnt = {}; mem.forEach(m => { cnt[m.group_id] = (cnt[m.group_id] || 0) + 1; });
  const gi = groups.filter(g => g.active && (!g.days || !g.days.length || !g.start_time || (g.place === 'school' && !g.room) || (g.place === 'outside' && !g.centre) || (!g.teacher_slug && !g.tutor)));
  out.push({ id: 'groupinfo', sev: 'mid', ic: 'calendar', items: gi.map(g => ({ t: g.title, s: [colName(g.subject), !g.days || !g.days.length || !g.start_time ? t('cc_need_time') : '', (g.place === 'school' && !g.room) || (g.place === 'outside' && !g.centre) ? t('cc_need_place') : '', !g.teacher_slug && !g.tutor ? t('cc_need_teacher') : ''].filter(Boolean).join(' · '), act: 'grp', v: g.id })) });
  const ge = groups.filter(g => g.active && !cnt[g.id]);
  out.push({ id: 'groupempty', sev: 'lo', ic: 'users', items: ge.map(g => ({ t: g.title, s: colName(g.subject), act: 'grp', v: g.id })) });
  // 7. teachers without a portal account (no "My students", no reminders)
  const tl = teachers.filter(x => !x.profile_id);
  out.push({ id: 'teachers', sev: 'lo', ic: 'user', items: tl.map(x => ({ t: x.full_name, s: '', act: ADMIN ? 'admin' : '', v: x.slug })) });
  return out;
}
const SEV_ORDER = { hi: 0, mid: 1, lo: 2 };
async function checkView(quiet) {
  if (!quiet) $('viewC').innerHTML = '<div class="skel" style="height:220px"></div>';
  try { await ccLoad(); } catch (e) { $('viewC').innerHTML = emptyState('shield', niceError(e)); return; }
  const list = ccChecks().sort((a, b) => (!a.items.length - !b.items.length) || SEV_ORDER[a.sev] - SEV_ORDER[b.sev]);
  const num = (c) => c.n ?? c.items.length;
  const open = list.filter(c => c.items.length), total = open.filter(c => c.sev !== 'lo').reduce((a, c) => a + num(c), 0);
  $('ccN').hidden = !total; $('ccN').textContent = total;
  if (quiet) return;
  $('viewC').innerHTML = `<div class="cc-head card"><div class="cc-score ${open.length ? '' : 'ok'}"><b>${open.length ? total : '✓'}</b><span>${esc(open.length ? t('cc_head_n', { n: total }) : t('cc_head_ok'))}</span></div>
      <p class="muted">${esc(t('cc_lead'))}</p><button type="button" class="btn ghost sm" id="ccRe">${icon('check', 15)} ${esc(t('cc_recheck'))}</button></div>
    <div class="cc-list">${list.map(c => `<details class="card cc sev-${c.sev}${c.items.length ? '' : ' ok'}"${c.items.length && c.sev === 'hi' ? ' open' : ''}>
      <summary><span class="cc-ic">${icon(c.items.length ? c.ic : 'check', 18)}</span><span class="cc-t"><b>${esc(t('cc_' + c.id))}</b><small>${esc(t('cc_' + c.id + '_d'))}</small></span><em>${num(c) || '✓'}</em></summary>
      ${c.items.length ? `<ul>${c.items.slice(0, 80).map(it => `<li><span><b>${esc(it.t)}</b>${it.s ? `<small>${esc(it.s)}</small>` : ''}</span>${it.act ? `<button type="button" class="btn ghost sm" data-act="${it.act}" data-v="${esc(String(it.v))}"${it.f ? ` data-f="${it.f}"` : ''}>${esc(t('cc_fix'))} →</button>` : ''}</li>`).join('')}</ul>${c.items.length > 80 ? `<p class="muted small">${esc(t('ct_more', { n: c.items.length - 80 }))}</p>` : ''}` : ''}
    </details>`).join('')}</div>`;
  $('ccRe').onclick = () => checkView();
  $('viewC').querySelectorAll('[data-act]').forEach(b => {
    b.onclick = () => {
      const v = b.dataset.v, a = b.dataset.act;
      if (a === 'cls') { showTab('s'); FL.flags.clear(); if (b.dataset.f) FL.flags.add(b.dataset.f); openClass(+v); }
      else if (a === 'grp') { showTab('g'); setTimeout(() => { const g = GRP.find(x => x.id === +v); if (g && canEditGroup(g)) groupEditor(g); else document.querySelector(`[data-g="${v}"]`)?.scrollIntoView({ behavior: 'smooth', block: 'center' }); }, 600); }
      else if (a === 'stu') location.href = 'student.html?id=' + encodeURIComponent(v);
      else if (a === 'admin') location.href = 'teacher.html?s=' + encodeURIComponent(v);
    };
  });
}
// the number on the tab, shortly after the page opens
setTimeout(() => { if (typeof CLSBY !== 'undefined' && Object.keys(CLSBY).length) checkView(true).catch(() => {}); }, 2500);
