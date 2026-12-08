// Lesson observations, part 2 (sql/54): observation plan + coverage, timetable picker, subject groups, calibration.
// Uses the globals of observe.js (OBS, TEACHERS, PLAN, F, ...). Labels ob_* in observe-i18n.js, styles ob- in observe.css.
const OP = (() => {
  // lesson times (same as BELLS in _src/build.py: change both)
  const BELLS = [['9:00', '9:45'], ['9:50', '10:35'], ['10:40', '11:25'], ['11:35', '12:20'], ['12:25', '13:10'], ['13:40', '14:25'], ['14:30', '15:15'], ['15:20', '16:05']];
  const DAYS = ['sun', 'mon', 'tue', 'wed', 'thu', 'fri', 'sat'];
  const GROUPS = [['math', /matem|algeb|geomet|math/], ['sci', /fiz|phys|xim|kim|chem|bio|geog|astr|tabiat|ekolog|science/],
    ['lang', /til|tili|adab|lang|ingl|engl|rus|ozbek|uzbek|qaraqal|karakal|literat|nemis|german|franc|ana til/],
    ['hum', /tar[iy]+x|tarix|hist|huq|law|ekonom|econ|tarbiya|social|jamiyat|kelajak|dinsh|psix/],
    ['tech', /inform|comput|texnol|techn|chiz|robot|\bit\b|stem/], ['arts', /dene|jismon|sport|muz|music|\bart\b|surat|sanat|chaqir|harb/]];
  const S = { win: Number(localStorage.getItem('ob-win') || 60), month: localDay().slice(0, 7), tt: null, ttDay: null, ttNo: null, cur: [] };

  /* ---------- subject groups ---------- */
  function groupOf(subject) { const s = norm(subject); if (!s) return 'other'; const g = GROUPS.find(([, re]) => re.test(s)); return g ? g[0] : 'other'; }
  function groupSel(id) {
    return `<select id="${id}" class="ob-sel" aria-label="${esc(t('ob_g_all'))}"><option value="">${esc(t('ob_g_all'))}</option>${GROUPS.map(([k]) => k).concat('other')
      .map(k => `<option value="${k}" ${FL.g === k ? 'selected' : ''}>${esc(t('ob_g_' + k))}</option>`).join('')}</select>`;
  }
  function subjectCard(O) {
    const by = {};
    O.forEach(o => { const g = groupOf(o.subject || tch(o.teacher_slug)?.subject); (by[g] = by[g] || []).push(o); });
    const keys = Object.keys(by);
    if (keys.length < 2) return '';
    const rows = keys.map(g => { const L2 = by[g], dom = RUBRIC.map(([d, ids]) => ({ d, v: mean(L2.map(o => domAvg(o, ids)).filter(isNum)) })).filter(x => isNum(x.v)).sort((a, b) => a.v - b.v);
      return { g, n: L2.length, tn: new Set(L2.map(o => o.teacher_slug)).size, v: mean(L2.map(avg).filter(isNum)), weak: dom[0]?.d }; }).sort((a, b) => (b.v ?? 0) - (a.v ?? 0));
    return `<div class="card ob-card"><h3 class="ob-h3">${esc(t('ob_g_t'))}</h3><p class="small muted">${esc(t('ob_g_p'))}</p>
      <div class="ob-grp">${rows.map(r => `<div class="ob-grp-r"><span class="ob-grp-n"><b>${esc(t('ob_g_' + r.g))}</b><small class="muted">${esc(t('ob_n', { n: r.n }))} · ${esc(t('ob_g_teachers', { n: r.tn }))}${r.weak ? ' · ' + esc(t('ob_g_weak', { x: t('ob_d_' + r.weak) })) : ''}</small></span>
        ${bar('', r.v)}</div>`).join('')}</div></div>`;
  }

  /* ---------- calibration: two observers, same lesson ---------- */
  function calibrationCard(O) {
    const pairs = O.filter(o => o.pair_of).map(o => [OBS.find(x => x.id === o.pair_of), o]).filter(([a]) => a);
    if (!pairs.length) return '';
    const ags = pairs.map(([a, b]) => ({ a, b, ag: agreement(a.scores, b.scores) })).filter(x => x.ag);
    const ex = mean(ags.map(x => x.ag.exact)), nr = mean(ags.map(x => x.ag.near));
    const diff = IDS.map(id => ({ id, d: mean(pairs.filter(([a, b]) => a.scores?.[id] > 0 && b.scores?.[id] > 0).map(([a, b]) => Math.abs(a.scores[id] - b.scores[id]))) })).filter(x => isNum(x.d)).sort((a, b) => b.d - a.d).slice(0, 3);
    return `<div class="card ob-card"><h3 class="ob-h3">${icon('users', 16)} ${esc(t('ob_cal_t'))}</h3><p class="small muted">${esc(t('ob_cal_p'))}</p>
      <div class="ob-stats ob-stats-s"><div><b>${pairs.length}</b><span>${esc(t('ob_cal_n'))}</span></div><div><b>${isNum(ex) ? Math.round(ex) + '%' : '—'}</b><span>${esc(t('ob_agree_exact'))}</span></div><div><b>${isNum(nr) ? Math.round(nr) + '%' : '—'}</b><span>${esc(t('ob_agree_near'))}</span></div></div>
      ${diff.length ? `<p class="small"><b>${esc(t('ob_cal_diff'))}:</b> ${diff.map(x => `${x.id} ${esc(t('ob_i_' + x.id))} (±${x.d.toFixed(1)})`).join(' · ')}</p>` : ''}
      <ul class="ob-list">${ags.slice(0, 6).map(({ a, b, ag }) => `<li><a href="#o${b.id}"><b>${esc(tName(a.teacher_slug))}</b><small class="muted">${esc(fmtD(a.observed_on))} · ${esc(nameOf(a.observer_id))} + ${esc(nameOf(b.observer_id))}</small></a><span class="ob-chip ${ag.near >= 80 ? 'ob-c4' : ag.near >= 60 ? 'ob-c2' : 'ob-c1'}">${ag.near}%</span></li>`).join('')}</ul></div>`;
  }

  /* ---------- timetable picker (timetable.json from the website) ---------- */
  function nowLesson() {
    const d = new Date(), m = d.getHours() * 60 + d.getMinutes();
    const mins = (s) => { const [h, mm] = s.split(':').map(Number); return h * 60 + mm; };
    for (let i = 0; i < BELLS.length; i++) if (m <= mins(BELLS[i][1])) return i + 1;
    return 1;
  }
  async function loadTT() {
    if (S.tt) return S.tt;
    try { const r = await fetch('/timetable.json', { cache: 'no-store' }); S.tt = (await r.json()).classes || {}; }
    catch { S.tt = {}; }
    return S.tt;
  }
  // "Pirimbetov A" → the teacher whose name has the word "Pirimbetov" and another word starting with "a"
  const canon = (w) => norm(w).replace(/[yj]/g, 'i').replace(/[qk]/g, 'k').replace(/[xh]/g, 'h').replace(/w/g, 'u').replace(/(.)\1/g, '$1');
  function matchTeacher(ttName) {
    const tk = norm(ttName).split(/[\s.]+/).filter(Boolean); if (!tk.length) return null;
    const sur = canon(tk[0]), ini = tk[1]?.[0];
    const hits = TEACHERS.filter(x => { const w = norm(x.full_name).split(/\s+/); const i = w.findIndex(z => canon(z) === sur || canon(z).startsWith(sur) || sur.startsWith(canon(z)) && canon(z).length > 4);
      return i >= 0 && (!ini || w.some((z, j) => j !== i && z[0] === ini)); });
    return hits.length === 1 ? hits[0].slug : (hits[0]?.slug || null);
  }
  function timetableHtml() {
    if (!S.tt) { loadTT().then(() => { const b = $('ttBox'); if (b) b.innerHTML = timetableHtml(); }); return `<div class="ob-tt"><p class="small muted">${esc(t('ob_tt_loading'))}</p></div>`; }
    if (!Object.keys(S.tt).length) return '';
    if (S.ttDay == null) { const d = new Date().getDay(); S.ttDay = d === 0 ? 1 : d; }
    if (S.ttNo == null) S.ttNo = nowLesson();
    const day = DAYS[S.ttDay];
    S.cur = [];
    Object.entries(S.tt).forEach(([cls, week]) => (week[day]?.[String(S.ttNo)] || []).forEach(([subj, who]) => S.cur.push({ cls, subj, who, slug: matchTeacher(who) })));
    S.cur.sort((a, b) => a.cls.localeCompare(b.cls, undefined, { numeric: true }));
    return `<div class="ob-tt"><div class="ob-tt-h"><b>${icon('calendar', 16)} ${esc(t('ob_tt_t'))}</b>
        <select id="ttDay" class="ob-sel" aria-label="${esc(t('ob_f_date'))}">${[1, 2, 3, 4, 5, 6].map(i => `<option value="${i}" ${S.ttDay === i ? 'selected' : ''}>${esc(WEEKDAYS[LANG][i])}</option>`).join('')}</select>
        <select id="ttNo" class="ob-sel" aria-label="${esc(t('ob_f_lesson'))}">${BELLS.map((b, i) => `<option value="${i + 1}" ${S.ttNo === i + 1 ? 'selected' : ''}>${esc(t('ob_lesson_n', { n: i + 1 }))} · ${b.join('–')}</option>`).join('')}</select></div>
      ${S.cur.length ? `<div class="ob-tt-list">${S.cur.map((x, i) => `<button type="button" class="ob-tt-c${x.slug ? '' : ' nm'}${F && F.class_name === x.cls && F.lesson_no === S.ttNo ? ' on' : ''}" data-tt="${i}"><b>${esc(x.cls)}</b><span>${esc(x.subj)}</span><small>${esc(x.slug ? tName(x.slug) : x.who)}</small></button>`).join('')}</div>`
        : `<p class="small muted">${esc(t('ob_tt_none'))}</p>`}</div>`;
  }
  function timetableChange() { S.ttDay = Number($('ttDay').value); S.ttNo = Number($('ttNo').value); $('ttBox').innerHTML = timetableHtml(); }
  function applyTimetable(i) {
    const x = S.cur[Number(i)]; if (!x || !F) return;
    if (x.slug) F.teacher_slug = x.slug; else toast(t('ob_tt_nomatch', { x: x.who }), 'err');
    F.subject = x.subj; F.class_name = x.cls; F.lesson_no = S.ttNo;
    if (S.ttDay === new Date().getDay()) F.observed_on = localDay();
    saveDraft(); viewForm();
  }

  /* ---------- plan ---------- */
  const wd = (d) => WEEKDAYS[LANG][new Date(d + 'T00:00:00').getDay()];
  const monthDays = (ym) => { const [y, m] = ym.split('-').map(Number); const n = new Date(y, m, 0).getDate(); return Array.from({ length: n }, (_, i) => `${ym}-${String(i + 1).padStart(2, '0')}`); };
  const shiftMonth = (ym, k) => { const [y, m] = ym.split('-').map(Number); const d = new Date(y, m - 1 + k, 1); return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0'); };
  const monthName = (ym) => { const [y, m] = ym.split('-').map(Number); if (LANG === 'kaa') return `${y}-jıl ${MONTHS.kaa[m - 1]}`;
    return new Date(y, m - 1, 1).toLocaleDateString(LANG === 'uz' ? 'uz-Latn' : LANG === 'ru' ? 'ru-RU' : 'en-GB', { month: 'long', year: 'numeric' }); };
  const lastSeen = (slug) => { const L2 = byTeacher(slug).filter(o => !o._queued); return L2.length ? L2[L2.length - 1].observed_on : null; };
  const canChange = (p) => ADMIN || p.observer_id === ME.user.id;
  function viewPlan() {
    const teachers = TEACHERS.filter(x => x.kind !== 'leader');
    const cov = teachers.map(x => ({ x, last: lastSeen(x.slug) })).map(r => ({ ...r, days: r.last ? daysAgo(r.last) : null }));
    const ok = cov.filter(r => r.days != null && r.days <= S.win).length;
    const late = cov.filter(r => r.days == null || r.days > S.win).sort((a, b) => (b.days ?? 1e9) - (a.days ?? 1e9));
    const planned = new Set(PLAN.filter(p => !p.done_obs && p.planned_on >= localDay()).map(p => p.teacher_slug));
    const today = localDay();
    const items = PLAN.filter(p => p.planned_on.slice(0, 7) === S.month);
    const days = [...new Set(items.map(p => p.planned_on))].sort();
    const fol = OBS.filter(o => !o._queued && o.follow_up && o.follow_up >= localDay(-30) && o.follow_up <= localDay(45)
      && !byTeacher(o.teacher_slug).some(x => !x._queued && x.observed_on > o.observed_on && x.id !== o.id)).sort((a, b) => (a.follow_up < b.follow_up ? -1 : 1));
    $('view').innerHTML = `<div class="ob-two">
      <div class="card ob-card"><div class="ob-card-h"><h3 class="ob-h3">${icon('users', 16)} ${esc(t('ob_cov_t'))}</h3>
          <select id="pWin" class="ob-sel" aria-label="${esc(t('ob_cov_t'))}">${[30, 60, 90].map(n => `<option value="${n}" ${S.win === n ? 'selected' : ''}>${esc(t('ob_cov_win', { n }))}</option>`).join('')}</select></div>
        <div class="ob-cov"><b>${ok}</b><span>/ ${teachers.length}</span><small class="muted">${esc(t('ob_cov_ok', { n: S.win }))}</small></div>
        <div class="ob-bar-t ob-bar-big"><i style="width:${teachers.length ? (ok / teachers.length) * 100 : 0}%"></i></div>
        <h4 class="ob-h4">${esc(t('ob_cov_late', { n: late.length }))}</h4>
        <div class="ob-late">${late.slice(0, 40).map(r => `<div class="ob-late-r"><span><b>${esc(nameCase(r.x.full_name))}</b><small class="muted">${esc(r.x.subject || '')}</small></span>
          <span class="ob-late-d ${r.days == null ? 'never' : ''}">${esc(r.days == null ? t('ob_never') : t('ob_days_ago', { n: r.days }))}</span>
          <span class="ob-acts">${planned.has(r.x.slug) ? `<span class="ob-chip ob-c0">${icon('calendar', 12)} ${esc(t('ob_planned'))}</span>` : `<button type="button" class="btn sm ghost" data-plan="${esc(r.x.slug)}">${esc(t('ob_plan_add'))}</button>`}<button type="button" class="btn sm ghost" data-now="${esc(r.x.slug)}" aria-label="${esc(t('ob_observe_this'))}">${icon('eye', 15)}</button></span></div>`).join('') || `<p class="muted">${esc(t('ob_cov_all'))}</p>`}</div>
        ${late.length ? `<button type="button" class="btn sm mt-s" id="pAuto">${icon('calendar', 15)} ${esc(t('ob_auto'))}</button>` : ''}</div>
      <div class="card ob-card"><div class="ob-card-h"><h3 class="ob-h3">${icon('calendar', 16)} ${esc(t('ob_plan_t'))}</h3>
          <span class="ob-month"><button type="button" class="btn sm ghost" id="pPrev" aria-label="‹">‹</button><b>${esc(monthName(S.month))}</b><button type="button" class="btn sm ghost" id="pNext" aria-label="›">›</button></span></div>
        <button type="button" class="btn sm" id="pAdd">${icon('plus', 15)} ${esc(t('ob_plan_add'))}</button>
        ${days.length ? days.map(d => `<div class="ob-pday${d === today ? ' today' : ''}"><h4>${esc(wd(d))}, ${esc(fmtD(d))}</h4>${items.filter(p => p.planned_on === d).sort((a, b) => (a.lesson_no || 9) - (b.lesson_no || 9)).map(p => {
          const missed = !p.done_obs && d < today;
          return `<div class="ob-pit${p.done_obs ? ' done' : missed ? ' missed' : ''}"><span class="ob-pit-t">${p.lesson_no ? `<b>${p.lesson_no}</b><small>${esc(BELLS[p.lesson_no - 1][0])}</small>` : '<b>—</b>'}</span>
            <span class="ob-pit-m"><b>${esc(tName(p.teacher_slug))}</b><small class="muted">${esc([p.class_name, tch(p.teacher_slug)?.subject, nameOf(p.observer_id)].filter(Boolean).join(' · '))}</small>${p.note ? `<small>${esc(p.note)}</small>` : ''}</span>
            <span class="ob-acts">${p.done_obs ? `<a class="ob-chip ob-c4" href="#o${p.done_obs}">${icon('check', 12)} ${esc(t('ob_plan_done'))}</a>` : `${missed ? `<span class="ob-chip ob-c1">${esc(t('ob_plan_missed'))}</span>` : ''}${p.observer_id === ME.user.id ? `<button type="button" class="btn sm" data-start="${p.id}">${esc(t('ob_plan_start'))}</button>` : ''}`}
              ${canChange(p) && !p.done_obs ? `<button type="button" class="btn sm ghost" data-pdel="${p.id}" aria-label="${esc(t('delete'))}">${icon('trash', 14)}</button>` : ''}</span></div>`; }).join('')}</div>`).join('')
          : `<p class="muted mt-s">${esc(t('ob_plan_empty'))}</p>`}
      </div></div>
      <div class="card ob-card"><h3 class="ob-h3">${icon('flag', 16)} ${esc(t('ob_fol_t'))}</h3>${fol.length ? `<ul class="ob-list">${fol.map(o => `<li><a href="#o${o.id}"><b>${esc(tName(o.teacher_slug))}</b><small class="muted">${esc(t('ob_fol_from', { d: fmtD(o.observed_on) }))}${o.next_step ? ' · ' + esc(o.next_step) : ''}</small></a>
        <span class="ob-tags"><span class="ob-chip ${o.follow_up < today ? 'ob-c1' : o.follow_up === today ? 'ob-c2' : 'ob-c0'}">${esc(fmtD(o.follow_up))}</span><button type="button" class="btn sm ghost" data-follow="${o.id}">${esc(t('ob_plan_start'))}</button></span></li>`).join('')}</ul>` : `<p class="muted">${esc(t('ob_fol_none'))}</p>`}</div>`;
    $('pWin').onchange = (e) => { S.win = Number(e.target.value); try { localStorage.setItem('ob-win', S.win); } catch {} viewPlan(); };
    $('pPrev').onclick = () => { S.month = shiftMonth(S.month, -1); viewPlan(); };
    $('pNext').onclick = () => { S.month = shiftMonth(S.month, 1); viewPlan(); };
    $('pAdd').onclick = () => planDlg({});
    if ($('pAuto')) $('pAuto').onclick = () => autoDlg(late.filter(r => !planned.has(r.x.slug)).map(r => r.x.slug));
    const v = $('view');
    v.querySelectorAll('[data-plan]').forEach(b => { b.onclick = () => planDlg({ teacher_slug: b.dataset.plan }); });
    v.querySelectorAll('[data-now]').forEach(b => { b.onclick = () => { F = draftOr(b.dataset.now); location.hash = 'new'; }; });
    v.querySelectorAll('[data-start]').forEach(b => { b.onclick = () => { const p = PLAN.find(x => String(x.id) === b.dataset.start); F = { ...draftOr(p.teacher_slug), class_name: p.class_name || '', lesson_no: p.lesson_no, plan_id: p.id }; location.hash = 'new'; }; });
    v.querySelectorAll('[data-follow]').forEach(b => { b.onclick = () => { const o = OBS.find(x => String(x.id) === b.dataset.follow); F = { ...draftOr(o.teacher_slug), class_name: o.class_name || '' }; location.hash = 'new'; }; });
    v.querySelectorAll('[data-pdel]').forEach(b => { b.onclick = async () => {
      if (!(await ask(t('ob_plan_del_q'), { danger: true }))) return;
      const { error } = await sb.from('obs_plan').delete().eq('id', b.dataset.pdel);
      if (error) return toast(errText(error), 'err');
      await reload();
    }; });
  }
  function dlg(html) {
    const d = document.createElement('dialog'); d.className = 'ob-dlg'; d.innerHTML = html; document.body.appendChild(d);
    d.addEventListener('close', () => d.remove());
    d.addEventListener('click', (e) => { if (e.target === d || e.target.closest('[data-close]')) d.close(); });
    d.showModal(); return d;
  }
  const observerOpts = (sel) => [ME.user.id].concat(STAFF.map(s => s.profile_id).filter(i => i !== ME.user.id))
    .map(i => `<option value="${esc(i)}" ${i === sel ? 'selected' : ''}>${esc(i === ME.user.id ? (ME.profile.full_name || t('ob_me')) : nameOf(i))}</option>`).join('');
  function planDlg(p) {
    const d = dlg(`<form method="dialog" class="ob-dform"><h2 class="ob-h2">${esc(t('ob_plan_add'))}</h2>
      <label for="plT">${esc(t('ob_f_teacher'))} *</label><select id="plT">${TEACHERS.map(x => `<option value="${esc(x.slug)}" ${x.slug === p.teacher_slug ? 'selected' : ''}>${esc(nameCase(x.full_name))}${x.subject ? ' · ' + esc(x.subject) : ''}</option>`).join('')}</select>
      <div class="ob-grid"><div><label for="plD">${esc(t('ob_f_date'))} *</label><input id="plD" type="date" min="${localDay()}" value="${esc(p.planned_on || localDay(1))}"></div>
        <div><label for="plN">${esc(t('ob_f_lesson'))}</label><select id="plN"><option value="">—</option>${BELLS.map((b, i) => `<option value="${i + 1}">${i + 1} · ${b.join('–')}</option>`).join('')}</select></div>
        <div><label for="plC">${esc(t('ob_f_class'))}</label><input id="plC" maxlength="20" list="obCl2"><datalist id="obCl2">${CLASSES.map(c => `<option value="${esc(c)}">`).join('')}</datalist></div></div>
      ${ADMIN ? `<label for="plO">${esc(t('ob_observer'))}</label><select id="plO">${observerOpts(ME.user.id)}</select>` : ''}
      <label for="plX">${esc(t('ob_plan_note'))}</label><input id="plX" maxlength="300" placeholder="${esc(t('ob_plan_note_ph'))}">
      <p class="ask-err" id="plE" hidden></p>
      <div class="dlg-actions"><button type="button" class="btn ghost" data-close>${esc(t('cancel'))}</button><button class="btn" id="plOk">${esc(t('save'))}</button></div></form>`);
    d.querySelector('form').onsubmit = async (e) => {
      e.preventDefault();
      if (!$('plT').value || !$('plD').value) { $('plE').textContent = t('ob_e_need_plan'); $('plE').hidden = false; return; }
      const row = { teacher_slug: $('plT').value, planned_on: $('plD').value, lesson_no: $('plN').value ? Number($('plN').value) : null, class_name: $('plC').value.trim() || null, note: $('plX').value.trim() || null };
      if (ADMIN && $('plO')) row.observer_id = $('plO').value; else row.observer_id = ME.user.id;
      $('plOk').disabled = true;
      const { error } = await sb.from('obs_plan').insert(row);
      $('plOk').disabled = false;
      if (error) { $('plE').textContent = errText(error); $('plE').hidden = false; return; }
      d.close(); toast(t('saved')); await reload();
    };
  }
  // spread the teachers nobody has observed lately over the school days of a month (max N a day)
  function autoDlg(slugs) {
    const d = dlg(`<form method="dialog" class="ob-dform"><h2 class="ob-h2">${esc(t('ob_auto'))}</h2><p class="small muted">${esc(t('ob_auto_p', { n: slugs.length }))}</p>
      <div class="ob-grid"><div><label for="auM">${esc(t('ob_auto_month'))}</label><input id="auM" type="month" value="${esc(S.month < localDay().slice(0, 7) ? localDay().slice(0, 7) : S.month)}"></div>
        <div><label for="auK">${esc(t('ob_auto_per'))}</label><select id="auK">${[1, 2, 3].map(n => `<option value="${n}" ${n === 2 ? 'selected' : ''}>${n}</option>`).join('')}</select></div>
        ${ADMIN ? `<div><label for="auO">${esc(t('ob_observer'))}</label><select id="auO">${observerOpts(ME.user.id)}</select></div>` : ''}</div>
      <div class="ob-wds">${[1, 2, 3, 4, 5, 6].map(i => `<label class="ob-check"><input type="checkbox" value="${i}" ${i <= 5 ? 'checked' : ''}> ${esc(WEEKDAYS[LANG][i])}</label>`).join('')}</div>
      <div id="auPrev" class="ob-auto-prev"></div>
      <div class="dlg-actions"><button type="button" class="btn ghost" data-close>${esc(t('cancel'))}</button><button class="btn" id="auOk">${esc(t('ob_auto_save'))}</button></div></form>`);
    const build = () => {
      const days = monthDays($('auM').value || S.month).filter(x => x >= localDay(1) && [...d.querySelectorAll('.ob-wds input:checked')].map(i => Number(i.value)).includes(new Date(x + 'T00:00:00').getDay()));
      const per = Number($('auK').value), out = [];
      let k = 0;
      for (const day of days) for (let j = 0; j < per && k < slugs.length; j++) out.push({ teacher_slug: slugs[k++], planned_on: day });
      return { out, left: slugs.length - k };
    };
    const draw = () => { const { out, left } = build();
      $('auPrev').innerHTML = out.length ? `<ol>${out.map(r => `<li><b>${esc(fmtD(r.planned_on))}</b> ${esc(wd(r.planned_on))} — ${esc(tName(r.teacher_slug))}</li>`).join('')}</ol>${left ? `<p class="small ob-red">${esc(t('ob_auto_left', { n: left }))}</p>` : ''}` : `<p class="muted">${esc(t('ob_auto_none'))}</p>`; };
    d.addEventListener('change', draw); draw();
    d.querySelector('form').onsubmit = async (e) => {
      e.preventDefault();
      const { out } = build(); if (!out.length) return;
      const who = ADMIN && $('auO') ? $('auO').value : ME.user.id;
      $('auOk').disabled = true;
      const { error } = await sb.from('obs_plan').insert(out.map(r => ({ ...r, observer_id: who })));
      $('auOk').disabled = false;
      if (error) return toast(errText(error), 'err');
      d.close(); toast(t('ob_auto_done', { n: out.length })); S.month = out[0].planned_on.slice(0, 7); await reload();
    };
  }

  return { BELLS, monthName, shiftMonth, monthDays, groupOf, groupSel, subjectCard, calibrationCard, timetableHtml, timetableChange, applyTimetable, matchTeacher, viewPlan, planDlg };
})();
