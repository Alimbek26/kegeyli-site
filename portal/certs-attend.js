/* ===== Preparation groups · attendance and mock tests (certs.html, sql/33) =====
   On each group card: "Attendance" (sessions × students, tap to mark) and "Mock tests" (scores and progress).
   The group's teacher, its creator and admins write; other staff see. */

const canRun = (g) => canEditGroup(g) || !!(MYSLUG && g && g.teacher_slug === MYSLUG);
const AT = ['present', 'late', 'absent', 'excused'];
const AT_SYM = { present: '✓', late: '◷', absent: '✕', excused: 'E' };
const groupStudents = (g) => ALLMEM.filter(m => m.group_id === g.id).map(m => ALLSTU.find(s => s.id === m.student_id)).filter(Boolean)
  .sort((a, b) => clsName(a.current_class_id).localeCompare(clsName(b.current_class_id), undefined, { numeric: true }) || a.full_name.localeCompare(b.full_name));

// add the two buttons to every group card
const _renderGroups0 = renderGroups;
renderGroups = function () {
  _renderGroups0();
  $('groups').querySelectorAll('.ct-gcard').forEach(card => {
    const id = +card.dataset.g, act = card.querySelector('.ct-gact'); if (!act) return;
    act.insertAdjacentHTML('beforeend', `<button type="button" class="btn ghost" data-att="${id}">${icon('check', 16)} ${esc(t('ga_att'))}</button>
      <button type="button" class="btn ghost" data-mock="${id}">${icon('chart', 16)} ${esc(t('ga_mock'))}</button>`);
  });
  $('groups').querySelectorAll('[data-att]').forEach(b => { b.onclick = () => attendance(GRP.find(g => g.id === +b.dataset.att)); });
  $('groups').querySelectorAll('[data-mock]').forEach(b => { b.onclick = () => mocks(GRP.find(g => g.id === +b.dataset.mock)); });
};
$('gSubj').onchange = () => renderGroups();

function bigDialog(g, title, body) {
  const d = $('dlg'); d.classList.add('ga-wide');
  d.innerHTML = `<form method="dialog"><div class="ct-dh"><small>${esc(colName(g.subject))} · ${esc(g.title)}</small><h2>${esc(title)}</h2></div>
    <div class="ct-db ga-db" id="gaB">${body}</div><p class="ct-err" id="gaE" hidden style="margin:0 22px"></p>
    <div class="ct-df"><span class="muted small grow" id="gaNote"></span><button type="button" class="btn" id="gaClose">${esc(t('ga_close'))}</button></div></form>`;
  $('gaClose').onclick = () => d.close();
  d.addEventListener('close', () => d.classList.remove('ga-wide'), { once: true });
  d.showModal();
}
const gaErr = (e) => { $('gaE').textContent = niceError(e); $('gaE').hidden = false; };
const pct = (a, b) => (b ? Math.round(a / b * 100) : 0);

/* ---------- attendance ---------- */
async function attendance(g) {
  const rw = canRun(g), stu = groupStudents(g);
  bigDialog(g, t('ga_att'), '<div class="skel" style="height:160px"></div>');
  const ses = await sb.from('cert_group_sessions').select('id, held_on, topic').eq('group_id', g.id).order('held_on');
  if (ses.error) return $('gaB').innerHTML = emptyState('shield', tableMissing(ses.error) ? t('ga_not_ready') : niceError(ses.error));
  const S_ = ses.data || [];
  // in pages: one answer holds at most 1,000 marks. When the marks cannot be read, say so (an empty table would look "not marked")
  const at = S_.length ? await fetchAll(() => sb.from('cert_group_attendance').select('session_id, student_id, status').in('session_id', S_.map(s => s.id)).order('session_id').order('student_id')) : { data: [] };
  if (at.error) return $('gaB').innerHTML = emptyState('shield', niceError(at.error));
  const M = {}; (at.data || []).forEach(r => { M[r.session_id + '|' + r.student_id] = r.status; });
  const draw = () => {
    const last = S_.slice(-10);
    const rate = (sid) => { const xs = S_.map(s => M[s.id + '|' + sid]).filter(Boolean); const ok = xs.filter(x => x === 'present' || x === 'late').length; return xs.length ? pct(ok, xs.filter(x => x !== 'excused').length || 1) : null; };
    const avg = (() => { const r = stu.map(s => rate(s.id)).filter(x => x !== null); return r.length ? Math.round(r.reduce((a, b) => a + b, 0) / r.length) : null; })();
    $('gaB').innerHTML = `
      <div class="ga-top"><div class="ga-k"><b>${S_.length}</b><span>${esc(t('ga_sessions'))}</span></div><div class="ga-k"><b>${avg === null ? '—' : avg + '%'}</b><span>${esc(t('ga_avg'))}</span></div>
        ${rw ? `<div class="ga-new"><input type="date" id="gaD" value="${localDay()}" max="${localDay(30)}"><input id="gaT" maxlength="120" placeholder="${esc(t('ga_topic'))}"><button type="button" class="btn sm" id="gaAdd">${icon('plus', 15)} ${esc(t('ga_add_session'))}</button></div>` : ''}</div>
      ${!stu.length ? emptyState('users', t('ga_nostu')) : !S_.length ? emptyState('calendar', t('ga_nosess')) : `
      <div class="ga-tw"><table class="ga-t"><thead><tr><th class="ga-n">${esc(t('ct_student'))}</th>${last.map(s => `<th title="${esc(s.topic || '')}">${esc(fmtD(s.held_on).slice(0, 5))}${rw ? `<button type="button" class="ga-all" data-alls="${s.id}" title="${esc(t('ga_all_present'))}">✓✓</button>` : ''}</th>`).join('')}<th>%</th></tr></thead><tbody>
      ${stu.map(s => { const r = rate(s.id); return `<tr><td class="ga-n"><b>${esc(s.full_name)}</b><small>${esc(clsName(s.current_class_id))}</small></td>${last.map(x => { const v = M[x.id + '|' + s.id] || '';
        return `<td><button type="button" class="ga-c a-${v || 'none'}" data-s="${x.id}" data-u="${s.id}"${rw ? '' : ' disabled'} aria-label="${esc(v ? t('ga_' + v) : t('ga_unmarked'))}">${AT_SYM[v] || '·'}</button></td>`; }).join('')}
        <td class="ga-p ${r === null ? '' : r >= 80 ? 'hi' : r >= 60 ? 'mid' : 'lo'}">${r === null ? '—' : r + '%'}</td></tr>`; }).join('')}</tbody></table></div>`}
      <p class="ga-leg">${AT.map(a => `<span><i class="ga-c a-${a}">${AT_SYM[a]}</i> ${esc(t('ga_' + a))}</span>`).join('')}</p>`;
    $('gaNote').textContent = rw ? t('ga_tap') : t('ga_ro');
    if ($('gaAdd')) $('gaAdd').onclick = async () => {
      const day = $('gaD').value; if (!day) return;
      const { data, error } = await sb.from('cert_group_sessions').insert({ group_id: g.id, held_on: day, topic: $('gaT').value.trim() || null }).select('id, held_on, topic').single();
      if (error) return gaErr(error.code === '23505' ? t('ga_dup_day') : error);
      S_.push(data); S_.sort((a, b) => a.held_on.localeCompare(b.held_on));
      // mark everyone present to start with: the teacher only changes who was not
      const rows = stu.map(s => ({ session_id: data.id, student_id: s.id, status: 'present' }));
      if (rows.length) { const r = await sb.from('cert_group_attendance').upsert(rows); if (r.error) gaErr(r.error); else rows.forEach(x => { M[x.session_id + '|' + x.student_id] = 'present'; }); }
      draw();
    };
    $('gaB').querySelectorAll('.ga-c[data-s]').forEach(b => {
      b.onclick = async () => {
        const k = b.dataset.s + '|' + b.dataset.u, cur = M[k], nx = AT[(AT.indexOf(cur) + 1) % AT.length];
        M[k] = nx; draw();
        const { error } = await sb.from('cert_group_attendance').upsert({ session_id: +b.dataset.s, student_id: b.dataset.u, status: nx });
        if (error) { M[k] = cur; draw(); gaErr(error); }
      };
    });
    $('gaB').querySelectorAll('[data-alls]').forEach(b => {
      b.onclick = async () => {
        const sid = +b.dataset.alls, rows = stu.map(s => ({ session_id: sid, student_id: s.id, status: 'present' }));
        const { error } = await sb.from('cert_group_attendance').upsert(rows); if (error) return gaErr(error);
        rows.forEach(x => { M[x.session_id + '|' + x.student_id] = 'present'; }); draw();
      };
    });
  };
  draw();
}

/* ---------- mock tests ---------- */
function spark(vals) {   // small progress line, values 0..100
  const v = vals.filter(x => x !== null); if (v.length < 2) return '';
  const w = 90, h = 26, st = w / (vals.length - 1 || 1);
  const pts = vals.map((x, i) => (x === null ? null : [i * st, h - 3 - (x / 100) * (h - 6)])).filter(Boolean);
  const up = v[v.length - 1] >= v[0];
  return `<svg class="ga-sp" viewBox="0 0 ${w} ${h}" width="${w}" height="${h}" aria-hidden="true"><polyline points="${pts.map(p => p.join(',')).join(' ')}" fill="none" stroke="${up ? 'var(--cm-g)' : 'var(--cm-r)'}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>${pts.length ? `<circle cx="${pts[pts.length - 1][0]}" cy="${pts[pts.length - 1][1]}" r="2.8" fill="${up ? 'var(--cm-g)' : 'var(--cm-r)'}"/>` : ''}</svg>`;
}
async function mocks(g) {
  const rw = canRun(g), stu = groupStudents(g);
  bigDialog(g, t('ga_mock'), '<div class="skel" style="height:160px"></div>');
  const mq = await sb.from('cert_mocks').select('id, title, taken_on, max_score').eq('group_id', g.id).order('taken_on');
  if (mq.error) return $('gaB').innerHTML = emptyState('shield', tableMissing(mq.error) ? t('ga_not_ready') : niceError(mq.error));
  const T_ = mq.data || [];
  const sc = T_.length ? await fetchAll(() => sb.from('cert_mock_scores').select('mock_id, student_id, score').in('mock_id', T_.map(x => x.id)).order('mock_id').order('student_id')) : { data: [] };
  if (sc.error) return $('gaB').innerHTML = emptyState('shield', niceError(sc.error));
  const M = {}; (sc.data || []).forEach(r => { M[r.mock_id + '|' + r.student_id] = +r.score; });
  const defMax = g.subject === 'sat' ? 1600 : g.subject === 'ielts' ? 9 : 100;
  const draw = () => {
    const per = (mk, sid) => { const v = M[mk.id + '|' + sid]; return v === undefined ? null : Math.round(v / mk.max_score * 100); };
    const avgOf = (mk) => { const xs = stu.map(s => per(mk, s.id)).filter(x => x !== null); return xs.length ? Math.round(xs.reduce((a, b) => a + b, 0) / xs.length) : null; };
    $('gaB').innerHTML = `
      <div class="ga-top"><div class="ga-k"><b>${T_.length}</b><span>${esc(t('ga_tests'))}</span></div>
        ${T_.length ? `<div class="ga-k"><b>${avgOf(T_[T_.length - 1]) ?? '—'}${avgOf(T_[T_.length - 1]) === null ? '' : '%'}</b><span>${esc(t('ga_last_avg'))}</span></div>` : ''}
        ${rw ? `<div class="ga-new"><input id="gmT" maxlength="80" placeholder="${esc(t('ga_test_name'))}" value="${esc(t('ga_test_n', { n: T_.length + 1 }))}"><input type="date" id="gmD" value="${localDay()}"><input type="number" id="gmM" min="1" max="2000" step="any" value="${defMax}" title="${esc(t('ga_max'))}" aria-label="${esc(t('ga_max'))}"><button type="button" class="btn sm" id="gmAdd">${icon('plus', 15)} ${esc(t('ga_add_test'))}</button></div>` : ''}</div>
      ${!stu.length ? emptyState('users', t('ga_nostu')) : !T_.length ? emptyState('chart', t('ga_notests')) : `
      <div class="ga-tw"><table class="ga-t"><thead><tr><th class="ga-n">${esc(t('ct_student'))}</th>${T_.map(m => `<th title="${esc(m.title)}">${esc(m.title)}<small>${esc(fmtD(m.taken_on).slice(0, 5))} · /${+m.max_score}</small></th>`).join('')}<th>${esc(t('ga_trend'))}</th></tr></thead><tbody>
      ${stu.map(s => { const ps = T_.map(m => per(m, s.id)); return `<tr><td class="ga-n"><b>${esc(s.full_name)}</b><small>${esc(clsName(s.current_class_id))}</small></td>${T_.map(m => { const v = M[m.id + '|' + s.id], p = per(m, s.id);
        return `<td><input class="ga-in ${p === null ? '' : p >= 80 ? 'hi' : p >= 60 ? 'mid' : 'lo'}" type="number" min="0" max="${+m.max_score}" step="any" data-m="${m.id}" data-u="${s.id}" value="${v ?? ''}"${rw ? '' : ' disabled'} aria-label="${esc(s.full_name + ' · ' + m.title)}"></td>`; }).join('')}
        <td>${spark(ps)}<small class="ga-last">${(() => { const v = ps.filter(x => x !== null); return v.length ? v[v.length - 1] + '%' : ''; })()}</small></td></tr>`; }).join('')}
      <tr class="ga-avg"><td class="ga-n"><b>${esc(t('ga_avg'))}</b></td>${T_.map(m => `<td>${avgOf(m) ?? '—'}${avgOf(m) === null ? '' : '%'}</td>`).join('')}<td>${spark(T_.map(avgOf))}</td></tr></tbody></table></div>`}`;
    $('gaNote').textContent = rw ? t('ga_mock_tip') : t('ga_ro');
    if ($('gmAdd')) $('gmAdd').onclick = async () => {
      const row = { group_id: g.id, title: $('gmT').value.trim() || t('ga_test_n', { n: T_.length + 1 }), taken_on: $('gmD').value || localDay(), max_score: +$('gmM').value || defMax };
      const { data, error } = await sb.from('cert_mocks').insert(row).select('id, title, taken_on, max_score').single();
      if (error) return gaErr(error);
      T_.push(data); T_.sort((a, b) => a.taken_on.localeCompare(b.taken_on)); draw();
    };
    $('gaB').querySelectorAll('.ga-in').forEach(inp => {
      inp.onchange = async () => {
        const k = inp.dataset.m + '|' + inp.dataset.u, v = inp.value.trim();
        const mk = T_.find(x => x.id === +inp.dataset.m);
        if (v !== '' && (+v < 0 || +v > +mk.max_score)) { gaErr({ message: t('ga_bad_score', { m: +mk.max_score }) }); inp.value = M[k] ?? ''; return; }
        const r = v === '' ? await sb.from('cert_mock_scores').delete().eq('mock_id', +inp.dataset.m).eq('student_id', inp.dataset.u)
          : await sb.from('cert_mock_scores').upsert({ mock_id: +inp.dataset.m, student_id: inp.dataset.u, score: +v });
        if (r.error) return gaErr(r.error);
        if (v === '') delete M[k]; else M[k] = +v;
        OP.stale = DT.stale = true;   // the tabs Opportunities and DTM points count with these scores
        $('gaE').hidden = true; draw();
        const nx = $('gaB').querySelector(`.ga-in[data-m="${inp.dataset.m}"][data-u="${inp.dataset.u}"]`)?.closest('tr')?.nextElementSibling?.querySelector(`.ga-in[data-m="${inp.dataset.m}"]`);
        if (nx) nx.focus();
      };
    });
  };
  draw();
}
