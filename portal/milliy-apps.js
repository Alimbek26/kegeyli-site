// Milliy dástúr, part 2 (tab #apps, sql/193): university applications of the programme students. Loaded BEFORE milliy.js, uses its helpers ($, t, dlg, inp, pick, area, val …).
// Words shared with the school's own tracker come from uni-i18n.js (un_*), its own words are mq_u_* in milliy-i18n.js. MAPP.rows = null while sql/193 is not run (no tab then).
const MAPP = (() => {
  const STAGES = ['considering', 'preparing', 'submitted', 'interview', 'offer', 'conditional', 'waitlist', 'rejected', 'withdrawn', 'enrolled'];
  const PLAN = ['considering', 'preparing'], SENT = ['submitted', 'interview', 'waitlist'], GOOD = ['offer', 'conditional', 'enrolled'];
  const group = (a) => (PLAN.includes(a.stage) ? 'plan' : SENT.includes(a.stage) ? 'sent' : 'result');
  let UNI = {}, F = 'plan';
  const M = { rows: null };
  M.unis = () => UNI;
  const uni = (id) => UNI[id] || { name: '—', country: '' };
  const label = (u) => `${u.name} — ${u.country}`;
  const find = (v) => { v = String(v || '').trim(); return !v ? null : Object.values(UNI).find(u => label(u) === v) || Object.values(UNI).find(u => MDC.key(u.name) === MDC.key(v)) || null; };
  // the same document lists as checkTpl() of universities.js: change both
  const docs = (u) => (Array.isArray(u?.docs) && u.docs.length ? u.docs : (/^[ou].?zbeki?st/i.test(u?.country || '') ? ['uzreg', 'passport', 'attestat', 'uzcert', 'uzpermit'] : ['form', 'transcript', 'passport', 'tests', 'essay', 'letters', 'fee']).map(k => ({ k }))).map(x => (x.k ? { k: x.k, done: false } : { t: x.t, done: false }));
  M.load = async () => {
    const a = await fetchAll(() => sb.from('md_apps').select('*').order('id'));
    if (a.error) { if (/PGRST205|42P01|does not exist|not found/.test((a.error.code || '') + a.error.message)) { M.rows = null; return; } throw a.error; }
    const u = await fetchAll(() => sb.from('universities').select('id, name, country, website, deadline, apply_url, docs, tests, fee, ielts_min, sat_min, info_checked_on').order('id')); if (u.error) throw u.error;
    M.rows = a.data; UNI = Object.fromEntries(u.data.map(x => [x.id, x]));
  };
  const alive = (a) => stu(a.student_id)?.status === 'active';
  M.of = (sid) => (M.rows || []).filter(a => a.student_id === sid).sort((a, b) => (a.deadline || '9').localeCompare(b.deadline || '9') || a.id - b.id);
  // still being prepared and the deadline is near or has passed: days = how far to look
  M.near = (days) => (M.rows || []).filter(a => alive(a) && group(a) === 'plan' && a.deadline && a.deadline <= MDC.addDays(today(), days)).sort((a, b) => a.deadline.localeCompare(b.deadline));
  const when = (a) => (a.deadline ? `${fmtDate(a.deadline)}${group(a) === 'plan' ? ' · ' + (daysLeft(a.deadline) < 0 ? t('un_i_past') : daysText(daysLeft(a.deadline))) : ''}` : t('mq_u_nodl'));
  const row = (a, who) => {
    const u = uni(a.university_id), ck = a.checklist || [], n = ck.filter(x => x.done).length, soon = group(a) === 'plan' && a.deadline && daysLeft(a.deadline) <= 14;
    return `<button type="button" class="mq-ap" data-app="${a.id}"><span class="mq-ap-t"><b>${esc(u.name)}</b><small>${[u.country, a.program, who && stu(a.student_id)?.full_name].filter(Boolean).map(esc).join(' · ')}</small></span>
      <span class="mq-ap-d${soon ? ' mq-bad' : ''}">${icon('calendar', 14)} ${esc(when(a))}</span>
      <span class="mq-ap-c">${ck.length && group(a) === 'plan' ? `<i title="${esc(t('un_checklist'))}">${icon('check', 13)} ${n}/${ck.length}</i>` : ''}${a.category ? `<i class="cat ${a.category}">${esc(t('un_cat_' + a.category))}</i>` : ''}${a.fee_waiver && group(a) === 'plan' ? `<i>${esc(t('un_waiver'))}: ${esc(t('un_wv_' + a.fee_waiver))}</i>` : ''}${a.scholarship_pct != null ? `<i class="mq-ok">${esc(t('mq_u_pct', { n: a.scholarship_pct }))}</i>` : ''}</span>
      <span class="mq-st ${GOOD.includes(a.stage) ? 'came' : a.stage === 'rejected' ? 'absent' : group(a) === 'sent' ? 'late' : ''}">${esc(t('un_st_' + a.stage))}</span></button>`;
  };
  M.wire = () => on('[data-app]', (b) => openApp(M.rows.find(a => a.id === +b.dataset.app)));
  M.card = (s) => {   // on the student's page
    if (!M.rows) return '';
    const l = M.of(s.id), plan = l.filter(a => !['rejected', 'withdrawn'].includes(a.stage));
    return `<div class="card"><div class="card-h"><h2>${icon('globe', 18)} ${esc(t('mq_tab_apps'))}</h2><button type="button" class="btn ghost sm" data-newapp="${s.id}">${icon('plus', 14)} ${esc(t('un_add'))}</button></div>${l.length ? l.map(a => row(a)).join('') : `<p class="muted">${esc(t('mq_u_none1'))}</p>`}${plan.length >= 3 && !plan.some(a => a.category === 'safety') ? `<p class="mq-hint">${icon('flag', 14)} ${esc(t('un_no_safety'))}</p>` : ''}</div>`;
  };
  M.home = () => {   // on the dashboard
    if (!M.rows) return '';
    const l = M.near(60).slice(0, 5);
    return `<div class="card"><div class="card-h"><h2>${icon('globe', 18)} ${esc(t('mq_u_next'))}</h2><a class="btn ghost sm" href="#apps">${esc(t('mq_all'))}</a></div>${l.length ? l.map(a => row(a, true)).join('') : `<p class="muted">${esc(t(M.rows.length ? 'mq_u_next_no' : 'mq_u_none'))}</p>`}</div>`;
  };
  M.view = () => {
    act(`<button class="btn" id="aApp">${icon('plus', 17)} ${esc(t('un_add'))}</button>`); $('aApp').onclick = () => openApp();
    const all = M.rows.filter(alive), free = active().filter(s => !M.of(s.id).length), l = all.filter(a => group(a) === F).sort((a, b) => (a.deadline || '9').localeCompare(b.deadline || '9') || uni(a.university_id).name.localeCompare(uni(b.university_id).name));
    const good = all.filter(a => GOOD.includes(a.stage)), box = (v, k) => `<div><b>${v}</b><span>${esc(t(k))}</span></div>`;
    $('view').innerHTML = `<div class="card mq-sum">${box(active().length - free.length + '/' + active().length, 'mq_u_s1')}${box(all.length, 'mq_u_s2')}${box(all.filter(a => group(a) !== 'plan').length, 'mq_u_s3')}${box(good.length, 'mq_u_s4')}${box(good.filter(a => a.scholarship_pct >= 50).length, 'mq_u_s5')}</div>
      ${free.length ? `<div class="card"><div class="card-h"><h2>${icon('users', 18)} ${esc(t('mq_u_free'))} <span class="muted">${free.length}</span></h2></div>${free.map(s => `<button type="button" class="mq-chip" data-newapp="${s.id}">${icon('plus', 13)} ${esc(s.full_name)}</button>`).join('')}</div>` : ''}
      <div class="mq-seg">${['plan', 'sent', 'result'].map(k => `<button type="button" class="${F === k ? 'on' : ''}" aria-pressed="${F === k}" data-g="${k}">${esc(t('un_g_' + k))} ${all.filter(a => group(a) === k).length}</button>`).join('')}</div>
      ${l.length ? `<div class="card">${l.map(a => row(a, true)).join('')}</div>` : `<div class="card">${emptyState('globe', t('mq_u_none'))}</div>`}`;
    on('[data-g]', (b) => { F = b.dataset.g; M.view(); }); M.wire(); M.wireNew();
  };
  M.wireNew = () => on('[data-newapp]', (b) => openApp(null, +b.dataset.newapp));
  const ckRow = (x, i) => `<label class="un-ck-row" data-k="${esc(x.k || '')}" data-t="${esc(x.t || '')}"><input type="checkbox" name="ck${i}"${x.done ? ' checked' : ''}><span>${esc(x.k ? t('un_ck_' + x.k) : x.t)}</span><button type="button" class="iconbtn sm" data-rm aria-label="${esc(t('delete'))}">${icon('x', 14)}</button></label>`;
  // what the school's list knows about the university, next to the student's own scores
  function info(u, sid) {
    if (!u) return '';
    const sc = (k) => num(MDC.latest(SCORES.filter(c => c.student_id === sid), k)?.score), need = [['IELTS', num(u.ielts_min), sc('ielts')], ['SAT', num(u.sat_min), sc('sat')]].filter(x => x[1]);
    const L2 = [u.deadline && `${t('un_deadline')}: ${fmtDate(u.deadline)}${daysLeft(u.deadline) < 0 ? ' (' + t('un_i_past') + ')' : ''}`, u.tests, u.fee && `${t('un_ck_fee')}: ${u.fee}`].filter(Boolean);
    return `${need.map(([n, min, has]) => `<p>${n} ≥ ${min} · <span class="${has == null ? '' : has >= min ? 'mq-ok' : 'mq-bad'}">${esc(has == null ? t('mq_u_nosc') : t('mq_u_has', { n: has }))}</span></p>`).join('')}${L2.map(x => `<p>${esc(x)}</p>`).join('')}<p class="muted">${esc(u.info_checked_on ? t('un_i_checked', { d: fmtDate(u.info_checked_on) }) : t('un_i_never'))}${u.website ? ` · <a href="${esc(u.website)}" target="_blank" rel="noopener">${esc(t('un_website'))}</a>` : ''}</p>`;
  }
  function openApp(a, sid) {
    const x = a || { stage: 'considering', round: 'regular', student_id: sid, checklist: [] }, people = STU.filter(s => s.status === 'active' || s.id === x.student_id); let ckN = 100;
    const d = dlg('globe', a ? uni(a.university_id).name : t('un_add'), `<div class="un-f">${a ? `<p class="muted un-wide">${esc(stu(a.student_id)?.full_name || '')}</p>` : `<label class="un-wide">${esc(t('un_student'))} *<select name="student_id" required><option value="">—</option>${people.map(s => `<option value="${s.id}"${s.id === sid ? ' selected' : ''}>${esc(s.full_name)}</option>`).join('')}</select></label>`}
      <label class="un-wide">${esc(t('un_university'))} *<input name="uni" required list="mqUnis" autocomplete="off" placeholder="${esc(t('un_uni_search'))}" value="${esc(a ? label(uni(a.university_id)) : '')}"><datalist id="mqUnis">${Object.values(UNI).sort((p, q) => p.name.localeCompare(q.name)).map(u => `<option value="${esc(label(u))}">`).join('')}</datalist></label>
      <div class="un-wide mq-newu" hidden><p class="muted">${esc(t('mq_u_new'))}</p><div class="un-f">${inp('country', 'un_country', '', 'maxlength="80"')}${inp('website', 'un_website', '', 'maxlength="300" placeholder="https://" inputmode="url"')}</div></div>
      <div class="un-wide un-info" data-info hidden></div>
      ${inp('program', 'un_program', x.program, 'maxlength="200"')}${inp('intake_year', 'un_intake', x.intake_year, 'type="number" min="2025" max="2100"')}
      ${pick('stage', 'un_stage', STAGES, x.stage, v => t('un_st_' + v))}${pick('category', 'un_cat', ['', 'reach', 'match', 'safety'], x.category, v => t('un_cat_' + v))}
      ${inp('deadline', 'un_deadline', x.deadline, 'type="date"')}${pick('round', 'un_round', ['early', 'regular', 'rolling', 'scholarship', 'other'], x.round, v => t('un_rd_' + v))}
      ${pick('fee_waiver', 'un_waiver', ['', 'requested', 'yes', 'no'], x.fee_waiver, v => t('un_wv_' + v))}${inp('portal_url', 'un_portal', x.portal_url, 'maxlength="500" placeholder="https://" inputmode="url"')}
      <fieldset class="un-wide un-ck"><legend>${esc(t('un_checklist'))}</legend><div data-ck>${(x.checklist || []).map(ckRow).join('')}</div><div class="un-ck-add"><input data-cknew maxlength="80" placeholder="${esc(t('un_ck_add'))}" aria-label="${esc(t('un_ck_add'))}"><button type="button" class="btn ghost sm" data-ckadd aria-label="${esc(t('un_ck_add'))}">${icon('plus', 14)}</button></div></fieldset>
      ${inp('submitted_on', 'un_submitted_on', x.submitted_on, 'type="date"')}${inp('decision_on', 'un_decision_on', x.decision_on, 'type="date"')}${inp('scholarship_pct', 'mq_u_pctl', x.scholarship_pct, 'type="number" min="0" max="100"')}${inp('scholarship_note', 'un_sch_note', x.scholarship_note, 'maxlength="300"')}${area('notes', 'un_notes', x.notes, 2000)}</div>`,
    async (f) => {
      const who = a ? a.student_id : +f.student_id.value; let u = find(f.uni.value);
      const url = (v) => (v && !/^https?:\/\//i.test(v) ? 'https://' + v : v), pct = num(val(f, 'scholarship_pct')), yr = num(val(f, 'intake_year'));
      if (pct != null && !(pct >= 0 && pct <= 100 && Number.isInteger(pct))) throw t('mq_u_pctl') + ': 0–100';
      if (yr != null && !(yr >= 2025 && yr <= 2100)) throw t('un_intake') + ': 2025+';
      if (!u) {
        const country = val(f, 'country'); if (!country) { d.querySelector('.mq-newu').hidden = false; throw t('mq_u_new'); }
        const r = await sb.from('universities').insert({ name: f.uni.value.trim(), country, website: url(val(f, 'website')) }).select().single(); if (r.error) throw r.error; u = r.data; UNI[u.id] = u;
      }
      const v = { university_id: u.id, stage: f.stage.value, round: f.round.value, category: f.category.value || null, fee_waiver: f.fee_waiver.value || null, intake_year: yr, scholarship_pct: pct, portal_url: url(val(f, 'portal_url')),
        checklist: [...d.querySelectorAll('.un-ck-row')].map(r => ({ ...(r.dataset.k ? { k: r.dataset.k } : { t: r.dataset.t }), done: r.querySelector('input').checked })) };
      ['program', 'deadline', 'submitted_on', 'decision_on', 'scholarship_note', 'notes'].forEach(k => { v[k] = val(f, k); });
      if (v.stage === 'submitted' && !v.submitted_on) v.submitted_on = today();
      const r = a ? await sb.from('md_apps').update(v).eq('id', a.id) : await sb.from('md_apps').insert({ ...v, student_id: who });
      if (r.error && /md_apps_once/.test(r.error.message)) throw t('mq_u_dup'); return r;
    }, a && { q: t('un_del_q'), run: () => sb.from('md_apps').delete().eq('id', a.id) });
    const f = d.querySelector('form').elements, box = d.querySelector('[data-ck]'), auto = { deadline: '', portal_url: '', ck: '' };
    const sig = () => JSON.stringify([...box.querySelectorAll('.un-ck-row')].map(r => [r.dataset.k, r.dataset.t, r.querySelector('input').checked]));
    auto.ck = sig();
    const fill = () => {
      const u = find(f.uni.value), who = a ? a.student_id : +f.student_id.value, i = d.querySelector('[data-info]'); i.innerHTML = info(u, who); i.hidden = !u; d.querySelector('.mq-newu').hidden = !!u || f.uni.value.trim().length < 3;
      if (a) return;   // a new application takes the deadline, link and documents, never over what the person has changed
      [['deadline', u?.deadline && daysLeft(u.deadline) >= 0 ? u.deadline : ''], ['portal_url', u?.apply_url || '']].forEach(([k, v]) => { if (f[k].value === auto[k]) { f[k].value = v; auto[k] = v; } });
      if (sig() === auto.ck) { box.innerHTML = u ? docs(u).map(ckRow).join('') : ''; auto.ck = sig(); }
    };
    f.uni.addEventListener('change', fill); f.uni.addEventListener('input', () => { if (find(f.uni.value)) fill(); }); f.student_id?.addEventListener('change', fill); if (a) fill();
    box.onclick = (e) => { const b = e.target.closest('[data-rm]'); if (b) { e.preventDefault(); b.closest('.un-ck-row').remove(); } };
    const nw = d.querySelector('[data-cknew]'), add = () => { const v = nw.value.trim(); if (!v) return; box.insertAdjacentHTML('beforeend', ckRow({ t: v, done: false }, ckN++)); nw.value = ''; };
    d.querySelector('[data-ckadd]').onclick = add; nw.onkeydown = (e) => { if (e.key === 'Enter') { e.preventDefault(); add(); } };
  }
  return M;
})();
