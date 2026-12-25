// Student page (student.html), tab "Journal": this student's grades, absences and lesson topics from the PIIMA journal copy
// (journal.html, sql/86). Filled automatically by the PIIMA bot twice a day; this tab only READS.
// Who sees what is decided by the database rules (RLS), the same as on the journal page: the student their own grades,
// the class teacher and admins the whole class, a subject teacher only the subjects they teach, anyone else nothing.
// Labels: jr_* (journal-i18n.js) + sjr_* (students-i18n.js). Styles: jr-* (journal.css) + sjr-* (records.css).
const SJR = (function () {
  let D = null, forId = null, open = null, err = null, busy = false;
  const termKey = 'jr-term';   // same term choice as the journal page
  const num = (g) => { const v = parseFloat(String(g ?? '').replace(',', '.')); return Number.isFinite(v) ? v : null; };
  // grades are out of the lesson's max_score (10 for ordinary lessons, 20–50 for BSB/ChSB); shown on a 10-point scale
  const scale = (m) => { const v = num(m.grade); if (v === null) return null; return v * 10 / ((D && D.max[m.lesson_id]) || 10); };
  const avgOf = (ms) => { const v = ms.map(scale).filter(x => x !== null); return v.length ? v.reduce((a, b) => a + b, 0) / v.length : null; };
  const band = (x) => x === null ? '' : x >= 8.5 ? 'g5' : x >= 7 ? 'g4' : x >= 5 ? 'g3' : 'g2';
  const avgCls = (a) => a === null ? '' : a < 5 ? ' lo' : a < 7 ? ' mid' : '';
  const fmtAvg = (a) => a === null ? '—' : a.toFixed(1);
  function chip(m) {
    if (!m) return '';
    if (m.absent) return `<span class="jr-g nb${m.excused ? ' ex' : ''}" title="${esc(m.excused ? t('jr_excused') : t('jr_nb_long'))}">${esc(t('jr_nb'))}</span>`;
    return `<span class="jr-g ${band(scale(m))}">${esc(m.grade || '')}</span>`;
  }
  function curTerm() {
    const d = new Date(), m = d.getMonth() + 1, day = d.getDate();
    if (m >= 8 && (m < 11 || (m === 11 && day < 4))) return 1;
    if (m === 11 || m === 12 || (m === 1 && day < 18)) return 2;
    if (m <= 2 || (m === 3 && day < 21)) return 3;
    return 4;
  }
  const term = () => { try { const v = sessionStorage.getItem(termKey); if (v !== null) return Number(v); } catch {} return curTerm(); };
  const termOk = (l) => !term() || l.term === term();
  const isBusy = (e) => e?.code === '57014' || /timeout|failed to fetch|networkerror|load failed|network request failed|\b50[234]\b/i.test(String(e?.message || e || ''));

  // Shown for students who are studying, when the journal is switched on (FEATURES.journal).
  function show() { return typeof FEATURES !== 'undefined' && FEATURES.journal && S && S.status === 'studying'; }
  function reset() { D = null; forId = null; open = null; err = null; }

  async function load() {
    forId = S.id; err = null;
    const p = await sb.from('pj_students').select('piima_id, class_id, group_no').eq('student_id', S.id);
    if (p.error) throw p.error;
    const rows = p.data || [];
    if (!rows.length) return { linked: false };
    const cid = rows[0].class_id, grp = rows[0].group_no;
    const j = await fetchAll(() => sb.from('pj_journals').select('id, subject, teacher_name, group_no').eq('class_id', cid).order('subject'));
    if (j.error) throw j.error;
    const js = (j.data || []).filter(x => !x.group_no || !grp || x.group_no === grp);
    const ids = js.map(x => x.id);
    if (!ids.length) return { linked: true, js: [], lessons: [], marks: {}, max: {} };
    const [l, m] = await Promise.all([
      fetchAll(() => sb.from('pj_lessons').select('id, journal_id, date, lesson_no, term, type_name, topic, homework, max_score').in('journal_id', ids).order('date').order('id')),   // id: pages of 1000 need one fixed order
      fetchAll(() => sb.from('pj_marks').select('lesson_id, piima_student_id, grade, absent, excused').in('piima_student_id', rows.map(r => r.piima_id)).order('lesson_id').order('piima_student_id'))]);
    if (l.error) throw l.error;
    if (m.error) throw m.error;
    const marks = {}, max = {};
    (m.data || []).forEach(x => { marks[x.lesson_id] = x; });
    (l.data || []).forEach(x => { if (x.max_score) max[x.id] = x.max_score; });
    return { linked: true, js, lessons: l.data || [], marks, max };
  }

  // The tab: returns a placeholder at once, fills it when the data is in (kept for the page visit).
  function pane() {
    if (D && forId === S.id) setTimeout(draw, 0);
    else if (!busy) {
      busy = true;
      load().then(d => { D = d; }).catch(e => { err = e; D = null; })
        .finally(() => { busy = false; if (location.hash === '#journal') draw(); });
    }
    return `<div id="sjr" class="sjr"><div class="card skel" style="height:160px"></div></div>`;
  }

  function draw() {
    const box = document.getElementById('sjr'); if (!box) return;
    if (err) {
      box.innerHTML = `<div class="card jr-err">${emptyState('book', t(isBusy(err) ? 'jr_err_busy' : 'jr_err_other'))}
        ${isBusy(err) ? '' : `<small class="muted jr-err-d">${esc(niceError(err))}</small>`}
        <button type="button" class="btn sm jr-retry" data-sjr="retry">${esc(t('jr_retry'))}</button></div>`;
      return;
    }
    if (!D) return;
    if (!D.linked) { box.innerHTML = `<div class="card">${emptyState('idcard', t(own ? 'jr_not_linked' : 'sjr_not_linked'))}</div>`; return; }
    if (!D.js.length) { box.innerHTML = `<div class="card">${emptyState('book', t('sjr_none'))}</div>`; return; }
    const picker = `<div class="sjr-bar"><select data-sjr="term" aria-label="${esc(t('jr_all_terms'))}"><option value="0">${esc(t('jr_all_terms'))}</option>${[1, 2, 3, 4].map(n => `<option value="${n}"${term() === n ? ' selected' : ''}>${esc(t('jr_term', { n }))}</option>`).join('')}</select>
      <a class="btn ghost sm" href="journal.html">${icon('quiz', 15)} ${esc(t('sjr_full'))}</a></div>`;
    const subj = (j) => {
      const ls = D.lessons.filter(l => l.journal_id === j.id && termOk(l));
      const ms = ls.map(l => D.marks[l.id]).filter(Boolean);
      return { j, ls, ms, a: avgOf(ms.filter(x => !x.absent)), nb: ms.filter(x => x.absent).length, ex: ms.filter(x => x.absent && x.excused).length };
    };
    if (open) {
      const j = D.js.find(x => x.id === open);
      if (j) {
        const s = subj(j), ls = s.ls.slice().sort((a, b) => (b.date || '').localeCompare(a.date || '') || (b.lesson_no || 0) - (a.lesson_no || 0));
        box.innerHTML = picker + `<button type="button" class="btn ghost sm jr-back" data-sjr="back">${icon('arrowLeft', 15)} ${esc(t('jr_back'))}</button>
          <div class="jr-head"><h2>${esc(j.subject)}</h2><span class="jr-avg${avgCls(s.a)}">${esc(t('jr_avg'))}: ${fmtAvg(s.a)}</span></div>
          <p class="muted sjr-who">${esc(nameCase(j.teacher_name || ''))} · ${ls.length} ${esc(t('jr_lessons'))}${s.nb ? ` · <span class="jr-bad">${esc(t('jr_nb'))}: ${s.nb}</span>` : ''}</p>
          <div class="card jr-list">${ls.map(l => `<div class="jr-row"><span class="jr-when">${esc(fmtDate(l.date))}<br><span class="jr-type">${esc(l.type_name || '')}</span></span>
            <span><b>${l.topic ? esc(l.topic) : `<span class="muted">${esc(t('jr_no_topic'))}</span>`}</b>${l.homework ? `<small class="muted">${esc(t('jr_hw'))}: ${esc(l.homework)}</small>` : ''}</span>
            <span>${chip(D.marks[l.id])}</span></div>`).join('') || emptyState('book', t('jr_no_grades'))}</div>`;
        hydrateIcons(box);
        return;
      }
      open = null;
    }
    const all = D.js.map(subj).sort((x, y) => String(x.j.subject).localeCompare(String(y.j.subject)));
    const allMs = all.flatMap(s => s.ms), avg = avgOf(allMs.filter(x => !x.absent));
    const nb = allMs.filter(x => x.absent).length, ex = allMs.filter(x => x.absent && x.excused).length;
    const graded = all.filter(s => s.a !== null);
    const best = graded.slice().sort((x, y) => y.a - x.a)[0], weak = graded.slice().sort((x, y) => x.a - y.a)[0];
    const sum = `<div class="sjr-sum">
      <div class="sjr-k"><b class="jr-avg${avgCls(avg)}">${fmtAvg(avg)}</b><small>${esc(t('sjr_avg_all'))}</small></div>
      <div class="sjr-k"><b class="${nb ? 'jr-bad' : ''}">${nb}</b><small>${esc(t('jr_nb_long'))}${ex ? ` (${ex} ${esc(t('jr_excused'))})` : ''}</small></div>
      <div class="sjr-k"><b>${best && graded.length > 1 ? esc(best.j.subject) : '—'}</b><small>${esc(t('sjr_best'))}</small></div>
      <div class="sjr-k"><b>${weak && graded.length > 1 && weak !== best ? esc(weak.j.subject) : '—'}</b><small>${esc(t('sjr_weak'))}</small></div></div>`;
    box.innerHTML = picker + sum + `<div class="jr-grid">${all.map(s => `<button type="button" class="card jr-subj" data-sjr-j="${s.j.id}">
      <span class="jr-subj-h"><b>${esc(s.j.subject)}</b><span class="jr-avg${avgCls(s.a)}">${fmtAvg(s.a)}</span></span>
      <span class="jr-meta"><span>${esc(nameCase(s.j.teacher_name || ''))}</span><span>${s.ls.length} ${esc(t('jr_lessons'))}</span>${s.nb ? `<span class="jr-bad">${esc(t('jr_nb'))}: ${s.nb}</span>` : ''}</span>
      <span class="jr-chips">${s.ms.length ? s.ms.slice(-8).map(chip).join('') : `<span class="muted">${esc(t('jr_no_grades'))}</span>`}</span></button>`).join('')}</div>
      <p class="muted sjr-foot">${esc(t('sjr_note'))}</p>`;
    hydrateIcons(box);
  }

  document.addEventListener('click', (ev) => {
    if (!ev.target.closest('#sjr')) return;
    const j = ev.target.closest('[data-sjr-j]');
    if (j) { open = Number(j.dataset.sjrJ); draw(); document.getElementById('sjr').scrollIntoView({ block: 'start', behavior: 'smooth' }); return; }
    const b = ev.target.closest('[data-sjr]');
    if (!b) return;
    if (b.dataset.sjr === 'back') { open = null; draw(); }
    if (b.dataset.sjr === 'retry') { reset(); document.getElementById('pane').innerHTML = pane(); }
  });
  document.addEventListener('change', (ev) => {
    const s = ev.target.closest('#sjr [data-sjr="term"]'); if (!s) return;
    try { sessionStorage.setItem(termKey, s.value); } catch {}
    draw();
  });

  return { show, reset, pane };
})();
