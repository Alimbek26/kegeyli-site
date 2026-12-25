// Teacher page (teacher.html), tab "Journal": the journals this teacher keeps in PIIMA, from the portal copy (journal.html, sql/86).
// Filled automatically by the PIIMA bot twice a day; this tab only READS. Shown to the teacher on their own profile and to admins
// (class averages would be wrong for anyone who may read only part of the grades). The database rules decide the rows anyway.
// Per journal: lessons, class average, absences, lessons with no topic, gaps; lists of lessons without a topic and of gaps.
// Labels: jr_* and tjr_* (journal-i18n.js). Styles: jr-* (journal.css) + sjr-/tjr-* (records.css).
const TJR = (function () {
  let D = null, forSlug = null, err = null, busy = false;
  const termKey = 'jr-term';   // same term choice as the journal page
  const num = (g) => { const v = parseFloat(String(g ?? '').replace(',', '.')); return Number.isFinite(v) ? v : null; };
  const scale = (m) => { const v = num(m.grade); if (v === null) return null; return v * 10 / ((D && D.max[m.lesson_id]) || 10); };
  const avgOf = (ms) => { const v = ms.map(scale).filter(x => x !== null); return v.length ? v.reduce((a, b) => a + b, 0) / v.length : null; };
  const avgCls = (a) => a === null ? '' : a < 5 ? ' lo' : a < 7 ? ' mid' : '';
  const fmtAvg = (a) => a === null ? '—' : a.toFixed(1);
  const termOf = (day) => {
    const d = new Date(day + 'T00:00:00'), m = d.getMonth() + 1, dd = d.getDate();
    if (m >= 8 && (m < 11 || (m === 11 && dd < 4))) return 1;
    if (m === 11 || (m === 12 && dd < 28)) return 2;
    if (m === 12 || m <= 2 || (m === 3 && dd < 21)) return 3;
    return 4;
  };
  const term = () => { try { const v = sessionStorage.getItem(termKey); if (v !== null) return Number(v); } catch {} return termOf(localDay()); };
  const isBusy = (e) => e?.code === '57014' || /timeout|failed to fetch|networkerror|load failed|network request failed|\b50[234]\b/i.test(String(e?.message || e || ''));
  const clsSort = (a, b) => (parseInt(a.class_name) - parseInt(b.class_name)) || String(a.class_name).localeCompare(String(b.class_name)) || String(a.subject).localeCompare(String(b.subject)) || (a.group_no || 0) - (b.group_no || 0);

  // the teacher on their own profile, and admins
  function show(mine) { return typeof FEATURES !== 'undefined' && FEATURES.journal && !!T && (mine || (ME && ME.profile.role === 'admin')); }
  function reset() { D = null; forSlug = null; err = null; }

  async function load() {
    forSlug = T.slug; err = null;
    const j = await fetchAll(() => sb.from('pj_journals').select('id, class_id, class_name, subject, group_no').eq('teacher_slug', T.slug).order('class_name'));
    if (j.error) throw j.error;
    const js = (j.data || []).slice().sort(clsSort), ids = js.map(x => x.id);
    if (!ids.length) return { js: [], lessons: [], marks: [], gaps: [], max: {} };
    const [l, g] = await Promise.all([
      fetchAll(() => sb.from('pj_lessons').select('id, journal_id, date, lesson_no, term, type_name, topic, max_score').in('journal_id', ids).order('date').order('id')),   // id: pages of 1000 need one fixed order
      fetchAll(() => sb.from('pj_gaps').select('journal_id, date, kind, lesson_type, note').in('journal_id', ids).order('date', { ascending: false }).order('id'))]);
    if (l.error) throw l.error;
    if (g.error) throw g.error;
    const lessons = l.data || [], max = {};
    lessons.forEach(x => { if (x.max_score) max[x.id] = x.max_score; });
    // grades in pieces of 150 lessons (a long list does not fit in one web address)
    const lids = lessons.map(x => x.id), marks = [];
    for (let i = 0; i < lids.length; i += 150) {
      const part = lids.slice(i, i + 150);
      const m = await fetchAll(() => sb.from('pj_marks').select('lesson_id, grade, absent, excused').in('lesson_id', part).order('lesson_id').order('piima_student_id'));
      if (m.error) throw m.error;
      marks.push(...(m.data || []));
    }
    return { js, lessons, marks, gaps: g.data || [], max };
  }

  function pane() {
    if (D && forSlug === T.slug) setTimeout(draw, 0);
    else if (!busy) {
      busy = true;
      load().then(d => { D = d; }).catch(e => { err = e; D = null; })
        .finally(() => { busy = false; if (location.hash === '#journal') draw(); });
    }
    return `<div id="tjr" class="tjr"><div class="card skel" style="height:160px"></div></div>`;
  }

  function draw() {
    const box = document.getElementById('tjr'); if (!box) return;
    if (err) {
      box.innerHTML = `<div class="card jr-err">${emptyState('book', t(isBusy(err) ? 'jr_err_busy' : 'jr_err_other'))}
        ${isBusy(err) ? '' : `<small class="muted jr-err-d">${esc(niceError(err))}</small>`}
        <button type="button" class="btn sm jr-retry" data-tjr="retry">${esc(t('jr_retry'))}</button></div>`;
      return;
    }
    if (!D) return;
    if (!D.js.length) { box.innerHTML = `<div class="card">${emptyState('book', t('tjr_none'))}</div>`; return; }
    const tm = term(), inTerm = (l) => !tm || l.term === tm;
    const lessons = D.lessons.filter(inTerm), lset = new Set(lessons.map(l => l.id));
    const marks = D.marks.filter(m => lset.has(m.lesson_id));
    const gaps = D.gaps.filter(g => !tm || !g.date || termOf(g.date) === tm);
    const jmap = Object.fromEntries(D.js.map(j => [j.id, j]));
    const byJ = {}; D.js.forEach(j => { byJ[j.id] = { ls: [], ms: [], gaps: 0 }; });
    lessons.forEach(l => byJ[l.journal_id] && byJ[l.journal_id].ls.push(l));
    const lj = Object.fromEntries(lessons.map(l => [l.id, l.journal_id]));
    marks.forEach(m => { const j = lj[m.lesson_id]; if (byJ[j]) byJ[j].ms.push(m); });
    gaps.forEach(g => { if (byJ[g.journal_id]) byJ[g.journal_id].gaps++; });
    const noTopic = lessons.filter(l => !l.topic || !String(l.topic).trim());
    const avg = avgOf(marks.filter(m => !m.absent)), nb = marks.filter(m => m.absent).length;
    const title = (j) => `${esc(j.class_name)} · ${esc(j.subject)}${j.group_no ? ' · ' + esc(t('jr_group', { n: j.group_no })) : ''}`;
    const dd = (d) => d ? esc(fmtDate(d)) : '';

    const bar = `<div class="sjr-bar"><select data-tjr="term" aria-label="${esc(t('jr_all_terms'))}"><option value="0">${esc(t('jr_all_terms'))}</option>${[1, 2, 3, 4].map(n => `<option value="${n}"${tm === n ? ' selected' : ''}>${esc(t('jr_term', { n }))}</option>`).join('')}</select>
      <a class="btn ghost sm" href="journal.html">${icon('quiz', 15)} ${esc(t('tjr_full'))}</a></div>`;
    const k = (v, label, cls = '') => `<div class="sjr-k"><b class="${cls}">${v}</b><small>${esc(label)}</small></div>`;
    const sum = `<div class="sjr-sum tjr-sum">
      ${k(D.js.length, t('tjr_journals'))}
      ${k(lessons.length, t('tjr_lessons'))}
      ${k(fmtAvg(avg), t('tjr_avg'), 'jr-avg' + avgCls(avg))}
      ${k(nb, t('jr_nb_long'))}
      ${k(noTopic.length, t('tjr_no_topic'), noTopic.length ? 'jr-bad' : 'jr-ok')}
      ${k(gaps.length, t('jr_tab_gaps'), gaps.length ? 'jr-bad' : 'jr-ok')}</div>`;
    const cards = `<div class="jr-grid">${D.js.map(j => {
      const s = byJ[j.id], a = avgOf(s.ms.filter(m => !m.absent)), n = s.ms.filter(m => m.absent).length;
      const nt = s.ls.filter(l => !l.topic || !String(l.topic).trim()).length, last = s.ls.length ? s.ls[s.ls.length - 1].date : null;
      return `<a class="card jr-subj" href="journal.html#j/${j.id}" style="text-decoration:none">
        <span class="jr-subj-h"><b>${title(j)}</b><span class="jr-avg${avgCls(a)}">${fmtAvg(a)}</span></span>
        <span class="jr-meta"><span>${s.ls.length} ${esc(t('jr_lessons'))}</span>${n ? `<span>${esc(t('jr_nb'))}: ${n}</span>` : ''}${last ? `<span>${esc(t('tjr_last'))}: ${dd(last)}</span>` : ''}</span>
        <span class="tjr-flags">${nt ? `<span class="badge rejected">${esc(t('tjr_nt_n', { n: nt }))}</span>` : ''}${s.gaps ? `<span class="badge rejected">${esc(t('jr_gaps_n', { n: s.gaps }))}</span>` : ''}${!nt && !s.gaps ? `<span class="badge accepted">${icon('check', 12)} ${esc(t('tjr_ok'))}</span>` : ''}</span></a>`;
    }).join('')}</div>`;
    const ntList = noTopic.slice().sort((a, b) => (b.date || '').localeCompare(a.date || '')).slice(0, 60);
    const nts = noTopic.length ? `<details class="card jr-gapgrp tjr-list"><summary><span>${esc(t('tjr_no_topic'))}</span><span class="badge rejected">${noTopic.length}</span></summary>
      ${ntList.map(l => `<div class="jr-gap"><span class="jr-when">${dd(l.date)}</span><span style="flex:1"><b>${title(jmap[l.journal_id] || {})}</b><br><small>${esc(l.type_name || '')}</small></span>
        <a class="btn ghost sm" href="journal.html#j/${l.journal_id}">${icon('arrowRight', 14)}</a></div>`).join('')}
      ${noTopic.length > ntList.length ? `<p class="muted small">${esc(t('tjr_more', { n: noTopic.length - ntList.length }))}</p>` : ''}</details>` : '';
    const gp = gaps.length ? `<details class="card jr-gapgrp tjr-list"><summary><span>${esc(t('jr_tab_gaps'))}</span><span class="badge rejected">${gaps.length}</span></summary>
      ${gaps.slice(0, 60).map(g => `<div class="jr-gap"><span class="jr-when">${dd(g.date)}</span><span style="flex:1"><b>${title(jmap[g.journal_id] || {})}</b><br><small>${esc(t('jr_gap' + g.kind))}${g.lesson_type ? ' · ' + esc(g.lesson_type) : ''}</small>${g.kind === 3 && g.note ? `<br><small class="muted">${esc(g.note)}</small>` : ''}</span></div>`).join('')}</details>` : '';
    box.innerHTML = bar + sum + cards + nts + gp + `<p class="muted sjr-foot">${esc(t('tjr_note'))}</p>`;
    hydrateIcons(box);
  }

  document.addEventListener('click', (ev) => {
    const b = ev.target.closest('#tjr [data-tjr="retry"]'); if (!b) return;
    reset(); document.getElementById('pane').innerHTML = pane();
  });
  document.addEventListener('change', (ev) => {
    const s = ev.target.closest('#tjr [data-tjr="term"]'); if (!s) return;
    try { sessionStorage.setItem(termKey, s.value); } catch {}
    draw();
  });

  return { show, reset, pane };
})();
